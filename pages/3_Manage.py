"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage the data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # EXTRA: the records table does not exist yet
    df = None
if df is None or df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}
# EXTRA: whole-number columns get a whole-number box, so 7 is saved as 7 and not 7.0
is_whole = {c: pd.api.types.is_integer_dtype(df[c]) for c in columns}


def number_box(label, column, key=None):
    """A number box that matches the column: whole numbers or decimals."""
    if is_whole[column]:
        return st.number_input(label, value=0, step=1, key=key)
    return st.number_input(label, value=0.0, key=key)


add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = number_box(column, column)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):
            add_record(conn, values)
            st.success("Row added.")

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = number_box("New value", column, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        if update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

# EXTRA: show the newest rows, read AFTER the buttons above, so you see your change straight away
with st.expander("Newest 5 rows (check your change here)"):
    st.dataframe(get_all_records(conn).tail(5), hide_index=True)

conn.close()
