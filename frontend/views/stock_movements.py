import pandas as pd
import streamlit as st
from api_client import create_movement, flash, get_movements, get_parts, show_flash
from components.ui import csv_button, fmt_date

st.title(":material/sync_alt: Stock Movements")
st.caption("Record incoming deliveries, workshop service usage, direct sales, returns, or count adjustments.")
show_flash()

role = st.session_state["user"]["role"]

ALL_TYPES = {
    "IN": "Stock In (Goods Receipt)",
    "RETURN": "Customer Return",
    "SERVICE_USE": "Service Usage",
    "SALE": "Direct Sale",
    "COUNT_ADJ": "Count Adjustment (+/-)",
}

if role == "SERVICE_ADVISOR":
    allowed_types = ["SERVICE_USE", "SALE", "RETURN"]
else:
    allowed_types = ["IN", "RETURN", "SERVICE_USE", "SALE", "COUNT_ADJ"]

ok_p, parts, err_p = get_parts()
if not ok_p:
    st.error(err_p)
    st.stop()
parts = parts or []

part_labels = {p["id"]: f"{p['part_code']} — {p['name']}" for p in parts}

left, right = st.columns([1.15, 1.85])

with left:
    with st.container(border=True):
        st.subheader(":material/add_box: New Transaction")
        if not parts:
            st.info("No parts available.")
        else:
            sel_part_id = st.selectbox(
                "Part",
                list(part_labels.keys()),
                format_func=lambda k: part_labels[k],
                key="mov_part_id",
            )
            sel_part = next(p for p in parts if p["id"] == sel_part_id)
            stock = int(sel_part["current_stock"])
            st.caption(f"Current Stock: **{stock}** | Reorder Point: **{sel_part['reorder_point']}**")

            mov_type = st.selectbox(
                "Movement Type",
                allowed_types,
                format_func=lambda t: ALL_TYPES[t],
                key="mov_type_sel",
            )

            if mov_type == "COUNT_ADJ":
                qty = st.number_input(
                    "Difference Quantity (+/-)",
                    value=-1,
                    step=1,
                    help="This is the difference, not the new total. Enter +3 or -2. Cannot be 0.",
                )
            else:
                qty = st.number_input("Quantity", min_value=1, value=1, step=1)

            note = st.text_input("Note (optional)", placeholder="e.g., Periodic maintenance / Shelf count")

            if st.button("Record Movement", icon=":material/check_circle:", width="stretch", type="primary"):
                qty = int(qty)
                if qty == 0:
                    st.error("Quantity cannot be 0.")
                elif mov_type in ("SERVICE_USE", "SALE") and qty > stock:
                    st.error(f"Insufficient stock: only {stock} in stock.")
                elif mov_type == "COUNT_ADJ" and stock + qty < 0:
                    st.error(f"This adjustment would make stock negative (current stock: {stock}).")
                else:
                    payload = {
                        "part_id": sel_part_id,
                        "movement_type": mov_type,
                        "quantity": qty,
                        "order_id": None,
                        "note": note.strip() or None,
                    }
                    ok_m, res_m, err_m = create_movement(payload)
                    if ok_m:
                        flash(f"Movement recorded for {res_m.get('part_code', '')}!")
                        st.rerun()
                    else:
                        st.error(err_m)

with right:
    with st.container(border=True):
        st.subheader(":material/history: Movement History")
        f1, f2 = st.columns(2)
        f_part = f1.selectbox(
            "Filter by Part",
            [None] + list(part_labels.keys()),
            format_func=lambda k: "All parts" if k is None else part_labels[k],
            key="mov_f_part",
        )
        f_type = f2.selectbox(
            "Filter by Type",
            [None] + allowed_types,
            format_func=lambda t: "All types" if t is None else ALL_TYPES[t],
            key="mov_f_type",
        )

        ok_list, movs, err_list = get_movements(part_id=f_part, movement_type=f_type)
        if not ok_list:
            st.error(err_list)
        else:
            if role == "SERVICE_ADVISOR":
                movs = [m for m in (movs or []) if m["movement_type"] in allowed_types]
            if not movs:
                st.info("No stock movements found.")
            else:
                df_m = pd.DataFrame(movs)
                df_m["Date"] = fmt_date(df_m["movement_date"])
                df_m["Type"] = df_m["movement_type"].map(lambda t: ALL_TYPES.get(t, t))
                table = df_m[["Date", "part_code", "part_name", "Type", "quantity", "user_full_name", "note"]].rename(
                    columns={
                        "part_code": "Part Code",
                        "part_name": "Part Name",
                        "quantity": "Qty",
                        "user_full_name": "User",
                        "note": "Note",
                    }
                )
                st.dataframe(table, hide_index=True, width="stretch")
                csv_button(table, "stock_movements.csv", key="mov_csv")