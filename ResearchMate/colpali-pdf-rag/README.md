## Supported Components

### Vector Stores

- **FAISS** - Fast, local vector search (default)
- **Qdrant** - Scalable, production-ready vector database
- **Chroma** - Simple embedded vector database
- **Pinecone** - Managed cloud vector database
- **Weaviate** - GraphQL-based vector database
- **Custom** - Implement your own# ColPali PDF RAG

An easy-to-use Python library for building PDF-based Retrieval Augmented Generation (RAG) systems using ColPali and ColQwen2 models.

## Features

- 🚀 **Simple API** - Get started with just 3 lines of code
- 📄 **Visual Retrieval** - Uses ColPali/ColQwen2 for understanding PDF layouts and visual elements
- 💬 **Chat Interface** - Built-in chat interface with conversation history and citations
- 🔍 **Multi-Document Support** - Index and search across multiple PDFs with proper citations
- ⚡ **GPU Acceleration** - Automatic CUDA support for faster processing
- 🎯 **High Accuracy** - ColBERT-style late interaction scoring with cosine similarity
- 🤖 **LLM Factory** - Extensible system supporting OpenAI, Gemini, Grok, and local Llama models
- 🔌 **Pluggable Vector Stores** - FAISS, Qdrant, Chroma, Pinecone, Weaviate support
- 🎨 **Pluggable Embedding Models** - ColQwen2, ColPali, CLIP, SigLIP support
- 📊 **Hybrid Search** - Combine dense embeddings with BM25 sparse retrieval
- 💾 **Persistent Storage** - Save and load indexed documents
- 🔗 **Source Citations** - Automatic citation of source pages in responses

## Installation

```bash
pip install colpali-pdf-rag
```

### System Requirements

You'll also need to install `poppler` for PDF rendering:

**Ubuntu/Debian:**
```bash
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

**Windows:**
Download from [poppler-windows releases](https://github.com/oschwartz10612/poppler-windows/releases/)

## Quick Start

```python
from colpali_rag import create_pdf_rag, create_pdf_chat

# Index a PDF
engine = create_pdf_rag("my_document.pdf")

# Create chat with your preferred LLM
chat = create_pdf_chat(engine, "openai", api_key="sk-...")

# Start chatting!
response = chat.ask("What are the key findings?")
print(response)
```

## Supported Components

### Vector Stores

- **FAISS** - Fast, local vector search (default)
- **Qdrant** - Scalable, production-ready vector database
- **Chroma** - Simple embedded vector database
- **Pinecone** - Managed cloud vector database
- **Weaviate** - GraphQL-based vector database
- **Custom** - Implement your own

### Embedding Models

- **ColQwen2** - State-of-the-art document understanding (default)
- **ColPali** - Original ColPali model
- **CLIP** - General vision-language model
- **SigLIP** - Efficient alternative to CLIP
- **Custom** - Implement your own

### LLM Providers

- **OpenAI** (GPT-4, GPT-3.5, etc.)
- **Google Gemini** (Gemini Pro, etc.)
- **X.AI Grok** (Grok Beta)
- **Local Llama** (via Hugging Face Transformers)
- **Custom** - Implement your own

## Usage Examples

### Basic Usage with Default Configuration

```python
from colpali_rag import create_pdf_rag, create_pdf_chat

# Index PDF
engine = create_pdf_rag("document.pdf")

# Create chat
chat = create_pdf_chat(engine, "openai", api_key="sk-...")

# Ask with automatic citations
result = chat.ask_with_sources("What are the key findings?")
print(f"Answer: {result['response']}\n")
print("Sources:")
for src in result['sources']:
    print(f"  - {src['citation']} (score: {src['score']:.3f})")
```

### Using Different Vector Stores

```python
from colpali_rag import PDFRagEngine

# FAISS (default - fast, local)
engine = PDFRagEngine(
    vector_store="faiss",
    store_config={"use_gpu": True}
)

# Qdrant (scalable, production)
engine = PDFRagEngine(
    vector_store="qdrant",
    store_config={
        "collection_name": "my_docs",
        "url": "http://localhost:6333"
    }
)

# Chroma (embedded)
engine = PDFRagEngine(
    vector_store="chroma",
    store_config={
        "persist_directory": "./chroma_db"
    }
)

