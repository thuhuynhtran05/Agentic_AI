# AI Co-Worker Engine

An intelligent AI assistant engine built with **FastAPI + Claude (Anthropic) + FAISS**.

## Features

- **Conversational AI** — Multi-turn chat with persistent session memory
- **RAG (Retrieval-Augmented Generation)** — Upload documents; the agent automatically retrieves relevant context
- **Tool Use** — Web search, math calculator, task creation, document summarization
- **Task Management** — Create, track, and update tasks via REST API
- **Document Ingestion** — Ingest text/PDF/Markdown files into a FAISS vector store

## Architecture

See [docs/architecture.md](docs/architecture.md) for a detailed breakdown.

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=your_key_here
```

### 3. Run the server

```bash
uvicorn main:app --reload
```

Open **http://localhost:8000/docs** for the interactive API explorer.

## API Endpoints

### Chat
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/chat/` | Send a message to the AI Co-Worker |
| DELETE | `/api/v1/chat/sessions/{id}` | Clear conversation history |
| GET | `/api/v1/chat/sessions` | List active sessions |

### Documents
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/documents/ingest` | Ingest a document (JSON body) |
| POST | `/api/v1/documents/upload` | Upload a file (.pdf, .txt, .md) |
| GET | `/api/v1/documents/search?query=...` | Semantic search |
| GET | `/api/v1/documents/stats` | Index statistics |

### Tasks
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/tasks/` | List all tasks |
| POST | `/api/v1/tasks/` | Create a task |
| PATCH | `/api/v1/tasks/{id}` | Update task status/result |
| DELETE | `/api/v1/tasks/{id}` | Delete a task |

## Example Usage

### Chat with RAG disabled
```bash
curl -X POST http://localhost:8000/api/v1/chat/ \
  -H "Content-Type: application/json" \
  -d '{"session_id": "demo", "message": "What is 2^10 + sqrt(9)?", "use_rag": false}'
```

### Ingest a document
```bash
curl -X POST http://localhost:8000/api/v1/documents/ingest \
  -H "Content-Type: application/json" \
  -d '{"title": "Project Spec", "content": "The project requires building a REST API..."}'
```

### Chat with knowledge base
```bash
curl -X POST http://localhost:8000/api/v1/chat/ \
  -H "Content-Type: application/json" \
  -d '{"session_id": "demo", "message": "What does the project spec say about the API?"}'
```

## Running Tests

```bash
pytest tests/ -v
```

## Stack

| Component | Technology |
|-----------|------------|
| API Framework | FastAPI 0.115 |
| LLM | Claude Sonnet (Anthropic) |
| Vector Store | FAISS (faiss-cpu) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Runtime | Python 3.11+ |
