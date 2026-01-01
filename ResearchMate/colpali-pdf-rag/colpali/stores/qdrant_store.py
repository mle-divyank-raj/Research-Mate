
"""
colpali_rag/stores/qdrant_store.py
Qdrant vector store implementation
"""

import torch
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import uuid
import logging
from ..models import PageEmbedding
from . import BaseVectorStore, PageMetadata


class QdrantVectorStore(BaseVectorStore):
    """
    Qdrant-based vector store.
    
    Features:
    - Cloud and local deployment
    - Filtering and payload support
    - Scalable and production-ready
    
    Example:
        >>> store = QdrantVectorStore(
        >>>     collection_name="my_docs",
        >>>     dimension=128,
        >>>     url="http://localhost:6333"
        >>> )
        >>> store.add_embeddings(embeddings, metadata)
    """
    
    def __init__(
        self,
        collection_name: str = "colpali_docs",
        dimension: int = 128,
        url: Optional[str] = None,
        api_key: Optional[str] = None,
        path: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize Qdrant store.
        
        Args:
            collection_name: Collection name
            dimension: Embedding dimension
            url: Qdrant server URL (for remote)
            api_key: API key for Qdrant Cloud
            path: Local path for embedded Qdrant
            **kwargs: Additional Qdrant client parameters
        """
        try:
            from qdrant_client import QdrantClient, models
            from qdrant_client.models import Distance, VectorParams, PointStruct
        except ImportError:
            raise ImportError(
                "qdrant-client required. Install: pip install qdrant-client"
            )
        
        self.collection_name = collection_name
        self.dimension = dimension
        self.PointStruct = PointStruct
        
        # Initialize client
        if url:
            self.client = QdrantClient(url=url, api_key=api_key, **kwargs)
        elif path:
            self.client = QdrantClient(path=path, **kwargs)
        else:
            self.client = QdrantClient(":memory:")
        
        # Create collection if it doesn't exist
        try:
            self.client.get_collection(collection_name)
        except:
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=dimension,
                    distance=Distance.COSINE,
                    multivector_config=models.MultiVectorConfig(
                        comparator=models.MultiVectorComparator.MAX_SIM
                    ),
                    on_disk=True
                ),
            )
        self.point_id_counter = 0
    
    def add_embeddings(
        self,
        embeddings: List[PageEmbedding],
        batch_size: int = 5
    ) -> None:
        """
        Add embeddings to Qdrant in batches to avoid connection timeouts.
        
        Args:
            embeddings: List of PageEmbedding objects
            batch_size: Number of embeddings to upload per batch (default: 5)
        """
        # Process embeddings in batches
        for batch_start in range(0, len(embeddings), batch_size):
            batch_end = min(batch_start + batch_size, len(embeddings))
            batch = embeddings[batch_start:batch_end]
            
            points = []
            for page_emb in batch:
                point_id = str(uuid.uuid4())
                payload = {
                    'doc_id': page_emb.pdf_name,
                    'page_num': page_emb.page_number,
                    'page_path': page_emb.page_path
                }
                
                points.append(
                    self.PointStruct(
                        id=point_id,
                        vector=page_emb.embedding,
                        payload=payload
                    )
                )
            
            # Upsert this batch
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            logging.getLogger(__name__).info(
                f"Uploaded {batch_end}/{len(embeddings)} embeddings to Qdrant"
            )
    
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        filter_dict: Optional[Dict] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search Qdrant"""
        if query_embedding.dim() == 3:
            query_embedding = torch.max(query_embedding, dim=1)[0]
        
        query_embedding = torch.nn.functional.normalize(query_embedding, p=2, dim=1)
        query_vector = query_embedding.squeeze(0).cpu().numpy().tolist()
        
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
            query_filter=filter_dict
            ,
            with_payload=True
        )
        
        output = []
        for result in results:
            # Safely extract payload from different result shapes
            if hasattr(result, 'payload'):
                payload = result.payload or {}
            elif isinstance(result, dict):
                payload = result.get('payload', {}) or {}
            else:
                payload = {}

            # Normalize common payload keys
            doc_id = payload.get('doc_id') or payload.get('document') or payload.get('doc') or payload.get('filename')
            page_num = payload.get('page_num') or payload.get('page') or payload.get('pageNumber') or payload.get('p')
            pdf_path = payload.get('pdf_path') or payload.get('pdf') or payload.get('document')
            text_content = payload.get('text_content') or payload.get('text') or payload.get('content') or ""
            page_path = payload.get('page_path') or payload.get('page') or payload.get('pagePath') or ""
            if doc_id is None or page_num is None:
                logging.getLogger(__name__).warning(
                    "Qdrant search result missing expected payload keys. payload keys: %s",
                    list(payload.keys())
                )

            output.append({
                'doc_id': doc_id,
                'page': page_num,
                'pdf_path': pdf_path,
                'page_path': page_path,
                'score': getattr(result, 'score', None),
                'text': text_content,
                'raw_payload': payload,
            })
        
        return output
    
    def clear(self) -> None:
        """Clear collection"""
        self.client.delete_collection(self.collection_name)
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config={'size': self.dimension, 'distance': 'Cosine'}
        )
        self.metadata_list.clear()
    
    def save(self, path: Union[str, Path]) -> None:
        """Qdrant handles persistence automatically"""
        pass
    
    @classmethod
    def load(cls, path: Union[str, Path]) -> 'QdrantVectorStore':
        """Load from Qdrant"""
        # Qdrant stores persistently, just reconnect
        return cls(path=str(path))
    
    def __len__(self) -> int:
        info = self.client.get_collection(self.collection_name)
        return info.points_count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get stats"""
        info = self.client.get_collection(self.collection_name)
        return {
            'total_pages': info.points_count,
            'dimension': self.dimension,
            'backend': 'qdrant',
            'collection': self.collection_name,
        }
