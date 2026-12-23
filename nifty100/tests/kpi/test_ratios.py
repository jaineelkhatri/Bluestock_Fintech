import pytest

from src.analytics.cagr import calculate_cagr, period_growth, previous_period
from src.analytics.cashflow_kpis import assess_fcf, capital_allocation, quality_score
from src.analytics.ratios import (
    add_quality_scores,
    calculate,
    capex_band,
    divide,
    leverage_flags,
    period_metrics,
    screener_preview,
)


@pytest.mark.parametrize(
    ("start", "end", "value", "reason"),
    [
        (100, 133.1, 10, None),
        (100, 0, -100, None),
        (100, -1, None, "DECLINE_TO_LOSS"),
        (-10, 1, None, "TURNAROUND"),
        (-10, -1, None, "BOTH_NEGATIVE"),
        (-10, 0, None, "STOPPED_LOSS"),
        (0, 1, None, "ZERO_BASE"),
        (None, 1, None, "INSUFFICIENT"),
    ],
)
def test_cagr(start, end, value, reason):
    result, flag = calculate_cagr(start, end, 3)
    assert result == (pytest.approx(value) if value is not None else None)
    assert flag == reason


def test_cagr_uses_same_fiscal_close_month():
    values = {"2021-03": 1, "2021-12": 100, "2024-12": 133.1}
    assert previous_period("2024-12", 3) == "2021-12"
    assert period_growth(values, "2024-12", 3)[0] == pytest.approx(10)
    assert period_growth(values, "2024-12", 5) == (None, "INSUFFICIENT")


@pytest.mark.parametrize(
    ("pattern", "values", "beginning"),
    [
        ("+++", (1, 1, 1), "Cash Accumulator"),
        ("++-", (1, 1, -1), "Liquidating Assets"),
        ("+-+", (1, -1, 1), "Mixed"),
        ("+--", (1, -1, -1), "Reinvestor"),
        ("-++", (-1, 1, 1), "Distress"),
        ("-+-", (-1, 1, -1), "Asset Sales"),
        ("--+", (-1, -1, 1), "Growth Funded by Debt"),
        ("---", (-1, -1, -1), "Pre-Revenue"),
        ("+0-", (1, 0, -1), "Zero component"),
    ],
)
def test_capital_allocation(pattern, values, beginning):
    signs, label = capital_allocation(*values, 1)
    assert signs == pattern
    assert label.startswith(beginning)


def test_allocation_proxy_and_missing_inputs():
    assert capital_allocation(10, -4, -3, 2)[1] == "Shareholder Returns (proxy)"
    assert capital_allocation(None, -4, -3, 2)[0] is None


@pytest.mark.parametrize(
    ("value", "label"),
    [
        (1.2, "High Quality"),
        (0.4, "Accrual Risk"),
        (0.9, "Moderate"),
    ],
)
def test_five_year_cfo_quality(value, label):
    history = {f"{year}-03": value for year in range(2020, 2025)}
    score, result = quality_score(history, "2024-03")
    assert score == pytest.approx(value)
    assert result == label
    del history["2022-03"]
    assert quality_score(history, "2024-03") == (None, "Insufficient comparable years")


def test_fcf_concern_requires_contiguous_years():
    history = {"2022-03": -2, "2023-03": -2, "2024-03": -1}
    assert assess_fcf(history, "2024-03") == "FCF Concern"
    del history["2023-03"]
    assert assess_fcf(history, "2024-03") == "Insufficient comparable years"


@pytest.fixture
def inputs():
    return {
        "sales": 200,
        "net_profit": 20,
        "operating_profit": 60,
        "equity_capital": 20,
        "reserves": 60,
        "borrowings": 20,
        "total_assets": 250,
        "fixed_assets": 100,
        "depreciation": 10,
        "operating_activity": 30,
        "investing_activity": -10,
        "financing_activity": -10,
        "investments": 5,
        "other_asset": 30,
        "other_liabilities": 20,
        "other_income": 4,
        "interest": 4,
        "eps": 10,
        "face_value": 10,
        "dividend_payout": 24,
        "profit_before_tax": 30,
        "tax_percentage": 20,
        "expenses": 140,
        "net_cash_flow": 10,
    }


