"""Fetch the six supplemental NAV series; replace a snapshot only on success."""

import argparse
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import requests

SCHEMES = (125497, 119551, 120503, 118632, 119092, 120841)
LOGGER = logging.getLogger(__name__)


def fetch_snapshot(output):
    """Fetch each scheme and write official API labels with raw API dates."""
    rows = []
    with requests.Session() as session:
        for code in SCHEMES:
            response = session.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
            response.raise_for_status()
            payload = response.json()
            records = payload["data"]
            if not records:
                raise ValueError(f"No NAV rows returned for {code}")
            name = payload["meta"]["scheme_name"]
            rows.extend((code, name, r["date"], float(r["nav"])) for r in records)
            LOGGER.info("Fetched %d rows for %s", len(records), code)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / output.name
        pd.DataFrame(rows, columns=["amfi_code", "scheme_name", "date", "nav"]).to_csv(staged, index=False)
        staged.replace(output)


def main():
    """Require an explicit destination for a new snapshot."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    fetch_snapshot(parser.parse_args().output)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
