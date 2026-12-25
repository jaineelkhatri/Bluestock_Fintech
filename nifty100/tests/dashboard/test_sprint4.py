import csv
from io import StringIO
from time import perf_counter

import pandas as pd
import pytest
from openpyxl import load_workbook
from streamlit.testing.v1 import AppTest

from src.analytics.valuation import COLUMNS, ROOT, build_valuation
from src.dashboard.utils.db import get_companies, get_universe
from src.screener.engine import presets, screen

DASHBOARD = ROOT / "src/dashboard"


def run_page(name):
    app = AppTest.from_file(str(DASHBOARD / "pages" / name), default_timeout=15).run()
    assert not app.exception
    return app


def test_dashboard_app():
    app = AppTest.from_file(str(DASHBOARD / "app.py")).run()
    assert not app.exception
    assert len(app.metric) == 6


@pytest.mark.parametrize(
    "name", ["01_home.py", "04_peers.py", "06_sectors.py", "07_capital.py"]
)
def test_overview_pages(name):
    run_page(name)


@pytest.mark.parametrize("name", ["02_profile.py", "05_trends.py", "08_reports.py"])
def test_every_ticker(name):
    app = run_page(name)
    tickers = get_companies().company_id
    for ticker in tickers:
        start = perf_counter()
        app.selectbox[0].select(ticker).run()
        elapsed = perf_counter() - start
        assert not app.exception, ticker
        if name == "02_profile.py" and ticker in {
            "TCS",
            "HDFCBANK",
            "ITC",
            "RELIANCE",
            "SUNPHARMA",
        }:
            print(f"Profile {ticker}: {elapsed:.3f}s")
            assert elapsed < 3
    app.text_input[0].input("unknown company 123").run()
    assert not app.exception
    assert "Ticker not found" in app.info[0].value


def test_screener_presets_limits_and_export(monkeypatch):
    import streamlit as st

    exported = {}
    download = st.download_button

    def capture(*args, **kwargs):
        exported["csv"] = kwargs["data"]
        return download(*args, **kwargs)

    monkeypatch.setattr(st, "download_button", capture)
    app = run_page("03_screener.py")
    for name in presets():
        next(button for button in app.button if button.label == name).click().run()
        assert not app.exception
        rows = list(csv.DictReader(StringIO(exported["csv"].decode("utf-8-sig"))))
        assert [row["company_id"] for row in rows] == screen(
            get_universe(), name
        ).company_id.tolist()
        assert list(rows[0]) == list(app.dataframe[0].value.columns)
    next(
        button for button in app.button if button.label == "Clear filters"
    ).click().run()
    for check in app.sidebar.checkbox:
        check.check()
    app.run()
    for limit in ("min", "max"):
        for slider in app.sidebar.slider:
            slider.set_value(getattr(slider, limit))
        app.run()
        assert not app.exception
        assert "Quality score" in exported["csv"].decode("utf-8-sig").splitlines()[0]


def test_valuation_outputs():
    expected, year = build_valuation()
    book = load_workbook(
        ROOT / "output/valuation_summary.xlsx", read_only=True, data_only=True
    )
    rows = list(book.active.values)[3:]
    assert list(rows[0]) == COLUMNS
    assert len(rows) == 93
    actual = pd.DataFrame(rows[1:], columns=COLUMNS)
    pd.testing.assert_frame_equal(
        actual, expected[COLUMNS].reset_index(drop=True), check_dtype=False
    )
    book.close()
    flags = pd.read_csv(ROOT / "output/valuation_flags.csv")
    assert (
        flags.company_id.tolist()
        == expected.loc[
            expected.flag.isin(["Caution", "Discount"]), "company_id"
        ].tolist()
    )
    assert flags.year.eq(year).all()
    assert (
        (flags.FCF_yield_pct - 100 * flags.free_cash_flow_cr / flags.market_cap_crore)
        .dropna()
        .abs()
        .lt(1e-10)
        .all()
    )
