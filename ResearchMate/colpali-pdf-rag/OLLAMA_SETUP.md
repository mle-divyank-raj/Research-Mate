# Using Ollama with PDF Chatbot

This guide shows you how to connect your local Ollama instance to the PDF Chatbot for offline LLM inference.

## Prerequisites

### 1. Install Ollama

Download and install Ollama from [ollama.ai](https://ollama.ai):

- **Windows**: Download the installer from ollama.ai
- **macOS**: Download the DMG from ollama.ai
- **Linux**: Run `curl https://ollama.ai/install.sh | sh`

### 2. Start Ollama Server

Once installed, start the Ollama server:

```bash
ollama serve
```

The server will run on `http://localhost:11434` by default.

### 3. Pull a Model

In a new terminal, pull your desired model:

```bash
# Recommended models for this chatbot:
ollama pull mistral          # Fast, good quality (4.1B)
ollama pull llama2           # Popular, balanced (7B)
ollama pull neural-chat      # Optimized for chat (7B)
ollama pull dolphin-mixtral  # High quality (8x7B)

# Or pull any other available model from ollama.ai
ollama pull <model-name>
```

You can check available models at: https://ollama.ai/library

## Usage

### Basic Usage

```bash
# Using Mistral (recommended - fast and efficient)
python pdf_chatbot.py your_document.pdf --llm ollama --model mistral

# Using Llama2
python pdf_chatbot.py your_document.pdf --llm ollama --model llama2
```

### Advanced Configuration

```bash
# With custom temperature and sampling
python pdf_chatbot.py document.pdf \
    --llm ollama \
    --model mistral \
    --temperature 0.5 \
    --top-k 40 \
    --top-p 0.9

# With Ollama on a different machine
python pdf_chatbot.py document.pdf \
    --llm ollama \
    --model mistral \
    --ollama-url http://192.168.1.100:11434

# Multiple PDFs with context
python pdf_chatbot.py doc1.pdf doc2.pdf doc3.pdf \
    --llm ollama \
    --model mistral \
    --context-pages 5
```

## Using it Programmatically

### Basic Example

```python
from colpali import PDFRagEngine, StreamingPDFChat, create_ollama_llm

# Initialize RAG engine
engine = PDFRagEngine()
engine.add_pdf("your_document.pdf")

# Create Ollama LLM
llm = create_ollama_llm(model_name="mistral")

# Create chat interface
chat = StreamingPDFChat(engine, llm)

# Ask questions
response = chat.ask("What is this document about?")
print(response)
```

### With Custom Configuration

```python
from colpali import PDFRagEngine, create_ollama_llm, LLMFactory

# Custom Ollama configuration
llm = create_ollama_llm(
    model_name="dolphin-mixtral",
    base_url="http://localhost:11434",
    temperature=0.3,
    top_k=40,
    top_p=0.9,
    num_predict=256
)

# Or using factory
llm = LLMFactory.create(
    "ollama",
    model_name="neural-chat",
    base_url="http://localhost:11434",
    temperature=0.5
)
```

### Switching Between LLMs at Runtime

```python
from colpali import create_pdf_chat, create_ollama_llm, create_openai_llm

# Start with Ollama
llm = create_ollama_llm(model_name="mistral")
chat = create_pdf_chat(engine, llm=llm)

# Later, switch to OpenAI
chat.switch_llm(create_openai_llm(api_key="sk-..."))
```

## Model Recommendations

| Model | Size | Speed | Quality | Use Case |
|-------|------|-------|---------|----------|
| **mistral** | 4.1B | Very Fast | Good | General purpose, fast responses |
| **neural-chat** | 7B | Fast | Very Good | Optimized for chat |
| **llama2** | 7B | Medium | Good | Balanced option |
| **dolphin-mixtral** | 8x7B | Slow | Excellent | Complex reasoning |
| **orca-mini** | 3B | Very Fast | Fair | Low resource usage |

**Recommended for most users**: `mistral` for speed or `neural-chat` for quality.

## Troubleshooting

### Connection Error: "Cannot connect to Ollama"

Make sure Ollama is running:
```bash
ollama serve
```

Check if it's accessible:
```bash
curl http://localhost:11434/api/tags
```

### Model Not Found Error

Pull the model first:
```bash
ollama pull <model-name>
```

List available models:
```bash
ollama list
```

### Out of Memory Error

The model is too large for your system. Try a smaller model:
- Instead of `dolphin-mixtral` (8x7B), use `mistral` (4.1B)
- Or use `orca-mini` (3B) for very limited resources

### Slow Response Time

- Try a smaller model (e.g., `mistral` instead of `dolphin-mixtral`)
- Reduce `--context-pages` parameter
- Check if Ollama is running on adequate hardware

## Parameters Explained

- **temperature**: Controls randomness (0.0-1.0). Lower = more deterministic, Higher = more creative
- **top-k**: Limits to top k most likely tokens (typically 40)
- **top-p**: Nucleus sampling threshold (typically 0.9)
- **num_predict**: Maximum tokens to generate (default: 256)
- **ollama_url**: URL where Ollama server is running

## Performance Tips

1. **Keep Ollama running**: Avoid stopping/restarting the server between queries
2. **Choose appropriate model size**: Match model to your hardware
3. **Use GPU acceleration**: If available, Ollama will use GPU automatically
4. **Batch operations**: Process multiple queries in succession for better throughput

## Monitoring Ollama

Check model memory usage and performance:
```bash
# See Ollama status
ollama list

# View running models
ps aux | grep ollama  # Linux/Mac
tasklist | findstr ollama  # Windows
```

## More Information

- **Ollama Documentation**: https://github.com/ollama/ollama
- **Available Models**: https://ollama.ai/library
- **Model Parameters**: https://github.com/ollama/ollama/blob/main/docs/api.md
