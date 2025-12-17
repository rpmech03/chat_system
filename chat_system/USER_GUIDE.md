# User Guide

## Getting Started

## Getting Started

### Prerequisites

Before using the chat system, ensure:

1. **Ollama is running** with LLAMA model installed
   ```bash
   ollama serve
   ollama pull llama2
   ```

2. **Server is running**
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Vector store is initialized** (if not done automatically)

### Health Check

Verify the system is running:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy"
}
```

## Basic Usage

### Starting a Conversation

Send your first message:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, what can you tell me about the document?"}'
```

Response:
```json
{
  "response": "Based on the document, I can tell you...",
  "session_id": "abc123-def456-ghi789",
  "sources": ["Relevant document excerpts..."]
}
```

**Save the `session_id`** to continue the conversation.

### Continuing a Conversation

Use the same `session_id` to maintain context:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Can you provide more details?",
    "session_id": "abc123-def456-ghi789"
  }'
```

## API Endpoints

### 1. Chat Endpoint

**POST** `/chat`

Send a message and receive a response.

**Request Body:**
```json
{
  "message": "Your question here",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "response": "Assistant's response",
  "session_id": "session-id",
  "sources": ["Source document excerpts"]
}
```

### 2. Get Conversation History

**GET** `/conversation/{session_id}`

Retrieve all messages in a conversation.

**Response:**
```json
{
  "session_id": "abc123",
  "messages": [
    {
      "role": "user",
      "content": "Hello",
      "created_at": "2024-01-01T12:00:00"
    },
    {
      "role": "assistant",
      "content": "Hi! How can I help?",
      "created_at": "2024-01-01T12:00:01"
    }
  ],
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:05"
}
```

### 3. Submit Feedback

**POST** `/feedback`

Provide feedback on responses.

**Request Body:**
```json
{
  "session_id": "abc123",
  "message_id": 123,
  "rating": 5,
  "comment": "Very helpful response!",
  "is_relevant": "yes"
}
```

**Fields:**
- `session_id` (required): Conversation session ID
- `message_id` (optional): Specific message to rate
- `rating` (optional): 1-5 scale
- `comment` (optional): Text feedback
- `is_relevant` (optional): "yes", "no", or "partial"

### 4. Initialize Vector Store

**POST** `/initialize?pdf_path=/path/to/file.pdf`

Initialize or reinitialize the vector store from a PDF.

## Best Practices

### 1. Session Management

- **Always save session_id**: Use it to maintain conversation context
- **One session per conversation**: Don't mix different topics in one session
- **Session persistence**: Sessions are stored in the database

### 2. Query Formulation

**Good queries:**
- "What are the main points in chapter 3?"
- "Explain the methodology used in the study"
- "Summarize the key findings"

**Less effective queries:**
- "Tell me everything" (too broad)
- "Yes" (lacks context)
- Very long, multi-part questions (break into smaller queries)

### 3. Feedback

Provide feedback regularly to help improve the system:
- Rate responses (1-5)
- Indicate relevance (yes/no/partial)
- Add comments explaining your rating

### 4. Error Handling

The API returns standard HTTP status codes:
- `200`: Success
- `404`: Resource not found
- `500`: Server error

Always check the status code before processing responses.

## Examples

### Example 1: Simple Question

```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "What is the document about?"}
)

data = response.json()
print(f"Response: {data['response']}")
print(f"Session ID: {data['session_id']}")
```

### Example 2: Multi-turn Conversation

```python
import requests

session_id = None

# First message
response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "What are the key topics?"}
)
data = response.json()
session_id = data['session_id']
print(f"Assistant: {data['response']}")

# Follow-up question
response = requests.post(
    "http://localhost:8000/chat",
    json={
        "message": "Can you elaborate on the first topic?",
        "session_id": session_id
    }
)
print(f"Assistant: {response.json()['response']}")
```

### Example 3: Get History and Provide Feedback

```python
import requests

session_id = "your-session-id"

# Get conversation history
history = requests.get(
    f"http://localhost:8000/conversation/{session_id}"
).json()

# Provide feedback on last message
last_message = history['messages'][-1]
feedback = requests.post(
    "http://localhost:8000/feedback",
    json={
        "session_id": session_id,
        "message_id": last_message.get('id'),
        "rating": 5,
        "is_relevant": "yes",
        "comment": "Very accurate and helpful!"
    }
)
```

### Example 4: Using Python requests library

```python
import requests
import json

BASE_URL = "http://localhost:8000"

class ChatClient:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session_id = None
    
    def send_message(self, message):
        """Send a message and get response."""
        payload = {"message": message}
        if self.session_id:
            payload["session_id"] = self.session_id
        
        response = requests.post(
            f"{self.base_url}/chat",
            json=payload
        )
        response.raise_for_status()
        data = response.json()
        self.session_id = data["session_id"]
        return data
    
    def get_history(self):
        """Get conversation history."""
        if not self.session_id:
            return None
        
        response = requests.get(
            f"{self.base_url}/conversation/{self.session_id}"
        )
        response.raise_for_status()
        return response.json()
    
    def submit_feedback(self, rating, comment=None, is_relevant=None):
        """Submit feedback."""
        if not self.session_id:
            raise ValueError("No active session")
        
        payload = {
            "session_id": self.session_id,
            "rating": rating,
            "comment": comment,
            "is_relevant": is_relevant
        }
        response = requests.post(
            f"{self.base_url}/feedback",
            json=payload
        )
        response.raise_for_status()
        return response.json()

# Usage
client = ChatClient()
response = client.send_message("Hello, what can you help me with?")
print(response["response"])

response = client.send_message("Tell me more about that.")
print(response["response"])

history = client.get_history()
print(f"Total messages: {len(history['messages'])}")

client.submit_feedback(rating=5, comment="Great responses!")
```

## Troubleshooting

### Issue: "Vector store not initialized"

**Solution:**
```bash
curl -X POST "http://localhost:8000/initialize?pdf_path=./your_file.pdf"
```

### Issue: "Ollama connection error"

**Solution:**
1. Check if Ollama is running: `ollama serve`
2. Verify model: `ollama list`
3. Check `OLLAMA_BASE_URL` in configuration

### Issue: "No response or slow response"

**Possible causes:**
- LLAMA model is processing (first request may be slow)
- Large PDF file (vector store creation takes time)
- System resources (CPU/RAM)

**Solutions:**
- Wait for initial processing
- Use smaller PDF files for testing
- Check system resources

## Support

For issues or questions:
1. Check the API documentation at `/docs`
2. Review the README.md
3. Check server logs for error messages

