"""Order tracking: menu button + free-text order codes."""

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from support_bot.bot.context import AppContext
from support_bot.bot.texts import t
from support_bot.services.language import Language, detect_language

router = Router(name="orders")


@router.callback_query(F.data == "menu:track")
async def ask_code(callback: CallbackQuery) -> None:
    assert callback.message is not None
    await callback.message.answer(t("ask_order_code", Language.EN))
    await callback.answer()


@router.message(Command("track"))
async def cmd_track(message: Message, ctx: AppContext) -> None:
    assert message.from_user is not None
    result = await ctx.chat.reply(message.from_user.id, message.text or "")
    if result.source != "order":
        await message.answer(t("ask_order_code", detect_language(message.text or "")))
        return
    await message.answer(result.text)
