"""Repository layer — handlers/services never write raw SQL."""

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from support_bot.db.models import Message, Ticket, User


@dataclass(frozen=True)
class Stats:
    users: int
    messages: int
    open_tickets: int


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def upsert(
        self, user_id: int, username: str | None, first_name: str, language: str
    ) -> User:
        user = await self._s.get(User, user_id)
        if user is None:
            user = User(id=user_id, username=username, first_name=first_name, language=language)
            self._s.add(user)
        else:
            user.username = username
            user.first_name = first_name
            user.language = language
            user.last_seen_at = datetime.now(UTC)
        await self._s.commit()
        return user

    async def all_ids(self) -> list[int]:
        result = await self._s.execute(select(User.id))
        return list(result.scalars().all())


class MessageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def add(self, user_id: int, role: str, content: str) -> None:
        self._s.add(Message(user_id=user_id, role=role, content=content))
        await self._s.commit()


class TicketRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def create(self, user_id: int, summary: str) -> Ticket:
        ticket = Ticket(user_id=user_id, summary=summary)
        self._s.add(ticket)
        await self._s.commit()
        await self._s.refresh(ticket)
        return ticket

    async def open_tickets(self, limit: int = 20) -> list[Ticket]:
        result = await self._s.execute(
            select(Ticket).where(Ticket.status == "open").order_by(Ticket.id).limit(limit)
        )
        return list(result.scalars().all())


async def collect_stats(session: AsyncSession) -> Stats:
    users = await session.scalar(select(func.count()).select_from(User)) or 0
    messages = await session.scalar(select(func.count()).select_from(Message)) or 0
    open_tickets = (
        await session.scalar(
            select(func.count()).select_from(Ticket).where(Ticket.status == "open")
        )
        or 0
    )
    return Stats(users=users, messages=messages, open_tickets=open_tickets)
