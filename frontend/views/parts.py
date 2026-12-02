import pandas as pd
import streamlit as st
from api_client import (
    add_compatibility,
    create_part,
    delete_compatibility,
    delete_part,
    flash,
    get_parts,
    get_suppliers,
    update_part,
)

st.title(":material/build: Parts & Vehicle Compatibility")
st.caption("Search spare parts by code, name, OEM or vehicle brand/model, and manage part records.")

role = st.session_state["user"]["role"]
can_edit = role in ["ADMIN", "WAREHOUSE_MANAGER"]
can_delete = role == "ADMIN"

with st.container(border=True):
    c1, c2, c3, c4 = st.columns([2, 1.2, 1.2, 1])
    search_q = c1.text_input("Search (Code, Name, OEM)", placeholder="e.g., OIL-5W30 or Brake...")
    brand_q = c2.text_input("Vehicle Brand", placeholder="e.g., Renault")
    model_q = c3.text_input("Vehicle Model", placeholder="e.g., Clio")
    c4.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    only_low = c4.checkbox("Only Low Stock", value=False)

ok, parts, err = get_parts(query=search_q.strip(), brand=brand_q.strip(), model=model_q.strip())
if not ok:
    st.error(err)
    st.stop()

if only_low:
    parts = [p for p in parts if p["current_stock"] <= p["reorder_point"]]

with st.container(border=True):
    if not parts:
        st.info("No parts found matching your filters.")
    else:
        rows = []
        for p in parts:
            if p["current_stock"] == 0:
                status = "🔴 Out of Stock"
            elif p["current_stock"] <= p["reorder_point"]:
                status = "🟡 Low Stock"
            else:
                status = "🟢 In Stock"

            comp_str = ", ".join(
                f"{c['brand']} {c['model']} ({c.get('year_range', '')})" for c in p.get("compatibilities", [])
            ) or "-"

            rows.append(
                {
                    "ID": p["id"],
                    "Part Code": p["part_code"],
                    "Name": p["name"],
                    "OEM": p.get("oem_code") or "-",
                    "Status": status,
                    "Stock": p["current_stock"],
                    "ROP": p["reorder_point"],
                    "Purchase (TL)": float(p["purchase_price"]),
                    "Sale (TL)": float(p["sale_price"]),
                    "Shelf": p.get("shelf_location") or "-",
                    "Supplier": p.get("default_supplier_name") or "-",
                    "ABC": p.get("abc_class") or "-",
                    "Compatible Vehicles": comp_str,
                }
            )
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch",
            column_config={
                "Purchase (TL)": st.column_config.NumberColumn(format="%.2f TL"),
                "Sale (TL)": st.column_config.NumberColumn(format="%.2f TL"),
            },
        )

