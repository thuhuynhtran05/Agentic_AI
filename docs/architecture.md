# AI Co-Worker Engine — Architecture

## Overview

```
Client (HTTP)
     │
     ▼
┌─────────────────────────────────────────┐
│           FastAPI Application            │
│  /api/v1/chat   /documents   /tasks     │
└───────────────┬─────────────────────────┘
                │
                ▼
┌───────────────────────────────────────────────────┐
│                  AICoWorker Agent                  │
│                                                   │
│  ┌─────────────┐   ┌──────────┐   ┌───────────┐  │
│  │ Conversation│   │  Claude  │   │   Tools   │  │
│  │   Memory    │◄──│  Sonnet  │──►│ (search,  │  │
│  └─────────────┘   └────┬─────┘   │  calc,    │  │
│                         │         │  tasks)   │  │
│  ┌──────────────────────┘         └───────────┘  │
│  │       RAG Context Injection                   │
│  ▼                                               │
│  ┌────────────────────────────────────────────┐  │
│  │           FAISS Vector Store               │  │
│  │  (sentence-transformers embeddings)        │  │
│  └────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────┘
```

## Components

### 1. FastAPI Layer (`main.py`, `app/api/`)
- REST API with three route groups: Chat, Documents, Tasks
- Auto-generated Swagger UI at `/docs`
- CORS enabled for frontend integration

### 2. AICoWorker Agent (`app/core/agent.py`)
- Agentic loop with tool-use support (up to 5 iterations)
- System prompt engineered for co-worker behavior
- Injects RAG context into every request automatically

### 3. RAG Pipeline
- **Ingestion**: Documents → chunked (1000 chars, 200 overlap) → embedded → FAISS
- **Retrieval**: Query → embed → cosine similarity search → top-k chunks
- **Augmentation**: Retrieved chunks injected into Claude's system prompt

### 4. Conversation Memory (`app/core/memory.py`)
- Per-session sliding window (last 20 exchanges)
- In-memory store (stateless restart — extend with Redis for production)

### 5. Tools (`app/core/tools.py`)
| Tool | Description |
|------|-------------|
| `web_search` | DuckDuckGo Instant Answer API |
| `calculate` | Safe math expression evaluator |
| `create_task` | Add task to in-memory task store |
| `summarize_document` | Retrieve + return relevant chunks |

### 6. Vector Store (`app/services/vector_store.py`)
- FAISS IndexFlatIP (inner-product / cosine similarity)
- Persisted to disk at `data/faiss_index/`
- Embedding model: `all-MiniLM-L6-v2` (384-dim, fast, ~80MB)

## Data Flow

```
User Message
    │
    ├─► Retrieve top-k chunks from FAISS
    │        (semantic similarity search)
    │
    ├─► Build messages: [history] + [user msg]
    │
    ├─► Claude API (system + context + messages + tools)
    │
    ├─► [If tool_use] Execute tool → append result → repeat
    │
    └─► Return response + sources + tool calls
```

## Design Decisions

1. **FAISS over Pinecone/Milvus** — Zero infrastructure cost, portable, persists locally
2. **sentence-transformers** — Runs locally, no API cost for embeddings
3. **Agentic loop (not ReAct graph)** — Simpler, sufficient for internship scope; LangGraph adds overhead without clear gain here
4. **In-memory task store** — Acceptable for demo; swap for SQLite/Postgres in production
5. **Claude Sonnet** — Best cost/performance ratio; supports tool use natively
