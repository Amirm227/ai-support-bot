"""Google Gemini provider (google-genai SDK, imported lazily)."""

import asyncio
from typing import Any

from support_bot.ai.base import AiReply, AiUnavailableError
from support_bot.services.memory import Turn


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash") -> None:
        self._api_key = api_key
        self._model = model
        self._client: Any = None

    def _get_client(self) -> Any:
        if not self._api_key:
            raise AiUnavailableError("GEMINI_API_KEY is not configured")
        if self._client is None:
            from google import genai  # lazy: keeps tests/imports light

            self._client = genai.Client(api_key=self._api_key)
        return self._client

    async def generate(
        self, *, system_prompt: str, history: list[Turn], user_message: str
    ) -> AiReply:
        client = self._get_client()
        transcript = "\n".join(f"{t.role}: {t.content}" for t in history)
        prompt = f"{system_prompt}\n\n{transcript}\nuser: {user_message}".strip()
        try:
            response = await asyncio.to_thread(
                client.models.generate_content, model=self._model, contents=prompt
            )
        except Exception as exc:  # network / quota / auth -> graceful fallback
            raise AiUnavailableError(f"Gemini request failed: {exc}") from exc
        text = (getattr(response, "text", "") or "").strip()
        if not text:
            raise AiUnavailableError("Gemini returned an empty response")
        return AiReply(text=text, provider=self.name, model=self._model)
