import streamlit as st
import pandas as pd

from lhm_frontend.app import require_admin, get_client
from lhm_frontend.api_client import APIError

require_admin()

st.title("Simulated Emails")

client = get_client()

try:
    emails = client.simulated_emails()
    if emails:
        for i, email in enumerate(emails):
            with st.expander(f"To: {email.get('to', '')} | Subject: {email.get('subject', '')} | Sent: {email.get('sent_at', '')}"):
                st.write(f"**From:** {email.get('from', '')}")
                st.write(f"**To:** {email.get('to', '')}")
                st.write(f"**Subject:** {email.get('subject', '')}")
                st.write(f"**Sent at:** {email.get('sent_at', '')}")
                st.divider()
                st.write(email.get("body", ""))
    else:
        st.info("No simulated emails found.")
except APIError as e:
    st.error(f"Failed to load simulated emails: {e.detail}")
