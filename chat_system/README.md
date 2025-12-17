# Chat System using LangChain and LLAMA

A comprehensive chat conversation system built with FastAPI, LangChain, LLAMA, and Vector Database (FAISS). This system uses embeddings from PDF documents to provide context-aware responses.

## Features

- **Vector Store Integration**: FAISS-based vector store for efficient document retrieval
- **LLAMA Integration**: Uses Ollama's LLAMA model for generating responses
- **LangChain Chains**: Retrieval-augmented generation (RAG) using LangChain
- **Conversation Management**: Persistent storage of conversations and user feedback
- **RESTful API**: FastAPI-based endpoints for chat interactions
- **Unit Tests**: Comprehensive test coverage for all components
- **SOLID Principles**: Clean, maintainable code following SOLID design principles

## Project Structure

```
chat_system/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   └── services/
│       ├── __init__.py
│       ├── vector_store.py  # Vector store service
│       ├── llm_service.py   # LLM service
│       └── conversation_service.py  # Conversation management
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   ├── test_models.py       # Model tests
│   ├── test_conversation_service.py
│   ├── test_vector_store.py
│   ├── test_llm_service.py
│   └── test_api.py          # API endpoint tests
├── requirements.txt
├── pytest.ini
├── .env.example
└── README.md
```

## Prerequisites

1. **Python 3.8+**
2. **Ollama** installed and running with LLAMA model
   - Download from: https://ollama.com/download
   - Install LLAMA: `ollama pull llama2`

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd chat_system
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Prepare your PDF data source:
   - Place your PDF file in the project directory
   - Update `PDF_DATA_PATH` in `.env` or pass it during initialization

## Configuration

Create a `.env` file with the following variables:

```env
# Database
DATABASE_URL=sqlite:///./chat_system.db

# Vector Store
VECTOR_STORE_PATH=./vectorstore/faiss_index
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# LLAMA/Ollama
OLLAMA_BASE_URL=http://localhost:11434
LLAMA_MODEL=llama2

# PDF Data Source
PDF_DATA_PATH=./data/sample.pdf

# Application
DEBUG=False
```

## Usage

### 1. Initialize Vector Store

First, initialize the vector store from your PDF:

```bash
# Option 1: Using API endpoint
curl -X POST "http://localhost:8000/initialize?pdf_path=./data/sample.pdf"

# Option 2: The vector store will be created automatically on first request
# if PDF_DATA_PATH is set in .env
```

### 2. Start the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 3. API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 4. Chat Endpoints

#### Send a Message
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the main topic of the document?",
    "session_id": "optional-session-id"
  }'
```

#### Get Conversation History
```bash
curl "http://localhost:8000/conversation/{session_id}"
```

#### Submit Feedback
```bash
curl -X POST "http://localhost:8000/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-id",
    "rating": 5,
    "comment": "Great response!",
    "is_relevant": "yes"
  }'
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api.py
```

## Design Principles (SOLID)

This project follows SOLID principles:

1. **Single Responsibility**: Each service class has one clear responsibility
   - `VectorStore`: Manages embeddings and document retrieval
   - `LLAMAService`: Handles LLM interactions
   - `ConversationService`: Manages conversation data

2. **Open/Closed**: Uses interfaces (ABC) for extensibility
   - `IVectorStore`, `ILLMService`, `IConversationService`

3. **Liskov Substitution**: Implementations can be substituted via interfaces

4. **Interface Segregation**: Focused interfaces for each service

5. **Dependency Inversion**: Services depend on abstractions, not concretions

## Database Schema

### Conversations Table
- `id`: Primary key
- `session_id`: Unique session identifier
- `created_at`: Timestamp
- `updated_at`: Timestamp

### Messages Table
- `id`: Primary key
- `conversation_id`: Foreign key to conversations
- `role`: 'user' or 'assistant'
- `content`: Message content
- `created_at`: Timestamp

### Feedbacks Table
- `id`: Primary key
- `conversation_id`: Foreign key to conversations
- `message_id`: Optional foreign key to messages
- `rating`: 1-5 scale
- `comment`: Text feedback
- `is_relevant`: 'yes', 'no', or 'partial'
- `created_at`: Timestamp

## Troubleshooting

### Ollama Connection Issues
- Ensure Ollama is running: `ollama serve`
- Verify model is installed: `ollama list`
- Check `OLLAMA_BASE_URL` in `.env`

### Vector Store Issues
- Ensure PDF file exists and path is correct
- Check write permissions for vectorstore directory
- Reinitialize vector store if needed

### Database Issues
- SQLite database is created automatically
- For PostgreSQL, update `DATABASE_URL` in `.env`

## License

This project is provided as-is for educational purposes.

## Author

Built as part of a chat system development project.

