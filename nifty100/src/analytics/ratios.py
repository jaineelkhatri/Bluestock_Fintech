"""Build and audit Sprint 2 financial ratios from the Sprint 1 SQLite snapshot."""

import argparse
import csv
import json
import os
import sqlite3
import sys
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

import numpy as np
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from src.analytics.cagr import period_growth
from src.analytics.cashflow_kpis import assess_fcf, capital_allocation, quality_score
from src.analytics.ratio_review import review_workbooks

CORE_KPIS = (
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
    "return_on_capital_employed_pct",
)
HISTORIES = {
    "revenue": "sales",
    "pat": "net_profit",
    "eps": "earnings_per_share",
    "fcf": "free_cash_flow_cr",
}
WINDOWS = (1, 3, 5, 10)
ALLOCATION_FIELDS = ("cfo_sign", "cfi_sign", "cff_sign", "pattern_label")
REQUIRED_KPIS = (
    *CORE_KPIS,
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "eps_cagr_5yr",
    "composite_quality_score",
)
QUALITY_COMPONENTS = {
    "return_on_equity_pct": (0.30, False),
    "free_cash_flow_cr": (0.25, False),
    "return_on_capital_employed_pct": (0.25, False),
    "debt_to_equity": (0.20, True),
}
INPUT_SQL = """
WITH periods AS (
    SELECT company_id, year FROM profitandloss
    UNION SELECT company_id, year FROM balancesheet
    UNION SELECT company_id, year FROM cashflow
)
SELECT q.company_id, q.year, c.face_value, c.roce_percentage AS snapshot_roce,
       c.roe_percentage AS snapshot_roe,
       s.broad_sector, s.sub_sector, p.id AS pl_id, b.id AS bs_id, f.id AS cf_id,
       p.sales, p.expenses, p.operating_profit, p.opm_percentage, p.other_income,
       p.interest, p.depreciation, p.profit_before_tax, p.tax_percentage, p.net_profit,
       p.eps, p.dividend_payout, b.equity_capital, b.reserves, b.borrowings,
       b.other_liabilities, b.fixed_assets, b.investments, b.other_asset, b.total_assets,
       f.operating_activity, f.investing_activity, f.financing_activity, f.net_cash_flow
FROM periods AS q
JOIN companies AS c ON c.id = q.company_id
LEFT JOIN sectors AS s ON s.company_id = q.company_id
LEFT JOIN profitandloss AS p ON p.company_id = q.company_id AND p.year = q.year
LEFT JOIN balancesheet AS b ON b.company_id = q.company_id AND b.year = q.year
LEFT JOIN cashflow AS f ON f.company_id = q.company_id AND f.year = q.year
ORDER BY q.company_id, q.year
"""


def divide(numerator, denominator, *, percent=False, positive=False):
    """Return a ratio when the numerator and denominator support division."""
    if numerator is None or denominator is None or denominator == 0:
        return None
    if positive and denominator < 0:
        return None
    return numerator / denominator * (100 if percent else 1)


def combine(left, right, *, subtract=False):
    """Apply an arithmetic operation when both source values are available."""
    if left is None or right is None:
        return None
    return left - right if subtract else left + right


