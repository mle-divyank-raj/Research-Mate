# ============================================================================
# colpali_rag/stores/chroma_store.py
# ============================================================================

"""
Chroma vector store implementation
"""
import torch
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import uuid

from . import BaseVectorStore, PageMetadata

class ChromaVectorStore(BaseVectorStore):
    """
    ChromaDB-based vector store.
    
    Example:
        >>> store = ChromaVectorStore(
        >>>     collection_name="my_docs",
        >>>     persist_directory="./chroma_db"
        >>> )
    """
    
    def __init__(
        self,
        collection_name: str = "colpali_docs",
        persist_directory: Optional[str] = None,
        **kwargs
    ):
        try:
            import chromadb
        except ImportError:
            raise ImportError(
                "chromadb required. Install: pip install chromadb"
            )
        
        self.collection_name = collection_name
        
        if persist_directory:
            self.client = chromadb.PersistentClient(path=persist_directory)
        else:
            self.client = chromadb.Client()
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        self.metadata_list: List[PageMetadata] = []
    
    def add_embeddings(
        self,
        embeddings: torch.Tensor,
        metadata: List[PageMetadata],
        texts: Optional[List[str]] = None
    ) -> None:
        """Add to Chroma"""
        max_pooled = torch.max(embeddings, dim=1)[0]
        vectors = max_pooled.cpu().numpy()
        
        ids = []
        embeddings_list = []
        metadatas = []
        documents = texts or [""] * len(metadata)
        
        for i, (vec, meta, doc) in enumerate(zip(vectors, metadata, documents)):
            ids.append(f"{meta.doc_id}_page_{meta.page_num}")
            embeddings_list.append(vec.tolist())
            metadatas.append({
                'doc_id': meta.doc_id,
                'page_num': meta.page_num,
                'pdf_path': meta.pdf_path,
            })
            self.metadata_list.append(meta)
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings_list,
            metadatas=metadatas,
            documents=documents
        )
    
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search Chroma"""
        if query_embedding.dim() == 3:
            query_embedding = torch.max(query_embedding, dim=1)[0]
        
        query_vector = query_embedding.squeeze(0).cpu().numpy().tolist()
        
        results = self.collection.query(
            query_embeddings=[query_vector],
            n_results=top_k
        )
        
        output = []
        for i in range(len(results['ids'][0])):
            meta = results['metadatas'][0][i]
            output.append({
                'doc_id': meta['doc_id'],
                'page': meta['page_num'],
                'pdf_path': meta['pdf_path'],
                'score': 1.0 - results['distances'][0][i],  # Convert distance to similarity
                'text': results['documents'][0][i] if results['documents'] else '',
            })
        
        return output
    
    def clear(self) -> None:
        """Clear collection"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        self.metadata_list.clear()
    
    def save(self, path: Union[str, Path]) -> None:
        """Chroma persists automatically"""
        pass
    
    @classmethod
    def load(cls, path: Union[str, Path]) -> 'ChromaVectorStore':
        """Load from Chroma"""
        return cls(persist_directory=str(path))
    
    def __len__(self) -> int:
        return self.collection.count()
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            'total_pages': self.collection.count(),
            'backend': 'chroma',
            'collection': self.collection_name,
        }
