""" /start and main-menu callbacks."""

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from support_bot.bot.context import AppContext
from support_bot.bot.keyboards import main_menu
from support_bot.bot.texts import t
from support_bot.db.repositories import UserRepository
from support_bot.services.language import Language

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, ctx: AppContext) -> None:
    user = message.from_user
    language = Language.FA if user and (user.language_code or "").startswith("fa") else Language.EN
    if user:
        async with ctx.session_factory() as session:
            await UserRepository(session).upsert(
                user.id, user.username, user.first_name, language.value
            )
    await message.answer(
        t("welcome", language, name=user.first_name if user else "", shop=ctx.settings.shop_name),
        reply_markup=main_menu(language),
    )


@router.callback_query(F.data.in_({"menu:faq", "menu:discount"}))
async def menu_faq(callback: CallbackQuery, ctx: AppContext) -> None:
    assert callback.message is not None and callback.from_user is not None
    question = "shipping and returns" if callback.data == "menu:faq" else "discount code"
    result = await ctx.chat.reply(callback.from_user.id, question)
    await callback.message.answer(result.text, reply_markup=main_menu(result.language))
    await callback.answer()
