CREATE TABLE IF NOT EXISTS salesperson (
    salesperson_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customer (
    customer_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    address      TEXT NOT NULL,
    phone        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS product (
    product_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_file (
    order_file_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT NOT NULL,
    shared         INTEGER NOT NULL DEFAULT 0     -- 1 = shared with warehouse and salespeople
);

CREATE TABLE IF NOT EXISTS sales_order (
    order_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    salesperson_id  INTEGER NOT NULL REFERENCES salesperson(salesperson_id),
    customer_id     INTEGER NOT NULL REFERENCES customer(customer_id),
    status          TEXT NOT NULL DEFAULT 'DRAFT'
        CHECK (status IN ('DRAFT', 'CONFIRMED', 'SENT', 'RECEIVED', 'FILED', 'CLOSED')),
    order_file_id   INTEGER REFERENCES order_file(order_file_id)
);

CREATE TABLE IF NOT EXISTS order_item (
    order_id    INTEGER NOT NULL REFERENCES sales_order(order_id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES product(product_id),
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, product_id)
);

CREATE TABLE IF NOT EXISTS closed_message (
    message_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        INTEGER NOT NULL UNIQUE REFERENCES sales_order(order_id),
    salesperson_id  INTEGER NOT NULL REFERENCES salesperson(salesperson_id),
    sent_at         TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);