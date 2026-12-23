"""Peer comparisons use the same ranking method as the dashboard."""

from fastapi import APIRouter, HTTPException

from src.analytics.peer import CORE, ranked
from src.api.data import peer_memberships, records, ticker_id, universe

router = APIRouter(tags=["Peers"])
AXES = [*CORE[:7], "composite_quality_score"]


def group_members(group):
    """Select latest peer observations for a validated group."""
    members = peer_memberships().loc[
        lambda frame: frame.peer_group_name.str.casefold().eq(group.strip().casefold())
    ]
    if members.empty:
        raise HTTPException(404, f"Peer group {group} not found")
    return universe().merge(members, on="company_id")


@router.get("/peers/{group_name}")
def peers(group_name: str):
    """Return ten metric values and percentiles for every peer group member."""
    result = ranked(group_members(group_name), CORE, by_period=False)
    columns = [
        "company_id",
        "company_name",
        "year",
        "is_benchmark",
        *CORE,
        *(m + "_rank" for m in CORE),
    ]
    return records(result[columns])


@router.get("/companies/{ticker}/peers/compare")
def peer_comparison(ticker: str):
    """Return company, peer average and benchmark radar values."""
    ticker = ticker_id(ticker)
    membership = peer_memberships().loc[lambda frame: frame.company_id.eq(ticker)]
    if membership.empty:
        return {"company_id": ticker, "message": "No peer group assigned", "groups": []}
    groups = []
    for group in membership.peer_group_name:
        current = ranked(group_members(group), AXES, by_period=False).set_index(
            "company_id"
        )
        cols = [axis + "_rank" for axis in AXES]
        company = records(current.loc[[ticker], cols])[0]
        average = records(current[cols].mean().to_frame().T)[0]
        benchmark = records(current.loc[current.is_benchmark.eq(1), cols].reset_index())
        groups.append(
            {
                "group": group,
                "axes": AXES,
                "company": company,
                "peer_average": average,
                "benchmark": benchmark,
            }
        )
    return {"company_id": ticker, "groups": groups}
