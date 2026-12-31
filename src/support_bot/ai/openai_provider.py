"""OpenAI provider (optional dependency: pip install '.[openai]')."""

from typing import Any

from support_bot.ai.base import AiReply, AiUnavailableError
from support_bot.services.memory import Turn


class OpenAiProvider:
    name = "openai"

    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        self._api_key = api_key
        self._model = model
        self._client: Any = None

    def _get_client(self) -> Any:
        if not self._api_key:
            raise AiUnavailableError("OPENAI_API_KEY is not configured")
        if self._client is None:
            try:
                from openai import AsyncOpenAI
            except ImportError as exc:
                raise AiUnavailableError("openai package is not installed") from exc
            self._client = AsyncOpenAI(api_key=self._api_key)
        return self._client

    async def generate(
        self, *, system_prompt: str, history: list[Turn], user_message: str
    ) -> AiReply:
        client = self._get_client()
        messages = [{"role": "system", "content": system_prompt}]
        messages += [{"role": t.role, "content": t.content} for t in history]
        messages.append({"role": "user", "content": user_message})
        try:
            response = await client.chat.completions.create(
                model=self._model, messages=messages, temperature=0.3
            )
        except Exception as exc:
            raise AiUnavailableError(f"OpenAI request failed: {exc}") from exc
        text = (response.choices[0].message.content or "").strip()
        if not text:
            raise AiUnavailableError("OpenAI returned an empty response")
        return AiReply(text=text, provider=self.name, model=self._model)
