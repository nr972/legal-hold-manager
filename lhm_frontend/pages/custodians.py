import streamlit as st
import pandas as pd

from lhm_frontend.app import require_admin, get_client
from lhm_frontend.api_client import APIError

require_admin()

st.title("Custodians")

client = get_client()

# --- Search ---
search = st.text_input("Search by name or email")

# --- Create Custodian ---
with st.expander("Create New Custodian"):
    with st.form("create_custodian_form"):
        name = st.text_input("Name")
        email = st.text_input("Email")
        department = st.text_input("Department")
        create_submitted = st.form_submit_button("Create Custodian")

    if create_submitted:
        if not name or not email:
            st.error("Name and email are required.")
        else:
            data = {"name": name, "email": email}
            if department:
                data["department"] = department
            try:
                client.create_custodian(data)
                st.success("Custodian created.")
                st.rerun()
            except APIError as e:
                st.error(f"Failed: {e.detail}")

# --- List Custodians ---
try:
    custodians = client.list_custodians(search=search if search else None)
    if custodians:
        df = pd.DataFrame(custodians)
        st.dataframe(df, use_container_width=True)

        # --- Edit Custodian ---
        st.subheader("Edit Custodian")
        cust_options = {c["id"]: f"{c['name']} ({c['email']})" for c in custodians}
        selected_id = st.selectbox("Select custodian", options=list(cust_options.keys()), format_func=lambda x: cust_options[x])

        selected_cust = next((c for c in custodians if c["id"] == selected_id), None)
        if selected_cust:
            with st.form("edit_custodian_form"):
                edit_name = st.text_input("Name", value=selected_cust.get("name", ""))
                edit_email = st.text_input("Email", value=selected_cust.get("email", ""))
                edit_dept = st.text_input("Department", value=selected_cust.get("department", "") or "")
                edit_submitted = st.form_submit_button("Update Custodian")

            if edit_submitted:
                update_data = {"name": edit_name, "email": edit_email}
                if edit_dept:
                    update_data["department"] = edit_dept
                try:
                    client.update_custodian(selected_id, update_data)
                    st.success("Custodian updated.")
                    st.rerun()
                except APIError as e:
                    st.error(f"Failed: {e.detail}")

            # --- Create User Account ---
            st.subheader("Create User Account for Custodian")
            with st.form("create_user_form"):
                user_password = st.text_input("Password for user account", type="password")
                user_submitted = st.form_submit_button("Create User Account")

            if user_submitted:
                if not user_password:
                    st.error("Password is required.")
                else:
                    try:
                        client.create_user(
                            email=selected_cust["email"],
                            password=user_password,
                            role="custodian",
                            custodian_id=selected_id,
                        )
                        st.success(f"User account created for {selected_cust['email']}.")
                    except APIError as e:
                        st.error(f"Failed: {e.detail}")
    else:
        st.info("No custodians found.")
except APIError as e:
    st.error(f"Failed to load custodians: {e.detail}")
