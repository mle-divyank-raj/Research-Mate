"""
colpali_rag/models/__init__.py
Configurable embedding model system
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Union, Any
import torch
from PIL import Image
from pathlib import Path

class PageEmbedding:
    """
    Represents an embedding for a document page.
    
    Attributes:
        page_number: Page number in the document
        embedding: Embedding tensor
        metadata: Optional metadata dictionary
    """
    
    def __init__(
        self,
        pdf_name: str,
        page_number: int,
        page_path: str,
        metadata: Optional[dict] = None
    ):
        self.pdf_name = pdf_name
        self.page_number = page_number
        self.page_path = page_path
        self.image = Image.open(page_path).convert("RGB")
        self.metadata = metadata or {}
        self.embedding = None
    
class PageGenerator:
    """
    Generator for document pages with embeddings.
    
    Example:
        >>> for page in PageGenerator(pages):
        >>>     process(page)
    """
    
    def __init__(self, file_name: str ,pages_folder: str):
        self.pages_folder = pages_folder
        page_files = sorted(Path(pages_folder).glob("*"))
        self.pages = [PageEmbedding(file_name, int(Path(page_file_path).stem), str(page_file_path), None) for page_file_path in page_files]
        self.index = 0
    
    def __iter__(self):
        return self
    
    def __next__(self) -> PageEmbedding:
        if self.index < len(self.pages):
            page = self.pages[self.index]
            self.index += 1
            return page
        else:
            raise StopIteration


class BaseEmbeddingModel(ABC):
    """
    Abstract base class for embedding models.
    
    Implement this to create custom embedding model integrations.
    
    Example:
        >>> class MyEmbeddingModel(BaseEmbeddingModel):
        >>>     def encode_images(self, images):
        >>>         # Your implementation
        >>>         return embeddings
        >>>     
        >>>     def encode_text(self, text):
        >>>         # Your implementation
        >>>         return embedding
    """
    
    @abstractmethod
    def encode_images(
        self,
        file_name: str,
        images_path: str,
        batch_size: int = 4
    ) -> List[PageEmbedding]:
        """
        Encode images to embeddings.
        
        Args:
            images: List of PIL images
            batch_size: Batch size for processing
            
        Returns:
            List of PageEmbedding objects
        """
        pass
    
    @abstractmethod
    def encode_text(
        self,
        text: Union[str, List[str]]
    ) -> torch.Tensor:
        """
        Encode text query to embedding.
        
        Args:
            text: Single text or list of texts
            
        Returns:
            Embedding tensor of shape (n_texts, n_tokens, dim) or (n_texts, dim)
        """
        pass
    
    @abstractmethod
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        pass
    
    @abstractmethod
    def get_device(self) -> str:
        """Get device (cuda/cpu)"""
        pass
    
    def to(self, device: str) -> 'BaseEmbeddingModel':
        """Move model to device"""
        return self


class EmbeddingModelFactory:
    """
    Factory for creating embedding model instances.
    
    Example:
        >>> # Use built-in model
        >>> model = EmbeddingModelFactory.create("colqwen2")
        >>> 
        >>> # Register custom model
        >>> EmbeddingModelFactory.register("custom", MyModel)
        >>> model = EmbeddingModelFactory.create("custom")
    """
    
    _models: dict = {}
    
    @classmethod
    def register(cls, name: str, model_class: type):
        """
        Register an embedding model.
        
        Args:
            name: Model name
            model_class: Model class (must inherit from BaseEmbeddingModel)
        """
        if not issubclass(model_class, BaseEmbeddingModel):
            raise TypeError(
                f"Model must inherit from BaseEmbeddingModel, got {model_class}"
            )
        cls._models[name] = model_class
    
    @classmethod
    def create(cls, model_type: str, **kwargs) -> BaseEmbeddingModel:
        """
        Create an embedding model instance.
        
        Args:
            model_type: Model type (colqwen2, colpali, clip, custom, etc.)
            **kwargs: Model-specific initialization parameters
            
        Returns:
            Initialized embedding model
        """
        if model_type not in cls._models:
            available = ", ".join(cls._models.keys())
            raise ValueError(
                f"Unknown model type '{model_type}'. Available: {available}"
            )
        
        model_class = cls._models[model_type]
        return model_class(**kwargs)
    
    @classmethod
    def list_models(cls) -> List[str]:
        """List all registered models"""
        return list(cls._models.keys())
    
    @classmethod
    def get_model_info(cls, model_type: str) -> dict:
        """Get information about a model"""
        if model_type not in cls._models:
            raise ValueError(f"Unknown model: {model_type}")
        
        model_class = cls._models[model_type]
        return {
            "name": model_type,
            "class": model_class.__name__,
            "description": model_class.__doc__.strip() if model_class.__doc__ else "",
        }


# Import and register built-in models
from .colapli_model import ColPaliModel
from .colqwen2_model import ColQwen2Model
from .clip_model import CLIPModel
from .siglip_model import SigLIPModel

EmbeddingModelFactory.register("colpali", ColPaliModel)
EmbeddingModelFactory.register("colqwen2", ColQwen2Model)
EmbeddingModelFactory.register("clip", CLIPModel)
EmbeddingModelFactory.register("siglip", SigLIPModel)


# Convenience function
def create_embedding_model(model_type: str = "colqwen2", **kwargs) -> BaseEmbeddingModel:
    """Quick setup for embedding model"""
    return EmbeddingModelFactory.create(model_type, **kwargs)


__all__ = [
    "BaseEmbeddingModel",
    "EmbeddingModelFactory",
    "ColPaliModel",
    "ColQwen2Model",
    "CLIPModel",
    "SigLIPModel",
    "create_embedding_model",
    "PageEmbedding",
    "PageGenerator",
]