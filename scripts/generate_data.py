from __future__ import annotations
import argparse
import csv
import random
from pathlib import Path
from typing import List, Dict

from faker import Faker


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict]) -> None:
    with path.open("w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate(customers_n: int, products_n: int, orders_n: int, seed: int | None, out_dir: Path) -> None:
    fake = Faker()
    if seed is not None:
        Faker.seed(seed)
        random.seed(seed)
        fake.seed_instance(seed)

    # Customers
    customers = []
    for i in range(1, customers_n + 1):
        customers.append({
            'id': i,
            'name': fake.name(),
            'email': fake.unique.email(),
            'phone': fake.phone_number(),
            'city': fake.city(),
        })

    # Products
    categories = ['Electronics', 'Clothing', 'Home', 'Books', 'Toys', 'Beauty', 'Sports', 'Garden']
    products = []
    for i in range(1, products_n + 1):
        prod_name = f"{fake.word().title()} {fake.word().title()}"
        products.append({
            'id': i,
            'name': prod_name,
            'category': random.choice(categories),
            'price': f"{round(random.uniform(5.0, 799.0), 2):.2f}",
        })

    # Orders and Order Items
    orders = []
    order_items = []
    item_id = 1
    for order_id in range(1, orders_n + 1):
        customer_id = random.randint(1, customers_n)
        order_date = fake.date_between(start_date='-2y', end_date='today').isoformat()
        orders.append({
            'order_id': order_id,
            'customer_id': customer_id,
            'order_date': order_date,
        })

        # 1-5 items per order
        n_items = random.randint(1, 5)
        chosen_products = random.choices(range(1, products_n + 1), k=n_items)
        for pid in chosen_products:
            qty = random.randint(1, 5)
            order_items.append({
                'item_id': item_id,
                'order_id': order_id,
                'product_id': pid,
                'quantity': qty,
            })
            item_id += 1

    # Payments
    payments = []
    payment_methods = ['credit_card', 'paypal', 'bank_transfer', 'cash_on_delivery']
    statuses = ['paid', 'pending', 'failed', 'refunded']
    # Build product price lookup
    price_lookup = {int(p['id']): float(p['price']) for p in products}

    # Compute totals per order
    order_totals: Dict[int, float] = {}
    for oi in order_items:
        order_totals.setdefault(oi['order_id'], 0.0)
        order_totals[oi['order_id']] += price_lookup[oi['product_id']] * oi['quantity']

    for pid, order in enumerate(orders, start=1):
        order_id = order['order_id']
        total = round(order_totals.get(order_id, 0.0), 2)
        status = random.choices(statuses, weights=[80, 10, 5, 5], k=1)[0]
        payments.append({
            'payment_id': pid,
            'order_id': order_id,
            'amount': f"{total:.2f}",
            'payment_method': random.choice(payment_methods),
            'status': status,
        })

    # Ensure output directory
    ensure_dir(out_dir)

    # Write CSVs
    write_csv(out_dir / 'customers.csv', ['id', 'name', 'email', 'phone', 'city'], customers)
    write_csv(out_dir / 'products.csv', ['id', 'name', 'category', 'price'], products)
    write_csv(out_dir / 'orders.csv', ['order_id', 'customer_id', 'order_date'], orders)
    write_csv(out_dir / 'order_items.csv', ['item_id', 'order_id', 'product_id', 'quantity'], order_items)
    write_csv(out_dir / 'payments.csv', ['payment_id', 'order_id', 'amount', 'payment_method', 'status'], payments)

    print(f"Wrote: customers={len(customers)}, products={len(products)}, orders={len(orders)}, order_items={len(order_items)}, payments={len(payments)}")


def main() -> None:
    parser = argparse.ArgumentParser(description='Generate synthetic e-commerce CSV datasets')
    parser.add_argument('--customers', type=int, default=500, help='Number of customers')
    parser.add_argument('--products', type=int, default=200, help='Number of products')
    parser.add_argument('--orders', type=int, default=1000, help='Number of orders')
    parser.add_argument('--seed', type=int, default=None, help='Random seed for reproducibility')
    parser.add_argument('--out', type=str, default=None, help='Output data directory (defaults to ../data)')

    args = parser.parse_args()
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    out_dir = Path(args.out) if args.out else project_root / 'data'

    generate(args.customers, args.products, args.orders, args.seed, out_dir)


if __name__ == '__main__':
    main()
#!/usr/bin/env python3
"""Generate synthetic e-commerce CSV datasets using Faker.

Creates the following files in the repository `data/` folder:
- customers.csv (id, name, email, phone, city)
- products.csv (id, name, category, price)
- orders.csv (order_id, customer_id, order_date)
- order_items.csv (item_id, order_id, product_id, quantity)
- payments.csv (payment_id, order_id, amount, payment_method, status)

Run: python scripts/generate_data.py
Optionally pass --seed to make data deterministic.
"""
import csv
import os
import random
import argparse
from datetime import datetime, timedelta

from faker import Faker


def ensure_data_dir(path):
    os.makedirs(path, exist_ok=True)


def write_csv(path, fieldnames, rows):
    with open(path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def generate(customers_n=200, products_n=100, orders_n=500, seed=None):
    fake = Faker()
    if seed is not None:
        Faker.seed(seed)
        random.seed(seed)

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    data_dir = os.path.join(repo_root, 'data')
    ensure_data_dir(data_dir)

    # 1) Customers
    customers = []
    for i in range(1, customers_n + 1):
        profile = fake.simple_profile()
        customers.append({
            'id': i,
            'name': profile['name'],
            'email': profile['mail'],
            'phone': fake.phone_number(),
            'city': fake.city(),
        })

    write_csv(os.path.join(data_dir, 'customers.csv'), ['id', 'name', 'email', 'phone', 'city'], customers)

    # 2) Products
    categories = ['Electronics', 'Clothing', 'Books', 'Home', 'Toys', 'Sports', 'Beauty']
    products = []
    for i in range(1, products_n + 1):
        category = random.choice(categories)
        # Create descriptive product names
        name = f"{fake.word().capitalize()} {category[:-1] if category.endswith('s') else category}"
        price = round(random.uniform(5.0, 500.0), 2)
        products.append({
            'id': i,
            'name': name,
            'category': category,
            'price': price,
        })

    write_csv(os.path.join(data_dir, 'products.csv'), ['id', 'name', 'category', 'price'], products)

    # Create a map for product prices
    price_by_product = {p['id']: float(p['price']) for p in products}

    # 3) Orders
    orders = []
    order_items = []
    payments = []

    payment_methods = ['credit_card', 'debit_card', 'paypal', 'apple_pay', 'google_pay']
    payment_statuses = ['paid', 'pending', 'failed', 'refunded']

    start_date = datetime.now() - timedelta(days=365)

    item_id = 1
    for oid in range(1, orders_n + 1):
        customer_id = random.randint(1, customers_n)
        # random date in past year
        order_date = start_date + timedelta(days=random.randint(0, 365), seconds=random.randint(0, 86400))
        orders.append({
            'order_id': oid,
            'customer_id': customer_id,
            'order_date': order_date.isoformat(sep=' '),
        })

        # order items: 1-5 items per order
        items_count = random.randint(1, 5)
        total_amount = 0.0
        chosen_products = random.choices(range(1, products_n + 1), k=items_count)
        for pid in chosen_products:
            qty = random.randint(1, 5)
            price = price_by_product[pid]
            total_amount += price * qty
            order_items.append({
                'item_id': item_id,
                'order_id': oid,
                'product_id': pid,
                'quantity': qty,
            })
            item_id += 1

        # 4) Payments (one per order)
        method = random.choice(payment_methods)
        status = random.choices(payment_statuses, weights=[80, 10, 5, 5], k=1)[0]
        payments.append({
            'payment_id': oid,
            'order_id': oid,
            'amount': round(total_amount, 2),
            'payment_method': method,
            'status': status,
        })

    write_csv(os.path.join(data_dir, 'orders.csv'), ['order_id', 'customer_id', 'order_date'], orders)
    write_csv(os.path.join(data_dir, 'order_items.csv'), ['item_id', 'order_id', 'product_id', 'quantity'], order_items)
    write_csv(os.path.join(data_dir, 'payments.csv'), ['payment_id', 'order_id', 'amount', 'payment_method', 'status'], payments)

    # Summary
    print(f"Wrote {len(customers)} customers to {os.path.join(data_dir, 'customers.csv')}")
    print(f"Wrote {len(products)} products to {os.path.join(data_dir, 'products.csv')}")
    print(f"Wrote {len(orders)} orders to {os.path.join(data_dir, 'orders.csv')}")
    print(f"Wrote {len(order_items)} order_items to {os.path.join(data_dir, 'order_items.csv')}")
    print(f"Wrote {len(payments)} payments to {os.path.join(data_dir, 'payments.csv')}")


def main():
    parser = argparse.ArgumentParser(description='Generate synthetic e-commerce CSV datasets')
    parser.add_argument('--customers', type=int, default=200, help='Number of customers')
    parser.add_argument('--products', type=int, default=100, help='Number of products')
    parser.add_argument('--orders', type=int, default=500, help='Number of orders')
    parser.add_argument('--seed', type=int, default=None, help='Optional random seed for reproducible data')
    args = parser.parse_args()

    generate(customers_n=args.customers, products_n=args.products, orders_n=args.orders, seed=args.seed)


if __name__ == '__main__':
    main()
