"""
colpali_rag/chat.py
Chat interface with LLM Factory integration
"""

from typing import Optional, Dict, Any, List, Union, Callable

from .llm_factory import BaseLLMProvider, LLMFactory


class StreamingPDFChat:
    """
    High-level interface for PDF chat with integrated LLM support.
    
    Supports both LLM providers and custom functions.
    
    Example with LLM Provider:
        >>> from colpali_rag import PDFRagEngine, StreamingPDFChat, create_openai_llm
        >>> 
        >>> engine = PDFRagEngine()
        >>> engine.add_pdf("document.pdf")
        >>> 
        >>> llm = create_openai_llm(api_key="sk-...")
        >>> chat = StreamingPDFChat(engine, llm)
        >>> 
        >>> response = chat.ask("What is this document about?")
        >>> print(response)
    """
    
    def __init__(
        self,
        rag_engine,
        llm: Union[BaseLLMProvider, Callable[[str], str]],
        context_pages: int = 3,
        system_prompt: Optional[str] = None,
        include_metadata: bool = True
    ):
        """
        Initialize chat interface.
        
        Args:
            rag_engine: PDFRagEngine instance
            llm: LLM provider instance or callable function
            context_pages: Number of pages to include as context
            system_prompt: Custom system prompt (optional)
            include_metadata: Include document metadata in context
        """
        self.rag = rag_engine
        self.llm = llm
        self.context_pages = context_pages
        self.include_metadata = include_metadata
        self.conversation_history = []
        
        # Default system prompt
        self.system_prompt = system_prompt or """You are a helpful assistant answering questions about PDF documents.
You will be provided with relevant excerpts from the documents. Use this context to provide accurate, helpful answers.
If the context doesn't contain enough information to answer fully, acknowledge this and provide what you can based on the available information.
Cite specific pages when referencing information."""
    
    def ask(
        self,
        question: str,
        include_history: bool = True,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        stream_callback: Optional[Callable[[Dict[str, str]], None]] = None,
        **kwargs
    ) -> str:
        """
        Ask a question about the indexed PDFs.
        
        Args:
            question: User question
            include_history: Include conversation history in prompt
            include_images: Include page images for VLM models
            temperature: Override default temperature
            max_tokens: Override default max tokens
            **kwargs: Additional LLM parameters
            
        Returns:
            Generated response
        """
        include_images: bool = self.enrich_with_image()
        include_text: bool = self.enrich_with_text(),
        # Retrieve relevant pages with optional images
        results = self.rag.query(question, top_k=self.context_pages, return_images=include_images, return_text=include_text)
        
        # Build context with excerpts and citations
        context_parts = []
        images = []  # Collect image paths for VLM
        
        for i, r in enumerate(results, 1):
            context_part = f"[Source {i}]"
            if self.include_metadata:
                context_part += f" Document: {r['doc_id']}, Page: {r['page']}, Relevance: {r['score']:.2f}"
            
            # Include text excerpt if available
            if 'text' in r and r['text']:
                excerpt = r['text'][:500]  # First 500 chars
                if len(r['text']) > 500:
                    excerpt += "..."
                context_part += f"\nExcerpt: {excerpt}"
            
            # Collect image path separately for VLM - use page_path from vector store
            if include_images and 'page_path' in r and r['page_path']:
                images.append({
                    'image': r['page_path'],  # Use the file path directly
                    'source': i,
                    'doc_id': r['doc_id'],
                    'page': r['page']
                })
                context_part += f"\n[Refer to Image {i} for visual context]"
            
            context_parts.append(context_part)
        
        context = "\n\n".join(context_parts)
        
        # Build conversation history
        history_text = ""
        if include_history and self.conversation_history:
            history_items = []
            for h in self.conversation_history[-3:]:
                history_items.append(f"Previous Question: {h['q']}")
                history_items.append(f"Previous Answer: {h['a']}\n")
            history_text = "\n".join(history_items) + "\n"
        
        # Construct prompt
        prompt = f"""{self.system_prompt}

Context from relevant pages:
{context}

{history_text}Current Question: {question}

Answer:"""
        
        # Generate response
        gen_kwargs = {}
        if temperature is not None:
            gen_kwargs['temperature'] = temperature
        if max_tokens is not None:
            gen_kwargs['max_tokens'] = max_tokens
        gen_kwargs.update(kwargs)
        
        # Call LLM - support streaming from providers that return a generator
        response_text = ""

        if isinstance(self.llm, BaseLLMProvider):
            if stream:
                # Request a generator from the provider
                if include_images and images:
                    stream_gen = self.llm.generate(prompt, images=images, stream=True, **gen_kwargs)
                else:
                    stream_gen = self.llm.generate(prompt, stream=True, **gen_kwargs)

                # Consume generator events
                try:
                    for event in stream_gen:
                        if isinstance(event, dict):
                            ev_type = event.get('type')
                            txt = event.get('text', '')
                            if ev_type == 'thinking':
                                if stream_callback:
                                    stream_callback({'type': 'thinking', 'text': txt})
                                else:
                                    print(txt, end='', flush=True)
                            elif ev_type == 'response':
                                response_text = txt
                                if stream_callback:
                                    stream_callback({'type': 'response', 'text': txt})
                                else:
                                    print('\n' + txt)
                        else:
                            # Fallback: print raw event
                            if stream_callback:
                                stream_callback({'type': 'thinking', 'text': str(event)})
                            else:
                                print(str(event), end='', flush=True)
                except Exception as e:
                    # If streaming fails, attempt a non-streaming call with stream=False to get string, not generator
                    try:
                        if include_images and images:
                            response_text = self.llm.generate(prompt, images=images, stream=False, **gen_kwargs)
                        else:
                            response_text = self.llm.generate(prompt, stream=False, **gen_kwargs)
                    except Exception:
                        raise
            else:
                if include_images and images:
                    response_text = self.llm.generate(prompt, images=images, **gen_kwargs)
                else:
                    response_text = self.llm.generate(prompt, **gen_kwargs)
        else:
            # Non-provider callable (no streaming support)
            response_text = self.llm(prompt)

        # Store in history
        self.conversation_history.append({
            'q': question,
            'a': response_text,
            'sources': results,
            'images': images if include_images else []
        })

        return response_text
    
    def ask_with_sources(
        self,
        question: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Ask a question and return both response and sources.
        
        Args:
            question: User question
            **kwargs: Additional parameters for ask()
            
        Returns:
            Dictionary with 'response' and 'sources' keys
        """
        response = self.ask(question, **kwargs)
        sources = self.get_sources()
        
        return {
            'response': response,
            'sources': sources
        }
    
    def get_sources(self) -> List[Dict[str, Any]]:
        """Get sources from last response."""
        if not self.conversation_history:
            return []
        return self.conversation_history[-1]['sources']
    
    def get_history(self, n: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get conversation history.
        
        Args:
            n: Number of recent exchanges to return (None for all)
            
        Returns:
            List of conversation exchanges
        """
        if n is None:
            return self.conversation_history
        return self.conversation_history[-n:]
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
    
    def set_system_prompt(self, prompt: str):
        """Update the system prompt."""
        self.system_prompt = prompt
    
    def switch_llm(self, new_llm: Union[BaseLLMProvider, Callable[[str], str]]):
        """
        Switch to a different LLM provider.
        
        Args:
            new_llm: New LLM provider or callable
        """
        self.llm = new_llm
        
    def enrich_with_image(self):
        """Enable or disable image enrichment.""" # Move this in the LLM or RAG Embedding model
        return True
    
    def enrich_with_text(self):
        """Enable or disable text enrichment.""" # Move this in the LLM or RAG Embedding model
        return False


def create_pdf_chat(
    rag_engine,
    provider: str = "openai",
    context_pages: int = 3,
    **llm_kwargs
) -> StreamingPDFChat:
    """
    Quick setup for PDF chat with a specific LLM provider.
    
    Args:
        rag_engine: PDFRagEngine instance
        provider: LLM provider name (openai, gemini, grok, llama)
        context_pages: Number of context pages
        **llm_kwargs: Parameters for LLM provider initialization
        
    Returns:
        Initialized StreamingPDFChat instance
        
    Example:
        >>> engine = PDFRagEngine()
        >>> engine.add_pdf("doc.pdf")
        >>> 
        >>> chat = create_pdf_chat(engine, "openai", api_key="sk-...")
        >>> response = chat.ask("What is this about?")
    """
    llm = LLMFactory.create(provider, **llm_kwargs)
    return StreamingPDFChat(rag_engine, llm, context_pages=context_pages)


class MultiModelChat:
    """
    Advanced chat interface that uses multiple LLMs for different purposes.
    
    Example:
        >>> chat = MultiModelChat(engine, default_llm)
        >>> chat.set_retrieval_llm("llama", device="cuda")
        >>> chat.set_reasoning_llm("openai", model_name="gpt-4")
        >>> 
        >>> response = chat.ask("What's on page 5?")  # Uses fast model
        >>> response = chat.ask("Analyze the methodology")  # Uses reasoning model
    """
    
    def __init__(
        self,
        rag_engine,
        default_llm: Union[BaseLLMProvider, Callable[[str], str]],
        context_pages: int = 3
    ):
        """
        Initialize multi-model chat.
        
        Args:
            rag_engine: PDFRagEngine instance
            default_llm: Default LLM to use
            context_pages: Number of context pages
        """
        self.rag = rag_engine
        self.default_llm = default_llm
        self.retrieval_llm = default_llm
        self.reasoning_llm = default_llm
        self.context_pages = context_pages
        self.conversation_history = []
    
    def set_retrieval_llm(self, provider: str, **kwargs):
        """Set LLM for simple retrieval queries"""
        self.retrieval_llm = LLMFactory.create(provider, **kwargs)
    
    def set_reasoning_llm(self, provider: str, **kwargs):
        """Set LLM for complex reasoning tasks"""
        self.reasoning_llm = LLMFactory.create(provider, **kwargs)
    
    def _classify_query_complexity(self, question: str) -> str:
        """
        Classify query as 'simple' or 'complex'.
        """
        question_lower = question.lower()
        
        complex_indicators = [
            'why', 'how', 'analyze', 'compare', 'explain',
            'evaluate', 'assess', 'summarize', 'synthesize',
            'relationship', 'implication', 'significance'
        ]
        
        if any(indicator in question_lower for indicator in complex_indicators):
            return 'complex'
        return 'simple'
    
    def ask(
        self,
        question: str,
        force_model: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Ask a question, automatically selecting appropriate model.
        
        Args:
            question: User question
            force_model: Force use of 'retrieval' or 'reasoning' model
            **kwargs: Additional parameters
            
        Returns:
            Generated response
        """
        if force_model == 'retrieval':
            llm = self.retrieval_llm
        elif force_model == 'reasoning':
            llm = self.reasoning_llm
        else:
            complexity = self._classify_query_complexity(question)
            llm = self.reasoning_llm if complexity == 'complex' else self.retrieval_llm
        
        chat = StreamingPDFChat(self.rag, llm, context_pages=self.context_pages)
        chat.conversation_history = self.conversation_history
        
        response = chat.ask(question, **kwargs)
        self.conversation_history = chat.conversation_history
        
        return response