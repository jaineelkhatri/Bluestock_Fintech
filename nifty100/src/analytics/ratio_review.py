"""Recompute sample values independently from the original Excel cells."""

from decimal import Decimal, localcontext
from pathlib import Path

from openpyxl import load_workbook

SAMPLE_COMPANIES = ("HDFCBANK", "INFY", "ITC", "RELIANCE", "TCS")


def workbook_rows(path: Path) -> dict:
    """Read workbook values with their source row references."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook.active.iter_rows(min_row=2, values_only=True)
        columns = next(rows)
        return {
            row[0]: (line, dict(zip(columns, row, strict=True)))
            for line, row in enumerate(rows, start=3)
            if row[0] is not None
        }
    finally:
        workbook.close()


def decimal(value) -> Decimal:
    """Convert a source cell value to a decimal for formula reconciliation."""
    return Decimal(str(value))


def review_workbooks(
    project: Path, inputs: list[dict], calculated: list[dict]
) -> list[dict]:
    """Reconcile calculated metrics against the source workbooks."""
    raw = {
        name: workbook_rows(project / f"data/raw/{name}.xlsx")
        for name in ("profitandloss", "balancesheet", "cashflow")
    }
    computed = {(row["company_id"], row["year"]): row for row in calculated}
    periods = {(row["company_id"], row["year"]): row for row in inputs}
    comparisons = []

    def add(company, period, metric, reference, formula, expected, tolerance):
        actual = computed[company, period][metric]
        difference = abs(decimal(actual) - expected) if actual is not None else None
        comparisons.append(
            {
                "company_id": company,
                "year": period,
                "metric": metric,
                "workbook_cells": reference,
                "formula": formula,
                "expected": str(expected),
                "computed": actual,
                "absolute_difference": (
                    str(difference) if difference is not None else None
                ),
                "tolerance": str(tolerance),
                "result": (
                    "PASS"
                    if difference is not None and difference <= tolerance
                    else "FAIL"
                ),
            }
        )

    for company in SAMPLE_COMPANIES:
        matches = [
            period
            for (ticker, period), row in periods.items()
            if ticker == company
            and all(row[key] is not None for key in ("pl_id", "bs_id", "cf_id"))
        ]
        period = max(matches)
        current = periods[company, period]
        pl_row, pl = raw["profitandloss"][current["pl_id"]]
        bs_row, bs = raw["balancesheet"][current["bs_id"]]
        cf_row, cf = raw["cashflow"][current["cf_id"]]
        tolerance = Decimal("0.000001")
        with localcontext() as context:
            context.prec = 30
            add(
                company,
                period,
                "net_profit_margin_pct",
                f"profitandloss.xlsx!D{pl_row},M{pl_row}",
                "net profit / sales × 100",
                decimal(pl["net_profit"]) / decimal(pl["sales"]) * 100,
                tolerance,
            )
            add(
                company,
                period,
                "return_on_equity_pct",
                f"profitandloss.xlsx!M{pl_row}; balancesheet.xlsx!D{bs_row}:E{bs_row}",
                "net profit / (equity capital + reserves) × 100",
                decimal(pl["net_profit"])
                / (decimal(bs["equity_capital"]) + decimal(bs["reserves"]))
                * 100,
                tolerance,
            )
            add(
                company,
                period,
                "free_cash_flow_cr",
                f"cashflow.xlsx!D{cf_row}:E{cf_row}",
                "operating cash flow + investing cash flow",
                decimal(cf["operating_activity"]) + decimal(cf["investing_activity"]),
                tolerance,
            )
            year, month = period.split("-")
            earlier = periods.get((company, f"{int(year) - 5}-{month}"))
            if earlier and earlier["pl_id"] is not None:
                start_row, start = raw["profitandloss"][earlier["pl_id"]]
                expected = (
                    (decimal(pl["sales"]) / decimal(start["sales"])) ** (Decimal(1) / 5)
                    - 1
                ) * 100
                add(
                    company,
                    period,
                    "revenue_cagr_5yr",
                    f"profitandloss.xlsx!D{start_row},D{pl_row}",
                    "((current sales / starting sales)^(1/5) − 1) × 100",
                    expected,
                    Decimal("0.1"),
                )
    return comparisons
