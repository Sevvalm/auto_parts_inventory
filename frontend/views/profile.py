import streamlit as st
from api_client import change_password

st.title(":material/account_circle: My Profile")
st.caption("View your personal account details and update your login password.")

user = st.session_state["user"]

ROLE_LABELS = {
    "ADMIN": "Admin",
    "WAREHOUSE_MANAGER": "Warehouse Manager",
    "SERVICE_ADVISOR": "Service Advisor",
}

col_info, col_pw = st.columns([1.1, 1.2])

with col_info:
    with st.container(border=True):
        st.subheader(":material/badge: Account Information")
        st.markdown(f"**Full Name:** {user.get('name', '')} {user.get('surname', '')}")
        st.markdown(f"**Email:** {user.get('email', '')}")
        st.markdown(f"**Role:** {ROLE_LABELS.get(user.get('role'), user.get('role'))}")
        created = str(user.get("created_date", ""))[:10]
        if created:
            st.markdown(f"**Member Since:** {created}")

with col_pw:
    with st.container(border=True):
        st.subheader(":material/lock: Change Password")
        with st.form("profile_change_pw_form", border=False):
            curr_pw = st.text_input("Current Password", type="password", placeholder="••••••••")
            new_pw = st.text_input("New Password (min 6 chars)", type="password", placeholder="••••••••")
            confirm_pw = st.text_input("Confirm New Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Update Password", type="primary", width="stretch")

        if submitted:
            if not curr_pw.strip() or not new_pw.strip():
                st.error("Please fill in all password fields.")
            elif len(new_pw.strip()) < 6 or new_pw != new_pw.strip():
                st.error("New password must be at least 6 characters and cannot start or end with spaces.")
            elif new_pw == curr_pw:
                st.error("New password must be different from your current password.")
            elif new_pw != confirm_pw:
                st.error("New password and confirmation do not match.")
            else:
                ok, _, err = change_password(curr_pw, new_pw)
                if ok:
                    st.success("Your password has been updated successfully!")
                else:
                    st.error(err)