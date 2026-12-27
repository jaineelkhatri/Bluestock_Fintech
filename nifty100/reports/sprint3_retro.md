# Sprint 3 review · Screener and peer comparison

The six screens ran against all 92 companies. The latest P&L period is March 2024 for 91 companies and September 2024 for one. The reports use simulated valuation and yield inputs from Sprint 2. Amounts are in crore. A blank cell indicates an unavailable metric.

| Preset | Matches | Target of 5–50 |
|---|---:|---|
| Quality Compounder | 18 | Pass |
| Value Pick | 2 | Below target |
| Growth Accelerator | 9 | Pass |
| Dividend Champion | 30 | Pass |
| Debt-Free Blue Chip | 2 | Below target |
| Turnaround Watch | 31 | Pass |

### Quality Compounder spot check

| Company | ROE % | D/E | Free cash flow, crore | Five-year sales CAGR % |
|---|---:|---:|---:|---:|
| INDIGO | 892.57 | 0.019 | 9,424 | 19.31 |
| ADANIPOWER | 48.28 | 0.802 | 17,651 | 16.09 |
| ASIANPAINT | 29.68 | 0.132 | 3,556 | 13.03 |
| PIDILITIND | 20.78 | 0.045 | 955 | 11.84 |
| IRCTC | 34.40 | 0.019 | 667 | 17.96 |

Each passes ROE >15%, D/E <1, positive free cash flow and five-year revenue CAGR >10%. INDIGO's reported ROE is an outlier. Sector P90 clipping limits its contribution to the score.

### Rankings and coverage

The historical database has 7,060 company-period-metric records across 11 groups and 10 metrics. Of these, 5,585 have a rank. The historical ranks compare companies reporting in the same period. The Excel report compares the latest observation for each member and shows the period beside its name. TCS leads IT Services on ROE at 50.94%, and NESTLEIND leads FMCG at 117.75%. Both have a percentile of 100%.

The chart set covers 56 peer members and 36 companies without a group. The latter compare their composite with the 92-company universe average. Missing observations produce gaps. A Debt Free ICR label receives the highest coverage score and ranks as infinite for comparisons. Its numeric source value can remain blank.

### Scoring decisions

Sector-relative scores use the brief's weights and P10/P90 scaling. A constant observed metric receives the midpoint. Missing components are excluded and available weights rescaled to 100. The screener shows the available weight for each company. D/E and lower valuation multiples are ranked in descending order of preference for smaller values. Tied values share the SQL-style minimum rank. The Turnaround filter compares D/E with the same month one year earlier.

### Review status

All 113 tests passed, including 14 individual DQ rule checks. Review both Excel files with the team lead. Two strict presets fall short of the minimum match count. Record a lead decision on the exceptions or approved changes to inputs or thresholds, rerun if changed, and obtain review sign-off.

### Preset decisions for sign-off

The published definitions return two matches each. The team lead can approve the two count exceptions or approve revised definitions. The following candidate rules were tested on all 92 companies.

| Preset | Candidate change | Verified matches |
|---|---|---|
| Value Pick | Raise the strict price-to-book cap from 3.0 to 5.5. | COALINDIA, TCS, ITC, ONGC, RELIANCE |
| Debt-Free Blue Chip | Rename to Low-Debt Blue Chip and use D/E <0.02. The existing maximum D/E rule excludes Financials. Keep ROE >12% and sales >5,000 crore. | INDIGO, ITC, SIEMENS, MARUTI, BOSCHLTD |

Only three companies in the universe have exactly zero D/E. LICI and SBILIFE pass the remaining Debt-Free requirements. JIOFIN falls below both the ROE and sales cutoffs. The current data therefore cannot produce five matches under an exact zero-debt definition.

For the demo, show the six preset counts and the top five Quality Compounders in the Jupyter notebook, then open IT Services and FMCG in the peer workbook and confirm the ROE leaders. Record the decision on both presets and obtain team-lead sign-off.
