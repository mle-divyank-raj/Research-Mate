# Ollama Integration - README Update

Add this section to your main README.md:

---

## Ollama Integration (Local LLM)

The chatbot now supports **Ollama** for running LLMs locally without API keys or internet connection.

### Quick Start

```bash
# 1. Install Ollama from https://ollama.ai
# 2. Start Ollama
ollama serve

# 3. In another terminal, pull a model
ollama pull mistral

# 4. Run your chatbot
python pdf_chatbot.py your_document.pdf --llm ollama --model mistral
```

### Available Models

```bash
ollama pull mistral              # ⭐ Recommended: Fast & Good
ollama pull neural-chat         # Quality focused
ollama pull llama2              # Balanced option
ollama pull orca-mini           # Very lightweight (3B)
ollama pull dolphin-mixtral     # High quality (needs 32GB RAM)
```

Browse all models: https://ollama.ai/library

### Command Line Examples

```bash
# Basic usage
python pdf_chatbot.py doc.pdf --llm ollama --model mistral

# Custom temperature (lower = more precise, higher = more creative)
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --temperature 0.3

# Remote Ollama server
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --ollama-url http://192.168.1.100:11434

# With advanced parameters
python pdf_chatbot.py doc.pdf --llm ollama --model neural-chat --temperature 0.5 --top-k 40 --top-p 0.9
```

### Python API

```python
from colpali import PDFRagEngine, StreamingPDFChat, create_ollama_llm

# Setup
engine = PDFRagEngine()
engine.add_pdf("document.pdf")

# Create Ollama LLM
llm = create_ollama_llm(
    model_name="mistral",
    temperature=0.7,
    top_k=40,
    top_p=0.9
)

# Chat
chat = StreamingPDFChat(engine, llm)
response = chat.ask("What is this document about?")
print(response)
```

### Switch Between LLMs

```python
from colpali import create_ollama_llm, create_openai_llm

# Start with Ollama
llm = create_ollama_llm(model_name="mistral")
chat = StreamingPDFChat(engine, llm)

# Later, switch to OpenAI
chat.switch_llm(create_openai_llm(api_key="sk-..."))

# Or use factory
from colpali import LLMFactory
llm = LLMFactory.create("ollama", model_name="neural-chat")
```

### Features

✅ **Completely offline** - No internet or API keys needed  
✅ **GPU accelerated** - Uses CUDA/Metal/Vulkan automatically  
✅ **Private** - All processing stays on your machine  
✅ **Fast** - Local inference is typically faster than API calls  
✅ **Flexible** - Support for any Ollama model  

### Model Recommendations

| Use Case | Model | Command |
|----------|-------|---------|
| **Speed** | Mistral | `ollama pull mistral` |
| **Quality** | Neural-Chat | `ollama pull neural-chat` |
| **Balanced** | Llama2 | `ollama pull llama2` |
| **Best Quality** | Dolphin-Mixtral | `ollama pull dolphin-mixtral` |
| **Low Resources** | Orca-Mini | `ollama pull orca-mini` |

### Supported LLM Providers

```
openai      - ChatGPT, GPT-4
gemini      - Google Gemini
grok        - X.AI Grok
llama       - Local Llama (Hugging Face)
ollama      - Ollama (NEW! - Recommended for local)
```

### Troubleshooting

**Problem: Connection error**
```
Make sure Ollama is running:
ollama serve
```

**Problem: Model not found**
```
Pull the model:
ollama pull mistral
List available:
ollama list
```

**Problem: Out of memory**
```
Use a smaller model:
ollama pull mistral
Or reduce context pages:
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --context-pages 1
```

**Problem: Slow responses**
```
1. Use faster model: mistral instead of dolphin-mixtral
2. Check GPU: nvidia-smi
3. Reduce context pages
```

### Documentation

- **Quick Start**: See `OLLAMA_QUICK_START.md`
- **Full Guide**: See `OLLAMA_INTEGRATION.md`
- **Setup**: See `OLLAMA_SETUP.md`
- **Example**: See `Examples/ollama_example.py`

### Parameters

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| temperature | 0-1 | 0.7 | Randomness (0=deterministic, 1=random) |
| top-k | 1-100 | 40 | Limits to top k most likely tokens |
| top-p | 0-1 | 0.9 | Nucleus sampling threshold |
| model | string | "llama2" | Model name (mistral, llama2, neural-chat, etc.) |
| ollama-url | URL | localhost:11434 | Ollama server URL |

---

For full details, see the Ollama documentation files included in the project.
