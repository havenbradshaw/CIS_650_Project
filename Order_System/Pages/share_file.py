# pages/share_file.py 
import streamlit as st
from Order_System.Database.database import get_all_order_files, share_order_file

st.subheader("Share Order File")
files_dataframe = get_all_order_files()

if files_dataframe.empty:
    st.info("No order files yet.")
else:
    selected = st.dataframe(files_dataframe, on_select="rerun", selection_mode="single-row")

    if selected.selection.rows:
        selected_index = selected.selection.rows[0]
        file_row = files_dataframe.iloc[selected_index]
        st.write(f"Order file: {file_row['name']}")
        if st.button("Share with warehouse and salespeople"):
            share_order_file(int(file_row["order_file_id"]))
            st.rerun()