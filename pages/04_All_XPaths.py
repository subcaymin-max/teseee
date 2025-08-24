import streamlit as st
import pandas as pd
from src.storage import ensure_db, list_all_xpaths
from src.utils import SITES

st.set_page_config(page_title="All XPaths", page_icon=None, layout="wide")
ensure_db()

st.title("All XPaths (Grouped by Site)")

rows = list_all_xpaths()
if not rows:
    st.info("No saved XPaths yet. Add some in XPath Manager.")
else:
    df = pd.DataFrame(rows).sort_values(by=["site","field","priority"]).reset_index(drop=True)
    for site in SITES:
        sdf = df[df["site"] == site]
        if not sdf.empty:
            st.subheader(site.capitalize())
            st.dataframe(sdf[["id","field","priority","xpath"]], use_container_width=True, hide_index=True)