# Pinecone (cloud)
engine = PDFRagEngine(
    vector_store="pinecone",
    store_config={
        "index_name": "docs",
        "api_key": "your-key",
        "environment": "us-west1-gcp"
    }
)
```

### Using Different Embedding Models

```python
# ColQwen2 (best for documents)
engine = PDFRagEngine(embedding_model="colqwen2")

# ColPali (lightweight)
engine = PDFRagEngine(embedding_model="colpali")

# CLIP (general purpose)
engine = PDFRagEngine(embedding_model="clip")

# SigLIP (efficient)
engine = PDFRagEngine(embedding_model="siglip")
```

### Hybrid Search with BM25

```python
# Combine dense embeddings with sparse BM25
engine = PDFRagEngine(
    vector_store="faiss_hybrid",
    store_config={"dimension": 128}
)

# Extract text for BM25
engine.add_pdf("document.pdf", extract_text=True)

# Query with hybrid search
results = engine.query(
    "machine learning",
    query_text="machine learning",
    dense_weight=0.7  # 70% dense, 30% BM25
)
```

### Custom Embedding Model

```python
from colpali_rag.models import BaseEmbeddingModel, EmbeddingModelFactory

class MyEmbeddingModel(BaseEmbeddingModel):
    def encode_images(self, images, batch_size=4):
        # Your implementation
        return embeddings
    
    def encode_text(self, text):
        # Your implementation
        return embeddings
    
    def get_dimension(self):
        return 768
    
    def get_device(self):
        return "cuda"

# Register and use
EmbeddingModelFactory.register("mymodel", MyEmbeddingModel)
engine = PDFRagEngine(embedding_model="mymodel")
```

### Custom Vector Store

```python
from colpali_rag.stores import BaseVectorStore, VectorStoreFactory

class MyVectorStore(BaseVectorStore):
    def add_embeddings(self, embeddings, metadata, texts=None):
        # Your implementation
        pass
    
    def search(self, query_embedding, top_k=5, **kwargs):
        # Your implementation
        return results
    
    # Implement other required methods...

# Register and use
VectorStoreFactory.register("mystore", MyVectorStore)
engine = PDFRagEngine(vector_store="mystore")
``` client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Create chat
chat = StreamingPDFChat(
    rag_engine=engine,
    llm_generate_fn=generate_response,
    context_pages=3
)

# Chat!
response = chat.ask("What is this document about?")
print(response)

# Get sources
sources = chat.get_sources()
```

### Creating Custom LLM Providers

```python
from colpali_rag import BaseLLMProvider, LLMFactory

class MyCustomLLM(BaseLLMProvider):
    """Custom LLM provider"""
    
    def __init__(self, model_name, api_key=None, **kwargs):
        super().__init__(model_name, **kwargs)
        # Initialize your LLM client here
        self.client = YourLLMClient(api_key=api_key)
    
    def generate(self, prompt, **kwargs):
        # Implement your generation logic
        response = self.client.generate(prompt, **kwargs)
        return response

# Register your custom provider
LLMFactory.register("mycustom", MyCustomLLM)

# Use it
llm = LLMFactory.create("mycustom", api_key="...")
chat = StreamingPDFChat(engine, llm)
```

### Multi-Model Chat (Advanced)

```python
from colpali_rag import MultiModelChat, create_llama_llm

engine = PDFRagEngine()
engine.add_pdf("technical_doc.pdf")

# Create multi-model chat
default_llm = create_llama_llm(device="cuda")
chat = MultiModelChat(engine, default_llm)

# Set fast model for simple queries
chat.set_retrieval_llm("llama", device="cuda")

# Set powerful model for complex reasoning
chat.set_reasoning_llm("openai", model_name="gpt-4", api_key="sk-...")

# Automatically chooses appropriate model based on query complexity
response = chat.ask("What's on page 5?")  # Uses Llama
response = chat.ask("Analyze the methodology")  # Uses GPT-4
```

### Multiple Documents

```python
from colpali_rag import create_pdf_rag

# Index multiple PDFs at once
pdfs = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
engine = create_pdf_rag(pdfs)

# Query across all documents
results = engine.query("specific topic", top_k=10)

# Filter by document
paper_results = [r for r in results if r['doc_id'] == 'doc1']
```

