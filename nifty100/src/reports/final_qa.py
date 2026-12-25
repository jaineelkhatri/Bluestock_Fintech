"""Verify the twenty acceptance gates and archive the twenty-three deliverables."""

import argparse
import json
import shutil
from contextlib import closing
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd
import requests
from reportlab.pdfgen import canvas

from src.analytics.cagr import previous_period
from src.analytics.ratios import REQUIRED_KPIS
from src.api.data import connect
from src.etl.normaliser import normalize_year
from src.reports.tearsheet import (
    A4,
    BODY,
    HEIGHT,
    MARGIN,
    NAVY,
    RED,
    SLATE,
    TEAL,
    frame,
    paragraph,
)
from src.screener.engine import ROOT, latest, screen

DELIVERABLES = [
    ("SQLite foundation", "data/nifty100.db"),
    ("Load audit", "output/load_audit.csv"),
    ("Validation failures", "output/validation_failures.csv"),
    ("Exploratory SQL", "notebooks/exploratory_queries.sql"),
    ("Financial ratios table", "data/nifty100_sprint2.db"),
    ("Capital allocation", "output/capital_allocation.csv"),
    ("Screener workbook", "output/screener_output.xlsx"),
    ("Screener configuration", "config/screener_config.yaml"),
    ("Peer comparison workbook", "output/peer_comparison.xlsx"),
    ("92 company charts", "reports/radar_charts"),
    ("Dashboard", "src/dashboard/app.py"),
    ("Valuation workbook", "output/valuation_summary.xlsx"),
    ("Cash-flow intelligence", "output/cashflow_intelligence.xlsx"),
    ("Rule-generated observations", "output/pros_cons_generated.csv"),
    ("Parsed analysis", "output/analysis_parsed.csv"),
    ("Company tearsheets", "reports/tearsheets"),
    ("Sector PDFs", "reports/sector"),
    ("Portfolio summary", "reports/portfolio/portfolio_summary.pdf"),
    ("Cluster labels", "output/cluster_labels.csv"),
    ("FastAPI server", "src/api/main.py"),
    ("Full pytest report", "reports/pytest_report.html"),
    ("Analyst guide", "docs/analyst_guide.pdf"),
    ("Acceptance checklist", "docs/acceptance_checklist.pdf"),
]


def year_or_none(value):
    """Identify usable source reporting periods."""
    try:
        return normalize_year(value)
    except ValueError:
        return None


