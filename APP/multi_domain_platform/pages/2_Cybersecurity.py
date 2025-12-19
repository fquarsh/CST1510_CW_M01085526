import streamlit as st
import pandas as pd

from app_utils import require_login, logout_button, get_db

st.set_page_config(page_title='Cybersecurity', page_icon='🛡️', layout='wide')
require_login()

db = get_db()

@st.cache_data(show_spinner=False)
def get_incident_df() -> pd.DataFrame:
    rows = db.fetch_all('SELECT id, title, severity, status, date FROM cyber_incidents ORDER BY id DESC')
    return pd.DataFrame(rows)

st.title('🛡️ Cybersecurity – Incidents')

df = get_incident_df()

# --- KPIs ---
open_count = int((df['status'].str.lower() == 'open').sum()) if not df.empty else 0
crit_count = int((df['severity'].str.lower() == 'critical').sum()) if not df.empty else 0
high_count = int((df['severity'].str.lower() == 'high').sum()) if not df.empty else 0

c1, c2, c3 = st.columns(3)
c1.metric('Open incidents', open_count)
c2.metric('Critical', crit_count)
c3.metric('High', high_count)

st.subheader('Incident List')
st.dataframe(df, use_container_width=True, hide_index=True)

with st.expander('Add / Update / Delete'):
    tab_add, tab_update, tab_delete = st.tabs(['Add', 'Update status', 'Delete'])

    with tab_add:
        with st.form('add_incident', clear_on_submit=True):
            title = st.text_input('Title')
            severity = st.selectbox('Severity', ['Low','Medium','High','Critical'])
            status = st.selectbox('Status', ['open','in progress','resolved'])
            date = st.date_input('Date')
            submitted = st.form_submit_button('Add', type='primary')
        if submitted and title:
            db.execute(
                'INSERT INTO cyber_incidents (title, severity, status, date) VALUES (?, ?, ?, ?)',
                (title, severity, status, str(date))
            )
            st.success('Incident added.')
            st.cache_data.clear()
            st.rerun()

    with tab_update:
        if df.empty:
            st.info('No incidents to update.')
        else:
            inc_id = st.selectbox('Incident', df['id'].tolist(), format_func=lambda i: f"#{i} – {df.loc[df['id']==i,'title'].values[0]}")
            new_status = st.selectbox('New status', ['open','in progress','resolved'])
            if st.button('Update', type='primary'):
                db.execute('UPDATE cyber_incidents SET status = ? WHERE id = ?', (new_status, int(inc_id)))
                st.success('Status updated.')
                st.cache_data.clear(); st.rerun()

    with tab_delete:
        if df.empty:
            st.info('No incidents to delete.')
        else:
            del_id = st.selectbox('Incident to delete', df['id'].tolist())
            st.warning('This cannot be undone.')
            if st.button('Delete', type='primary'):
                db.execute('DELETE FROM cyber_incidents WHERE id = ?', (int(del_id),))
                st.success('Deleted.')
                st.cache_data.clear(); st.rerun()

logout_button()
