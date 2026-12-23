"""Sector-level KPI aggregates and members."""

from fastapi import APIRouter

from src.api.data import records, resolve_sector, universe
from src.api.routers.screener import VISIBLE

router = APIRouter(prefix="/sectors", tags=["Sectors"])


@router.get("")
def sectors():
    """List the broad sectors in the source with counts and median metrics."""
    data = (
        universe()
        .groupby("broad_sector")
        .agg(
            company_count=("company_id", "size"),
            median_roe=("return_on_equity_pct", "median"),
            median_pe=("pe_simulated", "median"),
            median_de=("debt_to_equity", "median"),
        )
    )
    return records(data.reset_index())


@router.get("/{sector}/companies")
def sector_companies(sector: str):
    """Return all member companies and their latest KPIs."""
    return records(
        universe().loc[
            lambda frame: frame.broad_sector.eq(resolve_sector(sector)), VISIBLE
        ]
    )
