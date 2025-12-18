"""
colpali_rag/stores/__init__.py
Configurable vector store system supporting multiple backends
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
import torch
from pathlib import Path
from ..models import PageEmbedding
@dataclass
class PageMetadata:
    """Metadata for a page in the vector store"""
    doc_id: str
    page_num: int
    pdf_path: str
    text_content: Optional[str] = None
    image_path: Optional[str] = None


class BaseVectorStore(ABC):
    """
    Abstract base class for vector stores.
    
    Implement this to create custom vector store backends.
    
    Example:
        >>> class MyVectorStore(BaseVectorStore):
        >>>     def add_embeddings(self, embeddings, metadata):
        >>>         # Your implementation
        >>>         pass
        >>>     
        >>>     def search(self, query_embedding, top_k):
        >>>         # Your implementation
        >>>         return results
    """
    
    @abstractmethod
    def add_embeddings(
        self,
        embeddings: List[PageEmbedding]
    ) -> None:
        """
        Add embeddings to the store.
        
        Args:
            embeddings: List of PageEmbedding objects
            metadata: List of page metadata
            texts: Optional text content for hybrid search
        """
        pass
    
    @abstractmethod
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding tensor
            top_k: Number of results to return
            **kwargs: Additional search parameters
            
        Returns:
            List of results with metadata and scores
        """
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Clear all stored data"""
        pass
    
    @abstractmethod
    def save(self, path: Union[str, Path]) -> None:
        """Save store to disk"""
        pass
    
    @classmethod
    @abstractmethod
    def load(cls, path: Union[str, Path]) -> 'BaseVectorStore':
        """Load store from disk"""
        pass
    
    @abstractmethod
    def __len__(self) -> int:
        """Return number of stored items"""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the store"""
        pass


class VectorStoreFactory:
    """
    Factory for creating vector store instances.
    
    Example:
        >>> # Use built-in store
        >>> store = VectorStoreFactory.create("faiss", dimension=128)
        >>> 
        >>> # Register custom store
        >>> VectorStoreFactory.register("custom", MyVectorStore)
        >>> store = VectorStoreFactory.create("custom", dimension=128)
    """
    
    _stores: Dict[str, type] = {}
    
    @classmethod
    def register(cls, name: str, store_class: type):
        """
        Register a vector store implementation.
        
        Args:
            name: Store name
            store_class: Store class (must inherit from BaseVectorStore)
        """
        if not issubclass(store_class, BaseVectorStore):
            raise TypeError(
                f"Store must inherit from BaseVectorStore, got {store_class}"
            )
        cls._stores[name] = store_class
    
    @classmethod
    def create(cls, store_type: str, **kwargs) -> BaseVectorStore:
        """
        Create a vector store instance.
        
        Args:
            store_type: Store type (faiss, qdrant, chroma, etc.)
            **kwargs: Store-specific initialization parameters
            
        Returns:
            Initialized vector store
        """
        if store_type not in cls._stores:
            available = ", ".join(cls._stores.keys())
            raise ValueError(
                f"Unknown store type '{store_type}'. Available: {available}"
            )
        
        store_class = cls._stores[store_type]
        return store_class(**kwargs)
    
    @classmethod
    def list_stores(cls) -> List[str]:
        """List all registered stores"""
        return list(cls._stores.keys())
    
    @classmethod
    def get_store_info(cls, store_type: str) -> Dict[str, Any]:
        """Get information about a store"""
        if store_type not in cls._stores:
            raise ValueError(f"Unknown store: {store_type}")
        
        store_class = cls._stores[store_type]
        return {
            "name": store_type,
            "class": store_class.__name__,
            "description": store_class.__doc__.strip() if store_class.__doc__ else "",
        }


# Import and register built-in stores
#from .faiss_store import FAISSVectorStore, HybridFAISSStore
from .qdrant_store import QdrantVectorStore
from .chroma_store import ChromaVectorStore
from .pinecone_store import PineconeVectorStore
from .weaviate_store import WeaviateVectorStore

#VectorStoreFactory.register("faiss", FAISSVectorStore)
#VectorStoreFactory.register("faiss_hybrid", HybridFAISSStore)
VectorStoreFactory.register("qdrant", QdrantVectorStore)
VectorStoreFactory.register("chroma", ChromaVectorStore)
VectorStoreFactory.register("pinecone", PineconeVectorStore)
VectorStoreFactory.register("weaviate", WeaviateVectorStore)


# Convenience functions
def create_vector_store(store_type: str = "faiss", **kwargs) -> BaseVectorStore:
    """Quick setup for vector store"""
    return VectorStoreFactory.create(store_type, **kwargs)


__all__ = [
    "BaseVectorStore",
    "VectorStoreFactory",
    "PageMetadata",
    #"FAISSVectorStore",
    #"HybridFAISSStore",
    "QdrantVectorStore",
    "ChromaVectorStore",
    "PineconeVectorStore",
    "WeaviateVectorStore",
    "create_vector_store",
]