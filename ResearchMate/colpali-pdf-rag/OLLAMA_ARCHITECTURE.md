# Ollama Integration - Visual Overview

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         PDF Chatbot                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              CLI (pdf_chatbot.py)                        │  │
│  │  --llm {openai|gemini|grok|llama|ollama}                │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                  │
│  ┌──────────────────────────▼──────────────────────────────┐  │
│  │            LLMFactory                                   │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │ List of Providers:                               │   │  │
│  │  │ • OpenAIProvider ─────────► OpenAI API           │   │  │
│  │  │ • GeminiProvider ─────────► Google Gemini        │   │  │
│  │  │ • GrokProvider ───────────► X.AI Grok            │   │  │
│  │  │ • LocalLlamaProvider ─────► Local Model          │   │  │
│  │  │ • OllamaProvider ─────────► Ollama Server (NEW!) │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                  │
│  ┌──────────────────────────▼──────────────────────────────┐  │
│  │          StreamingPDFChat                              │  │
│  │  • Retrieves context from PDFs                         │  │
│  │  • Calls LLM to generate responses                     │  │
│  │  • Maintains conversation history                      │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │  OllamaProvider   │
                    │  ┌───────────────┐│
                    │  │ • Connect to  ││
                    │  │   Ollama API  ││
                    │  │ • Validate    ││
                    │  │   model       ││
                    │  │ • Generate    ││
                    │  │   response    ││
                    │  └───────────────┘│
                    └────────┬──────────┘
                             │
            ┌────────────────▼────────────────┐
            │  Ollama Server                  │
            │  (localhost:11434)              │
            │  ┌──────────────────────────┐   │
            │  │ Model: mistral           │   │
            │  │ Model: llama2            │   │
            │  │ Model: neural-chat       │   │
            │  │ Model: dolphin-mixtral   │   │
            │  │ ... any ollama model     │   │
            │  └──────────────────────────┘   │
            └────────────────────────────────┘
```

## Integration Flow

```
User Input
    │
    ▼
┌─────────────────────────────────────────┐
│ pdf_chatbot.py CLI Arguments            │
│ --llm ollama --model mistral            │
│ --temperature 0.7 --top-k 40            │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ LLMFactory.create("ollama", ...)        │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ OllamaProvider Initialization           │
│ • Validate connection to Ollama         │
│ • Check model availability              │
│ • Store configuration                   │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ StreamingPDFChat                        │
│ • Load PDF                              │
│ • Create embeddings                     │
│ • Build vector store                    │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ User asks question                      │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ Retrieve relevant PDF context           │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ OllamaProvider.generate(prompt, ...)    │
│ • HTTP POST to Ollama API               │
│ • Apply temperature/sampling params     │
│ • Stream or batch response              │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ Ollama Server Processes                 │
│ • Load model into memory                │
│ • Run inference                         │
│ • Return generated text                 │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│ Return response to user                 │
│ • Display answer                        │
│ • Show sources                          │
│ • Update history                        │
└─────────────────────────────────────────┘
```

## Model Selection Flowchart

```
                    Need LLM for PDF Chat?
                            │
                ┌───────────┴───────────┐
                │                       │
        Have API Keys?              No API Keys?
                │                       │
             ┌──▼──────┐            ┌──▼──────────┐
             │          │            │              │
          Yes│         No           │              │
             │          │            │              │
        ┌────▼────┐    │        ┌────▼──────────┐
        │OpenAI   │    │        │Use Ollama     │
        │Gemini   │    │        │(Offline)      │
        │Grok     │    │        └────┬──────────┘
        └────┬────┘    │             │
             │         │      ┌──────▼──────────┐
             │    ┌────▼───┐  │ Choose Model:   │
             │    │Local   │  │                 │
             │    │Llama   │  │ mistral         │
             │    │(GPU    │  │ neural-chat     │
             │    │heavy)  │  │ llama2          │
             │    └────┬───┘  │ dolphin-mixtral │
             │         │      │ orca-mini       │
             │         │      └────┬────────────┘
             │         │           │
             └────┬────┴───────────┘
                  │
                  ▼
          ┌─────────────────┐
          │Use with Chatbot │
          └─────────────────┘
```

## File Structure

```
colpali-pdf-rag/
│
├── pdf_chatbot.py                    (Updated - CLI with --llm ollama)
├── OLLAMA_COMPLETE.md                (This is where to start!)
├── OLLAMA_QUICK_START.md             (5-minute quickstart)
├── OLLAMA_INTEGRATION.md             (Comprehensive guide)
├── OLLAMA_SETUP.md                   (Detailed setup)
├── OLLAMA_IMPLEMENTATION_SUMMARY.md  (Technical details)
├── README_OLLAMA_SECTION.md          (For README.md)
│
├── colpali/
│   ├── __init__.py                   (Updated - exports)
│   ├── llm_factory.py                (Updated - OllamaProvider)
│   ├── chat.py
│   ├── engine.py
│   ├── exceptions.py
│   ├── utils.py
│   ├── models/
│   └── stores/
│
├── Examples/
│   ├── basic_usage.py
│   └── ollama_example.py             (NEW - working example)
│
├── requirements.txt
├── README.md
└── ...
```

## Class Hierarchy

```
BaseLLMProvider (Abstract Base Class)
│
├── OpenAIProvider
│   └── Uses: openai.OpenAI client
│
├── GeminiProvider
│   └── Uses: google.generativeai
│
├── GrokProvider
│   └── Uses: openai.OpenAI client (compatible)
│
├── LocalLlamaProvider
│   └── Uses: transformers + torch
│
└── OllamaProvider (NEW!)
    ├── Uses: requests library
    ├── Endpoint: http://localhost:11434/api/generate
    ├── Validation: Model availability check
    └── Error Handling: Connection & timeout errors
```

## Usage Comparison

### Before (Without Ollama)
```
OpenAI → Requires API key + internet
Gemini → Requires API key + internet
Local Llama → Requires GPU + large download + complex setup
```

### After (With Ollama)
```
Ollama → Just run: ollama serve + ollama pull model ✨
```

## Parameter Mapping

```
CLI Argument          → OllamaProvider Parameter
──────────────────────────────────────────────────
--temperature 0.7     → temperature: 0.7
--top-k 40           → top_k: 40
--top-p 0.9          → top_p: 0.9
--ollama-url http... → base_url: "http://..."
--model mistral      → model_name: "mistral"
```

## Response Pipeline

```
User Question
    │
    ▼
Vector Similarity Search (Get relevant PDF pages)
    │
    ▼
Build Context Prompt
    ┌─────────────────────────────────────────┐
    │ System: You are a helpful assistant... │
    │                                         │
    │ Context from PDF pages:                 │
    │ [Page 1 excerpt]                        │
    │ [Page 2 excerpt]                        │
    │ [Page 3 excerpt]                        │
    │                                         │
    │ Question: What is this about?           │
    │ Answer:                                 │
    └─────────────────────────────────────────┘
    │
    ▼
OllamaProvider.generate(prompt)
    │
    ▼
HTTP POST to Ollama API with:
{
    "model": "mistral",
    "prompt": "[full prompt]",
    "temperature": 0.7,
    "top_k": 40,
    "top_p": 0.9,
    "num_predict": 256
}
    │
    ▼
Ollama Server Inference
    │
    ▼
Response: "The document discusses..."
    │
    ▼
Display to User + Show Sources
```

---

**Start with:** `OLLAMA_QUICK_START.md`
