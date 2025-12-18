"""
examples/configurable_system_examples.py
Examples showing the configurable vector stores and embedding models
"""

# ============================================================================
# Example 1: Using Different Vector Stores
# ============================================================================

from colpali_rag import PDFRagEngine, StreamingPDFChat, create_openai_llm

# FAISS (default - fast, local)
engine_faiss = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="faiss",
    store_config={"use_gpu": True, "index_type": "flat"}
)

# Qdrant (scalable, production-ready)
engine_qdrant = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="qdrant",
    store_config={
        "collection_name": "my_documents",
        "url": "http://localhost:6333"
    }
)

# Chroma (simple, embedded)
engine_chroma = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="chroma",
    store_config={
        "collection_name": "my_docs",
        "persist_directory": "./chroma_db"
    }
)

# Pinecone (cloud, managed)
engine_pinecone = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="pinecone",
    store_config={
        "index_name": "colpali-docs",
        "api_key": "your-api-key",
        "environment": "us-west1-gcp"
    }
)

# Weaviate (GraphQL, cloud/local)
engine_weaviate = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="weaviate",
    store_config={
        "class_name": "ColPaliDoc",
        "url": "http://localhost:8080"
    }
)

# Add PDF and query
engine_faiss.add_pdf("document.pdf")
results = engine_faiss.query("What is the main topic?", top_k=5)


# ============================================================================
# Example 2: Using Different Embedding Models
# ============================================================================

# ColQwen2 (best for documents)
engine_colqwen = PDFRagEngine(
    embedding_model="colqwen2",
    model_config={"model_name": "vidore/colqwen2-v0.1"}
)

# ColPali (original, lightweight)
engine_colpali = PDFRagEngine(
    embedding_model="colpali",
    model_config={"model_name": "vidore/colpali-v1.2"}
)

# CLIP (general vision-language)
engine_clip = PDFRagEngine(
    embedding_model="clip",
    model_config={"model_name": "openai/clip-vit-large-patch14"}
)

# SigLIP (efficient alternative)
engine_siglip = PDFRagEngine(
    embedding_model="siglip",
    model_config={"model_name": "google/siglip-base-patch16-224"}
)

engine_colqwen.add_pdf("paper.pdf")
results = engine_colqwen.query("methodology", top_k=3)


# ============================================================================
# Example 3: Custom Embedding Model
# ============================================================================

from colpali_rag.models import BaseEmbeddingModel, EmbeddingModelFactory
import torch
from PIL import Image
from typing import List, Union

class CustomEmbeddingModel(BaseEmbeddingModel):
    """Custom embedding model implementation"""
    
    def __init__(self, model_path: str, device: str = "cuda"):
        self._device = device
        # Load your custom model here
        # self.model = load_model(model_path)
        self._dimension = 768  # Your model's dimension
    
    def encode_images(self, images: List[Image.Image], batch_size: int = 4) -> torch.Tensor:
        """Encode images to embeddings"""
        # Your implementation
        embeddings = []
        for i in range(0, len(images), batch_size):
            batch = images[i:i + batch_size]
            # Process batch with your model
            # batch_emb = self.model.encode(batch)
            # embeddings.append(batch_emb)
            pass
        # return torch.cat(embeddings, dim=0)
        return torch.randn(len(images), 100, self._dimension)  # Placeholder
    
    def encode_text(self, text: Union[str, List[str]]) -> torch.Tensor:
        """Encode text to embeddings"""
        if isinstance(text, str):
            text = [text]
        # Your implementation
        # return self.model.encode_text(text)
        return torch.randn(len(text), 50, self._dimension)  # Placeholder
    
    def get_dimension(self) -> int:
        return self._dimension
    
    def get_device(self) -> str:
        return self._device

# Register custom model
EmbeddingModelFactory.register("custom", CustomEmbeddingModel)

# Use custom model
engine_custom = PDFRagEngine(
    embedding_model="custom",
    model_config={"model_path": "/path/to/model"}
)


# ============================================================================
# Example 4: Custom Vector Store
# ============================================================================

from colpali_rag.stores import BaseVectorStore, VectorStoreFactory, PageMetadata
from typing import List, Dict, Any, Optional

