"""Read capstone CSV inputs and log aggregate data quality checks."""

import logging
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
LOGGER = logging.getLogger(__name__)


def load_datasets(raw_dir=RAW_DIR):
    """Read available CSV files, preserving AMFI codes as identifiers."""
    files = sorted(raw_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No CSV inputs found in {raw_dir}")
    datasets = {}
    for path in files:
        frame = pd.read_csv(path, dtype={"amfi_code": "string"})
        datasets[path.stem] = frame
        LOGGER.info("%s: %d rows, %d missing values, %d exact duplicates",
                    path.name, len(frame), frame.isna().sum().sum(),
                    frame.duplicated().sum())
    return datasets


def inspect_datasets():
    """Load inputs for the standalone quality audit."""
    load_datasets()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    inspect_datasets()
