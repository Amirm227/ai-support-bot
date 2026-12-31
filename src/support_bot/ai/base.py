"""Provider-agnostic AI interface.

The bot only depends on :class:`AiProvider`, so Gemini can be swapped for
OpenAI (or a local model) without touching handlers or services.
"""

from dataclasses import dataclass
from typing import Protocol

from support_bot.services.memory import Turn


class AiUnavailableError(RuntimeError):
    """Raised when no provider could produce an answer."""


@dataclass(frozen=True)
class AiReply:
    text: str
    provider: str
    model: str


class AiProvider(Protocol):
    name: str

    async def generate(
        self, *, system_prompt: str, history: list[Turn], user_message: str
    ) -> AiReply: ...
