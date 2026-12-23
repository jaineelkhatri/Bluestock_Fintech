"""Historical annual-report links and recorded URL checks."""

from fastapi import APIRouter

from src.api.data import document_statuses, query, records, ticker_id
from src.etl.validator import is_report_url

router = APIRouter(tags=["Documents"])


@router.get("/companies/{ticker}/documents")
def documents(ticker: str):
    """Return links, recorded HTTP statuses and boolean verification flags."""
    ticker = ticker_id(ticker)
    data = query(
        "SELECT Year AS year, Annual_Report AS url FROM documents WHERE company_id=? ORDER BY Year DESC",
        ticker,
    )
    data["http_status"] = data.url.str.strip().map(document_statuses())
    data["is_url_valid"] = data.url.map(is_report_url) & data.http_status.eq(200)
    return records(data)
