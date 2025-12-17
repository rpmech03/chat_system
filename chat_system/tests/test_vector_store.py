"""Unit tests for vector store service."""

import pytest
import os
import tempfile
from pathlib import Path
from app.services.vector_store import FAISSVectorStore
from app.config import settings


def test_vector_store_initialization():
    """Test vector store initialization."""
    vector_store = FAISSVectorStore()
    
    assert vector_store.embeddings is not None
    assert vector_store.vectorstore is None  # Not loaded yet


def test_vector_store_search_without_initialization():
    """Test that search raises error if vector store not initialized."""
    vector_store = FAISSVectorStore()
    
    with pytest.raises(ValueError, match="Vector store not initialized"):
        vector_store.search("test query")


@pytest.mark.skipif(
    not os.path.exists(settings.pdf_data_path) if settings.pdf_data_path else True,
    reason="PDF file not available for testing"
)
def test_vector_store_create_from_pdf():
    """Test creating vector store from PDF."""
    if not settings.pdf_data_path or not os.path.exists(settings.pdf_data_path):
        pytest.skip("PDF file not available")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        vector_store = FAISSVectorStore()
        vector_store.vector_store_path = os.path.join(tmpdir, "test_index")
        
        vector_store.load_or_create(settings.pdf_data_path)
        
        assert vector_store.vectorstore is not None
        
        # Test search
        results = vector_store.search("test query", k=2)
        assert len(results) > 0
        assert isinstance(results[0], str)


def test_vector_store_get_vectorstore():
    """Test getting vector store object."""
    vector_store = FAISSVectorStore()
    
    # Should return None if not initialized
    assert vector_store.get_vectorstore() is None

