# Inference Request Logic Validation

## Current Implementation vs Official Documentation

### 1. Ollama API Specification (Generate Endpoint)

**Official Docs Reference:**
- Endpoint: `POST /api/generate`
- Image Format: **base64-encoded strings** in the `images` array
- Documentation: https://github.com/ollama/ollama/blob/main/docs/api.md

```json
{
  "model": "llava",
  "prompt": "What is in this picture?",
  "stream": false,
  "images": ["iVBORw0KGgoAAAANSUhEUgAAAG0..."]  // base64 strings
}
```

**Key Point:** Ollama's `/api/generate` endpoint expects **base64-encoded images**, NOT file:// URLs.

---

### 2. vLLM API Specification (OpenAI Compatible)

**Official Docs Reference:**
- Server: vLLM OpenAI-compatible endpoint
- Image Format: **image_url objects with URL field** (can be file://, http://, or https://)
- Documentation: https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3-VL.html

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "https://example.com/image.png"  # or file:// or http://
                }
            },
            {
                "type": "text",
                "text": "Analyze this image"
            }
        ]
    }
]
```

---

### 3. Current Implementation Analysis

**Current Approach:**
```python
# OllamaProvider.generate()
if images:
    image_urls = []
    for img in images:
        img_url = self._image_to_url(img)  # Converts to file:// URL
        if img_url:
            image_urls.append(img_url)
    
    if image_urls:
        payload["images"] = image_urls  # ["file:///path/to/image.png"]
```

**Issue:** ❌ MISMATCH

- Our implementation sends: `"images": ["file:///path/to/image.png"]`
- Ollama `/api/generate` expects: `"images": ["base64_encoded_string"]`

---

## Detailed Validation

### Critical Finding

**The Ollama API does NOT support file:// URLs in the `/api/generate` endpoint.**

From Ollama documentation:
```markdown
## Request (with images)
To submit images to multimodal models such as `llava` or `bakllava`, 
provide a list of base64-encoded `images`:

curl http://localhost:11434/api/generate -d '{
  "model": "llava",
  "prompt":"What is in this picture?",
  "stream": false,
  "images":["iVBORw0KGgoAAAANSUhEUgAAAG0AAABmCAYAAADBPx+V..."]
}'
```

**The spec is explicit: base64-encoded strings, not file paths.**

---

## What Should We Do?

### Option 1: Use Base64 Encoding (Correct for Ollama)
Revert to the base64 approach that was originally implemented. Ollama's official API requires this.

```python
def _image_to_base64(self, image: Any) -> Optional[str]:
    """Convert file path to base64 for Ollama /api/generate endpoint"""
    from PIL import Image
    import base64
    from io import BytesIO
    
    try:
        # Load image from file path
        pil_image = Image.open(image['image'])  # or just image if string
        
        # Convert to base64
        buffered = BytesIO()
        pil_image.save(buffered, format='PNG')
        buffered.seek(0)
        return base64.b64encode(buffered.getvalue()).decode('utf-8')
    except Exception:
        return None
```

### Option 2: Switch to vLLM (Supports file://)
If using vLLM server instead of Ollama, file:// URLs work correctly:
- Requires vLLM server running with Qwen3-VL
- Uses OpenAI-compatible `/v1/chat/completions` endpoint
- Supports both file:// and http:// URLs

---

## Summary of Findings

| Aspect | Ollama `/api/generate` | vLLM OpenAI-compatible |
|--------|----------------------|----------------------|
| **Image Format** | base64-encoded strings | image_url objects |
| **URL Support** | ❌ No URLs | ✅ file://, http://, https:// |
| **Current Code** | ❌ Incompatible (uses file://) | ✅ Compatible (uses file://) |
| **Fix Needed** | ✅ Switch to base64 | ✗ None needed |

---

## Recommended Action

**For Ollama Users:**
- Revert `_image_to_url()` back to `_image_to_base64()`
- Base64 encoding is Ollama's official requirement
- Performance is acceptable for most use cases

**Alternative for vLLM Users:**
- Current file:// URL implementation is correct
- Create separate `VLLMProvider` class for vLLM compatibility
- Both approaches can coexist in the system

---

## Validation Result

**Current Implementation Status:** ❌ INCOMPATIBLE with Ollama API

**Reason:** File:// URLs are not a valid image format for Ollama's `/api/generate` endpoint.

**Required Fix:** Switch back to base64 encoding for Ollama compliance.

