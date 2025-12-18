"""
colpali_rag/models/colpali_model.py
ColPali and ColQwen2 model implementations
"""

import torch
from typing import List, Union
from PIL import Image

from . import BaseEmbeddingModel

class ColQwen2Model_old(BaseEmbeddingModel):
    """
    ColQwen2 embedding model.
    
    State-of-the-art visual document understanding model.
    
    Example:
        >>> model = ColQwen2Model(model_name="vidore/colqwen2-v0.1", device="cuda")
        >>> embeddings = model.encode_images(images)
    """
    
    def __init__(
        self,
        model_name: str = "vidore/colqwen2-v0.1",
        device: str = None,
        torch_dtype: torch.dtype = None
    ):
        """
        Initialize ColQwen2 model.
        
        Args:
            model_name: Hugging Face model identifier
            device: Device to run on
            torch_dtype: Data type for model weights
        """
        try:
            from colpali_engine.models import ColQwen2, ColPaliProcessor
        except ImportError:
            raise ImportError(
                "colpali-engine required. Install: pip install colpali-engine"
            )
        
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._torch_dtype = torch_dtype or (torch.float16 if self._device == "cuda" else torch.float32)
        
        # Load model first
        self.model = ColQwen2.from_pretrained(
            model_name,
            torch_dtype=self._torch_dtype,
            device_map=self._device
        ).eval()
        
        # Fix model config to have image_seq_length
        if hasattr(self.model, 'config') and not hasattr(self.model.config, 'image_seq_length'):
            self.model.config.image_seq_length = 128
        
        # Fix tokenizer BOS token issue by patching Transformers before loading processor
        import sys
        from unittest.mock import patch
        from transformers.models.gemma import tokenization_gemma_fast
        
        # Save original method
        original_update_post_processor = tokenization_gemma_fast.GemmaTokenizerFast.update_post_processor
        
        def patched_update_post_processor(self):
            """Patched version that doesn't fail on missing BOS token"""
            try:
                return original_update_post_processor(self)
            except ValueError as e:
                if "add_bos_token" in str(e) and "bos_token = None" in str(e):
                    return None
                raise
        
        # Apply patch
        tokenization_gemma_fast.GemmaTokenizerFast.update_post_processor = patched_update_post_processor
        
        try:
            # Try loading processor normally
            try:
                self.processor = ColPaliProcessor.from_pretrained(model_name)
            except (TypeError, ValueError) as e:
                error_msg = str(e).lower()
                from transformers import AutoTokenizer, AutoImageProcessor
                
                if "image_seq_length" in error_msg:
                    # Load image processor and add attribute before trying again
                    image_processor = AutoImageProcessor.from_pretrained(model_name, trust_remote_code=True)
                    image_processor.image_seq_length = 128
                    try:
                        self.processor = ColPaliProcessor.from_pretrained(model_name)
                    except (TypeError, ValueError):
                        # Fall back to wrapper
                        tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
                        class ProcessorWrapper:
                            def __init__(self, tokenizer, image_processor):
                                self.tokenizer = tokenizer
                                self.image_processor = image_processor
                            def process_images(self, images):
                                return self.image_processor(images, return_tensors="pt")
                            def process_queries(self, texts):
                                return self.tokenizer(texts, return_tensors="pt", padding=True, truncation=True)
                        self.processor = ProcessorWrapper(tokenizer, image_processor)
                elif "expected" in error_msg:
                    # Type mismatch, use wrapper
                    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
                    image_processor = AutoImageProcessor.from_pretrained(model_name, trust_remote_code=True)
                    image_processor.image_seq_length = 128
                    class ProcessorWrapper:
                        def __init__(self, tokenizer, image_processor):
                            self.tokenizer = tokenizer
                            self.image_processor = image_processor
                        def process_images(self, images):
                            return self.image_processor(images, return_tensors="pt")
                        def process_queries(self, texts):
                            return self.tokenizer(texts, return_tensors="pt", padding=True, truncation=True)
                    self.processor = ProcessorWrapper(tokenizer, image_processor)
                else:
                    raise
            
            # Ensure image_seq_length is set
            if hasattr(self.processor, 'image_processor'):
                if not hasattr(self.processor.image_processor, 'image_seq_length'):
                    self.processor.image_processor.image_seq_length = 128
            if not hasattr(self.processor, 'image_seq_length'):
                self.processor.image_seq_length = 128
                    
        finally:
            # Restore original method
            tokenization_gemma_fast.GemmaTokenizerFast.update_post_processor = original_update_post_processor
        
        # Final tokenizer cleanup
        if hasattr(self.processor, 'tokenizer'):
            tokenizer = self.processor.tokenizer
            if tokenizer.bos_token is None:
                tokenizer.bos_token = tokenizer.eos_token
                tokenizer.bos_token_id = tokenizer.eos_token_id
            if hasattr(tokenizer, 'add_bos_token') and tokenizer.bos_token is None:
                tokenizer.add_bos_token = False
        
        self.model_name = model_name
    
    def encode_images(
        self,
        images: List[Image.Image],
        batch_size: int = 4
    ) -> torch.Tensor:
        """Encode images to multi-vector embeddings"""
        embeddings = []
        
        # Ensure image_seq_length exists before processing
        if hasattr(self.processor, 'image_processor'):
            if not hasattr(self.processor.image_processor, 'image_seq_length'):
                self.processor.image_processor.image_seq_length = 128
        for i in range(0, len(images), batch_size):
            batch = images[i:i + batch_size]

            # Process images (may return only image tensors)
            try:
                image_inputs = self.processor.process_images(batch)
            except AttributeError as e:
                if "image_seq_length" in str(e):
                    # Fix it on the fly
                    self.processor.image_processor.image_seq_length = 128
                    image_inputs = self.processor.process_images(batch)
                else:
                    raise

            # Ensure we have token inputs (models often expect `input_ids`)
            token_inputs = {}
            if hasattr(self.processor, 'tokenizer') and self.processor.tokenizer is not None:
                try:
                    # Choose a safe minimal token so tokenization yields at least one token
                    tk = self.processor.tokenizer
                    rep_token = None
                    for cand in (getattr(tk, 'eos_token', None), getattr(tk, 'bos_token', None), getattr(tk, 'sep_token', None)):
                        if cand:
                            rep_token = cand
                            break
                    if rep_token is None:
                        rep_token = "."

                    blank_texts = [rep_token for _ in batch]
                    token_inputs = tk(blank_texts, return_tensors="pt", padding=True, truncation=True)
                except Exception:
                    token_inputs = {}

            # Merge token and image inputs; image inputs take precedence for overlapping keys
            inputs = {}
            if token_inputs:
                inputs.update(token_inputs)
            if isinstance(image_inputs, dict):
                inputs.update(image_inputs)

            # Move tensors to device
            for k, v in list(inputs.items()):
                if hasattr(v, 'to'):
                    try:
                        inputs[k] = v.to(self._device)
                    except Exception:
                        # leave as-is if can't move
                        inputs[k] = v

            with torch.no_grad():
                batch_emb = self.model(**inputs)
                embeddings.append(batch_emb.cpu())
        
        return torch.cat(embeddings, dim=0)
    
    def encode_text(
        self,
        text: Union[str, List[str]]
    ) -> torch.Tensor:
        """Encode text queries to embeddings"""
        if isinstance(text, str):
            text = [text]
        
        # Ensure image_seq_length exists before processing
        if hasattr(self.processor, 'image_processor'):
            if not hasattr(self.processor.image_processor, 'image_seq_length'):
                self.processor.image_processor.image_seq_length = 128
        
        try:
            inputs = self.processor.process_queries(text).to(self._device)
        except AttributeError as e:
            if "image_seq_length" in str(e):
                # Fix it on the fly
                self.processor.image_processor.image_seq_length = 128
                inputs = self.processor.process_queries(text).to(self._device)
            else:
                raise
        
        with torch.no_grad():
            embeddings = self.model(**inputs)
        
        return embeddings.cpu()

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


class ColPaliModel(BaseEmbeddingModel):
    """ColPali embedding model - stub"""
    
    def __init__(self, model_name: str = "vidore/colpali", device: str = None, torch_dtype: torch.dtype = None):
        raise NotImplementedError("ColPaliModel not yet implemented. Use ColQwen2Model instead.")
    
    def encode_images(self, images: List[Image.Image], batch_size: int = 4) -> torch.Tensor:
        raise NotImplementedError()
    
    def encode_text(self, text: Union[str, List[str]]) -> torch.Tensor:
        raise NotImplementedError()