class CustomVectorStore(BaseVectorStore):
    """Custom vector store implementation"""
    
    def __init__(self, dimension: int = 128, **kwargs):
        self.dimension = dimension
        self.embeddings = []
        self.metadata = []
    
    def add_embeddings(
        self,
        embeddings: torch.Tensor,
        metadata: List[PageMetadata],
        texts: Optional[List[str]] = None
    ) -> None:
        """Store embeddings"""
        for emb, meta in zip(embeddings, metadata):
            self.embeddings.append(emb)
            self.metadata.append(meta)
    
    def search(
        self,
        query_embedding: torch.Tensor,
        top_k: int = 5,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Search for similar embeddings"""
        # Compute similarities
        scores = []
        for doc_emb in self.embeddings:
            # Your similarity computation
            score = self._compute_similarity(query_embedding, doc_emb)
            scores.append(score)
        
        # Get top-k
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        
        results = []
        for idx in top_indices:
            meta = self.metadata[idx]
            results.append({
                'doc_id': meta.doc_id,
                'page': meta.page_num,
                'pdf_path': meta.pdf_path,
                'score': scores[idx],
                'text': meta.text_content or ''
            })
        
        return results
    
    def _compute_similarity(self, query_emb, doc_emb):
        # Your similarity logic
        return torch.cosine_similarity(query_emb.flatten(), doc_emb.flatten(), dim=0).item()
    
    def clear(self) -> None:
        self.embeddings = []
        self.metadata = []
    
    def save(self, path) -> None:
        # Save to disk
        pass
    
    @classmethod
    def load(cls, path) -> 'CustomVectorStore':
        # Load from disk
        return cls()
    
    def __len__(self) -> int:
        return len(self.metadata)
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            'total_pages': len(self.metadata),
            'dimension': self.dimension,
            'backend': 'custom'
        }

# Register custom store
VectorStoreFactory.register("custom", CustomVectorStore)

# Use custom store
engine_custom_store = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="custom",
    store_config={"dimension": 128}
)


# ============================================================================
# Example 5: Mixing and Matching
# ============================================================================

# ColQwen2 + Qdrant (production-ready)
engine_prod = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="qdrant",
    store_config={"url": "https://your-qdrant-cluster.io:6333"}
)

# CLIP + FAISS (fast prototyping)
engine_proto = PDFRagEngine(
    embedding_model="clip",
    vector_store="faiss",
    store_config={"use_gpu": True}
)

# Custom model + Pinecone (specialized use case)
engine_special = PDFRagEngine(
    embedding_model="custom",
    vector_store="pinecone",
    model_config={"model_path": "/path/to/model"},
    store_config={"index_name": "special-docs"}
)


# ============================================================================
# Example 6: Complete Pipeline with Configuration
# ============================================================================

from colpali_rag import create_pdf_rag, create_pdf_chat

# Create engine with specific configuration
engine = create_pdf_rag(
    ["doc1.pdf", "doc2.pdf", "doc3.pdf"],
    embedding_model="colqwen2",
    vector_store="qdrant",
    store_config={
        "collection_name": "my_knowledge_base",
        "url": "http://localhost:6333"
    },
    extract_text=True  # For hybrid search
)

# Create chat with LLM
llm = create_openai_llm()
chat = StreamingPDFChat(engine, llm)

# Query with citations
result = chat.ask_with_sources("What are the key findings?")
print(f"Answer: {result['response']}\n")
print("Citations:")
for src in result['sources']:
    print(f"  - {src['citation']} (score: {src['score']:.3f})")
    if 'text' in src:
        print(f"    Excerpt: {src['text'][:200]}...")


# ============================================================================
# Example 7: List Available Options
# ============================================================================

from colpali_rag import PDFRagEngine
from colpali_rag.stores import VectorStoreFactory
from colpali_rag.models import EmbeddingModelFactory

# List all available vector stores
print("Available vector stores:")
for store in VectorStoreFactory.list_stores():
    info = VectorStoreFactory.get_store_info(store)
    print(f"  - {store}: {info['description'][:50]}...")

# List all available embedding models
print("\nAvailable embedding models:")
for model in EmbeddingModelFactory.list_models():
    info = EmbeddingModelFactory.get_model_info(model)
    print(f"  - {model}: {info['description'][:50]}...")


# ============================================================================
# Example 8: Hybrid Search with Text Extraction
# ============================================================================

# Use hybrid FAISS store with BM25
engine_hybrid = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="faiss_hybrid",
    store_config={"dimension": 128, "use_gpu": True}
)

# Add PDFs with text extraction
engine_hybrid.add_pdf("document.pdf", extract_text=True)

# Query with both dense and sparse retrieval
results = engine_hybrid.query(
    "machine learning algorithms",
    top_k=5,
    query_text="machine learning algorithms",  # For BM25
    dense_weight=0.7  # 70% dense, 30% BM25
)


# ============================================================================
# Example 9: Filtering and Advanced Search
# ============================================================================

# Qdrant supports filtering
engine_qdrant = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="qdrant",
    store_config={"url": "http://localhost:6333"}
)

engine_qdrant.add_pdf("doc1.pdf", doc_id="paper_2023")
engine_qdrant.add_pdf("doc2.pdf", doc_id="paper_2024")

# Search with filter
results = engine_qdrant.query(
    "methodology",
    top_k=5,
    filter_dict={"doc_id": "paper_2024"}  # Only from 2024 papers
)


# ============================================================================
# Example 10: Performance Comparison
# ============================================================================

import time

configurations = [
    {"name": "ColQwen2 + FAISS", "model": "colqwen2", "store": "faiss"},
    {"name": "CLIP + FAISS", "model": "clip", "store": "faiss"},
    {"name": "ColQwen2 + Qdrant", "model": "colqwen2", "store": "qdrant"},
]

pdf_file = "test_document.pdf"

for config in configurations:
    print(f"\nTesting: {config['name']}")
    
    # Index
    start = time.time()
    engine = PDFRagEngine(
        embedding_model=config['model'],
        vector_store=config['store']
    )
    engine.add_pdf(pdf_file)
    index_time = time.time() - start
    
    # Query
    start = time.time()
    results = engine.query("test query", top_k=5)
    query_time = time.time() - start
    
    print(f"  Index time: {index_time:.2f}s")
    print(f"  Query time: {query_time:.3f}s")
    print(f"  Stats: {engine.get_stats()}")


# ============================================================================
# Example 11: Save and Load with Different Configurations
# ============================================================================

# Create and save
engine = PDFRagEngine(
    embedding_model="colqwen2",
    vector_store="faiss"
)
engine.add_pdf("document.pdf")
engine.save("./saved_engine")

# Load later
loaded_engine = PDFRagEngine.load(
    "./saved_engine",
    embedding_model="colqwen2",  # Must specify model
    device="cuda"
)

# Continue using
results = loaded_engine.query("query", top_k=5)