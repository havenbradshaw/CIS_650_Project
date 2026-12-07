"""ui_helpers.py - UI pieces shared by the pages: success/error messages,
confirmation dialogs, page links, and tables with readable column names."""
import sqlite3

import streamlit as st

from Order_System.Database.database import OrderSystemError

FLASH_KEY = "flash_message"

# Readable table headers for the database column names (None hides the column)
COLUMN_LABELS = {
    "order_id": "Order ID",
    "status": "Status",
    "salesperson_name": "Salesperson",
    "customer_name": "Customer",
    "address": "Address",
    "phone": "Phone",
    "order_file": "Order File",
    "order_file_id": "File ID",
    "name": "File Name",
    "shared": "Shared",
    "product_name": "Product",
    "quantity": "Quantity",
    "product_id": None,
    "ship_date": "Ship Date",
    "sent_at": "Message Sent",
}


def _column_config(dataframe):
    return {column: COLUMN_LABELS[column] for column in dataframe.columns
            if column in COLUMN_LABELS}


def show_table(dataframe):
    """Shows a read-only table with readable column names."""
    st.dataframe(dataframe, hide_index=True, column_config=_column_config(dataframe))


def select_row(dataframe, caption="Click a row to select it."):
    """Shows a table the user can select one row from. Returns the selected row or None."""
    st.caption(caption)
    event = st.dataframe(dataframe, on_select="rerun", selection_mode="single-row",
                         hide_index=True, column_config=_column_config(dataframe))
    rows = event.selection.rows
    if rows and rows[0] < len(dataframe):
        return dataframe.iloc[rows[0]]
    return None


def show_items(items_dataframe):
    """Shows the products and quantities on an order."""
    if items_dataframe.empty:
        st.caption("No items on this order yet.")
    else:
        show_table(items_dataframe)


def next_step_link(page, label):
    """A link to the page for the next step of the workflow."""
    st.page_link(page, label=label, icon=":material/arrow_forward:")


def flash(message, next_page=None, next_label=None):
    """Saves a success message (and optional next-step link) to show after the page reloads."""
    st.session_state[FLASH_KEY] = (message, next_page, next_label)


def show_flash():
    """Shows (once) the message saved by flash(). Called from main_streamlit.py."""
    saved = st.session_state.pop(FLASH_KEY, None)
    if saved:
        message, next_page, next_label = saved
        st.success(message)
        if next_page:
            next_step_link(next_page, next_label)


def run_action(action, success_message, next_page=None, next_label=None):
    """Runs a database action. On success, saves a success message and reloads the page.
    On failure, shows an error message and leaves the page as it is."""
    try:
        action()
    except OrderSystemError as error:
        st.error(str(error))
        return
    except sqlite3.Error as error:
        st.error(f"Could not save the change to the database: {error}")
        return
    flash(success_message, next_page, next_label)
    st.rerun()


@st.dialog("Please confirm")
def confirm_action(message, action, success_message, next_page=None, next_label=None):
    """Asks the user to confirm before running an action that cannot be undone."""
    st.write(message)
    st.caption("This cannot be undone.")
    yes_column, no_column = st.columns(2)
    if yes_column.button("Yes, continue", type="primary"):
        run_action(action, success_message, next_page, next_label)
    if no_column.button("Go back"):
        st.rerun()
