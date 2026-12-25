import pandas as pd
from openpyxl import load_workbook

from src.analytics.cashflow_intelligence import COLUMNS
from src.nlp.parser import PATTERN
from src.nlp.pros_cons_generator import compare
from src.reports.sector_report import trend
from src.screener.engine import ROOT, history, latest


def test_parser_and_confidence_boundaries():
    assert PATTERN.fullmatch("1 Year: -2%").groups() == ("1", "-2")
    assert PATTERN.fullmatch("5 Years   14%").groups() == ("5", "14")
    assert not PATTERN.fullmatch("TTM: 43%")
    assert compare(20, 20, 1) == 0
    assert 60 < compare(25, 20, 1) <= 100
    assert compare(float("nan"), 20, 1) == 0


def test_trend_direction_and_tolerance():
    assert trend(102, 100, 1) == "Flat"
    assert trend(103, 100, 1) == "Improved"
    assert trend(0.9, 1, -1) == "Improved"
    assert trend(-10, -8, 1) == "Declined"
    assert trend(float("nan"), 5, 1) == "N/A"


def test_sprint5_export_coverage():
    out = ROOT / "output"
    universe = latest(history())
    signals = pd.read_csv(out / "pros_cons_generated.csv")
    coverage = pd.read_csv(out / "pros_cons_coverage.csv")
    assert set(coverage.company_id) == set(universe.company_id)
    assert signals.confidence_pct.between(61, 100).all()
    assert not signals.duplicated(["company_id", "rule_id"]).any()
    parsed = pd.read_csv(out / "analysis_parsed.csv")
    assert parsed.period_years.gt(0).all()
    assert parsed.value_pct.lt(0).any()
    book = load_workbook(
        out / "cashflow_intelligence.xlsx", read_only=True, data_only=True
    )
    rows = list(book["Cash Flow Intelligence"].values)[3:]
    assert list(rows[0]) == COLUMNS
    assert len(rows) == 93 and {row[0] for row in rows[1:]} == set(universe.company_id)
    book.close()
    distress = pd.read_csv(out / "distress_alerts.csv")
    assert (
        distress.operating_activity.lt(0).all()
        and distress.financing_activity.gt(0).all()
    )
    distribution = pd.read_csv(out / "pattern_distribution.csv")
    assert distribution.company_count.sum() == 92
    assert (
        distribution.set_index("pattern").loc[
            "Insufficient cash-flow data", "company_count"
        ]
        < 5
    )
    skips = set(pd.read_csv(out / "skipped_tearsheets.csv").company_id)
    files = list((ROOT / "reports/tearsheets").glob("*_tearsheet.pdf"))
    assert {file.stem.removesuffix("_tearsheet") for file in files} == set(
        universe.company_id
    ) - skips
    assert all(file.stat().st_size >= 30_000 for file in files)
    assert (
        len(list((ROOT / "reports/sector").glob("*_report.pdf")))
        == universe.broad_sector.nunique()
    )