def period_metrics(row: dict, valuation: dict) -> dict:
    """Derive metrics from the fields available for one company and period."""
    sales, pat, op = (row[key] for key in ("sales", "net_profit", "operating_profit"))
    equity = combine(row["equity_capital"], row["reserves"])
    debt, assets, fixed = (
        row[key] for key in ("borrowings", "total_assets", "fixed_assets")
    )
    capital = combine(equity, debt)
    ebit = combine(op, row["depreciation"], subtract=True)
    cfo, cfi, cff = (
        row[key]
        for key in ("operating_activity", "investing_activity", "financing_activity")
    )
    fcf = combine(cfo, cfi)
    capex = abs(cfi) if cfi is not None else None
    net_debt = combine(debt, row["investments"], subtract=True)
    working_capital = combine(
        row["other_asset"], row["other_liabilities"], subtract=True
    )
    market_value = valuation.get("market_cap_crore")
    enterprise_value = valuation.get("enterprise_value_crore")

    return {
        "net_profit_margin_pct": divide(pat, sales, percent=True),
        "operating_profit_margin_pct": divide(op, sales, percent=True),
        "return_on_equity_pct": divide(pat, equity, percent=True, positive=True),
        "debt_to_equity": 0 if debt == 0 else divide(debt, equity, positive=True),
        "interest_coverage": divide(
            combine(op, row["other_income"]), row["interest"], positive=True
        ),
        "asset_turnover": divide(sales, assets, positive=True),
        "free_cash_flow_cr": fcf,
        "capex_cr": capex,
        "earnings_per_share": row["eps"],
        "book_value_per_share": divide(
            equity,
            divide(row["equity_capital"], row["face_value"], positive=True),
            positive=True,
        ),
        "dividend_payout_ratio_pct": row["dividend_payout"],
        "total_debt_cr": debt,
        "cash_from_operations_cr": cfo,
        "return_on_capital_employed_pct": divide(
            ebit, capital, percent=True, positive=True
        ),
        "sales": sales,
        "net_profit": pat,
        "ebit_cr": ebit,
        "ebit_margin_pct": divide(ebit, sales, percent=True),
        "pre_tax_margin_pct": divide(row["profit_before_tax"], sales, percent=True),
        "return_on_assets_pct": divide(pat, assets, percent=True, positive=True),
        "effective_tax_rate_pct": row["tax_percentage"],
        "net_debt_investments_proxy_cr": net_debt,
        "net_debt_ebitda_proxy": divide(net_debt, op, positive=True),
        "fixed_asset_turnover": divide(sales, fixed, positive=True),
        "working_capital_days_proxy": divide(
            working_capital * 365 if working_capital is not None else None, sales
        ),
        "equity_to_assets_pct": divide(equity, assets, percent=True, positive=True),
        "debt_to_assets_pct": divide(debt, assets, percent=True, positive=True),
        "equity_multiplier": divide(assets, equity, positive=True),
        "sales_to_equity": divide(sales, equity, positive=True),
        "interest_to_sales_pct": divide(row["interest"], sales, percent=True),
        "operating_cost_to_sales_pct": divide(row["expenses"], sales, percent=True),
        "cfo_to_pat": divide(cfo, pat),
        "capex_intensity_pct": divide(capex, sales, percent=True, positive=True),
        "fcf_conversion_pct": divide(fcf, op, percent=True),
        "fcf_margin_pct": divide(fcf, sales, percent=True),
        "cfo_margin_pct": divide(cfo, sales, percent=True),
        "cfo_to_debt": divide(cfo, debt, positive=True),
        "cfo_to_capex": divide(cfo, capex, positive=True),
        "cash_from_investing_cr": cfi,
        "cash_from_financing_cr": cff,
        "net_cash_flow_cr": row["net_cash_flow"],
        "fcf_yield_simulated_pct": divide(
            fcf, market_value, percent=True, positive=True
        ),
        "pe_simulated": divide(market_value, pat, positive=True),
        "pb_simulated": divide(market_value, equity, positive=True),
        "ev_ebitda_simulated": divide(enterprise_value, op, positive=True),
        "dividend_yield_simulated_pct": valuation.get("dividend_yield_pct"),
    }


def read_market_cap(project):
    """Load the historical reference valuation inputs."""
    with (project / "output/reference_market_cap.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        return {
            (row["company_id"], row["year"]): {
                field: float(row[field]) if row[field] else None
                for field in (
                    "market_cap_crore",
                    "enterprise_value_crore",
                    "dividend_yield_pct",
                )
            }
            for row in csv.DictReader(file)
        }


