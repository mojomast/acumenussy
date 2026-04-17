"""Tests for module_a — simple unit tests."""


def test_calculate_price_basic():
    from src.module_a import calculate_price
    assert calculate_price(5, 10.0) == 50.0


def test_calculate_price_zero_quantity():
    from src.module_a import calculate_price
    assert calculate_price(0, 10.0) == 0.0


def test_apply_discount_normal():
    from src.module_a import apply_discount
    assert apply_discount(100.0, 20.0) == 80.0


def test_apply_discount_negative():
    from src.module_a import apply_discount
    assert apply_discount(100.0, -10.0) == 100.0


def test_apply_discount_over_100():
    from src.module_a import apply_discount
    assert apply_discount(100.0, 150.0) == 0.0


def test_format_currency():
    from src.module_a import format_currency
    assert format_currency(42.5) == "$42.50"