if can_edit:
    st.divider()
    _, suppliers, _ = get_suppliers()
    sup_map = {None: "None"}
    for s in suppliers or []:
        sup_map[s["id"]] = s["name"]

    tab1, tab2, tab3 = st.tabs(
        [
            ":material/add_circle: Add New Part",
            ":material/edit: Edit Part & Vehicle Compatibility",
            ":material/delete: Delete Part",
        ]
    )

    with tab1:
        with st.container(border=True):
            with st.form("add_part_form", border=False):
                fc1, fc2, fc3 = st.columns(3)
                p_code = fc1.text_input("Part Code *", placeholder="BRK-RR-010")
                p_name = fc2.text_input("Part Name *", placeholder="Rear Brake Disc")
                p_oem = fc3.text_input("OEM Code", placeholder="OEM-99881")

                fc4, fc5, fc6, fc7 = st.columns(4)
                p_unit = fc4.text_input("Unit", value="Piece")
                p_min = fc5.number_input("Min Stock", min_value=0, value=2)
                p_rop = fc6.number_input("Reorder Point", min_value=0, value=6)
                p_stock = fc7.number_input("Initial Stock", min_value=0, value=0)

                fc8, fc9, fc10, fc11 = st.columns(4)
                p_buy = fc8.number_input("Purchase Price (TL)", min_value=0.0, value=100.0, step=10.0)
                p_sale = fc9.number_input("Sale Price (TL)", min_value=0.0, value=150.0, step=10.0)
                p_shelf = fc10.text_input("Shelf Location", placeholder="B-05")
                p_sup = fc11.selectbox("Default Supplier", list(sup_map.keys()), format_func=lambda k: sup_map[k])

                st.markdown("**Optional Initial Vehicle Compatibility**")
                vc1, vc2, vc3 = st.columns(3)
                v_brand = vc1.text_input("Brand (e.g., Renault)")
                v_model = vc2.text_input("Model (e.g., Megane)")
                v_year = vc3.text_input("Year Range (e.g., 2017-2022)")

                add_sub = st.form_submit_button("Create Part", type="primary", width="stretch")

            if add_sub:
                if not p_code.strip() or not p_name.strip():
                    st.error("Part Code and Part Name are required.")
                elif (v_brand.strip() and not v_model.strip()) or (v_model.strip() and not v_brand.strip()):
                    st.warning("Both Brand and Model are required when adding initial vehicle compatibility.")
                else:
                    comps = []
                    if v_brand.strip() and v_model.strip():
                        comps.append({"brand": v_brand.strip(), "model": v_model.strip(), "year_range": v_year.strip()})
                    payload = {
                        "part_code": p_code.strip(),
                        "name": p_name.strip(),
                        "oem_code": p_oem.strip() or None,
                        "unit": p_unit.strip() or "Piece",
                        "min_stock": int(p_min),
                        "reorder_point": int(p_rop),
                        "current_stock": int(p_stock),
                        "purchase_price": float(p_buy),
                        "sale_price": float(p_sale),
                        "shelf_location": p_shelf.strip() or None,
                        "default_supplier_id": p_sup,
                        "compatibilities": comps,
                    }
                    ok_c, _, err_c = create_part(payload)
                    if ok_c:
                        flash("Part created successfully!")
                        st.rerun()
                    else:
                        st.error(err_c)

    with tab2:
        if not parts:
            st.info("No parts available to edit.")
        else:
            part_map = {p["id"]: p for p in parts}
            sel_id = st.selectbox(
                "Select Part to Edit",
                list(part_map.keys()),
                format_func=lambda pid: f"{part_map[pid]['part_code']} — {part_map[pid]['name']}",
            )
            sel_p = part_map[sel_id]

            col_edit, col_comp = st.columns([1.3, 1])
            with col_edit:
                with st.container(border=True):
                    st.subheader(":material/tune: Part Details (Stock edited via Movements only)")
                    with st.form("edit_part_form", border=False):
                        ec1, ec2 = st.columns(2)
                        e_name = ec1.text_input("Name *", value=sel_p["name"])
                        e_oem = ec2.text_input("OEM Code", value=sel_p.get("oem_code") or "")
                        ec3, ec4, ec5 = st.columns(3)
                        e_unit = ec3.text_input("Unit *", value=sel_p.get("unit") or "Piece")
                        e_min = ec4.number_input("Min Stock", min_value=0, value=int(sel_p.get("min_stock", 0)))
                        e_rop = ec5.number_input("Reorder Point", min_value=0, value=int(sel_p["reorder_point"]))
                        ec6, ec7, ec8 = st.columns(3)
                        e_buy = ec6.number_input("Purchase Price", min_value=0.0, value=float(sel_p["purchase_price"]))
                        e_sale = ec7.number_input("Sale Price", min_value=0.0, value=float(sel_p["sale_price"]))
                        e_shelf = ec8.text_input("Shelf Location", value=sel_p.get("shelf_location") or "")

                        curr_sup = sel_p.get("default_supplier_id")
                        sup_keys = list(sup_map.keys())
                        sup_idx = sup_keys.index(curr_sup) if curr_sup in sup_keys else 0
                        e_sup = st.selectbox("Default Supplier", sup_keys, index=sup_idx, format_func=lambda k: sup_map[k])

                        upd_sub = st.form_submit_button("Save Changes", type="primary", width="stretch")

                    if upd_sub:
                        if not e_name.strip() or not e_unit.strip():
                            st.error("Part Name and Unit cannot be empty.")
                        else:
                            payload = {
                                "name": e_name.strip(),
                                "oem_code": e_oem.strip() or None,
                                "unit": e_unit.strip(),
                                "min_stock": int(e_min),
                                "reorder_point": int(e_rop),
                                "purchase_price": float(e_buy),
                                "sale_price": float(e_sale),
                                "shelf_location": e_shelf.strip() or None,
                                "default_supplier_id": e_sup,
                            }
                            ok_u, _, err_u = update_part(sel_id, payload)
                            if ok_u:
                                flash("Part updated!")
                                st.rerun()
                            else:
                                st.error(err_u)

            with col_comp:
                with st.container(border=True):
                    st.subheader(":material/directions_car: Vehicle Compatibilities")
                    for c in sel_p.get("compatibilities", []):
                        cc1, cc2 = st.columns([3, 1])
                        cc1.write(f"• **{c['brand']} {c['model']}** ({c.get('year_range', '-')})")
                        if cc2.button("Remove", key=f"del_comp_{c['id']}"):
                            ok_dc, _, err_dc = delete_compatibility(sel_id, c["id"])
                            if ok_dc:
                                flash("Compatibility removed.")
                                st.rerun()
                            else:
                                st.error(err_dc)

                    st.divider()
                    with st.form("add_comp_form", border=False):
                        nb = st.text_input("Brand *", placeholder="Fiat")
                        nm = st.text_input("Model *", placeholder="Egea")
                        ny = st.text_input("Year Range", placeholder="2018-2024")
                        ac_sub = st.form_submit_button("Add Compatibility", width="stretch")
                    if ac_sub:
                        if not nb.strip() or not nm.strip():
                            st.warning("Brand and Model are required.")
                        else:
                            ok_ac, _, err_ac = add_compatibility(sel_id, nb.strip(), nm.strip(), ny.strip())
                            if ok_ac:
                                flash("Compatibility added!")
                                st.rerun()
                            else:
                                st.error(err_ac)

    with tab3:
        if not can_delete:
            st.warning("Only Admin users can delete parts.")
        elif parts:
            with st.container(border=True):
                part_map = {p["id"]: p for p in parts}
                del_id = st.selectbox(
                    "Select Part to Delete",
                    list(part_map.keys()),
                    format_func=lambda pid: f"{part_map[pid]['part_code']} — {part_map[pid]['name']}",
                    key="del_part_sel",
                )
                if st.button("Delete Selected Part", icon=":material/delete:", type="primary"):
                    ok_d, _, err_d = delete_part(del_id)
                    if ok_d:
                        flash("Part deleted.")
                        st.rerun()
                    else:
                        st.error(err_d)