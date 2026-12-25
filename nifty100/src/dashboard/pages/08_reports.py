from urllib.parse import urlsplit

import pandas as pd
import streamlit as st

from src.dashboard.utils.db import get_reports
from src.dashboard.utils.ui import company_picker
from src.etl.validator import is_report_url

st.title("Annual reports")
ticker = company_picker()
reports = get_reports(ticker)
if reports.empty:
    st.info("No annual report links are recorded for this company.")
for row in reports.itertuples(index=False):
    year, details = st.columns([1, 4])
    year.write(str(row.year))
    if not is_report_url(row.url) or row.status == 404:
        details.markdown(":red-badge[Report unavailable]")
        continue
    url = row.url.strip()
    host = urlsplit(url).hostname
    details.link_button(f"Open annual report · {host}", url)
    if pd.isna(row.status) or row.status != 200:
        details.caption("Availability could not be verified in the saved URL check.")
