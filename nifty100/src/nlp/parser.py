"""Parse source analysis fields and compare like-for-like growth windows."""

import re

import pandas as pd

from src.analytics.cagr import calculate_cagr, previous_period
from src.screener.engine import ROOT

FIELDS = [
    "compounded_sales_growth",
    "compounded_profit_growth",
    "stock_price_cagr",
    "roe",
]
PATTERN = re.compile(
    r"(\d+)\s*Years?\s*:?\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*%", re.IGNORECASE
)


def parse_source(source, ratios, prices):
    """Extract percentage values and compare growth figures with calculated results."""
    parsed, failures = [], []
    for row in source.itertuples(index=False):
        ticker = str(row.company_id).strip().upper()
        for metric in FIELDS:
            value = getattr(row, metric)
            if pd.isna(value) or not str(value).strip():
                continue
            match = PATTERN.fullmatch(str(value).strip())
            if match and int(match[1]) > 0:
                parsed.append((ticker, metric, int(match[1]), float(match[2])))
            else:
                failures.append((ticker, metric, value))
    values = pd.DataFrame(
        parsed, columns=["company_id", "metric_type", "period_years", "value_pct"]
    )
    failed = pd.DataFrame(
        failures, columns=["company_id", "metric_type", "source_text"]
    )
    checks = []
    for row in values.itertuples(index=False):
        ticker, metric, years, reported = row
        if metric == "roe":
            continue
        company = ratios.loc[ratios.company_id.eq(ticker) & ratios.has_pl.eq(1)]
        computed = None
        basis = "Latest same-month Sprint 2 ratio"
        if metric == "stock_price_cagr":
            basis = "Adjusted close at month-end over the stated window"
            stock = (
                prices.loc[prices.company_id.eq(ticker)]
                .dropna(subset=["adjusted_close"])
                .sort_values("date")
            )
            if not stock.empty:
                months = stock.date.str[:7]
                end = stock.iloc[-1]
                start = stock.loc[months.eq(previous_period(end.date[:7], years))]
                if not start.empty:
                    computed, _ = calculate_cagr(
                        start.iloc[-1].adjusted_close, end.adjusted_close, years
                    )
        elif not company.empty:
            prefix = "revenue" if metric == "compounded_sales_growth" else "pat"
            key = f"{prefix}_cagr_{years}yr"
            latest = company.sort_values("year").iloc[-1]
            if key in latest and pd.notna(latest[key]):
                computed = latest[key]
        difference = abs(reported - computed) if computed is not None else None
        status = (
            "Unavailable comparison"
            if difference is None
            else ("Review" if difference > 5 else "Within 5 pp")
        )
        checks.append((*row, computed, difference, status, basis))
    compare = pd.DataFrame(
        checks,
        columns=[*values.columns, "computed_pct", "difference_pp", "status", "basis"],
    )
    return values, failed, compare


def export_analysis(ratios, prices, output):
    """Write the parsed text, failed matches, and CAGR review CSV files."""
    source = pd.read_excel(ROOT / "data/raw/analysis.xlsx", header=1)
    results = parse_source(source, ratios, prices)
    for name, data in zip(
        ("analysis_parsed", "parse_failures", "analysis_cagr_review"), results
    ):
        data.to_csv(output / f"{name}.csv", index=False)