def issue(company, period, metric, reason, category="data source issue"):
    """Record a ratio review finding with its reporting period and metric."""
    return {
        "company_id": company,
        "year": period,
        "metric": metric,
        "category": category,
        "explanation": reason,
    }


def leverage_flags(ratio, interest_coverage, sector):
    """Return SQLite booleans; leave flags unknown when inputs are missing."""
    high = 0 if sector == "Financials" else None if ratio is None else int(ratio > 5)
    warning = None if interest_coverage is None else int(interest_coverage < 1.5)
    return high, warning


def capex_band(intensity):
    """Classify capital expenditure intensity by its threshold."""
    if intensity is None:
        return None
    if intensity < 3:
        return "Asset Light"
    return "Capital Intensive" if intensity > 8 else "Moderate"


def add_quality_scores(records):
    """Apply the PDF's weights to same-period P10/P90-scaled components."""
    by_period = defaultdict(list)
    for record in records:
        by_period[record["year"]].append(record)

    for peers in by_period.values():
        bounds = {}
        for field in QUALITY_COMPONENTS:
            values = [row[field] for row in peers if row[field] is not None]
            if len(values) >= 2:
                bounds[field] = np.percentile(values, (10, 90))
        for row in peers:
            row["composite_quality_score"] = None
            if len(bounds) != len(QUALITY_COMPONENTS) or any(
                row[field] is None for field in bounds
            ):
                continue
            score = 0.0
            for field, (weight, inverse) in QUALITY_COMPONENTS.items():
                low, high = bounds[field]
                value = 50.0 if low == high else (row[field] - low) * 100 / (high - low)
                value = min(100.0, max(0.0, value))
                score += weight * (100 - value if inverse else value)
            row["composite_quality_score"] = float(score)


def screener_preview(records):
    """Screen one most recent period with both ratios per company."""
    latest = {}
    for row in records:
        roe, debt = row["return_on_equity_pct"], row["debt_to_equity"]
        company = row["company_id"]
        if (
            roe is not None
            and debt is not None
            and (company not in latest or row["year"] > latest[company]["year"])
        ):
            latest[company] = row
    columns = ("company_id", "year", "return_on_equity_pct", "debt_to_equity")
    return [
        {field: row[field] for field in columns}
        for row in sorted(
            latest.values(),
            key=lambda row: (-row["return_on_equity_pct"], row["company_id"]),
        )
        if row["return_on_equity_pct"] > 15 and row["debt_to_equity"] < 1
    ]


