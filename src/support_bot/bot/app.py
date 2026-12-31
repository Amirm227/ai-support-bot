"""Wire everything together and start long polling."""

import asyncio
from pathlib import Path

import structlog
from aiogram import Bot, Dispatcher

from support_bot.ai.factory import build_provider
from support_bot.bot.context import AppContext
from support_bot.bot.handlers import admin, chat, handoff, orders, start
from support_bot.config import Settings, get_settings
from support_bot.db.session import init_db
from support_bot.logging import configure_logging
from support_bot.services.chat import ChatService
from support_bot.services.faq import FaqIndex
from support_bot.services.memory import ConversationMemory
from support_bot.services.orders import OrderService
from support_bot.services.ratelimit import RateLimiter

log = structlog.get_logger(__name__)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def build_context(settings: Settings) -> AppContext:
    chat_service = ChatService(
        ai=build_provider(settings),
        faq=FaqIndex.from_file(DATA_DIR / "faq.json"),
        orders=OrderService.from_file(DATA_DIR / "orders.json"),
        memory=ConversationMemory(),
        rate_limiter=RateLimiter(
            settings.rate_limit_messages, settings.rate_limit_window_seconds
        ),
        shop_name=settings.shop_name,
    )
    # session factory is replaced in run() after async DB init
    from support_bot.db.session import make_session_factory

    return AppContext(
        settings=settings,
        chat=chat_service,
        session_factory=make_session_factory(settings.database_url),
    )


async def run(settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    ctx = build_context(settings)
    ctx.session_factory = await init_db(settings.database_url)
    bot = Bot(token=settings.bot_token)
    ctx.bot = bot
    dispatcher = Dispatcher()
    dispatcher["ctx"] = ctx
    dispatcher.include_routers(
        start.router, orders.router, handoff.router, admin.router, chat.router
    )
    log.info("bot_starting", provider=settings.ai_provider, shop=settings.shop_name)
    await bot.delete_webhook(drop_pending_updates=True)
    await dispatcher.start_polling(bot)


def main() -> None:
    asyncio.run(run())
