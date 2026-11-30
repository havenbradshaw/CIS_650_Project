# pages/receive_order.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_order_items, receive_order

st.subheader("Receive Order")
orders_dataframe = get_all_orders()
sent_orders = orders_dataframe[orders_dataframe["status"] == "SENT"].reset_index(drop=True)

if sent_orders.empty:
    st.info("No orders waiting to be received.")
else:
    selected = st.dataframe(sent_orders, on_select="rerun", selection_mode="single-row")

    if selected.selection.rows:
        selected_index = selected.selection.rows[0]
        order_row = sent_orders.iloc[selected_index]
        order_id = int(order_row["order_id"])
        st.write(f"Order {order_id} from {order_row['salesperson_name']}")
        st.dataframe(get_order_items(order_id))
        if st.button("Receive order"):
            receive_order(order_id)
            st.rerun()