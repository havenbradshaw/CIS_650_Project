import pandas as pd

from Order_System import db


def _query(sql, params=()):
    """Runs a SELECT and returns the rows as a DataFrame."""
    connection = db.get_connection()
    try:
        return pd.read_sql_query(sql, connection, params=params)
    finally:
        connection.close()


def _execute(sql, params=()):
    """Runs one INSERT/UPDATE/DELETE and commits. Returns (new row id, rows changed)."""
    connection = db.get_connection()
    try:
        cursor = connection.execute(sql, params)
        connection.commit()
        return cursor.lastrowid, cursor.rowcount
    finally:
        connection.close()


# Salespeople, customers, products
def get_salespeople():
    return _query("SELECT * FROM salesperson ORDER BY name")


def get_products():
    return _query("SELECT * FROM product ORDER BY name")


def find_customer(name, address, phone):
    """Returns the customer_id of a customer with exactly these details, or None."""
    rows = _query("SELECT customer_id FROM customer WHERE name = ? AND address = ? AND phone = ?",
                  (name, address, phone))
    return None if rows.empty else int(rows["customer_id"].iloc[0])


def add_customer(name, address, phone):
    new_id, _ = _execute("INSERT INTO customer (name, address, phone) VALUES (?, ?, ?)",
                         (name, address, phone))
    return new_id


# Orders
def get_orders():
    return _query("""
        SELECT o.order_id, o.status, s.name AS salesperson_name,
               c.name AS customer_name, c.address, c.phone, f.name AS order_file
        FROM sales_order o
        JOIN salesperson s ON s.salesperson_id = o.salesperson_id
        JOIN customer c    ON c.customer_id = o.customer_id
        LEFT JOIN order_file f ON f.order_file_id = o.order_file_id
        ORDER BY o.order_id DESC
        """)


def get_order(order_id):
    """Returns the order's row as a dict, or None if it does not exist."""
    rows = _query("SELECT * FROM sales_order WHERE order_id = ?", (order_id,))
    return None if rows.empty else rows.iloc[0].to_dict()


def get_status_counts():
    return _query("SELECT status, COUNT(*) AS orders FROM sales_order GROUP BY status")


def add_order(salesperson_id, customer_id):
    new_id, _ = _execute("INSERT INTO sales_order (salesperson_id, customer_id) VALUES (?, ?)",
                         (salesperson_id, customer_id))
    return new_id


def update_order_status(order_id, from_status, to_status):
    """Changes the status only if the order is still at from_status. Returns rows changed."""
    _, changed = _execute(
        "UPDATE sales_order SET status = ? WHERE order_id = ? AND status = ?",
        (to_status, order_id, from_status))
    return changed


def delete_order(order_id, allowed_statuses):
    """Deletes the order (its items are deleted too) if its status is one of allowed_statuses.
    Returns rows deleted."""
    placeholders = ", ".join("?" for _ in allowed_statuses)
    _, deleted = _execute(
        f"DELETE FROM sales_order WHERE order_id = ? AND status IN ({placeholders})",
        (order_id, *allowed_statuses))
    return deleted


# Order items
def get_order_items(order_id):
    return _query("""
        SELECT p.name AS product_name, i.quantity, i.product_id
        FROM order_item i
        JOIN product p ON p.product_id = i.product_id
        WHERE i.order_id = ?
        ORDER BY p.name
        """, (order_id,))


def add_order_item(order_id, product_id, quantity):
    """Adds a product to the order. Adding the same product again adds to its quantity."""
    _execute("""
        INSERT INTO order_item (order_id, product_id, quantity) VALUES (?, ?, ?)
        ON CONFLICT (order_id, product_id)
        DO UPDATE SET quantity = quantity + excluded.quantity
        """, (order_id, product_id, quantity))


def update_order_item(order_id, product_id, quantity):
    _execute("UPDATE order_item SET quantity = ? WHERE order_id = ? AND product_id = ?",
             (quantity, order_id, product_id))


def delete_order_item(order_id, product_id):
    _execute("DELETE FROM order_item WHERE order_id = ? AND product_id = ?",
             (order_id, product_id))


# Order files
def get_order_files():
    return _query("""
        SELECT order_file_id, name,
               CASE WHEN shared = 1 THEN 'Yes' ELSE 'No' END AS shared
        FROM order_file
        ORDER BY order_file_id DESC
        """)


def add_order_file(name):
    """Raises sqlite3.IntegrityError if a file with this name already exists."""
    new_id, _ = _execute("INSERT INTO order_file (name) VALUES (?)", (name,))
    return new_id


def file_order(order_id, order_file_id, from_status):
    """Puts the order in the order file and marks it FILED, only if it is at from_status.
    Returns rows changed."""
    _, changed = _execute(
        "UPDATE sales_order SET order_file_id = ?, status = 'FILED' "
        "WHERE order_id = ? AND status = ?",
        (order_file_id, order_id, from_status))
    return changed


def share_order_file(order_file_id):
    _execute("UPDATE order_file SET shared = 1 WHERE order_file_id = ?", (order_file_id,))


def get_shared_file_orders():
    """Shared order files and the orders in them."""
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


# Shipping and closed messages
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


def close_order(order_id, salesperson_id, ship_date):
    """In one transaction: records the ship date, sets the status to CLOSED, and adds the
    'closed' message for the salesperson."""
    connection = db.get_connection()
    try:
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
