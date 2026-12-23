"""Build the cash-flow intelligence snapshot and change reports."""

import json

import numpy as np
import pandas as pd

from src.analytics.cagr import previous_period
from src.analytics.cashflow_kpis import PATTERNS, quality_score

COLUMNS = [
    "company_id",
    "sector",
    "cfo_quality_score",
    "cfo_quality_label",
    "capex_intensity_pct",
    "capex_label",
    "fcf_cagr_5yr",
    "fcf_conversion_pct",
    "distress_flag",
    "deleveraging_flag",
    "capital_allocation_label",
]


def prior(records, names):
    """Align prior-year values with the same fiscal month in the following year."""
    previous = records[["company_id", "year", *names]].copy()
    previous["year"] = previous.year.map(lambda period: previous_period(period, -1))
    return previous.rename(columns={name: f"previous_{name}" for name in names})


def export_cashflow(
    ratios, cash, balances, patterns, companies, output, workbook_input
):
    """Build and export the company cash-flow snapshot and allocation reports."""
    current = cash.sort_values("year").drop_duplicates("company_id", keep="last")
    full = companies[["company_id", "sector"]].merge(
        current, on="company_id", how="left"
    )
    metrics = ["net_profit", "sales", "fcf_cagr_5yr", "fcf_conversion_pct"]
    full = full.merge(
        ratios[["company_id", "year", *metrics]], how="left", on=["company_id", "year"]
    )
    keys = ["company_id", "year"]
    full = full.merge(balances[[*keys, "borrowings"]], how="left", on=keys)
    full = full.merge(prior(balances, ["borrowings"]), how="left", on=keys)
    full["capex_intensity_pct"] = 100 * full.investing_activity.abs().div(
        full.sales.where(full.sales.gt(0))
    )
    intensity = full.capex_intensity_pct
    full["capex_label"] = np.select(
        [intensity.lt(3), intensity.gt(8), intensity.notna()],
        ["Asset Light", "Capital Intensive", "Moderate"],
        default="N/A",
    )

    observed = cash.merge(ratios[[*keys, "net_profit"]], on=keys)
    observed["cfo_pat"] = observed.operating_activity.div(
        observed.net_profit.where(observed.net_profit.ne(0))
    )
    history = {
        ticker: {
            r.year: r.cfo_pat if pd.notna(r.cfo_pat) else None
            for r in group.itertuples()
        }
        for ticker, group in observed.groupby("company_id")
    }
    scores = [
        (
            quality_score(history.get(row.company_id, {}), row.year)
            if pd.notna(row.year)
            else (None, "Insufficient comparable years")
        )
        for row in full.itertuples()
    ]
    full[["cfo_quality_score", "cfo_quality_label"]] = pd.DataFrame(
        scores, index=full.index
    )
    full["distress_flag"] = (
        full.operating_activity.lt(0) & full.financing_activity.gt(0)
    ).astype("boolean")
    full.loc[
        full[["operating_activity", "financing_activity"]].isna().any(axis=1),
        "distress_flag",
    ] = pd.NA
    full["deleveraging_flag"] = (
        full.financing_activity.lt(0) & full.borrowings.lt(full.previous_borrowings)
    ).astype("boolean")
    full.loc[
        full[["financing_activity", "borrowings", "previous_borrowings"]]
        .isna()
        .any(axis=1),
        "deleveraging_flag",
    ] = pd.NA

    assert not patterns.duplicated(keys).any()
    assert set(map(tuple, patterns[keys].to_numpy())) == set(
        map(tuple, ratios[keys].to_numpy())
    )
    latest_patterns = full[keys].merge(
        patterns, on=keys, how="left", validate="one_to_one"
    )
    latest_patterns["pattern_label"] = latest_patterns.pattern_label.fillna(
        "Insufficient cash-flow data"
    )
    full["capital_allocation_label"] = full.company_id.map(
        latest_patterns.set_index("company_id").pattern_label
    )
    # Use the eight sign patterns for distribution while preserving the Sprint 2 proxy in outputs.
    signs = (
        latest_patterns[["cfo_sign", "cfi_sign", "cff_sign"]]
        .fillna("")
        .agg("".join, axis=1)
    )
    labels = (
        signs.map(PATTERNS)
        .fillna(latest_patterns.pattern_label)
        .fillna("Insufficient cash-flow data")
    )
    distribution = labels.value_counts().reindex(
        [*PATTERNS.values(), "Zero component", "Insufficient cash-flow data"],
        fill_value=0,
    )
    distribution.rename_axis("pattern").reset_index(name="company_count").to_csv(
        output / "pattern_distribution.csv", index=False
    )
    transition = patterns.merge(prior(patterns, ["pattern_label"]), on=keys)
    transition = transition.merge(latest_patterns[keys], on=keys)
    valid = (
        ~transition[["pattern_label", "previous_pattern_label"]]
        .isin(["Insufficient cash-flow data", "Zero component"])
        .any(axis=1)
    )
    transition.loc[
        valid & transition.pattern_label.ne(transition.previous_pattern_label),
        [*keys, "previous_pattern_label", "pattern_label"],
    ].to_csv(output / "pattern_changes.csv", index=False)

    full.loc[
        full.distress_flag.fillna(False),
        [*keys, "sector", "operating_activity", "financing_activity", "net_profit"],
    ].to_csv(output / "distress_alerts.csv", index=False)
    payload = {
        "sheets": [
            {
                "name": "Cash Flow Intelligence",
                "columns": COLUMNS,
                "rows": json.loads(
                    full[COLUMNS].to_json(orient="values", double_precision=15)
                ),
            },
            {
                "name": "Pattern Distribution",
                "columns": ["Capital allocation pattern", "Company count"],
                "rows": [[name, int(count)] for name, count in distribution.items()],
            },
        ]
    }
    workbook_input.write_text(json.dumps(payload), encoding="utf-8")
    return full
