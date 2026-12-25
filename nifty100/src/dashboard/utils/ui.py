"""Shared display conventions and company selection."""

import pandas as pd
import streamlit as st

from src.dashboard.utils.db import get_companies

LABELS = {
    "return_on_equity_pct": "ROE (%)",
    "return_on_capital_employed_pct": "ROCE (%)",
    "net_profit_margin_pct": "Net profit margin (%)",
    "debt_to_equity": "Debt / equity",
    "free_cash_flow_cr": "Free cash flow (₹ crore)",
    "pat_cagr_5yr": "PAT CAGR · 5Y (%)",
    "revenue_cagr_5yr": "Revenue CAGR · 5Y (%)",
    "operating_profit_margin_pct": "Operating margin (%)",
    "pe_simulated": "P/E (simulated)",
    "pb_simulated": "P/B (simulated)",
    "dividend_yield_simulated_pct": "Dividend yield (%)",
    "interest_coverage": "Interest coverage",
    "composite_quality_score": "Quality score",
    "sales": "Revenue (₹ crore)",
    "net_profit": "Net profit (₹ crore)",
    "market_cap_crore": "Market cap (₹ crore)",
}


def company_picker():
    """Provide a company-name or ticker search and return the selection."""
    companies = get_companies().set_index("company_id")
    search = st.text_input("Search by company name or ticker").strip().casefold()
    labels = companies.company_name + " · " + companies.index
    matches = labels[labels.str.casefold().str.contains(search, regex=False)]
    if matches.empty:
        st.info("Ticker not found — please try another")
        st.stop()
    return st.selectbox("Company", matches.index, format_func=matches.__getitem__)


def fmt(value, suffix=""):
    """Format a dashboard value or represent missing data as N/A."""
    if isinstance(value, int) or pd.api.types.is_integer(value):
        return f"{value:,}{suffix}"
    return f"{value:,.2f}{suffix}" if pd.notna(value) else "N/A"


def tiles(values):
    """Display the supplied KPI labels and values."""
    for start in range(0, len(values), 3):
        row = values[start : start + 3]
        for column, (label, value, suffix) in zip(st.columns(len(row)), row):
            column.metric(label, fmt(value, suffix), border=True)


def table(frame):
    """Display records with the dashboard's metric labels and missing-value format."""
    shown = frame.rename(columns=LABELS)
    st.dataframe(
        shown.style.format(precision=2, na_rep="N/A"), hide_index=True, width="stretch"
    )


def coverage_note(frame):
    """Explain when fewer than ten reporting years are available."""
    if len(frame) < 10:
        st.caption(f"Data available for {len(frame)} of the last 10 reporting years.")


def annual(frame):
    """Select up to ten annual observations from the latest periods."""
    return (
        frame.assign(report_year=frame.year.str[:4].astype(int))
        .drop_duplicates("report_year", keep="last")
        .tail(10)
    )
