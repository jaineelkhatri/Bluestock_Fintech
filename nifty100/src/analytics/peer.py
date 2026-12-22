"""Peer rankings use SQL PERCENT_RANK tie semantics. Missing observations stay blank."""

import numpy as np
import pandas as pd

from src.screener.engine import METRICS, ROOT

CORE = METRICS[:10]
INVERSE = {"debt_to_equity", "pe_simulated", "pb_simulated"}


def membership():
    """Read the supplied peer-group membership workbook."""
    return pd.read_excel(ROOT / "data/supporting/peer_groups.xlsx")


def group_for(ticker, groups):
    """Return a ticker's group names or an unassigned message."""
    names = groups.loc[groups.company_id.eq(ticker), "peer_group_name"]
    return ", ".join(names) if len(names) else "No peer group assigned"


def ranked(rows, metrics=CORE, by_period=True):
    """Add peer percentiles using SQL-style ties and inverse leverage ranking."""
    result = rows.copy()
    keys = [result.peer_group_name]
    if by_period:
        keys.append(result.year)
    for metric in metrics:
        values = result[metric]
        if metric == "interest_coverage":
            values = values.mask(result.icr_label.eq("Debt Free"), np.inf)
        grouped = values.groupby(keys)
        count = grouped.transform("count")
        rank = (grouped.rank(method="min") - 1) / (count - 1).replace(0, np.nan)
        rank = rank.mask(count.eq(1) & values.notna(), 0)
        result[metric + "_rank"] = 1 - rank if metric in INVERSE else rank
    return result


def save_history(db, rows, groups):
    """Write company-period peer percentiles into the supplied SQLite connection."""
    ranked_rows = ranked(rows.merge(groups, on="company_id"))
    db.execute("""CREATE TABLE peer_percentiles (
        company_id TEXT REFERENCES companies(id), peer_group_name TEXT, metric TEXT,
        value REAL, percentile_rank REAL CHECK(percentile_rank BETWEEN 0 AND 1), year TEXT,
        PRIMARY KEY(company_id,peer_group_name,metric,year))""")
    for metric in CORE:
        data = ranked_rows[
            ["company_id", "peer_group_name", metric, metric + "_rank", "year"]
        ].copy()
        data.insert(2, "metric", metric)
        data.columns = [
            "company_id",
            "peer_group_name",
            "metric",
            "value",
            "percentile_rank",
            "year",
        ]
        data.to_sql("peer_percentiles", db, if_exists="append", index=False)