def calculate(rows, market):
    """Compute historical company ratios and their associated review findings."""
    ratios, events, allocations, sector_notes = [], [], [], []
    histories = defaultdict(dict)
    groups = defaultdict(list)
    roce_field = "return_on_capital_employed_pct"

    for row in rows:
        company, period = row["company_id"], row["year"]
        metrics = period_metrics(row, market.get((company, period[:4]), {}))
        record = {"company_id": company, "year": period, **metrics}
        histories[company][period] = record
        ratios.append(record)
        if row["broad_sector"] == "Financials" and metrics[roce_field] is not None:
            groups[row["sub_sector"], period].append(metrics[roce_field])
            groups["Financials", period].append(metrics[roce_field])

    latest_roce = {
        company: max(
            (
                period
                for period, record in periods.items()
                if record[roce_field] is not None
            ),
            default=max(periods),
        )
        for company, periods in histories.items()
    }

    latest_roe = {
        company: max(
            (
                period
                for period, metrics in periods.items()
                if metrics["return_on_equity_pct"] is not None
            ),
            default=max(periods),
        )
        for company, periods in histories.items()
    }
    for row, record in zip(rows, ratios, strict=True):
        company, period = row["company_id"], row["year"]
        history = histories[company]
        pat, cfo_pat = record["net_profit"], record["cfo_to_pat"]
        for prefix, field in HISTORIES.items():
            values = {date: metrics[field] for date, metrics in history.items()}
            for window in WINDOWS:
                keyword = f"{prefix}_cagr_{window}yr"
                value, flag = period_growth(values, period, window)
                record[keyword] = value
                record[f"{keyword}_flag"] = flag
                if flag:
                    events.append(
                        issue(
                            company,
                            period,
                            keyword,
                            f"{flag}: {window}-year window ending {period}",
                        )
                    )

        cash_quality, quality_label = quality_score(
            {date: metrics["cfo_to_pat"] for date, metrics in history.items()},
            period,
        )
        record["cfo_quality_score"] = cash_quality
        record["cfo_quality_label"] = quality_label
        record["capex_intensity_label"] = capex_band(record["capex_intensity_pct"])
        record["fcf_concern"] = assess_fcf(
            {date: metrics["free_cash_flow_cr"] for date, metrics in history.items()},
            period,
        )
        if row["interest"] == 0:
            status = "Debt Free" if row["borrowings"] == 0 else "Zero reported interest"
            events.append(issue(company, period, "interest_coverage", status))
        elif row["interest"] is not None and row["interest"] < 0:
            status = "Negative reported interest"
            events.append(issue(company, period, "interest_coverage", status))
        elif record["interest_coverage"] is not None:
            status = "Below 1.5x" if record["interest_coverage"] < 1.5 else "Calculated"
        else:
            status = "Missing input"
        record["interest_coverage_status"] = status
        record["icr_label"] = status
        high, warning = leverage_flags(
            record["debt_to_equity"], record["interest_coverage"], row["broad_sector"]
        )
        record["high_leverage_flag"] = high
        record["icr_warning_flag"] = warning
        if warning:
            events.append(
                issue(
                    company,
                    period,
                    "interest_coverage",
                    "Reported interest coverage is below 1.5x",
                )
            )
        if high:
            events.append(
                issue(
                    company,
                    period,
                    "debt_to_equity",
                    "Above 5x for non-financial company",
                )
            )
        margin = record["operating_profit_margin_pct"]
        if (
            margin is not None
            and row["opm_percentage"] is not None
            and abs(margin - row["opm_percentage"]) > 1
        ):
            events.append(
                issue(
                    company,
                    period,
                    "operating_profit_margin_pct",
                    f"Source OPM {row['opm_percentage']} and computed OPM {margin:.4f} differ by more than 1 pp",
                    "formula discrepancy",
                )
            )
        equity = combine(row["equity_capital"], row["reserves"])
        for metric, denominator in (
            ("net_profit_margin_pct", row["sales"]),
            ("operating_profit_margin_pct", row["sales"]),
            ("asset_turnover", row["total_assets"]),
            ("return_on_equity_pct", equity),
            ("return_on_capital_employed_pct", combine(equity, row["borrowings"])),
            ("debt_to_equity", equity),
            ("fixed_asset_turnover", row["fixed_assets"]),
            ("cfo_to_pat", row["net_profit"]),
            ("fcf_conversion_pct", row["operating_profit"]),
        ):
            if denominator is not None and denominator == 0:
                events.append(issue(company, period, metric, "ZERO_DENOMINATOR"))
            if (
                metric == "return_on_equity_pct"
                and denominator is not None
                and denominator < 0
            ):
                events.append(issue(company, period, metric, "NEGATIVE_EQUITY"))

        peer_group = row["sub_sector"]
        peers = groups.get((peer_group, period), ())
        benchmark = peer_group if len(peers) >= 2 else None
        if len(peers) < 2 and row["broad_sector"] == "Financials":
            peers = groups.get(("Financials", period), ())
            benchmark = "Financials" if len(peers) >= 2 else None
        peer_median = median(peers) if benchmark else None
        record["roce_sector_median_pct"] = peer_median
        record["roce_vs_sector_pp"] = combine(
            record[roce_field], peer_median, subtract=True
        )

        if period == latest_roe[company]:
            gap = combine(
                record["return_on_equity_pct"], row["snapshot_roe"], subtract=True
            )
            if gap is not None and abs(gap) > 5:
                events.append(
                    issue(
                        company,
                        period,
                        "return_on_equity_pct",
                        f"Computed ROE and undated workbook snapshot differ by {gap:.2f} pp. Use computed ROE for analytics.",
                        "version difference",
                    )
                )

        if period == latest_roce[company]:
            roce_gap = combine(record[roce_field], row["snapshot_roce"], subtract=True)
            if roce_gap is not None and abs(roce_gap) > 5:
                events.append(
                    issue(
                        company,
                        period,
                        roce_field,
                        f"Computed ROCE and undated workbook snapshot differ by {roce_gap:.2f} pp.",
                        "version difference",
                    )
                )
            sector_notes.append(
                {
                    "company_id": company,
                    "year": period,
                    "sector": row["broad_sector"],
                    "sub_sector": peer_group,
                    "calculated_roce_pct": record[roce_field],
                    "snapshot_roce_pct": row["snapshot_roce"],
                    "peer_median_pct": peer_median,
                    "benchmark_group": benchmark,
                    "peer_observations": len(peers),
                    "gap_to_peer_median_pp": record["roce_vs_sector_pp"],
                    "snapshot_gap_pp": combine(
                        record[roce_field], row["snapshot_roce"], subtract=True
                    ),
                    "snapshot_note": "Undated company snapshot; compare for review only",
                }
            )

        pattern, label = capital_allocation(
            row["operating_activity"],
            row["investing_activity"],
            row["financing_activity"],
            cfo_pat if pat is not None and pat > 0 else None,
        )
        allocation = dict(
            zip(
                ALLOCATION_FIELDS,
                (*tuple(pattern or (None, None, None)), label),
                strict=True,
            )
        )
        allocations.append({"company_id": company, "year": period, **allocation})
        record["capital_allocation_pattern"] = label
        record["has_pl"] = int(row["pl_id"] is not None)
        record["has_bs"] = int(row["bs_id"] is not None)
        record["has_cf"] = int(row["cf_id"] is not None)

    add_quality_scores(ratios)
    return ratios, events, allocations, sector_notes


