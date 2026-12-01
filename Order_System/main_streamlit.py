# main_streamlit.py - run with:  
# cd C:\CIS 650\CIS_650_Project\CIS_650_Project
# python -m streamlit run Order_System\main_streamlit.py

import streamlit as st

from Order_System.Database.database import initialize_database

st.set_page_config(page_title="Order System")
initialize_database()

pages = {
    "Salesperson": [
        st.Page("pages/new_order.py", title="New Order"),
        st.Page("pages/add_items.py", title="Add Items"),
        st.Page("pages/confirm_and_send.py", title="Confirm and Send"),
    ],
    "Clerk": [
        st.Page("pages/receive_order.py", title="Receive Order"),
        st.Page("pages/order_file.py", title="Order File"),
        st.Page("pages/share_file.py", title="Share Order File"),
    ],
    "Warehouse": [
        st.Page("pages/close_order.py", title="Send Closed Message"),
    ],
}

st.navigation(pages).run()