# Модуль расчета стоимости заказа ИС "OrderService"
from decimal import Decimal

VAT_RATE = Decimal("0.20")

def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидки и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. НДС 20% начисляется ПОСЛЕ применения скидки.
    3. Отрицательные цены товаров недопустимы (должно вызываться ValueError).
    """
    items = order.get("items", [])
    subtotal = Decimal("0")
    for item in items:
        price = Decimal(str(item["price"]))
        if price < 0:
            raise ValueError("Цена товара не может быть отрицательной")
        subtotal += price * Decimal(str(item["qty"]))

    taxable_amount = subtotal
    if subtotal > 5000:
        taxable_amount *= Decimal("0.90")

    total_with_vat = taxable_amount * (1 + VAT_RATE)
    return float(round(total_with_vat, 2))
