import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from app.core.agent import AICoWorker
from app.core.memory import ConversationMemory
from app.core.config import Settings


@pytest.fixture
def mock_settings():
    return Settings(
        anthropic_api_key="test-key",
        model_name="claude-sonnet-4-6",
        top_k_retrieval=3,
        max_tokens=1024,
    )


@pytest.fixture
def mock_vector_store():
    vs = MagicMock()
    vs.document_count.return_value = 0
    vs.similarity_search.return_value = []
    return vs


@pytest.fixture
def agent(mock_settings, mock_vector_store):
    return AICoWorker(
        settings=mock_settings,
        vector_store=mock_vector_store,
        task_store={},
    )


def test_memory_stores_conversation(agent):
    agent.memory.add_message("sess-1", "user", "Hello")
    agent.memory.add_message("sess-1", "assistant", "Hi there!")
    history = agent.memory.get_history("sess-1")
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_memory_clear_session(agent):
    agent.memory.add_message("sess-2", "user", "Test")
    agent.memory.clear_session("sess-2")
    assert agent.memory.get_history("sess-2") == []


def test_memory_max_history():
    memory = ConversationMemory(max_history=3)
    for i in range(10):
        memory.add_message("s", "user", f"msg {i}")
        memory.add_message("s", "assistant", f"reply {i}")
    history = memory.get_history("s")
    assert len(history) <= 6  # max_history * 2


@pytest.mark.asyncio
async def test_chat_returns_response(agent):
    mock_resp = MagicMock()
    mock_resp.stop_reason = "end_turn"
    mock_resp.content = [MagicMock(type="text", text="Hello! How can I help?")]

    with patch.object(agent.client.messages, "create", return_value=mock_resp):
        result = await agent.chat("sess-3", "Hello", use_rag=False)

    assert result.session_id == "sess-3"
    assert "Hello" in result.response
