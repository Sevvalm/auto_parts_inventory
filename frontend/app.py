import html
import os
import streamlit as st
from api_client import login, show_flash
from components.theme import apply_theme

st.set_page_config(
    page_title="AutoParts Stock Tracker",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="collapsed" if "access_token" not in st.session_state else "expanded",
)
apply_theme()

PAGES = {
    "Dashboard": st.Page("views/dashboard.py", title="Dashboard", icon=":material/dashboard:"),
    "Parts": st.Page("views/parts.py", title="Parts & Vehicles", icon=":material/build:"),
    "Stock Movements": st.Page("views/stock_movements.py", title="Stock Movements", icon=":material/sync_alt:"),
    "Orders": st.Page("views/orders.py", title="Supplier Orders", icon=":material/inventory_2:"),
    "Suppliers": st.Page("views/suppliers.py", title="Suppliers", icon=":material/factory:"),
    "ABC Analysis": st.Page("views/abc_analysis.py", title="ABC & Dead Stock", icon=":material/monitoring:"),
    "Users": st.Page("views/users.py", title="User Management", icon=":material/group:"),
    "Profile": st.Page("views/profile.py", title="My Profile", icon=":material/account_circle:"),
}

PERMISSIONS = {
    "ADMIN": ["Dashboard", "Parts", "Stock Movements", "Orders", "Suppliers", "ABC Analysis", "Users", "Profile"],
    "WAREHOUSE_MANAGER": ["Dashboard", "Parts", "Stock Movements", "Orders", "Suppliers", "Profile"],
    "SERVICE_ADVISOR": ["Parts", "Stock Movements", "Profile"],
}

ROLE_LABELS = {
    "ADMIN": "Admin",
    "WAREHOUSE_MANAGER": "Warehouse Manager",
    "SERVICE_ADVISOR": "Service Advisor",
}

SHOW_DEMO = os.getenv("SHOW_DEMO_ACCOUNTS", "false").lower() == "true"

LANDING_HERO_HTML = (
    '<div class="landing-topbar">'
    '<div class="brand-logo">AutoParts <span>Tracker</span></div>'
    '</div>'
    '<div class="landing-hero">'
    '<div class="hero-line-1">Every part.</div>'
    '<div class="hero-line-2">Always in stock.</div>'
    '<p>Automotive spare parts inventory, reorder alerts and supplier management, all in one place.</p>'
    '</div>'
)

FOOTER_STRIP_HTML = (
    '<div class="landing-footer-strip">'
    '<div class="landing-strip-item"><span class="ico">'
    '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>'
    '<polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/>'
    '</svg></span><div><b>Live stock tracking</b>'
    '<small>Every movement logged, every shelf known.</small></div></div>'
    '<div class="landing-strip-item"><span class="ico">'
    '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/>'
    '</svg></span><div><b>Smart reorder alerts</b>'
    '<small>Urgent, normal and pending orders at a glance.</small></div></div>'
    '<div class="landing-strip-item"><span class="ico">'
    '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>'
    '</svg></span><div><b>ABC and dead stock analytics</b>'
    '<small>See what moves fast and what ties up capital.</small></div></div>'
    '</div>'
)


def render_login():
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"],
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
            width: 0px !important;
            min-width: 0px !important;
            max-width: 0px !important;
            visibility: hidden !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(LANDING_HERO_HTML, unsafe_allow_html=True)

    _, center, _ = st.columns([0.8, 1.6, 0.8])
    with center:
        show_flash()
        with st.form("login_form", border=False):
            c1, c2, c3 = st.columns([1.3, 1.3, 0.85])
            with c1:
                email = st.text_input("Email", placeholder="Email address", label_visibility="collapsed")
            with c2:
                password = st.text_input("Password", type="password", placeholder="Password", label_visibility="collapsed")
            with c3:
                submitted = st.form_submit_button("SIGN IN", width="stretch", type="primary")

        if submitted:
            if not email.strip() or not password:
                st.error("Please enter your email and password.")
            else:
                ok, data, err = login(email.strip(), password)
                if ok and data:
                        st.session_state.pop("logged_out", None)
                        st.session_state["access_token"] = data["access_token"]
                        st.session_state["user"] = data["user"]
                        st.session_state["just_logged_in"] = True
                        st.rerun()
                else:
                    st.error(err or "Invalid email or password")

        if SHOW_DEMO:
            with st.expander("Demo accounts (development only)"):
                st.markdown(
                    "| Role | Email | Password |\n|---|---|---|\n"
                    "| Admin | admin@autoservice.com | Admin123! |\n"
                    "| Warehouse | warehouse@autoservice.com | Warehouse123! |\n"
                    "| Advisor | advisor@autoservice.com | Advisor123! |"
                )

    st.markdown(FOOTER_STRIP_HTML, unsafe_allow_html=True)


def render_sidebar_user(user: dict):
    name = html.escape(f"{user.get('name', '')} {user.get('surname', '')}".strip() or "User")
    initials = html.escape((user.get("name", "?")[:1] + user.get("surname", "")[:1]).upper())
    role_label = html.escape(ROLE_LABELS.get(user.get("role"), user.get("role", "")))
    st.markdown(
        f'<div class="user-card"><div class="avatar">{initials}</div>'
        f'<div><div class="uname">{name}</div><div class="urole">{role_label}</div></div></div>',
        unsafe_allow_html=True,
    )


if "access_token" not in st.session_state or "user" not in st.session_state:
    render_login()
else:
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {
            width: 235px !important;
            min-width: 235px !important;
            max-width: 235px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    user = st.session_state["user"]
    role = user["role"]
    menu = [PAGES[p] for p in PERMISSIONS.get(role, ["Parts", "Profile"])]
    pg = st.navigation(menu)

    if st.session_state.pop("just_logged_in", False):
        st.switch_page(menu[0])

    with st.sidebar:
        render_sidebar_user(user)
        if st.button("Log Out", width="stretch"):
            st.session_state.clear()
            st.session_state["logged_out"] = True
            st.rerun()

    pg.run()