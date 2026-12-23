import sqlite3

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from src.analytics.peer import CORE, group_for, membership, ranked
from src.etl.validator import SourceRow, Validator
from src.screener.engine import ROOT, latest, presets, screen


@pytest.mark.parametrize("number", range(1, 15))
def test_dq_rule(number):
    v = Validator()
    annual = {"id": 1, "company_id": "TCS", "year": "Mar 2024"}
    if number == 1:
        master = SourceRow(2, {"id": "TCS", "company_name": "TCS", "face_value": 1})
        with pytest.raises(ValueError, match="Duplicate"):
            v.validate("companies", [master, master], set(), set())
    elif number in (2, 3, 7, 8):
        override = {
            2: {"id": 2},
            3: {"company_id": "UNKNOWN"},
            7: {"year": "bad"},
            8: {"company_id": ""},
        }[number]
        v.validate(
            "financial_ratios",
            [SourceRow(2, annual), SourceRow(3, annual | override)],
            {"TCS"},
            set(),
        )
    else:
        if number in (4, 10):
            table, values = "balancesheet", {
                "total_assets": 100,
                "total_liabilities": 90,
                "fixed_assets": -1,
            }
        elif number == 9:
            table, values = "cashflow", {
                "operating_activity": 100,
                "financing_activity": 0,
                "investing_activity": 0,
                "net_cash_flow": 1,
            }
        elif number == 13:
            table, values = "documents", {"Annual_Report": "bad"}
        else:
            table, values = "profitandloss", {
                "sales": -1,
                "operating_profit": 2,
                "opm_percentage": 10,
                "tax_percentage": 99,
                "dividend_payout": 201,
                "eps": -1,
                "net_profit": 20,
            }
        record = annual | values
        v.check_values(table, SourceRow(2, record), record, set())
    assert f"DQ-{number:02}" in [f.rule_id for f in v.findings]


def test_screen_edge_cases():
    frame = pd.DataFrame(
        {
            "company_id": ["A", "B", "C"],
            "broad_sector": ["Industrial", "Financials", "Industrial"],
            "composite_quality_score": [30, 90, 50],
            "debt_to_equity": [0, 0.5, 1],
            "interest_coverage": [np.nan, 5, 2],
            "icr_label": ["Debt Free", "", ""],
        }
    )
    assert screen(frame, {"debt_to_equity": ["lt", 1]}).company_id.tolist() == ["A"]
    assert screen(frame, {"interest_coverage": ["gt", 999]}).company_id.tolist() == [
        "A"
    ]


def test_peer_ties_missing_and_periods():
    frame = pd.DataFrame(
        {
            "peer_group_name": ["G"] * 5,
            "year": ["2024"] * 4 + ["2023"],
            "debt_to_equity": [0, 0, 2, np.nan, 5],
        }
    )
    data = ranked(frame, ["debt_to_equity"])
    np.testing.assert_allclose(
        data.debt_to_equity_rank, [1, 1, 0, np.nan, 1], equal_nan=True
    )
    assert group_for("UNKNOWN", membership()) == "No peer group assigned"


def test_reports_and_database():
    universe = latest()
    assert len(universe) == 92
    assert universe.composite_quality_score.dropna().between(0, 100).all()
    book = load_workbook(
        ROOT / "output/screener_output.xlsx", read_only=True, data_only=True
    )
    assert book.sheetnames == list(presets())
    for name in book.sheetnames:
        actual = [row[0] for row in list(book[name].values)[4:]]
        assert actual == screen(universe, name).company_id.tolist()
    top = screen(universe, "Quality Compounder").head(5)
    assert (
        len(top) == 5
        and top.return_on_equity_pct.gt(15).all()
        and top.debt_to_equity.lt(1).all()
    )
    assert top.revenue_cagr_5yr.gt(10).all() and top.free_cash_flow_cr.gt(0).all()
    book.close()
    groups = membership()
    book = load_workbook(
        ROOT / "output/peer_comparison.xlsx", read_only=True, data_only=True
    )
    assert (
        set(book.sheetnames) == set(groups.peer_group_name)
        and len(book.sheetnames) == 11
    )
    for name in ["IT Services", "FMCG"]:
        values = list(book[name].values)
        cols = values[3]
        data = pd.DataFrame(values[4:-1], columns=cols)
        assert values[-1][0] == "Group median"
        r = data["return on equity pct"]
        expected = (r.rank(method="min") - 1) / (r.count() - 1)
        np.testing.assert_allclose(expected, data["return on equity pct rank"])
    book.close()
    with sqlite3.connect(
        (ROOT / "data/nifty100_sprint3.db").as_uri() + "?mode=ro", uri=True
    ) as db:
        assert db.execute("pragma foreign_key_check").fetchall() == []
        assert db.execute(
            "select count(distinct peer_group_name),count(distinct metric) from peer_percentiles"
        ).fetchone() == (11, len(CORE))
    for ticker in universe.company_id:
        assert (ROOT / "reports/radar_charts" / f"{ticker}_radar.png").read_bytes()[
            :8
        ] == b"\x89PNG\r\n\x1a\n"