### With Images

```python
# Get page images in results
results = engine.query(
    "show diagrams",
    top_k=5,
    return_images=True
)

# Save relevant images
for i, result in enumerate(results):
    result['image'].save(f"page_{i}.png")
```

## API Reference

### PDFRagEngine

Main class for PDF indexing and retrieval.

**Methods:**

- `__init__(model_name, device, batch_size)` - Initialize the engine
- `add_pdf(pdf_path, doc_id, dpi)` - Add a PDF to the index
- `query(query, top_k, return_images)` - Query the indexed documents
- `clear_index()` - Clear all indexed documents
- `get_stats()` - Get statistics about indexed documents

### StreamingPDFChat

High-level chat interface for conversational PDF interaction.

**Methods:**

- `__init__(rag_engine, llm, context_pages, system_prompt, include_metadata)` - Initialize chat
- `ask(question, include_history, temperature, max_tokens, **kwargs)` - Ask a question
- `ask_with_sources(question, **kwargs)` - Ask and return response with sources
- `get_sources()` - Get sources from last response
- `get_history(n)` - Get conversation history
- `clear_history()` - Clear conversation history
- `set_system_prompt(prompt)` - Update system prompt
- `switch_llm(new_llm)` - Switch to different LLM

### LLM Factory

Factory for creating and managing LLM providers.

**Methods:**

- `LLMFactory.create(provider, **kwargs)` - Create an LLM provider
- `LLMFactory.register(name, provider_class)` - Register custom provider
- `LLMFactory.list_providers()` - List all registered providers
- `LLMFactory.get_provider_info(provider)` - Get provider information

**Convenience Functions:**

- `create_openai_llm(model_name, api_key, **kwargs)` - Quick OpenAI setup
- `create_gemini_llm(model_name, api_key, **kwargs)` - Quick Gemini setup
- `create_grok_llm(model_name, api_key, **kwargs)` - Quick Grok setup
- `create_llama_llm(model_name, device, **kwargs)` - Quick Llama setup

### BaseLLMProvider

Base class for creating custom LLM providers.

**Methods to Implement:**

- `generate(prompt, **kwargs)` - Generate response from prompt

### Utility Functions

- `create_pdf_rag(pdf_paths, model_name, device)` - Quick RAG setup
- `create_pdf_chat(rag_engine, provider, **kwargs)` - Quick chat setup

## Environment Variables

Set API keys via environment variables for convenience:

```bash
export OPENAI_API_KEY="sk-..."
export GOOGLE_API_KEY="..."
export XAI_API_KEY="xai-..."
```

Then use without explicit keys:

```python
from colpali_rag import create_openai_llm, create_gemini_llm, create_grok_llm

llm1 = create_openai_llm()  # Uses OPENAI_API_KEY
llm2 = create_gemini_llm()  # Uses GOOGLE_API_KEY  
llm3 = create_grok_llm()    # Uses XAI_API_KEY
```

## Model Options

The library supports different ColPali models:

- `vidore/colqwen2-v0.1` (recommended) - Latest ColQwen2 model
- `vidore/colpali-v1.2` - Original ColPali model

Choose based on your needs:
- ColQwen2 generally offers better performance
- ColPali v1.2 is more lightweight

## Performance Tips

1. **Use GPU**: Set `device="cuda"` for 10-20x speedup
2. **Batch Size**: Increase `batch_size` if you have more VRAM
3. **DPI**: Lower DPI (150-200) for faster processing, higher (300+) for better quality
4. **Memory**: Call `clear_index()` when processing many documents sequentially

## Advanced Usage

### Custom LLM Integration

Extend `BaseLLMProvider` to integrate any LLM:

```python
from colpali_rag import BaseLLMProvider, LLMFactory

class AnthropicProvider(BaseLLMProvider):
    def __init__(self, model_name="claude-3-sonnet-20240229", api_key=None, **kwargs):
        super().__init__(model_name, **kwargs)
        import anthropic
        self.client = anthropic.Anthropic(api_key=api_key)
        self.max_tokens = kwargs.get("max_tokens", 1024)
    
    def generate(self, prompt, **kwargs):
        message = self.client.messages.create(
            model=self.model_name,
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text

# Register and use
LLMFactory.register("anthropic", AnthropicProvider)
llm = LLMFactory.create("anthropic", api_key="sk-ant-...")
```

