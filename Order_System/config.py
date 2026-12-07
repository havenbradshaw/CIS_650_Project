import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "order_system.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")
SEED_PATH = os.path.join(BASE_DIR, "seed_data.sql")

# Order statuses in workflow order, with the label shown to users
STATUSES = {
    "DRAFT": "Draft",
    "CONFIRMED": "Confirmed",
    "SENT": "Sent to clerk",
    "RECEIVED": "Received",
    "FILED": "Filed",
    "CLOSED": "Closed",
}

ROLES = ["Salesperson", "Clerk", "Warehouse"]

# Phone numbers: digits plus these separators, and this many digits
PHONE_ALLOWED_CHARACTERS = "0123456789()+.- "
PHONE_MIN_DIGITS = 7
PHONE_MAX_DIGITS = 15
