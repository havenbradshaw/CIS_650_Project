# app_pages/share_file.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_all_order_files, share_order_file
from Order_System.ui_helpers import confirm_action, select_row, show_table, next_step_link

st.subheader("Share Order File")
files_dataframe = get_all_order_files()

if files_dataframe.empty:
    st.info("No order files yet.")
    next_step_link("app_pages/order_file.py", "Create an order file")
    st.stop()

file_row = select_row(files_dataframe, "Click an order file to share it.")
if file_row is not None:
    file_name = file_row["name"]
    orders_dataframe = get_all_orders()
    file_orders = orders_dataframe[orders_dataframe["order_file"] == file_name]
    st.write(f"**Order file: {file_name}** ({len(file_orders)} orders)")
    if not file_orders.empty:
        show_table(file_orders)

    if file_row["shared"] == "Yes":
        st.info("This order file is already shared with the warehouse and salespeople.")
    else:
        if file_orders.empty:
            st.warning("This order file has no orders yet.")
        if st.button("Share with warehouse and salespeople", type="primary"):
            order_file_id = int(file_row["order_file_id"])
            confirm_action(f"Share order file '{file_name}' with the warehouse and salespeople?",
                           lambda: share_order_file(order_file_id),
                           f"Order file '{file_name}' is now shared with the warehouse "
                           "and salespeople.")
