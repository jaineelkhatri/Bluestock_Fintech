"""Run with streamlit run src/dashboard/app.py."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

st.set_page_config(
    page_title="Nifty 100 Analytics", layout="wide", initial_sidebar_state="expanded"
)
st.sidebar.markdown("### Nifty 100 Analytics")
st.sidebar.caption("Financial statements through FY 2024")
pages = [
    st.Page("pages/01_home.py", title="Overview", default=True),
    st.Page("pages/02_profile.py", title="Company Profile"),
    st.Page("pages/03_screener.py", title="Screener"),
    st.Page("pages/04_peers.py", title="Peer Comparison"),
    st.Page("pages/05_trends.py", title="Trend Analysis"),
    st.Page("pages/06_sectors.py", title="Sector Analysis"),
    st.Page("pages/07_capital.py", title="Capital Allocation"),
    st.Page("pages/08_reports.py", title="Annual Reports"),
]
st.navigation(pages).run()
