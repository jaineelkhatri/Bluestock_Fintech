"""Normalise financial periods and source company identifiers."""

import re
from datetime import date

MONTHS = {
    name: f"{number:02d}"
    for number, name in enumerate(
        [
            "january",
            "february",
            "march",
            "april",
            "may",
            "june",
            "july",
            "august",
            "september",
            "october",
            "november",
            "december",
        ],
        start=1,
    )
}
MONTHS.update({name[:3]: number for name, number in list(MONTHS.items())})


def normalize_year(value: object) -> str:
    """Return YYYY-MM for a dated financial period or raise ValueError."""
    if isinstance(value, date):
        return value.strftime("%Y-%m")
    label = str(value).strip().lower()
    iso = re.fullmatch(r"([0-9]{4})-(0[1-9]|1[0-2])", label)
    if iso and int(iso[1]):
        return label

    year_only = re.fullmatch(r"(?:fy\s*)?([0-9]{4}|[0-9]{2})", label)
    named_month = re.fullmatch(r"([a-z]+)[\s-]+([0-9]{4}|[0-9]{2})", label)
    if year_only:
        year, month = year_only[1], "03"
    elif named_month and named_month[1] in MONTHS:
        year, month = named_month[2], MONTHS[named_month[1]]
    else:
        raise ValueError(f"Unsupported financial period: {value!r}")

    if len(year) == 2:
        year = f"20{year}"
    if not int(year):
        raise ValueError(f"Invalid year: {value!r}")
    return f"{year}-{month}"


def normalize_ticker(value: object) -> str:
    """Trim and uppercase a ticker while preserving NSE punctuation."""
    ticker = value.strip().upper() if isinstance(value, str) else ""
    if not re.fullmatch(r"[A-Z0-9&-]{2,12}", ticker):
        raise ValueError(f"Invalid ticker: {value!r}")
    return ticker
