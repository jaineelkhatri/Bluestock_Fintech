"""Portfolio-wide summary statistics."""

from functools import lru_cache

from fastapi import APIRouter

from src.analytics.clustering import portfolio_stats
from src.api.data import records, universe

router = APIRouter(tags=["Portfolio"])


@router.get("/portfolio/stats")
@lru_cache(maxsize=1)
def stats():
    """Return percentiles and summary statistics for ten portfolio metrics."""
    return records(portfolio_stats(universe()))
