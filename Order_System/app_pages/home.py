# app_pages/home.py - start page: where every order is in the workflow
import streamlit as st
from Order_System.Database.database import get_all_orders, get_status_counts
from Order_System.ui_helpers import show_table

st.title("Order System")
st.subheader("Order status overview")
STATUS_STEPS = [
    ("DRAFT", "Draft"), ("CONFIRMED", "Confirmed"), ("SENT", "Sent to clerk"),
    ("RECEIVED", "Received"), ("FILED", "Filed"), ("CLOSED", "Closed"),
]
status_counts = get_status_counts()
counts = dict(zip(status_counts["status"], status_counts["orders"]))
for column, (status, label) in zip(st.columns(len(STATUS_STEPS)), STATUS_STEPS):
    column.metric(label, int(counts.get(status, 0)))

st.subheader("All orders")
orders_dataframe = get_all_orders()
if orders_dataframe.empty:
    st.info("No orders yet.")
    st.page_link("app_pages/new_order.py", label="Start the first order",
                 icon=":material/arrow_forward:")
else:
    filter_column, search_column = st.columns(2)
    status_filter = filter_column.multiselect(
        "Show statuses", [status for status, _ in STATUS_STEPS],
        format_func=dict(STATUS_STEPS).get, placeholder="All statuses")
    customer_search = search_column.text_input("Search by customer").strip()
    if status_filter:
        orders_dataframe = orders_dataframe[orders_dataframe["status"].isin(status_filter)]
    if customer_search:
        orders_dataframe = orders_dataframe[orders_dataframe["customer_name"].str.contains(
            customer_search, case=False, regex=False)]
    if orders_dataframe.empty:
        st.caption("No orders match.")
    else:
        show_table(orders_dataframe)
