"""Clean capstone inputs and rebuild the normalized SQLite database."""

import logging
import re
import sqlite3
from contextlib import closing

import pandas as pd

if __package__:
    from .data_ingestion import load_datasets
else:
    from data_ingestion import load_datasets

LOGGER = logging.getLogger(__name__)
TABLES = (
    "fund_master", "nav_history", "aum_by_fund_house", "monthly_sip_inflows",
    "category_inflows", "industry_folio_count", "scheme_performance",
    "investor_transactions", "portfolio_holdings", "benchmark_indices",
)


def clean_inputs(raw_dir):
    """Normalise dates and labels while preserving unavailable YoY rates."""
    inputs = load_datasets(raw_dir)
    frames = {}
    for index, table in enumerate(TABLES, 1):
        stem = f"{index:02d}_{table}"
        key = stem
        if table == "investor_transactions" and key not in inputs:
            key = f"{stem} (1)"
        frames[table] = inputs[key].copy()
    if "live_nav_all_schemes" in inputs:
        frames["live_nav_all_schemes"] = inputs["live_nav_all_schemes"].copy()

    for name, frame in frames.items():
        if frame.empty:
            raise ValueError(f"{name} is empty")
        for column in frame.select_dtypes(include=["object", "string"]).columns:
            frame[column] = frame[column].str.strip()
        for column in ("date", "launch_date", "portfolio_date", "transaction_date", "month"):
            if column not in frame:
                continue
            fmt = "%Y-%m" if column == "month" else "%Y-%m-%d"
            source_fmt = "%d-%m-%Y" if name == "live_nav_all_schemes" else fmt
            frame[column] = pd.to_datetime(frame[column], format=source_fmt).dt.strftime(fmt)
        if name == "live_nav_all_schemes":
            valid = frame["nav"].gt(0)
            LOGGER.info("Excluded %d supplemental rows with invalid NAV", (~valid).sum())
            frame = frame.loc[valid]
        if "nav" in frame and not frame["nav"].gt(0).all():
            raise ValueError(f"{name} contains invalid NAV values")
        if name == "live_nav_all_schemes":
            # Preserve the first snapshot row for each scheme/date, as in the cleaning notebook.
            frames[name] = frame.drop_duplicates(["amfi_code", "date"])
        else:
            frames[name] = frame.drop_duplicates()
    if set(frames["fund_master"].amfi_code) != set(frames["nav_history"].amfi_code):
        raise ValueError("Fund master and NAV history cover different AMFI codes")
    return frames


def build_database(frames, schema, destination):
    """Create a fresh database, validating referential and storage integrity."""
    with closing(sqlite3.connect(destination)) as connection, connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema.read_text(encoding="utf-8"))
        for name, frame in frames.items():
            if not re.fullmatch(r"[a-z_0-9]+", name):
                raise ValueError(f"Invalid table name {name}")
            frame.to_sql(name, connection, if_exists="append", index=False)
            count = connection.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
            if count != len(frame):
                raise ValueError(f"Row count mismatch in {name}")
            LOGGER.info("Loaded %s: %d rows", name, count)
        if (connection.execute("PRAGMA integrity_check").fetchone() != ("ok",)
                or connection.execute("PRAGMA foreign_key_check").fetchone()):
            raise ValueError("SQLite integrity validation failed")


if __name__ == "__main__":
    from data_ingestion import inspect_datasets
    logging.basicConfig(level=logging.INFO)
    inspect_datasets()
