#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Chatbot CLI - Interactive command-line chatbot for PDFs
Usage: python pdf_chatbot.py [options]
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import List, Optional
import time

# Fix console encoding for Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Always suppress verbose HTTP client logging from third-party libraries
# This prevents overwhelming output even in debug mode
logging.getLogger("httpx").setLevel(logging.ERROR)
logging.getLogger("httpcore").setLevel(logging.ERROR)
logging.getLogger("ollama").setLevel(logging.ERROR)
logging.getLogger("urllib3").setLevel(logging.ERROR)
logging.getLogger("requests").setLevel(logging.ERROR)


class PDFChatbotCLI:
    """Interactive CLI chatbot for PDF documents"""
    
    def __init__(
        self,
        pdf_paths: List[str],
        llm_provider: str = "openai",
        llm_config: Optional[dict] = None,
        embedding_model: str = "colqwen2",
        vector_store: str = "qdrant",
        store_config: Optional[dict] = None,
        device: str = None,
        extract_text: bool = False,
        context_pages: int = 3
    ):
        """
        Initialize the PDF chatbot.
        
        Args:
            pdf_paths: List of PDF file paths
            llm_provider: LLM provider (openai, gemini, grok, llama)
            llm_config: Configuration for LLM
            embedding_model: Embedding model to use
            vector_store: Vector store backend
            store_config: Configuration for vector store
            device: Device for processing (cuda/cpu)
            extract_text: Extract text for hybrid search
            context_pages: Number of pages to use as context
        """
        from colpali import PDFRagEngine, StreamingPDFChat, LLMFactory
        
        self.pdf_paths = [Path(p) for p in pdf_paths]
        self.context_pages = context_pages
        
        # Validate PDFs
        for pdf_path in self.pdf_paths:
            if not pdf_path.exists():
                raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        print("\n[*] Initializing PDF Chatbot...")
        print(f"[*] Embedding Model: {embedding_model}")
        print(f"[*] Vector Store: {vector_store}")
        print(f"[*] LLM Provider: {llm_provider}")
        print(f"[*] Device: {device or 'auto'}\n")
        
        # Initialize RAG engine
        try:
            print("[*] Creating RAG engine...")
            
            # Use provided store_config or set defaults
            if store_config is None:
                store_config = {}
                if vector_store == "faiss":
                    store_config = {"use_gpu": device == "cuda"}
            
            self.engine = PDFRagEngine(
                embedding_model=embedding_model,
                vector_store=vector_store,
                store_config=store_config,
                device=device
            )
            
            # Index PDFs
            print("\n[*] Indexing PDFs...")
            for i, pdf_path in enumerate(self.pdf_paths, 1):
                print(f"  [{i}/{len(self.pdf_paths)}] Processing {pdf_path.name}...", end=" ")
                start_time = time.time()
                print("Embedding model in use:", self.engine.embedding_model.model_name)
                print("Dimensions for embedding model:", self.engine.embedding_model.get_dimension())
                n_pages = self.engine.add_pdf(pdf_path, extract_text=extract_text)
                elapsed = time.time() - start_time
                print(f"[OK] ({n_pages} pages, {elapsed:.2f}s)")
            
            stats = self.engine.get_stats()
            print(f"\n[OK] Indexed {stats['total_pages']} pages.")
            
        except Exception as e:
            logger.error(f"Failed to initialize RAG engine: {e}")
            raise
        
        # Initialize LLM
        try:
            print(f"\n🤖 Loading {llm_provider} LLM...")
            llm_config = llm_config or {}
            self.llm = LLMFactory.create(llm_provider, **llm_config)
            print("[OK] LLM loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load LLM: {e}")
            raise
        
        # Initialize chat
        self.chat = StreamingPDFChat(
            self.engine,
            self.llm,
            context_pages=context_pages,
            include_metadata=True
        )
        
        print("\n" + "="*70)
        print("[OK] PDF Chatbot is ready!")
        print("="*70)
    
    def display_welcome(self):
        """Display welcome message and instructions"""
        print("\n" + "="*70)
        print("                    PDF CHATBOT - INTERACTIVE MODE")
        print("="*70)
        print("\n📖 Loaded Documents:")
        for i, pdf_path in enumerate(self.pdf_paths, 1):
            print(f"  {i}. {pdf_path.name}")
        
        print("\n💡 Commands:")
        print("  • Type your question and press Enter")
        print("  • 'help' or '?' - Show this help message")
        print("  • 'stats' - Show index statistics")
        print("  • 'history' - Show conversation history")
        print("  • 'clear' - Clear conversation history")
        print("  • 'sources' - Show sources from last response")
        print("  • 'quit' or 'exit' - Exit the chatbot")
        print("\n" + "="*70 + "\n")
    
    def display_stats(self):
        """Display index statistics"""
        stats = self.engine.get_stats()
        print("\n📊 Index Statistics:")
        print(f"  • Total Pages: {stats['total_pages']}")
        #print(f"  • Total Documents: {stats['total_documents']}")
        print(f"  • Embedding Model: {stats.get('embedding_model', 'N/A')}")
        print(f"  • Vector Store: {stats.get('backend', 'N/A')}")
        print(f"  • Device: {stats.get('device', 'N/A')}")
        if 'documents' in stats:
            print("\n  Documents:")
            for doc_id, page_count in stats['documents'].items():
                print(f"    - {doc_id}: {page_count} pages")
        print()
    
    def display_history(self):
        """Display conversation history"""
        history = self.chat.get_history()
        if not history:
            print("\n📝 No conversation history yet.\n")
            return
        
        print("\n📝 Conversation History:")
        print("-" * 70)
        for i, exchange in enumerate(history, 1):
            print(f"\n[{i}] Q: {exchange['q']}")
            print(f"    A: {exchange['a'][:200]}{'...' if len(exchange['a']) > 200 else ''}")
            print(f"    Sources: {len(exchange['sources'])} page(s)")
        print("-" * 70 + "\n")
    
    def display_sources(self):
        """Display sources from last response"""
        sources = self.chat.get_sources()
        if not sources:
            print("\n[INFO] No sources available. Ask a question first!\n")
            return
        
        print("\n[INFO] Sources from Last Response:")
        print("-" * 70)
        for i, src in enumerate(sources, 1):
            print(f"\n[{i}] {src['citation']}")
            print(f"    Relevance Score: {src['score']:.4f}")
            if 'text' in src and src['text']:
                excerpt = src['text'][:150].replace('\n', ' ')
                print(f"    Excerpt: {excerpt}...")
        print("-" * 70 + "\n")
    
    def display_help(self):
        """Display help message"""
        print("\n" + "="*70)
        print("                         HELP - COMMANDS")
        print("="*70)
        print("\n📖 How to Use:")
        print("  • Simply type your question about the PDF(s)")
        print("  • The chatbot will search relevant pages and answer with citations")
        print("  • Conversation history is maintained for context")
        
        print("\n🎯 Commands:")
        print("  help, ?       - Show this help message")
        print("  stats         - Display index and document statistics")
        print("  history       - Show your conversation history")
        print("  clear         - Clear conversation history")
        print("  sources       - Show sources from the last answer")
        print("  quit, exit    - Exit the chatbot")
        
        print("\n💡 Tips:")
        print("  • Ask specific questions for better results")
        print("  • Reference specific sections or topics")
        print("  • Use follow-up questions for deeper understanding")
        print("  • Check sources to verify information")
        
        print("\n" + "="*70 + "\n")
    
    def process_question(self, question: str) -> bool:
        """
        Process user question.
        
        Args:
            question: User's question
            
        Returns:
            True to continue, False to exit
        """
        question = question.strip()
        
        # Handle commands
        if question.lower() in ['quit', 'exit', 'q']:
            return False
        
        if question.lower() in ['help', '?']:
            self.display_help()
            return True
        
        if question.lower() == 'stats':
            self.display_stats()
            return True
        
        if question.lower() == 'history':
            self.display_history()
            return True
        
        if question.lower() == 'clear':
            self.chat.clear_history()
            print("\n[OK] Conversation history cleared.\n")
            return True
        
        if question.lower() == 'sources':
            self.display_sources()
            return True
        
        if not question:
            return True
        
        # Process actual question
        print("\n🤔 Thinking...\n")
        
        try:
            start_time = time.time()
            
            # Get answer with sources
            result = self.chat.ask_with_sources(question, stream=True)
            
            elapsed = time.time() - start_time
            
            # Display answer
            print("💡 Answer:")
            print("-" * 70)
            print(result['response'])
            print("-" * 70)
            
            # Display sources
            print(f"\n[INFO] Sources ({len(result['sources'])} page(s) referenced):")
            for i, src in enumerate(result['sources'], 1):
                print(f"  [{i}] {src['citation']} (relevance: {src['score']:.3f})")
            
            print(f"\n⏱️  Response time: {elapsed:.2f}s\n")
            
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            print(f"\n❌ Error: {e}\n")
        
        return True
    
    def run(self):
        """Run the interactive chatbot"""
        self.display_welcome()
        
        try:
            while True:
                try:
                    # Get user input
                    question = input("💬 You: ").strip()
                    
                    # Process question
                    if not self.process_question(question):
                        break
                    
                except KeyboardInterrupt:
                    print("\n\n⚠️  Interrupted by user")
                    break
                except EOFError:
                    break
        
        finally:
            print("\n" + "="*70)
            print("                    👋 Thanks for using PDF Chatbot!")
            print("="*70 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Interactive PDF Chatbot CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with OpenAI
  python pdf_chatbot.py document.pdf --llm openai --api-key sk-...
  
  # Multiple PDFs with Gemini
  python pdf_chatbot.py doc1.pdf doc2.pdf doc3.pdf --llm gemini
  
  # Local Llama model (offline)
  python pdf_chatbot.py document.pdf --llm llama --model meta-llama/Llama-3.1-8B-Instruct
  
  # Ollama local inference (recommended for offline)
  python pdf_chatbot.py document.pdf --llm ollama --model mistral
  
  # Ollama with custom URL and parameters
  python pdf_chatbot.py document.pdf --llm ollama --model llama2 --ollama-url http://192.168.1.100:11434 --temperature 0.5
  
  # With hybrid search
  python pdf_chatbot.py document.pdf --extract-text --vector-store faiss_hybrid
  
  # With Qdrant
  python pdf_chatbot.py document.pdf --vector-store qdrant --qdrant-url http://localhost:6333
  
Environment Variables:
  OPENAI_API_KEY    - OpenAI API key
  GOOGLE_API_KEY    - Google Gemini API key
  XAI_API_KEY       - X.AI Grok API key
        """
    )
    
    # Required arguments
    parser.add_argument(
        'pdf_paths',
        nargs='+',
        help='Path(s) to PDF file(s)'
    )
    
    # LLM configuration
    llm_group = parser.add_argument_group('LLM Configuration')
    llm_group.add_argument(
        '--llm',
        default='openai',
        choices=['openai', 'gemini', 'grok', 'llama', 'ollama'],
        help='LLM provider to use (default: openai)'
    )
    llm_group.add_argument(
        '--api-key',
        help='API key for LLM provider (or set via environment variable)'
    )
    llm_group.add_argument(
        '--model',
        help='Model name (e.g., gpt-4, gemini-pro, llama2, mistral for ollama)'
    )
    llm_group.add_argument(
        '--temperature',
        type=float,
        default=0.7,
        help='LLM temperature (default: 0.7)'
    )
    llm_group.add_argument(
        '--ollama-url',
        default='http://localhost:11434',
        help='Ollama server URL (default: http://localhost:11434)'
    )
    llm_group.add_argument(
        '--top-k',
        type=int,
        default=40,
        help='Top-k for Ollama (default: 40)'
    )
    llm_group.add_argument(
        '--top-p',
        type=float,
        default=0.9,
        help='Top-p for Ollama (default: 0.9)'
    )
    llm_group.add_argument(
        '--num-predict',
        type=int,
        default=1024,
        help='Max tokens for Ollama output (default: 1024; reduce if running out of context)'
    )
    
    # Embedding configuration
    embed_group = parser.add_argument_group('Embedding Configuration')
    embed_group.add_argument(
        '--embedding-model',
        default='colqwen2',
        choices=['colqwen2', 'colpali', 'clip', 'siglip'],
        help='Embedding model to use (default: colqwen2)'
    )
    
    # Vector store configuration
    store_group = parser.add_argument_group('Vector Store Configuration')
    store_group.add_argument(
        '--vector-store',
        default='qdrant',
        choices=['faiss', 'faiss_hybrid', 'qdrant', 'chroma', 'pinecone', 'weaviate'],
        help='Vector store backend (default: qdrant)'
    )
    store_group.add_argument(
        '--qdrant-url',
        default='http://localhost:6333',
        help='Qdrant server URL (default: http://localhost:6333)'
    )
    store_group.add_argument(
        '--qdrant-api-key',
        help='Qdrant API key (optional, for Qdrant Cloud)'
    )
    store_group.add_argument(
        '--qdrant-collection',
        default='colpali_docs',
        help='Qdrant collection name (default: colpali_docs)'
    )
    store_group.add_argument(
        '--chroma-dir',
        help='Chroma persist directory (for chroma store)'
    )
    store_group.add_argument(
        '--pinecone-env',
        help='Pinecone environment (for pinecone store)'
    )
    
    # Processing options
    proc_group = parser.add_argument_group('Processing Options')
    proc_group.add_argument(
        '--device',
        choices=['cuda', 'cpu'],
        help='Device for processing (default: auto)'
    )
    proc_group.add_argument(
        '--extract-text',
        action='store_true',
        help='Extract text from PDFs for hybrid search (requires pytesseract)'
    )
    proc_group.add_argument(
        '--context-pages',
        type=int,
        default=2,
        help='Number of pages to use as context (default: 2 to avoid token limits)'
    )
    proc_group.add_argument(
        '--dpi',
        type=int,
        default=200,
        help='DPI for PDF rendering (default: 200)'
    )
    
    # Other options
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    
    args = parser.parse_args()
    
    # Configure logging
    if args.debug:
        # Enable debug for the application, but keep third-party logs suppressed
        logging.getLogger(__name__).setLevel(logging.DEBUG)
        # Still suppress third-party verbose output even in debug mode
        logging.getLogger("httpx").setLevel(logging.ERROR)
        logging.getLogger("httpcore").setLevel(logging.ERROR)
        logging.getLogger("ollama").setLevel(logging.ERROR)
        logging.getLogger("urllib3").setLevel(logging.ERROR)
        logging.getLogger("requests").setLevel(logging.ERROR)
    
    # Prepare LLM configuration
    llm_config = {
        'temperature': args.temperature
    }
    
    if args.api_key:
        llm_config['api_key'] = args.api_key
    
    if args.model:
        llm_config['model_name'] = args.model
    
    # Add device for local models
    if args.llm == 'llama':
        llm_config['device'] = args.device or 'cuda'
    
    # Add Ollama specific config
    if args.llm == 'ollama':
        llm_config['base_url'] = args.ollama_url
        llm_config['top_k'] = args.top_k
        llm_config['top_p'] = args.top_p
        llm_config['num_predict'] = args.num_predict
    
    # Prepare vector store configuration
    store_config = {}
    
    if args.vector_store == 'qdrant':
        store_config['url'] = args.qdrant_url
        store_config['collection_name'] = args.qdrant_collection
        if args.qdrant_api_key:
            store_config['api_key'] = args.qdrant_api_key
    
    if args.vector_store == 'chroma' and args.chroma_dir:
        store_config['persist_directory'] = args.chroma_dir
    
    if args.vector_store == 'pinecone':
        if args.pinecone_env:
            store_config['environment'] = args.pinecone_env
        if args.api_key:
            store_config['api_key'] = args.api_key
    
    try:
        # Create and run chatbot
        chatbot = PDFChatbotCLI(
            pdf_paths=args.pdf_paths,
            llm_provider=args.llm,
            llm_config=llm_config,
            embedding_model=args.embedding_model,
            vector_store=args.vector_store,
            store_config=store_config,
            device=args.device,
            extract_text=args.extract_text,
            context_pages=args.context_pages
        )
        
        chatbot.run()
        
    except KeyboardInterrupt:
        print("\n\n[!] Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=args.debug)
        print(f"\n[ERROR] Fatal Error: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()