import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_companies, get_universe
from src.dashboard.utils.ui import table, tiles

st.title("Nifty 100 overview")
year = st.sidebar.selectbox("Reporting year", range(2024, 2018, -1))
data = get_universe(year)
tiles(
    [
        ("Average ROE", data.return_on_equity_pct.mean(), "%"),
        ("Median P/E", data.pe_simulated.median(), "×"),
        ("Median debt / equity", data.debt_to_equity.median(), "×"),
        ("Companies reporting", len(data), ""),
        ("Median sales CAGR · 5Y", data.revenue_cagr_5yr.median(), "%"),
        ("Debt-free companies", data.debt_to_equity.eq(0).sum(), ""),
    ]
)
counts = (
    data.broad_sector.fillna("Unclassified")
    .value_counts()
    .rename_axis("Sector")
    .reset_index(name="Companies")
)
left, right = st.columns([1, 1.1])
with left:
    st.subheader("Companies by sector")
    st.plotly_chart(
        px.pie(counts, names="Sector", values="Companies", hole=0.55), width="stretch"
    )
with right:
    st.subheader("Top five by quality score")
    table(
        data.nlargest(5, "composite_quality_score")[
            ["company_id", "composite_quality_score", "company_name"]
        ].rename(columns={"company_id": "Ticker", "company_name": "Company"})
    )
    st.caption(
        f"{len(data)} of {len(get_companies())} companies have a profit and loss record for {year}."
    )
