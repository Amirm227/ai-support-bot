from support_bot.services.language import Language, detect_language


def test_english() -> None:
    assert detect_language("Where is my order?") is Language.EN


def test_persian() -> None:
    assert detect_language("سفارش من کجاست؟") is Language.FA


def test_mixed_with_order_code() -> None:
    assert detect_language("سفارش MD-1001 کی می‌رسد؟") is Language.FA


def test_empty_defaults_english() -> None:
    assert detect_language("") is Language.EN
