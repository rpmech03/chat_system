# Architecture

## Overview

The system uses a layered architecture:

```
┌─────────────────────────────────────────┐
│         Presentation Layer               │
│         (FastAPI Endpoints)              │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         Service Layer                   │
│  - VectorStoreService                   │
│  - LLAMAService                         │
│  - ConversationService                  │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│         Data Layer                      │
│  - FAISS Vector Store                   │
│  - SQLite Database                      │
│  - Ollama (LLM)                        │
└─────────────────────────────────────────┘
```

## Component Details

### 1. Presentation Layer (`app/main.py`)

**Responsibilities:**
- Handle HTTP requests/responses
- Request validation (Pydantic)
- Route to appropriate services
- Error handling and status codes

**Endpoints:**
- `POST /chat` - Main chat endpoint
- `GET /conversation/{session_id}` - Get history
- `POST /feedback` - Submit feedback
- `POST /initialize` - Initialize vector store
- `GET /health` - Health check

### 2. Service Layer

#### VectorStoreService (`app/services/vector_store.py`)

**Responsibilities:**
- PDF document loading
- Text chunking
- Embedding generation
- FAISS index management
- Similarity search

**Key Methods:**
- `load_or_create()` - Initialize vector store
- `search()` - Find similar documents
- `get_vectorstore()` - Get underlying store

#### LLAMAService (`app/services/llm_service.py`)

**Responsibilities:**
- LLAMA model integration
- Prompt template management
- RetrievalQA chain setup
- Response generation

**Key Methods:**
- `generate_response()` - Direct LLM call
- `generate_with_retrieval()` - RAG-based generation

#### ConversationService (`app/services/conversation_service.py`)

**Responsibilities:**
- Conversation session management
- Message persistence
- Feedback storage
- History retrieval

**Key Methods:**
- `create_conversation()` - New session
- `add_message()` - Save message
- `get_messages()` - Retrieve history
- `add_feedback()` - Store feedback

### 3. Data Layer

#### FAISS Vector Store
- Stores document embeddings
- Enables fast similarity search
- Persistent on disk

#### SQLite Database
- Conversations table
- Messages table
- Feedbacks table

#### Ollama (LLM)
- Local LLAMA model
- Generates responses
- Accessed via HTTP API

## Data Flow

### Chat Request Flow

```
1. User sends POST /chat with message
   ↓
2. FastAPI validates request (Pydantic)
   ↓
3. ConversationService creates/retrieves session
   ↓
4. User message saved to database
   ↓
5. LLAMAService.generate_with_retrieval()
   ├──→ VectorStoreService.search() → Get top 4 docs
   ├──→ Prepare context from retrieved docs
   ├──→ Create prompt (context + question)
   └──→ Send to LLAMA via Ollama
   ↓
6. LLAMA generates response
   ↓
7. Assistant response saved to database
   ↓
8. Response returned to user
```

## Design Patterns

### 1. Dependency Injection
- Services injected via FastAPI `Depends()`
- Database session injected
- Enables easy testing and mocking

### 2. Repository Pattern
- ConversationService abstracts database operations
- Clean separation of data access logic

### 3. Singleton Pattern
- Vector store and LLM service instances
- Shared across requests

### 4. Strategy Pattern
- Interface-based design (IVectorStore, ILLMService)
- Allows swapping implementations

## SOLID Principles Implementation

### Single Responsibility Principle (SRP)
- Each service has one clear responsibility
- VectorStore: Only embeddings
- LLAMAService: Only LLM interactions
- ConversationService: Only data persistence

### Open/Closed Principle (OCP)
- Abstract interfaces (ABC) for extensibility
- New implementations without changing existing code
- Example: Can add PGVectorStore without changing LLAMAService

### Liskov Substitution Principle (LSP)
- All implementations properly substitute their interfaces
- Mock implementations work in tests
- Example: MockVectorStore can replace FAISSVectorStore

### Interface Segregation Principle (ISP)
- Focused interfaces (IVectorStore, ILLMService, IConversationService)
- Clients depend only on methods they use
- No fat interfaces

### Dependency Inversion Principle (DIP)
- High-level modules depend on abstractions
- Services depend on interfaces, not concrete classes
- Dependency injection throughout

## Technology Stack

- **FastAPI**: Web framework
- **LangChain**: AI orchestration
- **LLAMA (Ollama)**: Language model
- **FAISS**: Vector database
- **Sentence Transformers**: Embeddings
- **SQLAlchemy**: ORM
- **Pydantic**: Validation
- **SQLite**: Relational database

## Scalability Considerations

### Current Limitations
- Single vector store instance
- No caching
- No load balancing
- SQLite for development

### Future Scalability
- Multiple vector stores
- Response caching (Redis)
- Database connection pooling
- PostgreSQL for production
- Horizontal scaling with load balancer

## Security Architecture

### Current Implementation
- Input validation (Pydantic)
- SQL injection prevention (SQLAlchemy ORM)
- Error message sanitization

### Future Enhancements
- Authentication (JWT)
- Authorization (Role-based)
- Rate limiting
- Input sanitization
- HTTPS/TLS

## Performance Optimizations

### Implemented
- Lazy service initialization
- Efficient chunking strategy
- FAISS fast search

### Future
- Response caching
- Streaming responses
- Database query optimization
- Connection pooling

---

**This architecture supports maintainability, testability, and extensibility.**

