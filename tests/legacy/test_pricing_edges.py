import pytest

from legacy.pricing import calculate_order_total


def test_empty_local_order_costs_zero():
    assert calculate_order_total([], "regular", None, "local") == 0


@pytest.mark.parametrize(
    "ignored_item",
    [
        pytest.param({"price": 50, "quantity": 0}, id="zero-quantity"),
        pytest.param({"price": 50, "quantity": -1}, id="negative-quantity"),
        pytest.param({"price": -50, "quantity": 2}, id="negative-price"),
    ],
)
def test_nonpositive_lines_do_not_reduce_total(ignored_item):
    items = [{"price": 80, "quantity": 1}, ignored_item]

    assert calculate_order_total(items, "regular", None, "local") == 80


@pytest.mark.parametrize(("quantity", "expected"), [(9, 360), (10, 380)])
def test_bulk_discount_starts_at_ten_units(quantity, expected):
    items = [{"price": 40, "quantity": quantity}]

    assert calculate_order_total(items, "regular", None, "local") == expected


@pytest.mark.parametrize(
    ("customer_type", "price", "expected"),
    [
        ("regular", 500, 500),
        ("regular", 600, 570),
        ("regular", 1000, 950),
        ("regular", 1200, 1080),
        ("vip", 500, 500),
        ("vip", 600, 540),
        ("vip", 1000, 900),
        ("vip", 1200, 1020),
        ("staff", 500, 500),
        ("staff", 600, 510),
        ("staff", 1000, 850),
        ("staff", 1200, 960),
        ("guest", 1200, 1200),
    ],
)
def test_customer_discount_rates_and_strict_thresholds(customer_type, price, expected):
    items = [{"price": price, "quantity": 1}]

    assert calculate_order_total(items, customer_type, None, "local") == expected


def test_welcome_applies_after_customer_discount():
    items = [{"price": 520, "quantity": 1}]

    assert calculate_order_total(items, "vip", "WELCOME", "local") == 444.60


@pytest.mark.parametrize(("price", "expected"), [(300, 300), (301, 251)])
def test_spring_requires_total_above_three_hundred(price, expected):
    items = [{"price": price, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == expected


def test_unknown_promo_leaves_total_unchanged():
    items = [{"price": 350, "quantity": 1}]

    assert calculate_order_total(items, "regular", "OTHER", "local") == 350


@pytest.mark.parametrize(
    ("region", "price", "expected"),
    [
        ("national", 800, 860),
        ("national", 801, 801),
        ("international", 800, 950),
        ("international", 801, 901),
    ],
)
def test_delivery_discount_requires_total_above_eight_hundred(region, price, expected):
    items = [{"price": price, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, region) == expected


def test_delivery_threshold_uses_total_after_promo():
    items = [{"price": 840, "quantity": 1}]

    assert calculate_order_total(items, "guest", "WELCOME", "national") == 858


def test_order_total_is_rounded_to_two_decimal_places():
    items = [{"price": 10.123, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 10.12