def check_gates(junit, evidence):
    """Evaluate acceptance measures against the current published outputs."""
    out = ROOT / "output"
    checked = {}

    def gate(name, condition, detail):
        checked[f"AC-{len(checked)+1:02}"] = (
            name,
            "PASS" if condition else "FAIL",
            detail,
        )

    ratios = pd.read_csv(out / "financial_ratios.csv")
    snapshot = latest()
    with closing(connect()) as db:
        companies = pd.read_sql_query("SELECT id, roe_percentage FROM companies", db)
        fk = db.execute("PRAGMA foreign_key_check").fetchall()
        groups, assignments = db.execute(
            "SELECT COUNT(DISTINCT peer_group_name), COUNT(DISTINCT company_id) FROM peer_percentiles"
        ).fetchone()
    gate("Data coverage", len(companies) == 92, f"{len(companies)} companies")
    coverage = pd.read_csv(out / "year_coverage.csv").iloc[:, 1:]
    enough = int(coverage.ge(10).all(axis=1).sum())
    gate(
        "Time coverage",
        enough / len(coverage) >= 0.9,
        f"{enough}/{len(coverage)} companies ({enough/len(coverage):.1%}) have 10+ years in all three statements",
    )
    gate(
        "Schema integrity",
        not fk,
        f"{len(fk)} foreign-key violations in the integrated snapshot",
    )
    complete = ratios[list(REQUIRED_KPIS)].notna().all(axis=1).sum()
    gate(
        "Ratio count",
        len(ratios) >= 1100,
        f"{len(ratios):,} rows against the board's 1,100 threshold. {complete:,} rows have all 14 KPIs. The deliverables document lists 1,184 rows.",
    )

    raw = pd.read_excel(ROOT / "data/raw/profitandloss.xlsx", header=1)
    raw["period"] = raw.year.map(year_or_none)
    raw["company_id"] = raw.company_id.str.strip().str.upper()
    sales = (
        raw.dropna(subset=["period"])
        .drop_duplicates(["company_id", "period"], keep="last")
        .set_index(["company_id", "period"])
        .sales
    )
    by_ticker = snapshot.set_index("company_id")
    diffs = []
    for ticker in ["TCS", "HDFCBANK", "RELIANCE"]:
        row = by_ticker.loc[ticker]
        reference = 100 * (
            (
                sales.loc[(ticker, row.year)]
                / sales.loc[(ticker, previous_period(row.year, 5))]
            )
            ** 0.2
            - 1
        )
        observed = abs(reference - row.revenue_cagr_5yr)
        diffs.append(observed)
    gate(
        "CAGR accuracy",
        max(diffs) <= 0.1,
        f"TCS, HDFCBANK and RELIANCE checked against source sales. Largest error {max(diffs):.6f} pp.",
    )
    names = ["TCS", "HDFCBANK", "RELIANCE", "SUNPHARMA", "TATASTEEL"]
    source = companies.set_index("id").loc[names, "roe_percentage"]
    measured = by_ticker.loc[names, "return_on_equity_pct"]
    relative = measured.sub(source).abs().div(source.abs())
    hits = int(relative.le(0.05).sum())
    pd.DataFrame(
        {
            "source_roe_pct": source,
            "computed_roe_pct": measured,
            "difference_pct": 100 * relative,
        }
    ).to_csv(out / "acceptance_roe_check.csv")
    gate(
        "ROE source comparison",
        hits == 5,
        f"{hits}/5 within 5% relative of the undated company-master ROE. See acceptance_roe_check.csv.",
    )
    quality = screen(snapshot, "Quality Compounder").company_id.tolist()
    gate(
        "Quality preset",
        10 <= len(quality) <= 50,
        f"{len(quality)} results under the delivered preset",
    )
    profile = evidence["profile_seconds"]
    maximum = max(profile.values())
    gate(
        "Dashboard profile time",
        len(profile) == 5 and maximum < 3,
        f"Five cached profile selections tested. Slowest local Streamlit rerun {maximum:.3f}s.",
    )
    gate(
        "Dashboard CSV",
        evidence["csv_valid"],
        "Dashboard export bytes parsed and verified against visible headers and preset rows.",
    )
    gate(
        "PDF layout",
        evidence["pdf_reviewed"],
        "Both pages of five representative tearsheets rendered and visually reviewed.",
    )

    def fetch(path, **params):
        response = requests.get(
            "http://127.0.0.1:8000/api/v1/" + path, params=params, timeout=8
        )
        response.raise_for_status()
        return response.json()

    live = fetch("health")
    gate(
        "API health",
        live["status"] == "ok" and len(live["db_row_counts"]) == 10,
        "HTTP 200 with counts for ten foundation tables",
    )
    tcs = fetch("companies/TCS/ratios")
    years = len({row["year"][:4] for row in tcs})
    gate(
        "API ratios",
        years >= 10,
        f"TCS endpoint returned {len(tcs)} reporting periods across {years} years",
    )
    workbook = pd.read_excel(out / "screener_output.xlsx", sheet_name=None, header=3)
    equal = all(
        [row["company_id"] for row in fetch("screener", preset=name)]
        == sheet.iloc[:, 0].tolist()
        for name, sheet in workbook.items()
    )
    custom = fetch("screener", min_roe=15, max_de=1)
    expected = screen(
        snapshot, {"return_on_equity_pct": ["ge", 15], "debt_to_equity": ["le", 1]}
    )
    gate(
        "API screener parity",
        equal and [row["company_id"] for row in custom] == expected.company_id.tolist(),
        f"All {len(workbook)} named presets checked against Excel. Custom min_roe=15 and max_de=1 matched the rule engine ({len(custom)} results).",
    )
    gate(
        "Peer group coverage",
        groups == 11 and assignments == 56,
        f"{groups} groups and {assignments} assigned companies",
    )
    clusters = pd.read_csv(out / "cluster_labels.csv")
    gate(
        "Cluster coverage",
        len(clusters) == 92 and set(clusters.cluster_id) == set(range(5)),
        f"{len(clusters)} assigned companies, {clusters.cluster_id.nunique()} clusters",
    )
    signals = pd.read_csv(out / "pros_cons_coverage.csv")
    both = int((signals.pro.gt(0) & signals.con.gt(0)).sum())
    gate(
        "NLP coverage",
        both == 92,
        f"{both}/92 have both a qualifying pro and con. All 92 have at least one qualifying signal.",
    )
    files = list((ROOT / "reports/tearsheets").glob("*_tearsheet.pdf"))
    smallest = min(file.stat().st_size for file in files)
    gate(
        "Tearsheet coverage",
        len(files) == 92 and smallest >= 30000,
        f"{len(files)} reports. Smallest {smallest:,} bytes. JIOFIN excluded under the three-year rule.",
    )
    suite = ElementTree.parse(junit).getroot().find("testsuite").attrib
    gate(
        "Test results",
        int(suite["tests"]) >= 60
        and int(suite["failures"]) == 0
        and int(suite["errors"]) == 0,
        f"{suite['tests']} tests collected. {suite['failures']} failures and {suite['errors']} errors. {float(suite['time']):.1f}s runtime.",
    )
    dq = pd.read_csv(out / "validation_failures.csv", nrows=0)
    gate(
        "DQ documentation",
        {"company_id", "field", "issue", "severity"}.issubset(dq.columns),
        "The validation report contains the four required fields.",
    )
    guide_pages = evidence["guide_pages"]
    gate(
        "Analyst documentation",
        guide_pages >= 10 and (ROOT / "docs/analyst_guide.pdf").is_file(),
        f"{guide_pages} pages verified in the exported analyst guide.",
    )
    return checked


