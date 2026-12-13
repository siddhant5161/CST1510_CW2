"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)

Why this file exists:
    Streamlit re-runs the whole script every time the user clicks something, so normal
    variables are forgotten. st.session_state is a dictionary that is KEPT between reruns
    (for one browser tab), so it is where we store "is this person logged in?".
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()          # nothing below this line runs, so the data is never shown
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")
