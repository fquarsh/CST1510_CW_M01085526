import streamlit as st
import pandas as pd

from app_utils import require_login, logout_button, get_db

st.set_page_config(page_title='IT Operations', page_icon='💻', layout='wide')
require_login()

db = get_db()

@st.cache_data(show_spinner=False)
def get_df() -> pd.DataFrame:
    rows = db.fetch_all('SELECT id, title, priority, status, created_date FROM it_tickets ORDER BY id DESC')
    return pd.DataFrame(rows)

st.title('💻 IT Operations – Tickets')

df = get_df()

open_count = int((df['status'].str.lower() == 'open').sum()) if not df.empty else 0
high_pri = int((df['priority'].str.lower() == 'high').sum()) if not df.empty else 0
resolved = int((df['status'].str.lower() == 'resolved').sum()) if not df.empty else 0

c1,c2,c3 = st.columns(3)
c1.metric('Open tickets', open_count)
c2.metric('High priority', high_pri)
c3.metric('Resolved', resolved)

st.subheader('Ticket List')
st.dataframe(df, use_container_width=True, hide_index=True)

with st.expander('Add / Update / Delete'):
    tab_add, tab_update, tab_delete = st.tabs(['Add', 'Update status', 'Delete'])

    with tab_add:
        with st.form('add_ticket', clear_on_submit=True):
            title = st.text_input('Title')
            priority = st.selectbox('Priority', ['Low','Medium','High'])
            status = st.selectbox('Status', ['open','in progress','resolved'])
            created = st.date_input('Created date')
            submitted = st.form_submit_button('Add', type='primary')
        if submitted and title:
            db.execute('INSERT INTO it_tickets (title, priority, status, created_date) VALUES (?, ?, ?, ?)', (title, priority, status, str(created)))
            st.success('Ticket added.'); st.cache_data.clear(); st.rerun()

    with tab_update:
        if df.empty:
            st.info('No tickets to update.')
        else:
            ticket_id = st.selectbox('Ticket', df['id'].tolist(), format_func=lambda i: f"#{i} – {df.loc[df['id']==i,'title'].values[0]}")
            new_status = st.selectbox('New status', ['open','in progress','resolved'])
            if st.button('Update', type='primary'):
                db.execute('UPDATE it_tickets SET status=? WHERE id=?', (new_status, int(ticket_id)))
                st.success('Updated.'); st.cache_data.clear(); st.rerun()

    with tab_delete:
        if df.empty:
            st.info('No tickets to delete.')
        else:
            del_id = st.selectbox('Ticket to delete', df['id'].tolist())
            st.warning('This cannot be undone.')
            if st.button('Delete', type='primary'):
                db.execute('DELETE FROM it_tickets WHERE id=?', (int(del_id),))
                st.success('Deleted.'); st.cache_data.clear(); st.rerun()

logout_button()
