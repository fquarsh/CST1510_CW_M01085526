from __future__ import annotations

import streamlit as st

from database.db import init_db, DEFAULT_DB_PATH
from services.database_manager import DatabaseManager
from services.auth_manager import AuthManager


@st.cache_resource
def get_db() -> DatabaseManager:
    # Ensure DB exists
    init_db(DEFAULT_DB_PATH)
    db = DatabaseManager(DEFAULT_DB_PATH)
    db.connect()
    return db


@st.cache_resource
def get_auth() -> AuthManager:
    auth = AuthManager(get_db())
    auth.ensure_default_admin()
    return auth


def require_login() -> None:
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = ""
    if "role" not in st.session_state:
        st.session_state.role = ""

    if not st.session_state.logged_in:
        st.error("You must be logged in to view this page.")
        if st.button("Go to Login"):
            st.switch_page("Home.py")
        st.stop()


def logout_button() -> None:
    st.divider()
    if st.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""
        st.switch_page("Home.py")
