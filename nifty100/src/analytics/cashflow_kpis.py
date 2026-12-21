"""Compute cash-flow metrics and source-compatible allocation patterns."""

from collections.abc import Mapping
from statistics import mean

from src.analytics.cagr import previous_period

PATTERNS = {
    "+++": "Cash Accumulator",
    "++-": "Liquidating Assets",
    "+-+": "Mixed",
    "+--": "Reinvestor",
    "-++": "Distress Signal",
    "-+-": "Asset Sales to Fund Outflows",
    "--+": "Growth Funded by Debt",
    "---": "Pre-Revenue",
}


def capital_allocation(
    cfo: float | None, cfi: float | None, cff: float | None, cfo_pat: float | None
) -> tuple[str | None, str]:
    """Classify a cash-flow sign combination and apply the shareholder-return proxy."""
    if None in (cfo, cfi, cff):
        return None, "Insufficient cash-flow data"
    pattern = "".join(
        "+" if item > 0 else "-" if item < 0 else "0" for item in (cfo, cfi, cff)
    )
    if pattern == "+--" and cfo_pat is not None and cfo_pat > 1:
        return pattern, "Shareholder Returns (proxy)"
    return pattern, PATTERNS.get(pattern, "Zero component")


def quality_score(
    history: Mapping[str, float | None], period: str
) -> tuple[float | None, str]:
    """Use five same-month CFO/PAT observations with nonzero PAT."""
    observations = [history.get(previous_period(period, age)) for age in range(5)]
    if any(value is None for value in observations):
        return None, "Insufficient comparable years"
    score = mean(value for value in observations if value is not None)
    if score > 1:
        return score, "High Quality"
    if score < 0.5:
        return score, "Accrual Risk"
    return score, "Moderate"


def assess_fcf(history: Mapping[str, float | None], period: str) -> str:
    """Flag three consecutive comparable periods of negative free cash flow."""
    observations = [history.get(previous_period(period, age)) for age in range(3)]
    if any(value is None for value in observations):
        return "Insufficient comparable years"
    return "FCF Concern" if all(value < 0 for value in observations) else "No concern"
