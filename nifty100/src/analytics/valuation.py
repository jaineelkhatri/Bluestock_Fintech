"""Compute valuation from the supplied historical market-cap workbook."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
COLUMNS = [
    "company_id",
    "company_name",
    "sector",
    "P/E",
    "P/B",
    "EV/EBITDA",
    "FCF_yield_pct",
    "5yr_median_PE",
    "PE_vs_sector_median_pct",
    "flag",
]


def build_valuation():
    """Compute company valuation flags and yields from the latest reference year."""
    market = pd.read_excel(
        ROOT / "data/supporting/market_cap.xlsx", dtype={"company_id": str}
    )
    with closing(
        sqlite3.connect(
            (ROOT / "data/nifty100_sprint3.db").as_uri() + "?mode=ro", uri=True
        )
    ) as db:
        companies = pd.read_sql_query(
            """SELECT c.id AS company_id, c.company_name, s.broad_sector AS sector
            FROM companies c LEFT JOIN sectors s ON s.company_id = c.id""",
            db,
        )
        cash = pd.read_sql_query(
            """SELECT company_id, year AS period, free_cash_flow_cr
            FROM financial_ratios WHERE has_cf = 1 ORDER BY year""",
            db,
        )

    year = int(market.year.max())
    selected = market.loc[market.year.eq(year)]
    summary = companies.merge(
        selected, how="left", on="company_id", validate="one_to_one"
    )
    cash["year"] = cash.period.str[:4].astype(int)
    cash = cash.drop_duplicates(["company_id", "year"], keep="last")
    summary = summary.merge(
        cash, how="left", on=["company_id", "year"], validate="one_to_one"
    )
    valid_pe = summary.pe_ratio.where(summary.pe_ratio.gt(0))
    median = valid_pe.groupby(summary.sector).transform("median")
    ratio = valid_pe.div(median)
    summary["FCF_yield_pct"] = 100 * summary.free_cash_flow_cr.div(
        summary.market_cap_crore.where(summary.market_cap_crore.gt(0))
    )
    historical = market.loc[market.year.between(year - 4, year) & market.pe_ratio.gt(0)]
    summary["5yr_median_PE"] = summary.company_id.map(
        historical.groupby("company_id").pe_ratio.median()
    )
    summary["PE_vs_sector_median_pct"] = 100 * (ratio - 1)
    summary["flag"] = np.select(
        [ratio.gt(1.5), ratio.lt(0.7), ratio.notna()],
        ["Caution", "Discount", "Fair"],
        default="N/A",
    )
    summary["sector_median_PE"] = median
    summary = summary.rename(
        columns={"pe_ratio": "P/E", "pb_ratio": "P/B", "ev_ebitda": "EV/EBITDA"}
    )
    return summary.sort_values("company_id"), year


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "destination", type=Path, help="Directory for workbook inputs and flags CSV"
    )
    args = parser.parse_args()
    result, year = build_valuation()
    payload = {
        "year": year,
        "columns": COLUMNS,
        "rows": json.loads(
            result[COLUMNS].to_json(orient="values", double_precision=15)
        ),
    }
    (args.destination / "valuation.json").write_text(
        json.dumps(payload), encoding="utf-8"
    )
    support = [
        *COLUMNS,
        "year",
        "period",
        "sector_median_PE",
        "market_cap_crore",
        "free_cash_flow_cr",
    ]
    result.loc[result.flag.isin(["Caution", "Discount"]), support].to_csv(
        args.destination / "valuation_flags.csv", index=False
    )
