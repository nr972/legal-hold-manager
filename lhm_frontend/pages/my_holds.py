import streamlit as st
import pandas as pd

from lhm_frontend.app import require_auth, get_client
from lhm_frontend.api_client import APIError

require_auth()

st.title("My Holds")

client = get_client()

try:
    holds = client.my_holds()
    if holds:
        for hold in holds:
            with st.container():
                col1, col2, col3 = st.columns([3, 2, 1])
                col1.write(f"**{hold.get('matter_name', 'Untitled')}**")
                col1.write(hold.get("description", ""))

                status = hold.get("status", "pending")
                col2.write(f"Status: **{status}**")
                if hold.get("acknowledged_at"):
                    col2.write(f"Acknowledged: {hold['acknowledged_at']}")

                if status != "acknowledged":
                    if col3.button("Acknowledge", key=f"ack_{hold.get('hold_id', hold.get('id'))}"):
                        try:
                            client.acknowledge_hold(hold.get("hold_id", hold.get("id")))
                            st.success("Hold acknowledged.")
                            st.rerun()
                        except APIError as e:
                            st.error(f"Failed: {e.detail}")
                st.divider()
    else:
        st.info("You have no active holds assigned.")
except APIError as e:
    st.error(f"Failed to load holds: {e.detail}")
