import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_sectors, get_universe
from src.dashboard.utils.ui import LABELS

st.title("Sector analysis")
sector = st.selectbox("Sector", sorted(get_sectors().broad_sector.dropna().unique()))
data = get_universe().merge(
    get_sectors()[["company_id", "sub_sector"]], on="company_id"
)
data = data.loc[data.broad_sector.eq(sector)]
bubbles = data.dropna(subset=["sales", "return_on_equity_pct", "market_cap_crore"])
bubbles = bubbles.loc[bubbles.market_cap_crore.gt(0)]
if bubbles.empty:
    st.info("Market cap, ROE and revenue are unavailable together for this sector.")
else:
    st.plotly_chart(
        px.scatter(
            bubbles,
            x="sales",
            y="return_on_equity_pct",
            size="market_cap_crore",
            color="sub_sector",
            hover_name="company_name",
            labels={**LABELS, "sub_sector": "Sub-sector"},
            size_max=58,
        ),
        width="stretch",
    )
st.caption(
    f"Bubble chart includes {len(bubbles)} of {len(data)} companies with all three required measures."
)
keys = [
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "net_profit_margin_pct",
    "revenue_cagr_5yr",
]
medians = (
    data[keys]
    .median()
    .rename(index=LABELS)
    .rename_axis("Metric")
    .reset_index(name="Median (%)")
)
st.subheader("Sector median KPIs")
st.plotly_chart(
    px.bar(medians, x="Median (%)", y="Metric", orientation="h"), width="stretch"
)