@pytest.mark.parametrize(
    ("metric", "expected"),
    [
        ("net_profit_margin_pct", 10),
        ("operating_profit_margin_pct", 30),
        ("return_on_equity_pct", 25),
        ("return_on_capital_employed_pct", 50),
        ("return_on_assets_pct", 8),
        ("debt_to_equity", 0.25),
        ("interest_coverage", 16),
        ("asset_turnover", 0.8),
        ("free_cash_flow_cr", 20),
        ("capex_intensity_pct", 5),
        ("fcf_conversion_pct", 100 / 3),
        ("book_value_per_share", 40),
    ],
)
def test_metric_formulas(inputs, metric, expected):
    assert period_metrics(inputs, {})[metric] == pytest.approx(expected)


def test_zero_and_negative_denominators(inputs):
    inputs.update(sales=0, reserves=-100, interest=0, total_assets=0)
    ratios = period_metrics(inputs, {})
    assert ratios["debt_to_equity"] is None
    assert ratios["return_on_equity_pct"] is None
    assert ratios["net_profit_margin_pct"] is None
    assert ratios["interest_coverage"] is None
    assert ratios["asset_turnover"] is None
    assert divide(None, 1) is None


def test_market_cap_values_are_optional_and_separate(inputs):
    assert period_metrics(inputs, {})["pe_simulated"] is None
    metrics = period_metrics(
        inputs, {"market_cap_crore": 500, "enterprise_value_crore": 600}
    )
    assert metrics["pe_simulated"] == 25
    assert metrics["ev_ebitda_simulated"] == 10


@pytest.mark.parametrize(
    ("debt", "icr", "sector", "flags"),
    [
        (6, 1.4, "Industrials", (1, 1)),
        (6, 1.5, "Financials", (0, 0)),
        (5, None, "Industrials", (0, None)),
        (None, None, "Industrials", (None, None)),
    ],
)
def test_risk_flags(debt, icr, sector, flags):
    assert leverage_flags(debt, icr, sector) == flags


@pytest.mark.parametrize(
    ("intensity", "label"),
    [
        (2.9, "Asset Light"),
        (3, "Moderate"),
        (8, "Moderate"),
        (8.1, "Capital Intensive"),
        (None, None),
    ],
)
def test_capex_bands(intensity, label):
    assert capex_band(intensity) == label


def test_debt_free_opm_gap_and_growth_flags(inputs):
    inputs.update(
        company_id="TEST",
        year="2024-03",
        borrowings=0,
        interest=0,
        opm_percentage=25,
        broad_sector="Industrials",
        sub_sector="Industrial Products",
        snapshot_roe=1,
        snapshot_roce=1,
        pl_id=1,
        bs_id=2,
        cf_id=3,
    )
    ratios, events, _, _ = calculate([inputs], {})
    assert ratios[0]["debt_to_equity"] == 0
    assert ratios[0]["interest_coverage"] is None
    assert ratios[0]["icr_label"] == "Debt Free"
    assert ratios[0]["revenue_cagr_5yr_flag"] == "INSUFFICIENT"
    assert any(event["category"] == "formula discrepancy" for event in events)
    assert any(event["category"] == "version difference" for event in events)
    assert all(event["explanation"] for event in events)


def test_composite_weights_and_inverse_leverage():
    rows = [
        {
            "year": "2024-03",
            "return_on_equity_pct": 10,
            "free_cash_flow_cr": 50,
            "return_on_capital_employed_pct": 10,
            "debt_to_equity": 0.2,
        },
        {
            "year": "2024-03",
            "return_on_equity_pct": 20,
            "free_cash_flow_cr": 100,
            "return_on_capital_employed_pct": 20,
            "debt_to_equity": 1,
        },
        {
            "year": "2024-03",
            "return_on_equity_pct": None,
            "free_cash_flow_cr": 50,
            "return_on_capital_employed_pct": 10,
            "debt_to_equity": 0.2,
        },
    ]
    add_quality_scores(rows)
    assert [row["composite_quality_score"] for row in rows] == pytest.approx(
        [20, 80, None]
    )


def test_screener_does_not_reuse_historical_pass_over_newer_failure():
    rows = [
        {
            "company_id": "A",
            "year": "2023-03",
            "return_on_equity_pct": 20,
            "debt_to_equity": 0.5,
        },
        {
            "company_id": "A",
            "year": "2024-03",
            "return_on_equity_pct": 10,
            "debt_to_equity": 0.5,
        },
        {
            "company_id": "B",
            "year": "2024-03",
            "return_on_equity_pct": 20,
            "debt_to_equity": 0.5,
        },
    ]
    assert [row["company_id"] for row in screener_preview(rows)] == ["B"]
