# Sprint 5 retrospective

## Deliverables

- `output/analysis_parsed.csv` contains 65 parsed source values. `parse_failures.csv` records 15 nonmatching source entries, including periods expressed as TTM or Last Year. `analysis_cagr_review.csv` records 9 differences above 5 percentage points, 23 within the threshold and 18 comparisons with insufficient matching data. The source text omits a fiscal end date, so the comparison uses the latest available ratio or price window as a reference for review.
- `output/pros_cons_generated.csv` contains 484 qualifying signals across all 92 companies. Forty-seven companies have both types. Three companies have no qualifying pro (BHEL, GODREJCP, JINDALSTEL), and 42 have no qualifying con. See `output/pros_cons_coverage.csv` for the company-by-company counts.
- `output/cashflow_intelligence.xlsx` covers all 92 companies, with a second sheet showing the allocation distribution. `distress_alerts.csv` contains 13 alerts. `pattern_changes.csv` records 48 changes between comparable periods. The existing allocation history reconciles to all 1,155 Sprint 2 company-period rows.
- `reports/tearsheets/` contains 91 two-page PDFs. JIOFIN has two profit and loss reporting years and is listed in `output/skipped_tearsheets.csv` under the brief's three-year minimum. JIOFIN appears in the portfolio and sector outputs.
- `reports/sector/` contains one PDF per supplied broad sector, for 10 reports. A separate `reports/portfolio/portfolio_summary.pdf` contains 92 pages ordered by ticker.

## Rules and data decisions

- Confidence measures rule strength. A score above 60 is required. A missing signal stays absent. Pro 11 follows the brief's written interpretation of operating leverage, with profit CAGR exceeding revenue CAGR.
- Cash-flow intelligence uses the latest available cash-flow statement. CFO quality uses five comparable same-month CFO/PAT observations. CapEx intensity follows the brief's investing-cash-flow proxy and uses positive revenue as the denominator. The direction flags use financing cash flow and same-period borrowing observations.
- The pattern distribution uses the eight standard signed cash-flow combinations. It rolls the Sprint 2 Shareholder Returns proxy into its base sign pattern for counts and retains the proxy label in the company workbook and PDFs. One company has insufficient cash-flow data.
- Tearsheet pros and cons show up to three of the highest-confidence rules per category. Missing report values display as N/A or an unavailable-data note.

## Review

For the combined submission review, open three sample tearsheets, the cash-flow intelligence workbook, and the pros and cons CSV. Record the lead's decision on signal coverage, the JIOFIN exception and the 10-versus-11 sector count. Team-lead sign-off is pending.
