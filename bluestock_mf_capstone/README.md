# Bluestock Mutual Fund Analytics Capstone

An educational analysis of the supplied Indian mutual fund extracts. The ETL builds a local SQLite database, computes NAV-based metrics and produces a research scorecard. The Power BI report covers industry indicators, fund performance, simulated investor activity and SIP trends.

## Setup and run

Use Python 3.10 or later from this directory. On Windows, run the following in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python run_pipeline.py --output-dir data/runs/submission
```

The output path must be new. For a different source location, supply `--raw-dir <folder>`. Each successful run publishes `db/bluestock_mutual_fund.db`, normalized CSVs and four analysis CSVs in `processed/`. The default run is offline. To fetch a separate six-scheme snapshot, run `python scripts/live_nav_fetch.py <destination.csv>`; dates in that raw snapshot use DD-MM-YYYY. Use a separate working input folder for experimental snapshots.

Use DB Browser for SQLite or Python's sqlite3 to open the generated database and run `sql/queries.sql`. The release keeps SQLite databases and run folders out of Git. The database is reproducible from the checked-in CSVs and `sql/schema.sql`.

## Dashboard and notebooks

Open [bluestock_mf_dashboard.pbix](dashboard/bluestock_mf_dashboard.pbix) in Microsoft Power BI Desktop. This is the final dashboard file. It opens using its imported snapshot. Use the four visible tabs and use the fund-house slicer on Industry Overview to check the AUM and scheme-count interaction. The original [dashboard PDF export](dashboard/Dashboard.pdf) documents an earlier layout of those four views.

Power Query source paths may need to be changed through Data source settings before refreshing on another computer. The dashboard's original imported measures have their own definitions. The new analytics exports use observed dates, a 6% effective annual risk-free hurdle and labeled index-close proxies. Their layout and definitions differ from the imported Power BI measures.

The notebooks are the original exploration and contain saved results. For reruns, point the notebook root variables at the project where applicable and use the generated database or a scratch copy. Notebook 03 covers EDA, 04 covers fund performance and 05 covers advanced analysis. The final pipeline is the supported end-to-end rebuild.

## Datasets

| Raw input | Scope |
| --- | --- |
| 01 Fund master | 40 AMFI scheme identifiers with plan, category, costs and benchmark labels |
| 02 NAV history | 46,000 observed NAV rows, January 2022–May 2026 |
| 03 AUM by fund house | 90 observations, 10 fund houses across nine snapshots |
| 04 Monthly SIP inflows | 48 months, January 2022–December 2025 |
| 05 Category inflows | 144 rows across twelve categories, April 2024–March 2025 |
| 06 Industry folio count | 21 reporting milestones |
| 07 Scheme performance | 40 supplied per-scheme performance summaries |
| 08 Investor transactions | 32,778 synthetic events across 5,000 IDs |
| 09 Portfolio holdings | 322 reported scheme-stock positions at December 2025 |
| 10 Benchmark indices | 8,050 closing observations across seven series |
| Supplemental NAV snapshot | 20,517 raw rows across six codes, with one zero NAV rejected |

One- and three-year CAGR use 252 observed returns per year. Five-year CAGR is unavailable for all 40 schemes in the core panel. Rate columns without a `_pct` suffix in the new metrics exports are decimals. Benchmark outputs identify the comparison proxy for 37 schemes and leave unmatched results blank. Proxy alpha and tracking error depend on the supplied close series and their relationship to the official fund benchmark.

## Submission and verification

- [Final report](reports/Final_Report.pdf) and [12-slide presentation](reports/Bluestock_MF_Presentation.pptx)
- Two independent pipeline runs produced byte-identical CSVs and SQLite files. Row counts, database integrity, foreign keys and supplied SQL queries passed.
- The final PBIX loaded all four visible pages in Power BI Desktop. Selecting Axis Mutual Fund changed covered AUM from Rs. 62.74 lakh crore to Rs. 3.50 lakh crore and covered schemes from 1,522 to 95. Source refresh and drillthrough were outside the verified interactions.
- The supplied data supports educational analysis. Historical figures, proxy comparisons and simulated investor activity carry the limitations documented in the report.
