"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MessageRequest(BaseModel):
    """Schema for chat message request."""
    
    message: str = Field(..., min_length=1, max_length=10000, description="User message")
    session_id: Optional[str] = Field(None, max_length=255, description="Conversation session ID")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "message": "What is attention mechanism?",
                "session_id": "optional-session-id"
            }
        }


class MessageResponse(BaseModel):
    """Schema for chat message response."""
    
    response: str = Field(..., description="Assistant response")
    session_id: str = Field(..., description="Conversation session ID")
    sources: Optional[List[str]] = Field(None, description="Source documents used")


class FeedbackRequest(BaseModel):
    """Schema for feedback submission."""
    
    session_id: str = Field(..., max_length=255, description="Conversation session ID")
    message_id: Optional[int] = Field(None, ge=1, description="Message ID to provide feedback on")
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating from 1-5")
    comment: Optional[str] = Field(None, max_length=1000, description="Feedback comment")
    is_relevant: Optional[str] = Field(None, pattern="^(yes|no|partial)$", description="Relevance: yes, no, or partial")


class ConversationHistory(BaseModel):
    """Schema for conversation history."""
    
    session_id: str
    messages: List[dict]
    created_at: datetime
    updated_at: Optional[datetime] = None
    total_messages: int = Field(..., description="Total number of messages")
    page: Optional[int] = Field(None, description="Current page number")
    page_size: Optional[int] = Field(None, description="Messages per page")
    
    class Config:
        """Pydantic config."""
        from_attributes = True

