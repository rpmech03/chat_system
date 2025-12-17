"""Unit tests for conversation service."""

import pytest
from app.services.conversation_service import ConversationService
from app.models import Conversation, Message, Feedback


def test_create_conversation(conversation_service):
    """Test creating a new conversation."""
    conversation = conversation_service.create_conversation()
    
    assert conversation is not None
    assert conversation.session_id is not None
    assert conversation.id is not None


def test_create_conversation_with_session_id(conversation_service):
    """Test creating conversation with specific session ID."""
    session_id = "test-session-123"
    conversation = conversation_service.create_conversation(session_id)
    
    assert conversation.session_id == session_id


def test_get_conversation(conversation_service):
    """Test retrieving a conversation."""
    conversation = conversation_service.create_conversation("test-session-123")
    retrieved = conversation_service.get_conversation("test-session-123")
    
    assert retrieved is not None
    assert retrieved.session_id == "test-session-123"
    assert retrieved.id == conversation.id


def test_get_nonexistent_conversation(conversation_service):
    """Test retrieving non-existent conversation."""
    retrieved = conversation_service.get_conversation("nonexistent")
    
    assert retrieved is None


def test_add_message(conversation_service):
    """Test adding a message to conversation."""
    conversation = conversation_service.create_conversation("test-session-123")
    message = conversation_service.add_message(
        "test-session-123",
        "user",
        "Hello, world!"
    )
    
    assert message is not None
    assert message.role == "user"
    assert message.content == "Hello, world!"
    assert message.conversation_id == conversation.id


def test_add_message_creates_conversation(conversation_service):
    """Test that adding message creates conversation if it doesn't exist."""
    message = conversation_service.add_message(
        "new-session-123",
        "user",
        "Hello!"
    )
    
    assert message is not None
    conversation = conversation_service.get_conversation("new-session-123")
    assert conversation is not None


def test_get_messages(conversation_service):
    """Test retrieving messages from conversation."""
    conversation_service.create_conversation("test-session-123")
    conversation_service.add_message("test-session-123", "user", "Message 1")
    conversation_service.add_message("test-session-123", "assistant", "Response 1")
    conversation_service.add_message("test-session-123", "user", "Message 2")
    
    messages = conversation_service.get_messages("test-session-123")
    
    assert len(messages) == 3
    assert messages[0].content == "Message 1"
    assert messages[1].content == "Response 1"
    assert messages[2].content == "Message 2"


def test_get_messages_empty_conversation(conversation_service):
    """Test retrieving messages from empty conversation."""
    conversation_service.create_conversation("test-session-123")
    messages = conversation_service.get_messages("test-session-123")
    
    assert len(messages) == 0


def test_add_feedback(conversation_service):
    """Test adding feedback to conversation."""
    conversation = conversation_service.create_conversation("test-session-123")
    message = conversation_service.add_message(
        "test-session-123",
        "assistant",
        "Test response"
    )
    
    feedback = conversation_service.add_feedback(
        "test-session-123",
        message.id,
        rating=5,
        comment="Great!",
        is_relevant="yes"
    )
    
    assert feedback is not None
    assert feedback.rating == 5
    assert feedback.comment == "Great!"
    assert feedback.is_relevant == "yes"


def test_add_feedback_nonexistent_conversation(conversation_service):
    """Test adding feedback to non-existent conversation raises error."""
    with pytest.raises(ValueError):
        conversation_service.add_feedback(
            "nonexistent",
            None,
            rating=5
        )

