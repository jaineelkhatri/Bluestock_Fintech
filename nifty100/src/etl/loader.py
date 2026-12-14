"""Build the Sprint 1 database and reporting artifacts from immutable Excel sources."""

import argparse
import csv
import json
import os
import sqlite3
from dataclasses import asdict, fields
from datetime import UTC, datetime
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from dotenv import dotenv_values
from openpyxl import load_workbook

try:
    from .validator import (
        BANK_SUBSECTORS,
        SEVERITIES,
        Finding,
        Rejection,
        SourceRow,
        Validator,
        check_report_urls,
        is_report_url,
    )
except ImportError:
    from validator import (
        BANK_SUBSECTORS,
        SEVERITIES,
        Finding,
        Rejection,
        SourceRow,
        Validator,
        check_report_urls,
        is_report_url,
    )


ROOT = Path(__file__).resolve().parents[2]
CORE = (
    "companies",
    "profitandloss",
    "balancesheet",
    "cashflow",
    "analysis",
    "documents",
    "prosandcons",
)
SUPPORTING = (
    "sectors",
    "stock_prices",
    "peer_groups",
    "financial_ratios",
    "market_cap",
)
TABLES = (*CORE, *SUPPORTING[:3])
REFERENCE_COLUMNS = {
    "financial_ratios": (
        "id",
        "company_id",
        "year",
        "net_profit_margin_pct",
        "operating_profit_margin_pct",
        "return_on_equity_pct",
        "debt_to_equity",
        "interest_coverage",
        "asset_turnover",
        "free_cash_flow_cr",
        "capex_cr",
        "earnings_per_share",
        "book_value_per_share",
        "dividend_payout_ratio_pct",
        "total_debt_cr",
        "cash_from_operations_cr",
    ),
    "market_cap": (
        "id",
        "company_id",
        "year",
        "market_cap_crore",
        "enterprise_value_crore",
        "pe_ratio",
        "pb_ratio",
        "ev_ebitda",
        "dividend_yield_pct",
    ),
}


