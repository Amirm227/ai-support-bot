"""Admin panel: /stats, /tickets, /broadcast (admin ids only)."""

import asyncio

import structlog
from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from support_bot.bot.context import AppContext
from support_bot.db.repositories import TicketRepository, UserRepository, collect_stats

log = structlog.get_logger(__name__)
router = Router(name="admin")


def _is_admin(message: Message, ctx: AppContext) -> bool:
    return bool(message.from_user and ctx.settings.is_admin(message.from_user.id))


@router.message(Command("stats"))
async def cmd_stats(message: Message, ctx: AppContext) -> None:
    if not _is_admin(message, ctx):
        return
    async with ctx.session_factory() as session:
        stats = await collect_stats(session)
    await message.answer(
        f"Users: {stats.users}\nMessages: {stats.messages}\nOpen tickets: {stats.open_tickets}"
    )


@router.message(Command("tickets"))
async def cmd_tickets(message: Message, ctx: AppContext) -> None:
    if not _is_admin(message, ctx):
        return
    async with ctx.session_factory() as session:
        tickets = await TicketRepository(session).open_tickets()
    if not tickets:
        await message.answer("No open tickets.")
        return
    lines = [f"#{tk.id} user={tk.user_id} - {tk.summary}" for tk in tickets]
    await message.answer("\n".join(lines))


@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, command: CommandObject, ctx: AppContext) -> None:
    if not _is_admin(message, ctx) or ctx.bot is None:
        return
    text = (command.args or "").strip()
    if not text:
        await message.answer("Usage: /broadcast <message>")
        return
    async with ctx.session_factory() as session:
        user_ids = await UserRepository(session).all_ids()
    sent = 0
    for user_id in user_ids:
        try:
            await ctx.bot.send_message(user_id, text)
            sent += 1
        except Exception as exc:  # blocked bot / deactivated account
            log.warning("broadcast_failed", user_id=user_id, error=str(exc))
        await asyncio.sleep(0.05)  # stay well under Telegram flood limits
    await message.answer(f"Broadcast sent to {sent}/{len(user_ids)} users.")
