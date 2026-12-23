"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""
        st.session_state["fields"] = []
    # if "fields" not in st.session_state:
    #     st.session_state["fields"] = (
    #         ["it", "cybersecurity", "ai"] if st.session_state["logged_in"] else []
    #     )


def log_in(username, role, fields="it,cybersecurity,ai"):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role
    st.session_state["fields"] = fields.split(",")


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""
    st.session_state["fields"] = []


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")


def require_field(field):
    require_login()
    if field not in st.session_state["fields"]:
        st.error("You cannot access this field.")
        st.stop()
