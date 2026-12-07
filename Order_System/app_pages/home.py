# app_pages/home.py
import streamlit as st
from Order_System import config, services
from Order_System.ui_helpers import show_table

st.title("Order System")
st.subheader("Order status overview")
counts = services.status_counts()
for column, (status, label) in zip(st.columns(len(config.STATUSES)), config.STATUSES.items()):
    column.metric(label, counts[status])

st.subheader("All orders")
orders_dataframe = services.list_orders()
if orders_dataframe.empty:
    st.info("No orders yet.")
    st.page_link("app_pages/new_order.py", label="Start the first order",
                 icon=":material/arrow_forward:")
else:
    filter_column, search_column = st.columns(2)
    status_filter = filter_column.multiselect(
        "Show statuses", list(config.STATUSES), format_func=config.STATUSES.get,
        placeholder="All statuses")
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
