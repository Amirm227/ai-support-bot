from support_bot.services.faq import FaqIndex


def test_shipping_question_matches_shipping(faq: FaqIndex) -> None:
    matches = faq.search("how long does shipping take")
    assert matches and matches[0].entry.id == "shipping"


def test_persian_return_question(faq: FaqIndex) -> None:
    matches = faq.search("شرایط مرجوعی چیست")
    assert matches and matches[0].entry.id == "returns"


def test_discount_code(faq: FaqIndex) -> None:
    matches = faq.search("any discount code?")
    assert matches and "WELCOME10" in matches[0].entry.answer_en


def test_irrelevant_query_scores_low(faq: FaqIndex) -> None:
    assert faq.search("quantum physics homework") == []
