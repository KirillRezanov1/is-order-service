# Точка входа ИС "OrderService"
import json
from pathlib import Path

from services.exporter import generate_revenue_report

def main():
    orders_path = Path(__file__).resolve().parent / "data" / "orders.json"
    with orders_path.open(encoding="utf-8") as orders_file:
        orders = json.load(orders_file)

    report = generate_revenue_report(orders)
    print("Сводный отчет по выручке:", report)

if __name__ == "__main__":
    main()
