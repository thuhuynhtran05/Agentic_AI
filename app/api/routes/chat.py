from fastapi import APIRouter, Depends, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.core.agent import AICoWorker
from app.dependencies import get_agent

router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest, agent: AICoWorker = Depends(get_agent)):
    try:
        return await agent.chat(
            session_id=request.session_id,
            message=request.message,
            use_rag=request.use_rag,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/sessions/{session_id}")
async def clear_session(session_id: str, agent: AICoWorker = Depends(get_agent)):
    agent.memory.clear_session(session_id)
    return {"message": f"Session {session_id} cleared"}


@router.get("/sessions")
async def list_sessions(agent: AICoWorker = Depends(get_agent)):
    return {"sessions": agent.memory.get_active_sessions()}
