"""database.py - database functions for the order system (SQLite)."""
import os
import sqlite3

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "order_system.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")
SEED_FILE = os.path.join(BASE_DIR, "seed_data.sql")


class OrderSystemError(Exception):
    """Raised when an action is not allowed. The message is written to be shown to the user."""


def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    connection = get_connection()
    with open(SCHEMA_FILE) as schema_file:
        connection.executescript(schema_file.read())
    # Databases created before ship_date was added need the column added to them
    columns = [row[1] for row in connection.execute("PRAGMA table_info(sales_order)")]
    if "ship_date" not in columns:
        connection.execute("ALTER TABLE sales_order ADD COLUMN ship_date TEXT")
    count = connection.execute("SELECT COUNT(*) FROM salesperson").fetchone()[0]
    if count == 0 and os.path.exists(SEED_FILE):
        with open(SEED_FILE) as seed_file:
            connection.executescript(seed_file.read())
    connection.commit()
    connection.close()
    print("Database initialized")


def _query(sql, params=()):
    connection = get_connection()
    try:
        return pd.read_sql_query(sql, connection, params=params)
    finally:
        connection.close()


def _execute(sql, params=()):
    """Runs one statement and commits. Returns (lastrowid, rowcount)."""
    connection = get_connection()
    try:
        cursor = connection.execute(sql, params)
        connection.commit()
        return cursor.lastrowid, cursor.rowcount
    finally:
        connection.close()


def _require_status(order_id, allowed_statuses, message):
    """Raises OrderSystemError if the order does not exist or is not in one of allowed_statuses."""
    row = _query("SELECT status FROM sales_order WHERE order_id = ?", (order_id,))
    if row.empty:
        raise OrderSystemError(f"Order {order_id} does not exist.")
    if row["status"].iloc[0] not in allowed_statuses:
        raise OrderSystemError(message)


