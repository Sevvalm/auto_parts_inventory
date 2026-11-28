import html

import altair as alt
import pandas as pd
import streamlit as st
from api_client import (
    create_order,
    flash,
    get_alerts,
    get_dashboard_kpis,
    get_movements,
    get_orders,
    get_parts,
    show_flash,
)
from components.ui import require_role

require_role("ADMIN", "WAREHOUSE_MANAGER")

st.title(":material/dashboard: Dashboard")
st.caption("Overview of spare parts stock levels, reorder decision alerts, and active orders.")
show_flash()

ok_kpi, kpis, err_kpi = get_dashboard_kpis()
if not ok_kpi:
    st.error(err_kpi)
    st.stop()

metrics = [
    ("Total Parts", f"{kpis.get('total_parts', 0)} SKUs"),
    ("Urgent Alerts (A)", f"{kpis.get('urgent_alerts_count', 0)} items"),
    ("Normal Alerts", f"{kpis.get('normal_alerts_count', 0)} items"),
    ("Open Orders", f"{kpis.get('open_orders_count', 0)} active"),
    ("Dead Stock", f"{kpis.get('dead_stock_count', 0)} items"),
    ("Stock Value", f"{float(kpis.get('total_stock_value', 0)):,.0f} TL"),
]
for col, (label, value) in zip(st.columns(len(metrics)), metrics):
    with col:
        with st.container(border=True):
            st.metric(label, value)

st.divider()

with st.container(border=True):
    st.subheader(":material/warning: Low Stock Decision Alerts")
    ok_al, alerts, err_al = get_alerts(include_no_action=False)
    if not ok_al:
        st.error(err_al)
    elif not alerts:
        st.success("All parts are above their reorder points.")
    else:
        pill_map = {
            "URGENT_ORDER": ("pill-red", "URGENT ORDER"),
            "NORMAL_ORDER": ("pill-amber", "NORMAL ORDER"),
            "ORDER_PENDING": ("pill-blue", "ORDER PENDING"),
            "NO_ACTION": ("pill-green", "NO ACTION"),
        }
        rows_html = []
        for a in alerts:
            cls, label = pill_map.get(a["action"], ("pill-blue", a["action"]))
            badge = f'<span class="status-pill {cls}"><span class="dot"></span>{html.escape(label)}</span>'
            rows_html.append(
                "<tr>"
                f"<td><b>{html.escape(str(a['part_code']))}</b></td>"
                f"<td>{html.escape(str(a['part_name']))}</td>"
                f"<td>{a['current_stock']}</td>"
                f"<td>{a['reorder_point']}</td>"
                f"<td>{html.escape(str(a.get('abc_class') or '-'))}</td>"
                f"<td>{badge}</td>"
                f"<td>{html.escape(str(a.get('message') or ''))}</td>"
                "</tr>"
            )

        table_html = (
            '<div class="saas-table-wrap"><table class="saas-table">'
            "<thead><tr>"
            "<th>Part Code</th><th>Name</th><th>Stock</th><th>ROP</th><th>ABC</th><th>Action</th><th>Recommendation</th>"
            "</tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody>"
            "</table></div>"
        )
        st.markdown(table_html, unsafe_allow_html=True)

        orderable = [a for a in alerts if a.get("default_supplier_id") and not a.get("has_open_order")]
        if orderable:
            st.markdown("**:material/bolt: Quick Draft Order from Alert**")
            qc1, qc2, qc3 = st.columns([2.5, 0.9, 1.2])
            options = {a["part_id"]: f"{a['part_code']} — {a['part_name']}" for a in orderable}
            sel_part_id = qc1.selectbox(
                "Select Alert Part", list(options.keys()), format_func=lambda k: options[k], label_visibility="collapsed"
            )
            sel_qty = qc2.number_input("Qty", min_value=1, value=10, step=1, label_visibility="collapsed")
            if qc3.button("Create Draft Order", width="stretch", type="primary"):
                target = next(a for a in orderable if a["part_id"] == sel_part_id)
                ok_ord, _, err_ord = create_order(
                    supplier_id=target["default_supplier_id"],
                    items=[{"part_id": sel_part_id, "quantity": int(sel_qty), "unit_price": None}],
                )
                if ok_ord:
                    flash(f"Draft order created for {target['part_code']}!")
                    st.rerun()
                else:
                    st.error(err_ord)

left, right = st.columns([1.25, 1], gap="medium")

with left:
    with st.container(border=True):
        st.subheader(":material/sync_alt: Recent Stock Movements")
        ok_m, movs, _ = get_movements()
        if not movs:
            st.info("No movements logged yet.")
        else:
            recent = sorted(movs, key=lambda m: m.get("movement_date") or "", reverse=True)[:5]
            df_m = pd.DataFrame(recent)
            st.dataframe(
                df_m[["part_code", "movement_type", "quantity", "user_full_name"]].rename(
                    columns={
                        "part_code": "Part Code",
                        "movement_type": "Type",
                        "quantity": "Qty",
                        "user_full_name": "User",
                    }
                ),
                hide_index=True,
                width="stretch",
            )

    with st.container(border=True):
        st.subheader(":material/inventory_2: Active Supplier Orders")
        ok_o, orders, _ = get_orders()
        active_orders = [o for o in (orders or []) if o["status"] in ["DRAFT", "PLACED", "PARTIALLY_DELIVERED"]]
        if not active_orders:
            st.info("No active supplier orders.")
        else:
            order_pill_map = {
                "DRAFT": ("pill-amber", "DRAFT"),
                "PLACED": ("pill-blue", "PLACED"),
                "PARTIALLY_DELIVERED": ("pill-amber", "PARTIALLY DELIVERED"),
            }
            order_rows = []
            for o in active_orders:
                cls, label = order_pill_map.get(o["status"], ("pill-blue", o["status"]))
                badge = f'<span class="status-pill {cls}"><span class="dot"></span>{html.escape(label)}</span>'
                order_rows.append(
                    "<tr>"
                    f"<td><b>#{o['id']}</b></td>"
                    f"<td>{html.escape(str(o.get('supplier_name') or '-'))}</td>"
                    f"<td>{badge}</td>"
                    "</tr>"
                )
            orders_html = (
                '<div class="saas-table-wrap"><table class="saas-table">'
                "<thead><tr><th>Order #</th><th>Supplier</th><th>Status</th></tr></thead>"
                f"<tbody>{''.join(order_rows)}</tbody>"
                "</table></div>"
            )
            st.markdown(orders_html, unsafe_allow_html=True)

with right:
    ok_p, all_parts, _ = get_parts()
    if ok_p and all_parts:

        def stock_status(p):
            if p["current_stock"] == 0:
                return "Out of stock"
            return "Low" if p["current_stock"] <= p["reorder_point"] else "OK"

        df_status = (
            pd.Series([stock_status(p) for p in all_parts])
            .value_counts()
            .rename_axis("status")
            .reset_index(name="count")
        )
        donut = (
            alt.Chart(df_status)
            .mark_arc(innerRadius=62)
            .encode(
                theta="count:Q",
                color=alt.Color(
                    "status:N",
                    scale=alt.Scale(domain=["OK", "Low", "Out of stock"], range=["#22C55E", "#F59E0B", "#EF4444"]),
                    legend=alt.Legend(title=None),
                ),
                tooltip=["status", "count"],
            )
            .properties(height=275)
        )
        with st.container(border=True):
            st.subheader(":material/donut_large: Stock Health")
            st.altair_chart(donut, width="stretch")