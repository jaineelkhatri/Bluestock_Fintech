# Sprint 4 retrospective

Open the dashboard at [localhost:8501](http://localhost:8501) while the Streamlit server is running. The eight screens use the local Sprint 3 SQLite snapshot and earlier ratio outputs. The screener uses the six Sprint 3 presets and exports its visible columns as UTF-8 CSV.

## Data and interface decisions

- The source has 10 broad sectors. The overview shows those 10 labels for 2024 and displays the companies with profit and loss data for the selected year.
- The capital allocation treemap shows eight patterns plus one company with insufficient cash-flow data. Clicking a pattern drills down to its member tiles. The pattern selector shows a companion company table.
- Profile and trend charts show up to 10 reporting years and explain gaps. Trend annotations use the same month in the preceding year. A zero or missing base leaves the change blank.
- The report screen uses the saved URL checks. A recorded HTTP 404 or invalid URL shows a red unavailable badge. Other failed or missing checks show a status note where a valid source link exists.
- Valuation uses the supplied 2024 market-cap workbook figures. Free cash flow is matched by company and calendar year. The P/E comparison uses the median of positive reference P/E values in each broad sector. The five-year P/E median uses available positive values from the 2020–2024 window. The percentage comparison is the premium or discount relative to the sector median.
- All 92 companies have valuation rows. There are 48 Fair, 30 Discount and 14 Caution flags. There are 91 FCF yields. The remaining row lacks matching FCF and shows an unavailable value.

## Review and verification

- Opened all eight screens in the live browser. Ran the full company list through Company Profile, Trend Analysis and Annual Reports, including partial-data companies and a search with no matches.
- Tested all six screener presets, both slider extremes, CSV headers and the exported company lists.
- Measured cached profile reruns for HDFCBANK, ITC, RELIANCE, SUNPHARMA and TCS. All five were below three seconds in the local Streamlit test harness.
- Reopened the exported workbook and compared all 92 rows to the valuation calculation. Checked that the flagged CSV contains only Caution and Discount records.

For the combined submission review, walk through Overview, Company Profile, Screener and CSV export, Peer Comparison, Trend Analysis, Sector Analysis, Capital Allocation, and Annual Reports. Show the 92-row valuation workbook, explain the sector-count difference, and record team-lead sign-off before closing the task.
