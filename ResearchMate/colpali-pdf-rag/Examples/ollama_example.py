#!/usr/bin/env python3
"""
Ollama PDF Chat Example
Quick example of using Ollama with the PDF Chatbot
"""

from pathlib import Path
from colpali import PDFRagEngine, StreamingPDFChat, create_ollama_llm


def main():
    """Quick example of Ollama integration"""
    
    # Example PDF path - replace with your own
    pdf_path = "example.pdf"
    
    # Check if PDF exists
    if not Path(pdf_path).exists():
        print(f"Error: {pdf_path} not found")
        print("Usage: python examples/ollama_example.py")
        print("  1. Place a PDF file in the Examples folder")
        print("  2. Update pdf_path in this script")
        print("  3. Make sure Ollama is running: ollama serve")
        return
    
    print("=" * 70)
    print("🚀 Ollama PDF Chat Example")
    print("=" * 70)
    
    # Check Ollama connection
    print("\n📡 Checking Ollama connection...")
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"✓ Ollama is running with {len(models)} model(s)")
            if not models:
                print("  ⚠️  No models found. Pull one with: ollama pull mistral")
                return
        else:
            print("✗ Ollama returned an error")
            return
    except Exception as e:
        print(f"✗ Cannot connect to Ollama: {e}")
        print("  Start Ollama with: ollama serve")
        return
    
    # Initialize RAG engine
    print("\n📚 Initializing RAG engine...")
    engine = PDFRagEngine()
    
    print(f"  📄 Processing {pdf_path}...")
    n_pages = engine.add_pdf(pdf_path)
    print(f"  ✓ Indexed {n_pages} pages")
    
    # Create Ollama LLM
    print("\n🤖 Creating Ollama LLM...")
    try:
        llm = create_ollama_llm(
            model_name="mistral",  # Change to your preferred model
            temperature=0.7,
            top_k=40,
            top_p=0.9
        )
        print("  ✓ Ollama LLM ready")
    except ConnectionError as e:
        print(f"  ✗ Error: {e}")
        return
    
    # Create chat interface
    print("\n💬 Creating chat interface...")
    chat = StreamingPDFChat(
        engine,
        llm,
        context_pages=3,
        include_metadata=True
    )
    print("  ✓ Chat ready!")
    
    print("\n" + "=" * 70)
    print("📖 Chat Examples")
    print("=" * 70 + "\n")
    
    # Example questions
    questions = [
        "What is the main topic of this document?",
        "Summarize the key points in 2-3 sentences",
        "What are the important conclusions?",
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"\n❓ Question {i}: {question}")
        print("-" * 70)
        
        try:
            result = chat.ask_with_sources(question)
            
            print(f"💡 Answer:\n{result['response']}\n")
            
            print(f"📚 Sources ({len(result['sources'])} page(s)):")
            for src in result['sources']:
                score = src.get('score', 0)
                print(f"  • Page {src['page']} (relevance: {score:.3f})")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 70)
    print("✅ Example completed!")
    print("=" * 70 + "\n")
    
    # Interactive mode
    print("💬 Interactive Mode (type 'quit' to exit)\n")
    while True:
        try:
            question = input("You: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                break
            
            if not question:
                continue
            
            print("\n🤔 Thinking...\n")
            response = chat.ask(question)
            print(f"Assistant: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nBye!")
            break
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()
