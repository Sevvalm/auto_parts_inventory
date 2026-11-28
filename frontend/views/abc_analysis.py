import altair as alt
import pandas as pd
import streamlit as st
from api_client import get_dead_stock, run_abc_analysis

st.title(":material/monitoring: ABC Analysis & Dead Stock")
st.caption("Pareto inventory classification, stock turnover rate comparison, and slow-moving/dead stock detection.")

with st.container(border=True):
    fc1, fc2, fc3 = st.columns([1.5, 1.2, 1])
    method = fc1.selectbox("Analysis Method", ["VALUE_BASED", "FREQUENCY_BASED"])
    days = fc2.number_input("Analysis Window (Days)", min_value=30, max_value=1095, value=365, step=30)
    fc3.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    run_btn = fc3.button("Run ABC Analysis", icon=":material/play_arrow:", type="primary", width="stretch")

if "abc_result" not in st.session_state or run_btn:
    ok_a, res_a, err_a = run_abc_analysis(method=method, days=int(days))
    if ok_a:
        st.session_state["abc_result"] = res_a
    else:
        st.error(err_a)

abc_data = st.session_state.get("abc_result")

if abc_data and abc_data.get("items"):
    items = abc_data["items"]
    df_abc = pd.DataFrame(items)
    df_abc["annual_usage_value"] = df_abc["annual_usage_value"].astype(float)
    df_abc["unit_cost"] = df_abc["unit_cost"].astype(float)

    k1, k2, k3 = st.columns(3)
    with k1:
        with st.container(border=True):
            st.metric("Total Usage Value", f"{float(abc_data.get('total_usage_value', 0)):,.2f} TL")
    with k2:
        with st.container(border=True):
            st.metric("Class A (Critical) Items", f"{len(df_abc[df_abc['abc_class'] == 'A'])} items")
    with k3:
        with st.container(border=True):
            st.metric("Class C Items", f"{len(df_abc[df_abc['abc_class'] == 'C'])} items")

    with st.container(border=True):
        st.subheader(":material/table_chart: ABC Classification & Turnover Table")
        badge_map = {"A": "🔴 A", "B": "🟡 B", "C": "🔵 C"}
        df_disp = df_abc.copy()
        df_disp["ABC Class"] = df_disp["abc_class"].map(lambda c: badge_map.get(c, c or "-"))
        df_disp["Turnover"] = df_disp["stock_turnover_rate"].map(lambda r: f"{float(r):.2f}x")

        st.dataframe(
            df_disp[
                [
                    "part_code",
                    "part_name",
                    "current_stock",
                    "total_usage_quantity",
                    "annual_usage_value",
                    "share_percentage",
                    "cumulative_percentage",
                    "Turnover",
                    "ABC Class",
                ]
            ].rename(
                columns={
                    "part_code": "Part Code",
                    "part_name": "Part Name",
                    "current_stock": "Current Stock",
                    "total_usage_quantity": "Usage Qty",
                    "annual_usage_value": "Usage Value (TL)",
                    "share_percentage": "Share (%)",
                    "cumulative_percentage": "Cumulative (%)",
                }
            ),
            hide_index=True,
            width="stretch",
            column_config={
                "Usage Value (TL)": st.column_config.NumberColumn(format="%.2f TL"),
                "Cumulative (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
            },
        )

    c_left, c_right = st.columns(2)
    with c_left:
        with st.container(border=True):
            st.subheader(":material/bar_chart: Usage Value Distribution (TL)")
            chart_val = (
                alt.Chart(df_abc)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("part_code:N", sort="-y", title="Part Code"),
                    y=alt.Y("annual_usage_value:Q", title="Usage Value (TL)"),
                    color=alt.Color(
                        "abc_class:N",
                        scale=alt.Scale(domain=["A", "B", "C"], range=["#EF4444", "#F59E0B", "#3B82F6"]),
                        legend=alt.Legend(title="Class"),
                    ),
                    tooltip=["part_code", "part_name", "annual_usage_value", "abc_class"],
                )
                .properties(height=280)
            )
            st.altair_chart(chart_val, width="stretch")

    with c_right:
        with st.container(border=True):
            st.subheader(":material/speed: Stock Turnover Rate Comparison")
            st.bar_chart(df_abc.set_index("part_code")["stock_turnover_rate"], height=280)

st.divider()

with st.container(border=True):
    dc1, dc2 = st.columns([3, 1])
    dc1.subheader(":material/hourglass_disabled: Dead / Slow-Moving Stock")
    inactive_days = dc2.number_input("Inactive Days Threshold", min_value=1, value=60, step=15)

    ok_ds, dead_items, err_ds = get_dead_stock(inactive_days=int(inactive_days))
    if not ok_ds:
        st.error(err_ds)
    elif not dead_items:
        st.success(f"No dead stock found for {inactive_days}+ inactive days.")
    else:
        df_dead = pd.DataFrame(dead_items)
        df_dead["purchase_price"] = df_dead["purchase_price"].astype(float)
        df_dead["tied_capital"] = df_dead["tied_capital"].astype(float)
        df_dead["Days Inactive"] = df_dead["days_since_last_movement"].apply(
            lambda d: "Never moved" if pd.isna(d) or d is None else f"{int(d)} days"
        )
        st.dataframe(
            df_dead[["part_code", "part_name", "current_stock", "purchase_price", "tied_capital", "Days Inactive", "shelf_location"]].rename(
                columns={
                    "part_code": "Part Code",
                    "part_name": "Part Name",
                    "current_stock": "Stock",
                    "purchase_price": "Unit Cost (TL)",
                    "tied_capital": "Tied Capital (TL)",
                    "shelf_location": "Shelf",
                }
            ),
            hide_index=True,
            width="stretch",
            column_config={
                "Unit Cost (TL)": st.column_config.NumberColumn(format="%.2f TL"),
                "Tied Capital (TL)": st.column_config.NumberColumn(format="%.2f TL"),
            },
        )