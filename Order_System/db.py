import os
import sqlite3

import Order_System.config as config


def get_connection():
    connection = sqlite3.connect(config.DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Creates the tables, and loads the demo data into an empty database."""
    connection = get_connection()
    try:
        with open(config.SCHEMA_PATH) as schema_file:
            connection.executescript(schema_file.read())
        # Databases created before ship_date was added need the column added to them
        columns = [row[1] for row in connection.execute("PRAGMA table_info(sales_order)")]
        if "ship_date" not in columns:
            connection.execute("ALTER TABLE sales_order ADD COLUMN ship_date TEXT")
        count = connection.execute("SELECT COUNT(*) FROM salesperson").fetchone()[0]
        if count == 0 and os.path.exists(config.SEED_PATH):
            with open(config.SEED_PATH) as seed_file:
                connection.executescript(seed_file.read())
        connection.commit()
    finally:
        connection.close()
    print("Database initialized")


if __name__ == "__main__":
    init_db()
