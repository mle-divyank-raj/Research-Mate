"""
colpali_rag/engine.py
Main PDF RAG Engine with configurable vector stores and embedding models
"""

import torch
from PIL import Image
from pdf2image import convert_from_path
from typing import List, Optional, Union, Dict, Any
from pathlib import Path

from .exceptions import IndexingError, QueryError
from .stores import BaseVectorStore, VectorStoreFactory, PageMetadata
from .models import BaseEmbeddingModel, EmbeddingModelFactory


class PDFRagEngine:
    """
    Main engine for PDF-based RAG with configurable components.
    
    Features:
    - Pluggable vector stores (FAISS, Qdrant, Chroma, Pinecone, Weaviate)
    - Pluggable embedding models (ColQwen2, ColPali, CLIP, SigLIP)
    - Multi-document support
    - GPU acceleration
    - Persistent storage
    
    Example:
        >>> # Default setup
        >>> engine = PDFRagEngine()
        >>> 
        >>> # Custom vector store
        >>> engine = PDFRagEngine(vector_store="qdrant", store_config={
        >>>     "url": "http://localhost:6333"
        >>> })
        >>> 
        >>> # Custom embedding model
        >>> engine = PDFRagEngine(embedding_model="clip")
        >>> 
        >>> # Add PDFs and query
        >>> engine.add_pdf("document.pdf")
        >>> results = engine.query("What is the main topic?", top_k=3)
    """
    
    def __init__(
        self,
        embedding_model: Union[str, BaseEmbeddingModel] = "colpali",
        model_config: Optional[Dict[str, Any]] = None,
        vector_store: Union[str, BaseVectorStore] = "qdrant",
        store_config: Optional[Dict[str, Any]] = None,
        device: Optional[str] = None,
        batch_size: int = 1
    ):
        """
        Initialize the RAG engine.
        
        Args:
            embedding_model: Model name or instance ("colqwen2", "colpali", "clip", etc.)
            model_config: Configuration for embedding model
            vector_store: Store name or instance ("faiss", "qdrant", "chroma", etc.)
            store_config: Configuration for vector store
            device: Device to run on ('cuda', 'cpu', or None for auto)
            batch_size: Batch size for processing pages
        """
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.batch_size = batch_size
        
        # Initialize embedding model
        if isinstance(embedding_model, str):
            model_config = model_config or {}
            model_config.setdefault('device', self.device)
            
            try:
                self.embedding_model = EmbeddingModelFactory.create(
                    embedding_model,
                    **model_config
                )
            except Exception as e:
                raise IndexingError(f"Failed to load embedding model {embedding_model}: {e}")
        else:
            self.embedding_model = embedding_model
        
        # Initialize vector store
        if isinstance(vector_store, str):
            store_config = store_config or {}
            store_config.setdefault('dimension', self.embedding_model.get_dimension())
            
            if vector_store == "faiss":
                store_config.setdefault('use_gpu', self.device == 'cuda')
            
            try:
                self.vector_store = VectorStoreFactory.create(
                    vector_store,
                    **store_config
                )
            except Exception as e:
                raise IndexingError(f"Failed to initialize vector store {vector_store}: {e}")
        else:
            self.vector_store = vector_store
        
        # Storage for page images
        self.pages: List[Dict[str, Any]] = []
        
    def add_pdf(
        self,
        pdf_path: Union[str, Path],
        doc_id: Optional[str] = None,
        dpi: int = 200,
        extract_text: bool = False
    ) -> int:
        """
        Add a PDF document to the index.
        
        Args:
            pdf_path: Path to PDF file
            doc_id: Optional document identifier (defaults to filename)
            dpi: DPI for PDF rendering
            extract_text: Extract text using OCR (requires pytesseract)
            
        Returns:
            Number of pages added
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        doc_id = doc_id or pdf_path.stem
        
        try:
            # Convert PDF to images
            images_path = f"{Path(pdf_path).parent}\\images\\{pdf_path.stem}"
            if(Path(images_path).exists()):
                return len(list(Path(images_path).glob("*.png")))
            #ensure directory exists
            Path(images_path).mkdir(parents=True, exist_ok=True)
            images = convert_from_path(str(pdf_path), dpi=dpi, thread_count=4)
            for i, image in enumerate(images):
                image_path = Path(images_path) / f"{i+1}.png"
                image.save(image_path, "PNG")
        except Exception as e:
            raise IndexingError(f"Failed to convert PDF {pdf_path}: {e}")
        
        # Generate embeddings
        try:
            embeddings = self.embedding_model.encode_images(pdf_path.stem, images_path, batch_size=self.batch_size)
        except Exception as e:
            raise IndexingError(f"Failed to generate embeddings: {e}")
                
        # Add to vector store
        try:
            self.vector_store.add_embeddings(embeddings)
        except Exception as e:
            raise IndexingError(f"Failed to add to vector store: {e}")
        
        return len(images)
    
    def query(
        self,
        query: str,
        top_k: int = 5,
        return_images: bool = False,
        return_text: bool = True,
        **search_kwargs
    ) -> List[Dict[str, Any]]:
        """
        Query the indexed documents with similarity search.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            return_images: Include PIL images in results
            return_text: Include extracted text if available
            **search_kwargs: Additional arguments for vector store search
            
        Returns:
            List of results with scores, metadata, and citations
        """
        if len(self.vector_store) == 0:
            raise QueryError("No documents indexed. Add PDFs first.")
        
        try:
            # Encode query
            query_embedding = self.embedding_model.encode_text(query)
            
            # Search vector store
            results = self.vector_store.search(
                query_embedding,
                top_k=top_k,
                **search_kwargs
            )
            
            # Enrich results with images and text
            enriched_results = []
            for result in results:
                # Find corresponding page
                page_info = self._get_page_info(result['doc_id'], result['page'], result['page_path'])
                
                enriched_result = result.copy()
                
                if return_images and page_info:
                    enriched_result['image'] = page_info['image']
                
                if return_text and page_info and page_info.get('text'):
                    enriched_result['text'] = page_info['text']
                
                # Add citation information
                enriched_result['citation'] = f"{result['doc_id']}, Page {result['page']}"
                
                enriched_results.append(enriched_result)
            
            return enriched_results
            
        except Exception as e:
            raise QueryError(f"Query failed: {e}")
    
    def _get_page_info(self, doc_id: str, page_num: int, page_path: str) -> Optional[Dict[str, Any]]:
        """Get page information by doc_id and page_num"""
        # for page in self.pages:
        #     if page['doc_id'] == doc_id and page['page_num'] == page_num:
        #         return page
        page: Dict[str, Any] = {}
        if page_path:
            page['image'] = Image.open(page_path)
            page['doc_id'] = doc_id
            page['page_num'] = page_num
            page['page_path'] = page_path
            return page
        return None
    
    def save(self, path: Union[str, Path]) -> None:
        """
        Save the engine state to disk.
        
        Args:
            path: Directory to save to
        """
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        
        # Save vector store
        self.vector_store.save(path / "vector_store")
        
        # Save configuration
        import json
        config = {
            'embedding_model': self.embedding_model.__class__.__name__,
            'vector_store': self.vector_store.__class__.__name__,
            'device': self.device,
            'batch_size': self.batch_size,
        }
        with open(path / "config.json", 'w') as f:
            json.dump(config, f, indent=2)
    
    @classmethod
    def load(
        cls,
        path: Union[str, Path],
        embedding_model: Optional[Union[str, BaseEmbeddingModel]] = None,
        device: Optional[str] = None
    ) -> 'PDFRagEngine':
        """
        Load engine from disk.
        
        Args:
            path: Directory to load from
            embedding_model: Override embedding model
            device: Override device
            
        Returns:
            Loaded engine
        """
        path = Path(path)
        
        # Load configuration
        import json
        with open(path / "config.json", 'r') as f:
            config = json.load(f)
        
        # Load vector store
        vector_store_path = path / "vector_store"
        # Note: This requires knowing the vector store type
        # In practice, you'd save this info in config
        
        # Create engine with loaded components
        engine = cls(
            embedding_model=embedding_model or config['embedding_model'],
            vector_store="faiss",  # Default, should load from config
            device=device or config['device'],
            batch_size=config['batch_size']
        )
        
        return engine
    
    def clear_index(self):
        """Clear all indexed documents."""
        self.pages = []
        self.vector_store.clear()
        if self.device == 'cuda':
            torch.cuda.empty_cache()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about indexed documents."""
        stats = self.vector_store.get_stats()
        stats['embedding_model'] = self.embedding_model.__class__.__name__
        stats['device'] = self.device
        return stats
    
    def list_available_stores(self) -> List[str]:
        """List available vector stores"""
        return VectorStoreFactory.list_stores()
    
    def list_available_models(self) -> List[str]:
        """List available embedding models"""
        return EmbeddingModelFactory.list_models()


