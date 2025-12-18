# ============================================================================
# colpali_rag/stores/faiss_store.py
# ============================================================================

"""
colpali_rag/stores/faiss_store.py
FAISS-based vector store implementation
"""

import torch
import numpy as np
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import pickle
#import faiss
from dataclasses import asdict

from . import BaseVectorStore, PageMetadata


class FAISSVectorStore(BaseVectorStore):
    """
    FAISS-based vector store with ColBERT-style late interaction.
    
    Features:
    - Efficient similarity search
    - GPU acceleration support
    - Multi-vector embeddings
    - Late interaction scoring
    
    Example:
        >>> store = FAISSVectorStore(dimension=128, use_gpu=True)
        >>> store.add_embeddings(embeddings, metadata)
        >>> results = store.search(query_embedding, top_k=5)
    """
    
    def __init__(
        self,
        dimension: int = 128,
        metric: str = "cosine",
        use_gpu: bool = False,
        index_type: str = "flat"
    ):
        """
        Initialize FAISS vector store.
        
        Args:
            dimension: Embedding dimension
            metric: Similarity metric ('cosine', 'l2', 'ip')
            use_gpu: Use GPU acceleration
            index_type: FAISS index type ('flat', 'ivf', 'hnsw')
        """
        self.dimension = dimension
        self.metric = metric
        self.use_gpu = use_gpu and torch.cuda.is_available()
        self.index_type = index_type
        
        # Initialize FAISS index
        self.index = self._create_index()
        
        # Storage
        self.metadata: List[PageMetadata] = []
        self.multi_vector_embeddings: List[torch.Tensor] = []
        self.page_id_to_idx: Dict[str, int] = {}
    
    def _create_index(self):
        """Create FAISS index based on configuration"""
        if self.index_type == "flat":
            if self.metric == "cosine":
                index = faiss.IndexFlatIP(self.dimension)
            elif self.metric == "l2":
                index = faiss.IndexFlatL2(self.dimension)
            elif self.metric == "ip":
                index = faiss.IndexFlatIP(self.dimension)
            else:
                raise ValueError(f"Unknown metric: {self.metric}")
        
        elif self.index_type == "ivf":
            # IVF index for faster search on large datasets
            nlist = 100  # number of clusters
            quantizer = faiss.IndexFlatIP(self.dimension) if self.metric == "cosine" else faiss.IndexFlatL2(self.dimension)
            index = faiss.IndexIVFFlat(quantizer, self.dimension, nlist)
        
        elif self.index_type == "hnsw":
            # HNSW index for fast approximate search
            index = faiss.IndexHNSWFlat(self.dimension, 32)
        
        else:
            raise ValueError(f"Unknown index type: {self.index_type}")
        
        # Move to GPU if requested
        if self.use_gpu:
            res = faiss.StandardGpuResources()
            index = faiss.index_cpu_to_gpu(res, 0, index)
        
        return index
    
    def add_embeddings(
        self,
        embeddings: torch.Tensor,
        metadata: List[PageMetadata],
        texts: Optional[List[str]] = None
    ) -> None:
        """Add embeddings to the store"""
        if len(metadata) != embeddings.shape[0]:
            raise ValueError("Number of metadata items must match embeddings")
        
        # Store multi-vector embeddings for late interaction
        for i, emb in enumerate(embeddings):
            page_idx = len(self.metadata)
            self.multi_vector_embeddings.append(emb.cpu())
            self.metadata.append(metadata[i])
            
            page_id = f"{metadata[i].doc_id}_page_{metadata[i].page_num}"
            self.page_id_to_idx[page_id] = page_idx
        
        # Create max-pooled embeddings for FAISS
        max_pooled = torch.max(embeddings, dim=1)[0]
        
        if self.metric == "cosine":
            max_pooled = torch.nn.functional.normalize(max_pooled, p=2, dim=1)
        
        vectors = max_pooled.cpu().numpy().astype('float32')
        
        # Train IVF index if needed
        if self.index_type == "ivf" and not self.index.is_trained:
            self.index.train(vectors)
        
        self.index.add(vectors)
    
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        rescore_top_k: int = 100,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if len(self.metadata) == 0:
            return []
        
        # Ensure query has batch dimension
        if query_embedding.dim() == 2:
            query_embedding = query_embedding.unsqueeze(0)
        
        # Step 1: Fast retrieval using max-pooled embeddings
        query_max_pooled = torch.max(query_embedding, dim=1)[0]
        
        if self.metric == "cosine":
            query_max_pooled = torch.nn.functional.normalize(query_max_pooled, p=2, dim=1)
        
        query_vector = query_max_pooled.cpu().numpy().astype('float32')
        
        k_retrieve = min(rescore_top_k, len(self.metadata))
        distances, indices = self.index.search(query_vector, k_retrieve)
        
        # Step 2: Rescore using late interaction
        candidate_scores = []
        for idx in indices[0]:
            if idx == -1:
                continue
            
            doc_embedding = self.multi_vector_embeddings[idx]
            score = self._compute_late_interaction_score(
                query_embedding[0],
                doc_embedding
            )
            candidate_scores.append((idx, score.item()))
        
        candidate_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Prepare results
        results = []
        for idx, score in candidate_scores[:top_k]:
            result = {
                'doc_id': self.metadata[idx].doc_id,
                'page': self.metadata[idx].page_num,
                'pdf_path': self.metadata[idx].pdf_path,
                'score': score,
            }
            
            if self.metadata[idx].text_content:
                result['text'] = self.metadata[idx].text_content
            
            results.append(result)
        
        return results
    
    def _compute_late_interaction_score(
        self,
        query_emb: torch.Tensor,
        doc_emb: torch.Tensor
    ) -> torch.Tensor:
        """Compute ColBERT-style late interaction score"""
        query_emb = torch.nn.functional.normalize(query_emb, p=2, dim=-1)
        doc_emb = torch.nn.functional.normalize(doc_emb, p=2, dim=-1)
        
        similarity = torch.matmul(query_emb, doc_emb.T)
        max_sim = similarity.max(dim=1)[0]
        score = max_sim.sum()
        
        return score
    
    def clear(self) -> None:
        """Clear all data"""
        self.index.reset()
        self.metadata.clear()
        self.multi_vector_embeddings.clear()
        self.page_id_to_idx.clear()
    
    def save(self, path: Union[str, Path]) -> None:
        """Save to disk"""
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        if self.use_gpu:
            cpu_index = faiss.index_gpu_to_cpu(self.index)
            faiss.write_index(cpu_index, str(path / "faiss.index"))
        else:
            faiss.write_index(self.index, str(path / "faiss.index"))
        
        # Save data
        data = {
            'metadata': [asdict(m) for m in self.metadata],
            'multi_vector_embeddings': self.multi_vector_embeddings,
            'page_id_to_idx': self.page_id_to_idx,
            'dimension': self.dimension,
            'metric': self.metric,
            'index_type': self.index_type,
        }
        
        with open(path / "store_data.pkl", 'wb') as f:
            pickle.dump(data, f)
    
    @classmethod
    def load(cls, path: Union[str, Path], use_gpu: bool = False) -> 'FAISSVectorStore':
        """Load from disk"""
        path = Path(path)
        
        with open(path / "store_data.pkl", 'rb') as f:
            data = pickle.load(f)
        
        store = cls(
            dimension=data['dimension'],
            metric=data['metric'],
            use_gpu=use_gpu,
            index_type=data['index_type']
        )
        
        # Load FAISS index
        cpu_index = faiss.read_index(str(path / "faiss.index"))
        if use_gpu and torch.cuda.is_available():
            res = faiss.StandardGpuResources()
            store.index = faiss.index_cpu_to_gpu(res, 0, cpu_index)
        else:
            store.index = cpu_index
        
        store.metadata = [PageMetadata(**m) for m in data['metadata']]
        store.multi_vector_embeddings = data['multi_vector_embeddings']
        store.page_id_to_idx = data['page_id_to_idx']
        
        return store
    
    def __len__(self) -> int:
        return len(self.metadata)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics"""
        docs = {}
        for meta in self.metadata:
            docs[meta.doc_id] = docs.get(meta.doc_id, 0) + 1
        
        return {
            'total_pages': len(self.metadata),
            'total_documents': len(docs),
            'documents': docs,
            'dimension': self.dimension,
            'metric': self.metric,
            'use_gpu': self.use_gpu,
            'index_type': self.index_type,
            'backend': 'faiss',
        }


class HybridFAISSStore(FAISSVectorStore):
    """
    FAISS store with hybrid dense+sparse (BM25) retrieval.
    
    Example:
        >>> store = HybridFAISSStore(dimension=128)
        >>> store.add_embeddings(embeddings, metadata, texts=text_list)
        >>> results = store.search(query_embedding, query_text="search", top_k=5)
    """
    
    def __init__(self, dimension: int = 128, **kwargs):
        super().__init__(dimension, **kwargs)
        
        try:
            from rank_bm25 import BM25Okapi
            self.BM25 = BM25Okapi
            self.bm25_available = True
        except ImportError:
            self.bm25_available = False
        
        self.bm25_index = None
        self.tokenized_texts = []
    
    def add_embeddings(
        self,
        embeddings: torch.Tensor,
        metadata: List[PageMetadata],
        texts: Optional[List[str]] = None
    ) -> None:
        """Add embeddings with BM25 support"""
        super().add_embeddings(embeddings, metadata, texts)
        
        if texts and self.bm25_available:
            for text in texts:
                tokens = text.lower().split()
                self.tokenized_texts.append(tokens)
            
            if self.tokenized_texts:
                self.bm25_index = self.BM25(self.tokenized_texts)
    
    def search(
        self,
        query_embedding: torch.Tensor,
        query_text: Optional[str] = None,
        top_k: int = 5,
        dense_weight: float = 0.7,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Hybrid search combining dense and sparse"""
        dense_results = super().search(query_embedding, top_k=top_k * 2, **kwargs)
        
        if not query_text or not self.bm25_available or not self.bm25_index:
            return dense_results[:top_k]
        
        # BM25 scores
        query_tokens = query_text.lower().split()
        bm25_scores = self.bm25_index.get_scores(query_tokens)
        
        # Combine scores
        combined_scores = {}
        
        for result in dense_results:
            page_id = f"{result['doc_id']}_page_{result['page']}"
            idx = self.page_id_to_idx[page_id]
            combined_scores[idx] = dense_weight * result['score']
        
        for idx, score in enumerate(bm25_scores):
            if idx < len(self.metadata):
                combined_scores[idx] = combined_scores.get(idx, 0) + (1 - dense_weight) * score
        
        sorted_indices = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        
        results = []
        for idx, score in sorted_indices[:top_k]:
            result = {
                'doc_id': self.metadata[idx].doc_id,
                'page': self.metadata[idx].page_num,
                'pdf_path': self.metadata[idx].pdf_path,
                'score': score,
            }
            
            if self.metadata[idx].text_content:
                result['text'] = self.metadata[idx].text_content
            
            results.append(result)
        
        return results