"""Profile the latest company observations with five reproducible KMeans clusters."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from src.analytics.peer import CORE
from src.screener.engine import ROOT, latest

FEATURES = [
    "return_on_equity_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "fcf_cagr_5yr",
    "operating_profit_margin_pct",
]
SHORT = [
    "ROE",
    "ROCE",
    "Net margin",
    "D/E",
    "FCF",
    "PAT CAGR",
    "Sales CAGR",
    "EPS CAGR",
    "Interest coverage",
    "Asset turnover",
]


def run_clustering(data):
    """Return assignments, feature profiles, and inertia at k=2 through 10."""
    data = data.sort_values("company_id").reset_index(drop=True)
    raw = data[FEATURES]
    sector_medians = raw.groupby(data.broad_sector).transform("median")
    filled = raw.fillna(sector_medians).fillna(raw.median())
    if filled.isna().any().any():
        raise ValueError(
            "The latest data must contain at least one observation of every feature."
        )
    scaled = StandardScaler().fit_transform(filled)
    with threadpool_limits(limits=1):
        models = {
            k: KMeans(n_clusters=k, random_state=42, n_init=20).fit(scaled)
            for k in range(2, 11)
        }
    model = models[5]
    profiles = (
        raw.assign(cluster_id=model.labels_)
        .groupby("cluster_id")
        .agg(["mean", "median", "count"])
    )
    names = {}
    for index, centre in enumerate(model.cluster_centers_):
        strongest = abs(centre).argsort()[-2:][::-1]
        qualities = [
            "ROE",
            "leverage",
            "revenue growth",
            "FCF growth",
            "operating margin",
        ]
        names[index] = " / ".join(
            f"{'Higher' if centre[feature] > 0 else 'Lower'} {qualities[feature]}"
            for feature in strongest
        )
    assignments = data[["company_id"]].assign(cluster_id=model.labels_)
    assignments["cluster_name"] = assignments.cluster_id.map(names)
    assignments["distance_from_centroid"] = model.transform(scaled)[
        range(len(data)), model.labels_
    ]
    profiles.columns = [
        f"{metric}_{statistic}" for metric, statistic in profiles.columns
    ]
    profiles.insert(0, "cluster_name", pd.Series(names))
    profiles.insert(1, "company_count", assignments.cluster_id.value_counts())
    inertia = pd.Series({k: fit.inertia_ for k, fit in models.items()}, name="inertia")
    return assignments, profiles, inertia


def portfolio_stats(data):
    """Summarise ten core KPIs using observed values only."""
    raw = data[CORE]
    summary = raw.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).T
    summary.columns = ["P10", "P25", "P50", "P75", "P90"]
    summary["Mean"] = raw.mean()
    summary["Std"] = raw.std()
    summary["count"] = raw.count()
    return summary.rename_axis("metric").reset_index()


def build(destination=ROOT):
    """Generate cluster outputs and charts."""
    data = latest()
    output, reports = destination / "output", destination / "reports"
    output.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    labels, profiles, inertia = run_clustering(data)
    labels.to_csv(output / "cluster_labels.csv", index=False)
    profiles.to_csv(output / "cluster_profiles.csv")
    portfolio_stats(data).to_csv(output / "portfolio_stats.csv", index=False)
    metrics = list(dict.fromkeys([*CORE, *FEATURES]))
    standardized = data[metrics].groupby(data.broad_sector)
    z = (data[metrics] - standardized.transform("mean")).div(
        standardized.transform("std", ddof=0)
    )
    observed = (
        data.set_index(["company_id", "broad_sector"])[metrics].stack().rename("value")
    )
    scores = (
        z.assign(company_id=data.company_id, broad_sector=data.broad_sector)
        .set_index(["company_id", "broad_sector"])
        .stack()
        .rename("z_score")
    )
    outliers = (
        observed.to_frame().join(scores).loc[lambda rows: rows.z_score.abs().gt(3)]
    )
    outliers.rename_axis(["company_id", "broad_sector", "metric"]).to_csv(
        output / "outlier_report.csv"
    )
    inertia.rename_axis("k").to_csv(output / "cluster_inertia.csv")

    fig, ax = plt.subplots(figsize=(7.8, 4.5), layout="constrained")
    ax.plot(inertia.index, inertia.values, marker="o", color="#156D6B")
    ax.scatter([5], [inertia.loc[5]], color="#B65631", label="Selected k = 5", zorder=4)
    ax.set(
        title="KMeans elbow curve",
        xlabel="Clusters",
        ylabel="Within-cluster sum of squares",
        xticks=inertia.index,
    )
    ax.grid(axis="y", alpha=0.2)
    ax.legend(frameon=False)
    fig.savefig(reports / "elbow_plot.png", dpi=165)
    plt.close(fig)

    correlation = data[CORE].set_axis(SHORT, axis=1).corr(min_periods=3)
    fig, ax = plt.subplots(figsize=(10, 8), layout="constrained")
    sns.heatmap(
        correlation,
        cmap="vlag",
        vmin=-1,
        vmax=1,
        center=0,
        annot=True,
        fmt=".2f",
        square=True,
        linewidths=0.5,
        ax=ax,
        cbar_kws={"label": "Pearson r"},
    )
    ax.set_title(
        "Correlation of ten core KPIs\nLatest company observations · observed pairs"
    )
    ax.tick_params(axis="x", rotation=35)
    fig.savefig(reports / "correlation_heatmap.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", nargs="?", type=Path, default=ROOT)
    build(parser.parse_args().destination)