TEXT_FIELDS = {
    "cfo_quality_label",
    "fcf_concern",
    "interest_coverage_status",
    "capital_allocation_pattern",
    "icr_label",
    "capex_intensity_label",
    *(f"{prefix}_cagr_{window}yr_flag" for prefix in HISTORIES for window in WINDOWS),
}
INPUT_FLAGS = {"has_pl", "has_bs", "has_cf", "high_leverage_flag", "icr_warning_flag"}


def materialize(conn, records, allocations):
    """Build the Sprint 2 financial-ratio database and associated outputs."""
    fields = tuple(records[0])
    typed_fields = [
        f"{field} {'TEXT' if field in TEXT_FIELDS else 'INTEGER' if field in INPUT_FLAGS else 'REAL'}"
        for field in fields[2:]
    ]
    conn.executescript(f"""
        CREATE TABLE financial_ratios (
            company_id TEXT NOT NULL REFERENCES companies(id),
            year TEXT NOT NULL,
            {", ".join(typed_fields)},
            PRIMARY KEY(company_id, year)
        ) STRICT;
        CREATE TABLE capital_allocation (
            company_id TEXT NOT NULL,
            year TEXT NOT NULL,
            cfo_sign TEXT,
            cfi_sign TEXT,
            cff_sign TEXT,
            pattern_label TEXT NOT NULL,
            PRIMARY KEY(company_id, year),
            FOREIGN KEY(company_id, year) REFERENCES financial_ratios(company_id, year)
        ) STRICT;
    """)
    for table, values, columns in (
        ("financial_ratios", records, fields),
        ("capital_allocation", allocations, ("company_id", "year", *ALLOCATION_FIELDS)),
    ):
        conn.executemany(
            f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(':' + name for name in columns)})",
            values,
        )
    conn.commit()


