"""Integration tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db, engine, Base
from tests.conftest import db_session


# Override database dependency
app.dependency_overrides[get_db] = lambda: db_session


@pytest.fixture
def client(db_session):
    """Create test client."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Setup database before each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_full_chat_flow(client, monkeypatch):
    """Integration test: Complete chat flow from question to response."""
    # Mock LLM service
    mock_result = {
        "answer": "Attention mechanism is a key component in transformers.",
        "sources": ["Document excerpt about attention..."]
    }
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    monkeypatch.setattr("app.main.get_llm_service", lambda: mock_llm)
    
    # Step 1: Send chat message
    response = client.post(
        "/chat",
        json={"message": "What is attention mechanism?"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert "sources" in data
    session_id = data["session_id"]
    
    # Step 2: Get conversation history
    history_response = client.get(f"/conversation/{session_id}")
    assert history_response.status_code == 200
    history = history_response.json()
    assert len(history["messages"]) == 2  # User + Assistant
    
    # Step 3: Submit feedback
    feedback_response = client.post(
        "/feedback",
        json={
            "session_id": session_id,
            "rating": 5,
            "comment": "Great answer!",
            "is_relevant": "yes"
        }
    )
    assert feedback_response.status_code == 200


def test_multi_turn_conversation(client, monkeypatch):
    """Integration test: Multiple conversation turns."""
    mock_result = {
        "answer": "Test response",
        "sources": []
    }
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    monkeypatch.setattr("app.main.get_llm_service", lambda: mock_llm)
    
    # First message
    response1 = client.post(
        "/chat",
        json={"message": "Hello"}
    )
    session_id = response1.json()["session_id"]
    
    # Second message (same session)
    response2 = client.post(
        "/chat",
        json={
            "message": "Tell me more",
            "session_id": session_id
        }
    )
    
    assert response2.status_code == 200
    assert response2.json()["session_id"] == session_id
    
    # Verify history has 4 messages (2 user + 2 assistant)
    history = client.get(f"/conversation/{session_id}").json()
    assert len(history["messages"]) == 4


def test_error_handling_invalid_input(client):
    """Integration test: Error handling for invalid inputs."""
    # Empty message
    response = client.post(
        "/chat",
        json={"message": ""}
    )
    assert response.status_code == 422  # Validation error
    
    # Missing message field
    response = client.post(
        "/chat",
        json={}
    )
    assert response.status_code == 422


def test_error_handling_service_failure(client, monkeypatch):
    """Integration test: Error handling when LLM service fails."""
    def mock_failing_service():
        raise Exception("LLM service unavailable")
    
    from app.main import get_llm_service
    monkeypatch.setattr("app.main.get_llm_service", mock_failing_service)
    
    response = client.post(
        "/chat",
        json={"message": "Test"}
    )
    
    assert response.status_code == 500
    assert "error" in response.json()["detail"].lower()


def test_conversation_persistence(client, monkeypatch):
    """Integration test: Verify conversation persists across requests."""
    mock_result = {"answer": "Response", "sources": []}
    
    def mock_generate_with_retrieval(query):
        return mock_result
    
    from app.main import get_llm_service
    mock_llm = type('MockLLM', (), {
        'generate_with_retrieval': mock_generate_with_retrieval
    })()
    
    monkeypatch.setattr("app.main.get_llm_service", lambda: mock_llm)
    
    # Create conversation
    response = client.post(
        "/chat",
        json={"message": "Test message"}
    )
    session_id = response.json()["session_id"]
    
    # Get history (new request, should persist)
    history = client.get(f"/conversation/{session_id}").json()
    assert history["session_id"] == session_id
    assert len(history["messages"]) > 0

