import streamlit as st

from app_utils import get_auth

st.set_page_config(page_title="Intelligence Platform", page_icon="🧠", layout="centered")

auth = get_auth()

# ---- Session state defaults ----
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "role" not in st.session_state:
    st.session_state.role = ""

st.title("🧠 Francis Intelligence Platform")
st.caption("Login to access Cybersecurity, Data Science, and IT Operations tools.")

# Already logged in → jump to dashboard
if st.session_state.logged_in:
    st.success(f"Logged in as **{st.session_state.username}** ({st.session_state.role}).")
    if st.button("Go to Dashboard", type="primary"):
        st.switch_page("pages/1_📊_Dashboard.py")
    st.stop()

# Tabs: Login / Register
login_tab, register_tab = st.tabs(["Login", "Register"])

with login_tab:
    st.subheader("Login")
    u = st.text_input("Username", key="login_u")
    p = st.text_input("Password", type="password", key="login_p")

    if st.button("Log in", type="primary"):
        res = auth.login_user(u, p)
        if res.ok:
            st.session_state.logged_in = True
            st.session_state.username = res.username or ""
            st.session_state.role = res.role or "user"
            st.success("Welcome!")
            st.switch_page("pages/1_Dashboard.py")
        else:
            st.error(res.error or "Login failed.")

with register_tab:
    st.subheader("Create an account")
    new_u = st.text_input("Username", key="reg_u")
    new_p = st.text_input("Password", type="password", key="reg_p")
    new_p2 = st.text_input("Confirm password", type="password", key="reg_p2")
    role = st.selectbox(
        "Role",
        ["cybersecurity", "data_science", "it_operations"],
        help="This controls which domain page you see first and the AI assistant persona.",
    )

    if st.button("Create account"):
        if not new_u or not new_p:
            st.warning("Please fill in all fields.")
        elif new_p != new_p2:
            st.error("Passwords do not match.")
        else:
            res = auth.register_user(new_u, new_p, role)
            if res.ok:
                st.success("Account created. You can now log in.")
            else:
                st.error(res.error or "Registration failed.")

st.divider()
with st.expander("Default admin account (for testing)"):
    st.write("Username: **admin**")
    st.write("Password: **admin123**")
