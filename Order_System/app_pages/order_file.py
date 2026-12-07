# app_pages/order_file.py
import streamlit as st
from Order_System.Database.database import (
    get_all_orders, get_all_order_files, add_order_file, add_order_to_file)
from Order_System.ui_helpers import run_action, select_row, next_step_link

st.subheader("Order File")

with st.form("new_order_file_form"):
    file_name = st.text_input("New Order File Name").strip()
    create_clicked = st.form_submit_button("Create Order File")
if create_clicked:
    if file_name:
        run_action(lambda: add_order_file(file_name), f"Order file '{file_name}' created.")
    else:
        st.error("Order file name is required.")

st.write("Add a received order to an order file")
orders_dataframe = get_all_orders()
received_orders = orders_dataframe[
    orders_dataframe["status"] == "RECEIVED"].reset_index(drop=True)
files_dataframe = get_all_order_files()

if received_orders.empty:
    st.info("No received orders waiting to be filed.")
    next_step_link("app_pages/receive_order.py", "Receive orders from salespeople")
elif files_dataframe.empty:
    st.warning("Create an order file first.")
else:
    order_row = select_row(received_orders, "Click a received order to file it.")
    if order_row is not None:
        order_id = int(order_row["order_id"])
        file_labels = {
            int(row.order_file_id): row.name + (" (shared)" if row.shared == "Yes" else "")
            for row in files_dataframe.itertuples()}
        order_file_id = st.selectbox("Order File", list(file_labels),
                                     format_func=file_labels.get)
        if st.button("Add order to file", type="primary"):
            run_action(lambda: add_order_to_file(order_id, int(order_file_id)),
                       f"Order {order_id} added to '{file_labels[order_file_id]}'.",
                       "app_pages/share_file.py", "Share the order file with the warehouse")
