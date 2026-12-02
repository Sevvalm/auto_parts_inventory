import pandas as pd
import streamlit as st
from api_client import create_user, delete_user, flash, get_users, reset_user_password, update_user

st.title(":material/group: User & Role Management")
st.caption("Manage employee accounts, role assignments, password resets, and soft-deletes (Admin only).")

ok, users, err = get_users()
if not ok:
    st.error(err)
    st.stop()

with st.container(border=True):
    st.subheader(":material/badge: Active System Accounts")
    if users:
        df_u = pd.DataFrame(users)
        st.dataframe(
            df_u[["id", "name", "surname", "email", "role"]].rename(
                columns={"id": "ID", "name": "Name", "surname": "Surname", "email": "Email", "role": "Role"}
            ),
            hide_index=True,
            width="stretch",
        )

st.divider()
t1, t2, t3 = st.tabs(
    [
        ":material/person_add: Add Employee",
        ":material/manage_accounts: Edit Role / Info",
        ":material/lock_reset: Reset Password / Delete",
    ]
)

with t1:
    with st.container(border=True):
        with st.form("add_user_form", border=False):
            c1, c2 = st.columns(2)
            u_name = c1.text_input("First Name *", placeholder="John")
            u_surname = c2.text_input("Last Name *", placeholder="Doe")
            c3, c4, c5 = st.columns(3)
            u_email = c3.text_input("Email *", placeholder="john@autoservice.com")
            u_role = c4.selectbox("Role *", ["SERVICE_ADVISOR", "WAREHOUSE_MANAGER", "ADMIN"])
            u_pw = c5.text_input("Initial Password (min 6 chars) *", type="password")
            add_u_btn = st.form_submit_button("Create Employee Account", type="primary", width="stretch")

        if add_u_btn:
            if not u_name.strip() or not u_surname.strip() or not u_email.strip() or not u_role:
                st.error("First name, last name, email, and role are required.")
            elif len(u_pw.strip()) < 6 or u_pw != u_pw.strip():
                st.error("Password must be at least 6 characters and cannot start or end with spaces.")
            else:
                ok_cu, _, err_cu = create_user(
                    {
                        "name": u_name.strip(),
                        "surname": u_surname.strip(),
                        "email": u_email.strip(),
                        "role": u_role,
                        "password": u_pw,
                    }
                )
                if ok_cu:
                    flash("Employee account created!")
                    st.rerun()
                else:
                    st.error(err_cu)

with t2:
    if users:
        user_map = {u["id"]: u for u in users}
        sel_uid = st.selectbox(
            "Select Employee",
            list(user_map.keys()),
            format_func=lambda uid: f"{user_map[uid]['name']} {user_map[uid]['surname']} ({user_map[uid]['email']})",
        )
        curr_u = user_map[sel_uid]
        roles_list = ["ADMIN", "WAREHOUSE_MANAGER", "SERVICE_ADVISOR"]

        with st.container(border=True):
            with st.form("edit_user_form", border=False):
                ec1, ec2 = st.columns(2)
                eu_name = ec1.text_input("First Name *", value=curr_u["name"])
                eu_surname = ec2.text_input("Last Name *", value=curr_u["surname"])
                ec3, ec4 = st.columns(2)
                eu_email = ec3.text_input("Email *", value=curr_u["email"])
                eu_role = ec4.selectbox("Role *", roles_list, index=roles_list.index(curr_u["role"]))
                upd_u_btn = st.form_submit_button("Update Employee", type="primary", width="stretch")

            if upd_u_btn:
                if not eu_name.strip() or not eu_surname.strip() or not eu_email.strip():
                    st.error("First name, last name, and email cannot be empty.")
                else:
                    ok_uu, _, err_uu = update_user(
                        sel_uid,
                        {
                            "name": eu_name.strip(),
                            "surname": eu_surname.strip(),
                            "email": eu_email.strip(),
                            "role": eu_role,
                        },
                    )
                    if ok_uu:
                        flash("Employee updated!")
                        st.rerun()
                    else:
                        st.error(err_uu)

with t3:
    if users:
        user_map = {u["id"]: u for u in users}
        sel_uid2 = st.selectbox(
            "Select Employee Account",
            list(user_map.keys()),
            format_func=lambda uid: f"{user_map[uid]['name']} {user_map[uid]['surname']} — {user_map[uid]['role']}",
            key="pw_del_user_sel",
        )
        col_pw, col_del = st.columns(2)
        with col_pw:
            with st.container(border=True):
                st.subheader(":material/key: Reset Password")
                with st.form("reset_pw_form", border=False):
                    temp_pw = st.text_input("New Temporary Password (min 6 chars)", type="password")
                    rp_btn = st.form_submit_button("Reset Password", width="stretch")
                if rp_btn:
                    if len(temp_pw.strip()) < 6 or temp_pw != temp_pw.strip():
                        st.error("Password must be at least 6 characters and cannot start or end with spaces.")
                    else:
                        ok_rp, _, err_rp = reset_user_password(sel_uid2, temp_pw)
                        if ok_rp:
                            flash("Password reset successfully!")
                            st.rerun()
                        else:
                            st.error(err_rp)

        with col_del:
            with st.container(border=True):
                st.subheader(":material/person_remove: Delete User")
                st.caption("Admin cannot delete their own active account.")
                if st.button("Delete Selected User", icon=":material/delete:", type="primary", width="stretch"):
                    ok_du, _, err_du = delete_user(sel_uid2)
                    if ok_du:
                        flash("User deleted.")
                        st.rerun()
                    else:
                        st.error(err_du)