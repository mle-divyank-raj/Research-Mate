# Quick Setup Guide - Ollama Python Client with qwen3-vl:4b

## Prerequisites

```bash
# 1. Install Ollama from https://ollama.ai
# 2. Start Ollama server
ollama serve

# 3. In another terminal, pull qwen3-vl:4b
ollama pull qwen3-vl:4b

# 4. Install Python client
pip install ollama
```

## Basic Usage

```python
from colpali.llm_factory import OllamaProvider

# Create provider
llm = OllamaProvider(
    model_name="qwen3-vl:4b",
    host="http://localhost:11434",
    temperature=0.7
)

# Generate with images (file paths!)
response = llm.generate(
    prompt="What is shown in this image?",
    images=["/path/to/image.png"]
)

print(response)
```

## Integration with RAG System

```python
from colpali_rag import PDFRagEngine, StreamingPDFChat

# Setup
engine = PDFRagEngine()
engine.add_pdf("document.pdf")

# Create chat with vision model
llm = OllamaProvider(model_name="qwen3-vl:4b")
chat = StreamingPDFChat(engine, llm)

# Ask questions - images are handled automatically!
response = chat.ask("Analyze the visual content")
print(response)
```

## How It Works

1. **Vector Store** → Returns `page_path` (file path to image)
2. **chat.py** → Collects `page_path` in images list
3. **OllamaProvider** → Validates and passes paths to client
4. **Ollama Client** → Handles all image processing
5. **qwen3-vl:4b** → Processes images and generates response

## Why This Approach?

✅ **No base64 encoding** = Lower memory usage  
✅ **File paths only** = Faster processing  
✅ **Official client** = Better maintained  
✅ **Memory efficient** = Perfect for large PDFs  

## Troubleshooting

**Error: "Cannot connect to Ollama"**
```bash
# Make sure Ollama is running
ollama serve

# Check if model is installed
ollama list
```

**Error: "Image file not found"**
- Verify the file path exists
- Use absolute paths (function handles conversion)

**Error: "ollama package required"**
```bash
pip install ollama
```

**Slow performance?**
- Ensure enough GPU memory
- Try with smaller PDFs first
- Check GPU utilization: `watch nvidia-smi`

## Model Alternatives

Compatible vision models on Ollama:
- `qwen3-vl:4b` ← Recommended (fast, good quality)
- `llava` (legacy)
- `llama2-vision` (if available)

## File Path Examples

Works with:
```python
# Absolute paths
"/home/user/documents/page1.png"
"C:\\Users\\Documents\\page1.png"  # Windows

# Relative to working directory
"./images/page1.png"

# From RAG results
result['page_path']  # Automatic handling

# Multiple images
images=[
    "/path/to/page1.png",
    "/path/to/page2.png",
]
```

## Performance Tips

1. **Use GPU** - Set `--device cuda` in RAG setup
2. **Batch queries** - Process multiple pages at once
3. **Monitor memory** - Watch VRAM usage during inference
4. **Adjust context** - Use `--max-model-len` if needed

## Reference

- Ollama Docs: https://docs.ollama.com/
- Vision Guide: https://docs.ollama.com/capabilities/vision
- Python SDK: https://github.com/ollama/ollama-python
- qwen3-vl: https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct
