from pathlib import Path
from xml.parsers.expat import model
import requests
import torch
from PIL import Image
from typing import List, Union
from transformers import ColQwen2ForRetrieval, ColQwen2Processor
from transformers.utils.import_utils import is_flash_attn_2_available

from . import BaseEmbeddingModel, PageEmbedding, PageGenerator

class ColQwen2Model(BaseEmbeddingModel):
    """
    ColQwen2 embedding model for images and text.
    
    Example:
        >>> model = ColQwen2Model(model_name="vidore/colqwen2-v1.0-hf")
    """
    
    def __init__(
        self,
        model_name: str = "vidore/colqwen2-v1.0-hf",
        device: str = None,
        torch_dtype: torch.dtype = torch.float16
    ):
        
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._torch_dtype = torch_dtype or (torch.float16 if self._device == "cuda" else torch.float32)
        self.model = ColQwen2ForRetrieval.from_pretrained(
        model_name,
        dtype=torch.float32,
        device_map="cpu",  # "cpu", "cuda", "xpu" or "mps" for Apple Silicon
        attn_implementation="sdpa" #"flash_attention_2" if is_flash_attn_2_available() else "sdpa",
        )
        MAX_PIXELS = 1280 * 28 * 28 
        MIN_PIXELS = 256 * 28 * 28
        self.processor = ColQwen2Processor.from_pretrained(model_name , min_pixels = MIN_PIXELS, max_pixels = MAX_PIXELS)
        self.model_name = model_name
        
    def encode_images(
        self,
        file_name: str,
        images_path: str,
        batch_size: int = 4
    ) -> List[PageEmbedding]:
        """Encode images to embeddings"""
        page_embeddings = []
        page_generator = PageGenerator(file_name, pages_folder=images_path)
        while True:
            batch = [next(page_generator, None) for _ in range(batch_size)]
            batch = [p for p in batch if p is not None]
            if not batch: break
            images = [p.image for p in batch]
            input_images = self.processor(images=images, return_tensors="pt").to(self.model.device)
            with torch.no_grad():
                image_embeddings = self.model(**input_images).embeddings

            for page, embedding in zip(batch, image_embeddings):
                page.embedding = embedding
                page_embeddings.append(page)
        return page_embeddings  # List[PageEmbedding]
    
    def encode_text(
        self,
        text: Union[str, List[str]]
    ) -> torch.Tensor:
        """Encode text to embeddings"""
        if isinstance(text, str):
            texts = [text]
        else:
            texts = text
        
        input_texts = self.processor(text=texts, return_tensors="pt", padding=True).to(self.model.device)
        with torch.no_grad():
            text_embeddings = self.model(**input_texts).embeddings
        return text_embeddings  # (n_texts, dim)
    
    def get_dimension(self) -> int:
        """Return embedding dimension if available, else default 1024"""
        # Try common config attributes then fallback
        try:
            cfg = getattr(self.model, 'config', None)
            if cfg is not None:
                if hasattr(cfg, 'image_seq_length'):
                    return int(getattr(cfg, 'image_seq_length'))
        except Exception:
            pass
        return 128

    def get_device(self) -> str:
        return self._device