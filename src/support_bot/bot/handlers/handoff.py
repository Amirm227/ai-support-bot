"""Human handoff: creates a ticket and notifies the support chat."""

import structlog
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from support_bot.bot.context import AppContext
from support_bot.bot.texts import t
from support_bot.db.repositories import TicketRepository, UserRepository
from support_bot.services.language import Language

log = structlog.get_logger(__name__)
router = Router(name="handoff")


async def _create_ticket(ctx: AppContext, user_id: int, username: str | None, name: str) -> int:
    async with ctx.session_factory() as session:
        await UserRepository(session).upsert(user_id, username, name, "en")
        ticket = await TicketRepository(session).create(
            user_id, summary=f"Handoff requested by {name} (@{username or '-'})"
        )
    chat_id = ctx.settings.handoff_chat_id
    if chat_id and ctx.bot is not None:
        await ctx.bot.send_message(
            chat_id,
            f"New support ticket #{ticket.id}\nUser: {name} (@{username or '-'}) id={user_id}",
        )
    log.info("ticket_created", ticket_id=ticket.id, user_id=user_id)
    return ticket.id


@router.callback_query(F.data == "menu:human")
async def handoff_callback(callback: CallbackQuery, ctx: AppContext) -> None:
    assert callback.message is not None
    user = callback.from_user
    ticket_id = await _create_ticket(ctx, user.id, user.username, user.first_name)
    await callback.message.answer(t("handoff_done", Language.EN, ticket_id=ticket_id))
    await callback.answer()


@router.message(Command("human"))
async def handoff_command(message: Message, ctx: AppContext) -> None:
    assert message.from_user is not None
    user = message.from_user
    ticket_id = await _create_ticket(ctx, user.id, user.username, user.first_name)
    await message.answer(t("handoff_done", Language.EN, ticket_id=ticket_id))
