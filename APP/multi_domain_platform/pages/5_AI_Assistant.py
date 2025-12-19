import streamlit as st

from app_utils import require_login, logout_button, get_db
from services.ai_assistant import AIAssistant

st.set_page_config(page_title='AI Assistant', page_icon='🤖', layout='wide')
require_login()

db = get_db()
api_key = st.secrets.get('OPENAI_API_KEY', None)
ai = AIAssistant(api_key)

PROMPTS = {
    'cybersecurity': """You are a cybersecurity expert assistant.
- Analyze incidents and threats
- Provide technical guidance and step-by-step mitigation
- Be concise and actionable
""",
    'data_science': """You are a data science expert assistant.
- Help with data cleaning, analysis, and visualizations
- Suggest appropriate methods and explain briefly
""",
    'it_operations': """You are an IT operations expert assistant.
- Triage support tickets
- Suggest troubleshooting steps and next actions
""",
    'admin': "You are a helpful assistant for the platform."
}

def current_system_prompt() -> str:
    role = (st.session_state.role or 'admin').lower()
    return PROMPTS.get(role, PROMPTS['admin'])

# Sidebar controls
with st.sidebar:
    st.header('💬 Chat Controls')
    if st.button('🗑️ Clear Chat', use_container_width=True):
        st.session_state.messages = [{'role':'system','content': current_system_prompt()}]
        st.rerun()

    st.divider()
    st.subheader('Optional context')
    ctx = st.checkbox('Include a selected record in the next message', value=False)
    ctx_text = ''
    if ctx:
        role = (st.session_state.role or '').lower()
        if role == 'cybersecurity':
            rows = db.fetch_all('SELECT id, title, severity, status, date FROM cyber_incidents ORDER BY id DESC LIMIT 50')
            if rows:
                pick = st.selectbox('Incident', rows, format_func=lambda r: f"#{r['id']} – {r['title']} ({r['severity']})")
                ctx_text = f"\n\nContext incident:\nTitle: {pick['title']}\nSeverity: {pick['severity']}\nStatus: {pick['status']}\nDate: {pick['date']}\n"
        elif role == 'data_science':
            rows = db.fetch_all('SELECT id, name, source, category, size FROM datasets_metadata ORDER BY id DESC LIMIT 50')
            if rows:
                pick = st.selectbox('Dataset', rows, format_func=lambda r: f"#{r['id']} – {r['name']} ({r.get('category')})")
                ctx_text = f"\n\nContext dataset:\nName: {pick['name']}\nSource: {pick.get('source')}\nCategory: {pick.get('category')}\nSize(bytes): {pick.get('size')}\n"
        elif role == 'it_operations':
            rows = db.fetch_all('SELECT id, title, priority, status, created_date FROM it_tickets ORDER BY id DESC LIMIT 50')
            if rows:
                pick = st.selectbox('Ticket', rows, format_func=lambda r: f"#{r['id']} – {r['title']} ({r['priority']})")
                ctx_text = f"\n\nContext ticket:\nTitle: {pick['title']}\nPriority: {pick['priority']}\nStatus: {pick['status']}\nCreated: {pick['created_date']}\n"

st.title('🤖 AI Assistant')


if 'messages' not in st.session_state:
    st.session_state.messages = [{'role':'system','content': current_system_prompt()}]
else:
    # Keep system prompt aligned with current role
    if st.session_state.messages and st.session_state.messages[0].get('role') == 'system':
        st.session_state.messages[0]['content'] = current_system_prompt()

# Display history
for m in st.session_state.messages:
    if m['role'] == 'system':
        continue
    with st.chat_message(m['role']):
        st.write(m['content'])

user_input = st.chat_input('Type your message...')
if user_input:
    full_user = user_input + (ctx_text if ctx else '')
    st.session_state.messages.append({'role':'user','content': full_user})
    with st.chat_message('user'):
        st.write(user_input)

    with st.chat_message('assistant'):
        placeholder = st.empty()
        # Non-streaming for simplicity and library compatibility
        reply = ai.chat(st.session_state.messages)
        placeholder.write(reply)

    st.session_state.messages.append({'role':'assistant','content': reply})

logout_button()
