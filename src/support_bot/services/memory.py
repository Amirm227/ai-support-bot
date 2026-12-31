"""Per-user conversation memory (bounded sliding window)."""

from collections import defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Turn:
    role: str  # "user" | "assistant"
    content: str


class ConversationMemory:
    def __init__(self, max_turns: int = 12) -> None:
        self._max = max_turns
        self._history: dict[int, deque[Turn]] = defaultdict(
            lambda: deque(maxlen=max_turns)
        )

    def add(self, user_id: int, role: str, content: str) -> None:
        self._history[user_id].append(Turn(role, content))

    def history(self, user_id: int) -> list[Turn]:
        return list(self._history.get(user_id, ()))

    def clear(self, user_id: int) -> None:
        self._history.pop(user_id, None)
