"""Error handling utilities."""

from fastapi import HTTPException


def handle_llm_error(error: Exception) -> HTTPException:
    """Handle LLM errors."""
    error_msg = str(error).lower()
    
    if "connection" in error_msg or "timeout" in error_msg:
        return HTTPException(
            status_code=503,
            detail="LLM service unavailable. Please try again."
        )
    elif "rate limit" in error_msg:
        return HTTPException(
            status_code=429,
            detail="Too many requests. Please wait."
        )
    else:
        return HTTPException(
            status_code=500,
            detail=f"Error generating response: {str(error)}"
        )


def handle_vector_store_error(error: Exception) -> HTTPException:
    """Handle vector store errors."""
    return HTTPException(
        status_code=500,
        detail=f"Vector store error: {str(error)}"
    )


def handle_database_error(error: Exception) -> HTTPException:
    """Handle database errors."""
    return HTTPException(
        status_code=500,
        detail=f"Database error: {str(error)}"
    )


def handle_validation_error(error: Exception) -> HTTPException:
    """Handle validation errors."""
    return HTTPException(
        status_code=422,
        detail=f"Invalid input: {str(error)}"
    )

