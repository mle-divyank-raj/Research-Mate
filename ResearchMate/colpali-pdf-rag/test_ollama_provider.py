"""
test_ollama_provider.py
Comprehensive test suite for Ollama LLM provider with hardcoded values
"""

import sys
from pathlib import Path

# Add the module to path
sys.path.insert(0, str(Path(__file__).parent))

from colpali.llm_factory import OllamaProvider, create_ollama_llm


def test_ollama_connection():
    """Test 1: Basic Ollama connection"""
    print("\n" + "="*70)
    print("TEST 1: Basic Ollama Connection")
    print("="*70)
    
    try:
        print("\n📡 Attempting to connect to Ollama at http://localhost:11434...")
        provider = OllamaProvider(
            model_name="llama2",
            host="http://localhost:11434"
        )
        print("✅ Connection successful!")
        print(f"   Model: {provider.model_name}")
        print(f"   Host: {provider.host}")
        print(f"   Default params: {provider.default_params}")
        return provider
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\n💡 Make sure Ollama is running:")
        print("   1. Install Ollama from https://ollama.ai")
        print("   2. Run: ollama serve")
        print("   3. In another terminal, pull a model: ollama pull llama2")
        return None


def test_simple_generation(provider):
    """Test 2: Simple text generation without images"""
    print("\n" + "="*70)
    print("TEST 2: Simple Text Generation (No Images)")
    print("="*70)
    
    if not provider:
        print("⏭️  Skipping - provider not available")
        return False
    
    prompt = "Say hello in one sentence."
    print(f"\n📝 Prompt: {prompt}")
    print("⏳ Generating response...")
    
    try:
        response = provider.generate(prompt)
        print(f"\n✅ Success!")
        print(f"   Response: {response}")
        
        if not response:
            print("   ⚠️  WARNING: Response is empty!")
            return False
        return True
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return False


def test_with_custom_params(provider):
    """Test 3: Generation with custom parameters"""
    print("\n" + "="*70)
    print("TEST 3: Generation with Custom Parameters")
    print("="*70)
    
    if not provider:
        print("⏭️  Skipping - provider not available")
        return False
    
    prompt = "What is 2+2?"
    print(f"\n📝 Prompt: {prompt}")
    print("⏳ Generating response with custom params...")
    print("   Parameters: temperature=0.5, top_k=30, top_p=0.8, num_predict=100")
    
    try:
        response = provider.generate(
            prompt,
            temperature=0.5,
            top_k=30,
            top_p=0.8,
            num_predict=100
        )
        print(f"\n✅ Success!")
        print(f"   Response: {response}")
        return True
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return False


def test_vision_model_available(provider):
    """Test 4: Check if vision model is available"""
    print("\n" + "="*70)
    print("TEST 4: Check Available Models")
    print("="*70)
    
    if not provider:
        print("⏭️  Skipping - provider not available")
        return False
    
    try:
        models = provider.client.list()
        available_models = models.get('models', [])
        
        print(f"\n✅ Available models ({len(available_models)}):")
        for model in available_models:
            model_name = model.get('model', 'unknown')
            print(f"   - {model_name}")
        
        # Check for vision models
        vision_models = [m for m in available_models if 'vl' in m.get('model', '').lower()]
        
        if vision_models:
            print(f"\n🎨 Vision models available:")
            for model in vision_models:
                print(f"   - {model.get('model')}")
            return True
        else:
            print(f"\n⚠️  No vision models found!")
            print("   To test vision capability, pull a vision model:")
            print("   ollama pull qwen3-vl:4b")
            return False
            
    except Exception as e:
        print(f"❌ Failed to list models: {e}")
        return False


