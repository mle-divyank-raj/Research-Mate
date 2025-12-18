"""
colpali_rag/exceptions.py
Custom exceptions for ColPali PDF RAG
"""


class PDFRagError(Exception):
    """Base exception for ColPali PDF RAG"""
    pass


class ModelLoadError(PDFRagError):
    """Exception raised when model fails to load"""
    pass


class IndexingError(PDFRagError):
    """Exception raised when PDF indexing fails"""
    pass


class QueryError(PDFRagError):
    """Exception raised when query fails"""
    pass