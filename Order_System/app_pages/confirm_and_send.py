# app_pages/confirm_and_send.py
import streamlit as st
from Order_System.Database.database import (
    get_all_orders, get_order_items, confirm_order, send_to_clerk, return_to_draft, cancel_order)
from Order_System.ui_helpers import (
    run_action, confirm_action, select_row, show_items, next_step_link)

st.subheader("Confirm and Send Order")
orders_dataframe = get_all_orders()
open_orders = orders_dataframe[
    orders_dataframe["status"].isin(["DRAFT", "CONFIRMED"])].reset_index(drop=True)

if open_orders.empty:
    st.info("No orders waiting to be confirmed or sent.")
    next_step_link("app_pages/new_order.py", "Start a new order")
    st.stop()

order_row = select_row(open_orders, "Click an order to review it.")
if order_row is None:
    st.stop()

order_id = int(order_row["order_id"])
items_dataframe = get_order_items(order_id)
st.write(f"**Order {order_id}** ({order_row['status']}), "
         f"salesperson: {order_row['salesperson_name']}")
st.write(f"Customer: {order_row['customer_name']}, {order_row['address']}, {order_row['phone']}")
show_items(items_dataframe)

if order_row["status"] == "DRAFT":
    if st.button("Confirm sale details", type="primary"):
        if items_dataframe.empty:
            st.warning("Add at least one item before confirming.")
            next_step_link("app_pages/add_items.py", "Add items")
        else:
            run_action(lambda: confirm_order(order_id),
                       f"Order {order_id} confirmed. You can now send it to the clerk.")
else:
    send_column, edit_column = st.columns(2)
    if send_column.button("Send order to clerk", type="primary"):
        confirm_action(f"Send order {order_id} for {order_row['customer_name']} to the clerk? "
                       "You will not be able to edit or cancel it afterwards.",
                       lambda: send_to_clerk(order_id),
                       f"Order {order_id} was sent to the clerk.")
    if edit_column.button("Edit items (back to draft)"):
        run_action(lambda: return_to_draft(order_id),
                   f"Order {order_id} is back in draft.",
                   "app_pages/add_items.py", "Change its items")

st.divider()
if st.button("Cancel this order"):
    confirm_action(f"Cancel order {order_id} for {order_row['customer_name']}? "
                   "The order and all of its items will be deleted.",
                   lambda: cancel_order(order_id),
                   f"Order {order_id} was cancelled.")
