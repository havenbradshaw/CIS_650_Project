# app_pages/receive_order.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_order_items, receive_order
from Order_System.ui_helpers import run_action, select_row, show_items, next_step_link

st.subheader("Receive Order")
orders_dataframe = get_all_orders()
sent_orders = orders_dataframe[orders_dataframe["status"] == "SENT"].reset_index(drop=True)

if sent_orders.empty:
    st.info("No orders waiting to be received.")
    st.stop()

order_row = select_row(sent_orders, "Click an order sent by a salesperson.")
if order_row is not None:
    order_id = int(order_row["order_id"])
    st.write(f"**Order {order_id}** from {order_row['salesperson_name']}")
    show_items(get_order_items(order_id))
    if st.button("Receive order", type="primary"):
        run_action(lambda: receive_order(order_id),
                   f"Order {order_id} received.",
                   "app_pages/order_file.py", "Add it to an order file")
