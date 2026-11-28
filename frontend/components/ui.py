import pandas as pd
import streamlit as st
from api_client import flash


@st.dialog("Please confirm")
def confirm_dialog(message: str, action, args: tuple = (), success_msg: str = "Done."):
    st.write(message)
    c1, c2 = st.columns(2)
    if c1.button("Yes, continue", type="primary", width="stretch"):
        ok, _, err = action(*args)
        if ok:
            flash(success_msg)
            st.rerun()
        else:
            st.error(err)
    if c2.button("Cancel", width="stretch"):
        st.rerun()


def csv_button(df: pd.DataFrame, filename: str, label: str = "Export CSV", key: str = None):
    st.download_button(
        label,
        df.to_csv(index=False).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv",
        icon=":material/download:",
        key=key,
    )


def fmt_date(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce").dt.strftime("%d.%m.%Y %H:%M")


def require_role(*roles: str):
    user = st.session_state.get("user")
    if not user or user.get("role") not in roles:
        st.error("You do not have permission to view this page.")
        st.stop()