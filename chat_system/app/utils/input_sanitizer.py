"""Input sanitization."""

import re
from typing import Optional


def sanitize_text(text: str, max_length: int = 10000) -> str:
    """Clean user input."""
    if not text:
        return ""
    
    text = text.replace('\x00', '')
    text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
    
    if len(text) > max_length:
        text = text[:max_length]
    
    return text.strip()


def validate_message_content(message: str) -> tuple[bool, Optional[str]]:
    """Check if message is valid."""
    if not message or not message.strip():
        return False, "Message cannot be empty"
    
    if len(message) > 10000:
        return False, "Message too long"
    
    # Basic XSS check
    if re.search(r'<script|javascript:', message, re.IGNORECASE):
        return False, "Invalid content detected"
    
    return True, None


def sanitize_session_id(session_id: str) -> str:
    """Clean session ID."""
    return re.sub(r'[^a-zA-Z0-9\-_]', '', session_id)[:255]

