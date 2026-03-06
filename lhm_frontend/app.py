import os
import json
import base64

import streamlit as st
import streamlit.components.v1 as components

from lhm_frontend.api_client import APIClient

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")


def get_client() -> APIClient:
    token = st.session_state.get("token")
    return APIClient(API_BASE_URL, token=token)


def decode_jwt_payload(token: str) -> dict:
    payload = token.split(".")[1]
    # Add padding
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))


def is_authenticated() -> bool:
    return "token" in st.session_state and st.session_state.token is not None


def get_user_role() -> str:
    return st.session_state.get("user_role", "")


def require_auth():
    if not is_authenticated():
        st.warning("Please log in to access this page.")
        st.stop()


def require_admin():
    require_auth()
    if get_user_role() != "admin":
        st.error("Admin access required.")
        st.stop()


_SHUTDOWN_HTML = """
<script>
// Take over the parent document to suppress Streamlit's reconnection UI.
// This runs inside an iframe, so we write to the top-level document.
(function() {
    var doc = window.parent.document;
    doc.open();
    doc.write('<!DOCTYPE html><html><head><meta charset="utf-8">' +
        '<title>Legal Hold Manager</title>' +
        '<style>' +
        'body{margin:0;display:flex;align-items:center;justify-content:center;' +
        'min-height:100vh;background:#f8f9fa;font-family:-apple-system,BlinkMacSystemFont,' +
        '"Segoe UI",Roboto,sans-serif;color:#333}' +
        '.card{text-align:center;background:#fff;padding:3rem;border-radius:12px;' +
        'box-shadow:0 2px 12px rgba(0,0,0,0.08);max-width:460px}' +
        'h1{margin:0 0 1rem;font-size:1.5rem}' +
        'p{margin:0.5rem 0;color:#666;line-height:1.5}' +
        '.check{font-size:3rem;margin-bottom:1rem}' +
        '</style></head><body>' +
        '<div class="card">' +
        '<div class="check">&#10003;</div>' +
        '<h1>App Has Been Shut Down</h1>' +
        '<p>All services have been stopped successfully.</p>' +
        '<p style="margin-top:1.5rem;font-size:0.9rem;color:#999;">' +
        'You can close this tab.</p>' +
        '</div></body></html>');
    doc.close();
})();
</script>
"""


def _show_shutdown_page():
    """Replace the entire page with a clean shutdown message.
    Uses components.html to inject JS that overwrites the parent document,
    preventing Streamlit from showing its 'connection lost' overlay."""
    components.html(_SHUTDOWN_HTML, height=0)


def main():
    st.set_page_config(page_title="Legal Hold Manager", page_icon="???", layout="wide")

    if not is_authenticated():
        login_page = st.Page("pages/login.py", title="Login", default=True)
        nav = st.navigation([login_page])
        nav.run()
    else:
        role = get_user_role()

        if role == "admin":
            pages = [
                st.Page("pages/dashboard.py", title="Dashboard", default=True),
                st.Page("pages/holds.py", title="Holds"),
                st.Page("pages/hold_detail.py", title="Hold Detail"),
                st.Page("pages/custodians.py", title="Custodians"),
                st.Page("pages/audit_log.py", title="Audit Log"),
                st.Page("pages/simulated_emails.py", title="Simulated Emails"),
            ]
        else:
            pages = [
                st.Page("pages/my_holds.py", title="My Holds", default=True),
            ]

        # Check if shutdown was triggered — replace entire page before Streamlit
        # detects the lost connection and shows its reconnection toast
        if st.session_state.get("shutdown_triggered"):
            _show_shutdown_page()
            st.stop()
            return

        with st.sidebar:
            st.write(f"Logged in as **{st.session_state.get('user_email', '')}** ({role})")
            if st.button("Logout"):
                for key in ["token", "user_role", "user_email", "user_id"]:
                    st.session_state.pop(key, None)
                st.rerun()
            if role == "admin":
                st.divider()
                if st.button("Shutdown App", type="secondary"):
                    st.session_state["shutdown_confirm"] = True
                    st.rerun()
                if st.session_state.get("shutdown_confirm"):
                    st.warning("This will stop all services.")
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Confirm Shutdown", type="primary"):
                            try:
                                client = get_client()
                                client.shutdown()
                            except Exception:
                                pass  # Server may close before responding
                            st.session_state["shutdown_triggered"] = True
                            st.session_state.pop("shutdown_confirm", None)
                            st.rerun()
                    with col2:
                        if st.button("Cancel"):
                            st.session_state.pop("shutdown_confirm", None)
                            st.rerun()

        nav = st.navigation(pages)
        nav.run()


if __name__ == "__main__":
    main()
