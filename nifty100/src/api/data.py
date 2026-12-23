"""Read-only SQLite and financial snapshots shared across API routers."""

import json
import sqlite3
from contextlib import closing
from functools import lru_cache

import pandas as pd
from fastapi import HTTPException

from src.screener.engine import ROOT, history, latest

DB = ROOT / "data/nifty100_sprint3.db"


def connect(path=DB):
    """Open a query-only SQLite connection."""
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)


def query(sql, *args):
    """Run a parameterized SQLite select."""
    with closing(connect()) as db:
        return pd.read_sql_query(sql, db, params=args)


def records(frame):
    """Convert a frame to JSON-friendly records, using null for missing observations."""
    return json.loads(frame.to_json(orient="records", double_precision=15))


@lru_cache(maxsize=1)
def company_data():
    """Return company master rows joined to their sector attributes."""
    return query(
        """SELECT c.*, c.roe_percentage AS roe_pct, c.roce_percentage AS roce_pct,
        s.broad_sector, s.sub_sector, s.market_cap_category
        FROM companies c LEFT JOIN sectors s ON s.company_id=c.id ORDER BY c.id"""
    )


def ticker_id(ticker):
    """Resolve an uppercase ticker and reject unknown values."""
    ticker = ticker.strip().upper()
    if not company_data().id.eq(ticker).any():
        raise HTTPException(404, f"Ticker {ticker} not found")
    return ticker


@lru_cache(maxsize=1)
def historical_ratios():
    """Load calculated ratios once for the immutable project snapshot."""
    return history()


@lru_cache(maxsize=1)
def universe():
    """Return the 92 latest observations and composite ranking inputs."""
    return latest(historical_ratios())


@lru_cache(maxsize=1)
def peer_memberships():
    """Read the validated peer membership table."""
    return query("SELECT * FROM peer_groups ORDER BY company_id")


@lru_cache(maxsize=1)
def generated_signals():
    """Load published rule-generated pros and cons."""
    return pd.read_csv(ROOT / "output/pros_cons_generated.csv")


@lru_cache(maxsize=1)
def markets():
    """Load historical market reference values."""
    return pd.read_csv(ROOT / "output/reference_market_cap.csv").sort_values("year")


@lru_cache(maxsize=1)
def document_statuses():
    """Read the recorded annual report URL checks."""
    return json.loads((ROOT / "output/report_url_status.json").read_text())


def resolve_sector(name):
    """Find a sector by its supplied label or the documented IT alias."""
    match = name.strip().casefold()
    if match == "it":
        match = "information technology"
    sector = company_data().broad_sector.dropna()
    found = sector.loc[sector.str.casefold().eq(match)]
    if found.empty:
        raise HTTPException(404, f"Sector {name} not found")
    return found.iloc[0]
