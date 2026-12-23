"""Health check and data inventory."""

from contextlib import closing
from time import perf_counter

from fastapi import APIRouter, Request

from src.api.data import connect
from src.screener.engine import ROOT

router = APIRouter(tags=["Health"])


@router.get("/health")
def health(request: Request):
    """Report elapsed uptime and row counts for the ten original source tables."""
    with closing(connect(ROOT / "data/nifty100.db")) as db:
        tables = [
            row[0]
            for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        counts = {
            name: db.execute(
                'SELECT COUNT(*) FROM "' + name.replace('"', '""') + '"'
            ).fetchone()[0]
            for name in tables
        }
    return {
        "status": "ok",
        "db_row_counts": counts,
        "uptime_seconds": round(perf_counter() - request.app.state.started_at, 3),
        "version": request.app.version,
    }
