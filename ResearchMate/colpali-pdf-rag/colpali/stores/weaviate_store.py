# ============================================================================
# colpali_rag/stores/weaviate_store.py
# ============================================================================

"""
Weaviate vector store implementation
"""
import torch
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import uuid

from . import BaseVectorStore, PageMetadata

class WeaviateVectorStore(BaseVectorStore):
    """
    Weaviate-based vector store.
    
    Example:
        >>> store = WeaviateVectorStore(
        >>>     class_name="ColPaliDoc",
        >>>     url="http://localhost:8080"
        >>> )
    """
    
    def __init__(
        self,
        class_name: str = "ColPaliDoc",
        url: str = "http://localhost:8080",
        api_key: Optional[str] = None,
        **kwargs
    ):
        try:
            import weaviate
        except ImportError:
            raise ImportError(
                "weaviate-client required. Install: pip install weaviate-client"
            )
        
        self.class_name = class_name
        
        # Initialize client
        if api_key:
            self.client = weaviate.Client(
                url=url,
                auth_client_secret=weaviate.AuthApiKey(api_key=api_key)
            )
        else:
            self.client = weaviate.Client(url=url)
        
        # Create schema if it doesn't exist
        self._create_schema()
        
        self.metadata_list: List[PageMetadata] = []
    
    def _create_schema(self):
        """Create Weaviate schema"""
        schema = {
            "class": self.class_name,
            "vectorizer": "none",  # We provide our own vectors
            "properties": [
                {"name": "doc_id", "dataType": ["string"]},
                {"name": "page_num", "dataType": ["int"]},
                {"name": "pdf_path", "dataType": ["string"]},
                {"name": "text_content", "dataType": ["text"]},
            ]
        }
        
        try:
            self.client.schema.create_class(schema)
        except:
            pass  # Class already exists
    
    def add_embeddings(
        self,
        embeddings: torch.Tensor,
        metadata: List[PageMetadata],
        texts: Optional[List[str]] = None
    ) -> None:
        """Add to Weaviate"""
        max_pooled = torch.max(embeddings, dim=1)[0]
        vectors = max_pooled.cpu().numpy()
        
        with self.client.batch as batch:
            for i, (vec, meta) in enumerate(zip(vectors, metadata)):
                properties = {
                    "doc_id": meta.doc_id,
                    "page_num": meta.page_num,
                    "pdf_path": meta.pdf_path,
                    "text_content": meta.text_content or "",
                }
                
                batch.add_data_object(
                    properties,
                    self.class_name,
                    vector=vec.tolist()
                )
                self.metadata_list.append(meta)
    
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search Weaviate"""
        if query_embedding.dim() == 3:
            query_embedding = torch.max(query_embedding, dim=1)[0]
        
        query_vector = query_embedding.squeeze(0).cpu().numpy().tolist()
        
        results = (
            self.client.query
            .get(self.class_name, ["doc_id", "page_num", "pdf_path", "text_content"])
            .with_near_vector({"vector": query_vector})
            .with_limit(top_k)
            .with_additional(["distance"])
            .do()
        )
        
        output = []
        if results and 'data' in results and 'Get' in results['data']:
            for item in results['data']['Get'][self.class_name]:
                output.append({
                    'doc_id': item['doc_id'],
                    'page': item['page_num'],
                    'pdf_path': item['pdf_path'],
                    'score': 1.0 - item['_additional']['distance'],
                    'text': item.get('text_content', ''),
                })
        
        return output
    
    def clear(self) -> None:
        """Clear all objects"""
        self.client.schema.delete_class(self.class_name)
        self._create_schema()
        self.metadata_list.clear()
    
    def save(self, path: Union[str, Path]) -> None:
        """Weaviate persists automatically"""
        pass
    
    @classmethod
    def load(cls, path: Union[str, Path]) -> 'WeaviateVectorStore':
        """Load from Weaviate"""
        raise NotImplementedError("Use constructor to connect to existing Weaviate instance")
    
    def __len__(self) -> int:
        result = (
            self.client.query
            .aggregate(self.class_name)
            .with_meta_count()
            .do()
        )
        return result['data']['Aggregate'][self.class_name][0]['meta']['count']
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            'total_pages': len(self),
            'backend': 'weaviate',
            'class': self.class_name,
        }