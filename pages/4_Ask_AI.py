import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide") #configure page title and layout
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get["AI_API_KEY"]
    except Exception:         
        return None


st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:  #check whether API key was found
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    ) 
    st.stop()

conn = connect_database() #connect to the sqlite database
df = get_all_records(conn) # retrieve all records and store them in a dataframe
conn.close()
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = [] #create an empty list to store previous user questions and AI answers

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"]) # display each message

question = st.chat_input("Ask a question about the data") # allow the usee to ask question

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])

    with st.chat_message("assistant"):
        st.write(answer) #dislay the AI response

    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ] # add question and answer to the chat history

if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = [] # empty chat history
    st.rerun()