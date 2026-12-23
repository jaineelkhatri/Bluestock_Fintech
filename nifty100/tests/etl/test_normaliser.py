from datetime import date, datetime

import pytest

from src.etl.normaliser import normalize_ticker, normalize_year


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Mar-13", "2013-03"),
        ("Mar 23", "2023-03"),
        ("March-2023", "2023-03"),
        ("Dec 2012", "2012-12"),
        ("dec-22", "2022-12"),
        (" Jun 24 ", "2024-06"),
        ("Sep 2023", "2023-09"),
        ("FY23", "2023-03"),
        ("fy 2023", "2023-03"),
        (2024, "2024-03"),
        ("2023-03", "2023-03"),
        ("2024-12", "2024-12"),
        (date(2024, 9, 30), "2024-09"),
        (datetime(2024, 6, 30), "2024-06"),
    ],
)
def test_normalize_year(raw, expected):
    assert normalize_year(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "TTM",
        "2024.5",
        "Mar 2016 9m",
        "Mar 2023 15",
        "2024-00",
        "2024-13",
        None,
        "0000-03",
        True,
        "Abc 2024",
    ],
)
def test_unsupported_period_is_reported(raw):
    with pytest.raises(ValueError):
        normalize_year(raw)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  tcs  ", "TCS"),
        ("ABB", "ABB"),
        ("baJAJ-auto", "BAJAJ-AUTO"),
        (" m&m ", "M&M"),
        ("5paisa", "5PAISA"),
        ("NIFTY100", "NIFTY100"),
        ("ab", "AB"),
        ("abcde1234567", "ABCDE1234567"),
        ("\tINFY\n", "INFY"),
    ],
)
def test_normalize_ticker(raw, expected):
    assert normalize_ticker(raw) == expected


@pytest.mark.parametrize(
    "raw", ["", "A", None, 123, "AB C", "ABC.DEF", "ABCDE12345678"]
)
def test_invalid_ticker_is_reported(raw):
    with pytest.raises(ValueError):
        normalize_ticker(raw)
