"""Read-only shared data access for the dashboard."""

import json
import sqlite3
from contextlib import closing

import pandas as pd
import streamlit as st

from src.analytics.valuation import build_valuation
from src.screener.engine import ROOT, history, latest

DATABASE = ROOT / "data/nifty100_sprint3.db"


def query(sql, *parameters):
    """Run a parameterized read-only SQLite query."""
    with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
        return pd.read_sql_query(sql, db, params=parameters)


@st.cache_data(ttl=600)
def get_companies():
    """Return company master rows and their sector attributes."""
    return query("""SELECT c.id AS company_id, c.company_name, c.about_company,
        s.broad_sector, s.sub_sector FROM companies c
        LEFT JOIN sectors s ON c.id=s.company_id ORDER BY c.company_name""")


@st.cache_data(ttl=600)
def get_history():
    """Return historical financial ratios and market inputs."""
    return history()


@st.cache_data(ttl=600)
def get_ratios(ticker, year=None):
    """Return a ticker's ratios for all periods or the requested year."""
    data = get_history()
    data = data.loc[data.company_id.eq(ticker)]
    if year is not None:
        data = data.loc[data.year.str.startswith(str(year))]
    return data.sort_values("year")


@st.cache_data(ttl=600)
def get_universe(year=None):
    """Return ranked company observations for the latest or specified year."""
    data = get_history()
    return latest(data if year is None else data.loc[data.calendar_year.eq(year)])


@st.cache_data(ttl=600)
def get_pl(ticker):
    """Return a ticker's profit and loss history."""
    return query("SELECT * FROM profitandloss WHERE company_id=? ORDER BY year", ticker)


@st.cache_data(ttl=600)
def get_bs(ticker):
    """Return a ticker's balance-sheet history."""
    return query("SELECT * FROM balancesheet WHERE company_id=? ORDER BY year", ticker)


@st.cache_data(ttl=600)
def get_cf(ticker):
    """Return a ticker's cash-flow history."""
    return query("SELECT * FROM cashflow WHERE company_id=? ORDER BY year", ticker)


@st.cache_data(ttl=600)
def get_sectors():
    """Return the company-to-sector mapping."""
    return query("SELECT * FROM sectors ORDER BY broad_sector, sub_sector")


@st.cache_data(ttl=600)
def get_groups():
    """Return all validated peer-group assignments."""
    return query("SELECT * FROM peer_groups ORDER BY peer_group_name, company_id")


@st.cache_data(ttl=600)
def get_peers(group_name):
    """Return the members of a specified peer group."""
    return get_groups().loc[lambda groups: groups.peer_group_name.eq(group_name)]


@st.cache_data(ttl=600)
def get_valuations():
    """Return the latest historical valuation snapshot."""
    return build_valuation()[0]


@st.cache_data(ttl=600)
def get_valuation(ticker):
    """Select one company from the valuation snapshot."""
    return get_valuations().loc[lambda data: data.company_id.eq(ticker)]


@st.cache_data(ttl=600)
def get_company_notes(ticker):
    """Return the supplied pros and cons for a ticker."""
    return query("SELECT pros, cons FROM prosandcons WHERE company_id=?", ticker)


@st.cache_data(ttl=600)
def get_reports(ticker):
    """Return annual-report links with their recorded check statuses."""
    statuses = json.loads((ROOT / "output/report_url_status.json").read_text())
    records = query(
        """SELECT Year AS year, Annual_Report AS url FROM documents
                       WHERE company_id=? ORDER BY Year DESC""",
        ticker,
    )
    records["status"] = records.url.map(statuses)
    return records
