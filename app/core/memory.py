from collections import defaultdict
from datetime import datetime, timezone
from typing import List


class ConversationMemory:
    def __init__(self, max_history: int = 20):
        self.sessions: dict[str, list] = defaultdict(list)
        self.max_history = max_history

    def add_message(self, session_id: str, role: str, content: str):
        self.sessions[session_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        # Trim to keep only recent exchanges
        if len(self.sessions[session_id]) > self.max_history * 2:
            self.sessions[session_id] = self.sessions[session_id][-self.max_history * 2:]

    def get_history(self, session_id: str) -> List[dict]:
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.sessions[session_id]
        ]

    def clear_session(self, session_id: str):
        self.sessions[session_id] = []

    def get_active_sessions(self) -> List[str]:
        return list(self.sessions.keys())

    def session_count(self) -> int:
        return len(self.sessions)
