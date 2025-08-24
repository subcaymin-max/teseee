import streamlit as st
from src.storage import ensure_db, list_clients, get_client_by_id

st.set_page_config(page_title="Dashboard", page_icon=None, layout="wide")
ensure_db()

st.title("Dashboard")

clients = list_clients()
if not clients:
    st.info("No clients yet. Add one in Client Manager.")
    st.stop()

client_names = {f"{c['name']} (ID {c['id']})": c['id'] for c in clients}
choice = st.selectbox("Client", list(client_names.keys()))
client_id = client_names[choice]
client = get_client_by_id(client_id)

tab_ssot, tab_note = st.tabs(["SSOT", "Note"])

with tab_ssot:
    st.markdown('<div class="rounded-box">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Single Source of Truth</div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        st.write("**Name**")
        st.text(client.get("ssot_name","") or "—")
        st.write("**Phone**")
        st.text(client.get("ssot_phone","") or "—")
        st.write("**Website**")
        st.text(client.get("ssot_website","") or "—")
    with right:
        st.write("**Address**")
        st.text(client.get("ssot_address","") or "—")
        st.write("**Hours**")
        st.text(client.get("ssot_hours","") or "—")
    st.markdown('</div>', unsafe_allow_html=True)

with tab_note:
    st.info("To avoid blocking from some sites during deploy, use XPath Manager → Test via URL or Pasted HTML, then apply results to SSOT.")