def write_csv(path, rows, columns=None):
    """Write the supplied ratio rows to a CSV file."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns or tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build_ratio_database(
    project: Path, source: Path, database: Path, output: Path
) -> dict:
    """Build from a read-only Sprint 1 snapshot and write Sprint 2 outputs."""
    if database.resolve() == source.resolve():
        raise ValueError("Use a separate Sprint 2 database path.")
    database.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)

    with (
        TemporaryDirectory(prefix=".ratios-", dir=database.parent) as db_temp,
        TemporaryDirectory(prefix=".ratios-", dir=output) as results_temp,
    ):
        temporary_db = Path(db_temp) / database.name
        report = Path(results_temp)
        with (
            closing(
                sqlite3.connect(f"{source.resolve().as_uri()}?mode=ro", uri=True)
            ) as original,
            closing(sqlite3.connect(temporary_db)) as conn,
        ):
            original.backup(conn)
            conn.execute("PRAGMA foreign_keys = ON")
            conn.row_factory = sqlite3.Row
            rows = [dict(row) for row in conn.execute(INPUT_SQL)]
            records, events, allocations, sector_notes = calculate(
                rows, read_market_cap(project)
            )
            materialize(conn, records, allocations)
            if conn.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Sprint 2 foreign-key check failed.")
            if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Sprint 2 integrity check failed.")

        checks = review_workbooks(project, rows, records)
        selected = screener_preview(records)
        write_csv(
            report / "sprint2_screener_preview.csv",
            selected,
            ("company_id", "year", "return_on_equity_pct", "debt_to_equity"),
        )
        write_csv(report / "financial_ratios.csv", records)
        write_csv(report / "capital_allocation.csv", allocations)
        write_csv(report / "sector_roce_notes.csv", sector_notes)
        write_csv(report / "ratio_workbook_review.csv", checks)
        with (report / "ratio_edge_cases.log").open("w", encoding="utf-8") as file:
            for event in events:
                file.write(json.dumps(event) + "\n")

        summary = {
            "companies": len({row["company_id"] for row in records}),
            "company_periods": len(records),
            "periods_with_all_three_statements": sum(
                row["has_pl"] and row["has_bs"] and row["has_cf"] for row in records
            ),
            "numeric_kpi_columns_excluding_sales_and_pat_inputs": len(records[0])
            - 2
            - len(TEXT_FIELDS)
            - len(INPUT_FLAGS)
            - 2,
            "periods_with_all_core_kpis": sum(
                all(row[column] is not None for column in CORE_KPIS) for row in records
            ),
            "core_kpi_null_counts": {
                column: sum(row[column] is None for row in records)
                for column in CORE_KPIS
            },
            "workbook_checks": len(checks),
            "workbook_checks_passed": sum(
                check["result"] == "PASS" for check in checks
            ),
            "foreign_key_violations": 0,
            "null_only_required_kpis": [
                field
                for field in REQUIRED_KPIS
                if all(row[field] is None for row in records)
            ],
            "screener_preview_count": len(selected),
            "screener_preview_in_expected_range": 15 <= len(selected) <= 50,
            "source_status": "provisional_pending_sprint_1_signoff",
            "team_lead_review": "pending",
        }
        (report / "ratio_build_summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )
        os.replace(temporary_db, database)
        for file in report.iterdir():
            os.replace(file, output / file.name)
    return summary


def main():
    """Run the Sprint 2 ratio build from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=ROOT)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    project = args.project.resolve()
    source = args.source or project / dotenv_values(project / ".env").get(
        "DB_PATH", "data/nifty100.db"
    )
    destination = args.database or project / "data/nifty100_sprint2.db"
    output = args.output or project / "output"
    print(
        json.dumps(build_ratio_database(project, source, destination, output), indent=2)
    )


if __name__ == "__main__":
    main()
