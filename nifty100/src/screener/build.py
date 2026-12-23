"""Run from project root with python -m src.screener.build --node PATH --packages PATH."""

import argparse
import json
import sqlite3
import subprocess
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.analytics.peer import membership, ranked, save_history
from src.screener.engine import METRICS, ROOT, history, latest, presets, screen


def matrix(frame):
    """Convert a dataframe to JSON-compatible spreadsheet rows."""
    return json.loads(frame.to_json(orient="values", double_precision=15))


def charts(universe, peers, target):
    """Render company radar or standalone comparison charts."""
    target.mkdir(exist_ok=True, parents=True)
    axes = [m + "_rank" for m in [*METRICS[:5], METRICS[5], METRICS[6], METRICS[-1]]]
    labels = [
        "ROE",
        "ROCE",
        "Net margin",
        "Low D/E",
        "Free cash flow",
        "PAT CAGR",
        "Sales CAGR",
        "Composite",
    ]
    angles = np.arange(8) * 2 * np.pi / 8
    end = np.r_[angles, angles[0]]
    for _, row in universe.iterrows():
        ticker = row.company_id
        item = peers.loc[peers.company_id.eq(ticker)]
        if item.empty:
            fig, ax = plt.subplots(figsize=(6, 4))
            values = [
                row.composite_quality_score,
                universe.composite_quality_score.mean(),
            ]
            ax.bar([ticker, "Universe average"], values, color=["#087d79", "#a4b3be"])
            ax.set(ylabel="Sector-relative composite (0–100)", ylim=(0, 100))
            ax.set_title(f"{ticker} · No peer group assigned")
        else:
            first = item.iloc[0]
            group = peers[peers.peer_group_name.eq(first.peer_group_name)]
            fig, ax = plt.subplots(figsize=(7, 6), subplot_kw={"projection": "polar"})
            for name, values, style, color in [
                (ticker, first[axes].astype(float).to_numpy(), "-", "#087d79"),
                ("Peer average", group[axes].mean().to_numpy(), "--", "#6d5089"),
            ]:
                closed = np.r_[values, values[0]]
                ax.plot(
                    end, closed, style, label=name, color=color, marker=".", linewidth=2
                )
                if name == ticker and np.isfinite(closed).all():
                    ax.fill(end, closed, color=color, alpha=0.17)
            ax.set(
                xticks=angles,
                xticklabels=labels,
                ylim=(0, 1),
                yticks=[0.25, 0.5, 0.75, 1],
            )
            ax.tick_params(axis="x", pad=10)
            ax.set_title(f"{ticker} · {first.peer_group_name}", pad=30)
            ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.21), ncol=2)
        fig.savefig(target / f"{ticker}_radar.png", dpi=120, bbox_inches="tight")
        plt.close(fig)


def build(node, packages):
    """Build the screener workbook, peer workbook, charts, and database snapshot."""
    rows = history()
    universe = latest(rows)
    groups = membership()
    peers = ranked(universe.merge(groups, on="company_id"), METRICS, by_period=False)
    result = {}
    comparison = {}
    for name, rules in presets().items():
        selected = screen(universe, rules)
        # The turnaround report shows the actual year-over-year change used in the filter.
        metrics = [
            (
                "debt_to_equity_yoy_change"
                if name == "Turnaround Watch" and m == "pb_simulated"
                else m
            )
            for m in METRICS
        ]
        cols = [
            "company_id",
            "company_name",
            "year",
            "score_weight_available_pct",
            *metrics,
        ]
        result[name] = {"cols": cols, "rows": matrix(selected[cols]), "rules": rules}
    for name, group in peers.groupby("peer_group_name"):
        group = group.sort_values("company_id")
        cols = [
            "company_id",
            "company_name",
            "year",
            *METRICS,
            *[m + "_rank" for m in METRICS],
        ]
        comparison[name] = {
            "cols": cols,
            "rows": matrix(group[cols]),
            "benchmarks": group.is_benchmark.astype(bool).tolist(),
        }
    with tempfile.TemporaryDirectory(dir=ROOT / "output") as tmp:
        tmp = Path(tmp)
        payload = tmp / "reports.json"
        payload.write_text(
            json.dumps({"screener": result, "peer": comparison}), encoding="utf8"
        )
        subprocess.run(
            [
                node,
                str(ROOT / "src/screener/export.mjs"),
                packages,
                str(payload),
                str(tmp),
            ],
            check=True,
        )
        with sqlite3.connect(
            (ROOT / "data/nifty100_sprint2.db").as_uri() + "?mode=ro", uri=True
        ) as source, sqlite3.connect(tmp / "next.db") as dest:
            source.backup(dest)
            save_history(dest, rows, groups)
            assert not dest.execute("PRAGMA foreign_key_check").fetchall()
        source.close()
        dest.close()
        charts(universe, peers, ROOT / "reports/radar_charts")
        (tmp / "next.db").replace(ROOT / "data/nifty100_sprint3.db")
        for file in ["screener_output.xlsx", "peer_comparison.xlsx"]:
            (tmp / file).replace(ROOT / "output" / file)
    print({name: len(data["rows"]) for name, data in result.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--node", default="node")
    parser.add_argument(
        "--packages",
        required=True,
        help="Node package directory containing @oai/artifact-tool",
    )
    args = parser.parse_args()
    build(args.node, args.packages)
