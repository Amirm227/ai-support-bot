from support_bot.services.orders import OrderService


def test_lookup_known_order(orders: OrderService) -> None:
    order = orders.lookup("md-1001")
    assert order is not None and "delivery" in order.status


def test_lookup_unknown_order(orders: OrderService) -> None:
    assert orders.lookup("MD-9999") is None


def test_extract_code_from_sentence() -> None:
    assert OrderService.extract_code("where is order MD-1002 please") == "MD-1002"
    assert OrderService.extract_code("no code here") is None
