# VLM-RAG Configuration Guide - Happy Path Setup

This guide ensures your VLM-based RAG application is properly configured and working correctly.

## Architecture Overview

Your RAG application follows this pipeline:

```
PDF File
   ↓
[Step 1] Convert to Page-wise Images (pdf2image, PIL)
   ↓ (Each page becomes an image)
[Step 2] Convert Images to Embeddings (ColQwen2 VLM)
   ↓ (Multi-vector embeddings: 1024-dimensional)
[Step 3] Store Embeddings in Vector DB (Qdrant)
   ↓ (Using max-pooling + cosine similarity)
[Step 4] Initialize Chat Interface with System Prompts
   ↓
[Step 5] User Query → Convert to Embedding
   ↓
[Step 6] Semantic Similarity Search in Qdrant
   ↓ (Top-K retrieval using cosine similarity)
[Step 7] Build Context Prompt with Retrieved Pages
   ↓
[Step 8] Generate Response via Ollama (qwen2.5:3b)
   ↓
[Step 9] Return Grounded Answer with Citations
   ↓
User Gets: Answer + PDF Page References
```

## Happy Path Configuration

### Component 1: Embedding Model - ColQwen2

**What it does:** Converts PDF page images to 1024-dimensional multi-vector embeddings

**Configuration:**
```python
from colpali import PDFRagEngine

engine = PDFRagEngine(
    embedding_model="colqwen2",  # Visual document understanding
    model_config={
        "device": "cuda"  # Use GPU for speed
    }
)
```

**Installation:**
```bash
pip install colpali-engine
```

**Verify:**
```python
from colpali import EmbeddingModelFactory
model = EmbeddingModelFactory.create("colqwen2", device="cuda")
print(model.get_dimension())  # Should be 1024
```

### Component 2: Vector Store - Qdrant

**What it does:** Stores embeddings and performs cosine similarity search

**Configuration:**
```python
engine = PDFRagEngine(
    vector_store="qdrant",
    store_config={
        "collection_name": "colpali_docs",
        "url": "http://localhost:6333",  # For remote Qdrant
        # OR for in-memory (testing):
        # "path": ":memory:"
    }
)
```

**Installation & Setup:**

*Option A: Local Qdrant (Recommended for development)*
```bash
pip install qdrant-client
# In-memory Qdrant will be created automatically
```

*Option B: Docker Qdrant Server (For production)*
```bash
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
# Then configure with URL
```

**Verify:**
```python
from colpali import VectorStoreFactory
store = VectorStoreFactory.create("qdrant", dimension=1024, path=":memory:")
print(len(store))  # Should work
```

**Key Features Used:**
- Multi-vector support (max-pooling)
- Cosine similarity (configured via Distance.COSINE)
- Metadata filtering (doc_id, page_num)

### Component 3: LLM - Ollama (qwen2.5:3b)

**What it does:** Generates grounded responses from retrieved context

**Installation & Setup:**
```bash
# 1. Download Ollama from https://ollama.ai
# 2. Start Ollama server
ollama serve

# 3. In another terminal, pull model
ollama pull qwen2.5:3b
```

**Configuration:**
```python
from colpali import create_ollama_llm

llm = create_ollama_llm(
    model_name="qwen2.5:3b",
    temperature=0.3,      # Lower for more precise answers
    top_k=40,            # Token filtering
    top_p=0.9,           # Nucleus sampling
    num_predict=256      # Max output tokens
)
```

**Verify:**
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Should output list of available models including qwen2.5:3b
```

---

## Complete Happy Path Example

```python
#!/usr/bin/env python3
"""
Complete VLM RAG Pipeline - Happy Path
Configuration: ColQwen2 + Qdrant + Ollama
"""

from pathlib import Path
from colpali import (
    PDFRagEngine,
    StreamingPDFChat,
    create_ollama_llm
)

# ============================================================================
# Step 1: Initialize Components
# ============================================================================

# Embedding Model: ColQwen2 (1024-dimensional multi-vector)
print("📚 Initializing RAG Engine...")
engine = PDFRagEngine(
    embedding_model="colqwen2",
    model_config={
        "device": "cuda"  # Use GPU
    },
    vector_store="qdrant",
    store_config={
        "collection_name": "my_documents",
        "url": "http://localhost:6333",  # Local Qdrant
    },
    device="cuda",
    batch_size=4
)

