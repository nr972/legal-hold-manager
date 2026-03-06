import streamlit as st
import pandas as pd

from lhm_frontend.app import require_admin, get_client
from lhm_frontend.api_client import APIError

require_admin()

st.title("Dashboard")

client = get_client()

try:
    summary = client.dashboard_summary()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Active Holds", summary.get("active_holds", 0))
    col2.metric("Total Custodians", summary.get("total_custodians", 0))
    col3.metric("Acknowledgment Rate", f"{summary.get('acknowledgment_rate', 0):.0%}")
    col4.metric("Overdue", summary.get("overdue_count", 0))

    st.subheader("Holds Overview")
    holds_overview = client.dashboard_holds_overview()
    if holds_overview:
        st.dataframe(pd.DataFrame(holds_overview), use_container_width=True)
    else:
        st.info("No holds found.")

    st.subheader("Overdue Custodians")
    overdue = client.dashboard_overdue()
    if overdue:
        st.dataframe(pd.DataFrame(overdue), use_container_width=True)
    else:
        st.info("No overdue custodians.")
except APIError as e:
    st.error(f"Failed to load dashboard: {e.detail}")
