"""Application settings, loaded from the environment / .env file."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = Field(min_length=10)
    ai_provider: Literal["gemini", "openai"] = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    admin_ids: list[int] = Field(default_factory=list)
    support_chat_id: int | None = None
    database_url: str = "sqlite+aiosqlite:///./support.db"
    shop_name: str = "Modino"
    rate_limit_messages: int = 20
    rate_limit_window_seconds: int = 60
    log_level: str = "INFO"

    @field_validator("admin_ids", mode="before")
    @classmethod
    def _parse_admin_ids(cls, value: object) -> object:
        if isinstance(value, str):
            return [int(part) for part in value.replace(",", " ").split() if part.strip()]
        return value

    @property
    def handoff_chat_id(self) -> int | None:
        return self.support_chat_id or (self.admin_ids[0] if self.admin_ids else None)

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_ids


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
