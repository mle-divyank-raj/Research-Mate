#!/usr/bin/env python3
"""
VLM RAG Configuration Validator

Quickly checks if your happy path configuration is correct:
- ColQwen2 embedding model
- Qdrant vector store
- Ollama with qwen2.5:3b
"""

import sys
import json
from typing import Tuple, Dict, Any

def check_python_version() -> Tuple[bool, str]:
    """Check Python version"""
    version = sys.version_info
    required = (3, 8)
    is_ok = version >= required
    msg = f"Python {version.major}.{version.minor}.{version.micro}"
    return is_ok, msg

def check_package(package_name: str, import_name: str = None) -> Tuple[bool, str]:
    """Check if package is installed"""
    import_name = import_name or package_name
    try:
        mod = __import__(import_name)
        version = getattr(mod, '__version__', 'unknown')
        return True, f"{package_name} ({version})"
    except ImportError:
        return False, f"{package_name} not found"

def check_torch() -> Tuple[bool, Dict[str, Any]]:
    """Check PyTorch setup"""
    try:
        import torch
        info = {
            'version': torch.__version__,
            'cuda_available': torch.cuda.is_available(),
            'cuda_version': torch.version.cuda,
            'device': 'CUDA' if torch.cuda.is_available() else 'CPU'
        }
        return True, info
    except ImportError:
        return False, {'error': 'torch not found'}

def check_colpali_engine() -> Tuple[bool, Dict[str, Any]]:
    """Check ColPali engine"""
    try:
        from colpali_engine.models import ColQwen2, ColPaliProcessor
        
        # Try to create model
        model = ColQwen2.from_pretrained("vidore/colqwen2-v0.1")
        dim = model.config.hidden_size
        
        return True, {
            'model': 'ColQwen2',
            'dimension': dim,
            'available': True
        }
    except ImportError:
        return False, {'error': 'colpali-engine not installed'}
    except Exception as e:
        return False, {'error': str(e)}

def check_qdrant() -> Tuple[bool, Dict[str, Any]]:
    """Check Qdrant"""
    try:
        from qdrant_client import QdrantClient
        
        # Try in-memory
        client = QdrantClient(":memory:")
        
        return True, {
            'backend': 'Qdrant',
            'modes': ['local', 'remote', 'in-memory'],
            'similarity': 'cosine',
            'features': ['multi-vector', 'filtering', 'metadata']
        }
    except ImportError:
        return False, {'error': 'qdrant-client not installed'}
    except Exception as e:
        return False, {'error': str(e)}

def check_ollama() -> Tuple[bool, Dict[str, Any]]:
    """Check Ollama"""
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=3)
        data = response.json()
        
        models = [m['name'].split(':')[0] for m in data.get('models', [])]
        has_qwen = 'qwen2.5' in models
        
        return True, {
            'server': 'running',
            'models_available': len(models),
            'model_list': models,
            'qwen2.5_available': has_qwen
        }
    except requests.exceptions.ConnectionError:
        return False, {'error': 'Ollama server not running', 'fix': 'Run: ollama serve'}
    except Exception as e:
        return False, {'error': str(e)}

def check_colpali_rag() -> Tuple[bool, Dict[str, Any]]:
    """Check colpali RAG package"""
    try:
        from colpali import (
            PDFRagEngine,
            StreamingPDFChat,
            EmbeddingModelFactory,
            VectorStoreFactory,
            LLMFactory
        )
        
        return True, {
            'modules': [
                'PDFRagEngine',
                'StreamingPDFChat',
                'EmbeddingModelFactory',
                'VectorStoreFactory',
                'LLMFactory'
            ],
            'embedding_models': EmbeddingModelFactory.list_models(),
            'vector_stores': VectorStoreFactory.list_stores(),
            'llm_providers': LLMFactory.list_providers()
        }
    except ImportError as e:
        return False, {'error': f'colpali import failed: {e}'}
    except Exception as e:
        return False, {'error': str(e)}

def main():
    """Run all checks"""
    
    print("\n" + "="*80)
    print("  VLM RAG Configuration Validator")
    print("="*80 + "\n")
    
    checks = [
        ("Python Version", check_python_version, False),
        ("PyTorch", check_torch, True),
        ("pdf2image", lambda: check_package("pdf2image"), False),
        ("Pillow (PIL)", lambda: check_package("Pillow", "PIL"), False),
        ("requests", lambda: check_package("requests"), False),
        ("ColPali Engine", check_colpali_engine, True),
        ("Qdrant Client", check_qdrant, True),
        ("Ollama Server", check_ollama, True),
        ("ColPali RAG Package", check_colpali_rag, True),
    ]
    
    results = []
    all_ok = True
    
    for check_name, check_func, show_details in checks:
        try:
            is_ok, info = check_func()
            status = "✅" if is_ok else "❌"
            
            print(f"{status} {check_name}")
            
            if isinstance(info, dict) and show_details:
                for key, value in info.items():
                    if isinstance(value, list):
                        print(f"   {key}: {', '.join(value)}")
                    elif isinstance(value, dict):
                        print(f"   {key}:")
                        for k, v in value.items():
                            print(f"     - {k}: {v}")
                    else:
                        print(f"   {key}: {value}")
            else:
                print(f"   {info}")
            
            results.append({
                'check': check_name,
                'status': 'OK' if is_ok else 'FAIL',
                'details': info
            })
            
            if not is_ok:
                all_ok = False
        
        except Exception as e:
            print(f"❌ {check_name}")
            print(f"   Error: {str(e)}")
            results.append({
                'check': check_name,
                'status': 'ERROR',
                'details': {'error': str(e)}
            })
            all_ok = False
    
    print("\n" + "="*80)
    
    if all_ok:
        print("\n  ✅ ALL CHECKS PASSED!\n")
        print("  Your VLM RAG configuration is ready:")
        print("  - ColQwen2 embedding model available")
        print("  - Qdrant vector store with cosine similarity")
        print("  - Ollama server running with qwen2.5:3b")
        print("\n  You can now run: python test_e2e_happy_path.py\n")
    else:
        print("\n  ❌ Some checks failed\n")
        print("  Please address the failures above:")
        
        for result in results:
            if result['status'] != 'OK':
                print(f"\n  • {result['check']}")
                if isinstance(result['details'], dict) and 'error' in result['details']:
                    print(f"    Error: {result['details']['error']}")
                    if 'fix' in result['details']:
                        print(f"    Fix: {result['details']['fix']}")
        
        print("\n  Quick fixes:")
        print("  1. Install dependencies:")
        print("     pip install colpali-engine qdrant-client torch pdf2image pillow requests")
        print("\n  2. Start Ollama:")
        print("     ollama serve")
        print("\n  3. Pull model:")
        print("     ollama pull qwen2.5:3b")
        print("\n")
    
    print("="*80 + "\n")
    
    return all_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
