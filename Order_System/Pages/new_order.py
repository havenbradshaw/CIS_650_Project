# pages/new_order.py 
import streamlit as st
from Order_System.Database.database import get_all_salespeople, add_order

st.subheader("New Order")
salespeople_dataframe = get_all_salespeople()
if salespeople_dataframe.empty:
    st.warning("No salespeople in the database yet.")
    st.stop()

with st.form("new_order_form"):
    selected_salesperson = st.selectbox("Salesperson", salespeople_dataframe["name"])
    customer_name = st.text_input("Customer Name")
    address = st.text_input("Address")
    phone = st.text_input("Phone")
    submitted = st.form_submit_button("Start Order")
if submitted:
    if customer_name and address and phone:
        salesperson_id = int(salespeople_dataframe.loc[
            salespeople_dataframe["name"] == selected_salesperson, "salesperson_id"].iloc[0])
        new_order_id = add_order(salesperson_id, customer_name, address, phone)
        st.success(f"Order created. Order ID: {new_order_id}. Add items on the Add Items page.")
    else:
        st.error("Customer name, address, and phone are required.")