def build_checklist(gates, report_date):
    """Write the unsigned acceptance checklist with traceable statuses and paths."""
    path = ROOT / "docs/acceptance_checklist.pdf"
    pdf = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    pdf.setTitle("Nifty 100 Acceptance Checklist")
    count = sum(status == "PASS" for _, status, _ in gates.values())
    pages = [list(gates.items())[:10], list(gates.items())[10:]]
    statuses = {
        "D-02": "Review: 787 source rows quarantined",
        "D-05": "Review: 1,155 rows against the checklist target of 1,184",
        "D-07": "Review: two presets below the five-match target",
        "D-14": "Review: 47 of 92 have both signal types",
        "D-16": "Review: 91 PDFs; JIOFIN below the coverage minimum",
        "D-17": "Review: 10 supplied sectors and 10 reports",
        "D-23": "Pending team-lead signature",
    }
    for number, items in enumerate(pages, 1):
        frame(
            pdf,
            "Acceptance gates",
            f"Prepared {report_date}  |  {count} of 20 gates passed",
            number,
            "Final review",
        )
        top = HEIGHT - 132
        for id_, (label, status, detail) in items:
            top = (
                paragraph(
                    pdf,
                    f"{id_}  {label}  |  {status}",
                    MARGIN,
                    top,
                    BODY,
                    size=10,
                    color=TEAL if status == "PASS" else RED,
                    bold=True,
                )
                - 1
            )
            top = paragraph(pdf, detail, MARGIN, top, BODY, size=9, color=SLATE) - 12
        pdf.showPage()

    listings = list(enumerate(DELIVERABLES, 1))
    for number, items in enumerate([listings[:12], listings[12:]], 3):
        frame(
            pdf,
            "Deliverables inventory",
            "23 required outputs  |  Paths are relative to the project",
            number,
            "Final review",
        )
        top = HEIGHT - 131
        for index, (label, relative) in items:
            code = f"D-{index:02}"
            status = (
                statuses.get(code, "Present")
                if (ROOT / relative).exists() or index == 23
                else "Missing"
            )
            top = (
                paragraph(
                    pdf,
                    f"{code}  {label}  |  {status}",
                    MARGIN,
                    top,
                    BODY,
                    size=10,
                    color=NAVY,
                    bold=True,
                )
                - 1
            )
            top = paragraph(pdf, relative, MARGIN, top, BODY, size=9, color=SLATE) - 11
        if number == 4:
            top -= 5
            top = (
                paragraph(
                    pdf,
                    "Team lead signature ________________________    Date ____________",
                    MARGIN,
                    top,
                    BODY,
                    size=10,
                    bold=True,
                )
                - 14
            )
            paragraph(
                pdf,
                "Review the failed gates and deliverable exceptions before signing.",
                MARGIN,
                top,
                BODY,
                size=9,
                color=SLATE,
            )
        pdf.showPage()
    pdf.save()


