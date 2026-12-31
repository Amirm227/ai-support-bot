from pathlib import Path

import pytest

from support_bot.services.faq import FaqIndex
from support_bot.services.orders import OrderService

DATA = Path(__file__).resolve().parent.parent / "src" / "support_bot" / "data"


@pytest.fixture
def faq() -> FaqIndex:
    return FaqIndex.from_file(DATA / "faq.json")


@pytest.fixture
def orders() -> OrderService:
    return OrderService.from_file(DATA / "orders.json")
