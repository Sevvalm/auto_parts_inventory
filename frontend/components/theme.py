import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:ital,wght@0,500;0,700;0,800;1,800&display=swap');

h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -0.02em; }
h1 { font-weight: 700 !important; }
.block-container { padding-top: 1.4rem; max-width: 1400px; }
footer, #MainMenu { visibility: hidden; }

[data-testid="stAppViewContainer"] {
    background-image: radial-gradient(950px 460px at 50% 8%, rgba(232,76,21,0.18), transparent 65%);
}

/* Cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px !important;
    border: 1px solid rgba(255,255,255,0.09) !important;
    background: #16202C;
}
[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stMetric"]) {
    border-left: 4px solid #E84C15 !important;
}
[data-testid="stMetricValue"] {
    font-weight: 700;
    font-size: 1.45rem !important;
}
[data-testid="stMetricLabel"] p {
    text-transform: uppercase; letter-spacing: 0.06em; font-size: 0.72rem; opacity: 0.7;
}
.stTabs [data-baseweb="tab"] { font-weight: 600; }
[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

[data-testid="InputInstructions"] {
    display: none !important;
}

/* Sidebar */
[data-testid="stSidebar"] { border-right: 1px solid rgba(255,255,255,0.08); }
[data-testid="stSidebarNav"]::before {
    content: "AutoParts Tracker";
    display: block;
    white-space: nowrap;
    font-family: 'Space Grotesk', sans-serif !important;
    font-style: italic;
    font-size: 1.22rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #FFFFFF 0%, #FFFFFF 59%, #E84C15 59%, #E84C15 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    padding: 2px 14px 14px 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid rgba(255,255,255,0.12);
}
[data-testid="stSidebarNavLink"] {
    border-radius: 10px !important;
    margin: 6px 8px !important;
    padding-top: 8px !important;
    padding-bottom: 8px !important;
}
[data-testid="stSidebarNavLink"][aria-current="page"] {
    background-color: #D93800 !important; color: #FFFFFF !important;
    box-shadow: 0 4px 12px rgba(217,56,0,0.35);
}
[data-testid="stSidebarNavLink"][aria-current="page"] span { color: #FFFFFF !important; font-weight: 700 !important; }

.user-card {
    display: flex;
    gap: 10px;
    align-items: center;
    padding: 10px 12px;
    margin: 8px 6px 14px 6px;
    border-radius: 12px;
    background: rgba(255,255,255,0.05);
}
.user-card .avatar {
    width: 38px;
    height: 38px;
    flex-shrink: 0;
    border-radius: 50%;
    background: #E84C15;
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.88rem;
}
.user-card .uname {
    font-weight: 600;
    font-size: 0.9rem;
    line-height: 1.2;
    white-space: nowrap;
}
.user-card .urole {
    font-size: 0.62rem;
    line-height: 1.25;
    margin-top: 2px;
    color: #FF7A45;
    text-transform: uppercase;
    letter-spacing: 0.02em;
    white-space: nowrap;
}

/* Login Screen Top Logo */
.landing-topbar {
    display: flex;
    align-items: center;
    padding: 0 8px 42px 8px;
}
.brand-logo {
    font-family: 'Space Grotesk', sans-serif !important;
    font-style: italic;
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1;
    color: #FFFFFF;
}
.brand-logo span {
    color: #E84C15;
}

/* Main Heading in the Middle */
.landing-hero {
    text-align: center;
    max-width: 780px;
    margin: 95px auto 36px auto;
}
.hero-line-1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.45rem;
    line-height: 1.06;
    font-weight: 800;
    color: #FFFFFF !important;
    margin: 0;
}
.hero-line-2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.45rem;
    line-height: 1.06;
    font-weight: 800;
    color: #FF6B35 !important;
    margin: 2px 0 16px 48px;
}
.landing-hero p {
    font-size: 1.08rem;
    color: #94A3B8;
    margin: 0;
}

/* Bottom Trio Feature */
.landing-footer-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
    max-width: 1020px;
    margin: 90px auto 0 auto;
    padding-top: 28px;
    border-top: 1px solid rgba(255, 255, 255, 0.10);
}
.landing-strip-item {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 6px 10px;
}
.landing-strip-item .ico {
    width: 40px;
    height: 40px;
    flex-shrink: 0;
    border-radius: 10px;
    background: rgba(232, 76, 21, 0.14);
    border: 1px solid rgba(232, 76, 21, 0.32);
    color: #FF6B35;
    display: flex;
    align-items: center;
    justify-content: center;
}
.landing-strip-item .ico svg {
    width: 20px;
    height: 20px;
    stroke: currentColor;
}
.landing-strip-item b { display: block; font-size: 0.98rem; color: #FFFFFF; margin-bottom: 3px; }
.landing-strip-item small { color: #94A3B8; font-size: 0.85rem; line-height: 1.4; display: block; }


.saas-table-wrap {
    width: 100%;
    overflow-x: auto;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    margin-bottom: 14px;
}
.saas-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
    text-align: left;
}
.saas-table th {
    background: rgba(255, 255, 255, 0.04);
    color: #94A3B8;
    font-weight: 600;
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 10px 14px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    white-space: nowrap;
}
.saas-table td {
    padding: 10px 14px;
    color: #E2E8F0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    vertical-align: middle;
}
.saas-table tr:last-child td {
    border-bottom: none;
}
.saas-table tr:hover td {
    background: rgba(255, 255, 255, 0.025);
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    white-space: nowrap;
}
.status-pill .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
}
.pill-red {
    background: rgba(239, 68, 68, 0.14);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.35);
}
.pill-amber {
    background: rgba(245, 158, 11, 0.14);
    color: #FBBF24;
    border: 1px solid rgba(245, 158, 11, 0.35);
}
.pill-blue {
    background: rgba(59, 130, 246, 0.14);
    color: #60A5FA;
    border: 1px solid rgba(59, 130, 246, 0.35);
}
.pill-green {
    background: rgba(34, 197, 94, 0.14);
    color: #4ADE80;
    border: 1px solid rgba(34, 197, 94, 0.35);
}
</style>
"""

def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)