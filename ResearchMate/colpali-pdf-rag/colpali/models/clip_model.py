# ============================================================================
# colpali_rag/models/clip_model.py
# ============================================================================

"""
CLIP model implementation
"""

import torch
from typing import List, Union
from PIL import Image

from . import BaseEmbeddingModel

class CLIPModel(BaseEmbeddingModel):
    """
    CLIP embedding model for images and text.
    
    Example:
        >>> model = CLIPModel(model_name="openai/clip-vit-large-patch14")
    """
    
    def __init__(
        self,
        model_name: str = "openai/clip-vit-large-patch14",
        device: str = None
    ):
        try:
            from transformers import CLIPModel as HFCLIPModel, CLIPProcessor
        except ImportError:
            raise ImportError(
                "transformers required. Install: pip install transformers"
            )
        
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        
        self.model = HFCLIPModel.from_pretrained(model_name).to(self._device).eval()
        self.processor = CLIPProcessor.from_pretrained(model_name)
        self.model_name = model_name
    
    def encode_images(
        self,
        images: List[Image.Image],
        batch_size: int = 32
    ) -> torch.Tensor:
        """Encode images to single-vector embeddings"""
        embeddings = []
        
        for i in range(0, len(images), batch_size):
            batch = images[i:i + batch_size]
            inputs = self.processor(images=batch, return_tensors="pt").to(self._device)
            
            with torch.no_grad():
                image_features = self.model.get_image_features(**inputs)
                # Normalize
                image_features = image_features / image_features.norm(p=2, dim=-1, keepdim=True)
                embeddings.append(image_features.cpu())
        
        return torch.cat(embeddings, dim=0).unsqueeze(1)  # Add token dimension for consistency
    
    def encode_text(
        self,
        text: Union[str, List[str]]
    ) -> torch.Tensor:
        """Encode text to embeddings"""
        if isinstance(text, str):
            text = [text]
        
        inputs = self.processor(text=text, return_tensors="pt", padding=True).to(self._device)
        
        with torch.no_grad():
            text_features = self.model.get_text_features(**inputs)
            text_features = text_features / text_features.norm(p=2, dim=-1, keepdim=True)
        
        return text_features.cpu().unsqueeze(1)  # Add token dimension
    
    def get_dimension(self) -> int:
        return self.model.config.projection_dim
    
    def get_device(self) -> str:
        return self._device
    
    def to(self, device: str) -> 'CLIPModel':
        self._device = device
        self.model = self.model.to(device)
        return self

