from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
import uuid


class ChatRequest(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    message: str
    use_rag: bool = True


class SourceDocument(BaseModel):
    title: str
    content_snippet: str
    score: float


class ToolCallResult(BaseModel):
    tool_name: str
    input: dict
    output: Any


class ChatResponse(BaseModel):
    session_id: str
    response: str
    sources: List[SourceDocument] = []
    tool_calls: List[ToolCallResult] = []
    tokens_used: Optional[int] = None


class DocumentIngest(BaseModel):
    title: str
    content: str
    metadata: Optional[dict] = None


class DocumentResponse(BaseModel):
    id: str
    title: str
    chunks_indexed: int
    message: str


class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    status: str = "pending"
    priority: str = "medium"
    assignee: str = "AI Co-Worker"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    result: Optional[str] = None


class TaskCreate(BaseModel):
    title: str
    description: str
    priority: str = "medium"


class TaskUpdate(BaseModel):
    status: Optional[str] = None
    result: Optional[str] = None
    priority: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    model: str
    vector_store_docs: int
    active_sessions: int
