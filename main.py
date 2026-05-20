from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import chat, documents, tasks
from app.dependencies import get_vector_store, get_agent
from app.models.schemas import HealthResponse

app = FastAPI(
    title="AI Co-Worker Engine",
    description="An intelligent AI assistant that works alongside your team — answers questions, manages tasks, and retrieves knowledge.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])


@app.get("/", include_in_schema=False)
async def root():
    return JSONResponse({"message": "AI Co-Worker Engine is running. Visit /docs for the API."})


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health():
    vector_store = get_vector_store()
    agent = get_agent()
    return HealthResponse(
        status="ok",
        model=agent.model,
        vector_store_docs=vector_store.document_count(),
        active_sessions=agent.memory.session_count(),
    )
