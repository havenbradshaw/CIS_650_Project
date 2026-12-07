# main_streamlit.py - run from the CIS_650_Project folder (the one holding requirements.txt):
# python -m streamlit run Order_System/main_streamlit.py

import streamlit as st

from Order_System.Database.database import initialize_database
from Order_System.ui_helpers import show_flash

st.set_page_config(page_title="Order System")


@st.cache_resource
def set_up_database():
    """Creates the tables (and demo data) once when the app starts, not on every click."""
    initialize_database()


set_up_database()

pages = {
    "": [
        st.Page("app_pages/home.py", title="Home", default=True),
    ],
    "Salesperson": [
        st.Page("app_pages/new_order.py", title="New Order"),
        st.Page("app_pages/add_items.py", title="Add Items"),
        st.Page("app_pages/confirm_and_send.py", title="Confirm and Send"),
        st.Page("app_pages/inbox.py", title="Messages and Shared Files"),
    ],
    "Clerk": [
        st.Page("app_pages/receive_order.py", title="Receive Order"),
        st.Page("app_pages/order_file.py", title="Order File"),
        st.Page("app_pages/share_file.py", title="Share Order File"),
    ],
    "Warehouse": [
        st.Page("app_pages/close_order.py", title="Send Closed Message"),
    ],
}

navigation = st.navigation(pages)
show_flash()  # success message from the last action, shown at the top of the page
navigation.run()
