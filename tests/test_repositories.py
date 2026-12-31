import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from support_bot.db.models import Base
from support_bot.db.repositories import (
    MessageRepository,
    TicketRepository,
    UserRepository,
    collect_stats,
)


@pytest.fixture
async def session_factory():  # type: ignore[no-untyped-def]
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


async def test_user_message_ticket_flow(session_factory) -> None:  # type: ignore[no-untyped-def]
    async with session_factory() as session:
        users = UserRepository(session)
        await users.upsert(42, "amir", "Amir", "fa")
        await users.upsert(42, "amir2", "Amir", "fa")  # update, not duplicate
        assert await users.all_ids() == [42]
        await MessageRepository(session).add(42, "user", "hello")
        ticket = await TicketRepository(session).create(42, "needs help")
        assert ticket.id == 1 and ticket.status == "open"
        stats = await collect_stats(session)
        assert (stats.users, stats.messages, stats.open_tickets) == (1, 1, 1)
