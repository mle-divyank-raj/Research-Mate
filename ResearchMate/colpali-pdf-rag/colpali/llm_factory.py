"""
colpali_rag/llm_factory.py
LLM Factory for extensible LLM provider integration
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import os


class BaseLLMProvider(ABC):
    """
    Base class for LLM providers.
    
    Extend this class to create custom LLM integrations.
    
    Example:
        >>> class MyCustomLLM(BaseLLMProvider):
        >>>     def generate(self, prompt: str, **kwargs) -> str:
        >>>         # Your implementation
        >>>         return response
    """
    
    def __init__(self, model_name: str, **kwargs):
        """
        Initialize the LLM provider.
        
        Args:
            model_name: Name/identifier of the model
            **kwargs: Provider-specific configuration
        """
        self.model_name = model_name
        self.config = kwargs
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: Input prompt
            **kwargs: Generation parameters (temperature, max_tokens, etc.)
            
        Returns:
            Generated text response
        """
        pass
    
    def __call__(self, prompt: str, **kwargs) -> str:
        """Allow provider to be called directly"""
        return self.generate(prompt, **kwargs)
    
    def validate_config(self) -> bool:
        """Validate provider configuration. Override if needed."""
        return True


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI API provider (GPT-4, GPT-3.5, etc.)
    
    Example:
        >>> provider = OpenAIProvider(
        >>>     model_name="gpt-4",
        >>>     api_key="sk-...",
        >>>     temperature=0.7
        >>> )
        >>> response = provider.generate("Hello!")
    """
    
    def __init__(
        self,
        model_name: str = "gpt-4-turbo-preview",
        api_key: Optional[str] = None,
        organization: Optional[str] = None,
        base_url: Optional[str] = None,
        **kwargs
    ):
        super().__init__(model_name, **kwargs)
        
        try:
            import openai
        except ImportError:
            raise ImportError("openai package required. Install: pip install openai")
        
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY or pass api_key")
        
        self.client = openai.OpenAI(
            api_key=self.api_key,
            organization=organization,
            base_url=base_url
        )
        
        self.default_params = {
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 1024),
            "top_p": kwargs.get("top_p", 1.0),
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using OpenAI API"""
        params = {**self.default_params, **kwargs}
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=params["temperature"],
            max_tokens=params["max_tokens"],
            top_p=params["top_p"]
        )
        
        return response.choices[0].message.content


class GeminiProvider(BaseLLMProvider):
    """
    Google Gemini API provider
    
    Example:
        >>> provider = GeminiProvider(
        >>>     model_name="gemini-pro",
        >>>     api_key="your-key"
        >>> )
        >>> response = provider.generate("Explain quantum computing")
    """
    
    def __init__(
        self,
        model_name: str = "gemini-pro",
        api_key: Optional[str] = None,
        **kwargs
    ):
        super().__init__(model_name, **kwargs)
        
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError(
                "google-generativeai package required. "
                "Install: pip install google-generativeai"
            )
        
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("Google API key required. Set GOOGLE_API_KEY or pass api_key")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model_name)
        
        self.generation_config = {
            "temperature": kwargs.get("temperature", 0.7),
            "max_output_tokens": kwargs.get("max_tokens", 1024),
            "top_p": kwargs.get("top_p", 1.0),
            "top_k": kwargs.get("top_k", 40),
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using Gemini API"""
        config = {**self.generation_config, **kwargs}
        
        response = self.model.generate_content(
            prompt,
            generation_config=config
        )
        
        return response.text


class GrokProvider(BaseLLMProvider):
    """
    X.AI Grok API provider
    
    Example:
        >>> provider = GrokProvider(
        >>>     model_name="grok-beta",
        >>>     api_key="xai-..."
        >>> )
        >>> response = provider.generate("What's new in AI?")
    """
    
    def __init__(
        self,
        model_name: str = "grok-beta",
        api_key: Optional[str] = None,
        base_url: str = "https://api.x.ai/v1",
        **kwargs
    ):
        super().__init__(model_name, **kwargs)
        
        try:
            import openai
        except ImportError:
            raise ImportError("openai package required. Install: pip install openai")
        
        self.api_key = api_key or os.getenv("XAI_API_KEY")
        if not self.api_key:
            raise ValueError("X.AI API key required. Set XAI_API_KEY or pass api_key")
        
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=base_url
        )
        
        self.default_params = {
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 1024),
            "top_p": kwargs.get("top_p", 1.0),
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using Grok API"""
        params = {**self.default_params, **kwargs}
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=params["temperature"],
            max_tokens=params["max_tokens"],
            top_p=params["top_p"]
        )
        
        return response.choices[0].message.content


