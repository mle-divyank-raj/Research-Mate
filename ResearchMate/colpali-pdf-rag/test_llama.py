from colpali import LLMFactory, create_llama_llm
import logging

logging.basicConfig(level=logging.DEBUG)
# adjust model_name to a small HF model if you don't have access to meta-llama
model_name = "meta-llama/Llama-3.1-8B-Instruct"  # or path/to/local/model
try:
    # create via factory (uses LocalLlamaProvider)
    llm = create_llama_llm(model_name=model_name, device="cpu", max_tokens=64)
    resp = llm.generate("Hello, what is RAG?")
    print("Response:", resp)
except Exception as e:
    print("Failed to load/generate:", e)
    raise