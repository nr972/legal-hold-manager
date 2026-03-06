import streamlit as st
import pandas as pd

from lhm_frontend.app import require_admin, get_client
from lhm_frontend.api_client import APIError

require_admin()

st.title("Audit Log")

client = get_client()

# --- Filters ---
col1, col2 = st.columns(2)
action_filter = col1.text_input("Filter by action")
entity_filter = col2.text_input("Filter by entity type")

# --- Pagination ---
if "audit_skip" not in st.session_state:
    st.session_state.audit_skip = 0

PAGE_SIZE = 50

try:
    entries = client.audit_log(
        action=action_filter if action_filter else None,
        entity_type=entity_filter if entity_filter else None,
        skip=st.session_state.audit_skip,
        limit=PAGE_SIZE,
    )

    if entries:
        df = pd.DataFrame(entries)
        st.dataframe(df, use_container_width=True)

        nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])
        if st.session_state.audit_skip > 0:
            if nav_col1.button("Previous"):
                st.session_state.audit_skip = max(0, st.session_state.audit_skip - PAGE_SIZE)
                st.rerun()
        nav_col2.write(f"Showing entries {st.session_state.audit_skip + 1} - {st.session_state.audit_skip + len(entries)}")
        if len(entries) == PAGE_SIZE:
            if nav_col3.button("Next"):
                st.session_state.audit_skip += PAGE_SIZE
                st.rerun()
    else:
        st.info("No audit log entries found.")
except APIError as e:
    st.error(f"Failed to load audit log: {e.detail}")
