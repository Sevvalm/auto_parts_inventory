import pandas as pd
import streamlit as st
from api_client import create_supplier, delete_supplier, flash, get_suppliers, update_supplier

st.title(":material/factory: Suppliers")
st.caption("Manage spare parts suppliers, contact information, and average lead times.")

is_admin = st.session_state["user"]["role"] == "ADMIN"

with st.container(border=True):
    search_s = st.text_input("Search Supplier", placeholder="Name, email or phone...")

ok, suppliers, err = get_suppliers(query=search_s.strip())
if not ok:
    st.error(err)
    st.stop()

with st.container(border=True):
    if not suppliers:
        st.info("No suppliers found.")
    else:
        df_s = pd.DataFrame(suppliers)
        st.dataframe(
            df_s[["id", "name", "phone", "email", "avg_lead_time_days"]].rename(
                columns={
                    "id": "ID",
                    "name": "Supplier Name",
                    "phone": "Phone",
                    "email": "Email",
                    "avg_lead_time_days": "Avg Lead Time (Days)",
                }
            ),
            hide_index=True,
            width="stretch",
        )

st.divider()
t1, t2 = st.tabs([":material/add_business: Add Supplier", ":material/edit: Edit / Delete Supplier"])

with t1:
    with st.container(border=True):
        with st.form("add_sup_form", border=False):
            c1, c2 = st.columns(2)
            s_name = c1.text_input("Supplier Name *", placeholder="Marmara Auto Supply")
            s_phone = c2.text_input("Phone", placeholder="+90 212 444 0000")
            c3, c4 = st.columns(2)
            s_email = c3.text_input("Email", placeholder="info@marmaraauto.com")
            s_lead = c4.number_input("Avg Lead Time (Days)", min_value=1, max_value=365, value=3, step=1)
            add_s_btn = st.form_submit_button("Create Supplier", type="primary", width="stretch")

        if add_s_btn:
            if not s_name.strip():
                st.error("Supplier name is required.")
            else:
                ok_cs, _, err_cs = create_supplier(
                    {
                        "name": s_name.strip(),
                        "phone": s_phone.strip() or None,
                        "email": s_email.strip() or None,
                        "avg_lead_time_days": int(s_lead),
                    }
                )
                if ok_cs:
                    flash("Supplier added!")
                    st.rerun()
                else:
                    st.error(err_cs)

with t2:
    if not suppliers:
        st.info("No suppliers to edit.")
    else:
        sup_map = {s["id"]: s for s in suppliers}
        sel_sid = st.selectbox("Select Supplier", list(sup_map.keys()), format_func=lambda k: sup_map[k]["name"])
        curr_s = sup_map[sel_sid]

        with st.container(border=True):
            with st.form("edit_sup_form", border=False):
                ec1, ec2 = st.columns(2)
                es_name = ec1.text_input("Name *", value=curr_s["name"])
                es_phone = ec2.text_input("Phone", value=curr_s.get("phone") or "")
                ec3, ec4 = st.columns(2)
                es_email = ec3.text_input("Email", value=curr_s.get("email") or "")
                es_lead = ec4.number_input(
                    "Avg Lead Time (Days)",
                    min_value=1,
                    max_value=365,
                    value=int(curr_s.get("avg_lead_time_days") or 2),
                )
                upd_s_btn = st.form_submit_button("Update Supplier", type="primary", width="stretch")

            if upd_s_btn:
                if not es_name.strip():
                    st.error("Supplier name cannot be empty.")
                else:
                    ok_us, _, err_us = update_supplier(
                        sel_sid,
                        {
                            "name": es_name.strip(),
                            "phone": es_phone.strip() or None,
                            "email": es_email.strip() or None,
                            "avg_lead_time_days": int(es_lead),
                        },
                    )
                    if ok_us:
                        flash("Supplier updated!")
                        st.rerun()
                    else:
                        st.error(err_us)

            if is_admin:
                st.divider()
                if st.button("Delete Supplier (Admin Only)", icon=":material/delete:"):
                    ok_ds, _, err_ds = delete_supplier(sel_sid)
                    if ok_ds:
                        flash("Supplier deleted.")
                        st.rerun()
                    else:
                        st.error(err_ds)