print(f"✓ Engine created")
print(f"  Embedding Model: ColQwen2 (dim={engine.embedding_model.get_dimension()})")
print(f"  Vector Store: Qdrant with cosine similarity")
print(f"  Device: {engine.device}")

# ============================================================================
# Step 2: Index PDF Documents
# ============================================================================

# PDF → Images → Embeddings → Vector DB
pdf_file = Path("your_document.pdf")
print(f"\n📄 Processing PDF: {pdf_file}")

n_pages = engine.add_pdf(
    pdf_file,
    doc_id="document_1",
    dpi=200,
    extract_text=False  # Optional: OCR text extraction
)

print(f"✓ PDF processed: {n_pages} pages indexed")
print(f"  Each page → Image → Multi-vector Embedding → Qdrant")

# ============================================================================
# Step 3: Initialize Chat with LLM
# ============================================================================

# Create LLM
print("\n🤖 Loading LLM...")
llm = create_ollama_llm(
    model_name="qwen2.5:3b",
    temperature=0.3,   # Precise, grounded answers
    top_k=40,
    top_p=0.9
)
print("✓ Ollama (qwen2.5:3b) ready")

# Create Chat Interface
print("\n💬 Creating Chat Interface...")
chat = StreamingPDFChat(
    engine,
    llm,
    context_pages=3,      # Retrieve 3 pages per query
    include_metadata=True # Include citations
)
print("✓ Chat interface ready")

# ============================================================================
# Step 4: Query with Semantic Search & Grounded Responses
# ============================================================================

print("\n" + "="*70)
print("  Chat Session")
print("="*70)

questions = [
    "What is the main topic of this document?",
    "Explain the key concepts mentioned",
    "What are the conclusions?"
]

for question in questions:
    print(f"\n👤 User: {question}")
    
    # Step 4a: Query Embedding
    # Question → Text Encoding → Embedding
    
    # Step 4b: Semantic Search
    # Embedding → Cosine Similarity Search in Qdrant
    # (Automatically done in engine.query)
    
    # Step 4c: Context Retrieval
    # Top-K pages retrieved with citations
    
    # Step 4d: Response Generation
    # Context + Question → LLM → Grounded Response
    
    result = chat.ask_with_sources(question)
    
    print(f"\n🤖 Assistant: {result['response']}")
    print(f"\n📚 Sources (grounded in PDF):")
    for i, source in enumerate(result['sources'], 1):
        print(f"   [{i}] {source['citation']} (similarity: {source['score']:.3f})")

print("\n" + "="*70)
```

---

## Configuration Checklist

### Pre-requisites
- [ ] Python 3.8+
- [ ] CUDA-capable GPU (recommended, CPU works too)
- [ ] 8GB+ RAM

### Dependencies
- [ ] `colpali-engine` - For ColQwen2 VLM
- [ ] `qdrant-client` - For vector store
- [ ] `ollama` - Downloaded from ollama.ai
- [ ] `torch` - Deep learning framework
- [ ] `pdf2image` - PDF to image conversion
- [ ] `requests` - For Ollama API calls

### Installation
```bash
# Essential
pip install colpali-engine qdrant-client torch pdf2image requests

# Optional
pip install pytesseract  # For OCR text extraction

# Ollama
# Download from https://ollama.ai and install
```

### Services to Start

Before running your app:

```bash
# Terminal 1: Ollama Server
ollama serve

# Terminal 2: (Optional) Qdrant Server
# docker run -p 6333:6333 qdrant/qdrant

# Terminal 3: Your Application
python your_rag_app.py
```

---

## Data Flow Validation

### 1. PDF → Images
```python
from pdf2image import convert_from_path
images = convert_from_path("document.pdf", dpi=200)
print(f"✓ {len(images)} page images created")
```

### 2. Images → Embeddings (ColQwen2)
```python
from colpali import EmbeddingModelFactory
model = EmbeddingModelFactory.create("colqwen2")
embeddings = model.encode_images(images)
print(f"✓ Embeddings shape: {embeddings.shape}")
# Should be: (n_pages, n_tokens, 1024) for multi-vector
# After max-pooling: (n_pages, 1024)
```

### 3. Embeddings → Vector DB (Qdrant)
```python
from colpali import VectorStoreFactory
store = VectorStoreFactory.create("qdrant", dimension=1024)
store.add_embeddings(embeddings, metadata_list)
print(f"✓ {len(store)} embeddings stored in Qdrant")
```

### 4. Query → Similarity Search
```python
query_embedding = model.encode_text("What is this about?")
results = store.search(query_embedding, top_k=3)
for r in results:
    print(f"✓ {r['doc_id']}, Page {r['page']}: {r['score']:.3f}")
    # Score is cosine similarity [0, 1]
