"""Build the configured provider chain with graceful fallback."""

import structlog

from support_bot.ai.base import AiProvider, AiReply, AiUnavailableError
from support_bot.ai.gemini import GeminiProvider
from support_bot.ai.openai_provider import OpenAiProvider
from support_bot.config import Settings
from support_bot.services.memory import Turn

log = structlog.get_logger(__name__)


class FallbackProvider:
    """Try each provider in order; raise only if all of them fail."""

    name = "fallback-chain"

    def __init__(self, providers: list[AiProvider]) -> None:
        self._providers = providers

    async def generate(
        self, *, system_prompt: str, history: list[Turn], user_message: str
    ) -> AiReply:
        errors: list[str] = []
        for provider in self._providers:
            try:
                return await provider.generate(
                    system_prompt=system_prompt, history=history, user_message=user_message
                )
            except AiUnavailableError as exc:
                log.warning("ai_provider_failed", provider=provider.name, error=str(exc))
                errors.append(str(exc))
        raise AiUnavailableError("; ".join(errors) or "no AI provider configured")


def build_provider(settings: Settings) -> AiProvider:
    gemini = GeminiProvider(settings.gemini_api_key, settings.gemini_model)
    openai = OpenAiProvider(settings.openai_api_key, settings.openai_model)
    ordered: list[AiProvider] = (
        [gemini, openai] if settings.ai_provider == "gemini" else [openai, gemini]
    )
    configured: list[AiProvider] = [
        p for p in ordered
        if (p is gemini and settings.gemini_api_key)
        or (p is openai and settings.openai_api_key)
    ]
    return FallbackProvider(configured or ordered)
