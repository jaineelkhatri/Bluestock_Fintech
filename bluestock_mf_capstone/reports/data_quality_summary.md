
# Bluestock Mutual Fund Analytics
## Day 1 - Data Quality Summary

### Dataset Inspection
Total original CSV datasets: 10
Total records across datasets: 93,575

### Missing Values
Monthly SIP Inflows:
yoy_growth_pct contains 12 missing values.
These require investigation because YoY growth needs previous-year data.

Other inspected datasets:
No missing values detected.

### Duplicate Records
No duplicate rows detected in the initial inspection
of the 10 original datasets.

### Live NAV API
API: https://api.mfapi.in/
Total schemes fetched: 6
Total NAV records fetched: 20517

### AMFI Code Validation
Fund Master unique codes: 40
NAV History unique codes: 40
Matching codes: 40
Missing codes: 0
Extra codes: 0

### Conclusion
All 10 datasets were successfully inspected.
Live NAV data was successfully fetched for six schemes.
AMFI code validation was performed.
Further cleaning and validation will be performed on Day 2.
