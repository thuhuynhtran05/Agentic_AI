from functools import lru_cache
from app.core.config import get_settings
from app.services.vector_store import VectorStoreService
from app.core.agent import AICoWorker

# Singleton instances shared across requests
_vector_store: VectorStoreService | None = None
_agent: AICoWorker | None = None
_task_store: dict = {}


def get_vector_store() -> VectorStoreService:
    global _vector_store
    if _vector_store is None:
        settings = get_settings()
        _vector_store = VectorStoreService(
            model_name=settings.embedding_model,
            index_path=settings.faiss_index_path,
        )
    return _vector_store


def get_task_store() -> dict:
    return _task_store


def get_agent() -> AICoWorker:
    global _agent
    if _agent is None:
        settings = get_settings()
        _agent = AICoWorker(
            settings=settings,
            vector_store=get_vector_store(),
            task_store=_task_store,
        )
    return _agent
