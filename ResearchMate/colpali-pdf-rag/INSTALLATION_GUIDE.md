# Installation & Setup Guide

## Step 1: Install Required Dependencies

### Install Ollama
```bash
# Download from https://ollama.ai
# Or use package manager:

# macOS
brew install ollama

# Linux (Ubuntu/Debian)
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Download from https://ollama.ai/download
```

### Install Python Package
```bash
pip install ollama
```

### Verify Installation
```bash
ollama --version
python -c "import ollama; print(ollama.__version__)"
```

## Step 2: Start Ollama Server

```bash
# Start the Ollama server
ollama serve

# In another terminal, verify it's running
ollama list
```

You should see output with available models.

## Step 3: Pull the Vision Model

```bash
# Pull qwen3-vl:4b vision model
ollama pull qwen3-vl:4b

# Verify it's installed
ollama list | grep qwen3-vl
```

Expected output:
```
qwen3-vl:4b    ...    4.7 GB    ...
```

## Step 4: Update Your Code

### Option A: Simple Update (No Changes Needed!)

If you already have `StreamingPDFChat` set up:

```python
from colpali.llm_factory import OllamaProvider
from colpali_rag import StreamingPDFChat

# Just use OllamaProvider with model name
llm = OllamaProvider(
    model_name="qwen3-vl:4b",
    host="http://localhost:11434"
)

chat = StreamingPDFChat(engine, llm)
response = chat.ask("Analyze the document")
```

### Option B: From Scratch

```python
from colpali.llm_factory import OllamaProvider
from colpali_rag import PDFRagEngine, StreamingPDFChat

# 1. Setup RAG engine
engine = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="qdrant",
    store_config={"url": "http://localhost:6333"}
)

# 2. Add your PDF
engine.add_pdf("your_document.pdf")

# 3. Create vision LLM
llm = OllamaProvider(
    model_name="qwen3-vl:4b",
    host="http://localhost:11434",
    temperature=0.7
)

# 4. Create chat interface
chat = StreamingPDFChat(engine, llm)

# 5. Ask questions with visual understanding
response = chat.ask("What is shown in the document?")
print(response)
```

## Step 5: Test Installation

```python
# test_ollama_setup.py
from colpali.llm_factory import OllamaProvider

# Create provider
llm = OllamaProvider(model_name="qwen3-vl:4b")

# Test text generation
print("Testing text generation...")
response = llm.generate("What is machine learning?")
print(f"Response: {response}\n")

# Test with image
print("Testing vision capabilities...")
response = llm.generate(
    "What is shown in this image?",
    images=["/path/to/test_image.png"]
)
print(f"Vision Response: {response}")
```

Run it:
```bash
python test_ollama_setup.py
```

## System Requirements

### Minimum
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Disk**: 10 GB free

### Recommended (for qwen3-vl:4b)
- **GPU**: NVIDIA with 6+ GB VRAM (or Apple Silicon)
- **RAM**: 16+ GB
- **Disk**: 15 GB free

### Optimal
- **GPU**: NVIDIA A100 / H100 or Apple M3 Max
- **RAM**: 32 GB+
- **Disk**: Fast SSD (NVMe)

## Performance Tips

### 1. GPU Acceleration
```bash
# Verify GPU is being used
ollama list | grep qwen3-vl

# Monitor GPU usage during inference
nvidia-smi -l 1  # Update every 1 second
```

### 2. Optimize Context Length
```python
llm = OllamaProvider(
    model_name="qwen3-vl:4b",
    num_predict=512  # Adjust based on your needs
)
```

### 3. Batch Processing
```python
# Process multiple images efficiently
images = [f"page_{i}.png" for i in range(10)]
response = llm.generate(
    "Analyze all these pages",
    images=images
)
```

### 4. Monitor Memory
```bash
# Check model memory usage
ollama show qwen3-vl:4b

# If running low on VRAM, unload model
ollama list --json | jq '.models[] | select(.name | contains("qwen3-vl")) | .size'
```

## Troubleshooting

### "Cannot connect to Ollama"
```bash
# Check if server is running
curl http://localhost:11434/api/tags

# If not, start it:
ollama serve

# Check it's listening:
netstat -tulpn | grep 11434
```

### "Model not found"
```bash
# List available models
ollama list

# Pull the model
ollama pull qwen3-vl:4b

# Verify it was pulled
ollama list | grep qwen3-vl
```

### "Out of memory" errors
```bash
# Check GPU memory
nvidia-smi

# Options:
# 1. Close other GPU-using applications
# 2. Use smaller batch sizes
# 3. Upgrade GPU memory
# 4. Use quantized models
```

### "Image file not found"
```python
# Use absolute paths
from pathlib import Path

image_path = str(Path("image.png").absolute())
response = llm.generate("Analyze", images=[image_path])
```

### "ollama package not installed"
```bash
pip install --upgrade ollama
python -c "import ollama; print(ollama.__file__)"
```

## Configuration Files

### .env (Optional)
```bash
# .env
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3-vl:4b
TEMPERATURE=0.7
```

### requirements.txt
```
ollama>=0.2.0
torch>=2.0.0
transformers>=4.40.0
pillow>=10.0.0
qdrant-client>=2.0.0
```

## Uninstallation

```bash
# Remove Ollama
# macOS
brew uninstall ollama

# Linux
sudo systemctl stop ollama
sudo rm -rf /usr/local/bin/ollama

# Windows
# Use Control Panel > Programs > Uninstall

# Remove Python package
pip uninstall ollama
```

## Getting Help

- **Ollama Issues**: https://github.com/ollama/ollama/issues
- **Python SDK**: https://github.com/ollama/ollama-python
- **Documentation**: https://docs.ollama.com/
- **Model Cards**: https://ollama.ai/library

## Next Steps

1. ✅ Install Ollama and Python package
2. ✅ Start server and pull qwen3-vl:4b
3. ✅ Test basic functionality
4. ✅ Integrate with your RAG system
5. ✅ Run on your PDFs

Happy analyzing! 🚀
