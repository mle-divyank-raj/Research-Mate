# Setting Up Ollama for PDF Chatbot

This is your complete guide to connecting your local Ollama instance to the PDF Chatbot.

## Quick Start (5 minutes)

### 1. Install Ollama

Download from [ollama.ai](https://ollama.ai) and install for your operating system.

### 2. Start Ollama

```bash
ollama serve
```

This starts the Ollama server on `http://localhost:11434`

### 3. Pull a Model

In another terminal:

```bash
# Recommended: Fast and good quality
ollama pull mistral

# Or try other models
ollama pull llama2
ollama pull neural-chat
```

### 4. Run Your Chatbot

```bash
# Basic usage
python pdf_chatbot.py your_file.pdf --llm ollama --model mistral

# Or with custom temperature
python pdf_chatbot.py your_file.pdf --llm ollama --model mistral --temperature 0.5
```

That's it! 🎉

## Installation Details

### Windows

1. Download the Ollama installer from [ollama.ai](https://ollama.ai)
2. Run the installer and follow the prompts
3. Ollama will be added to your PATH
4. Open PowerShell and run:
   ```powershell
   ollama serve
   ```

### macOS

1. Download the DMG from [ollama.ai](https://ollama.ai)
2. Open and drag Ollama to Applications
3. Open Terminal and run:
   ```bash
   ollama serve
   ```

### Linux

```bash
curl https://ollama.ai/install.sh | sh
ollama serve
```

## Available Models

Popular models you can use with the chatbot:

```bash
# Fast models (recommended for chatbot)
ollama pull mistral              # 4.1B - Very fast, good quality
ollama pull orca-mini           # 3B - Very small, decent quality
ollama pull neural-chat         # 7B - Optimized for chat

# Balanced models
ollama pull llama2              # 7B - Balanced, popular
ollama pull llama2-uncensored   # 7B - Llama2 without restrictions
ollama pull dolphin-mixtral     # 8x7B - High quality (needs 32GB+ RAM)

# For code/technical questions
ollama pull dolphin-mixtral     # Excellent for technical content
ollama pull mistral             # Good for code
ollama pull neural-chat         # Good general purpose

# Other options
ollama pull openchat            # 7B - Fast alternative
ollama pull starling            # 7B - High quality chat
ollama pull zephyr              # 7B - Good reasoning
```

View all available models: https://ollama.ai/library

## Command Line Usage

### Basic

```bash
# Simple usage with default settings
python pdf_chatbot.py document.pdf --llm ollama --model mistral
```

### With Custom Parameters

```bash
# Control response creativity
python pdf_chatbot.py document.pdf \
    --llm ollama \
    --model mistral \
    --temperature 0.3        # Less creative, more precise
    
python pdf_chatbot.py document.pdf \
    --llm ollama \
    --model mistral \
    --temperature 0.9        # More creative, diverse
```

### Advanced Configuration

```bash
# Full control over parameters
python pdf_chatbot.py document.pdf \
    --llm ollama \
    --model neural-chat \
    --temperature 0.7 \
    --top-k 40 \
    --top-p 0.9 \
    --context-pages 5 \
    --device cuda
```

### Remote Ollama Server

```bash
# If Ollama is running on another machine
python pdf_chatbot.py document.pdf \
    --llm ollama \
    --model mistral \
    --ollama-url http://192.168.1.100:11434
```

## Programmatic Usage

### Simple Example

```python
from colpali import PDFRagEngine, StreamingPDFChat, create_ollama_llm

# Setup
engine = PDFRagEngine()
engine.add_pdf("document.pdf")

# Create LLM
llm = create_ollama_llm(model_name="mistral")

# Chat
chat = StreamingPDFChat(engine, llm)
response = chat.ask("What is this about?")
print(response)
```

### With Configuration

```python
from colpali import create_ollama_llm, PDFRagEngine, StreamingPDFChat

# Custom LLM
llm = create_ollama_llm(
    model_name="neural-chat",
    base_url="http://localhost:11434",
    temperature=0.5,
    top_k=40,
    top_p=0.9
)

# Initialize chat
engine = PDFRagEngine()
engine.add_pdf("document.pdf")
chat = StreamingPDFChat(engine, llm)

# Ask questions
response = chat.ask("Summarize this document")
print(response)
```

### Switch LLMs at Runtime

```python
from colpali import (
    PDFRagEngine, 
    StreamingPDFChat, 
    create_ollama_llm, 
    create_openai_llm
)

# Start with Ollama
llm = create_ollama_llm(model_name="mistral")
engine = PDFRagEngine()
engine.add_pdf("document.pdf")
chat = StreamingPDFChat(engine, llm)

# Ask with Ollama
response1 = chat.ask("Quick question?")

# Switch to OpenAI
chat.switch_llm(create_openai_llm(api_key="sk-..."))

# Ask with OpenAI
response2 = chat.ask("Complex reasoning task?")
```

### Using LLM Factory

```python
from colpali import LLMFactory, PDFRagEngine, StreamingPDFChat

# Create provider from factory
llm = LLMFactory.create(
    "ollama",
    model_name="dolphin-mixtral",
    base_url="http://localhost:11434",
    temperature=0.3
)

# List available providers
print(LLMFactory.list_providers())  
# Output: ['openai', 'gemini', 'grok', 'llama', 'ollama']

# Get provider info
info = LLMFactory.get_provider_info("ollama")
print(info)
```

## Model Selection Guide

### For Speed (chatbot responsiveness)
Use **mistral** or **orca-mini**

### For Quality (best answers)
Use **neural-chat** or **dolphin-mixtral**

### For Balanced Performance
Use **llama2** or **neural-chat**

### For Low Resources (< 4GB RAM)
Use **orca-mini** (3B)

### For High Resources (> 16GB RAM)
Use **dolphin-mixtral** (8x7B) or **dolphin2.2-mixtral** (8x7B)

## Performance Tuning

### Parameters Explanation

| Parameter | Range | Default | Effect |
|-----------|-------|---------|--------|
| temperature | 0.0-1.0 | 0.7 | 0=deterministic, 1=random |
| top_k | 1-100 | 40 | Limits to top k tokens |
| top_p | 0.0-1.0 | 0.9 | Nucleus sampling threshold |
| num_predict | 1-∞ | 256 | Max tokens to generate |

### For Better Answers
```python
llm = create_ollama_llm(
    model_name="neural-chat",
    temperature=0.3,        # Less random
    top_k=20,              # Stricter filtering
    top_p=0.8              # More focused
)
```

### For More Creative Responses
```python
llm = create_ollama_llm(
    model_name="neural-chat",
    temperature=0.9,        # More random
    top_k=60,              # More options
    top_p=0.95             # More variety
)
```

## Troubleshooting

### Error: "Cannot connect to Ollama"

**Problem**: Connection refused or timeout

**Solutions**:
```bash
# 1. Check Ollama is running
ollama serve

# 2. Verify connection
curl http://localhost:11434/api/tags

# 3. Check firewall isn't blocking port 11434
```

### Error: "Model 'xxx' not found"

**Problem**: Model hasn't been downloaded

**Solution**:
```bash
# Pull the model
ollama pull mistral

# List available models
ollama list
```

### Error: "CUDA out of memory"

**Problem**: Model too large for GPU

**Solutions**:
1. Use smaller model:
   ```bash
   # Instead of dolphin-mixtral (needs 32GB)
   ollama pull mistral  # Needs ~5GB
   ```

2. Reduce context pages:
   ```bash
   python pdf_chatbot.py doc.pdf --llm ollama --model mistral --context-pages 1
   ```

3. Close other GPU applications

### Slow Response Time

**Problem**: Responses taking too long

**Solutions**:

1. **Switch to faster model**:
   ```bash
   # Instead of dolphin-mixtral
   ollama pull mistral
   ```

2. **Reduce context**:
   ```bash
   python pdf_chatbot.py doc.pdf --llm ollama --context-pages 2
   ```

3. **Check GPU usage**:
   ```bash
   # Windows
   nvidia-smi
   
   # Linux
   watch -n 1 nvidia-smi
   ```

4. **Monitor Ollama**:
   ```bash
   ps aux | grep ollama  # Linux/Mac
   tasklist | findstr ollama  # Windows
   ```

### Model Gives Wrong Answers

**Problem**: Responses are inaccurate or irrelevant

**Solutions**:

1. **Use better model**:
   ```bash
   ollama pull dolphin-mixtral
   ```

2. **Adjust temperature** (lower = more precise):
   ```python
   llm = create_ollama_llm(model_name="neural-chat", temperature=0.3)
   ```

3. **Increase context pages**:
   ```bash
   python pdf_chatbot.py doc.pdf --llm ollama --model mistral --context-pages 5
   ```

4. **Try different model**:
   ```bash
   ollama pull neural-chat
   ```

## Performance Tips

1. **Keep Ollama running** - Don't stop/restart between queries
2. **Use GPU** - Ollama uses GPU automatically if available
3. **Match model to hardware** - Large models need more resources
4. **Increase context slowly** - More context = slower response
5. **Batch operations** - Process multiple queries in succession

## Advanced: Running on Remote Server

### On the server machine:

```bash
# Make Ollama listen on all interfaces
OLLAMA_HOST=0.0.0.0:11434 ollama serve
```

### On your machine:

```bash
# Use remote Ollama
python pdf_chatbot.py doc.pdf \
    --llm ollama \
    --model mistral \
    --ollama-url http://server-ip:11434
```

Or programmatically:

```python
llm = create_ollama_llm(
    model_name="mistral",
    base_url="http://192.168.1.100:11434"
)
```

## Getting Help

- **Ollama Issues**: https://github.com/ollama/ollama/issues
- **Model Problems**: https://ollama.ai/library
- **API Reference**: https://github.com/ollama/ollama/blob/main/docs/api.md
- **Performance**: Check `ollama list` to see memory usage per model

## Next Steps

1. **Try the example**: `python Examples/ollama_example.py`
2. **Read the README**: See `colpali-pdf-rag/README.md`
3. **Check the API**: See `colpali/llm_factory.py` for full API
4. **Explore models**: Visit https://ollama.ai/library
