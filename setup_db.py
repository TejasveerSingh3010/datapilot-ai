"""
Creates a SQLite database with sample e-commerce data.
Run this once to initialize the database.
"""

import sqlite3
import random
from datetime import datetime, timedelta
import os

# Create data folder if it doesn't exist
os.makedirs("data", exist_ok=True)

DB_PATH = "data/ecommerce.db"

# Remove old database if it exists, for a clean rebuild
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# ---- Schema ----
cur.executescript("""
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    country TEXT,
    signup_date DATE,
    is_premium INTEGER DEFAULT 0
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL,
    stock INTEGER DEFAULT 0
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date DATE,
    status TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")

# ---- Seed data ----
random.seed(42)

# Customers
countries = [
    "India",
    "USA",
    "UK",
    "Germany",
    "Singapore",
    "Canada",
    "Australia"
]

first_names = [
    "Aarav",
    "Priya",
    "Rohan",
    "Anika",
    "Vikram",
    "Sneha",
    "John",
    "Sarah",
    "Michael",
    "Emma",
    "Hans",
    "Yuki",
    "Olivia",
    "Raj",
    "Maya"
]

last_names = [
    "Singh",
    "Sharma",
    "Patel",
    "Kumar",
    "Smith",
    "Johnson",
    "Mueller",
    "Tan",
    "Brown",
    "Garcia",
    "Wong",
    "Verma",
    "Chen",
    "Davis",
    "Wilson"
]

for i in range(1, 201):
    name = f"{random.choice(first_names)} {random.choice(last_names)}"
    email = f"user{i}@example.com"
    country = random.choice(countries)

    days_ago = random.randint(30, 1000)
    signup = (datetime.now() - timedelta(days=days_ago)).date()

    is_premium = 1 if random.random() < 0.2 else 0

    cur.execute(
        """
        INSERT INTO customers
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (i, name, email, country, signup, is_premium)
    )

# Products
products = [
    ("Laptop Pro 15", "Electronics", 1299.99),
    ("Wireless Mouse", "Electronics", 29.99),
    ("Mechanical Keyboard", "Electronics", 149.99),
    ("USB-C Hub", "Electronics", 49.99),
    ("4K Monitor", "Electronics", 399.99),
    ("Office Chair", "Furniture", 249.99),
    ("Standing Desk", "Furniture", 499.99),
    ("Desk Lamp", "Furniture", 39.99),
    ("Notebook Set", "Stationery", 14.99),
    ("Pen Pack", "Stationery", 9.99),
    ("Coffee Beans 1kg", "Food", 24.99),
    ("Green Tea Box", "Food", 19.99),
    ("Protein Powder", "Health", 59.99),
    ("Yoga Mat", "Health", 34.99),
    ("Running Shoes", "Apparel", 89.99),
    ("Cotton T-Shirt", "Apparel", 24.99),
    ("Denim Jeans", "Apparel", 69.99),
    ("Backpack", "Accessories", 79.99),
    ("Water Bottle", "Accessories", 19.99),
    ("Sunglasses", "Accessories", 129.99),
]

for i, (name, category, price) in enumerate(products, start=1):
    stock = random.randint(0, 500)

    cur.execute(
        """
        INSERT INTO products
        VALUES (?, ?, ?, ?, ?)
        """,
        (i, name, category, price, stock)
    )

# Orders + items
order_id = 1
item_id = 1

statuses = [
    "completed",
    "completed",
    "completed",
    "completed",
    "pending",
    "cancelled"
]

for _ in range(2000):

    cust_id = random.randint(1, 200)

    days_ago = random.randint(1, 730)
    order_date = (datetime.now() - timedelta(days=days_ago)).date()

    status = random.choice(statuses)

    cur.execute(
        """
        INSERT INTO orders
        VALUES (?, ?, ?, ?)
        """,
        (order_id, cust_id, order_date, status)
    )

    # 1-5 items per order
    num_items = random.randint(1, 5)

    for _ in range(num_items):

        prod_id = random.randint(1, len(products))
        qty = random.randint(1, 3)

        unit_price = products[prod_id - 1][2]

        cur.execute(
            """
            INSERT INTO order_items
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                item_id,
                order_id,
                prod_id,
                qty,
                unit_price
            )
        )

        item_id += 1

    order_id += 1

conn.commit()

# ---- Verify ----
print("Database created successfully.")

print(
    f"Customers: "
    f"{cur.execute('SELECT COUNT(*) FROM customers').fetchone()[0]}"
)

print(
    f"Products: "
    f"{cur.execute('SELECT COUNT(*) FROM products').fetchone()[0]}"
)

print(
    f"Orders: "
    f"{cur.execute('SELECT COUNT(*) FROM orders').fetchone()[0]}"
)

print(
    f"Items: "
    f"{cur.execute('SELECT COUNT(*) FROM order_items').fetchone()[0]}"
)

conn.close()