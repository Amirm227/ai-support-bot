from support_bot.config import Settings


def test_admin_ids_parsing() -> None:
    settings = Settings(bot_token="1234567890:abc", admin_ids="111, 222")  # type: ignore[arg-type]
    assert settings.admin_ids == [111, 222]
    assert settings.is_admin(111) and not settings.is_admin(333)
    assert settings.handoff_chat_id == 111
