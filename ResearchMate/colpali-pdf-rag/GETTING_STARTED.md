# Research-Mate: Modular RAG Experimentation Platform

A highly configurable RAG (Retrieval-Augmented Generation) system designed for research and experimentation with different combinations of vector databases, embedding models, and LLM providers.

## What is This?

Research-Mate is a **modular research platform** that lets you easily mix and match:
- **4 Vision-Language Embedding Models** (ColQwen2, ColPali, CLIP, SigLIP)
- **5 Vector Database Backends** (Qdrant, Chroma, FAISS, Pinecone, Weaviate)
- **5 LLM Providers** (OpenAI, Gemini, Grok, Ollama, Local Llama)

Perfect for researchers who want to:
- **Benchmark** different embedding models on their domain
- **Compare** vector database performance
- **Test** cloud vs local LLM deployment
- **Measure** retrieval accuracy across different configurations
- **Experiment** with fully offline vs cloud-based RAG systems

## Architecture Overview

```
PDF Files
    ↓
[pdf2image] Convert to Images (200 DPI)
    ↓
[Embedding Model] ColQwen2 / ColPali / CLIP / SigLIP
    ↓
[Vector Store] Qdrant / Chroma / FAISS / Pinecone / Weaviate
    ↓
User Query → [Similarity Search] → Top-K Pages
    ↓
[LLM Provider] OpenAI / Gemini / Grok / Ollama / Llama
    ↓
Response + Citations
```

### Pluggable Components

| Component | Options | Use Cases |
|-----------|---------|-----------|
| **Embedding Models** | ColQwen2, ColPali, CLIP, SigLIP | Document understanding quality |
| **Vector Stores** | Qdrant, Chroma, FAISS, Pinecone, Weaviate | Performance, scalability, cost |
| **LLM Providers** | OpenAI, Gemini, Grok, Ollama, Llama | Response quality, cost, privacy |

All components use **factory patterns** and can be easily extended with custom implementations.

---

## Table of Contents

