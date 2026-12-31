"""Inline keyboards (bilingual labels)."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from support_bot.services.language import Language

LABELS = {
    "track": {Language.EN: "Track my order", Language.FA: "پیگیری سفارش"},
    "faq": {Language.EN: "Shipping & returns", Language.FA: "ارسال و مرجوعی"},
    "human": {Language.EN: "Talk to a human", Language.FA: "صحبت با پشتیبانی"},
    "discount": {Language.EN: "Discount code", Language.FA: "کد تخفیف"},
}


def main_menu(language: Language = Language.EN) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for action in ("track", "faq", "discount", "human"):
        builder.button(text=LABELS[action][language], callback_data=f"menu:{action}")
    builder.adjust(2)
    return builder.as_markup()


def handoff_keyboard(language: Language = Language.EN) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=LABELS["human"][language], callback_data="menu:human")]
        ]
    )
