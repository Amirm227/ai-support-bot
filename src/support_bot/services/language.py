"""Lightweight EN/FA language detection based on script share."""

import re
from enum import StrEnum

_PERSIAN = re.compile(r"[\u0600-\u06FF]")
_LATIN = re.compile(r"[A-Za-z]")


class Language(StrEnum):
    EN = "en"
    FA = "fa"


def detect_language(text: str) -> Language:
    """Return FA when Persian/Arabic script dominates, otherwise EN."""
    fa = len(_PERSIAN.findall(text))
    en = len(_LATIN.findall(text))
    if fa == 0:
        return Language.EN
    return Language.FA if fa >= en * 0.5 else Language.EN
