import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide") #configure a page layout
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop() #Retrieving all records from a database

# search
left, right = st.columns([1, 2]) #create two columns for search interface
search_column = left.selectbox("Search in column", get_columns(conn)) #allow user to select column
search_text = right.text_input("Contains") #allow user to enter search term
if search_text:
    df = search_records(conn, search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", df.columns) #filter dataframe according to column selected

largest_first = st.checkbox("Largest first", value=True) #choose between ascending and descending

df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")

st.dataframe(df, hide_index=True)

conn.close()


