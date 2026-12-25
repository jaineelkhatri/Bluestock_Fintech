import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_universe
from src.dashboard.utils.ui import table

st.title("Capital allocation")
data = get_universe()[
    ["company_id", "company_name", "capital_allocation_pattern", "year"]
].copy()
data["Pattern"] = data.capital_allocation_pattern.fillna("Insufficient cash-flow data")
classified = ~data.Pattern.isin(["Zero component", "Insufficient cash-flow data"])
data["Cash-flow classification"] = classified.map(
    {True: "Capital allocation patterns", False: "Unclassified cash flow"}
)
st.plotly_chart(
    px.treemap(
        data,
        path=[
            px.Constant("All companies"),
            "Cash-flow classification",
            "Pattern",
            "company_name",
        ],
        hover_data=["company_id", "year"],
    ),
    width="stretch",
)
st.caption(
    "Click a pattern to expand its company tiles. The table shows the companies in the selected pattern."
)
pattern = st.selectbox("Pattern", sorted(data.Pattern.unique()))
table(data.loc[data.Pattern.eq(pattern), ["company_id", "company_name", "year"]])
