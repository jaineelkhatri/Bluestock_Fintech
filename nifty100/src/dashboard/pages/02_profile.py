import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src.dashboard.utils.db import (
    get_companies,
    get_company_notes,
    get_ratios,
    get_valuation,
)
from src.dashboard.utils.ui import (
    LABELS,
    annual,
    company_picker,
    coverage_note,
    fmt,
    tiles,
)

st.title("Company profile")
ticker = company_picker()
company = get_companies().set_index("company_id").loc[ticker]
st.subheader(company.company_name)
st.caption(f"NSE: {ticker}  ·  {company.broad_sector}  ·  {company.sub_sector}")
if company.about_company:
    st.write(company.about_company)

data = get_ratios(ticker)
history = annual(data.loc[data.has_pl.eq(1)])
if history.empty:
    st.info("Financial statements are unavailable for this company.")
    st.stop()
row = history.iloc[-1]
st.caption(f"Latest available profit and loss period: {row.year}")
metrics = [
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "net_profit_margin_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "free_cash_flow_cr",
]
tiles([(LABELS[key], row[key], "") for key in metrics])
valuation = get_valuation(ticker)
if not valuation.empty:
    item = valuation.iloc[0]
    st.caption(
        f"Reference P/E: {fmt(item['P/E'], '×')} · FCF yield: {fmt(item.FCF_yield_pct, '%')} · {item.flag}"
    )

coverage_note(history)
bars = px.bar(
    history.rename(columns=LABELS),
    x="year",
    y=[LABELS["sales"], LABELS["net_profit"]],
    title="Revenue and net profit",
    barmode="group",
    labels={"year": "Period", "value": "₹ crore", "variable": "Metric"},
)
st.plotly_chart(bars, width="stretch")
returns = make_subplots(specs=[[{"secondary_y": True}]])
for key, secondary, color in [
    (metrics[0], False, "#6F92FF"),
    (metrics[1], True, "#B09AF8"),
]:
    returns.add_trace(
        go.Scatter(
            x=history.year,
            y=history[key],
            name=LABELS[key],
            mode="lines+markers",
            line={"color": color},
        ),
        secondary_y=secondary,
    )
    returns.update_yaxes(title_text=LABELS[key], secondary_y=secondary)
returns.update_layout(
    title="Return on equity and capital employed", xaxis_title="Period"
)
st.plotly_chart(returns, width="stretch")

notes = get_company_notes(ticker)
for name, mark, color in [("pros", "✓", "green"), ("cons", "✕", "red")]:
    if notes[name].dropna().empty:
        continue
    st.subheader(name.title())
    for note in notes[name].dropna().unique():
        st.markdown(f":{color}-badge[{mark}] {note}")
