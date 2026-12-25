"""Generate Sprint 5 outputs from the existing, read-only project datasets."""

import argparse
import re
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.analytics.cashflow_intelligence import export_cashflow
from src.nlp.parser import export_analysis
from src.nlp.pros_cons_generator import export_signals
from src.reports.sector_report import render_portfolio, render_sector
from src.reports.tearsheet import render
from src.screener.engine import ROOT, history, latest


def build(destination):
    """Generate Sprint 5 data outputs and the company, sector, and portfolio PDFs."""
    output = destination / "output"
    tear = destination / "reports/tearsheets"
    sectors = destination / "reports/sector"
    portfolio = destination / "reports/portfolio"
    for folder in (output, tear, sectors, portfolio):
        folder.mkdir(parents=True, exist_ok=True)
    with closing(
        sqlite3.connect(
            (ROOT / "data/nifty100_sprint3.db").as_uri() + "?mode=ro", uri=True
        )
    ) as db:
        companies = pd.read_sql_query(
            """SELECT c.id AS company_id, c.company_name, s.broad_sector AS sector
             FROM companies c LEFT JOIN sectors s ON s.company_id=c.id ORDER BY c.id""",
            db,
        )
        balances, cash, patterns, prices = [
            pd.read_sql_query(f"SELECT * FROM {table}", db)
            for table in (
                "balancesheet",
                "cashflow",
                "capital_allocation",
                "stock_prices",
            )
        ]

    ratios = history()
    export_analysis(ratios, prices, output)
    signals = export_signals(ratios, balances, companies, output)
    intelligence = export_cashflow(
        ratios,
        cash,
        balances,
        patterns,
        companies,
        output,
        destination / "cashflow_workbook.json",
    ).set_index("company_id")
    universe = latest(ratios)
    skipped = []
    for company in companies.itertuples():
        ticker = company.company_id
        records = ratios.loc[ratios.company_id.eq(ticker)]
        years = records.loc[records.has_pl.eq(1), "calendar_year"].nunique()
        if years < 3:
            skipped.append(
                (ticker, years, "Fewer than three profit and loss reporting years")
            )
            continue
        render(
            tear / f"{ticker}_tearsheet.pdf",
            company,
            records,
            balances.loc[balances.company_id.eq(ticker)],
            cash.loc[cash.company_id.eq(ticker)].sort_values("year"),
            signals.loc[signals.company_id.eq(ticker)],
            intelligence.loc[ticker, "capital_allocation_label"],
        )
    pd.DataFrame(skipped, columns=["company_id", "years_available", "reason"]).to_csv(
        output / "skipped_tearsheets.csv", index=False
    )
    for sector, group in universe.groupby("broad_sector", dropna=False):
        title = sector if pd.notna(sector) else "Unclassified"
        filename = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
        render_sector(sectors / f"{filename}_report.pdf", title, group)
    render_portfolio(portfolio / "portfolio_summary.pdf", companies, universe, ratios)
    print(
        f"Generated {len(companies)-len(skipped)} company tearsheets and {universe.broad_sector.nunique()} sector reports."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path, nargs="?", default=ROOT)
    build(parser.parse_args().destination)