def test_vision_generation_with_placeholder(provider):
    """Test 5: Vision generation with placeholder image path"""
    print("\n" + "="*70)
    print("TEST 5: Vision Generation with Placeholder Path")
    print("="*70)
    
    if not provider:
        print("⏭️  Skipping - provider not available")
        return False
    
    # Create a simple test image
    test_image_path = Path(__file__).parent / "test_image.png"
    
    try:
        from PIL import Image, ImageDraw
        
        if not test_image_path.exists():
            print(f"\n🖼️  Creating test image at {test_image_path}...")
            # Create a simple test image
            img = Image.new('RGB', (100, 100), color='red')
            draw = ImageDraw.Draw(img)
            draw.text((20, 40), "TEST", fill='white')
            img.save(test_image_path)
            print("   ✅ Test image created")
        else:
            print(f"   📄 Using existing test image: {test_image_path}")
        
        prompt = "What is in this image? Describe it briefly."
        print(f"\n📝 Prompt: {prompt}")
        print(f"🖼️  Image path: {test_image_path}")
        print("⏳ Generating response...")
        
        response = provider.generate(
            prompt,
            images=[str(test_image_path)]
        )
        
        if response:
            print(f"\n✅ Success!")
            print(f"   Response: {response}")
            return True
        else:
            print(f"\n⚠️  Empty response received")
            return False
            
    except ImportError:
        print("⚠️  PIL not available, creating placeholder test instead")
        
        # Test with non-existent path (to see error handling)
        fake_path = "/tmp/fake_image.png"
        print(f"\n📝 Testing image path extraction with: {fake_path}")
        
        extracted = provider._extract_image_path(fake_path)
        print(f"   Extracted path: {extracted}")
        
        if extracted is None:
            print("   ✅ Correctly returned None for non-existent path")
            return True
        return False
        
    except Exception as e:
        print(f"❌ Vision test failed: {e}")
        return False


def test_dict_image_format(provider):
    """Test 6: Image dict format handling"""
    print("\n" + "="*70)
    print("TEST 6: Image Dict Format Handling")
    print("="*70)
    
    if not provider:
        print("⏭️  Skipping - provider not available")
        return False
    
    test_image_path = Path(__file__).parent / "test_image.png"
    
    # Test with dict format (as returned by RAG engine)
    images_dict = {
        'image': str(test_image_path),
        'source': 1,
        'doc_id': 'test_doc',
        'page': 1
    }
    
    print(f"\n📋 Testing dict format extraction:")
    print(f"   Input: {images_dict}")
    
    extracted = provider._extract_image_path(images_dict)
    print(f"   Extracted path: {extracted}")
    
    if test_image_path.exists():
        if extracted:
            print(f"   ✅ Successfully extracted path from dict")
            return True
        else:
            print(f"   ❌ Failed to extract path")
            return False
    else:
        if extracted is None:
            print(f"   ✅ Correctly returned None for non-existent file")
            return True
        return False


def test_create_ollama_llm_convenience():
    """Test 7: Convenience function create_ollama_llm"""
    print("\n" + "="*70)
    print("TEST 7: Convenience Function (create_ollama_llm)")
    print("="*70)
    
    try:
        print("\n📦 Creating provider using convenience function...")
        llm = create_ollama_llm(
            model_name="llama2",
            host="http://localhost:11434",
            temperature=0.6
        )
        
        print("✅ Provider created successfully!")
        print(f"   Model: {llm.model_name}")
        print(f"   Host: {llm.host}")
        print(f"   Temperature: {llm.default_params['temperature']}")
        
        # Try generation
        response = llm.generate("Test message")
        if response:
            print(f"\n✅ Generation works!")
            print(f"   Response: {response[:100]}...")
            return True
        else:
            print(f"\n⚠️  Empty response from generation")
            return False
            
    except Exception as e:
        print(f"❌ Convenience function test failed: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*70)
    print("OLLAMA PROVIDER TEST SUITE")
    print("="*70)
    print("Testing Ollama LLM provider with hardcoded values")
    print("Start time: ", end="")
    from datetime import datetime
    print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    results = {}
    
    # Test 1: Connection
    provider = test_ollama_connection()
    results["Connection"] = provider is not None
    
    if provider:
        # Test 2: Simple generation
        results["Simple Generation"] = test_simple_generation(provider)
        
        # Test 3: Custom params
        results["Custom Parameters"] = test_with_custom_params(provider)
        
        # Test 4: Available models
        results["Model Listing"] = test_vision_model_available(provider)
        
        # Test 5: Vision generation
        results["Vision Generation"] = test_vision_generation_with_placeholder(provider)
        
        # Test 6: Dict format
        results["Image Dict Format"] = test_dict_image_format(provider)
    
    # Test 7: Convenience function
    results["Convenience Function"] = test_create_ollama_llm_convenience()
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:10} - {test_name}")
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    elif passed >= total * 0.5:
        print(f"\n⚠️  Some tests failed - check Ollama installation and configuration")
    else:
        print(f"\n❌ Most tests failed - Ollama may not be running")
    
    return results


if __name__ == "__main__":
    results = run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if all(results.values()) else 1)
