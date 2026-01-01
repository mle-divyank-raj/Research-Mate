# Image Handling in LLM Providers - Vision Model Support

## Overview

The LLM factory system has been updated to support vision models that can process images, such as **qwen3-vl:4b**, **llava**, and other multimodal models in Ollama.

## Changes Made

### 1. **BaseLLMProvider Base Class** (`llm_factory.py`)
- Updated the abstract `generate()` method signature to accept an optional `images` parameter:
  ```python
  def generate(self, prompt: str, images: Optional[List[Any]] = None, **kwargs) -> str
  ```

### 2. **OllamaProvider Implementation**
Enhanced with full image support for vision models:

#### Added `generate()` method enhancements:
- Accepts `images` parameter (PIL Images or dicts with 'image' key)
- Converts images to base64 format required by Ollama API
- Adds images to the request payload under the `"images"` key
- Handles multiple images in a single request

#### Added `_image_to_base64()` helper method:
- Converts PIL Image objects to base64-encoded strings
- Handles different image modes (RGB, RGBA, P)
- Manages image conversion to RGB when needed
- Returns None on conversion failure without breaking the request

### 3. **Other Providers Updated**
All other providers (OpenAI, Gemini, Grok, LocalLlama) now have the `images` parameter in their `generate()` methods for API consistency, though most don't process images yet (can be enhanced later).

## How Ollama Vision Models Work

### Ollama API Format
The Ollama `/api/generate` endpoint accepts images as base64-encoded strings:

```json
{
  "model": "qwen3-vl:4b",
  "prompt": "Describe what's in this image",
  "images": [
    "iVBORw0KGgoAAAANSUhEUgAAAG0A...",
    "iVBORw0KGgoAAAANSUhEUgAAAG0B..."
  ],
  "stream": false,
  "temperature": 0.7,
  ...
}
```

### Image Format
- **Format**: Base64-encoded string
- **Encoding**: PNG (for compatibility)
- **Handling**: Multiple images supported in one request
- **Mode Conversion**: RGBA and palette images automatically converted to RGB

## Usage in StreamingPDFChat

### From `chat.py`:
```python
# Images are collected with metadata
images = []  # List of image dicts from RAG engine
for img_info in results:
    if include_images and 'image' in img_info:
        images.append({
            'image': img_info['image'],
            'source': idx,
            'doc_id': doc_id,
            'page': page_num
        })

# Images are passed to the LLM
if isinstance(self.llm, BaseLLMProvider):
    if include_images and images:
        response = self.llm.generate(prompt, images=images, **gen_kwargs)
    else:
        response = self.llm.generate(prompt, **gen_kwargs)
```

## Example: Using qwen3-vl:4b with PDF RAG

```python
from colpali import PDFRagEngine, StreamingPDFChat
from colpali.llm_factory import create_ollama_llm

# Initialize RAG engine
engine = PDFRagEngine(
    embedding_model="colpali",
    vector_store="qdrant",
    device="cuda"
)

# Add PDF documents
engine.add_pdf("document.pdf")

# Create Ollama LLM provider with qwen3-vl model
llm = create_ollama_llm(
    model_name="qwen3-vl:4b",
    base_url="http://localhost:11434",
    temperature=0.7
)

# Create chat interface
chat = StreamingPDFChat(engine, llm, context_pages=3)

# Ask questions - images are automatically included
response = chat.ask("What is shown in the document?")
print(response)

# With sources and images
result = chat.ask_with_sources("Describe the charts in this document")
print(f"Response: {result['response']}")
print(f"Sources: {result['sources']}")
```

## Image Processing Flow

```
PDF Pages
    ↓
RAG Engine (ColPali/ColQwen2 embeddings)
    ↓
Vector Search Results
    ↓
Page Images Retrieved
    ↓
StreamingPDFChat collects images
    ↓
Chat.ask() calls LLM.generate(prompt, images=[...])
    ↓
OllamaProvider._image_to_base64() converts images
    ↓
Base64 images added to Ollama API payload
    ↓
Ollama vision model (qwen3-vl) processes
    ↓
Response returned
```

