# ============================================================================
# colpali_rag/utils.py
# Utility functions for ColPali PDF RAG
# ============================================================================

import torch
from typing import Optional
from pathlib import Path


def get_device(device: Optional[str] = None) -> str:
    """
    Determine the best device to use.
    
    Args:
        device: Requested device or None for auto
        
    Returns:
        Device string ('cuda' or 'cpu')
    """
    if device is not None:
        return device
    
    if torch.cuda.is_available():
        return 'cuda'
    elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        return 'mps'
    else:
        return 'cpu'


def validate_pdf_path(pdf_path: Path) -> None:
    """
    Validate PDF file exists and is readable.
    
    Args:
        pdf_path: Path to PDF file
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is not a PDF
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    
    if pdf_path.suffix.lower() != '.pdf':
        raise ValueError(f"File is not a PDF: {pdf_path}")
    
    if not pdf_path.is_file():
        raise ValueError(f"Path is not a file: {pdf_path}")


def format_score(score: float) -> str:
    """Format similarity score for display"""
    return f"{score:.4f}"


def estimate_memory_usage(n_pages: int, embedding_dim: int = 128, n_tokens: int = 1024) -> float:
    """
    Estimate memory usage in MB for indexed pages.
    
    Args:
        n_pages: Number of pages
        embedding_dim: Embedding dimension
        n_tokens: Number of tokens per page
        
    Returns:
        Estimated memory in MB
    """
    bytes_per_page = n_tokens * embedding_dim * 2
    total_bytes = n_pages * bytes_per_page
    return total_bytes / (1024 * 1024)