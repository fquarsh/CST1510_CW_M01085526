import streamlit as st

from app_utils import require_login, logout_button

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

require_login()

st.title("📊 Dashboard")
st.success(f"Welcome, **{st.session_state.username}**")
st.caption(f"Role: `{st.session_state.role}`")

st.write("Choose a workspace:")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🛡️ Cybersecurity")
    st.write("Incidents, severity trends, triage")
    if st.button("Open Cybersecurity", use_container_width=True):
        st.switch_page("pages/2_Cybersecurity.py")

with col2:
    st.subheader("📈 Data Science")
    st.write("Datasets, size & quality exploration")
    if st.button("Open Data Science", use_container_width=True):
        st.switch_page("pages/3_Data_Science.py")

with col3:
    st.subheader("💻 IT Operations")
    st.write("Helpdesk tickets, priorities, status")
    if st.button("Open IT Operations", use_container_width=True):
        st.switch_page("pages/4_IT_Operations.py")

st.divider()

st.subheader("🤖 AI Assistant")
st.write("Ask questions and get domain-specific guidance (requires OpenAI API key).")
if st.button("Open AI Assistant", use_container_width=True):
    st.switch_page("pages/5_AI_Assistant.py")

logout_button()
