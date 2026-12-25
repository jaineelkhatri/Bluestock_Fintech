import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import get_ratios
from src.dashboard.utils.ui import LABELS, annual, company_picker, coverage_note

st.title("Trend analysis")
ticker = company_picker()
metrics = [
    "sales",
    "net_profit",
    "free_cash_flow_cr",
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "net_profit_margin_pct",
    "debt_to_equity",
]
selected = st.multiselect(
    "Metrics",
    metrics,
    default=["sales", "net_profit"],
    max_selections=3,
    format_func=LABELS.__getitem__,
)
history = get_ratios(ticker).set_index("year", drop=False)
data = annual(history.loc[history.has_pl.eq(1)])
coverage_note(data)
chart = go.Figure()
for key in selected:
    current = data[key]
    previous = history[key].reindex(
        (pd.PeriodIndex(data.year, freq="M") - 12).astype(str)
    )
    previous.index = current.index
    change = 100 * (current - previous).div(previous.abs().where(previous.ne(0)))
    notes = [f"{value:+.1f}%" if pd.notna(value) else "" for value in change]
    chart.add_trace(
        go.Scatter(
            x=data.year,
            y=current,
            mode="lines+markers+text",
            text=notes,
            textposition="top center",
            name=LABELS[key],
        )
    )
chart.update_layout(
    xaxis_title="Period", yaxis_title="Metric value (units in legend)", margin={"t": 55}
)
if selected:
    st.plotly_chart(chart, width="stretch")
else:
    st.info("Choose at least one metric to draw a chart.")
st.caption(
    "Labels show change from the same month a year earlier. A missing or zero base leaves the label blank."
)
