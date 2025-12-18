# ============================================================================
# colpali_rag/models/siglip_model.py
# ============================================================================

"""
SigLIP model implementation
"""

import torch
from typing import List, Union
from PIL import Image

from . import BaseEmbeddingModel

class SigLIPModel(BaseEmbeddingModel):
    """
    SigLIP embedding model.
    
    Example:
        >>> model = SigLIPModel(model_name="google/siglip-base-patch16-224")
    """
    
    def __init__(
        self,
        model_name: str = "google/siglip-base-patch16-224",
        device: str = None
    ):
        try:
            from transformers import AutoModel, AutoProcessor
        except ImportError:
            raise ImportError(
                "transformers required. Install: pip install transformers"
            )
        
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        
        self.model = AutoModel.from_pretrained(model_name).to(self._device).eval()
        self.processor = AutoProcessor.from_pretrained(model_name)
        self.model_name = model_name
    
    def encode_images(
        self,
        images: List[Image.Image],
        batch_size: int = 32
    ) -> torch.Tensor:
        """Encode images"""
        embeddings = []
        
        for i in range(0, len(images), batch_size):
            batch = images[i:i + batch_size]
            inputs = self.processor(images=batch, return_tensors="pt").to(self._device)
            
            with torch.no_grad():
                outputs = self.model.get_image_features(**inputs)
                outputs = outputs / outputs.norm(p=2, dim=-1, keepdim=True)
                embeddings.append(outputs.cpu())
        
        return torch.cat(embeddings, dim=0).unsqueeze(1)
    
    def encode_text(
        self,
        text: Union[str, List[str]]
    ) -> torch.Tensor:
        """Encode text"""
        if isinstance(text, str):
            text = [text]
        
        inputs = self.processor(text=text, return_tensors="pt", padding=True).to(self._device)
        
        with torch.no_grad():
            outputs = self.model.get_text_features(**inputs)
            outputs = outputs / outputs.norm(p=2, dim=-1, keepdim=True)
        
        return outputs.cpu().unsqueeze(1)
    
    def get_dimension(self) -> int:
        return self.model.config.vision_config.hidden_size
    
    def get_device(self) -> str:
        return self._device
    
    def to(self, device: str) -> 'SigLIPModel':
        self._device = device
        self.model = self.model.to(device)
        return self