import streamlit as st
from src.storage import ensure_db

st.set_page_config(page_title="Listings Consistency Agent", page_icon=None, layout="wide")
ensure_db()

st.title("Listings Consistency Agent")
st.write("Use the sidebar to navigate.")
st.page_link("pages/01_Dashboard.py", label="Dashboard")
st.page_link("pages/02_Client_Manager.py", label="Client Manager")
st.page_link("pages/03_XPath_Manager.py", label="XPath Manager")
st.page_link("pages/04_All_XPaths.py", label="All XPaths")

st.markdown('''
<style>
.rounded-box { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 14px; padding: 16px; }
.section-title { font-weight: 600; font-size: 1.05rem; margin-bottom: 0.25rem; }
</style>
''', unsafe_allow_html=True)