```

### 5. Context → LLM → Response
```python
response = llm.generate(prompt_with_context)
# Response is grounded in retrieved pages
# Citations automatically included
```

---

## Performance Tuning

### Batch Size (for image encoding)
```python
engine = PDFRagEngine(
    batch_size=4  # Adjust based on GPU memory
    # 4 for 12GB VRAM, 8 for 24GB, 1 for 6GB
)
```

### Context Pages (for relevance)
```python
chat = StreamingPDFChat(
    engine,
    llm,
    context_pages=3  # More = more context but slower
)
```

### LLM Parameters (for answer quality)
```python
llm = create_ollama_llm(
    temperature=0.3,    # 0.0-0.3: Precise
                       # 0.4-0.7: Balanced
                       # 0.8-1.0: Creative
    top_k=40,          # Smaller = more focused
    top_p=0.9          # Nucleus sampling threshold
)
```

---

## Troubleshooting

### Issue: "colpali-engine not found"
```bash
pip install colpali-engine
```

### Issue: "qdrant-client not found"
```bash
pip install qdrant-client
```

### Issue: "Cannot connect to Ollama"
```bash
# Make sure Ollama is running
ollama serve
```

### Issue: "qwen2.5:3b model not found"
```bash
ollama pull qwen2.5:3b
```

### Issue: Out of GPU Memory
```python
# Reduce batch size
engine = PDFRagEngine(batch_size=1)

# Or reduce context pages
chat = StreamingPDFChat(engine, llm, context_pages=1)
```

---

## Testing Your Setup

Run the end-to-end test:
```bash
python test_e2e_happy_path.py
```

This will:
1. ✅ Verify all dependencies
2. ✅ Test ColQwen2 embedding model
3. ✅ Test Qdrant vector store with cosine similarity
4. ✅ Test Ollama connection and qwen2.5:3b model
5. ✅ Test RAG engine initialization
6. ✅ Test full pipeline with sample PDF
7. ✅ Test grounded chat with citations

Expected output:
```
✅ All tests passed!
Your VLM RAG pipeline is ready to use!
```

---

## What's Happening Under the Hood

### ColQwen2 Multi-Vector Embeddings
- Each page image → 1024-dimensional embeddings
- Multiple tokens per image (n_tokens × 1024)
- Max-pooling for similarity search (1024-dimensional)
- Captures visual layout, text, and structure

### Qdrant Cosine Similarity
- Stores max-pooled embeddings (1024-dim vectors)
- Compares with query embedding via cosine distance
- Returns Top-K results sorted by similarity
- Similarity score: [0, 1] where 1 = perfect match

### Citation Grounding
- Retrieved pages stored with metadata (doc_id, page_num)
- Context built with explicit page references
- LLM generates response from grounded context
- User sees: Answer + Page Citations

---

## Success Criteria

Your setup is correct when:

1. ✅ PDF loads without errors
2. ✅ Images generate without errors (visible with PIL)
3. ✅ Embeddings have shape (n_pages, n_tokens, 1024)
4. ✅ Qdrant stores embeddings without errors
5. ✅ Queries return results with similarity scores [0, 1]
6. ✅ LLM generates responses (no connection errors)
7. ✅ Responses include citations (doc_id, page_num)
8. ✅ Results are semantically relevant to queries

---

## Next Steps

1. Run `test_e2e_happy_path.py` to validate setup
2. Load your own PDF with `engine.add_pdf("your_pdf.pdf")`
3. Ask questions via `chat.ask("Your question")`
4. Review citations for accuracy
5. Adjust temperature/context_pages for optimal results

Your VLM RAG system is now ready! 🚀
