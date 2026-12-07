import sqlite3
from datetime import date

from Order_System import config, repository


class OrderSystemError(ValueError):
    """Raised when an action breaks a rule. The message is written to be shown to the user."""


def _require_status(order_id, allowed_statuses, message):
    """Returns the order, or raises OrderSystemError if it does not exist or is not at
    one of allowed_statuses."""
    order = repository.get_order(order_id)
    if order is None:
        raise OrderSystemError(f"Order {order_id} does not exist.")
    if order["status"] not in allowed_statuses:
        raise OrderSystemError(message)
    return order


def _move_order(order_id, from_status, to_status, message):
    """Moves an order to the next status. Raises OrderSystemError if it is not at from_status
    (for example, someone already moved it on another screen)."""
    if repository.update_order_status(order_id, from_status, to_status) == 0:
        raise OrderSystemError(message)


# Lists for the screens
def list_salespeople():
    return repository.get_salespeople()


def list_products():
    return repository.get_products()


def list_orders(statuses=None):
    """All orders, or only those whose status is in statuses."""
    orders = repository.get_orders()
    if statuses:
        orders = orders[orders["status"].isin(statuses)].reset_index(drop=True)
    return orders


def list_order_items(order_id):
    return repository.get_order_items(order_id)


def list_order_files():
    return repository.get_order_files()


def status_counts():
    """Number of orders at each status, as {status: count}, including statuses with none."""
    counts = repository.get_status_counts()
    found = dict(zip(counts["status"], counts["orders"].astype(int)))
    return {status: found.get(status, 0) for status in config.STATUSES}


# Story 1: Salesperson
def validate_customer_details(customer_name, address, phone):
    """Returns a list of problems with the customer details (empty if they are fine)."""
    errors = []
    if not customer_name.strip():
        errors.append("Customer name is required.")
    if not address.strip():
        errors.append("Address is required.")
    phone = phone.strip()
    digit_count = sum(character.isdigit() for character in phone)
    if not phone:
        errors.append("Phone is required.")
    elif (any(character not in config.PHONE_ALLOWED_CHARACTERS for character in phone)
          or not config.PHONE_MIN_DIGITS <= digit_count <= config.PHONE_MAX_DIGITS):
        errors.append(f"Phone must have {config.PHONE_MIN_DIGITS} to {config.PHONE_MAX_DIGITS} "
                      "digits and may only contain digits, spaces, dashes, dots, "
                      "parentheses, or +.")
    return errors


def start_order(salesperson_id, customer_name, address, phone):
    """Identifies the salesperson and customer, and starts a draft order. Returns order_id."""
    errors = validate_customer_details(customer_name, address, phone)
    if errors:
        raise OrderSystemError(" ".join(errors))
    customer_name, address, phone = customer_name.strip(), address.strip(), phone.strip()
    customer_id = repository.find_customer(customer_name, address, phone)
    if customer_id is None:
        customer_id = repository.add_customer(customer_name, address, phone)
    return repository.add_order(salesperson_id, customer_id)


def _check_editable(order_id, quantity=1):
    _require_status(order_id, ("DRAFT",), "Items can only be changed while the order is a draft.")
    if quantity < 1:
        raise OrderSystemError("Quantity must be at least 1.")


def add_item(order_id, product_id, quantity):
    _check_editable(order_id, quantity)
    repository.add_order_item(order_id, product_id, quantity)


def change_item_quantity(order_id, product_id, quantity):
    _check_editable(order_id, quantity)
    repository.update_order_item(order_id, product_id, quantity)


def remove_item(order_id, product_id):
    _check_editable(order_id)
    repository.delete_order_item(order_id, product_id)


def confirm_order(order_id):
    _require_status(order_id, ("DRAFT",), f"Order {order_id} is not a draft order.")
    if repository.get_order_items(order_id).empty:
        raise OrderSystemError("Add at least one item before confirming the order.")
    _move_order(order_id, "DRAFT", "CONFIRMED", f"Order {order_id} is not a draft order.")


def return_to_draft(order_id):
    """Lets the salesperson edit a confirmed order again before it is sent."""
    _move_order(order_id, "CONFIRMED", "DRAFT", f"Order {order_id} can no longer be edited.")


def send_to_clerk(order_id):
    _move_order(order_id, "CONFIRMED", "SENT",
                f"Order {order_id} must be confirmed before it is sent to the clerk.")


def cancel_order(order_id):
    """Deletes an order that has not been sent to the clerk yet."""
    if repository.delete_order(order_id, ("DRAFT", "CONFIRMED")) == 0:
        raise OrderSystemError(
            f"Order {order_id} has already been sent to the clerk and can no longer be cancelled.")


# Story 2: Clerk
def receive_order(order_id):
    """Receives the order from the salesperson and creates the order record."""
    _move_order(order_id, "SENT", "RECEIVED",
                f"Order {order_id} has not been sent by a salesperson or was already received.")


def create_order_file(name):
    """Creates an order file. Returns order_file_id."""
    name = name.strip()
    if not name:
        raise OrderSystemError("Order file name is required.")
    try:
        return repository.add_order_file(name)
    except sqlite3.IntegrityError:
        raise OrderSystemError(f"An order file named '{name}' already exists.") from None


def add_order_to_file(order_id, order_file_id):
    if repository.file_order(order_id, order_file_id, "RECEIVED") == 0:
        raise OrderSystemError(
            f"Order {order_id} must be received before it is added to an order file.")


def share_order_file(order_file_id):
    """Shares the order file with the warehouse and salespeople."""
    repository.share_order_file(order_file_id)


def list_shared_file_orders():
    return repository.get_shared_file_orders()


# Story 3: Warehouse employee
def list_orders_ready_to_ship():
    return repository.get_orders_ready_to_ship()


def close_order(order_id, ship_date):
    """Records the ship date, sets the order to CLOSED, and sends the 'closed' message to
    the order's salesperson."""
    if ship_date > date.today():
        raise OrderSystemError("The ship date cannot be in the future.")
    order = repository.get_order(order_id)
    if order is None:
        raise OrderSystemError(f"Order {order_id} does not exist.")
    if order["status"] == "CLOSED":
        raise OrderSystemError(f"Order {order_id} is already closed.")
    if order["status"] != "FILED":
        raise OrderSystemError(f"Order {order_id} has not been added to an order file yet.")
    repository.close_order(order_id, int(order["salesperson_id"]), ship_date.isoformat())


def list_closed_messages(salesperson_id):
    return repository.get_closed_messages(salesperson_id)
