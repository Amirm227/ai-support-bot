"""Order tracking against demo data (swap the repository for a real API)."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

_ORDER_CODE = re.compile(r"\b[A-Z]{2,4}-\d{3,}\b", re.IGNORECASE)


@dataclass(frozen=True)
class Order:
    code: str
    status: str
    items: str
    eta: str
    carrier: str = ""

    def describe(self, language: str) -> str:
        if language == "fa":
            return (
                f"سفارش {self.code}: {self.status}\n"
                f"اقلام: {self.items}\nزمان تحویل تقریبی: {self.eta}"
            )
        return (
            f"Order {self.code}: {self.status}\n"
            f"Items: {self.items}\nEstimated delivery: {self.eta}"
        )


class OrderService:
    def __init__(self, orders: list[Order]) -> None:
        self._by_code = {o.code.upper(): o for o in orders}

    @classmethod
    def from_file(cls, path: Path) -> "OrderService":
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls([Order(**item) for item in raw])

    def lookup(self, code: str) -> Order | None:
        return self._by_code.get(code.strip().upper())

    @staticmethod
    def extract_code(text: str) -> str | None:
        match = _ORDER_CODE.search(text)
        return match.group(0).upper() if match else None
