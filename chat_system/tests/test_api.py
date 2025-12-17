"""Unit tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from tests.conftest import db_session


# Override database dependency
app.dependency_overrides[get_db] = lambda: db_session


@pytest.fixture
def client(db_session):
    """Create test client."""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat_endpoint_without_session_id(client, monkeypatch):
    """Test chat endpoint without session ID."""
    # Mock LLM service
    mock_result = {
        "answer": "Mock response",
        "sources": ["Source 1"]
    }
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    monkeypatch.setattr("app.main.get_llm_service", lambda: mock_llm)
    
    response = client.post(
        "/chat",
        json={"message": "Hello, how are you?"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert data["response"] == "Mock response"


def test_chat_endpoint_with_session_id(client, monkeypatch):
    """Test chat endpoint with existing session ID."""
    mock_result = {
        "answer": "Mock response",
        "sources": []
    }
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    monkeypatch.setattr("app.main.get_llm_service", lambda: mock_llm)
    
    response = client.post(
        "/chat",
        json={
            "message": "Hello",
            "session_id": "test-session-123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "test-session-123"


def test_feedback_endpoint(client):
    """Test feedback submission endpoint."""
    # First create a conversation
    mock_result = {"answer": "Test", "sources": []}
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    import app.main
    app.main.get_llm_service = lambda: mock_llm
    
    # Create a chat to get a session
    chat_response = client.post(
        "/chat",
        json={"message": "Test message"}
    )
    session_id = chat_response.json()["session_id"]
    
    # Submit feedback
    response = client.post(
        "/feedback",
        json={
            "session_id": session_id,
            "rating": 5,
            "comment": "Great response!",
            "is_relevant": "yes"
        }
    )
    
    assert response.status_code == 200
    assert "message" in response.json()


def test_get_conversation_history(client, monkeypatch):
    """Test getting conversation history."""
    mock_result = {"answer": "Test", "sources": []}
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    monkeypatch.setattr("app.main.get_llm_service", lambda: mock_llm)
    
    # Create a conversation
    chat_response = client.post(
        "/chat",
        json={"message": "Hello"}
    )
    session_id = chat_response.json()["session_id"]
    
    # Get history
    response = client.get(f"/conversation/{session_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id
    assert len(data["messages"]) == 2  # User message + assistant response


def test_get_nonexistent_conversation(client):
    """Test getting non-existent conversation."""
    response = client.get("/conversation/nonexistent-session")
    
    assert response.status_code == 404