## Supported Vision Models in Ollama

### Recommended Models
- **qwen3-vl:4b** - Smallest, fastest, good for PDFs
- **qwen3-vl:7b** - Better quality
- **llava** - General purpose vision model
- **llava-phi** - Lightweight variant

### Model Characteristics
| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| qwen3-vl:4b | 4B | Fast | Good | PDF analysis, quick responses |
| qwen3-vl:7b | 7B | Medium | Excellent | Detailed analysis |
| llava | 13B | Slow | Excellent | Complex visual reasoning |
| llava-phi | 3.8B | Very Fast | Good | Real-time applications |

## Error Handling

### Image Conversion Failures
If an image fails to convert to base64:
- A warning is printed
- The image is skipped
- Request continues without that image
- No exception is raised

### Connection Issues
```python
try:
    response = llm.generate(prompt, images=images)
except ConnectionError:
    print("Cannot connect to Ollama. Start with: ollama serve")
except TimeoutError:
    print("Request timed out. Try a smaller model.")
except RuntimeError as e:
    print(f"Ollama error: {e}")
```

## Performance Considerations

### Image Handling Overhead
1. **Conversion to Base64**: ~10-50ms per image (depending on resolution)
2. **Network Transfer**: ~100-500ms per image (depends on model server location)
3. **Vision Processing**: 500ms-5s per image (depends on model and image size)

### Optimization Tips
1. Use smaller models (qwen3-vl:4b) for speed
2. Limit context_pages in StreamingPDFChat
3. Consider image resolution - PDFs at 72-150 DPI are usually sufficient
4. Use batch processing for multiple documents

## Testing the Implementation

### Quick Test
```python
from PIL import Image
from colpali.llm_factory import OllamaProvider

# Create provider
provider = OllamaProvider(model_name="qwen3-vl:4b")

# Create a test image
img = Image.new('RGB', (100, 100), color='red')

# Test with image
response = provider.generate(
    "What color is this image?",
    images=[img],
    temperature=0.5
)
print(response)
```

### Unit Test
```python
def test_image_to_base64():
    from colpali.llm_factory import OllamaProvider
    from PIL import Image
    
    provider = OllamaProvider()
    img = Image.new('RGB', (10, 10), color='blue')
    
    b64 = provider._image_to_base64(img)
    assert b64 is not None
    assert isinstance(b64, str)
    assert len(b64) > 0
    
def test_image_dict_extraction():
    from colpali.llm_factory import OllamaProvider
    from PIL import Image
    
    provider = OllamaProvider()
    img = Image.new('RGB', (10, 10), color='green')
    img_dict = {'image': img, 'source': 1, 'page': 5}
    
    b64 = provider._image_to_base64(img_dict)
    assert b64 is not None
```

## API Compatibility

### Backwards Compatibility
- All existing code without images continues to work
- `images=None` is the default
- No breaking changes to the API

### Future Enhancements
- [ ] Support for OpenAI vision models (GPT-4V, etc.)
- [ ] Support for Gemini vision models
- [ ] Image preprocessing/optimization
- [ ] Batch image processing
- [ ] Image caching for repeated queries

## Troubleshooting

### Issue: "Cannot connect to Ollama"
**Solution**: Ensure Ollama is running:
```bash
ollama serve
```

### Issue: Model not found
**Solution**: Pull the model:
```bash
ollama pull qwen3-vl:4b
```

### Issue: Images not processed
**Solution**: Check that:
1. Images are PIL Image objects
2. Model name supports vision (contains "vl" or "vision")
3. Images are valid before passing to generate()

### Issue: Out of memory
**Solution**:
1. Use smaller model (qwen3-vl:4b instead of 7b)
2. Reduce context_pages in StreamingPDFChat
3. Reduce PDF page resolution
4. Process fewer images at once

## References

- [Ollama API Documentation](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [Qwen3-VL Model](https://ollama.com/library/qwen3-vl)
- [LLaVA Model](https://ollama.com/library/llava)