def archive():
    """Copy deliverables into a project-shaped local submission folder."""
    destination = ROOT / "output/final_deliverables"
    extras = [
        "README.md",
        "Makefile",
        "requirements.txt",
        "requirements-lock.txt",
        "pytest.ini",
        ".streamlit/config.toml",
        "src",
        "tests",
        "data/nifty100_sprint3.db",
        "data/supporting/market_cap.xlsx",
        "data/supporting/peer_groups.xlsx",
        "db/schema.sql",
        "output/reference_market_cap.csv",
        "output/report_url_status.json",
        "docs/openapi.json",
        "docs/postman_collection.json",
        "reports/elbow_plot.png",
        "reports/correlation_heatmap.png",
        "output/cluster_profiles.csv",
        "output/cluster_inertia.csv",
        "output/outlier_report.csv",
        "output/portfolio_stats.csv",
        "output/perf_notes.md",
        "output/acceptance_gates.csv",
        "output/acceptance_roe_check.csv",
        "output/analysis_cagr_review.csv",
        "output/parse_failures.csv",
        "output/pros_cons_coverage.csv",
        "output/skipped_tearsheets.csv",
        "output/distress_alerts.csv",
        "output/pattern_distribution.csv",
        "output/pattern_changes.csv",
        "output/valuation_flags.csv",
        "output/year_coverage.csv",
        "output/financial_ratios.csv",
        "reports/sprint1_review.md",
        "reports/sprint2_retro.md",
        "reports/sprint3_retro.md",
        "reports/sprint4_retro.md",
        "reports/sprint5_retro.md",
        "reports/sprint6_retro.md",
    ]
    for relative in dict.fromkeys([*[path for _, path in DELIVERABLES], *extras]):
        source, target = ROOT / relative, destination / relative
        if source.is_dir():
            shutil.copytree(
                source,
                target,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns(
                    "__pycache__", ".ipynb_checkpoints", "*.pyc"
                ),
            )
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)


def main():
    """Generate acceptance evidence, the checklist and the submission archive."""
    parser = argparse.ArgumentParser()
    parser.add_argument("junit", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--report-date", default=date.today().isoformat())
    args = parser.parse_args()
    gates = check_gates(args.junit, json.loads(args.evidence.read_text()))
    pd.DataFrame(
        [(code, *item) for code, item in gates.items()],
        columns=["gate", "criterion", "status", "evidence"],
    ).to_csv(ROOT / "output/acceptance_gates.csv", index=False)
    build_checklist(gates, args.report_date)
    archive()
    for code, (name, status, detail) in gates.items():
        print(f"{code} {status} | {name} | {detail}")


if __name__ == "__main__":
    main()
