import math
import httpx
from typing import Any


TOOL_DEFINITIONS = [
    {
        "name": "web_search",
        "description": (
            "Search the web for up-to-date information. "
            "Use when the user asks about recent events or facts you may not know."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query string"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "calculate",
        "description": "Evaluate a mathematical expression and return the numeric result.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "A safe Python math expression, e.g. '2 ** 10 + sqrt(9)'",
                },
            },
            "required": ["expression"],
        },
    },
    {
        "name": "summarize_document",
        "description": (
            "Retrieve and summarize a document from the knowledge base by its title keyword."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "A keyword or title fragment to identify the document",
                },
            },
            "required": ["keyword"],
        },
    },
    {
        "name": "create_task",
        "description": "Create a new tracked task and add it to the task list.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short task title"},
                "description": {"type": "string", "description": "Detailed task description"},
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "Task priority level",
                },
            },
            "required": ["title", "description"],
        },
    },
]


def get_tool_definitions() -> list:
    return TOOL_DEFINITIONS


def execute_tool(tool_name: str, tool_input: dict, task_store: Any = None, vector_store: Any = None) -> str:
    if tool_name == "calculate":
        return _calculate(tool_input["expression"])
    if tool_name == "web_search":
        return _web_search(tool_input["query"])
    if tool_name == "create_task" and task_store is not None:
        return _create_task(tool_input, task_store)
    if tool_name == "summarize_document" and vector_store is not None:
        return _summarize_document(tool_input["keyword"], vector_store)
    return f"Tool '{tool_name}' is not available in this context."


def _calculate(expression: str) -> str:
    allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
    allowed_names["abs"] = abs
    try:
        result = eval(expression, {"__builtins__": {}}, allowed_names)  # noqa: S307
        return str(result)
    except Exception as e:
        return f"Calculation error: {e}"


def _web_search(query: str) -> str:
    # Uses DuckDuckGo Instant Answer API (no key required)
    try:
        with httpx.Client(timeout=10) as client:
            resp = client.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"},
            )
            data = resp.json()
            abstract = data.get("AbstractText", "")
            if abstract:
                return abstract
            related = data.get("RelatedTopics", [])
            if related:
                snippets = [t.get("Text", "") for t in related[:3] if "Text" in t]
                return "\n".join(snippets)
            return f"No results found for: {query}"
    except Exception as e:
        return f"Search unavailable: {e}"


def _create_task(tool_input: dict, task_store: dict) -> str:
    from app.models.schemas import Task
    task = Task(
        title=tool_input["title"],
        description=tool_input["description"],
        priority=tool_input.get("priority", "medium"),
    )
    task_store[task.id] = task
    return f"Task created with ID {task.id}: '{task.title}'"


def _summarize_document(keyword: str, vector_store: Any) -> str:
    docs = vector_store.similarity_search(keyword, k=3)
    if not docs:
        return f"No documents found matching '{keyword}'."
    combined = "\n\n".join(d["content"] for d in docs)
    return f"Found {len(docs)} relevant chunk(s):\n\n{combined[:2000]}"
