from __future__ import annotations
import argparse
import csv
import sqlite3
from pathlib import Path
import os
from typing import Iterable


def create_tables(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE,
        phone TEXT,
        city TEXT
    );

    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price REAL
    );

    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        order_date TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id)
    );

    CREATE TABLE IF NOT EXISTS order_items (
        item_id INTEGER PRIMARY KEY,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        FOREIGN KEY(order_id) REFERENCES orders(order_id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );

    CREATE TABLE IF NOT EXISTS payments (
        payment_id INTEGER PRIMARY KEY,
        order_id INTEGER,
        amount REAL,
        payment_method TEXT,
        status TEXT,
        FOREIGN KEY(order_id) REFERENCES orders(order_id)
    );
    """)
    conn.commit()


def read_csv_rows(path: Path) -> Iterable[dict]:
    with path.open('r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def insert_rows(conn: sqlite3.Connection, table: str, columns: list[str], rows: Iterable[dict]) -> int:
    cur = conn.cursor()
    placeholders = ','.join('?' for _ in columns)
    sql = f"INSERT OR REPLACE INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
    values = []
    for r in rows:
        # align values in order of columns
        values.append(tuple(r.get(c, None) for c in columns))
    if values:
        cur.executemany(sql, values)
        conn.commit()
    return len(values)


def load_all(data_dir: Path, db_path: Path) -> None:
    data_dir = data_dir.resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        # keep existing DB but we will overwrite contents by dropping tables
        pass

    conn = sqlite3.connect(str(db_path))
    try:
        create_tables(conn)

        # customers.csv (id, name, email, phone, city)
        cust_file = data_dir / 'customers.csv'
        if cust_file.exists():
            n_customers = insert_rows(conn, 'customers', ['id', 'name', 'email', 'phone', 'city'], read_csv_rows(cust_file))
        else:
            n_customers = 0

        # products.csv (id, name, category, price)
        prod_file = data_dir / 'products.csv'
        if prod_file.exists():
            # ensure price is numeric
            def prod_rows():
                for r in read_csv_rows(prod_file):
                    r['price'] = float(r['price']) if r.get('price') not in (None, '') else None
                    yield r

            n_products = insert_rows(conn, 'products', ['id', 'name', 'category', 'price'], prod_rows())
        else:
            n_products = 0

        # orders.csv (order_id, customer_id, order_date)
        orders_file = data_dir / 'orders.csv'
        if orders_file.exists():
            n_orders = insert_rows(conn, 'orders', ['order_id', 'customer_id', 'order_date'], read_csv_rows(orders_file))
        else:
            n_orders = 0

        # order_items.csv (item_id, order_id, product_id, quantity)
        items_file = data_dir / 'order_items.csv'
        if items_file.exists():
            # cast ints
            def items_rows():
                for r in read_csv_rows(items_file):
                    for k in ('item_id', 'order_id', 'product_id', 'quantity'):
                        if r.get(k) is not None and r[k] != '':
                            r[k] = int(r[k])
                    yield r

            n_items = insert_rows(conn, 'order_items', ['item_id', 'order_id', 'product_id', 'quantity'], items_rows())
        else:
            n_items = 0

        # payments.csv (payment_id, order_id, amount, payment_method, status)
        payments_file = data_dir / 'payments.csv'
        if payments_file.exists():
            def payments_rows():
                for r in read_csv_rows(payments_file):
                    r['amount'] = float(r['amount']) if r.get('amount') not in (None, '') else None
                    yield r

            n_payments = insert_rows(conn, 'payments', ['payment_id', 'order_id', 'amount', 'payment_method', 'status'], payments_rows())
        else:
            n_payments = 0

        # Print summary from DB counts (sanity check)
        cur = conn.cursor()
        def count(table: str) -> int:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            return cur.fetchone()[0]

        print(f"Loaded to {db_path}")
        print(f"customers: {count('customers')}")
        print(f"products: {count('products')}")
        print(f"orders: {count('orders')}")
        print(f"order_items: {count('order_items')}")
        print(f"payments: {count('payments')}")

    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description='Load CSV datasets into a SQLite database')
    parser.add_argument('--data', type=str, default=None, help='Path to data directory (defaults to ../data)')
    parser.add_argument('--db', type=str, default=None, help='Path to sqlite DB file (defaults to database/ecom.db)')
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    data_dir = Path(args.data) if args.data else project_root / 'data'
    db_path = Path(args.db) if args.db else project_root / 'database' / 'ecom.db'

    load_all(data_dir, db_path)


if __name__ == '__main__':
    main()
