"""Розрахунок вартості замовлення."""

BULK_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05
HIGH_CUSTOMER_DISCOUNT_THRESHOLD = 1000
LOW_CUSTOMER_DISCOUNT_THRESHOLD = 500
# У кожному рядку вказано тип клієнта, ставку для суми понад 1000 і ставку для суми понад 500.
CUSTOMER_DISCOUNT_RATES = (
    ("regular", 0.10, 0.05),
    ("vip", 0.15, 0.10),
    ("staff", 0.20, 0.15),
)
WELCOME_DISCOUNT_RATE = 0.05
SPRING_DISCOUNT_THRESHOLD = 300
SPRING_DISCOUNT_AMOUNT = 50
DELIVERY_DISCOUNT_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DELIVERY_FEE = 150
DISCOUNTED_INTERNATIONAL_DELIVERY_FEE = 100


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if not (quantity > 0 and item["price"] > 0):
            continue

        line = item["price"] * quantity
        if quantity >= BULK_QUANTITY:
            line = line - line * BULK_DISCOUNT_RATE
        total = total + line

    total = _apply_customer_discount(total, customer_type)
    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING" and total > SPRING_DISCOUNT_THRESHOLD:
        total = total - SPRING_DISCOUNT_AMOUNT

    total = total + _delivery_fee(total, region)
    if total < 0:
        total = 0
    return round(total, 2)


def _apply_customer_discount(total, customer_type):
    for eligible_type, high_rate, low_rate in CUSTOMER_DISCOUNT_RATES:
        if not customer_type == eligible_type:
            continue
        if total > HIGH_CUSTOMER_DISCOUNT_THRESHOLD:
            return total - total * high_rate
        if total > LOW_CUSTOMER_DISCOUNT_THRESHOLD:
            return total - total * low_rate
        break
    return total


def _delivery_fee(total_after_discounts, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total_after_discounts > DELIVERY_DISCOUNT_THRESHOLD else NATIONAL_DELIVERY_FEE
    if total_after_discounts > DELIVERY_DISCOUNT_THRESHOLD:
        return DISCOUNTED_INTERNATIONAL_DELIVERY_FEE
    return INTERNATIONAL_DELIVERY_FEE
