import csv
import sqlite3

import pytest

from src.etl.loader import ROOT, TABLES, build_database, read_workbook
from src.etl.validator import SourceRow, Validator, is_report_url


def test_core_and_supplementary_headers():
    documents = ("id", "company_id", "Year", "Annual_Report")
    peers = ("id", "peer_group_name", "company_id", "is_benchmark")
    rows = read_workbook(ROOT / "data/raw/documents.xlsx", 2, documents)
    assert len(rows) == 1585 and rows[0].excel_row == 3
    rows = read_workbook(ROOT / "data/supporting/peer_groups.xlsx", 1, peers)
    assert len(rows) == 56 and rows[0].excel_row == 2
    with pytest.raises(ValueError, match="expected"):
        read_workbook(ROOT / "data/raw/documents.xlsx", 1, documents)


def test_critical_fk_and_duplicate_are_quarantined():
    rows = [
        SourceRow(3, {"id": 1, "company_id": "tcs", "year": "Mar-24"}),
        SourceRow(4, {"id": 2, "company_id": "TCS", "year": "Mar 2024"}),
        SourceRow(5, {"id": 3, "company_id": "MISSING", "year": "Mar 2024"}),
    ]
    validator = Validator()
    accepted = validator.validate("financial_ratios", rows, {"TCS"}, set())
    assert accepted == [{"id": 2, "company_id": "TCS", "year": "2024-03"}]
    assert {(row.source_id, row.reason) for row in validator.rejected} == {
        (1, "DQ-02"),
        (3, "DQ-03"),
    }


@pytest.mark.parametrize(
    "url",
    [
        "https://www.bseindia.com@example.test/annual.pdf",
        "http://127.0.0.1/annual.pdf",
        "https://www.bseindia.com:8080/annual.pdf",
        "file:///annual.pdf",
    ],
)
def test_report_url_restricts_hosts_and_ports(url):
    assert not is_report_url(url)


def test_database_and_audit_reconcile(tmp_path):
    db = tmp_path / "nifty100.db"
    output = tmp_path / "output"
    summary = build_database(ROOT, db, output)
    assert summary["source_rows"] == 12892
    assert summary["foreign_key_violations"] == 0

    conn = sqlite3.connect(db)
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_schema WHERE type = 'table'"
            )
        }
        assert tables == set(TABLES)
        assert conn.execute("SELECT COUNT(*) FROM companies").fetchone() == (92,)
        assert conn.execute("SELECT COUNT(*) FROM stock_prices").fetchone() == (5520,)
        assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
        assert conn.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        queries = (ROOT / "notebooks/exploratory_queries.sql").read_text(
            encoding="utf-8"
        )
        assert len([query for query in queries.split(";") if query.strip()]) == 10
        conn.executescript(queries)
    finally:
        conn.close()

    with (output / "load_audit.csv").open(encoding="utf-8", newline="") as report:
        audit = list(csv.DictReader(report))
    assert len(audit) == 12
    assert all(
        int(row["rows_in"]) == int(row["rows_out"]) + int(row["rejected"])
        for row in audit
    )
    with (output / "quarantined_rows.csv").open(encoding="utf-8", newline="") as report:
        rejected = list(csv.DictReader(report))
    assert len(rejected) == sum(int(row["rejected"]) for row in audit)
    assert len(rejected) == summary["critical_source_rejections"]
    with (output / "dq_rule_summary.csv").open(encoding="utf-8", newline="") as report:
        assert [row["rule_id"] for row in csv.DictReader(report)] == [
            f"DQ-{n:02}" for n in range(1, 17)
        ]
    with (output / "sample_reconciliation.csv").open(
        encoding="utf-8", newline=""
    ) as report:
        sample = list(csv.DictReader(report))
    assert len({row["company_id"] for row in sample}) == 5
    assert {row["result"] for row in sample} == {"MATCH"}
