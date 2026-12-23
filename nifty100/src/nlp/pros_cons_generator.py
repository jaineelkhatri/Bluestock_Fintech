"""Rule-based pros and cons using observed financial history."""

import math

import pandas as pd

from src.analytics.cagr import previous_period

COLUMNS = ["company_id", "type", "rule_id", "text", "confidence_pct"]


def compare(value, threshold, direction):
    """Score a value by how far it passes a directional threshold."""
    if pd.isna(value):
        return 0
    margin = (value - threshold) * direction
    if margin <= 0:
        return 0
    return 61 + round(37 * (1 - math.exp(-margin / max(abs(threshold), 1))))


def generate(company, balances):
    """Evaluate the financial signal rules for one company."""
    observations = company.set_index("year").sort_index()
    latest = observations.loc[observations.has_pl.eq(1)]
    if latest.empty:
        return []
    year, current = latest.index[-1], latest.iloc[-1]
    rows = []

    def add(kind, number, confidence, text):
        if confidence > 60:
            rows.append(
                (
                    current.company_id,
                    kind,
                    f"{kind.upper()}-{number:02d}",
                    text,
                    confidence,
                )
            )

    def lookback(metric, periods):
        return observations[metric].reindex(
            [previous_period(year, age) for age in range(periods - 1, -1, -1)]
        )

    def run(metric, count, direction):
        values = lookback(metric, count + 1)
        changes = values.diff().iloc[1:] * direction
        return 68 + min(18, 4 * count) if changes.gt(0).all() else 0

    def threshold(kind, number, key, limit, direction, text):
        add(kind, number, compare(current[key], limit, direction), text)

    roe = lookback("return_on_equity_pct", 3)
    fcf = lookback("free_cash_flow_cr", 5)
    add(
        "pro",
        1,
        compare(roe.min(skipna=False), 20, 1),
        "ROE stayed above 20% for the last three comparable years.",
    )
    add(
        "pro",
        2,
        91 if fcf.gt(0).all() else 0,
        "Free cash flow was positive for five consecutive years.",
    )
    add(
        "pro",
        3,
        95 if current.debt_to_equity == 0 else 0,
        "The latest balance sheet reported zero debt-to-equity.",
    )
    threshold(
        "pro", 4, "revenue_cagr_5yr", 15, 1, "Five-year revenue CAGR exceeded 15%."
    )
    threshold(
        "pro",
        5,
        "operating_profit_margin_pct",
        25,
        1,
        "The latest operating profit margin exceeded 25%.",
    )
    threshold(
        "pro", 6, "pat_cagr_5yr", 20, 1, "Five-year net profit CAGR exceeded 20%."
    )
    add(
        "pro",
        7,
        (
            95
            if current.icr_label == "Debt Free"
            else compare(current.interest_coverage, 10, 1)
        ),
        "Interest coverage exceeded 10x or the company was classified as debt free.",
    )
    if current.free_cash_flow_cr > 0:
        threshold(
            "pro",
            8,
            "dividend_yield_simulated_pct",
            2,
            1,
            "Reference dividend yield exceeded 2% alongside positive free cash flow.",
        )
    threshold("pro", 9, "eps_cagr_5yr", 15, 1, "Five-year EPS CAGR exceeded 15%.")
    add(
        "pro",
        10,
        run("return_on_equity_pct", 3, 1),
        "ROE increased in three consecutive year-on-year comparisons.",
    )
    add(
        "pro",
        11,
        compare(current.pat_cagr_5yr - current.revenue_cagr_5yr, 0, 1),
        (
            "Five-year profit CAGR exceeded positive revenue CAGR."
            if current.revenue_cagr_5yr > 0
            else "Five-year profit CAGR exceeded revenue CAGR."
        ),
    )
    balance = balances.set_index("year").reindex([previous_period(year, 1), year])
    if (
        balance.total_assets.diff().iloc[-1] > 0
        and balance.borrowings.diff().iloc[-1] < 0
    ):
        add("pro", 12, 81, "Total assets rose while borrowings fell year over year.")

    if current.broad_sector != "Financials" and pd.notna(current.broad_sector):
        threshold(
            "con",
            1,
            "debt_to_equity",
            2,
            1,
            f"Debt-to-equity of {current.debt_to_equity:.2f} exceeded 2.0 for a non-financial company.",
        )
    add(
        "con",
        2,
        87 if lookback("free_cash_flow_cr", 3).lt(0).all() else 0,
        "Free cash flow was negative for three consecutive years.",
    )
    add(
        "con",
        3,
        run("operating_profit_margin_pct", 3, -1),
        "Operating margin fell in three consecutive year-on-year comparisons.",
    )
    threshold(
        "con",
        4,
        "net_profit",
        0,
        -1,
        "The company reported a net loss in the latest period.",
    )
    add(
        "con",
        5,
        run("sales", 2, -1),
        "Revenue fell in two consecutive year-on-year comparisons.",
    )
    if current.icr_label != "Debt Free":
        threshold(
            "con",
            6,
            "interest_coverage",
            1.5,
            -1,
            "Interest coverage below 1.5x indicates weak debt-servicing capacity.",
        )
    threshold(
        "con",
        7,
        "dividend_payout_ratio_pct",
        100,
        1,
        "Dividends exceeded reported earnings in the latest period.",
    )
    add(
        "con",
        8,
        run("debt_to_equity", 3, 1),
        "Debt-to-equity increased in three consecutive year-on-year comparisons.",
    )
    add(
        "con",
        9,
        run("earnings_per_share", 3, -1),
        "EPS fell in three consecutive year-on-year comparisons.",
    )
    threshold(
        "con",
        10,
        "return_on_capital_employed_pct",
        10,
        -1,
        "The latest ROCE was below 10%.",
    )
    threshold(
        "con",
        11,
        "net_debt_ebitda_proxy",
        3,
        1,
        "Estimated net debt exceeded three times EBITDA.",
    )
    threshold(
        "con", 12, "revenue_cagr_5yr", 5, -1, "Five-year revenue CAGR was below 5%."
    )
    return rows


def export_signals(ratios, balances, companies, output):
    """Write qualifying signals and their company-level coverage counts."""
    records = []
    for ticker in companies.company_id:
        records.extend(
            generate(
                ratios.loc[ratios.company_id.eq(ticker)],
                balances.loc[balances.company_id.eq(ticker)],
            )
        )
    signals = pd.DataFrame(records, columns=COLUMNS)
    signals = signals.sort_values(
        ["company_id", "type", "confidence_pct", "rule_id"],
        ascending=[True, True, False, True],
    )
    signals.to_csv(output / "pros_cons_generated.csv", index=False)
    coverage = pd.crosstab(signals.company_id, signals.type).reindex(
        index=companies.company_id, columns=["pro", "con"], fill_value=0
    )
    coverage.to_csv(output / "pros_cons_coverage.csv")
    return signals
