# app_pages/add_items.py
import streamlit as st
from Order_System.Database.database import (
    get_all_orders, get_order_items, get_all_products,
    add_order_item, update_order_item, remove_order_item, cancel_order)
from Order_System.ui_helpers import (
    run_action, confirm_action, select_row, show_items, next_step_link)

st.subheader("Add Items")
orders_dataframe = get_all_orders()
draft_orders = orders_dataframe[orders_dataframe["status"] == "DRAFT"].reset_index(drop=True)

if draft_orders.empty:
    st.info("No draft orders.")
    next_step_link("app_pages/new_order.py", "Start a new order")
    st.stop()

order_row = select_row(draft_orders, "Click a draft order to add items to it.")
if order_row is None:
    st.stop()

order_id = int(order_row["order_id"])
customer_name = order_row["customer_name"]
st.write(f"**Order {order_id}** for {customer_name}")
items_dataframe = get_order_items(order_id)
show_items(items_dataframe)

# Add a product
products_dataframe = get_all_products()
product_names = dict(zip(products_dataframe["product_id"].astype(int), products_dataframe["name"]))
with st.form("add_item_form", clear_on_submit=True):
    product_id = st.selectbox("Product", list(product_names), format_func=product_names.get)
    quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
    add_clicked = st.form_submit_button("Add Item", type="primary")
if add_clicked:
    run_action(lambda: add_order_item(order_id, int(product_id), int(quantity)),
               f"Added {int(quantity)} x {product_names[product_id]} to order {order_id}.")

# Change or remove a product already on the order
if not items_dataframe.empty:
    item_names = dict(zip(items_dataframe["product_id"].astype(int),
                          items_dataframe["product_name"]))
    with st.form("edit_item_form"):
        st.write("Change or remove an item")
        edit_product_id = st.selectbox("Item", list(item_names), format_func=item_names.get)
        new_quantity = st.number_input("New quantity", min_value=1, value=1, step=1)
        update_column, remove_column = st.columns(2)
        update_clicked = update_column.form_submit_button("Update quantity")
        remove_clicked = remove_column.form_submit_button("Remove item")
    if update_clicked:
        run_action(lambda: update_order_item(order_id, int(edit_product_id), int(new_quantity)),
                   f"{item_names[edit_product_id]} quantity changed to {int(new_quantity)}.")
    if remove_clicked:
        run_action(lambda: remove_order_item(order_id, int(edit_product_id)),
                   f"Removed {item_names[edit_product_id]} from order {order_id}.")

if not items_dataframe.empty:
    next_step_link("app_pages/confirm_and_send.py", "Done adding items? Confirm and send")

st.divider()
if st.button("Cancel this order"):
    confirm_action(f"Cancel order {order_id} for {customer_name}? "
                   "The order and all of its items will be deleted.",
                   lambda: cancel_order(order_id),
                   f"Order {order_id} was cancelled.")
