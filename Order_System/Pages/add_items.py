# pages/add_items.py
import streamlit as st
from Order_System.Database.database import get_all_orders, get_order_items, get_all_products, add_order_item

st.subheader("Add Items")
orders_dataframe = get_all_orders()
draft_orders = orders_dataframe[orders_dataframe["status"] == "DRAFT"].reset_index(drop=True)

if draft_orders.empty:
    st.info("No draft orders. Start one on the New Order page.")
else:
    selected = st.dataframe(draft_orders, on_select="rerun", selection_mode="single-row")

    if selected.selection.rows:
        selected_index = selected.selection.rows[0]
        order_row = draft_orders.iloc[selected_index]
        order_id = int(order_row["order_id"])
        st.write(f"Adding items to order {order_id} for {order_row['customer_name']}")
        st.dataframe(get_order_items(order_id))

        products_dataframe = get_all_products()
        with st.form("add_item_form"):
            selected_product = st.selectbox("Product", products_dataframe["name"])
            quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
            submitted = st.form_submit_button("Add Item")
        if submitted:
            product_id = int(products_dataframe.loc[
                products_dataframe["name"] == selected_product, "product_id"].iloc[0])
            add_order_item(order_id, product_id, int(quantity))
            st.rerun()