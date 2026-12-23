"""Company listings, statements, ratios, and PDF downloads."""

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from src.api.data import (
    company_data,
    generated_signals,
    historical_ratios,
    query,
    records,
    resolve_sector,
    ticker_id,
    universe,
)
from src.screener.engine import ROOT

router = APIRouter(prefix="/companies", tags=["Companies"])
PERIOD = r"^\d{4}-(0[1-9]|1[0-2])$"
YEAR = r"^\d{4}(-(0[1-9]|1[0-2]))?$"


@router.get("")
def companies(
    sector: str | None = None,
    market_cap_category: str | None = None,
    search: str | None = None,
):
    """List companies with optional sector, market-cap category, and text filters."""
    data = company_data()
    if sector:
        data = data.loc[data.broad_sector.eq(resolve_sector(sector))]
    if market_cap_category:
        data = data.loc[
            data.market_cap_category.str.casefold().eq(
                market_cap_category.strip().casefold()
            )
        ]
    if search:
        names = data.id + " " + data.company_name
        data = data.loc[names.str.contains(search.strip(), case=False, regex=False)]
    columns = [
        "id",
        "company_name",
        "broad_sector",
        "sub_sector",
        "roe_pct",
        "roce_pct",
        "market_cap_category",
    ]
    return records(data[columns])


@router.get("/{ticker}")
def profile(ticker: str):
    """Return the company master, latest KPI data and generated observations."""
    ticker = ticker_id(ticker)
    row = records(company_data().loc[lambda frame: frame.id.eq(ticker)])[0]
    values = records(universe().loc[lambda frame: frame.company_id.eq(ticker)])
    signals = generated_signals().loc[lambda frame: frame.company_id.eq(ticker)]
    row["latest_kpis"] = values[0] if values else None
    row["pros"] = records(signals.loc[signals.type.eq("pro")])
    row["cons"] = records(signals.loc[signals.type.eq("con")])
    return row


def statements(ticker, table, start, end):
    """Return a typed statement history within the inclusive reporting window."""
    ticker = ticker_id(ticker)
    if start and end and start > end:
        raise HTTPException(400, "from_year must be no later than to_year")
    data = query(f"SELECT * FROM {table} WHERE company_id=? ORDER BY year", ticker)
    if start:
        data = data.loc[data.year.ge(start)]
    if end:
        data = data.loc[data.year.le(end)]
    return records(data)


@router.get("/{ticker}/pl")
def profit_and_loss(
    ticker: str,
    from_year: str | None = Query(None, pattern=PERIOD),
    to_year: str | None = Query(None, pattern=PERIOD),
):
    """Return profit and loss history."""
    return statements(ticker, "profitandloss", from_year, to_year)


@router.get("/{ticker}/bs")
def balance_sheet(
    ticker: str,
    from_year: str | None = Query(None, pattern=PERIOD),
    to_year: str | None = Query(None, pattern=PERIOD),
):
    """Return balance-sheet history."""
    return statements(ticker, "balancesheet", from_year, to_year)


@router.get("/{ticker}/cashflow")
def cash_flow(
    ticker: str,
    from_year: str | None = Query(None, pattern=PERIOD),
    to_year: str | None = Query(None, pattern=PERIOD),
):
    """Return cash-flow history."""
    return statements(ticker, "cashflow", from_year, to_year)


@router.get("/{ticker}/ratios")
def ratios(ticker: str, year: str | None = Query(None, pattern=YEAR)):
    """Return calculated ratios for all periods or the requested year."""
    ticker = ticker_id(ticker)
    data = historical_ratios().loc[lambda frame: frame.company_id.eq(ticker)]
    if year:
        data = data.loc[data.year.str.startswith(year)]
    return records(data.sort_values("year"))


@router.get(
    "/{ticker}/tearsheet",
    response_class=FileResponse,
    responses={200: {"content": {"application/pdf": {}}}},
)
def tearsheet(ticker: str):
    """Download the pre-generated PDF, when available for the ticker."""
    ticker = ticker_id(ticker)
    file = ROOT / "reports/tearsheets" / f"{ticker}_tearsheet.pdf"
    if not file.is_file():
        raise HTTPException(404, "No tearsheet is available for this ticker")
    return FileResponse(file, media_type="application/pdf", filename=file.name)
