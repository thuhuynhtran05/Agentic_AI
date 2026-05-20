import anthropic
from typing import Any
from app.core.config import Settings
from app.core.memory import ConversationMemory
from app.core.tools import get_tool_definitions, execute_tool
from app.services.vector_store import VectorStoreService
from app.models.schemas import ChatResponse, SourceDocument, ToolCallResult


SYSTEM_PROMPT = """You are an AI Co-Worker — a highly capable, proactive assistant embedded in a team's workflow.

Your responsibilities:
- Answer questions accurately using your knowledge and the provided context
- Use available tools when appropriate (search, calculate, create tasks, summarize documents)
- Help manage tasks and projects efficiently
- Be concise, professional, and action-oriented

When context documents are provided, prioritize information from them.
When you create a task or perform an action, confirm it clearly.
Always be transparent about uncertainty — say so rather than guessing."""


class AICoWorker:
    def __init__(self, settings: Settings, vector_store: VectorStoreService, task_store: dict):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model_name
        self.max_tokens = settings.max_tokens
        self.top_k = settings.top_k_retrieval
        self.memory = ConversationMemory()
        self.vector_store = vector_store
        self.task_store = task_store
        self.tools = get_tool_definitions()

    async def chat(self, session_id: str, message: str, use_rag: bool = True) -> ChatResponse:
        sources: list[SourceDocument] = []
        tool_calls_made: list[ToolCallResult] = []

        # RAG context retrieval
        system = SYSTEM_PROMPT
        if use_rag and self.vector_store.document_count() > 0:
            retrieved = self.vector_store.similarity_search(message, k=self.top_k)
            if retrieved:
                context_block = "\n\n---\n\n".join(
                    f"[{d['title']}]\n{d['content']}" for d in retrieved
                )
                system += f"\n\n## Knowledge Base Context\n\n{context_block}"
                sources = [
                    SourceDocument(
                        title=d["title"],
                        content_snippet=d["content"][:200],
                        score=d.get("score", 0.0),
                    )
                    for d in retrieved
                ]

        history = self.memory.get_history(session_id)
        messages = history + [{"role": "user", "content": message}]

        # Agentic loop — handles tool use
        response_text = await self._agentic_loop(
            messages=messages,
            system=system,
            tool_calls_made=tool_calls_made,
        )

        # Persist to memory
        self.memory.add_message(session_id, "user", message)
        self.memory.add_message(session_id, "assistant", response_text)

        return ChatResponse(
            session_id=session_id,
            response=response_text,
            sources=sources,
            tool_calls=tool_calls_made,
        )

    async def _agentic_loop(
        self,
        messages: list,
        system: str,
        tool_calls_made: list[ToolCallResult],
        max_iterations: int = 5,
    ) -> str:
        current_messages = list(messages)

        for _ in range(max_iterations):
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system,
                messages=current_messages,
                tools=self.tools,
            )

            if resp.stop_reason == "end_turn":
                return self._extract_text(resp)

            if resp.stop_reason == "tool_use":
                # Process all tool calls in this response
                tool_results = []
                for block in resp.content:
                    if block.type != "tool_use":
                        continue
                    output = execute_tool(
                        block.name,
                        block.input,
                        task_store=self.task_store,
                        vector_store=self.vector_store,
                    )
                    tool_calls_made.append(
                        ToolCallResult(tool_name=block.name, input=block.input, output=output)
                    )
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(output),
                    })

                # Add assistant turn + tool results and continue
                current_messages.append({"role": "assistant", "content": resp.content})
                current_messages.append({"role": "user", "content": tool_results})
            else:
                # Unexpected stop reason — return what we have
                return self._extract_text(resp)

        return "I reached the maximum number of steps. Please rephrase your request."

    def _extract_text(self, response: Any) -> str:
        parts = [block.text for block in response.content if hasattr(block, "text")]
        return "\n".join(parts).strip()
