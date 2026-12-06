# Модуль расчета стоимости заказа ИС "OrderService"
from decimal import Decimal

VAT_RATE = Decimal("0.20")

def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидок и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. НДС 20% начисляется ПОСЛЕ применения скидки.
    3. Отрицательные цены товаров недопустимы (должно вызываться ValueError).
    4. PROMO2026 дает дополнительную скидку 15% от суммы товаров от 10000 руб.
    """
    items = order.get("items", [])
    subtotal = Decimal("0")
    for item in items:
        price = Decimal(str(item["price"]))
        if price < 0:
            raise ValueError("Цена товара не может быть отрицательной")
        subtotal += price * Decimal(str(item["qty"]))

    discount_rate = Decimal("0.10") if subtotal > 5000 else Decimal("0")
    if order.get("promo") == "PROMO2026" and subtotal >= 10000:
        discount_rate += Decimal("0.15")

    taxable_amount = subtotal * (1 - discount_rate)
    total_with_vat = taxable_amount * (1 + VAT_RATE)
    return float(round(total_with_vat, 2))
