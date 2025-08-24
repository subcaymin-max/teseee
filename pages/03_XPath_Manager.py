import streamlit as st
import pandas as pd
from src.storage import ensure_db, list_xpaths, add_xpath, delete_xpath, load_yaml_defaults, list_clients, update_client_field
from src.scraper import test_xpath_from_url, test_xpath_from_html
from src.utils import SITES, FIELDS

st.set_page_config(page_title="XPath Manager", page_icon=None, layout="wide")
ensure_db()

st.title("XPath Manager")

site = st.selectbox("Site", SITES)
field = st.selectbox("Field", FIELDS)

st.subheader("Existing XPaths")
xlist = list_xpaths(site, field)
if xlist:
    df = pd.DataFrame(xlist).sort_values(by="priority").reset_index(drop=True)
    st.dataframe(df[["id","site","field","priority","xpath"]], use_container_width=True, hide_index=True)
    to_delete = st.multiselect("Delete IDs", df["id"].tolist())
    if st.button("Delete Selected"):
        for xid in to_delete:
            delete_xpath(xid)
        st.success("Deleted. Refresh to see updates.")
else:
    st.info("No custom XPaths yet. Defaults from YAML will be used.")

st.divider()
st.subheader("Add & Test XPath")

with st.form("add_xpath_form", clear_on_submit=False):
    xpath = st.text_input("XPath", placeholder="//h1//text() or //a[contains(.,'Website')]")
    priority = st.number_input("Priority (lower runs first)", min_value=1, value=1, step=1)
    test_mode = st.radio("Test Source", ["URL", "Pasted HTML"], horizontal=True)
    sample_url = st.text_input("URL (if testing via URL)", placeholder="https://...") if test_mode == "URL" else ""
    pasted_html = st.text_area("Pasted HTML (ignored if URL mode)", height=200) if test_mode == "Pasted HTML" else ""
    tested = st.form_submit_button("Test XPath")

    selected_value = None
    selected_href = None

    if tested and xpath.strip():
        if test_mode == "URL":
            with st.spinner("Fetching & testing..."):
                res = test_xpath_from_url(sample_url.strip(), xpath.strip(), field)
            st.write("HTTP status:", res.get("status"))
            if "preview" in res and res.get("preview"):
                with st.expander("Preview of fetched HTML (first 1000 chars)"):
                    st.code(res["preview"])
        else:
            with st.spinner("Parsing & testing pasted HTML..."):
                res = test_xpath_from_html(pasted_html, xpath.strip(), field)

        if not res.get("ok"):
            st.error(res.get("error"))
        else:
            if field == "website":
                results = res.get("results", [])
                if results:
                    df = pd.DataFrame(results)
                    st.dataframe(df, use_container_width=True, height=260)
                    idx = st.number_input("Pick a result row to use", min_value=0, max_value=len(results)-1, value=0, step=1)
                    picked = results[int(idx)]
                    selected_value = picked.get("anchor", "")
                    selected_href = picked.get("href", "")
                    st.write("Selected:", picked)
                else:
                    st.warning("No results from that XPath.")
            else:
                vals = res.get("results", [])
                if vals:
                    df = pd.DataFrame({"value": vals})
                    st.dataframe(df, use_container_width=True, height=260)
                    idx = st.number_input("Pick a result row to use", min_value=0, max_value=len(vals)-1, value=0, step=1)
                    selected_value = vals[int(idx)]
                    st.write("Selected:", selected_value)
                else:
                    st.warning("No results from that XPath.")

    save_clicked = st.form_submit_button("Save XPath")
    if save_clicked and xpath.strip():
        add_xpath(site, field, priority, xpath.strip())
        st.success("XPath saved. Refresh above to see it listed.")

st.divider()
st.subheader("Apply Selected Result to SSOT")
if 'selected_value' not in st.session_state:
    st.session_state['selected_value'] = None
if 'selected_href' not in st.session_state:
    st.session_state['selected_href'] = None

try:
    if selected_value is not None:
        st.session_state['selected_value'] = selected_value
    if selected_href is not None:
        st.session_state['selected_href'] = selected_href
except NameError:
    pass

clients = list_clients()
if not clients:
    st.info("No clients available.")
else:
    c_map = {f"{c['name']} (ID {c['id']})": c['id'] for c in clients}
    c_choice = st.selectbox("Client", list(c_map.keys()))
    cid = c_map[c_choice]

    if st.session_state['selected_value'] is None and st.session_state['selected_href'] is None:
        st.info("Run a test and pick a result first.")
    else:
        if field == "website":
            href = st.session_state['selected_href'] or ""
            st.text_input("Chosen href", value=href, key="chosen_href_display")
            if st.button("Set SSOT Website to chosen href"):
                update_client_field(cid, "ssot_website", href)
                st.success("SSOT Website updated.")
        else:
            val = st.session_state['selected_value'] or ""
            st.text_area(f"Chosen {field.title()} value", value=val, key="chosen_val_display", height=100)
            field_map = {"name":"ssot_name","address":"ssot_address","phone":"ssot_phone","hours":"ssot_hours"}
            if st.button(f"Set SSOT {field.title()} to chosen value"):
                update_client_field(cid, field_map[field], val)
                st.success(f"SSOT {field.title()} updated.")
