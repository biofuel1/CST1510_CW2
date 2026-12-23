import os

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.ai import AI_PROVIDER, ask_ai
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_field

require_field("ai")

st.title("AI")

dashboard_tab, manage_tab, view_tab, ai_tab = st.tabs(["Dashboard", "Manage", "View Data", "Ask AI"])

with dashboard_tab:
    conn = connect_database()
    df = get_all_records(conn, "ai")
    conn.close()

    if df.empty:
        st.info("The database is empty. Run `python load_data.py` in the terminal first.")
        st.stop()

    # choose what to look at
    text_columns = list(df.select_dtypes(exclude="number").columns)
    number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

    category = st.selectbox("Group by (text column)", text_columns)
    value = st.selectbox("Measure (number column)", number_columns)

    # filter
    choices = sorted(df[category].dropna().unique())
    chosen = st.multiselect(f"Show these {category} values", choices, default=choices)
    df = df[df[category].isin(chosen)].dropna(subset=[value])

    if df.empty:
        st.warning("No rows match these filters.")
        st.stop()

    # headline numbers
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", len(df))
    c2.metric(f"Average {value}", round(df[value].mean(), 2))
    c3.metric(f"Highest {value}", df[value].max())

    # charts
    left, right = st.columns(2)
    left.subheader(f"Rows per {category}")
    left.bar_chart(df[category].value_counts())
    right.subheader(f"Average {value} per {category}")
    right.bar_chart(df.groupby(category)[value].mean())

    st.subheader(f"Every row: {value}")
    st.line_chart(df[value].reset_index(drop=True))

    # Which continent has the highest average number of cases?

    st.subheader("Average cases by continent")

    continent_cases = df.groupby("continent")["cases"].mean().sort_values(ascending=False)

    st.bar_chart(continent_cases)

    st.metric(
        "Continent with highest average cases",
        continent_cases.idxmax(),
        round(continent_cases.max(), 2))

with manage_tab:
    conn = connect_database()

    df = get_all_records(conn, "ai")
    if df.empty:
        st.info("The database is empty. Run `python load_data.py` in the terminal first.")
        st.stop()

    columns = get_columns(conn, "ai")
    is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

    add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

    with add_tab:
        with st.form("add_form"):
            values = {}
            for column in columns:
                if is_number[column]:
                    values[column] = st.number_input(column, value=0.0)
                else:
                    values[column] = st.text_input(column)
            if st.form_submit_button("Add row"):
                add_record(conn, values, "ai")
                st.success("Row added.")

    with edit_tab:
        row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
        column = st.selectbox("Column to change", columns, key="edit_col")
        if is_number[column]:
            new_value = st.number_input("New value", value=0.0, key="edit_number")
        else:
            new_value = st.text_input("New value", key="edit_text")
        if st.button("Save change"):
            if update_record(conn, int(row_id), column, new_value, "ai"):
                st.success("Updated.")
            else:
                st.error("No row has that id.")

    with delete_tab:
        delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
        sure = st.checkbox("Yes, delete it for good")
        if st.button("Delete row", disabled=not sure):
            if delete_record(conn, int(delete_id), "ai"):
                st.success("Deleted.")
            else:
                st.error("No row has that id.")

    conn.close()

with view_tab:
    conn = connect_database()
    df = get_all_records(conn, "ai")
    conn.close()
    st.dataframe(df)

with ai_tab:
    role_description = "You are a data analyst for the AI field. Explain patterns in this dataset and help the user understand its measures and categories."
    def find_api_key():
        """Look in an environment variable first, then in .streamlit/secrets.toml."""
        key = os.environ.get("AI_API_KEY")
        if key:
            return key
        try:
            return st.secrets["AI_API_KEY"]
        except Exception:          # no secrets file, or no such key
            return None


    st.title("Ask AI about your data")
    st.caption(f"Provider: {AI_PROVIDER}")
    st.write(role_description)

    api_key = find_api_key()
    if not api_key:
        st.info(
            "This page needs an API key.\n\n"
            "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
            "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
            "3. Paste your key in it, then restart the app."
        )
        st.stop()

    conn = connect_database()
    df = get_all_records(conn, "ai")
    conn.close()
    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")
        st.stop()

    if "chat" not in st.session_state:
        st.session_state["chat"] = []

    for message in st.session_state["chat"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask a question about the data")
    if question:
        with st.chat_message("user"):
            st.write(question)
        with st.spinner("Thinking..."):
            answer = ask_ai(
                question, df, api_key, st.session_state["chat"],
                role_description=role_description,
            )
        with st.chat_message("assistant"):
            st.write(answer)
        st.session_state["chat"] += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]

    if st.session_state["chat"] and st.button("Clear chat"):
        st.session_state["chat"] = []
        st.rerun()
