import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
import matplotlib.pyplot as plt

st.set_page_config(page_title="Dashboard", layout="wide") #configure dashboard page
require_login() #checks whether user is logged in

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns) #retrieve all columns containing numerical data

number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"] #selecting numerical data except row_id

category = st.sidebar.selectbox("Group by (text column)", text_columns) #continent or country

value = st.sidebar.selectbox("Measure (number column)", number_columns) #cases,death,population 

# filter
choices = sorted(df[category].dropna().unique()) 

chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices) # a multiselect widget allowing users to choose which category to display
 
df = df[df[category].isin(chosen)].dropna(subset=[value]) #filter dataframe to keep only selected categories

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3) #creating 3 columns to display statistics
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

if "continent" in df.columns and "cases" in df.columns:

    st.subheader("Distribution of COVID-19 Cases by Continent")

    continent_data = df.groupby("continent")["cases"].sum() 

    fig, ax = plt.subplots() #create a matplotlib figure and its axes

    ax.pie(
        continent_data,
        labels=continent_data.index,
        autopct="%1.1f%%",
        startangle=90
    ) #piechart showing proportion of each continent

    ax.set_title("COVID-19 Cases by Continent")

    st.pyplot(fig)

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))