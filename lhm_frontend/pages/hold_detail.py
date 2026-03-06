import streamlit as st
import pandas as pd

from lhm_frontend.app import require_admin, get_client
from lhm_frontend.api_client import APIError

require_admin()

st.title("Hold Detail")

client = get_client()

hold_id = st.session_state.get("selected_hold_id")
if not hold_id:
    st.warning("No hold selected. Go to Holds page to select one.")
    if st.button("Go to Holds"):
        st.switch_page("pages/holds.py")
    st.stop()

try:
    hold = client.get_hold(hold_id)
except APIError as e:
    st.error(f"Failed to load hold: {e.detail}")
    st.stop()

# --- Hold Metadata ---
st.subheader(f"{hold.get('matter_name', '')} (#{hold_id})")
col1, col2 = st.columns(2)
col1.write(f"**Status:** {hold.get('status', '')}")
col1.write(f"**Trigger Event:** {hold.get('trigger_event', '')}")
col2.write(f"**Created:** {hold.get('created_at', '')}")
col2.write(f"**Scope Subject Matter:** {hold.get('scope_subject_matter', '')}")
if hold.get("description"):
    st.write(f"**Description:** {hold['description']}")
if hold.get("scope_data_types"):
    st.write(f"**Data Types:** {', '.join(hold['scope_data_types']) if isinstance(hold['scope_data_types'], list) else hold['scope_data_types']}")
if hold.get("scope_date_start") or hold.get("scope_date_end"):
    st.write(f"**Scope Dates:** {hold.get('scope_date_start', 'N/A')} to {hold.get('scope_date_end', 'N/A')}")

# --- Lifecycle Actions ---
st.subheader("Actions")
action_col1, action_col2 = st.columns(2)
with action_col1:
    if hold.get("status") == "active":
        if st.button("Release Hold"):
            st.session_state.confirm_release = True
        if st.session_state.get("confirm_release"):
            st.warning("Are you sure you want to release this hold?")
            c1, c2 = st.columns(2)
            if c1.button("Yes, release"):
                try:
                    client.release_hold(hold_id)
                    st.session_state.pop("confirm_release", None)
                    st.success("Hold released.")
                    st.rerun()
                except APIError as e:
                    st.error(f"Failed: {e.detail}")
            if c2.button("Cancel release"):
                st.session_state.pop("confirm_release", None)
                st.rerun()

with action_col2:
    if hold.get("status") == "active":
        if st.button("Suspend Hold"):
            st.session_state.confirm_suspend = True
        if st.session_state.get("confirm_suspend"):
            st.warning("Are you sure you want to suspend this hold?")
            c1, c2 = st.columns(2)
            if c1.button("Yes, suspend"):
                try:
                    client.suspend_hold(hold_id)
                    st.session_state.pop("confirm_suspend", None)
                    st.success("Hold suspended.")
                    st.rerun()
                except APIError as e:
                    st.error(f"Failed: {e.detail}")
            if c2.button("Cancel suspend"):
                st.session_state.pop("confirm_suspend", None)
                st.rerun()

# --- Custodians ---
st.subheader("Custodians")
hold_custodians = hold.get("hold_custodians", [])
if hold_custodians:
    for hc in hold_custodians:
        custodian = hc.get("custodian", {})
        name = custodian.get("name", f"Custodian #{hc.get('custodian_id', '?')}")
        email = custodian.get("email", "")
        status = hc.get("status", "unknown")
        col_a, col_b, col_c = st.columns([3, 2, 1])
        col_a.write(f"**{name}** ({email})")
        col_b.write(f"Status: {status}")
        if col_c.button("Remove", key=f"rm_cust_{hc.get('custodian_id', hc.get('id'))}"):
            try:
                client.remove_custodian_from_hold(hold_id, hc["custodian_id"])
                st.success(f"Removed {name}.")
                st.rerun()
            except APIError as e:
                st.error(f"Failed: {e.detail}")
else:
    st.info("No custodians assigned.")

# --- Assign Custodians ---
with st.expander("Assign Custodians"):
    try:
        all_custodians = client.list_custodians()
        existing_ids = {hc.get("custodian_id") for hc in hold_custodians}
        available = [c for c in all_custodians if c["id"] not in existing_ids]
        if available:
            selected = st.multiselect(
                "Select custodians to assign",
                options=[c["id"] for c in available],
                format_func=lambda x: next((f"{c['name']} ({c['email']})" for c in available if c["id"] == x), str(x)),
            )
            if st.button("Assign Selected"):
                if selected:
                    try:
                        client.assign_custodians(hold_id, selected)
                        st.success("Custodians assigned.")
                        st.rerun()
                    except APIError as e:
                        st.error(f"Failed: {e.detail}")
        else:
            st.info("All custodians are already assigned.")
    except APIError as e:
        st.error(f"Failed to load custodians: {e.detail}")

# --- Send Notice ---
st.subheader("Notices")
with st.expander("Send Notice"):
    with st.form("send_notice_form"):
        notice_subject = st.text_input("Subject")
        notice_body = st.text_area("Body Template")
        notice_submitted = st.form_submit_button("Send Notice")
    if notice_submitted:
        if not notice_subject or not notice_body:
            st.error("Subject and body are required.")
        else:
            try:
                client.send_notice(hold_id, notice_subject, notice_body)
                st.success("Notice sent.")
                st.rerun()
            except APIError as e:
                st.error(f"Failed: {e.detail}")

try:
    notices = client.list_notices(hold_id)
    if notices:
        st.dataframe(pd.DataFrame(notices), use_container_width=True)
except APIError as e:
    st.error(f"Failed to load notices: {e.detail}")

# --- Reminders ---
st.subheader("Reminders")
if st.button("Send Immediate Reminder"):
    try:
        client.send_reminder(hold_id)
        st.success("Reminder sent to non-acknowledgers.")
    except APIError as e:
        st.error(f"Failed: {e.detail}")

with st.expander("Set Up Reminder Schedule"):
    with st.form("reminder_schedule_form"):
        freq_days = st.number_input("Frequency (days)", min_value=1, value=7)
        sched_submitted = st.form_submit_button("Create Schedule")
    if sched_submitted:
        try:
            client.create_reminder_schedule(hold_id, freq_days)
            st.success("Reminder schedule created.")
            st.rerun()
        except APIError as e:
            st.error(f"Failed: {e.detail}")

try:
    schedules = client.list_reminder_schedules(hold_id)
    if schedules:
        st.write("**Active Schedules:**")
        st.dataframe(pd.DataFrame(schedules), use_container_width=True)
except APIError as e:
    st.error(f"Failed to load schedules: {e.detail}")