1. [Installation & Setup](#installation--setup)
2. [Quick Start](#quick-start)
3. [Testing Different Combinations](#testing-different-combinations)
4. [CLI Usage Reference](#cli-usage-reference)
5. [Programmatic Usage](#programmatic-usage)
6. [Component Details](#component-details)
7. [Advanced Configuration](#advanced-configuration)
8. [Benchmarking & Research](#benchmarking--research)
9. [Extending the System](#extending-the-system)
10. [Troubleshooting](#troubleshooting)

---

## Installation & Setup

### 1. System Requirements

- **Python**: 3.8 or higher
- **GPU**: CUDA-capable GPU recommended (10-20x faster), CPU works but slower
- **Memory**: 8GB+ RAM (16GB+ recommended for large PDFs)
- **Disk**: ~5GB for models (downloaded from Hugging Face)

### 2. Install Dependencies

First, install the core Python dependencies:

```bash
# Clone the repository
cd Research-Mate/ResearchMate/colpali-pdf-rag/

# Install Python packages
pip install torch transformers pillow pdf2image numpy colpali-engine
pip install openai google-generativeai  # For cloud LLMs

# Install vector store backends (choose what you need)
pip install qdrant-client  # For Qdrant
pip install chromadb      # For Chroma
pip install faiss-cpu     # For FAISS (CPU)
pip install faiss-gpu     # For FAISS (GPU) - requires CUDA
pip install pinecone-client  # For Pinecone
pip install weaviate-client  # For Weaviate
```

### 3. Install Poppler (for PDF rendering)

**macOS:**
```bash
brew install poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get install poppler-utils
```

**Windows:**
Download from [poppler-windows releases](https://github.com/oschwartz10612/poppler-windows/releases/) and add to PATH.

### 4. Setup External Services (Optional)

#### Qdrant (Recommended for Production)

```bash
# Run Qdrant locally with Docker
docker run -p 6333:6333 qdrant/qdrant

# Or install Qdrant binary
# See: https://qdrant.tech/documentation/quick-start/
```

#### Ollama (Recommended for Local/Offline LLMs)

```bash
# Install Ollama
# macOS/Linux: curl -fsSL https://ollama.com/install.sh | sh
# Windows: Download from https://ollama.com

# Start Ollama server
ollama serve

# Pull models
ollama pull mistral      # 7B model, fast
ollama pull llama2       # 7B model, good quality
ollama pull llama3.1     # 8B model, best quality
ollama pull neural-chat  # Optimized for chat
```

### 5. Set API Keys (for Cloud LLMs)

```bash
# OpenAI (GPT-4, GPT-3.5)
export OPENAI_API_KEY="sk-..."

# Google Gemini
export GOOGLE_API_KEY="..."

# X.AI Grok
export XAI_API_KEY="xai-..."
```

---

## Quick Start

### Fastest Way to Get Started (Using Ollama + Qdrant)

```bash
# 1. Start Qdrant (in another terminal)
docker run -p 6333:6333 qdrant/qdrant

# 2. Start Ollama and pull a model (in another terminal)
ollama serve
ollama pull mistral

# 3. Run the chatbot
python pdf_chatbot.py your_document.pdf --llm ollama --model mistral
```

### Using Cloud LLMs (OpenAI)

```bash
# With OpenAI GPT-4
python pdf_chatbot.py document.pdf \
  --llm openai \
  --api-key sk-your-key-here \
  --model gpt-4

# With Google Gemini
python pdf_chatbot.py document.pdf \
  --llm gemini \
  --api-key your-google-api-key \
  --model gemini-pro
```

### Multiple PDFs

```bash
python pdf_chatbot.py paper1.pdf paper2.pdf paper3.pdf \
  --llm ollama \
  --model mistral
```

---

## Testing Different Combinations

This is where Research-Mate shines - you can easily test **any combination** of components.

### Method 1: CLI Testing (Quick & Easy)

Test different combinations by changing command-line flags:

#### Example 1: ColQwen2 + Qdrant + GPT-4 (Best Quality)
```bash
python pdf_chatbot.py document.pdf \
  --embedding-model colqwen2 \
  --vector-store qdrant \
  --qdrant-url http://localhost:6333 \
  --llm openai \
  --api-key sk-... \
  --model gpt-4 \
  --context-pages 5
```

#### Example 2: CLIP + FAISS + Ollama (Fast & Offline)
```bash
python pdf_chatbot.py document.pdf \
  --embedding-model clip \
  --vector-store faiss \
  --llm ollama \
  --model mistral \
  --device cuda
```

#### Example 3: ColPali + Chroma + Local Llama (Privacy-First)
```bash
python pdf_chatbot.py document.pdf \
  --embedding-model colpali \
  --vector-store chroma \
  --chroma-dir ./my_chroma_db \
  --llm llama \
  --model meta-llama/Llama-3.1-8B-Instruct \
  --device cuda
```

#### Example 4: SigLIP + Pinecone + Gemini (Cloud Production)
```bash
python pdf_chatbot.py document.pdf \
  --embedding-model siglip \
  --vector-store pinecone \
  --api-key your-pinecone-key \
  --pinecone-env us-west1-gcp \
  --llm gemini \
  --model gemini-pro
```

### Method 2: Programmatic Testing (For Research)

Create a Python script to systematically test all combinations:

```python
#!/usr/bin/env python3
"""
test_combinations.py - Systematically test RAG configurations
"""
import itertools
import time
from colpali import PDFRagEngine, StreamingPDFChat, LLMFactory

# Define test matrix
EMBEDDINGS = ["colqwen2", "colpali", "clip", "siglip"]
VECTOR_STORES = ["qdrant", "chroma", "faiss"]
LLMS = ["ollama", "openai"]  # Add more as needed

# Test document
PDF_FILE = "test_document.pdf"
TEST_QUERY = "What are the main findings?"

# Results storage
results = []

for emb, store, llm in itertools.product(EMBEDDINGS, VECTOR_STORES, LLMS):
    config_name = f"{emb}+{store}+{llm}"
    print(f"\n{'='*70}")
    print(f"Testing: {config_name}")
    print(f"{'='*70}")

    try:
        # 1. Create engine
        start_time = time.time()

        store_config = {}
        if store == "qdrant":
            store_config = {"url": "http://localhost:6333", "collection_name": f"test_{emb}"}
        elif store == "chroma":
            store_config = {"persist_directory": f"./chroma_{emb}"}

        engine = PDFRagEngine(
            embedding_model=emb,
            vector_store=store,
            store_config=store_config,
            device="cuda"
        )

        # 2. Index PDF
        engine.add_pdf(PDF_FILE)
        index_time = time.time() - start_time

        # 3. Create LLM
        llm_config = {}
        if llm == "ollama":
            llm_config = {"model_name": "mistral", "base_url": "http://localhost:11434"}
        elif llm == "openai":
            llm_config = {"api_key": "sk-...", "model_name": "gpt-3.5-turbo"}

        llm_instance = LLMFactory.create(llm, **llm_config)

        # 4. Query
        chat = StreamingPDFChat(engine, llm_instance, context_pages=3)

        start_time = time.time()
        result = chat.ask_with_sources(TEST_QUERY)
        query_time = time.time() - start_time

        # 5. Record results
        results.append({
            'config': config_name,
            'embedding': emb,
            'vector_store': store,
            'llm': llm,
            'index_time': index_time,
            'query_time': query_time,
            'response_length': len(result['response']),
            'num_sources': len(result['sources']),
            'top_score': result['sources'][0]['score'] if result['sources'] else 0,
            'status': 'SUCCESS'
        })

        print(f"✅ SUCCESS")
        print(f"   Index time: {index_time:.2f}s")
        print(f"   Query time: {query_time:.2f}s")
        print(f"   Top score: {results[-1]['top_score']:.3f}")
        print(f"   Response preview: {result['response'][:100]}...")

    except Exception as e:
        print(f"❌ FAILED: {e}")
        results.append({
            'config': config_name,
            'embedding': emb,
            'vector_store': store,
            'llm': llm,
            'status': 'FAILED',
            'error': str(e)
        })

# 6. Generate report
print(f"\n{'='*70}")
print("BENCHMARK RESULTS SUMMARY")
print(f"{'='*70}\n")

import pandas as pd
df = pd.DataFrame([r for r in results if r['status'] == 'SUCCESS'])

if not df.empty:
    print("Performance Metrics:")
    print(df[['config', 'index_time', 'query_time', 'top_score']].to_string(index=False))

    print(f"\nFastest Indexing: {df.loc[df['index_time'].idxmin()]['config']}")
    print(f"Fastest Query: {df.loc[df['query_time'].idxmin()]['config']}")
    print(f"Best Retrieval Score: {df.loc[df['top_score'].idxmax()]['config']}")

# Save results
df.to_csv('benchmark_results.csv', index=False)
print("\n✅ Results saved to benchmark_results.csv")
```

Run it:
```bash
python test_combinations.py
```

### Method 3: Configuration Files (Reproducible Research)

Create YAML configs for different experiments:

**config_production.yaml:**
```yaml
name: "Production Configuration"
embedding_model: "colqwen2"
vector_store: "qdrant"
store_config:
  url: "https://your-qdrant-cloud.io:6333"
  collection_name: "production_docs"
  api_key: "your-qdrant-api-key"
llm_provider: "openai"
llm_config:
  model_name: "gpt-4"
  temperature: 0.7
context_pages: 5
```

**config_offline.yaml:**
```yaml
name: "Fully Offline Configuration"
embedding_model: "clip"
vector_store: "faiss"
store_config:
  use_gpu: true
  index_type: "flat"
llm_provider: "ollama"
llm_config:
  model_name: "mistral"
  base_url: "http://localhost:11434"
  temperature: 0.7
context_pages: 3
```

Load and run:
```python
import yaml
from colpali import PDFRagEngine, StreamingPDFChat, LLMFactory

with open('config_production.yaml') as f:
    config = yaml.safe_load(f)

engine = PDFRagEngine(
    embedding_model=config['embedding_model'],
    vector_store=config['vector_store'],
    store_config=config['store_config']
)

engine.add_pdf("document.pdf")

llm = LLMFactory.create(config['llm_provider'], **config['llm_config'])
chat = StreamingPDFChat(engine, llm, context_pages=config['context_pages'])

result = chat.ask("What is this about?")
```

---

## CLI Usage Reference

### Complete CLI Syntax

```bash
python pdf_chatbot.py <pdf_files...> [options]
```

### All Available Options

#### Required Arguments
```bash
pdf_paths                   One or more PDF files to index
```

#### LLM Configuration
```bash
--llm {openai,gemini,grok,ollama,llama}
                           LLM provider (default: openai)
--api-key API_KEY          API key for cloud LLMs
--model MODEL              Model name (e.g., gpt-4, mistral, llama2)
--temperature TEMP         Sampling temperature 0.0-1.0 (default: 0.7)
--ollama-url URL           Ollama server URL (default: http://localhost:11434)
--top-k K                  Top-k sampling for Ollama (default: 40)
--top-p P                  Top-p sampling for Ollama (default: 0.9)
```

#### Embedding Configuration
```bash
--embedding-model {colqwen2,colpali,clip,siglip}
                           Vision-language model (default: colqwen2)
```

#### Vector Store Configuration
```bash
--vector-store {faiss,faiss_hybrid,qdrant,chroma,pinecone,weaviate}
                           Vector database backend (default: qdrant)
--qdrant-url URL           Qdrant server URL (default: http://localhost:6333)
--qdrant-api-key KEY       Qdrant API key (for Qdrant Cloud)
--qdrant-collection NAME   Collection name (default: colpali_docs)
--chroma-dir PATH          Chroma persistence directory
--pinecone-env ENV         Pinecone environment
```

#### Processing Options
```bash
--device {cuda,cpu}        Processing device (default: auto)
--extract-text             Enable text extraction for hybrid search
--context-pages N          Number of context pages (default: 3)
--dpi N                    PDF rendering DPI (default: 200)
--debug                    Enable debug logging
```

### Common CLI Examples

```bash
# Minimal (uses defaults: colqwen2 + qdrant + openai)
python pdf_chatbot.py doc.pdf --api-key sk-...

# Fully offline with Ollama
python pdf_chatbot.py doc.pdf --llm ollama --model mistral

# High quality with GPT-4
python pdf_chatbot.py doc.pdf --llm openai --model gpt-4 --api-key sk-...

# Multiple PDFs with custom context
python pdf_chatbot.py doc1.pdf doc2.pdf doc3.pdf \
  --llm ollama --model llama2 --context-pages 5

# With hybrid search
python pdf_chatbot.py doc.pdf \
  --vector-store faiss_hybrid \
  --extract-text \
  --llm ollama --model mistral

# Debugging
python pdf_chatbot.py doc.pdf --llm ollama --model mistral --debug
```

### Interactive Commands

Once the chatbot is running:

```
help, ?         Show help message
stats           Display index statistics
history         Show conversation history
clear           Clear conversation history
sources         Show sources from last answer
quit, exit      Exit chatbot
```

---

## Programmatic Usage

For research scripts and automation:

### Basic Usage

```python
from colpali import PDFRagEngine, StreamingPDFChat, LLMFactory

# 1. Create RAG engine
engine = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="qdrant",
    store_config={"url": "http://localhost:6333"},
    device="cuda"
)

# 2. Index documents
engine.add_pdf("document.pdf", doc_id="doc1")
engine.add_pdf("another.pdf", doc_id="doc2", extract_text=True)

# 3. Create LLM
llm = LLMFactory.create("ollama", model_name="mistral")

# 4. Create chat interface
chat = StreamingPDFChat(engine, llm, context_pages=3)

# 5. Query
result = chat.ask_with_sources("What are the key findings?")
print(result['response'])

for src in result['sources']:
    print(f"- {src['citation']} (score: {src['score']:.3f})")
```

### Direct Engine Queries

```python
# Query engine directly (without chat interface)
results = engine.query(
    "machine learning",
    top_k=5,
    return_images=True,
    return_text=True
)

for r in results:
    print(f"Page {r['page']} from {r['doc_id']} (score: {r['score']:.3f})")
    r['image'].save(f"page_{r['page']}.png")
```

### Save and Load

```python
# Save indexed documents
engine.save("./my_index")

# Load later
engine = PDFRagEngine.load(
    "./my_index",
    embedding_model="colqwen2",
    device="cuda"
)
```

---

## Component Details

### Embedding Models

| Model | Dimension | Best For | Speed | Memory |
|-------|-----------|----------|-------|--------|
| **ColQwen2** | 1024 | Documents (tables, figures) | Medium | High |
| **ColPali** | 768 | Documents (lightweight) | Fast | Medium |
| **CLIP** | 768 | General images | Fast | Medium |
| **SigLIP** | 768 | Efficiency-focused | Fastest | Low |

**Usage:**
```python
engine = PDFRagEngine(embedding_model="colqwen2")  # Best quality
engine = PDFRagEngine(embedding_model="clip")      # Fast & general
```

### Vector Stores

| Store | Type | Best For | Pros | Cons |
|-------|------|----------|------|------|
| **Qdrant** | Local/Cloud | Production | Scalable, fast, filters | Needs setup |
| **Chroma** | Embedded | Prototyping | No setup, simple | Limited scale |
| **FAISS** | Local | Speed | Fastest, GPU support | No persistence |
| **Pinecone** | Cloud | Serverless | Managed, scalable | Cost, latency |
| **Weaviate** | Local/Cloud | Advanced | GraphQL, flexible | Complex |

**Usage:**
```python
# Qdrant (recommended)
engine = PDFRagEngine(
    vector_store="qdrant",
    store_config={"url": "http://localhost:6333", "collection_name": "docs"}
)

# Chroma (simple)
engine = PDFRagEngine(
    vector_store="chroma",
    store_config={"persist_directory": "./chroma_db"}
)

# FAISS (fast)
engine = PDFRagEngine(
    vector_store="faiss",
    store_config={"use_gpu": True, "index_type": "flat"}
)
```

### LLM Providers

| Provider | Type | Best For | Cost | Latency |
|----------|------|----------|------|---------|
| **OpenAI** | Cloud API | Quality (GPT-4) | $$$ | Low |
| **Gemini** | Cloud API | Google ecosystem | $$ | Low |
| **Grok** | Cloud API | Experimental | $$ | Medium |
| **Ollama** | Local HTTP | Offline, privacy | Free | Medium |
| **Llama** | Local HF | Full control | Free | High |

**Usage:**
```python
# OpenAI
llm = LLMFactory.create("openai", api_key="sk-...", model_name="gpt-4")

# Ollama (recommended for local)
llm = LLMFactory.create("ollama", model_name="mistral", base_url="http://localhost:11434")

# Local Llama
llm = LLMFactory.create("llama", model_name="meta-llama/Llama-3.1-8B-Instruct", device="cuda")
```

---

## Advanced Configuration

### Hybrid Search (Dense + BM25)

```bash
python pdf_chatbot.py document.pdf \
  --vector-store faiss_hybrid \
  --extract-text \
  --llm ollama --model mistral
```

### Custom System Prompts

```python
chat = StreamingPDFChat(
    engine,
    llm,
    system_prompt="""You are an expert legal analyst.
    Focus on identifying key legal terms and potential issues.
    Always cite specific page numbers.""",
    context_pages=5
)
```

### Filtering by Document

```python
# Add PDFs with IDs
engine.add_pdf("paper_2023.pdf", doc_id="2023")
engine.add_pdf("paper_2024.pdf", doc_id="2024")

# Search only 2024 papers (Qdrant only)
results = engine.query(
    "methodology",
    top_k=5,
    filter_dict={"doc_id": "2024"}
)
```

### Multi-Model Chat

```python
from colpali import MultiModelChat

# Use fast model for simple queries, powerful for complex ones
chat = MultiModelChat(engine, default_llm)
chat.set_retrieval_llm("ollama", model_name="mistral")
chat.set_reasoning_llm("openai", model_name="gpt-4", api_key="sk-...")

# Auto-selects appropriate model
response = chat.ask("What's on page 5?")      # Uses Ollama
response = chat.ask("Analyze methodology")    # Uses GPT-4
```

---

## Benchmarking & Research

### Key Metrics to Track

1. **Indexing Time**: Time to embed and store all pages
2. **Query Time**: End-to-end query latency
3. **Retrieval Quality**: Relevance scores and accuracy
4. **Memory Usage**: RAM/VRAM consumption
5. **Cost**: API costs for cloud services

### Sample Benchmark Script

See [Method 2: Programmatic Testing](#method-2-programmatic-testing-for-research) above for a complete benchmarking script.

### Recommended Test Datasets

- Scientific papers (for technical content)
- Legal documents (for complex layouts)
- Financial reports (for tables/charts)
- Scanned books (for OCR quality)

---

## Extending the System

### Custom Embedding Model

```python
from colpali.models import BaseEmbeddingModel, EmbeddingModelFactory
import torch

class MyCustomModel(BaseEmbeddingModel):
    def __init__(self, model_path: str, device: str = "cuda"):
        self._device = device
        self._dimension = 768
        # Load your model

    def encode_images(self, file_name, images_path, batch_size=4):
        # Your implementation
        return embeddings

    def encode_text(self, text):
        # Your implementation
        return embeddings

    def get_dimension(self):
        return self._dimension

    def get_device(self):
        return self._device

# Register
EmbeddingModelFactory.register("mymodel", MyCustomModel)

# Use
engine = PDFRagEngine(embedding_model="mymodel", model_config={"model_path": "..."})
```

### Custom Vector Store

```python
from colpali.stores import BaseVectorStore, VectorStoreFactory

class MyVectorStore(BaseVectorStore):
    def add_embeddings(self, embeddings, metadata, texts=None):
        # Store embeddings
        pass

    def search(self, query_embedding, top_k=5, **kwargs):
        # Search and return results
        return results

    # Implement: clear(), save(), load(), __len__(), get_stats()

# Register
VectorStoreFactory.register("mystore", MyVectorStore)

# Use
engine = PDFRagEngine(vector_store="mystore", store_config={...})
```

### Custom LLM Provider

```python
from colpali import BaseLLMProvider, LLMFactory

class MyLLMProvider(BaseLLMProvider):
    def __init__(self, model_name: str, api_key: str = None, **kwargs):
        super().__init__(model_name, **kwargs)
        # Initialize your LLM client

    def generate(self, prompt: str, **kwargs) -> str:
        # Generate response
        return response

# Register
LLMFactory.register("myllm", MyLLMProvider)

# Use
llm = LLMFactory.create("myllm", api_key="...", model_name="my-model")
```

---

## Troubleshooting

### Common Issues

**"poppler not found"**
```bash
# macOS
brew install poppler

# Ubuntu
sudo apt-get install poppler-utils
```

**"CUDA out of memory"**
```python
# Reduce batch size
engine = PDFRagEngine(batch_size=2)  # Default is 4

# Or use CPU
engine = PDFRagEngine(device="cpu")
```

**"Qdrant connection refused"**
```bash
# Start Qdrant
docker run -p 6333:6333 qdrant/qdrant

# Or check if it's running
curl http://localhost:6333/health
```

**"Ollama connection error"**
```bash
# Start Ollama
ollama serve

# Check if running
curl http://localhost:11434/api/tags

# Pull a model
ollama pull mistral
```

**Slow performance**
```python
# Use GPU
engine = PDFRagEngine(device="cuda")

# Increase batch size (if you have VRAM)
engine = PDFRagEngine(batch_size=8)

# Lower PDF quality
engine.add_pdf("doc.pdf", dpi=150)  # Default is 200
```

**Import errors**
```bash
# Make sure colpali package is in Python path
export PYTHONPATH="${PYTHONPATH}:/path/to/Research-Mate/ResearchMate/colpali-pdf-rag"

# Or install as package
cd Research-Mate/ResearchMate/colpali-pdf-rag
pip install -e .
```

---

## Project Structure

```
Research-Mate/ResearchMate/colpali-pdf-rag/
├── colpali/                    # Main library
│   ├── __init__.py
│   ├── engine.py              # PDFRagEngine (orchestrator)
│   ├── chat.py                # StreamingPDFChat & MultiModelChat
│   ├── llm_factory.py         # LLM provider factory
│   ├── models/                # Embedding models
│   │   ├── colqwen2_model.py
│   │   ├── colpali_model.py
│   │   ├── clip_model.py
│   │   └── siglip_model.py
│   └── stores/                # Vector stores
│       ├── qdrant_store.py
│       ├── chroma_store.py
│       ├── faiss_store.py
│       ├── pinecone_store.py
│       └── weaviate_store.py
├── pdf_chatbot.py             # 🎯 CLI Entry Point
├── Examples/
│   ├── basic_usage.py         # Configuration examples
│   └── ollama_example.py      # Ollama integration
└── README.md                  # This file
```

---

## Performance Tips

1. **Use GPU**: 10-20x faster for embedding generation
2. **Batch Size**: Increase if you have VRAM (4 → 8 or 16)
3. **DPI**: Lower for speed (150), higher for quality (300)
4. **Context Pages**: Balance quality (5) vs speed (1-2)
5. **Vector Store**: FAISS for speed, Qdrant for scale
6. **Embedding Model**: CLIP/SigLIP for speed, ColQwen2 for quality
7. **LLM**: Ollama for offline, OpenAI for quality

---

## FAQ

**Q: Which combination should I use?**
A: For **quality**: ColQwen2 + Qdrant + GPT-4. For **speed**: CLIP + FAISS + Ollama. For **privacy**: Any model + FAISS + Local Llama.

**Q: Can I use this offline?**
A: Yes! Use: CLIP/ColPali + FAISS/Chroma + Ollama/Local Llama.

**Q: How much does it cost?**
A: Local setup is free. Cloud LLMs cost $0.01-0.10 per query (OpenAI/Gemini). Vector stores like Pinecone cost ~$70/mo.

**Q: How accurate is retrieval?**
A: ColQwen2 achieves state-of-the-art results on document benchmarks. Expect 85-95% relevance for top-3 results on well-formatted PDFs.

**Q: Can I fine-tune models?**
A: Yes, but it's outside this library's scope. See [ColPali repo](https://github.com/illuin-tech/colpali) for fine-tuning.

**Q: Does it work with scanned PDFs?**
A: Yes! Vision-based models (ColPali, ColQwen2) work with any PDF, including scans.

---

## Citation

If you use this in research, please cite:

```bibtex
@misc{faysse2024colpali,
    title={ColPali: Efficient Document Retrieval with Vision Language Models},
    author={Manuel Faysse and Hugues Sibille and Tony Wu and Bilel Omrani and Gautier Viaud and Céline Hudelot and Pierre Colombo},
    year={2024},
    eprint={2407.01449},
    archivePrefix={arXiv}
}
```

---

## License

MIT License - See LICENSE file for details.

---

## Contributing

Contributions welcome! Areas for improvement:
- New embedding models
- New vector store backends
- New LLM providers
- Performance optimizations
- Documentation improvements

---

## Support

For issues or questions:
- **GitHub Issues**: Report bugs and request features
- **Documentation**: Check Examples/ directory
- **Community**: Share your research findings!

---

**Happy Researching! 🚀📚**
