# app_pages/inbox.py - where salespeople see their 'closed' messages and the shared order files
import streamlit as st
from Order_System.Database.database import (
    get_all_salespeople, get_closed_messages, get_shared_file_orders)
from Order_System.ui_helpers import show_table

st.subheader("Messages and Shared Files")
salespeople_dataframe = get_all_salespeople()
if salespeople_dataframe.empty:
    st.warning("No salespeople in the database yet.")
    st.stop()
salesperson_names = dict(zip(salespeople_dataframe["salesperson_id"].astype(int),
                             salespeople_dataframe["name"]))
salesperson_id = st.selectbox("Salesperson", list(salesperson_names),
                              format_func=salesperson_names.get)

messages_tab, files_tab = st.tabs(["Closed messages", "Shared order files"])
with messages_tab:
    messages_dataframe = get_closed_messages(int(salesperson_id))
    if messages_dataframe.empty:
        st.info(f"No 'closed' messages for {salesperson_names[salesperson_id]} yet.")
    else:
        st.caption("These orders have shipped and are ready for billing.")
        show_table(messages_dataframe)
with files_tab:
    shared_dataframe = get_shared_file_orders()
    if shared_dataframe.empty:
        st.info("No order files have been shared yet.")
    else:
        show_table(shared_dataframe)
