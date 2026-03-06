import streamlit as st

from lhm_frontend.app import get_client, decode_jwt_payload, API_BASE_URL
from lhm_frontend.api_client import APIClient, APIError

st.title("Legal Hold Manager")
st.subheader("Login")

with st.form("login_form"):
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Login")

if submitted:
    if not email or not password:
        st.error("Please enter both email and password.")
    else:
        try:
            client = APIClient(API_BASE_URL)
            result = client.login(email, password)
            token = result["access_token"]
            payload = decode_jwt_payload(token)

            st.session_state.token = token
            st.session_state.user_email = payload.get("sub", email)
            st.session_state.user_role = payload.get("role", "custodian")
            st.session_state.user_id = payload.get("user_id")
            st.rerun()
        except APIError as e:
            st.error(f"Login failed: {e.detail}")
        except Exception as e:
            st.error(f"Connection error: {e}")
