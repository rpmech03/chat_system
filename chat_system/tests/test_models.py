"""Unit tests for database models."""

import pytest
from datetime import datetime
from app.models import Conversation, Message, Feedback


def test_conversation_model(db_session):
    """Test Conversation model creation."""
    conversation = Conversation(session_id="test-session-123")
    db_session.add(conversation)
    db_session.commit()
    
    assert conversation.id is not None
    assert conversation.session_id == "test-session-123"
    assert conversation.created_at is not None


def test_message_model(db_session):
    """Test Message model creation."""
    conversation = Conversation(session_id="test-session-123")
    db_session.add(conversation)
    db_session.commit()
    
    message = Message(
        conversation_id=conversation.id,
        role="user",
        content="Test message"
    )
    db_session.add(message)
    db_session.commit()
    
    assert message.id is not None
    assert message.role == "user"
    assert message.content == "Test message"
    assert message.conversation_id == conversation.id


def test_feedback_model(db_session):
    """Test Feedback model creation."""
    conversation = Conversation(session_id="test-session-123")
    db_session.add(conversation)
    db_session.commit()
    
    message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content="Test response"
    )
    db_session.add(message)
    db_session.commit()
    
    feedback = Feedback(
        conversation_id=conversation.id,
        message_id=message.id,
        rating=5,
        comment="Great response!",
        is_relevant="yes"
    )
    db_session.add(feedback)
    db_session.commit()
    
    assert feedback.id is not None
    assert feedback.rating == 5
    assert feedback.comment == "Great response!"
    assert feedback.is_relevant == "yes"


def test_conversation_relationships(db_session):
    """Test Conversation model relationships."""
    conversation = Conversation(session_id="test-session-123")
    db_session.add(conversation)
    db_session.commit()
    
    message1 = Message(
        conversation_id=conversation.id,
        role="user",
        content="Message 1"
    )
    message2 = Message(
        conversation_id=conversation.id,
        role="assistant",
        content="Response 1"
    )
    db_session.add_all([message1, message2])
    db_session.commit()
    
    feedback = Feedback(
        conversation_id=conversation.id,
        message_id=message2.id,
        rating=4
    )
    db_session.add(feedback)
    db_session.commit()
    
    # Test relationships
    assert len(conversation.messages) == 2
    assert len(conversation.feedbacks) == 1
    assert message1.conversation == conversation
    assert feedback.conversation == conversation

