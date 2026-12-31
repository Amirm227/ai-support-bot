from support_bot.ai.base import AiReply, AiUnavailableError
from support_bot.services.chat import ChatService
from support_bot.services.faq import FaqIndex
from support_bot.services.memory import ConversationMemory
from support_bot.services.orders import OrderService
from support_bot.services.ratelimit import RateLimiter


class FakeAi:
    name = "fake"

    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.calls = 0

    async def generate(self, *, system_prompt, history, user_message):  # type: ignore[no-untyped-def]
        self.calls += 1
        if self.fail:
            raise AiUnavailableError("down")
        return AiReply(text="AI answer", provider="fake", model="test")


def make_service(faq: FaqIndex, orders: OrderService, ai: FakeAi) -> ChatService:
    return ChatService(
        ai=ai, faq=faq, orders=orders, memory=ConversationMemory(),
        rate_limiter=RateLimiter(20, 60), shop_name="Modino",
    )


async def test_confident_faq_skips_ai(faq: FaqIndex, orders: OrderService) -> None:
    ai = FakeAi()
    result = await make_service(faq, orders, ai).reply(1, "how long does shipping take?")
    assert result.source == "faq" and ai.calls == 0


async def test_order_code_short_circuits(faq: FaqIndex, orders: OrderService) -> None:
    result = await make_service(faq, orders, FakeAi()).reply(1, "track MD-1001")
    assert result.source == "order" and "MD-1001" in result.text


async def test_ai_answers_open_question(faq: FaqIndex, orders: OrderService) -> None:
    result = await make_service(faq, orders, FakeAi()).reply(
        1, "can you recommend a gift for my sister who likes blue?"
    )
    assert result.source == "ai" and result.text == "AI answer"


async def test_ai_down_falls_back_gracefully(faq: FaqIndex, orders: OrderService) -> None:
    result = await make_service(faq, orders, FakeAi(fail=True)).reply(
        1, "tell me a story about a blue jacket"
    )
    assert result.source in {"fallback", "faq"}
    assert result.suggest_handoff is True


async def test_persian_reply_language(faq: FaqIndex, orders: OrderService) -> None:
    result = await make_service(faq, orders, FakeAi()).reply(1, "شرایط مرجوعی چیست؟")
    assert result.language.value == "fa"
