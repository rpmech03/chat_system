"""Service for managing conversations and messages."""

from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models import Conversation, Message, Feedback
import uuid


class IConversationService(ABC):
    """Interface for conversation service operations."""
    
    @abstractmethod
    def create_conversation(self, session_id: Optional[str] = None) -> Conversation:
        """Create a new conversation."""
        pass
    
    @abstractmethod
    def get_conversation(self, session_id: str) -> Optional[Conversation]:
        """Get conversation by session ID."""
        pass
    
    @abstractmethod
    def add_message(self, session_id: str, role: str, content: str) -> Message:
        """Add a message to a conversation."""
        pass
    
    @abstractmethod
    def get_messages(self, session_id: str) -> List[Message]:
        """Get all messages for a conversation."""
        pass
    
    @abstractmethod
    def add_feedback(self, session_id: str, message_id: Optional[int], 
                    rating: Optional[int], comment: Optional[str], 
                    is_relevant: Optional[str]) -> Feedback:
        """Add feedback to a conversation."""
        pass


class ConversationService(IConversationService):
    """Conversation service implementation."""
    
    def __init__(self, db: Session):
        """
        Initialize conversation service.
        
        Args:
            db: Database session
        """
        self.db = db
    
    def create_conversation(self, session_id: Optional[str] = None) -> Conversation:
        """
        Create a new conversation.
        
        Args:
            session_id: Optional session ID, generates new one if not provided
            
        Returns:
            Created conversation
        """
        if not session_id:
            session_id = str(uuid.uuid4())
        
        conversation = Conversation(session_id=session_id)
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation
    
    def get_conversation(self, session_id: str) -> Optional[Conversation]:
        """
        Get conversation by session ID.
        
        Args:
            session_id: Session ID
            
        Returns:
            Conversation or None if not found
        """
        return self.db.query(Conversation).filter(
            Conversation.session_id == session_id
        ).first()
    
    def add_message(self, session_id: str, role: str, content: str) -> Message:
        """
        Add a message to a conversation.
        
        Args:
            session_id: Session ID
            role: Message role ('user' or 'assistant')
            content: Message content
            
        Returns:
            Created message
        """
        conversation = self.get_conversation(session_id)
        if not conversation:
            conversation = self.create_conversation(session_id)
        
        message = Message(
            conversation_id=conversation.id,
            role=role,
            content=content
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
    
    def get_messages(self, session_id: str) -> List[Message]:
        """
        Get all messages for a conversation.
        
        Args:
            session_id: Session ID
            
        Returns:
            List of messages
        """
        conversation = self.get_conversation(session_id)
        if not conversation:
            return []
        
        return self.db.query(Message).filter(
            Message.conversation_id == conversation.id
        ).order_by(Message.created_at).all()
    
    def add_feedback(self, session_id: str, message_id: Optional[int],
                    rating: Optional[int], comment: Optional[str],
                    is_relevant: Optional[str]) -> Feedback:
        """
        Add feedback to a conversation.
        
        Args:
            session_id: Session ID
            message_id: Optional message ID
            rating: Rating from 1-5
            comment: Feedback comment
            is_relevant: Relevance indicator
            
        Returns:
            Created feedback
        """
        conversation = self.get_conversation(session_id)
        if not conversation:
            raise ValueError(f"Conversation with session_id {session_id} not found")
        
        feedback = Feedback(
            conversation_id=conversation.id,
            message_id=message_id,
            rating=rating,
            comment=comment,
            is_relevant=is_relevant
        )
        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback

