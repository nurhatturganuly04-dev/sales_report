import csv
import json
import argparse
import math

from datetime import datetime
from pathlib import Path


def validate_row(row):

    try:
        datetime.strptime(row["date"], "%Y-%m-%d")
    except ValueError:
        raise ValueError("Қате дата")

    try:
        quantity = int(row["quantity"])
    except ValueError:
        raise ValueError("Quantity сан емес")

    if quantity < 0:
        raise ValueError("Quantity теріс")

    try:
        price = float(row["price"])
    except ValueError:
        raise ValueError("Price сан емес")

    if not math.isfinite(price):
        raise ValueError("Price жарамсыз")

    if price < 0:
        raise ValueError("Price теріс")

    return {
        "date": row["date"],
        "order_id": row["order_id"],
        "city": row["city"],
        "product": row["product"],
        "quantity": quantity,
        "price": price
    }



def read_csv_file(file_path):

    valid_rows = []
    errors = []

    with open(file_path, "r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file)

        for line_number, row in enumerate(reader, start=2):

            try:
                valid_row = validate_row(row)
                valid_rows.append(valid_row)

            except ValueError as error:
                errors.append(
                    f"Жол {line_number}: {error}"
                )

    return valid_rows, errors



def calculate_report(rows):

    total_revenue = 0
    orders = set()

    city_revenue = {}
    product_revenue = {}
    daily_revenue = {}

    for row in rows:

        revenue = row["quantity"] * row["price"]

        total_revenue += revenue

        orders.add(row["order_id"])

        city = row["city"]
        city_revenue[city] = city_revenue.get(city, 0) + revenue

        product = row["product"]
        product_revenue[product] = product_revenue.get(product, 0) + revenue

        date = row["date"]
        daily_revenue[date] = daily_revenue.get(date, 0) + revenue

    top_products = sorted(
        product_revenue.items(),
        key=lambda item: item[1],
        reverse=True
    )[:3]

    return {
        "total_revenue": total_revenue,
        "order_count": len(orders),
        "revenue_by_city": city_revenue,
        "top_3_products": [
            {"product": name, "revenue": revenue}
            for name, revenue in top_products
        ],
        "revenue_by_day": daily_revenue
    }


def write_json(data, output_path):

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def write_errors(errors):

    with open("errors.log", "w", encoding="utf-8") as file:

        for error in errors:
            file.write(error + "\n")


def main():

    parser = argparse.ArgumentParser(
        description="Sales report"
    )

    parser.add_argument("input", help="CSV файлының жолы")
    parser.add_argument("output", help="JSON файлының жолы")

    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.is_file():
        print("Қате: Кіріс файлы табылмады!")
        return 1

    
    output_path.parent.mkdir(parents=True, exist_ok=True)

    
    valid_rows, errors = read_csv_file(input_path)

    
    write_errors(errors)

    
    report = calculate_report(valid_rows)

    
    write_json(report, output_path)

    print("Есеп сәтті жасалды!")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
