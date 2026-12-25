"""Focused validator cases for the fourteen Sprint 6 rules."""

import pytest

from src.etl.validator import SourceRow, Validator


@pytest.mark.parametrize(
    ("number", "severity"),
    [
        (1, "CRITICAL"),
        (2, "CRITICAL"),
        (3, "CRITICAL"),
        (4, "WARNING"),
        (5, "WARNING"),
        (6, "WARNING"),
        (7, "CRITICAL"),
        (8, "CRITICAL"),
        (9, "WARNING"),
        (10, "WARNING"),
        (11, "WARNING"),
        (12, "WARNING"),
        (13, "WARNING"),
        (14, "WARNING"),
    ],
)
def test_rule_severity(number, severity):
    """Exercise one expected rule and verify its severity."""
    validator = Validator()
    base = {"id": 1, "company_id": "TCS", "year": "Mar 2024"}
    if number == 1:
        company = SourceRow(2, {"id": "TCS", "company_name": "TCS", "face_value": 1})
        with pytest.raises(ValueError, match="Duplicate"):
            validator.validate("companies", [company, company], set(), set())
    elif number in (2, 3, 7, 8):
        change = {
            2: {"id": 2},
            3: {"company_id": "UNKNOWN"},
            7: {"year": "bad"},
            8: {"company_id": ""},
        }[number]
        validator.validate(
            "financial_ratios",
            [SourceRow(2, base), SourceRow(3, base | change)],
            {"TCS"},
            set(),
        )
    else:
        pl = {
            "sales": 100,
            "operating_profit": 20,
            "opm_percentage": 20,
            "tax_percentage": 25,
            "dividend_payout": 30,
            "eps": 5,
            "net_profit": 15,
        }
        cases = {
            4: (
                "balancesheet",
                {"total_assets": 100, "total_liabilities": 90, "fixed_assets": 1},
            ),
            5: ("profitandloss", pl | {"opm_percentage": 35}),
            6: ("profitandloss", pl | {"sales": 0}),
            9: (
                "cashflow",
                {
                    "operating_activity": 100,
                    "investing_activity": 0,
                    "financing_activity": 0,
                    "net_cash_flow": 1,
                },
            ),
            10: (
                "balancesheet",
                {"total_assets": 100, "total_liabilities": 100, "fixed_assets": -1},
            ),
            11: ("profitandloss", pl | {"tax_percentage": 70}),
            12: ("profitandloss", pl | {"dividend_payout": 201}),
            13: ("documents", {"Annual_Report": "invalid"}),
            14: ("profitandloss", pl | {"eps": -1}),
        }
        table, values = cases[number]
        values = base | values
        validator.check_values(table, SourceRow(2, values), values, set())
    findings = [
        (finding.rule_id, finding.severity)
        for finding in validator.findings
        if finding.rule_id != "DQ-15"
    ]
    assert findings == [(f"DQ-{number:02}", severity)]
