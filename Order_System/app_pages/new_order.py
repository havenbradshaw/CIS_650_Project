# app_pages/new_order.py
import re
import sqlite3

import streamlit as st
from Order_System.Database.database import get_all_salespeople, add_order
from Order_System.ui_helpers import next_step_link

# Digits plus the separators people normally type in a phone number
PHONE_CHARACTERS = re.compile(r"^[0-9()+.\- ]+$")

st.subheader("New Order")
salespeople_dataframe = get_all_salespeople()
if salespeople_dataframe.empty:
    st.warning("No salespeople in the database yet.")
    st.stop()
salesperson_names = dict(zip(salespeople_dataframe["salesperson_id"].astype(int),
                             salespeople_dataframe["name"]))

with st.form("new_order_form"):
    salesperson_id = st.selectbox("Salesperson", list(salesperson_names),
                                  format_func=salesperson_names.get)
    customer_name = st.text_input("Customer Name").strip()
    address = st.text_input("Address").strip()
    phone = st.text_input("Phone", placeholder="e.g. 555-123-4567").strip()
    submitted = st.form_submit_button("Start Order", type="primary")

if submitted:
    errors = []
    if not customer_name:
        errors.append("Customer name is required.")
    if not address:
        errors.append("Address is required.")
    digit_count = sum(character.isdigit() for character in phone)
    if not phone:
        errors.append("Phone is required.")
    elif not PHONE_CHARACTERS.match(phone) or not 7 <= digit_count <= 15:
        errors.append("Phone must have 7 to 15 digits and may only contain digits, "
                      "spaces, dashes, dots, parentheses, or +.")

    if errors:
        for error in errors:
            st.error(error)
    else:
        try:
            new_order_id = add_order(int(salesperson_id), customer_name, address, phone)
        except sqlite3.Error as error:
            st.error(f"Could not create the order: {error}")
        else:
            st.success(f"Order created. Order ID: {new_order_id}.")
            next_step_link("app_pages/add_items.py", f"Add items to order {new_order_id}")