def create_pdf_rag(
    pdf_paths: Union[str, List[str], Path, List[Path]],
    embedding_model: str = "colqwen2",
    vector_store: str = "faiss",
    device: Optional[str] = None,
    extract_text: bool = False,
    **kwargs
) -> PDFRagEngine:
    """
    Quick setup function to create and populate a RAG engine.
    
    Args:
        pdf_paths: Single PDF path or list of paths
        embedding_model: Embedding model to use
        vector_store: Vector store to use
        device: Device to run on
        extract_text: Extract text for hybrid search
        **kwargs: Additional configuration
        
    Returns:
        Initialized and populated PDFRagEngine
        
    Example:
        >>> # Basic usage
        >>> engine = create_pdf_rag("document.pdf")
        >>> 
        >>> # With Qdrant
        >>> engine = create_pdf_rag(
        >>>     "document.pdf",
        >>>     vector_store="qdrant",
        >>>     store_config={"url": "http://localhost:6333"}
        >>> )
        >>> 
        >>> # With CLIP
        >>> engine = create_pdf_rag("document.pdf", embedding_model="clip")
    """
    engine = PDFRagEngine(
        embedding_model=embedding_model,
        vector_store=vector_store,
        device=device,
        **kwargs
    )
    
    if isinstance(pdf_paths, (str, Path)):
        pdf_paths = [pdf_paths]
    
    for pdf_path in pdf_paths:
        print(f"Indexing {pdf_path}...")
        n_pages = engine.add_pdf(pdf_path, extract_text=extract_text)
        print(f"  Added {n_pages} pages")
    
    return engine