"""Pytest configuration and fixtures."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.models import Conversation, Message, Feedback
from app.services.vector_store import FAISSVectorStore
from app.services.llm_service import LLAMAService
from app.services.conversation_service import ConversationService


# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_chat_system.db"


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def conversation_service(db_session):
    """Create a conversation service instance."""
    return ConversationService(db_session)


@pytest.fixture
def mock_vector_store(monkeypatch):
    """Create a mock vector store."""
    class MockVectorStore:
        def __init__(self):
            self.vectorstore = None
        
        def load_or_create(self, pdf_path=None):
            pass
        
        def search(self, query, k=4):
            return ["Mock document 1", "Mock document 2"]
        
        def get_vectorstore(self):
            return self.vectorstore
    
    return MockVectorStore()


@pytest.fixture
def mock_llm_service(monkeypatch):
    """Create a mock LLM service."""
    class MockLLMService:
        def generate_response(self, query, context=None):
            return f"Mock response to: {query}"
        
        def generate_with_retrieval(self, query):
            return {
                "answer": f"Mock response to: {query}",
                "sources": ["Source 1", "Source 2"]
            }
    
    return MockLLMService()