def read_workbook(
    path: Path, header_row: int, columns: tuple[str, ...]
) -> list[SourceRow]:
    """Read the source sheet with its explicit Excel header row."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if len(workbook.sheetnames) != 1:
            raise ValueError(f"{path.name}: expected one worksheet")
        sheet = workbook.active
        rows = sheet.iter_rows(min_row=header_row, values_only=True)
        header = next(rows, ())
        if header != columns:
            raise ValueError(
                f"{path.name}, row {header_row}: expected {columns!r}; found {header!r}"
            )
        return [
            SourceRow(number, dict(zip(columns, row)))
            for number, row in enumerate(rows, start=header_row + 1)
            if any(value is not None for value in row)
        ]
    finally:
        workbook.close()


def verify_sources(root: Path) -> None:
    """Verify the source workbooks against the recorded file manifest."""
    verified_workbooks = set()
    with (root / "data/source_manifest.csv").open(
        encoding="utf-8", newline=""
    ) as source:
        for entry in csv.DictReader(source):
            path = root / entry["project_path"]
            with path.open("rb") as member:
                checksum = file_digest(member, "sha256").hexdigest()
            if checksum != entry["sha256"]:
                raise ValueError(f"Source checksum mismatch: {path}")
            if path.suffix == ".xlsx":
                verified_workbooks.add(entry["project_path"])
    expected = {f"data/raw/{table}.xlsx" for table in CORE}
    expected.update(f"data/supporting/{table}.xlsx" for table in SUPPORTING)
    if verified_workbooks != expected:
        raise ValueError(
            "Source manifest does not include exactly the 12 expected workbooks"
        )


def write_csv(path: Path, rows: list[dict], columns: tuple[str, ...]) -> None:
    """Write records and their field names to a UTF-8 CSV file."""
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def write_review(
    conn: sqlite3.Connection, source: dict[str, list[SourceRow]], output: Path
) -> None:
    """Reconcile five reproducible company samples to their original Excel rows."""
    import random

    checks = (
        ("profitandloss", "sales"),
        ("balancesheet", "total_assets"),
        ("cashflow", "operating_activity"),
        ("stock_prices", "close_price"),
    )
    source_by_id = {
        table: {int(row.values["id"]): row for row in source[table]}
        for table, _ in checks
    }
    companies = [row[0] for row in conn.execute("SELECT id FROM companies ORDER BY id")]
    sample = sorted(random.Random(100).sample(companies, 5))
    results = []
    for company in sample:
        for table, field in checks:
            period = "date" if table == "stock_prices" else "year"
            record = conn.execute(
                f"SELECT id, {period}, {field} FROM {table} WHERE company_id = ? "
                f"AND {field} IS NOT NULL ORDER BY {period} DESC LIMIT 1",
                (company,),
            ).fetchone()
            row = source_by_id[table][record[0]] if record else None
            original = row.values[field] if row else None
            loaded = record[2] if record else None
            results.append(
                {
                    "company_id": company,
                    "table": table,
                    "period": record[1] if record else None,
                    "field": field,
                    "excel_row": row.excel_row if row else None,
                    "source_value": original,
                    "loaded_value": loaded,
                    "result": "MATCH" if row and original == loaded else "REVIEW",
                }
            )
    write_csv(output / "sample_reconciliation.csv", results, tuple(results[0]))


def build_database(
    root: Path,
    db_path: Path,
    output: Path,
    online: bool = False,
    url_status_path: Path | None = None,
) -> dict:
    """Stage the build and replace deliverables only after database validation."""
    verify_sources(root)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    with (
        TemporaryDirectory(prefix=".sprint1-", dir=db_path.parent) as db_temp,
        TemporaryDirectory(prefix=".sprint1-", dir=output) as report_temp,
    ):
        temporary_db = Path(db_temp) / db_path.name
        reports = Path(report_temp)
        conn = sqlite3.connect(temporary_db)
        try:
            summary = populate(conn, root, reports, online, url_status_path)
        finally:
            conn.close()
        os.replace(temporary_db, db_path)
        for report in reports.iterdir():
            os.replace(report, output / report.name)
    return summary


def populate(
    conn: sqlite3.Connection,
    root: Path,
    output: Path,
    online: bool,
    url_status_path: Path | None,
) -> dict:
    """Populate the database and collect audit results for the source rows."""
    timestamp = datetime.now(UTC).isoformat(timespec="seconds")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((root / "db/schema.sql").read_text(encoding="utf-8"))
    columns = {
        table: tuple(info[1] for info in conn.execute(f"PRAGMA table_info({table})"))
        for table in TABLES
    } | REFERENCE_COLUMNS

    source = {
        table: read_workbook(
            root
            / "data"
            / ("raw" if table in CORE else "supporting")
            / f"{table}.xlsx",
            2 if table in CORE else 1,
            columns[table],
        )
        for table in (*CORE, *SUPPORTING)
    }

    eligible_urls = [row.values["Annual_Report"] for row in source["documents"]]
    statuses = check_report_urls(eligible_urls) if online else None
    if url_status_path:
        statuses = json.loads(url_status_path.read_text(encoding="utf-8"))
        expected_urls = {url.strip() for url in eligible_urls if is_report_url(url)}
        if statuses.keys() != expected_urls:
            raise ValueError(
                "URL verification results do not match the current workbook"
            )

    validator = Validator(statuses)
    banks = {
        row.values["company_id"].strip().upper()
        for row in source["sectors"]
        if row.values["sub_sector"].strip().lower() in BANK_SUBSECTORS
    }
    data = {}
    companies = set()
    audits = []
    for table, rows in source.items():
        started = perf_counter()
        accepted = validator.validate(table, rows, companies, banks)
        data[table] = accepted
        if table == "companies":
            companies = {row["id"] for row in accepted}
            if len(companies) != 92:
                raise ValueError(f"Expected 92 companies; found {len(companies)}")
        if table in TABLES:
            names = ", ".join(f'"{column}"' for column in columns[table])
            placeholders = ", ".join(f":{column}" for column in columns[table])
            conn.executemany(
                f"INSERT INTO {table} ({names}) VALUES ({placeholders})", accepted
            )
            destination = f"nifty100.db:{table}"
        else:
            destination = f"reference_{table}.csv"
            write_csv(output / destination, accepted, columns[table])
        rejected = len(rows) - len(accepted)
        audits.append(
            {
                "table": table,
                "destination": destination,
                "rows_in": len(rows),
                "rows_out": len(accepted),
                "rejected": rejected,
                "critical_rejections": rejected,
                "runtime_s": round(perf_counter() - started, 5),
                "timestamp_utc": timestamp,
            }
        )

    coverage = validator.check_coverage(companies, data)
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    foreign_keys = conn.execute("PRAGMA foreign_key_check").fetchall()
    if integrity != "ok" or foreign_keys:
        raise ValueError(
            f"Database integrity check failed: {integrity}; foreign keys: {foreign_keys}"
        )
    conn.commit()

    write_csv(output / "load_audit.csv", audits, tuple(audits[0]))
    write_csv(
        output / "validation_failures.csv",
        [asdict(f) for f in validator.findings],
        tuple(field.name for field in fields(Finding)),
    )
    rejected_rows = [
        {
            **asdict(row),
            "source_values": json.dumps(
                row.source_values, default=str, ensure_ascii=False
            ),
        }
        for row in validator.rejected
    ]
    write_csv(
        output / "quarantined_rows.csv",
        rejected_rows,
        tuple(field.name for field in fields(Rejection)),
    )
    write_csv(output / "year_coverage.csv", coverage, tuple(coverage[0]))
    write_review(conn, source, output)

    url_execution = (
        "FORMAT_ONLY"
        if statuses is None
        else (
            "HEAD_ATTEMPTED"
            if any(status is None for status in statuses.values())
            else "RUN"
        )
    )
    rules = [
        {
            "rule_id": rule,
            "severity": severity,
            "execution": url_execution if rule == "DQ-13" else "RUN",
            "findings": sum(f.rule_id == rule for f in validator.findings),
        }
        for rule, severity in SEVERITIES.items()
        if rule.startswith("DQ-")
    ]
    write_csv(output / "dq_rule_summary.csv", rules, tuple(rules[0]))
    summary = {
        "database_tables": {table: len(data[table]) for table in TABLES},
        "source_rows": sum(len(rows) for rows in source.values()),
        "critical_source_rejections": len(rejected_rows),
        "references": {table: len(data[table]) for table in REFERENCE_COLUMNS},
        "foreign_key_violations": len(foreign_keys),
        "integrity_check": integrity,
        "urls_probed": len(statuses) if statuses is not None else 0,
        "url_http_200": (
            sum(value == 200 for value in statuses.values()) if statuses else 0
        ),
        "url_no_response": (
            sum(value is None for value in statuses.values()) if statuses else 0
        ),
        "url_check": url_execution,
    }
    (output / "build_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    """Run the ETL pipeline with the selected command-line options."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db",
        type=Path,
        default=Path(dotenv_values(ROOT / ".env").get("DB_PATH", "data/nifty100.db")),
    )
    parser.add_argument("--output", type=Path, default=Path("output"))
    url_options = parser.add_mutually_exclusive_group()
    url_options.add_argument(
        "--check-urls",
        action="store_true",
        help="Make live HEAD requests for eligible report URLs",
    )
    url_options.add_argument(
        "--url-status",
        type=Path,
        help="Use a complete saved JSON mapping of HEAD results",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            build_database(
                ROOT,
                ROOT / args.db,
                ROOT / args.output,
                args.check_urls,
                args.url_status,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
