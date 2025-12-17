"""FastAPI application main file."""

from fastapi import FastAPI, Depends, HTTPException, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import get_db, engine, Base
from app.models import Conversation, Message, Feedback
from app.schemas import (
    MessageRequest, MessageResponse, FeedbackRequest, ConversationHistory
)
from app.services.vector_store import FAISSVectorStore
from app.services.llm_service import LLAMAService
from app.services.conversation_service import ConversationService
from app.config import settings
from app.utils.error_handler import handle_llm_error, handle_validation_error
from app.utils.input_sanitizer import sanitize_text, validate_message_content, sanitize_session_id
from app.middleware.rate_limit import rate_limit_middleware
from app.utils.cache import response_cache
import os

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Chat System API using LangChain, LLAMA, and Vector DB"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting middleware
app.middleware("http")(rate_limit_middleware)

# Initialize services (singleton pattern)
vector_store = None
llm_service = None


def get_vector_store() -> FAISSVectorStore:
    """Get or initialize vector store."""
    global vector_store
    if vector_store is None:
        vector_store = FAISSVectorStore()
        # Try to load or create vector store
        pdf_path = settings.pdf_data_path
        if pdf_path and os.path.exists(pdf_path):
            vector_store.load_or_create(pdf_path)
        else:
            vector_store.load_or_create()
    return vector_store


def get_llm_service() -> LLAMAService:
    """Get or initialize LLM service."""
    global llm_service
    if llm_service is None:
        vs = get_vector_store()
        llm_service = LLAMAService(vs)
    return llm_service


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    try:
        vs = get_vector_store()
        if vs.vectorstore is None:
            print("Warning: Vector store not initialized. Use /initialize endpoint or set PDF_DATA_PATH.")
        llm = get_llm_service()
        print("Services initialized successfully.")
    except Exception as e:
        print(f"Warning: Could not initialize services on startup: {e}")
        print("Services will be initialized on first request.")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    # Cleanup cache
    from app.utils.cache import response_cache
    response_cache.cleanup_expired()
    print("Application shutdown complete.")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Chat System API",
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest, db: Session = Depends(get_db)):
    """Chat endpoint."""
    # Validate input
    is_valid, error_msg = validate_message_content(request.message)
    if not is_valid:
        raise handle_validation_error(ValueError(error_msg))
    
    # Clean input
    sanitized_message = sanitize_text(request.message)
    session_id = sanitize_session_id(request.session_id) if request.session_id else None
    
    # Get services
    llm = get_llm_service()
    conv_service = ConversationService(db)
    
    # Get or create conversation
    if session_id:
        conversation = conv_service.get_conversation(session_id)
        if not conversation:
            conversation = conv_service.create_conversation(session_id)
    else:
        conversation = conv_service.create_conversation()
        session_id = conversation.session_id
    
    # Save user message
    conv_service.add_message(session_id, "user", sanitized_message)
    
    # Check cache
    cached = response_cache.get(sanitized_message, session_id)
    if cached:
        return MessageResponse(
            response=cached["answer"],
            session_id=session_id,
            sources=cached.get("sources", [])
        )
    
    # Generate response
    try:
        result = llm.generate_with_retrieval(sanitized_message)
        response_cache.set(sanitized_message, result, session_id)
    except Exception as e:
        raise handle_llm_error(e)
    
    # Save response
    conv_service.add_message(session_id, "assistant", result["answer"])
    
    return MessageResponse(
        response=result["answer"],
        session_id=session_id,
        sources=result.get("sources", [])
    )


@app.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest, db: Session = Depends(get_db)):
    """Submit feedback."""
    conv_service = ConversationService(db)
    conv_service.add_feedback(
        session_id=feedback.session_id,
        message_id=feedback.message_id,
        rating=feedback.rating,
        comment=feedback.comment,
        is_relevant=feedback.is_relevant
    )
    return {"message": "Feedback submitted successfully"}


@app.get("/conversation/{session_id}", response_model=ConversationHistory)
async def get_conversation_history(
    session_id: str,
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100)
):
    """Get conversation history."""
    session_id = sanitize_session_id(session_id)
    conv_service = ConversationService(db)
    conversation = conv_service.get_conversation(session_id)
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    all_messages = conv_service.get_messages(session_id)
    start_idx = (page - 1) * page_size
    paginated_messages = all_messages[start_idx:start_idx + page_size]
    
    messages_data = [
        {"role": msg.role, "content": msg.content, "created_at": msg.created_at}
        for msg in paginated_messages
    ]
    
    return ConversationHistory(
        session_id=conversation.session_id,
        messages=messages_data,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        total_messages=len(all_messages),
        page=page,
        page_size=page_size
    )


@app.post("/initialize")
async def initialize_vector_store(pdf_path: str = None):
    """Initialize vector store."""
    global vector_store, llm_service
    vector_store = FAISSVectorStore()
    
    if pdf_path and os.path.exists(pdf_path):
        vector_store.load_or_create(pdf_path)
    elif settings.pdf_data_path and os.path.exists(settings.pdf_data_path):
        vector_store.load_or_create(settings.pdf_data_path)
    else:
        raise HTTPException(status_code=400, detail="No valid PDF path provided")
    
    llm_service = LLAMAService(vector_store)
    return {"message": "Vector store initialized successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

