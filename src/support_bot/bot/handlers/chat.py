"""Free-text chat: typing indicator, persistence, handoff suggestion."""

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.types import Message

from support_bot.bot.context import AppContext
from support_bot.bot.keyboards import handoff_keyboard
from support_bot.db.repositories import MessageRepository, UserRepository

router = Router(name="chat")


@router.message(F.text)
async def handle_text(message: Message, ctx: AppContext) -> None:
    assert message.from_user is not None and message.text is not None
    user = message.from_user
    if ctx.bot is not None:
        await ctx.bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    result = await ctx.chat.reply(user.id, message.text)
    async with ctx.session_factory() as session:
        await UserRepository(session).upsert(
            user.id, user.username, user.first_name, result.language.value
        )
        repo = MessageRepository(session)
        await repo.add(user.id, "user", message.text)
        await repo.add(user.id, "assistant", result.text)
    markup = handoff_keyboard(result.language) if result.suggest_handoff else None
    await message.answer(result.text, reply_markup=markup)
