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
        **kwargs
    ) -> str:
        """
        Ask a question about the indexed PDFs.
        
        Args:
            question: User question
            include_history: Include conversation history in prompt
            temperature: Override default temperature
            max_tokens: Override default max tokens
            **kwargs: Additional LLM parameters
            
        Returns:
            Generated response
        """
        # Retrieve relevant pages
        results = self.rag.query(question, top_k=self.context_pages)
        
        # Build context with excerpts and citations
        context_parts = []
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
        
        # Call LLM (handles both providers and functions)
        if isinstance(self.llm, BaseLLMProvider):
            response = self.llm.generate(prompt, **gen_kwargs)
        else:
            response = self.llm(prompt)
        
        # Store in history
        self.conversation_history.append({
            'q': question,
            'a': response,
            'sources': results
        })
        
        return response
    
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