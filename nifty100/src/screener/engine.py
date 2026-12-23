"""Sprint 3 sector scoring and strict, configurable screens. Percent inputs use points."""

import operator
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
WEIGHTS = {
    "return_on_equity_pct": 15,
    "return_on_capital_employed_pct": 10,
    "net_profit_margin_pct": 10,
    "fcf_cagr_5yr": 15,
    "cfo_to_pat": 10,
    "fcf_positive": 5,
    "revenue_cagr_5yr": 10,
    "pat_cagr_5yr": 10,
    "debt_to_equity": 10,
    "interest_coverage": 5,
}
METRICS = [
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "net_profit_margin_pct",
    "debt_to_equity",
    "free_cash_flow_cr",
    "pat_cagr_5yr",
    "revenue_cagr_5yr",
    "eps_cagr_5yr",
    "interest_coverage",
    "asset_turnover",
    "operating_profit_margin_pct",
    "pe_simulated",
    "pb_simulated",
    "dividend_yield_simulated_pct",
    "market_cap_crore",
    "net_profit",
    "sales",
    "dividend_payout_ratio_pct",
    "revenue_cagr_3yr",
    "composite_quality_score",
]
OPERATORS = {
    "gt": operator.gt,
    "lt": operator.lt,
    "eq": operator.eq,
    "ge": operator.ge,
    "le": operator.le,
}


def presets():
    """Load the named threshold rules from the project configuration."""
    return yaml.safe_load((ROOT / "config/screener_config.yaml").read_text())


def history():
    """Load historical ratios and join market inputs and prior-year leverage."""
    with sqlite3.connect(
        (ROOT / "data/nifty100_sprint2.db").as_uri() + "?mode=ro", uri=True
    ) as db:
        rows = pd.read_sql_query(
            """SELECT r.*, c.company_name, s.broad_sector
            FROM financial_ratios r JOIN companies c ON c.id=r.company_id
            LEFT JOIN sectors s ON s.company_id=c.id""",
            db,
        )
    rows["calendar_year"] = rows.year.str[:4].astype(int)
    market = pd.read_csv(ROOT / "output/reference_market_cap.csv").rename(
        columns={"year": "calendar_year"}
    )
    rows = rows.merge(
        market[["company_id", "calendar_year", "market_cap_crore"]],
        how="left",
        validate="many_to_one",
    )
    previous = rows[["company_id", "year", "debt_to_equity"]].copy()
    previous["year"] = (pd.PeriodIndex(previous.year, freq="M") + 12).astype(str)
    rows = rows.merge(
        previous.rename(columns={"debt_to_equity": "previous_de"}),
        how="left",
        on=["company_id", "year"],
        validate="one_to_one",
    )
    rows["debt_to_equity_yoy_change"] = rows.debt_to_equity - rows.previous_de
    return rows


def score(frame):
    """Compute sector-relative quality scores from the available weighted components."""
    frame = frame.copy()
    frame["fcf_positive"] = (
        frame.free_cash_flow_cr.gt(0)
        .where(frame.free_cash_flow_cr.notna())
        .astype(float)
    )
    total = pd.Series(0.0, index=frame.index)
    coverage = total.copy()
    for metric, weight in WEIGHTS.items():
        values = frame[metric]
        grouped = values.groupby(frame.broad_sector)
        low = grouped.transform("quantile", q=0.1)
        high = grouped.transform("quantile", q=0.9)
        scaled = (
            ((values - low) / (high - low))
            .clip(0, 1)
            .mask(high.eq(low), 0.5)
            .where(values.notna())
        )
        if metric == "debt_to_equity":
            scaled = 1 - scaled
        if metric == "interest_coverage":
            scaled = scaled.mask(frame.icr_label.eq("Debt Free"), 1.0)
        total += scaled.fillna(0) * weight
        coverage += scaled.notna() * weight
    frame["score_weight_available_pct"] = coverage
    frame["composite_quality_score"] = 100 * total / coverage.replace(0, np.nan)
    return frame


def latest(rows=None):
    """Select the latest profit and loss observation per ticker and score it."""
    rows = history() if rows is None else rows
    return score(
        rows.loc[rows.has_pl.eq(1)]
        .sort_values("year")
        .drop_duplicates("company_id", keep="last")
    )


def screen(frame, rules):
    """Apply threshold rules and return matching companies in ranked order."""
    if isinstance(rules, str):
        rules = presets()[rules]
    keep = pd.Series(True, index=frame.index)
    for metric, (op, threshold) in rules.items():
        if metric not in [*METRICS, "debt_to_equity_yoy_change"] or op not in OPERATORS:
            raise ValueError(f"Unsupported filter: {metric} {op}")
        values = frame[metric]
        if metric == "interest_coverage":
            values = values.mask(frame.icr_label.eq("Debt Free"), np.inf)
        if metric == "debt_to_equity" and op in ("lt", "le"):
            keep &= frame.broad_sector.ne("Financials")
        keep &= OPERATORS[op](values, threshold)
    return frame.loc[keep].sort_values(
        ["composite_quality_score", "company_id"], ascending=[False, True]
    )
