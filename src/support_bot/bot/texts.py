"""All user-facing strings in one place (EN/FA)."""

from support_bot.services.language import Language

TEXTS: dict[str, dict[Language, str]] = {
    "welcome": {
        Language.EN: (
            "Hi {name}! I am the {shop} support assistant. Ask me about orders, "
            "shipping, returns or sizing - or pick an option below."
        ),
        Language.FA: (
            "سلام {name}! من دستیار پشتیبانی {shop} هستم. درباره سفارش، ارسال، "
            "مرجوعی یا سایز بپرسید یا یکی از گزینه‌ها را انتخاب کنید."
        ),
    },
    "rate_limited": {
        Language.EN: "You are sending messages too fast. Please wait a few seconds and try again.",
        Language.FA: "پیام‌هایتان خیلی سریع ارسال می‌شود؛ چند ثانیه صبر کنید و دوباره تلاش کنید.",
    },
    "ai_down": {
        Language.EN: (
            "I could not reach the AI service just now. You can try again in a minute, "
            "or tap 'Talk to a human' and our team will help."
        ),
        Language.FA: (
            "الان به سرویس هوش مصنوعی دسترسی ندارم. یک دقیقه دیگر دوباره تلاش کنید "
            "یا گزینه «صحبت با پشتیبانی» را بزنید."
        ),
    },
    "handoff_done": {
        Language.EN: (
            "Done - ticket #{ticket_id} was sent to our team. "
            "A human agent will reply here soon."
        ),
        Language.FA: "انجام شد؛ تیکت #{ticket_id} برای تیم پشتیبانی ارسال شد و به‌زودی پاسخ می‌دهند.",
    },
    "ask_order_code": {
        Language.EN: "Please send your order code, for example MD-1001.",
        Language.FA: "لطفاً کد سفارش را بفرستید، مثلاً MD-1001.",
    },
    "order_not_found": {
        Language.EN: "I could not find order {code}. Please double-check the code.",
        Language.FA: "سفارش {code} پیدا نشد؛ لطفاً کد را بررسی کنید.",
    },
}


def t(key: str, language: Language, **kwargs: object) -> str:
    return TEXTS[key][language].format(**kwargs)