class OllamaProvider(BaseLLMProvider):
    """
    Ollama local model provider (via HTTP API)
    
    Supports any model available in Ollama (llama2, mistral, neural-chat, etc.)
    
    Prerequisites:
        1. Install Ollama from https://ollama.ai
        2. Run Ollama server: ollama serve
        3. Pull your desired model: ollama pull llama2 (or your chosen model)
    
    Example:
        >>> provider = OllamaProvider(
        >>>     model_name="llama2",
        >>>     base_url="http://localhost:11434"
        >>> )
        >>> response = provider.generate("Explain machine learning")
        
        >>> # With custom parameters
        >>> provider = OllamaProvider(
        >>>     model_name="mistral",
        >>>     base_url="http://localhost:11434",
        >>>     temperature=0.5,
        >>>     top_k=40,
        >>>     top_p=0.9
        >>> )
    """
    
    def __init__(
        self,
        model_name: str = "llama2",
        base_url: str = "http://localhost:11434",
        **kwargs
    ):
        super().__init__(model_name, **kwargs)
        
        try:
            import requests
        except ImportError:
            raise ImportError(
                "requests package required for Ollama. "
                "Install: pip install requests"
            )
        
        self.base_url = base_url.rstrip('/')
        self.endpoint = f"{self.base_url}/api/generate"
        
        # Test connection
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            available_models = response.json().get('models', [])
            model_names = [m['name'].split(':')[0] for m in available_models]
            
            if model_name not in model_names:
                print(f"⚠️  Warning: Model '{model_name}' not found in Ollama.")
                print(f"   Available models: {', '.join(model_names)}")
                print(f"   Pull it with: ollama pull {model_name}")
        except Exception as e:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. "
                f"Make sure Ollama is running: ollama serve\n"
                f"Error: {e}"
            )
        
        self.default_params = {
            "temperature": kwargs.get("temperature", 0.7),
            "top_k": kwargs.get("top_k", 40),
            "top_p": kwargs.get("top_p", 0.9),
            "num_predict": kwargs.get("num_predict", 256),
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using Ollama API"""
        import requests
        
        params = {**self.default_params, **kwargs}
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "temperature": params["temperature"],
            "top_k": params["top_k"],
            "top_p": params["top_p"],
            "num_predict": params["num_predict"],
        }
        
        try:
            response = requests.post(self.endpoint, json=payload, timeout=300)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "").strip()
        
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. "
                f"Start Ollama with: ollama serve"
            )
        except requests.exceptions.Timeout:
            raise TimeoutError(
                "Ollama request timed out. Try a smaller model or increase timeout."
            )
        except Exception as e:
            raise RuntimeError(f"Ollama API error: {e}")
    
    def validate_config(self) -> bool:
        """Validate Ollama connection and model availability"""
        try:
            import requests
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False


class LocalLlamaProvider(BaseLLMProvider):
    """
    Local Llama model provider using Hugging Face Transformers
    
    Example:
        >>> provider = LocalLlamaProvider(
        >>>     model_name="meta-llama/Llama-3.1-8B-Instruct",
        >>>     device="cuda"
        >>> )
        >>> response = provider.generate("Explain RAG systems")
    """
    
    def __init__(
        self,
        model_name: str = "meta-llama/Llama-3.1-8B-Instruct",
        device: Optional[str] = None,
        load_in_8bit: bool = False,
        load_in_4bit: bool = False,
        **kwargs
    ):
        super().__init__(model_name, **kwargs)
        
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM
            import torch
        except ImportError:
            raise ImportError(
                "transformers and torch required. "
                "Install: pip install transformers torch"
            )
        
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        model_kwargs = {
            "device_map": "auto" if self.device == "cuda" else None,
            "torch_dtype": torch.float16 if self.device == "cuda" else torch.float32,
        }
        
        if load_in_8bit:
            model_kwargs["load_in_8bit"] = True
        elif load_in_4bit:
            model_kwargs["load_in_4bit"] = True
        
        print(f"Loading {model_name}... This may take a minute.")
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            **model_kwargs
        )
        
        if not load_in_8bit and not load_in_4bit and self.device != "auto":
            self.model = self.model.to(self.device)
        
        self.model.eval()
        
        self.generation_config = {
            "max_new_tokens": kwargs.get("max_tokens", 512),
            "temperature": kwargs.get("temperature", 0.7),
            "top_p": kwargs.get("top_p", 0.9),
            "do_sample": kwargs.get("do_sample", True),
            "repetition_penalty": kwargs.get("repetition_penalty", 1.1),
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate response using local Llama model"""
        import torch
        
        gen_config = {**self.generation_config, **kwargs}
        
        formatted_prompt = f"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\n{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"
        
        inputs = self.tokenizer(formatted_prompt, return_tensors="pt")
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=gen_config["max_new_tokens"],
                temperature=gen_config["temperature"],
                top_p=gen_config["top_p"],
                do_sample=gen_config["do_sample"],
                repetition_penalty=gen_config["repetition_penalty"],
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        response = full_response[len(prompt):].strip()
        
        return response


class LLMFactory:
    """
    Factory for creating and managing LLM providers.
    
    Example:
        >>> # Use built-in providers
        >>> factory = LLMFactory()
        >>> openai_llm = factory.create("openai", model_name="gpt-4")
        >>> gemini_llm = factory.create("gemini", api_key="...")
        >>> 
        >>> # Register custom provider
        >>> factory.register("custom", MyCustomProvider)
        >>> custom_llm = factory.create("custom", model_name="my-model")
    """
    
    _providers: Dict[str, type] = {
        "openai": OpenAIProvider,
        "gemini": GeminiProvider,
        "grok": GrokProvider,
        "llama": LocalLlamaProvider,
        "ollama": OllamaProvider,
    }
    
    @classmethod
    def register(cls, name: str, provider_class: type):
        """
        Register a new LLM provider.
        
        Args:
            name: Provider name
            provider_class: Provider class (must inherit from BaseLLMProvider)
        """
        if not issubclass(provider_class, BaseLLMProvider):
            raise TypeError(
                f"Provider must inherit from BaseLLMProvider, got {provider_class}"
            )
        cls._providers[name] = provider_class
    
    @classmethod
    def create(cls, provider: str, **kwargs) -> BaseLLMProvider:
        """
        Create an LLM provider instance.
        
        Args:
            provider: Provider name (openai, gemini, grok, llama, or custom)
            **kwargs: Provider-specific initialization parameters
            
        Returns:
            Initialized LLM provider
            
        Raises:
            ValueError: If provider not found
        """
        if provider not in cls._providers:
            available = ", ".join(cls._providers.keys())
            raise ValueError(
                f"Unknown provider '{provider}'. Available: {available}"
            )
        
        provider_class = cls._providers[provider]
        return provider_class(**kwargs)
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """List all registered providers"""
        return list(cls._providers.keys())
    
    @classmethod
    def get_provider_info(cls, provider: str) -> Dict[str, Any]:
        """Get information about a provider"""
        if provider not in cls._providers:
            raise ValueError(f"Unknown provider: {provider}")
        
        provider_class = cls._providers[provider]
        return {
            "name": provider,
            "class": provider_class.__name__,
            "description": provider_class.__doc__.strip() if provider_class.__doc__ else "",
        }


# Convenience functions for quick setup

def create_openai_llm(
    model_name: str = "gpt-4o-mini",
    api_key: Optional[str] = None,
    **kwargs
) -> OpenAIProvider:
    """Quick setup for OpenAI"""
    return LLMFactory.create("openai", model_name=model_name, api_key=api_key, **kwargs)


def create_gemini_llm(
    model_name: str = "gemini-pro",
    api_key: Optional[str] = None,
    **kwargs
) -> GeminiProvider:
    """Quick setup for Gemini"""
    return LLMFactory.create("gemini", model_name=model_name, api_key=api_key, **kwargs)


def create_grok_llm(
    model_name: str = "grok-beta",
    api_key: Optional[str] = None,
    **kwargs
) -> GrokProvider:
    """Quick setup for Grok"""
    return LLMFactory.create("grok", model_name=model_name, api_key=api_key, **kwargs)


def create_llama_llm(
    model_name: str = "meta-llama/Llama-3.1-8B-Instruct",
    device: Optional[str] = None,
    **kwargs
) -> LocalLlamaProvider:
    """Quick setup for local Llama"""
    return LLMFactory.create("llama", model_name=model_name, device=device, **kwargs)


def create_ollama_llm(
    model_name: str = "llama2",
    base_url: str = "http://localhost:11434",
    **kwargs
) -> OllamaProvider:
    """
    Quick setup for Ollama
    
    Args:
        model_name: Ollama model name (llama2, mistral, neural-chat, etc.)
        base_url: Ollama server URL (default: http://localhost:11434)
        **kwargs: Additional parameters (temperature, top_k, top_p, num_predict)
        
    Returns:
        OllamaProvider instance
        
    Example:
        >>> llm = create_ollama_llm(model_name="mistral")
        >>> response = llm.generate("What is AI?")
    """
    return LLMFactory.create("ollama", model_name=model_name, base_url=base_url, **kwargs)