### Conversation Management

```python
# Multi-turn conversation
chat.ask("What is this document about?")
chat.ask("Can you elaborate on section 3?")
chat.ask("How does this compare to section 5?")

# View history
history = chat.get_history(n=3)  # Last 3 exchanges

# Clear when needed
chat.clear_history()
```

### Custom System Prompts

```python
custom_prompt = """You are an expert legal analyst.
Focus on identifying key legal terms and potential issues.
Cite specific sections and page numbers."""

chat = StreamingPDFChat(
    engine,
    llm,
    system_prompt=custom_prompt,
    context_pages=5
)
```

### Parameter Overrides

```python
# High creativity
response = chat.ask(
    "Generate creative insights",
    temperature=1.0,
    max_tokens=800
)

# High precision
response = chat.ask(
    "Extract exact dates",
    temperature=0.1,
    max_tokens=200
)
```

### Score Filtering

```python
# Get high-confidence results only
results = engine.query("topic", top_k=20)
filtered = [r for r in results if r['score'] >= 0.7]
```

### Batch Processing

```python
queries = [
    "What is the summary?",
    "Who are the authors?",
    "What are the conclusions?"
]

for query in queries:
    results = engine.query(query, top_k=2)
    print(f"{query}: Page {results[0]['page']}")
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see LICENSE file for details

## Acknowledgments

Built on top of the excellent [ColPali](https://github.com/illuin-tech/colpali) project by Illuin Technology.

## Citation

If you use this library in your research, please cite the original ColPali paper:

```bibtex
@misc{faysse2024colpali,
      title={ColPali: Efficient Document Retrieval with Vision Language Models}, 
      author={Manuel Faysse and Hugues Sibille and Tony Wu and Bilel Omrani and Gautier Viaud and Céline Hudelot and Pierre Colombo},
      year={2024},
      eprint={2407.01449},
      archivePrefix={arXiv},
      primaryClass={cs.IR}
}
```

## Troubleshooting

### Common Issues

**"poppler not found"**
- Install poppler-utils for your OS (see Installation section)

**CUDA out of memory**
- Reduce `batch_size` parameter
- Lower PDF DPI
- Use `device="cpu"` instead

**Slow performance**
- Enable CUDA if available
- Increase `batch_size` if you have VRAM
- Process PDFs in smaller batches

**Model download fails**
- Check internet connection
- Models are downloaded from Hugging Face Hub
- Ensure you have ~5GB free disk space

## FAQ

**Q: How many PDFs can I index?**
A: Limited only by available RAM/VRAM. Each page takes ~50-100MB in memory depending on the model.

**Q: Can I use this for scanned documents?**
A: Yes! ColPali works with any PDF, including scanned images and documents with complex layouts.

**Q: What's the difference from traditional text-based RAG?**
A: ColPali uses visual understanding instead of just text extraction, so it can understand tables, figures, layouts, and visual elements that traditional RAG misses.

**Q: How accurate is the retrieval?**
A: ColPali achieves state-of-the-art results on document retrieval benchmarks, especially for visually rich documents.

**Q: Can I fine-tune the models?**
A: Yes, but that's beyond the scope of this library. See the [ColPali repository](https://github.com/illuin-tech/colpali) for fine-tuning details.

## Roadmap

- [ ] Streaming support for large PDFs
- [ ] Built-in LLM integrations (OpenAI, Anthropic, etc.)
- [ ] Web UI for easy testing
- [ ] Document preprocessing options
- [ ] Multi-modal result formatting
- [ ] Export/import index functionality
- [ ] Support for other document formats (DOCX, PPTX)

## Support

For issues, questions, or contributions:
- GitHub Issues: [your-repo/issues](https://github.com/yourusername/colpali-pdf-rag/issues)
- Documentation: [your-docs-site](https://your-docs-site.com)

## Links

- [ColPali Paper](https://arxiv.org/abs/2407.01449)
- [ColPali GitHub](https://github.com/illuin-tech/colpali)
- [Hugging Face Models](https://huggingface.co/vidore)