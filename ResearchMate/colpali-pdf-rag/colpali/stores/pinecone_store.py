# ============================================================================
# colpali_rag/stores/pinecone_store.py
# ============================================================================

"""
Pinecone vector store implementation
"""
import torch
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import uuid

from . import BaseVectorStore, PageMetadata

class PineconeVectorStore(BaseVectorStore):
    """
    Pinecone-based vector store.
    
    Example:
        >>> store = PineconeVectorStore(
        >>>     index_name="colpali-docs",
        >>>     dimension=128,
        >>>     api_key="your-api-key",
        >>>     environment="us-west1-gcp"
        >>> )
    """
    
    def __init__(
        self,
        index_name: str = "colpali-docs",
        dimension: int = 128,
        api_key: Optional[str] = None,
        environment: Optional[str] = None,
        **kwargs
    ):
        try:
            import pinecone
        except ImportError:
            raise ImportError(
                "pinecone-client required. Install: pip install pinecone-client"
            )
        
        import os
        
        self.index_name = index_name
        self.dimension = dimension
        
        # Initialize Pinecone
        api_key = api_key or os.getenv("PINECONE_API_KEY")
        environment = environment or os.getenv("PINECONE_ENVIRONMENT")
        
        if not api_key or not environment:
            raise ValueError("Pinecone API key and environment required")
        
        pinecone.init(api_key=api_key, environment=environment)
        
        # Create index if it doesn't exist
        if index_name not in pinecone.list_indexes():
            pinecone.create_index(
                name=index_name,
                dimension=dimension,
                metric="cosine"
            )
        
        self.index = pinecone.Index(index_name)
        self.metadata_list: List[PageMetadata] = []
    
    def add_embeddings(
        self,
        embeddings: torch.Tensor,
        metadata: List[PageMetadata],
        texts: Optional[List[str]] = None
    ) -> None:
        """Add to Pinecone"""
        max_pooled = torch.max(embeddings, dim=1)[0]
        max_pooled = torch.nn.functional.normalize(max_pooled, p=2, dim=1)
        vectors = max_pooled.cpu().numpy()
        
        vectors_to_upsert = []
        for i, (vec, meta) in enumerate(zip(vectors, metadata)):
            vector_id = f"{meta.doc_id}_page_{meta.page_num}"
            vector_metadata = {
                'doc_id': meta.doc_id,
                'page_num': meta.page_num,
                'pdf_path': meta.pdf_path,
                'text_content': meta.text_content or "",
            }
            
            vectors_to_upsert.append({
                'id': vector_id,
                'values': vec.tolist(),
                'metadata': vector_metadata
            })
            self.metadata_list.append(meta)
        
        # Upsert in batches
        batch_size = 100
        for i in range(0, len(vectors_to_upsert), batch_size):
            batch = vectors_to_upsert[i:i + batch_size]
            self.index.upsert(vectors=batch)
    
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        filter_dict: Optional[Dict] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search Pinecone"""
        if query_embedding.dim() == 3:
            query_embedding = torch.max(query_embedding, dim=1)[0]
        
        query_embedding = torch.nn.functional.normalize(query_embedding, p=2, dim=1)
        query_vector = query_embedding.squeeze(0).cpu().numpy().tolist()
        
        results = self.index.query(
            vector=query_vector,
            top_k=top_k,
            filter=filter_dict,
            include_metadata=True
        )
        
        output = []
        for match in results['matches']:
            meta = match['metadata']
            output.append({
                'doc_id': meta['doc_id'],
                'page': meta['page_num'],
                'pdf_path': meta['pdf_path'],
                'score': match['score'],
                'text': meta.get('text_content', ''),
            })
        
        return output
    
    def clear(self) -> None:
        """Clear index"""
        self.index.delete(delete_all=True)
        self.metadata_list.clear()
    
    def save(self, path: Union[str, Path]) -> None:
        """Pinecone is cloud-hosted, no local save needed"""
        pass
    
    @classmethod
    def load(cls, path: Union[str, Path]) -> 'PineconeVectorStore':
        """Load from Pinecone"""
        # Just reconnect to existing index
        raise NotImplementedError("Use constructor to connect to existing Pinecone index")
    
    def __len__(self) -> int:
        stats = self.index.describe_index_stats()
        return stats['total_vector_count']
    
    def get_stats(self) -> Dict[str, Any]:
        stats = self.index.describe_index_stats()
        return {
            'total_pages': stats['total_vector_count'],
            'dimension': self.dimension,
            'backend': 'pinecone',
            'index': self.index_name,
        }