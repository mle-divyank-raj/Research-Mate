# Ollama + PDF Chatbot - Quick Reference

## Installation

```bash
# 1. Install Ollama from https://ollama.ai
# 2. Start Ollama
ollama serve

# 3. In another terminal, pull a model
ollama pull mistral
```

## Basic Usage

```bash
# Command line
python pdf_chatbot.py your_document.pdf --llm ollama --model mistral
```

## Python Usage

```python
from colpali import PDFRagEngine, StreamingPDFChat, create_ollama_llm

# Setup
engine = PDFRagEngine()
engine.add_pdf("document.pdf")

# Create Ollama LLM
llm = create_ollama_llm(model_name="mistral")

# Chat
chat = StreamingPDFChat(engine, llm)
print(chat.ask("What is this document about?"))
```

## Available Models

```bash
ollama pull mistral              # ⭐ Recommended: Fast & Good
ollama pull neural-chat         # Good quality
ollama pull llama2              # Balanced
ollama pull orca-mini           # Very lightweight
ollama pull dolphin-mixtral     # Highest quality (needs 32GB RAM)
```

## CLI Options

```bash
# With temperature control
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --temperature 0.5

# Remote Ollama server
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --ollama-url http://192.168.1.100:11434

# Custom sampling parameters
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --top-k 40 --top-p 0.9

# Multiple PDFs with more context
python pdf_chatbot.py doc1.pdf doc2.pdf doc3.pdf --llm ollama --model mistral --context-pages 5
```

## Common Issues

| Issue | Solution |
|-------|----------|
| Connection refused | Run `ollama serve` |
| Model not found | Run `ollama pull <model-name>` |
| Out of memory | Use smaller model: `ollama pull mistral` |
| Slow responses | Try `mistral` instead of `dolphin-mixtral` |

## Temperature Guide

- **0.0-0.3**: Precise, deterministic (for factual Q&A)
- **0.5-0.7**: Balanced (default, recommended)
- **0.8-1.0**: Creative, diverse responses

```python
# Precise
llm = create_ollama_llm(model_name="mistral", temperature=0.3)

# Creative  
llm = create_ollama_llm(model_name="mistral", temperature=0.9)
```

## Check Ollama Status

```bash
# List models
ollama list

# Get API tags
curl http://localhost:11434/api/tags

# Monitor GPU usage (Windows/Linux)
nvidia-smi
```

## Advanced: Use Factory

```python
from colpali import LLMFactory

# Any LLM provider
llm = LLMFactory.create("ollama", model_name="neural-chat")

# List available
print(LLMFactory.list_providers())
# ['openai', 'gemini', 'grok', 'llama', 'ollama']
```

## Model Comparison

| Model | Size | Speed | Quality | GPU RAM |
|-------|------|-------|---------|---------|
| orca-mini | 3B | Very Fast | Fair | 2GB |
| mistral | 4.1B | Very Fast | Good | 3GB |
| neural-chat | 7B | Fast | Very Good | 5GB |
| llama2 | 7B | Fast | Good | 5GB |
| dolphin-mixtral | 8x7B | Slow | Excellent | 32GB |

⭐ **Best overall**: `mistral` for speed or `neural-chat` for quality

---

**For full documentation**: See `OLLAMA_INTEGRATION.md` or `OLLAMA_SETUP.md`
