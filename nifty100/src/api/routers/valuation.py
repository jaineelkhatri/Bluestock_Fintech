"""Historical simulated market-cap and valuation data."""

from fastapi import APIRouter

from src.api.data import markets, records, ticker_id

router = APIRouter(tags=["Valuation"])


@router.get("/market-cap/{ticker}")
def market_cap(ticker: str):
    """Return reference valuation and dividend yield from 2019 through 2024."""
    ticker = ticker_id(ticker)
    data = markets().loc[
        lambda frame: frame.company_id.eq(ticker) & frame.year.between(2019, 2024)
    ]
    return records(data.assign(simulated=True).drop(columns="id"))
