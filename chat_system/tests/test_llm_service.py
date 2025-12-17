"""Unit tests for LLM service."""

import pytest
from unittest.mock import Mock, patch
from app.services.llm_service import LLAMAService
from app.services.vector_store import FAISSVectorStore


@pytest.fixture
def mock_vector_store():
    """Create a mock vector store for testing."""
    mock_vs = Mock(spec=FAISSVectorStore)
    mock_vs.get_vectorstore.return_value = None
    return mock_vs


@patch('app.services.llm_service.Ollama')
def test_llm_service_initialization(mock_ollama, mock_vector_store):
    """Test LLM service initialization."""
    service = LLAMAService(mock_vector_store)
    
    assert service.vector_store == mock_vector_store
    assert service.llm is not None


@patch('app.services.llm_service.Ollama')
def test_generate_response_without_context(mock_ollama, mock_vector_store):
    """Test generating response without context."""
    mock_llm = Mock()
    mock_llm.return_value = "Test response"
    mock_ollama.return_value = mock_llm
    
    service = LLAMAService(mock_vector_store)
    service.llm = mock_llm
    
    response = service.generate_response("test query")
    
    assert response == "Test response"
    mock_llm.assert_called_once()


@patch('app.services.llm_service.Ollama')
def test_generate_response_with_context(mock_ollama, mock_vector_store):
    """Test generating response with context."""
    mock_llm = Mock()
    mock_llm.return_value = "Contextual response"
    mock_ollama.return_value = mock_llm
    
    service = LLAMAService(mock_vector_store)
    service.llm = mock_llm
    
    context = ["Context document 1", "Context document 2"]
    response = service.generate_response("test query", context=context)
    
    assert response == "Contextual response"
    mock_llm.assert_called_once()


@patch('app.services.llm_service.Ollama')
@patch('app.services.llm_service.RetrievalQA')
def test_generate_with_retrieval(mock_retrieval_qa, mock_ollama, mock_vector_store):
    """Test generating response with retrieval."""
    mock_chain = Mock()
    mock_chain.return_value = {
        "result": "Retrieved response",
        "source_documents": [Mock(page_content="Doc 1"), Mock(page_content="Doc 2")]
    }
    mock_retrieval_qa.from_chain_type.return_value = mock_chain
    
    mock_vectorstore = Mock()
    mock_vectorstore.as_retriever.return_value = Mock()
    mock_vector_store.get_vectorstore.return_value = mock_vectorstore
    
    service = LLAMAService(mock_vector_store)
    service.qa_chain = mock_chain
    
    result = service.generate_with_retrieval("test query")
    
    assert result["answer"] == "Retrieved response"
    assert len(result["sources"]) == 2


@patch('app.services.llm_service.Ollama')
def test_generate_with_retrieval_fallback(mock_ollama, mock_vector_store):
    """Test that generate_with_retrieval falls back if qa_chain is None."""
    mock_llm = Mock()
    mock_llm.return_value = "Fallback response"
    mock_ollama.return_value = mock_llm
    
    service = LLAMAService(mock_vector_store)
    service.llm = mock_llm
    service.qa_chain = None
    
    result = service.generate_with_retrieval("test query")
    
    assert result["answer"] == "Fallback response"
    assert result["sources"] == []