def _change_status(order_id, from_status, to_status, message, extra_sql="", extra_params=()):
    """Moves an order from one status to the next. Raises OrderSystemError if the order
    is not at from_status (for example, it was already moved on another screen)."""
    _, changed = _execute(
        f"UPDATE sales_order SET status = ?{extra_sql} WHERE order_id = ? AND status = ?",
        (to_status, *extra_params, order_id, from_status))
    if changed == 0:
        raise OrderSystemError(message)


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
        SELECT p.name AS product_name, i.quantity, i.product_id
        FROM order_item i
        JOIN product p ON p.product_id = i.product_id
        WHERE i.order_id = ?
        ORDER BY p.name
        """, (order_id,))


def get_status_counts():
    """Number of orders at each status (statuses with no orders are left out)."""
    return _query("SELECT status, COUNT(*) AS orders FROM sales_order GROUP BY status")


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
    try:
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
        return order_id
    finally:
        connection.close()


def add_order_item(order_id, product_id, quantity):
    """Records a product and quantity. Adding the same product again adds to its quantity."""
    _require_status(order_id, ("DRAFT",), "Items can only be changed while the order is a draft.")
    _execute("""
        INSERT INTO order_item (order_id, product_id, quantity) VALUES (?, ?, ?)
        ON CONFLICT (order_id, product_id)
        DO UPDATE SET quantity = quantity + excluded.quantity
        """, (order_id, product_id, quantity))


def update_order_item(order_id, product_id, quantity):
    """Changes the quantity of an item already on the order."""
    _require_status(order_id, ("DRAFT",), "Items can only be changed while the order is a draft.")
    _execute("UPDATE order_item SET quantity = ? WHERE order_id = ? AND product_id = ?",
             (quantity, order_id, product_id))


def remove_order_item(order_id, product_id):
    _require_status(order_id, ("DRAFT",), "Items can only be changed while the order is a draft.")
    _execute("DELETE FROM order_item WHERE order_id = ? AND product_id = ?",
             (order_id, product_id))


def confirm_order(order_id):
    _require_status(order_id, ("DRAFT",), f"Order {order_id} is not a draft order.")
    if get_order_items(order_id).empty:
        raise OrderSystemError("Add at least one item before confirming the order.")
    _change_status(order_id, "DRAFT", "CONFIRMED", f"Order {order_id} is not a draft order.")


def return_to_draft(order_id):
    """Lets the salesperson edit a confirmed order again before it is sent."""
    _, changed = _execute(
        "UPDATE sales_order SET status = 'DRAFT' WHERE order_id = ? AND status = 'CONFIRMED'",
        (order_id,))
    if changed == 0:
        raise OrderSystemError(f"Order {order_id} can no longer be edited.")


def send_to_clerk(order_id):
    _change_status(order_id, "CONFIRMED", "SENT",
                   f"Order {order_id} must be confirmed before it is sent to the clerk.")


def cancel_order(order_id):
    """Deletes an order (and its items) that has not been sent to the clerk yet."""
    _, deleted = _execute(
        "DELETE FROM sales_order WHERE order_id = ? AND status IN ('DRAFT', 'CONFIRMED')",
        (order_id,))
    if deleted == 0:
        raise OrderSystemError(
            f"Order {order_id} has already been sent to the clerk and can no longer be cancelled.")


# Story 2: Clerk
def receive_order(order_id):
    """Receives the order from the salesperson and creates the order record."""
    _change_status(order_id, "SENT", "RECEIVED",
                   f"Order {order_id} has not been sent by a salesperson or was already received.")


def add_order_file(name):
    """Creates an order file. Returns order_file_id."""
    try:
        new_id, _ = _execute("INSERT INTO order_file (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        raise OrderSystemError(f"An order file named '{name}' already exists.") from None
    return new_id


def add_order_to_file(order_id, order_file_id):
    _change_status(order_id, "RECEIVED", "FILED",
                   f"Order {order_id} must be received before it is added to an order file.",
                   extra_sql=", order_file_id = ?", extra_params=(order_file_id,))


def share_order_file(order_file_id):
    """Shares the order file with the warehouse and salespeople."""
    _execute("UPDATE order_file SET shared = 1 WHERE order_file_id = ?", (order_file_id,))


def get_shared_file_orders():
    """Shared order files and the orders in them (what the warehouse and salespeople can see)."""
    return _query("""
        SELECT f.name AS order_file, o.order_id, o.status,
               s.name AS salesperson_name, c.name AS customer_name
        FROM order_file f
        LEFT JOIN sales_order o ON o.order_file_id = f.order_file_id
        LEFT JOIN salesperson s ON s.salesperson_id = o.salesperson_id
        LEFT JOIN customer c    ON c.customer_id = o.customer_id
        WHERE f.shared = 1
        ORDER BY f.name, o.order_id
        """)


# Story 3: Warehouse employee
def get_orders_ready_to_ship():
    """Filed orders whose order file has been shared with the warehouse."""
    return _query("""
        SELECT o.order_id, s.name AS salesperson_name, c.name AS customer_name,
               c.address, c.phone, f.name AS order_file
        FROM sales_order o
        JOIN salesperson s ON s.salesperson_id = o.salesperson_id
        JOIN customer c    ON c.customer_id = o.customer_id
        JOIN order_file f  ON f.order_file_id = o.order_file_id
        WHERE o.status = 'FILED' AND f.shared = 1
        ORDER BY o.order_id
        """)


def send_closed_message(order_id, ship_date):
    """Records the ship date, closes the order, and sends the 'closed' message to its salesperson."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT salesperson_id, status FROM sales_order WHERE order_id = ?",
            (order_id,)).fetchone()
        if row is None:
            raise OrderSystemError(f"Order {order_id} does not exist.")
        salesperson_id, status = row
        if status == "CLOSED":
            raise OrderSystemError(f"Order {order_id} is already closed.")
        if status != "FILED":
            raise OrderSystemError(f"Order {order_id} has not been added to an order file yet.")
        connection.execute("INSERT INTO closed_message (order_id, salesperson_id) VALUES (?, ?)",
                           (order_id, salesperson_id))
        connection.execute(
            "UPDATE sales_order SET status = 'CLOSED', ship_date = ? WHERE order_id = ?",
            (ship_date, order_id))
        connection.commit()
    finally:
        connection.close()


def get_closed_messages(salesperson_id):
    """The 'closed' messages a salesperson has received, newest first."""
    return _query("""
        SELECT m.order_id, c.name AS customer_name, o.ship_date, m.sent_at
        FROM closed_message m
        JOIN sales_order o ON o.order_id = m.order_id
        JOIN customer c    ON c.customer_id = o.customer_id
        WHERE m.salesperson_id = ?
        ORDER BY m.sent_at DESC
        """, (salesperson_id,))


if __name__ == "__main__":
    initialize_database()
