import math
import os

import streamlit as st

from src.dashboard.utils.api import screen_results
from src.dashboard.utils.db import get_universe
from src.dashboard.utils.ui import LABELS, table
from src.screener.engine import presets

FILTERS = {
    "return_on_equity_pct": "ge",
    "debt_to_equity": "le",
    "free_cash_flow_cr": "ge",
    "revenue_cagr_5yr": "ge",
    "pat_cagr_5yr": "ge",
    "operating_profit_margin_pct": "ge",
    "pe_simulated": "le",
    "pb_simulated": "le",
    "dividend_yield_simulated_pct": "ge",
    "interest_coverage": "ge",
}


def select_preset(name, rules):
    """Load a preset's choices into the visible sidebar filters."""
    st.session_state.active_preset = name
    for metric in FILTERS:
        condition = rules.get(metric)
        st.session_state[f"use_{metric}"] = condition is not None
        st.session_state.pop(f"threshold_{metric}", None)


st.title("Financial screener")
data = get_universe()
definitions = presets()
for name, column in zip(definitions, st.columns(6)):
    column.button(name, on_click=select_preset, args=(name, definitions[name]))
st.button("Clear filters", on_click=select_preset, args=(None, {}))
active = st.session_state.get("active_preset")
rules = definitions.get(active, {})
applied = {
    metric: condition for metric, condition in rules.items() if metric not in FILTERS
}
if active:
    st.caption(f"Preset: {active}. Slider edits apply immediately.")
if applied:
    st.caption(
        "Additional preset rules: "
        + ", ".join(
            f"{LABELS.get(key, key.replace('_',' '))} {op} {value}"
            for key, (op, value) in applied.items()
        )
    )

for metric, default_op in FILTERS.items():
    label = LABELS[metric]
    condition = rules.get(metric)
    operator, default = condition or (default_op, None)
    values = data[metric].dropna()
    low = float(math.floor(min(values.min(), default if default is not None else 0)))
    high = float(math.ceil(max(values.max(), default if default is not None else 0)))
    high = max(high, low + 0.01)
    enabled = st.sidebar.checkbox(
        f"Use {label} filter", value=condition is not None, key=f"use_{metric}"
    )
    value = st.sidebar.slider(
        label,
        min_value=low,
        max_value=high,
        value=float(
            default if default is not None else (high if operator == "le" else low)
        ),
        step=0.01,
        key=f"threshold_{metric}",
        disabled=not enabled or operator == "eq",
        help="The active preset uses exact equality." if operator == "eq" else None,
    )
    if enabled:
        applied[metric] = [operator, value]

api_url = os.environ.get("NIFTY100_API_URL", "").strip()
use_api = st.sidebar.toggle("Use local FastAPI server", value=bool(api_url))
matches, source = screen_results(
    data, applied, base=(api_url or "http://127.0.0.1:8000") if use_api else ""
)
visible = matches[
    ["company_id", "company_name", "broad_sector", "composite_quality_score", *FILTERS]
]
st.subheader(f"{len(matches)} companies match your filters")
st.caption(f"Data source: {source}")
table(visible)
st.download_button(
    "Download results CSV",
    data=visible.rename(columns=LABELS).to_csv(index=False).encode("utf-8-sig"),
    file_name="nifty100_screener.csv",
    mime="text/csv",
)
