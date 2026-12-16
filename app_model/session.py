import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state: #checks whether logged in variable exists in session_state
        st.session_state["logged_in"] = False #initially nobody  is logged in

        st.session_state["username"] = "" #store username of currently logged in user

        st.session_state["role"] = "" #store the role of the currently  logged in user


def log_in(username, role):
    st.session_state["logged_in"] = True #user has successfully logged in
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    st.session_state["logged_in"] = False #login status changes when user log out
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session() #initialise the session state variables

    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop() #stop the execution of the current page
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")