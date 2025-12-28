#!/usr/bin/env python3
"""
Simple PDF Chatbot - Minimal version for quick start
Usage: python simple_chatbot.py <pdf_file>
"""

import sys
from pathlib import Path

def main():
    # Check arguments
    if len(sys.argv) < 2:
        print("Usage: python simple_chatbot.py <pdf_file> [api_key]")
        print("\nExample:")
        print("  python simple_chatbot.py document.pdf sk-...")
        print("  python simple_chatbot.py document.pdf  # Uses OPENAI_API_KEY env var")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    api_key = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Validate PDF
    if not Path(pdf_path).exists():
        print(f"❌ Error: PDF file not found: {pdf_path}")
        sys.exit(1)
    
    print("\n🚀 Starting PDF Chatbot...")
    print(f"📄 Loading: {Path(pdf_path).name}\n")
    
    # Import library
    try:
        from colpali_rag import create_pdf_rag, create_pdf_chat
    except ImportError:
        print("❌ Error: colpali-pdf-rag not installed")
        print("Install with: pip install colpali-pdf-rag")
        sys.exit(1)
    
    # Create RAG engine
    print("📚 Indexing PDF...")
    try:
        engine = create_pdf_rag(pdf_path)
    except Exception as e:
        print(f"❌ Error indexing PDF: {e}")
        sys.exit(1)
    
    # Create chat
    print("🤖 Loading LLM...")
    try:
        chat = create_pdf_chat(
            engine,
            provider="openai",
            api_key=api_key
        )
    except Exception as e:
        print(f"❌ Error loading LLM: {e}")
        print("\n💡 Tip: Set OPENAI_API_KEY environment variable or pass as argument")
        sys.exit(1)
    
    # Welcome
    print("\n" + "="*70)
    print("✅ PDF Chatbot Ready!")
    print("="*70)
    print("\n💡 Type your questions (or 'quit' to exit)\n")
    
    # Chat loop
    while True:
        try:
            question = input("💬 You: ").strip()
            
            if not question:
                continue
            
            if question.lower() in ['quit', 'exit', 'q']:
                break
            
            print("\n🤔 Thinking...\n")
            
            # Get answer with sources
            result = chat.ask_with_sources(question)
            
            # Display answer
            print("💡 Answer:")
            print(result['response'])
            
            # Display sources
            print(f"\n📚 Sources:")
            for i, src in enumerate(result['sources'], 1):
                print(f"  [{i}] Page {src['page']} (score: {src['score']:.3f})")
            
            print()
            
        except KeyboardInterrupt:
            print("\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
    
    print("\n👋 Goodbye!\n")


if __name__ == "__main__":
    main()