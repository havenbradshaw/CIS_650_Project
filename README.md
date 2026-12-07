# CIS_650_Project – Order System

A Streamlit app that moves a customer order from the salesperson, to the clerk, to the warehouse.
Data is stored in a local SQLite database.

## How to run

Requires Python 3.10 or newer.

```
cd CIS_650_Project
pip install -r requirements.txt
python -m streamlit run Order_System/main_streamlit.py
```

## How to use it

| Role | Pages (left menu) |
|---|---|
| Salesperson | **New Order** → **Add Items** → **Confirm and Send**; **Messages and Shared Files** shows "closed" messages and shared order files |
| Clerk | **Receive Order** → **Order File** (create files and file orders) → **Share Order File** |
| Warehouse | **Send Closed Message**: pick the shipped order, enter the ship date, and close it |

The **Home** page shows how many orders are at each status and lists all orders.

Order statuses: `DRAFT → CONFIRMED → SENT → RECEIVED → FILED → CLOSED`.

## Project structure

The code is split into layers. Each layer only calls the one below it:
screens → `services.py` → `repository.py` → `db.py`.

```
CIS_650_Project/
├── requirements.txt
└── Order_System/
    ├── main_streamlit.py   # Streamlit entry point: database setup and page navigation
    ├── app_pages/          # one Streamlit screen per user-story task
    ├── ui_helpers.py       # shared screen pieces: messages, confirm dialogs, tables
    ├── services.py         # business rules (order status steps, validation)
    ├── repository.py       # all SQL queries
    ├── db.py               # database connection and table setup
    ├── config.py           # settings: file paths, statuses, phone rules
    ├── security.py         # placeholder
    ├── main_api.py         # placeholder for a future API front end
    ├── main_gui.py         # placeholder for a future desktop front end
    ├── schema.sql          # table definitions
    ├── seed_data.sql       # demo salespeople and products
    └── order_system.db     # SQLite database (created on first run)
```

## User stories

1) As a salesperson, I want to successfully make a customer sale and record all their
information so that their orders are recorded correctly.
Tasks: (i) identify salesperson, (ii) identify customer name, address, phone, (iii) record
products and quantities ordered, (iv) confirm sale details, (v) send order to clerk

2) As a clerk, I want to be able to make and maintain an order file so that all the orders in
the system are kept track of and can be easily shared to the warehouse.
Tasks: (i) receive order from salesperson, (ii) create order record, (iii) create an order file, (iv)
add order to order file, (v) share order file with warehouse and salespeople

3) As a warehouse employee, I want to be able to send a 'closed' message to the
salesperson quickly when an order is shipped so that communication is efficient and the
billing is sent out accurately.
Tasks: (i) select shipped order, (ii) record ship date, (iii) update order status to "Closed,"
(iv) send "closed" message to salesperson
