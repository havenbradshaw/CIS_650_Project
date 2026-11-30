# pages/order_file.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_all_order_files, add_order_file, add_order_to_file

st.subheader("Order File")

with st.form("new_order_file_form"):
    file_name = st.text_input("New Order File Name")
    submitted = st.form_submit_button("Create Order File")
if submitted:
    if file_name:
        new_order_file_id = add_order_file(file_name)
        st.success(f"Order file created. Order File ID: {new_order_file_id}")
    else:
        st.error("Order file name is required.")

st.write("Add a received order to an order file")
orders_dataframe = get_all_orders()
received_orders = orders_dataframe[
    orders_dataframe["status"] == "RECEIVED"].reset_index(drop=True)
files_dataframe = get_all_order_files()

if received_orders.empty:
    st.info("No received orders waiting to be filed.")
elif files_dataframe.empty:
    st.warning("Create an order file first.")
else:
    selected = st.dataframe(received_orders, on_select="rerun", selection_mode="single-row")

    if selected.selection.rows:
        selected_index = selected.selection.rows[0]
        order_row = received_orders.iloc[selected_index]
        selected_file = st.selectbox("Order File", files_dataframe["name"])
        if st.button("Add order to file"):
            order_file_id = int(files_dataframe.loc[
                files_dataframe["name"] == selected_file, "order_file_id"].iloc[0])
            add_order_to_file(int(order_row["order_id"]), order_file_id)
            st.rerun()