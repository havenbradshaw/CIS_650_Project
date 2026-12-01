"""database.py - database functions for the order system (SQLite)."""
import os
import sqlite3

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "order_system.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")
SEED_FILE = os.path.join(BASE_DIR, "seed_data.sql")


def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    connection = get_connection()
    with open(SCHEMA_FILE) as schema_file:
        connection.executescript(schema_file.read())
    count = connection.execute("SELECT COUNT(*) FROM salesperson").fetchone()[0]
    if count == 0 and os.path.exists(SEED_FILE):
        with open(SEED_FILE) as seed_file:
            connection.executescript(seed_file.read())
    connection.commit()
    connection.close()
    print("Database initialized")


def _query(sql, params=()):
    connection = get_connection()
    dataframe = pd.read_sql_query(sql, connection, params=params)
    connection.close()
    return dataframe


def _execute(sql, params=()):
    connection = get_connection()
    cursor = connection.execute(sql, params)
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return new_id


# Lookups
def get_all_salespeople():
    return _query("SELECT * FROM salesperson ORDER BY name")


def get_all_products():
    return _query("SELECT * FROM product ORDER BY name")


def get_all_orders():
    return _query("""
        SELECT o.order_id, o.status, s.name AS salesperson_name,
               c.name AS customer_name, c.address, c.phone, f.name AS order_file
        FROM sales_order o
        JOIN salesperson s ON s.salesperson_id = o.salesperson_id
        JOIN customer c    ON c.customer_id = o.customer_id
        LEFT JOIN order_file f ON f.order_file_id = o.order_file_id
        ORDER BY o.order_id DESC
        """)


def get_order_items(order_id):
    return _query("""
        SELECT p.name AS product_name, i.quantity
        FROM order_item i
        JOIN product p ON p.product_id = i.product_id
        WHERE i.order_id = ?
        ORDER BY p.name
        """, (order_id,))


def get_all_order_files():
    return _query("""
        SELECT order_file_id, name,
               CASE WHEN shared = 1 THEN 'Yes' ELSE 'No' END AS shared
        FROM order_file
        ORDER BY order_file_id DESC
        """)


# Story 1: Salesperson
def add_order(salesperson_id, customer_name, address, phone):
    """Identifies the salesperson and customer, and starts the order. Returns order_id."""
    connection = get_connection()
    row = connection.execute(
        "SELECT customer_id FROM customer WHERE name = ? AND address = ? AND phone = ?",
        (customer_name, address, phone)).fetchone()
    if row:
        customer_id = row[0]
    else:
        customer_id = connection.execute(
            "INSERT INTO customer (name, address, phone) VALUES (?, ?, ?)",
            (customer_name, address, phone)).lastrowid
    order_id = connection.execute(
        "INSERT INTO sales_order (salesperson_id, customer_id) VALUES (?, ?)",
        (salesperson_id, customer_id)).lastrowid
    connection.commit()
    connection.close()
    return order_id


def add_order_item(order_id, product_id, quantity):
    """Records a product and quantity. Adding the same product again adds to its quantity."""
    _execute("""
        INSERT INTO order_item (order_id, product_id, quantity) VALUES (?, ?, ?)
        ON CONFLICT (order_id, product_id)
        DO UPDATE SET quantity = quantity + excluded.quantity
        """, (order_id, product_id, quantity))


def confirm_order(order_id):
    _execute("UPDATE sales_order SET status = 'CONFIRMED' WHERE order_id = ?", (order_id,))


def send_to_clerk(order_id):
    _execute("UPDATE sales_order SET status = 'SENT' WHERE order_id = ?", (order_id,))


# Story 2: Clerk
def receive_order(order_id):
    """Receives the order from the salesperson and creates the order record."""
    _execute("UPDATE sales_order SET status = 'RECEIVED' WHERE order_id = ?", (order_id,))


def add_order_file(name):
    """Creates an order file. Returns order_file_id."""
    return _execute("INSERT INTO order_file (name) VALUES (?)", (name,))


def add_order_to_file(order_id, order_file_id):
    _execute("UPDATE sales_order SET order_file_id = ?, status = 'FILED' WHERE order_id = ?",
             (order_file_id, order_id))


def share_order_file(order_file_id):
    """Shares the order file with the warehouse and salespeople."""
    _execute("UPDATE order_file SET shared = 1 WHERE order_file_id = ?", (order_file_id,))


# Story 3: Warehouse employee
def send_closed_message(order_id):
    """Sends the 'closed' message to the order's salesperson and closes the order."""
    connection = get_connection()
    salesperson_id = connection.execute(
        "SELECT salesperson_id FROM sales_order WHERE order_id = ?", (order_id,)).fetchone()[0]
    connection.execute("INSERT INTO closed_message (order_id, salesperson_id) VALUES (?, ?)",
                       (order_id, salesperson_id))
    connection.execute("UPDATE sales_order SET status = 'CLOSED' WHERE order_id = ?", (order_id,))
    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
