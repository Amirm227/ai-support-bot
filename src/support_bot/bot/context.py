"""Shared runtime context injected into handlers via aiogram workflow data."""

from dataclasses import dataclass

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from support_bot.config import Settings
from support_bot.services.chat import ChatService


@dataclass
class AppContext:
    settings: Settings
    chat: ChatService
    session_factory: async_sessionmaker[AsyncSession]
    bot: Bot | None = None
