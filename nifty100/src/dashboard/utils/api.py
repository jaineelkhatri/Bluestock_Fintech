"""Optional live API transport for the dashboard screener."""

import json
import os

import pandas as pd
import requests

from src.screener.engine import screen


def screen_results(snapshot, rules, base=None):
    """Run the screener using its API when configured, or the local snapshot."""
    base = (os.environ.get("NIFTY100_API_URL", "") if base is None else base).strip()
    if not base:
        return screen(snapshot, rules), "Local data"
    try:
        response = requests.get(
            base.rstrip("/") + "/api/v1/screener",
            params={"rules": json.dumps(rules)},
            timeout=3,
        )
        response.raise_for_status()
        rows = response.json()
    except requests.RequestException:
        return screen(snapshot, rules), "API unavailable. Showing local data."
    return pd.DataFrame.from_records(rows, columns=snapshot.columns), "FastAPI"
