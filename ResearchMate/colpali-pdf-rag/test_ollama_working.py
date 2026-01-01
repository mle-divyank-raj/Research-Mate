"""
test_ollama_working.py
Tests using your ACTUAL available models (qwen3-vl, qwen2.5, gemma3)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from colpali.llm_factory import OllamaProvider, create_ollama_llm


def test_with_available_models():
    """Test using models actually available in your Ollama installation"""
    
    print("\n" + "="*70)
    print("TESTING WITH ACTUAL AVAILABLE MODELS")
    print("="*70)
    
    # First, get available models
    print("\n1️⃣  Connecting to Ollama...")
    try:
        provider = OllamaProvider(model_name="qwen2.5:3b")
        models = provider.client.list()
        available = [m.get('model') for m in models.get('models', [])]
        print(f"✅ Available models: {available}")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return
    
    # Test 1: Text generation with qwen2.5
    print("\n" + "="*70)
    print("TEST 1: Text Generation with Qwen2.5")
    print("="*70)
    
    try:
        llm = create_ollama_llm(model_name="qwen2.5:3b")
        
        prompt = "What is the capital of France? Answer in one sentence."
        print(f"\n📝 Prompt: {prompt}")
        print("⏳ Generating...")
        
        response = llm.generate(prompt)
        print(f"\n✅ SUCCESS!")
        print(f"Response:\n{response}")
        
        if not response:
            print("\n⚠️  Response is EMPTY - this is the problem!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 2: Text generation with qwen2.5:7b
    print("\n" + "="*70)
    print("TEST 2: Text Generation with Qwen2.5:7b")
    print("="*70)
    
    try:
        llm = create_ollama_llm(model_name="qwen2.5:7b")
        
        prompt = "Explain quantum computing in 2 sentences."
        print(f"\n📝 Prompt: {prompt}")
        print("⏳ Generating...")
        
        response = llm.generate(prompt)
        print(f"\n✅ SUCCESS!")
        print(f"Response:\n{response}")
        
        if not response:
            print("\n⚠️  Response is EMPTY")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Vision with qwen3-vl (YOUR MAIN MODEL)
    print("\n" + "="*70)
    print("TEST 3: Vision Model (qwen3-vl:4b) - YOUR MAIN MODEL")
    print("="*70)
    
    test_image_path = Path(__file__).parent / "test_image.png"
    
    try:
        from PIL import Image, ImageDraw
        
        # Create test image if needed
        if not test_image_path.exists():
            print(f"\n🖼️  Creating test image...")
            img = Image.new('RGB', (200, 200), color='blue')
            draw = ImageDraw.Draw(img)
            draw.rectangle([50, 50, 150, 150], fill='red')
            draw.text((60, 90), "TEST\nIMAGE", fill='white')
            img.save(test_image_path)
            print(f"   ✅ Created at {test_image_path}")
        
        llm = create_ollama_llm(model_name="qwen3-vl:4b")
        
        prompt = "Describe what you see in this image. What shapes and colors are there?"
        print(f"\n📝 Prompt: {prompt}")
        print(f"🖼️  Image: {test_image_path}")
        print("⏳ Generating response...")
        
        response = llm.generate(
            prompt,
            images=[str(test_image_path)],
            num_predict=200  # Allow more output
        )
        print(f"\n✅ SUCCESS!")
        print(f"Response:\n{response}")
        
        if not response:
            print("\n⚠️  Response is EMPTY - Vision model not working")
        else:
            print("\n✅ Vision model is working perfectly!")
            
    except ImportError:
        print("⚠️  PIL not available, skipping image creation")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 4: Gemma3 model
    print("\n" + "="*70)
    print("TEST 4: Text Generation with Gemma3:4b")
    print("="*70)
    
    try:
        llm = create_ollama_llm(model_name="gemma3:4b")
        
        prompt = "What is the meaning of life?"
        print(f"\n📝 Prompt: {prompt}")
        print("⏳ Generating...")
        
        response = llm.generate(prompt)
        print(f"\n✅ SUCCESS!")
        print(f"Response:\n{response}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 5: Check response structure
    print("\n" + "="*70)
    print("TEST 5: Raw Response Structure Debug")
    print("="*70)
    
    try:
        llm = create_ollama_llm(model_name="qwen2.5:3b")
        
        # Make a direct call to inspect response structure
        prompt = "Hi"
        print(f"\n📝 Making raw API call with prompt: '{prompt}'")
        print("⏳ Waiting for response...")
        
        response = llm.client.generate(
            model="qwen2.5:3b",
            prompt=prompt,
            stream=False,
            options={"num_predict": 50}
        )
        
        print(f"\n✅ Raw response received:")
        print(f"   Type: {type(response)}")
        print(f"   Keys: {response.keys() if isinstance(response, dict) else 'N/A'}")
        
        if isinstance(response, dict):
            for key, value in response.items():
                if key == 'response':
                    print(f"   {key}: '{value}' (length: {len(value)})")
                else:
                    print(f"   {key}: {value}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_with_available_models()
    print("\n" + "="*70)
    print("DIAGNOSIS COMPLETE")
    print("="*70)
    print("""
If Tests 1 and 2 show empty responses:
   → Issue is in how the response is being extracted/formatted

If Test 3 (Vision) shows empty response:
   → The vision model may need different handling

If all tests pass with responses:
   → Your Ollama provider is working fine
   → The issue is upstream in pdf_chatbot.py or chat.py
    """)
