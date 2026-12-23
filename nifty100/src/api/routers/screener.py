"""Search the latest universe with the Sprint 3 threshold engine."""

import json
import math

from fastapi import APIRouter, HTTPException

from src.api.data import records, resolve_sector, universe
from src.screener.engine import METRICS, OPERATORS, presets, screen

router = APIRouter(tags=["Screener"])
PARAMETERS = {
    "min_roe": ("return_on_equity_pct", "ge"),
    "max_de": ("debt_to_equity", "le"),
    "min_fcf": ("free_cash_flow_cr", "ge"),
    "min_rev_cagr_5yr": ("revenue_cagr_5yr", "ge"),
    "min_pat_cagr_5yr": ("pat_cagr_5yr", "ge"),
    "max_pe": ("pe_simulated", "le"),
    "min_cagr": ("revenue_cagr_5yr", "ge"),
}
VISIBLE = ["company_id", "company_name", "broad_sector", "year", *METRICS]


def parse_rules(raw):
    """Validate optional advanced rules used by the dashboard controls."""
    try:
        advanced = json.loads(raw)
        if not isinstance(advanced, dict):
            raise TypeError
        for metric, specification in advanced.items():
            if metric not in [*METRICS, "debt_to_equity_yoy_change"]:
                raise ValueError
            if not isinstance(specification, list) or len(specification) != 2:
                raise ValueError
            op, value = specification
            if (
                not isinstance(op, str)
                or op not in OPERATORS
                or type(value) not in (int, float)
                or not math.isfinite(value)
            ):
                raise ValueError
        return advanced
    except (TypeError, ValueError, OverflowError) as error:
        raise HTTPException(400, "Invalid screener rules") from error


@router.get("/screener")
def screener(
    min_roe: str | None = None,
    max_de: str | None = None,
    min_fcf: str | None = None,
    sector: str | None = None,
    min_rev_cagr_5yr: str | None = None,
    min_pat_cagr_5yr: str | None = None,
    max_pe: str | None = None,
    min_cagr: str | None = None,
    preset: str | None = None,
    rules: str | None = None,
):
    """Return all matching companies ordered by composite quality score."""
    args = locals().copy()
    named = presets() if preset else {}
    if preset and preset not in named:
        raise HTTPException(400, f"Unknown preset {preset}")
    filters = dict(named.get(preset, {}))
    if rules is not None:
        filters.update(parse_rules(rules))
    for parameter, (metric, op) in PARAMETERS.items():
        value = args[parameter]
        if value is None or (parameter == "min_cagr" and min_rev_cagr_5yr is not None):
            continue
        try:
            number = float(value)
            if not math.isfinite(number) or (
                parameter in {"max_pe", "max_de"} and number < 0
            ):
                raise ValueError
        except ValueError as error:
            raise HTTPException(400, f"Invalid value for {parameter}") from error
        filters[metric] = (op, number)
    data = universe()
    if sector:
        data = data.loc[data.broad_sector.eq(resolve_sector(sector))]
    return records(screen(data, filters)[VISIBLE])
