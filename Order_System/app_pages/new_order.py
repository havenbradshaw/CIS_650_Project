# app_pages/new_order.py
import streamlit as st
from Order_System import services
from Order_System.ui_helpers import next_step_link

st.subheader("New Order")
salespeople_dataframe = services.list_salespeople()
if salespeople_dataframe.empty:
    st.warning("No salespeople in the database yet.")
    st.stop()
salesperson_names = dict(zip(salespeople_dataframe["salesperson_id"].astype(int),
                             salespeople_dataframe["name"]))

with st.form("new_order_form"):
    salesperson_id = st.selectbox("Salesperson", list(salesperson_names),
                                  format_func=salesperson_names.get)
    customer_name = st.text_input("Customer Name")
    address = st.text_input("Address")
    phone = st.text_input("Phone", placeholder="e.g. 555-123-4567")
    submitted = st.form_submit_button("Start Order", type="primary")

if submitted:
    errors = services.validate_customer_details(customer_name, address, phone)
    if errors:
        for error in errors:
            st.error(error)
    else:
        try:
            new_order_id = services.start_order(int(salesperson_id), customer_name, address, phone)
        except Exception as error:
            st.error(f"Could not create the order: {error}")
        else:
            st.success(f"Order created. Order ID: {new_order_id}.")
            next_step_link("app_pages/add_items.py", f"Add items to order {new_order_id}")
