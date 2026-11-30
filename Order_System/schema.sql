PRAGMA foreign_keys = ON;

-- People
CREATE TABLE salesperson (
    salesperson_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL
);

CREATE TABLE clerk (
    clerk_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL
);

CREATE TABLE warehouse_employee (
    warehouse_employee_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name                   TEXT NOT NULL
);

CREATE TABLE customer (
    customer_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    address      TEXT NOT NULL,
    phone        TEXT NOT NULL
);

-- Products
CREATE TABLE product (
    product_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    unit_price  NUMERIC NOT NULL CHECK (unit_price >= 0)
);

-- Order file
CREATE TABLE order_file (
    order_file_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT NOT NULL,
    created_by     INTEGER NOT NULL REFERENCES clerk(clerk_id),
    created_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Orders
CREATE TABLE sales_order (
    order_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    salesperson_id      INTEGER NOT NULL REFERENCES salesperson(salesperson_id),  -- story 1(i)
    customer_id         INTEGER NOT NULL REFERENCES customer(customer_id),        -- story 1(ii)
    order_date          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status              TEXT NOT NULL DEFAULT 'DRAFT'
        CHECK (status IN ('DRAFT','CONFIRMED','SENT_TO_CLERK','FILED','SHIPPED','CLOSED')),
    confirmed_at        TEXT,                                                     -- story 1(iv)
    sent_to_clerk_at    TEXT,                                                     -- story 1(v)
    received_by_clerk   INTEGER REFERENCES clerk(clerk_id),                       -- story 2(i)
    received_at         TEXT,
    order_file_id       INTEGER REFERENCES order_file(order_file_id),             -- story 2(iv)
    added_to_file_at    TEXT,
    shipped_at          TEXT,
    closed_at           TEXT
);

CREATE TABLE order_item (                                                         -- story 1(iii)
    order_id    INTEGER NOT NULL REFERENCES sales_order(order_id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES product(product_id),
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_price  NUMERIC NOT NULL CHECK (unit_price >= 0),  -- price at time of sale
    PRIMARY KEY (order_id, product_id)
);


CREATE TABLE order_file_share (
    share_id               INTEGER PRIMARY KEY AUTOINCREMENT,
    order_file_id          INTEGER NOT NULL REFERENCES order_file(order_file_id),
    shared_by              INTEGER NOT NULL REFERENCES clerk(clerk_id),
    salesperson_id         INTEGER REFERENCES salesperson(salesperson_id),
    warehouse_employee_id  INTEGER REFERENCES warehouse_employee(warehouse_employee_id),
    shared_at              TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- exactly one recipient per row
    CHECK ((salesperson_id IS NOT NULL) + (warehouse_employee_id IS NOT NULL) = 1)
);


CREATE TABLE closed_message (
    message_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id               INTEGER NOT NULL UNIQUE REFERENCES sales_order(order_id),
    warehouse_employee_id  INTEGER NOT NULL REFERENCES warehouse_employee(warehouse_employee_id),
    salesperson_id         INTEGER NOT NULL REFERENCES salesperson(salesperson_id),
    sent_at                TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    read_at                TEXT
);