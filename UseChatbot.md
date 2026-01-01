# PDF Chatbot CLI - Complete Usage Guide

## Quick Start

### 1. Simple Version (Easiest)

```bash
# Download the simple chatbot
wget https://raw.githubusercontent.com/yourusername/colpali-pdf-rag/main/examples/simple_chatbot.py

# Run with your PDF
python simple_chatbot.py document.pdf sk-your-openai-key

# Or use environment variable
export OPENAI_API_KEY="sk-your-key"
python simple_chatbot.py document.pdf
```

### 2. Full Version (More Features)

```bash
# Download the full chatbot
wget https://raw.githubusercontent.com/yourusername/colpali-pdf-rag/main/examples/pdf_chatbot.py

# Run with OpenAI
python pdf_chatbot.py document.pdf --llm openai --api-key sk-...

# Run with multiple PDFs
python pdf_chatbot.py doc1.pdf doc2.pdf doc3.pdf --llm openai
```

## Installation

```bash
# Install the library
pip install colpali-pdf-rag

# Install system dependencies
# Ubuntu/Debian:
sudo apt-get install poppler-utils

# macOS:
brew install poppler

# Install specific LLM providers (optional)
pip install colpali-pdf-rag[openai]    # For OpenAI
pip install colpali-pdf-rag[gemini]    # For Gemini
pip install colpali-pdf-rag[local]     # For local Llama
pip install colpali-pdf-rag[all]       # Everything
```

## Usage Examples

### Basic Usage

```bash
# With OpenAI GPT-4
python pdf_chatbot.py research_paper.pdf --llm openai --model gpt-4

# With Google Gemini
python pdf_chatbot.py document.pdf --llm gemini --api-key your-key

# With X.AI Grok
python pdf_chatbot.py document.pdf --llm grok --api-key xai-...

# With Local Llama (offline, no API key needed!)
python pdf_chatbot.py document.pdf --llm llama --model meta-llama/Llama-3.1-8B-Instruct
```

### Multiple Documents

```bash
# Chat with multiple PDFs at once
python pdf_chatbot.py paper1.pdf paper2.pdf paper3.pdf --llm openai

# The chatbot will search across all documents
```

### Different Embedding Models

```bash
# Use ColQwen2 (best for documents, default)
python pdf_chatbot.py doc.pdf --embedding-model colqwen2

# Use CLIP (faster, good for images)
python pdf_chatbot.py doc.pdf --embedding-model clip

# Use SigLIP (efficient alternative)
python pdf_chatbot.py doc.pdf --embedding-model siglip
```

### Different Vector Stores

```bash
# FAISS (default, fast, local)
python pdf_chatbot.py doc.pdf --vector-store faiss

# Qdrant (production-ready)
python pdf_chatbot.py doc.pdf --vector-store qdrant --qdrant-url http://localhost:6333

# Chroma (embedded database)
python pdf_chatbot.py doc.pdf --vector-store chroma --chroma-dir ./db

# Pinecone (cloud)
python pdf_chatbot.py doc.pdf --vector-store pinecone --api-key your-key --pinecone-env us-west1-gcp
```

### Hybrid Search (Better Accuracy)

```bash
# Enable text extraction and hybrid search
python pdf_chatbot.py doc.pdf --extract-text --vector-store faiss_hybrid

# Requires pytesseract: pip install pytesseract
```

### Performance Options

```bash
# Use GPU for faster processing
python pdf_chatbot.py doc.pdf --device cuda

# Use CPU (if no GPU available)
python pdf_chatbot.py doc.pdf --device cpu

# Increase context pages for better answers
python pdf_chatbot.py doc.pdf --context-pages 5

# Lower DPI for faster processing (lower quality)
python pdf_chatbot.py doc.pdf --dpi 150
```

## Interactive Commands

Once the chatbot is running, you can use these commands:

```
💬 You: help
  Shows help message and available commands

💬 You: stats
  Displays index statistics (pages, documents, etc.)

💬 You: history
  Shows your conversation history

💬 You: sources
  Shows sources from the last answer

💬 You: clear
  Clears conversation history

💬 You: quit (or exit, q)
  Exits the chatbot
```

## Example Sessions

### Research Paper Analysis

```bash
$ python pdf_chatbot.py research_paper.pdf --llm openai

🚀 Initializing PDF Chatbot...
📄 Indexing PDFs...
  [1/1] Processing research_paper.pdf... ✓ (12 pages, 3.45s)
✅ Indexed 12 pages from 1 document(s)

======================================================================
                    PDF CHATBOT - INTERACTIVE MODE
======================================================================

💬 You: What is the main research question?

🤔 Thinking...

💡 Answer:
The main research question is: "How can vision-language models be adapted
for efficient document retrieval without requiring OCR preprocessing?"

📚 Sources (3 page(s) referenced):
  [1] research_paper, Page 1 (relevance: 0.847)
  [2] research_paper, Page 3 (relevance: 0.792)
  [3] research_paper, Page 2 (relevance: 0.734)

💬 You: What methodology did they use?

🤔 Thinking...

💡 Answer:
The researchers employed a multi-vector retrieval approach called ColBERT,
adapting it for visual document understanding. They trained a model on
image-text pairs from documents, enabling late interaction between query
and document embeddings...

📚 Sources (3 page(s) referenced):
  [1] research_paper, Page 4 (relevance: 0.891)
  [2] research_paper, Page 5 (relevance: 0.823)
  [3] research_paper, Page 6 (relevance: 0.756)

💬 You: sources

📚 Sources from Last Response:
----------------------------------------------------------------------

[1] research_paper, Page 4
    Relevance Score: 0.8910
    Excerpt: The methodology section describes our approach to visual
    document retrieval. We build upon the ColBERT architecture...

[2] research_paper, Page 5
    Relevance Score: 0.8230
    Excerpt: Training was performed on a corpus of 10M document pages
    with corresponding queries...

[3] research_paper, Page 6
    Relevance Score: 0.7560
    Excerpt: Evaluation metrics include MRR@10, Recall@100, and NDCG@10...

----------------------------------------------------------------------

💬 You: quit

======================================================================
                    👋 Thanks for using PDF Chatbot!
======================================================================
```

### Legal Document Review

```bash
$ python pdf_chatbot.py contract.pdf --llm gpt-4 --context-pages 5

💬 You: What are the key obligations of Party A?

💡 Answer:
Based on the contract, Party A has the following key obligations:

1. Payment of $50,000 within 30 days of contract signing (Section 3.1)
2. Delivery of completed work by December 31, 2024 (Section 2.2)
3. Maintenance of confidentiality regarding proprietary information (Section 7.1)
4. Compliance with all applicable laws and regulations (Section 9.3)

📚 Sources (5 page(s) referenced):
  [1] contract, Page 3 (relevance: 0.923)
  [2] contract, Page 2 (relevance: 0.887)
  [3] contract, Page 7 (relevance: 0.854)
  [4] contract, Page 9 (relevance: 0.821)
  [5] contract, Page 5 (relevance: 0.798)
```

### Technical Manual Q&A

```bash
$ python pdf_chatbot.py manual.pdf --llm llama --extract-text

💬 You: How do I reset the device?

💡 Answer:
To reset the device, follow these steps:

1. Power off the device completely
2. Press and hold the reset button (located on the back panel)
3. While holding the reset button, power on the device
4. Continue holding for 10 seconds until the LED flashes red
5. Release the button