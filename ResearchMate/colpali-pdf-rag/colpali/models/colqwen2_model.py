from pathlib import Path
from xml.parsers.expat import model
import requests
import logging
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
        torch_dtype: torch.dtype = torch.float16,
        use_fast_processor: bool = True,
    ):
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        # prefer float16 on CUDA, float32 on CPU
        self._torch_dtype = torch_dtype or (torch.float16 if self._device == "cuda" else torch.float32)

        # Build from_pretrained kwargs that are safe for CPU vs GPU
        # use 'dtype' (preferred) instead of deprecated 'torch_dtype'
        from_pretrained_kwargs = {
            "dtype": self._torch_dtype,
            "device_map": "auto" if self._device == "cuda" else "cpu",
            "low_cpu_mem_usage": True,
        }

        # Choose attention implementation only when running on CUDA
        if is_flash_attn_2_available() and self._device == "cuda":
            from_pretrained_kwargs["attn_implementation"] = "flash_attention_2"
        else:
            from_pretrained_kwargs["attn_implementation"] = "sdpa"

        # Load model with safer defaults for GPU/CPU
        try:
            self.model = ColQwen2ForRetrieval.from_pretrained(model_name, **from_pretrained_kwargs)
        except Exception:
            # Fallback: try without torch_dtype if HF throws for incompatible dtype
            self.model = ColQwen2ForRetrieval.from_pretrained(model_name, device_map=from_pretrained_kwargs.get("device_map"))

        # If CUDA is requested, ensure model parameters are moved to GPU when possible
        if self._device == "cuda":
            try:
                # If model was loaded with device_map/accelerate this may be a no-op
                self.model.to("cuda")
                logging.getLogger(__name__).info("Moved ColQwen2 model to CUDA")
            except Exception as e:
                logging.getLogger(__name__).warning("Failed to move model to CUDA: %s", e)

        MAX_PIXELS = 1280 * 28 * 28 
        MIN_PIXELS = 256 * 28 * 28
        # allow selecting fast vs slow processor to match checkpoint behavior
        self._use_fast_processor = use_fast_processor
        self.processor = ColQwen2Processor.from_pretrained(
            model_name,
            use_fast=self._use_fast_processor,
        )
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

            input_images = self.processor(images=images, return_tensors="pt")
            # Move tensors to the device where the model parameters live
            try:
                model_device = next(self.model.parameters()).device
            except Exception:
                model_device = torch.device(self._device)

            # input_images may be a BatchEncoding (has .to) or dict of tensors
            if hasattr(input_images, "to"):
                input_images = input_images.to(model_device)
            else:
                input_images = {k: v.to(model_device) for k, v in input_images.items()}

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
        
        input_texts = self.processor(text=texts, return_tensors="pt", padding=True)
        try:
            model_device = next(self.model.parameters()).device
        except Exception:
            model_device = torch.device(self._device)

        if hasattr(input_texts, "to"):
            input_texts = input_texts.to(model_device)
        else:
            input_texts = {k: v.to(model_device) for k, v in input_texts.items()}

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