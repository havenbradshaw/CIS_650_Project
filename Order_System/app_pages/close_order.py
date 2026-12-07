# app_pages/close_order.py
from datetime import date

import streamlit as st
from Order_System.Database.database import (
    get_orders_ready_to_ship, get_order_items, send_closed_message)
from Order_System.ui_helpers import confirm_action, select_row, show_items

st.subheader("Send Closed Message")
ready_orders = get_orders_ready_to_ship()

if ready_orders.empty:
    st.info("No orders waiting to be shipped. Orders appear here once the clerk adds them "
            "to an order file and shares that file with the warehouse.")
    st.stop()

order_row = select_row(ready_orders, "Click the order that was shipped.")
if order_row is not None:
    order_id = int(order_row["order_id"])
    salesperson_name = order_row["salesperson_name"]
    st.write(f"**Order {order_id}** for {order_row['customer_name']}")
    show_items(get_order_items(order_id))

    ship_date = st.date_input("Ship date", value=date.today(), max_value=date.today(),
                              format="MM/DD/YYYY")
    if st.button(f"Close order and notify {salesperson_name}", type="primary"):
        confirm_action(f"Record order {order_id} as shipped on {ship_date:%m/%d/%Y}, close it, "
                       f"and send a 'closed' message to {salesperson_name}?",
                       lambda: send_closed_message(order_id, ship_date.isoformat()),
                       f"Order {order_id} closed. {salesperson_name} was sent a "
                       "'closed' message.")
