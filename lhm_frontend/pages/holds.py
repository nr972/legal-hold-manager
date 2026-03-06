import streamlit as st
import pandas as pd

from lhm_frontend.app import require_admin, get_client
from lhm_frontend.api_client import APIError

require_admin()

st.title("Holds")

client = get_client()

# --- Filter ---
status_filter = st.selectbox("Filter by status", ["all", "active", "released", "suspended"])
status_param = None if status_filter == "all" else status_filter

# --- Create Hold ---
with st.expander("Create New Hold"):
    with st.form("create_hold_form"):
        matter_name = st.text_input("Matter Name")
        description = st.text_area("Description")
        trigger_event = st.text_input("Trigger Event")
        scope_data_types = st.text_input("Scope Data Types (comma-separated)")
        scope_date_start = st.date_input("Scope Date Start", value=None)
        scope_date_end = st.date_input("Scope Date End", value=None)
        scope_subject_matter = st.text_input("Scope Subject Matter")
        create_submitted = st.form_submit_button("Create Hold")

    if create_submitted:
        if not matter_name or not trigger_event or not scope_subject_matter:
            st.error("Matter Name, Trigger Event, and Scope Subject Matter are required.")
        else:
            data = {
                "matter_name": matter_name,
                "description": description,
                "trigger_event": trigger_event,
                "scope_data_types": [s.strip() for s in scope_data_types.split(",") if s.strip()],
                "scope_subject_matter": scope_subject_matter,
            }
            if scope_date_start:
                data["scope_date_start"] = scope_date_start.isoformat()
            if scope_date_end:
                data["scope_date_end"] = scope_date_end.isoformat()
            try:
                client.create_hold(data)
                st.success("Hold created successfully.")
                st.rerun()
            except APIError as e:
                st.error(f"Failed to create hold: {e.detail}")

# --- List Holds ---
try:
    holds = client.list_holds(status=status_param)
    if holds:
        df = pd.DataFrame(holds)
        display_cols = [c for c in ["id", "matter_name", "status", "created_at"] if c in df.columns]
        st.dataframe(df[display_cols] if display_cols else df, use_container_width=True)

        st.subheader("View Hold Detail")
        hold_ids = [h["id"] for h in holds]
        selected_id = st.selectbox("Select a hold to view details", hold_ids, format_func=lambda x: f"Hold #{x} - {next((h['matter_name'] for h in holds if h['id'] == x), '')}")
        if st.button("Go to Hold Detail"):
            st.session_state.selected_hold_id = selected_id
            st.switch_page("pages/hold_detail.py")
    else:
        st.info("No holds found.")
except APIError as e:
    st.error(f"Failed to load holds: {e.detail}")
