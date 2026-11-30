# pages/close_order.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_order_items, send_closed_message

st.subheader("Send Closed Message")
orders_dataframe = get_all_orders()
filed_orders = orders_dataframe[orders_dataframe["status"] == "FILED"].reset_index(drop=True)

if filed_orders.empty:
    st.info("No orders waiting to be shipped.")
else:
    selected = st.dataframe(filed_orders, on_select="rerun", selection_mode="single-row")

    if selected.selection.rows:
        selected_index = selected.selection.rows[0]
        order_row = filed_orders.iloc[selected_index]
        order_id = int(order_row["order_id"])
        st.write(f"Order {order_id} for {order_row['customer_name']}")
        st.dataframe(get_order_items(order_id))
        if st.button(f"Send closed message to {order_row['salesperson_name']}"):
            send_closed_message(order_id)
            st.rerun()
