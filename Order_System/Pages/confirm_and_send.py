# pages/confirm_and_send.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_order_items, confirm_order, send_to_clerk

st.subheader("Confirm and Send Order")
orders_dataframe = get_all_orders()
open_orders = orders_dataframe[
    orders_dataframe["status"].isin(["DRAFT", "CONFIRMED"])].reset_index(drop=True)

if open_orders.empty:
    st.info("No orders waiting to be confirmed or sent.")
else:
    selected = st.dataframe(open_orders, on_select="rerun", selection_mode="single-row")

    if selected.selection.rows:
        selected_index = selected.selection.rows[0]
        order_row = open_orders.iloc[selected_index]
        order_id = int(order_row["order_id"])
        items_dataframe = get_order_items(order_id)
        st.write(f"Order {order_id}: {order_row['customer_name']}, "
                 f"{order_row['address']}, {order_row['phone']}")
        st.dataframe(items_dataframe)

        if order_row["status"] == "DRAFT":
            if st.button("Confirm sale details"):
                if items_dataframe.empty:
                    st.warning("Add at least one item before confirming.")
                else:
                    confirm_order(order_id)
                    st.rerun()
        else:
            if st.button("Send order to clerk"):
                send_to_clerk(order_id)
                st.rerun()