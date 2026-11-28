import html

import streamlit as st
from api_client import cancel_order, create_order, get_orders, get_parts, get_suppliers, place_order, receive_order

st.title(":material/inventory_2: Supplier Orders")
st.caption("Create purchase orders, manage Admin approvals, and receive partial or full deliveries.")

role = st.session_state["user"]["role"]
is_admin = role == "ADMIN"

STATUS_PILLS = {
    "DRAFT": ("pill-amber", "DRAFT"),
    "PLACED": ("pill-blue", "PLACED"),
    "PARTIALLY_DELIVERED": ("pill-amber", "PARTIALLY DELIVERED"),
    "DELIVERED": ("pill-green", "DELIVERED"),
    "CANCELLED": ("pill-red", "CANCELLED"),
}

ok_o, orders, err_o = get_orders()
_, parts, _ = get_parts()
_, suppliers, _ = get_suppliers()

if not ok_o:
    st.error(err_o)
    st.stop()

left, right = st.columns([1.15, 1.85])

with left:
    with st.container(border=True):
        st.subheader(":material/add_shopping_cart: Create Draft Order")
        if not suppliers or not parts:
            st.info("Suppliers and parts must exist before creating an order.")
        else:
            sup_map = {s["id"]: s["name"] for s in suppliers}
            part_map = {p["id"]: f"{p['part_code']} — {p['name']} (Stock: {p['current_stock']})" for p in parts}

            with st.form("create_order_form", border=False):
                sel_sup = st.selectbox("Supplier", list(sup_map.keys()), format_func=lambda k: sup_map[k])
                sel_part = st.selectbox("Part", list(part_map.keys()), format_func=lambda k: part_map[k])
                ord_qty = st.number_input("Order Quantity", min_value=1, value=10, step=1)
                sub_ord = st.form_submit_button("Create Draft Order", width="stretch", type="primary")

            if sub_ord:
                ok_c, new_ord, err_c = create_order(
                    supplier_id=sel_sup,
                    items=[{"part_id": sel_part, "quantity": int(ord_qty), "unit_price": None}],
                )
                if ok_c:
                    st.success(f"Draft Order #{new_ord['id']} created!")
                    st.rerun()
                else:
                    st.error(err_c)

with right:
    with st.container(border=True):
        st.subheader(":material/list_alt: Order List & Lifecycle Actions")
        if not orders:
            st.info("No orders found.")
        else:
            rows_html = []
            for o in orders:
                items_summary = ", ".join(
                    f"{it['part_code']} ({it['received_quantity']}/{it['quantity']})" for it in o.get("items", [])
                )
                cls, label = STATUS_PILLS.get(o["status"], ("pill-blue", o["status"]))
                badge = f'<span class="status-pill {cls}"><span class="dot"></span>{html.escape(label)}</span>'
                rows_html.append(
                    "<tr>"
                    f"<td><b>#{o['id']}</b></td>"
                    f"<td>{html.escape(str(o.get('supplier_name') or '-'))}</td>"
                    f"<td>{html.escape(items_summary or '-')}</td>"
                    f"<td>{badge}</td>"
                    f"<td>{html.escape(str(o.get('created_by_name') or '-'))}</td>"
                    f"<td>{html.escape(str(o.get('approved_by_name') or '-'))}</td>"
                    "</tr>"
                )

            table_html = (
                '<div class="saas-table-wrap"><table class="saas-table">'
                "<thead><tr>"
                "<th>Order ID</th><th>Supplier</th><th>Items (Recv/Ord)</th><th>Status</th><th>Created By</th><th>Approved By</th>"
                "</tr></thead>"
                f"<tbody>{''.join(rows_html)}</tbody>"
                "</table></div>"
            )
            st.markdown(table_html, unsafe_allow_html=True)

            st.divider()
            order_map = {o["id"]: o for o in orders}
            sel_oid = st.selectbox(
                "Select Order to Manage",
                list(order_map.keys()),
                format_func=lambda oid: f"Order #{oid} — {order_map[oid].get('supplier_name', '')} ({order_map[oid]['status']})",
            )
            curr_order = order_map[sel_oid]
            curr_status = curr_order["status"]

            if is_admin and curr_status in ["DRAFT", "PLACED"]:
                ac1, ac2 = st.columns(2)
                if curr_status == "DRAFT":
                    if ac1.button(
                        "Approve & Place Order (PLACED)",
                        icon=":material/check_circle:",
                        width="stretch",
                        type="primary",
                    ):
                        ok_p, _, err_p = place_order(sel_oid)
                        if ok_p:
                            st.success(f"Order #{sel_oid} placed!")
                            st.rerun()
                        else:
                            st.error(err_p)
                if ac2.button("Cancel Order", icon=":material/cancel:", width="stretch"):
                    ok_x, _, err_x = cancel_order(sel_oid)
                    if ok_x:
                        st.warning(f"Order #{sel_oid} cancelled.")
                        st.rerun()
                    else:
                        st.error(err_x)

            if curr_status in ["PLACED", "PARTIALLY_DELIVERED"]:
                st.markdown("**:material/local_shipping: Goods Receipt (Partial or Full Delivery)**")
                with st.form(f"receive_form_{sel_oid}", border=False):
                    recv_payload = []
                    for it in curr_order.get("items", []):
                        remaining = it["quantity"] - it["received_quantity"]
                        if remaining > 0:
                            val = st.number_input(
                                f"{it['part_code']} — {it['part_name']} (Remaining: {remaining})",
                                min_value=0,
                                max_value=remaining,
                                value=remaining,
                                step=1,
                                key=f"recv_item_{it['id']}",
                            )
                            if val > 0:
                                recv_payload.append({"order_item_id": it["id"], "received_quantity": int(val)})
                    recv_sub = st.form_submit_button("Confirm Delivery & Update Stock", width="stretch", type="primary")

                if recv_sub:
                    if not recv_payload:
                        st.warning("Enter at least 1 item quantity to receive.")
                    else:
                        ok_r, _, err_r = receive_order(sel_oid, recv_payload)
                        if ok_r:
                            st.success("Goods received and stock updated!")
                            st.rerun()
                        else:
                            st.error(err_r)