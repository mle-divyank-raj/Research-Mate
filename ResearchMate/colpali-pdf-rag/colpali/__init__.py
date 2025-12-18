"""
colpali/__init__.py
Package initialization and exports
"""

from .engine import PDFRagEngine, create_pdf_rag
from .chat import StreamingPDFChat, create_pdf_chat, MultiModelChat
from .llm_factory import (
    BaseLLMProvider,
    LLMFactory,
    OpenAIProvider,
    GeminiProvider,
    GrokProvider,
    LocalLlamaProvider,
    OllamaProvider,
    create_openai_llm,
    create_gemini_llm,
    create_grok_llm,
    create_llama_llm,
    create_ollama_llm,
)
from .exceptions import PDFRagError, ModelLoadError, IndexingError, QueryError

# Import stores
from .stores import (
    BaseVectorStore,
    VectorStoreFactory,
    PageMetadata,
    #FAISSVectorStore,
    #HybridFAISSStore,
    QdrantVectorStore,
    ChromaVectorStore,
    PineconeVectorStore,
    WeaviateVectorStore,
    create_vector_store,
)

# Import models
from .models import (
    BaseEmbeddingModel,
    EmbeddingModelFactory,
    ColPaliModel,
    ColQwen2Model,
    CLIPModel,
    SigLIPModel,
    create_embedding_model,
)

__version__ = "0.1.0"
__all__ = [
    # Core engine
    "PDFRagEngine",
    "create_pdf_rag",
    
    # Chat interfaces
    "StreamingPDFChat",
    "create_pdf_chat",
    "MultiModelChat",
    
    # LLM Factory
    "BaseLLMProvider",
    "LLMFactory",
    "OpenAIProvider",
    "GeminiProvider",
    "GrokProvider",
    "LocalLlamaProvider",
    "OllamaProvider",
    "create_openai_llm",
    "create_gemini_llm",
    "create_grok_llm",
    "create_llama_llm",
    "create_ollama_llm",
    
    # Vector Stores
    "BaseVectorStore",
    "VectorStoreFactory",
    "PageMetadata",
    #"FAISSVectorStore",
    #"HybridFAISSStore",
    "QdrantVectorStore",
    "ChromaVectorStore",
    "PineconeVectorStore",
    "WeaviateVectorStore",
    "create_vector_store",
    
    # Embedding Models
    "BaseEmbeddingModel",
    "EmbeddingModelFactory",
    "ColPaliModel",
    "ColQwen2Model",
    "CLIPModel",
    "SigLIPModel",
    "create_embedding_model",
    
    # Exceptions
    "PDFRagError",
    "ModelLoadError",
    "IndexingError",
    "QueryError",
]