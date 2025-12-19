import streamlit as st
import pandas as pd

from app_utils import require_login, logout_button, get_db

st.set_page_config(page_title='Data Science', page_icon='📊', layout='wide')
require_login()

db = get_db()

@st.cache_data(show_spinner=False)
def get_df() -> pd.DataFrame:
    rows = db.fetch_all('SELECT id, name, source, category, size FROM datasets_metadata ORDER BY id DESC')
    return pd.DataFrame(rows)

st.title('📊 Data Science – Datasets Metadata')

df = get_df()

# KPIs
count = len(df)
size_total = int(df['size'].fillna(0).sum()) if not df.empty else 0
c1, c2 = st.columns(2)
c1.metric('Datasets', count)
c2.metric('Total bytes', f"{size_total:,}")

if not df.empty:
    st.subheader('Dataset sizes')
    chart_df = df[['name','size']].copy()
    chart_df['size_mb'] = chart_df['size'].fillna(0) / (1024*1024)
    st.bar_chart(chart_df.set_index('name')['size_mb'])

st.subheader('Dataset List')
st.dataframe(df, use_container_width=True, hide_index=True)

with st.expander('Add / Update / Delete'):
    tab_add, tab_update, tab_delete = st.tabs(['Add', 'Update', 'Delete'])

    with tab_add:
        with st.form('add_ds', clear_on_submit=True):
            name = st.text_input('Name')
            source = st.text_input('Source')
            category = st.text_input('Category')
            size = st.number_input('Size (bytes)', min_value=0, value=0, step=1024)
            ok = st.form_submit_button('Add', type='primary')
        if ok and name:
            db.execute('INSERT INTO datasets_metadata (name, source, category, size) VALUES (?, ?, ?, ?)', (name, source, category, int(size)))
            st.success('Dataset added.'); st.cache_data.clear(); st.rerun()

    with tab_update:
        if df.empty:
            st.info('No datasets to update.')
        else:
            ds_id = st.selectbox('Dataset', df['id'].tolist(), format_func=lambda i: f"#{i} – {df.loc[df['id']==i,'name'].values[0]}")
            row = df[df['id']==ds_id].iloc[0]
            new_name = st.text_input('Name', row['name'])
            new_source = st.text_input('Source', row.get('source') or '')
            new_category = st.text_input('Category', row.get('category') or '')
            new_size = st.number_input('Size (bytes)', min_value=0, value=int(row.get('size') or 0), step=1024)
            if st.button('Update', type='primary'):
                db.execute('UPDATE datasets_metadata SET name=?, source=?, category=?, size=? WHERE id=?', (new_name, new_source, new_category, int(new_size), int(ds_id)))
                st.success('Updated.'); st.cache_data.clear(); st.rerun()

    with tab_delete:
        if df.empty:
            st.info('No datasets to delete.')
        else:
            del_id = st.selectbox('Dataset to delete', df['id'].tolist())
            st.warning('This cannot be undone.')
            if st.button('Delete', type='primary'):
                db.execute('DELETE FROM datasets_metadata WHERE id=?', (int(del_id),))
                st.success('Deleted.'); st.cache_data.clear(); st.rerun()

logout_button()
