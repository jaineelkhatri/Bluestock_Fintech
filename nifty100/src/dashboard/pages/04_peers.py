import numpy as np
import plotly.graph_objects as go
import streamlit as st

from src.analytics.peer import ranked
from src.dashboard.utils.db import get_groups, get_peers, get_universe
from src.dashboard.utils.ui import LABELS
from src.screener.engine import METRICS

st.title("Peer comparison")
group = st.selectbox("Peer group", get_groups().peer_group_name.unique())
members = get_peers(group)
data = ranked(get_universe().merge(members, on="company_id"), METRICS, by_period=False)
ticker = st.selectbox("Company", data.company_id)
axes = [*METRICS[:7], "composite_quality_score"]
labels = [
    "ROE",
    "ROCE",
    "Net margin",
    "Low D/E",
    "FCF",
    "PAT CAGR",
    "Revenue CAGR",
    "Quality score",
]
ranks = [metric + "_rank" for metric in axes]
fig = go.Figure()
for name, series, style in [
    (ticker, data.set_index("company_id").loc[ticker, ranks], "solid"),
    ("Peer average", data[ranks].mean(), "dash"),
]:
    values = series.to_numpy(dtype=float)
    fig.add_trace(
        go.Scatterpolar(
            r=np.r_[values, values[0]],
            theta=[*labels, labels[0]],
            name=name,
            mode="lines+markers",
            line={"dash": style},
            fill="toself" if name == ticker and np.isfinite(values).all() else "none",
        )
    )
fig.update_layout(
    polar={
        "bgcolor": "#151825",
        "angularaxis": {"gridcolor": "#343B55", "linecolor": "#343B55"},
        "radialaxis": {
            "range": [0, 1],
            "tickformat": ".0%",
            "gridcolor": "#343B55",
            "linecolor": "#343B55",
        },
    },
    margin={"t": 45, "b": 45},
)
st.plotly_chart(fig, width="stretch")
st.caption("Axes show within-group percentiles. Blank metrics appear as gaps.")
benchmark = data.set_index("company_id").is_benchmark
shown = data.set_index("company_id")[["company_name", "year", *axes]].rename(
    columns=LABELS
)
styles = shown.style.apply(
    lambda row: [
        "background-color: #f7d78b; color: #362a10" if benchmark[row.name] else ""
    ]
    * len(row),
    axis=1,
)
st.dataframe(styles.format(precision=2, na_rep="N/A"), width="stretch")
