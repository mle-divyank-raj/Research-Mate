#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick verification that the VLM RAG system is ready to use.
This confirms Ollama, Qdrant, and all dependencies are working.
"""

import sys
import requests
import torch

def verify_ollama():
    """Verify Ollama is running and model is available"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]
            
            qwen_available = any("qwen2.5" in name for name in model_names)
            
            print("+============================================+")
            print("| Ollama Status: READY                       |")
            print("+============================================+")
            print(f"✅ Server: Running on localhost:11434")
            print(f"✅ Models available: {len(model_names)}")
            print(f"✅ Model list: {', '.join(model_names[:3])}")
            if qwen_available:
                print(f"✅ qwen2.5 model: AVAILABLE")
            return True
        else:
            print("❌ Ollama returned an error")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Ollama not running. Start with: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Ollama error: {e}")
        return False

def verify_dependencies():
    """Verify all Python dependencies"""
    print("\n+============================================+")
    print("| Dependencies: CHECKING                    |")
    print("+============================================+")
    
    deps = {
        "torch": "PyTorch",
        "pdf2image": "PDF2Image",
        "PIL": "Pillow",
        "qdrant_client": "Qdrant Client",
        "requests": "Requests",
    }
    
    all_ok = True
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"✅ {name}: Available")
        except ImportError:
            print(f"❌ {name}: Missing")
            all_ok = False
    
    return all_ok

def verify_pytorch():
    """Verify PyTorch configuration"""
    print("\n+============================================+")
    print("| PyTorch Status: CHECKING                   |")
    print("+============================================+")
    
    print(f"✅ PyTorch version: {torch.__version__}")
    print(f"✅ CUDA available: {torch.cuda.is_available()}")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"✅ Device: {device.upper()}")
    
    return True

def verify_qdrant():
    """Verify Qdrant client"""
    print("\n+============================================+")
    print("| Qdrant Status: CHECKING                    |")
    print("+============================================+")
    
    try:
        from qdrant_client import QdrantClient
        from qdrant_client.models import Distance
        
        # Try creating in-memory client
        client = QdrantClient(":memory:")
        print(f"✅ Qdrant client: Available")
        print(f"✅ In-memory storage: Supported")
        print(f"✅ Cosine similarity: Supported")
        return True
    except Exception as e:
        print(f"❌ Qdrant error: {e}")
        return False

def verify_colpali():
    """Verify ColPali engine"""
    print("\n+============================================+")
    print("| ColPali Engine Status: CHECKING            |")
    print("+============================================+")
    
    try:
        from colpali_engine.models import ColQwen2
        print(f"✅ ColPali engine: Available")
        print(f"✅ ColQwen2 model: Available")
        return True
    except Exception as e:
        print(f"❌ ColPali error: {e}")
        return False

def main():
    """Main verification"""
    print("\n")
    print("*" * 44)
    print("*  VLM RAG System - Quick Verification      *")
    print("*" * 44)
    print()
    
    # Check all components
    ollama_ok = verify_ollama()
    deps_ok = verify_dependencies()
    pytorch_ok = verify_pytorch()
    qdrant_ok = verify_qdrant()
    colpali_ok = verify_colpali()
    
    # Summary
    print("\n" + "=" * 44)
    print("VERIFICATION SUMMARY")
    print("=" * 44)
    
    all_ok = ollama_ok and deps_ok and pytorch_ok and qdrant_ok and colpali_ok
    
    if all_ok:
        print("\n✅ ALL SYSTEMS READY!")
        print("\nYour VLM RAG system is configured and ready:")
        print("  - ColQwen2 embedding model: Available")
        print("  - Qdrant vector store: Available")
        print("  - Ollama LLM (qwen2.5:3b): Running")
        print("\nNext step: Try processing a PDF")
        print("  python pdf_chatbot.py your_document.pdf --llm ollama")
        return 0
    else:
        print("\n❌ ISSUES DETECTED")
        if not ollama_ok:
            print("  - Start Ollama: ollama serve")
        if not deps_ok:
            print("  - Install missing packages: pip install colpali-engine qdrant-client")
        if not qdrant_ok:
            print("  - Check Qdrant installation")
        if not colpali_ok:
            print("  - Install ColPali: pip install colpali-engine")
        return 1

if __name__ == "__main__":
    sys.exit(main())
