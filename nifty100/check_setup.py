from pathlib import Path

import csv
import hashlib
import sqlite3

from dotenv import dotenv_values
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
EXPECTED_COUNTS = {
    "companies": 92,
    "profitandloss": 1276,
    "balancesheet": 1312,
    "cashflow": 1187,
    "stock_prices": 5520,
}


def main():
    checked = {"raw": 0, "supporting": 0}
    with (ROOT / "data/source_manifest.csv").open(newline="", encoding="utf-8") as manifest:
        for entry in csv.DictReader(manifest):
            path = ROOT / entry["project_path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError(f"Source checksum mismatch: {path.name}")
            if path.suffix != ".xlsx":
                continue
            group = path.parent.name
            header_row = 2 if group == "raw" else 1
            book = load_workbook(path, read_only=True)
            try:
                if len(book.sheetnames) != 1:
                    raise ValueError(f"Unexpected worksheet count: {path.name}")
                rows = book.active.iter_rows(min_row=header_row, values_only=True)
                if next(rows)[0] != "id":
                    raise ValueError(f"Unexpected header row: {path.name}")
                count = sum(any(value is not None for value in row) for row in rows)
                if path.stem in EXPECTED_COUNTS and count != EXPECTED_COUNTS[path.stem]:
                    raise ValueError(f"Unexpected data row count: {path.name}")
                print(f"{path.name} | {book.active.title} | header row {header_row} | {count:,} rows")
                checked[group] += 1
            finally:
                book.close()
    if checked != {"raw": 7, "supporting": 5}:
        raise ValueError(f"Unexpected workbook counts: {checked}")
    if dotenv_values(ROOT / ".env").get("DB_PATH") != "data/nifty100.db":
        raise ValueError("Check DB_PATH in .env")
    with sqlite3.connect(":memory:") as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        if connection.execute("PRAGMA foreign_keys").fetchone() != (1,):
            raise RuntimeError("SQLite foreign keys could not be enabled.")
    print(f"Day 01 checks passed for 12 workbooks and SQLite {sqlite3.sqlite_version}.")


if __name__ == "__main__":
    main()
