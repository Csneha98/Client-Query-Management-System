"""
app.py
------
The Streamlit front-end for the Client Query Management System.

Run with:
    streamlit run app.py

Pages:
    1. Login / Register
    2. Client Query Submission Page
    3. Support Team Dashboard
"""

import uuid
import pandas as pd
import streamlit as st
import altair as alt
from datetime import datetime

from db import get_connection, placeholder
from auth import login_user, register_user

st.set_page_config(page_title="Client Query Management System", layout="wide")

# ----------------------------------------------------------------------
# Session state setup
# ----------------------------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None


def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None


# ----------------------------------------------------------------------
# DB helper functions specific to the app
# ----------------------------------------------------------------------
def insert_query(email, mobile, heading, description):
    conn = get_connection()
    cur = conn.cursor()
    ph = placeholder()
    query_id = "Q" + uuid.uuid4().hex[:8].upper()
    created_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        f"""INSERT INTO queries
            (query_id, client_email, client_mobile, query_heading,
             query_description, status, query_created_time, query_closed_time)
            VALUES ({ph},{ph},{ph},{ph},{ph},{ph},{ph},{ph})""",
        (query_id, email, mobile, heading, description, "Open", created_time, None),
    )
    conn.commit()
    cur.close()
    conn.close()
    return query_id


def close_query(query_id):
    conn = get_connection()
    cur = conn.cursor()
    ph = placeholder()
    closed_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        f"UPDATE queries SET status={ph}, query_closed_time={ph} WHERE query_id={ph}",
        ("Closed", closed_time, query_id),
    )
    conn.commit()
    cur.close()
    conn.close()


def fetch_queries(status_filter=None, category_filter=None):
    conn = get_connection()
    sql = "SELECT * FROM queries WHERE 1=1"
    params = []
    ph = placeholder()
    if status_filter and status_filter != "All":
        sql += f" AND status = {ph}"
        params.append(status_filter)
    if category_filter and category_filter != "All":
        sql += f" AND query_heading = {ph}"
        params.append(category_filter)
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


# ----------------------------------------------------------------------
# PAGE: Login
# ----------------------------------------------------------------------
def login_page():
    st.title("🔐 Client Query Management System")
    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        st.subheader("Login")
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        role = st.radio("Role", ["Client", "Support"], horizontal=True, key="login_role")
        if st.button("Login"):
            ok, msg = login_user(username, password, role)
            if ok:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = role
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with tab_register:
        st.subheader("Register")
        new_user = st.text_input("Choose a username", key="reg_user")
        new_pass = st.text_input("Choose a password", type="password", key="reg_pass")
        new_role = st.radio("Role", ["Client", "Support"], horizontal=True, key="reg_role")
        if st.button("Register"):
            ok, msg = register_user(new_user, new_pass, new_role)
            (st.success if ok else st.error)(msg)


# ----------------------------------------------------------------------
# PAGE: Client Query Submission
# ----------------------------------------------------------------------
def client_page():
    st.title("📩 Submit a New Query")
    with st.form("query_form", clear_on_submit=True):
        email = st.text_input("Email ID")
        mobile = st.text_input("Mobile Number")
        heading = st.selectbox(
            "Query Heading",
            ["Bug Report", "Account Suspension", "Data Export", "Billing Issue",
             "Feature Request", "Login Issue", "Other"],
        )
        description = st.text_area("Query Description")
        submitted = st.form_submit_button("Submit Query")

        if submitted:
            if not email or not mobile or not description:
                st.error("Please fill in all fields.")
            else:
                qid = insert_query(email, mobile, heading, description)
                st.success(f"✅ Query submitted! Your Query ID is **{qid}**")

    st.divider()
    st.subheader("My Recent Queries")
    df = fetch_queries()
    mine = df[df["client_email"] == st.session_state.get("client_email", "")]
    st.dataframe(fetch_queries().tail(10), use_container_width=True)


# ----------------------------------------------------------------------
# PAGE: Support Dashboard
# ----------------------------------------------------------------------
def support_page():
    st.title("🛠️ Support Team Dashboard")

    df_all = fetch_queries()

    # ---- KPIs ----
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Queries", len(df_all))
    col2.metric("Open", (df_all["status"] == "Open").sum())
    col3.metric("Closed", (df_all["status"] == "Closed").sum())

    if (df_all["status"] == "Closed").any():
        closed = df_all[df_all["status"] == "Closed"].copy()
        closed["query_created_time"] = pd.to_datetime(closed["query_created_time"], errors="coerce")
        closed["query_closed_time"] = pd.to_datetime(closed["query_closed_time"], errors="coerce")
        avg_hours = (closed["query_closed_time"] - closed["query_created_time"]).dt.total_seconds().mean() / 3600
        col4.metric("Avg Resolution Time", f"{avg_hours:.1f} hrs")
    else:
        col4.metric("Avg Resolution Time", "N/A")

    st.divider()

    # ---- Filters ----
    fcol1, fcol2 = st.columns(2)
    status_filter = fcol1.selectbox("Filter by status", ["All", "Open", "Closed"])
    categories = ["All"] + sorted(df_all["query_heading"].dropna().unique().tolist())
    category_filter = fcol2.selectbox("Filter by category", categories)

    df = fetch_queries(status_filter, category_filter)
    st.dataframe(df, use_container_width=True)

    st.divider()
    st.subheader("Close an Open Query")
    open_ids = df_all[df_all["status"] == "Open"]["query_id"].tolist()
    if open_ids:
        qid = st.selectbox("Select Query ID to close", open_ids)
        if st.button("Mark as Closed"):
            close_query(qid)
            st.success(f"Query {qid} marked as Closed.")
            st.rerun()
    else:
        st.info("No open queries right now. 🎉")

    st.divider()
    st.subheader("📊 Support Load by Category")
    chart_data = df_all["query_heading"].value_counts().reset_index()
    chart_data.columns = ["query_heading", "count"]
    chart = alt.Chart(chart_data).mark_bar().encode(
        x=alt.X("query_heading", sort="-y", title="Query Category"),
        y=alt.Y("count", title="Number of Queries"),
        tooltip=["query_heading", "count"],
    )
    st.altair_chart(chart, use_container_width=True)


# ----------------------------------------------------------------------
# MAIN ROUTER
# ----------------------------------------------------------------------
def main():
    if not st.session_state.logged_in:
        login_page()
        return

    st.sidebar.write(f"Logged in as **{st.session_state.username}** ({st.session_state.role})")
    if st.sidebar.button("Logout"):
        logout()
        st.rerun()

    if st.session_state.role == "Client":
        client_page()
    else:
        support_page()


if __name__ == "__main__":
    main()
