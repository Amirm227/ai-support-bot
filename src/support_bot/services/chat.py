"""Conversation orchestration: FAQ first, AI second, human always available."""

from dataclasses import dataclass

import structlog

from support_bot.ai.base import AiProvider, AiUnavailableError
from support_bot.bot.texts import t
from support_bot.services.faq import FaqIndex
from support_bot.services.language import Language, detect_language
from support_bot.services.memory import ConversationMemory
from support_bot.services.orders import OrderService
from support_bot.services.ratelimit import RateLimiter

log = structlog.get_logger(__name__)

# Above this keyword score we trust the FAQ answer and skip the AI call.
FAQ_CONFIDENT_SCORE = 5.0

SYSTEM_PROMPT = """You are the customer-support assistant for {shop}, an online clothing store.
Answer briefly and helpfully in the customer's language (English or Persian).
Only use the store facts provided below; never invent prices, policies or order data.
If you cannot help, suggest talking to a human agent.

Store facts:
{facts}"""


@dataclass(frozen=True)
class ChatResult:
    text: str
    language: Language
    source: str  # "faq" | "ai" | "order" | "fallback" | "rate_limited"
    suggest_handoff: bool = False


class ChatService:
    def __init__(
        self,
        *,
        ai: AiProvider,
        faq: FaqIndex,
        orders: OrderService,
        memory: ConversationMemory,
        rate_limiter: RateLimiter,
        shop_name: str,
    ) -> None:
        self._ai = ai
        self._faq = faq
        self._orders = orders
        self._memory = memory
        self._limiter = rate_limiter
        self._shop = shop_name

    async def reply(self, user_id: int, message: str) -> ChatResult:
        language = detect_language(message)
        if not self._limiter.allow(user_id):
            return ChatResult(t("rate_limited", language), language, "rate_limited")

        code = self._orders.extract_code(message)
        if code:
            order = self._orders.lookup(code)
            text = (
                order.describe(language)
                if order
                else t("order_not_found", language, code=code)
            )
            self._remember(user_id, message, text)
            return ChatResult(text, language, "order")

        matches = await self._faq.search_smart(message, limit=3)
        if matches and matches[0].score >= FAQ_CONFIDENT_SCORE:
            text = matches[0].entry.answer(language)
            self._remember(user_id, message, text)
            return ChatResult(text, language, "faq")

        facts = "\n".join(f"- {m.entry.question_en} {m.entry.answer_en}" for m in matches)
        try:
            reply = await self._ai.generate(
                system_prompt=SYSTEM_PROMPT.format(shop=self._shop, facts=facts or "-"),
                history=self._memory.history(user_id),
                user_message=message,
            )
        except AiUnavailableError as exc:
            log.warning("ai_unavailable", user_id=user_id, error=str(exc))
            if matches and matches[0].score >= 2.5:  # relevant FAQ beats a dead end
                text = matches[0].entry.answer(language)
                self._remember(user_id, message, text)
                return ChatResult(text, language, "faq", suggest_handoff=True)
            return ChatResult(
                t("ai_down", language), language, "fallback", suggest_handoff=True
            )
        self._remember(user_id, message, reply.text)
        return ChatResult(reply.text, language, "ai")

    def _remember(self, user_id: int, user_text: str, bot_text: str) -> None:
        self._memory.add(user_id, "user", user_text)
        self._memory.add(user_id, "assistant", bot_text)
