# Sprint 1 data foundation review

The database build loads 10 SQLite tables and processes all 12 workbooks. The task names 11 tables and the PDF names 12 while both call for 10. The build uses the seven core tables plus sectors, stock prices and peer groups. Financial ratios and market cap are validated and exported to reference CSVs in output/. This mapping is provisional pending Sprint Lead approval.

## Reproduce the build

In PowerShell from the project root:

    .\.venv\Scripts\python.exe src/etl/loader.py
    .\.venv\Scripts\python.exe -m pytest tests/etl/ --html=reports/pytest_report.html --self-contained-html

The default build checks annual-report URL format and host. Add --check-urls for live HEAD requests or --url-status output/report_url_status.json to reproduce the supplied URL run. The URL check records non-200 responses and timeouts as warnings. It does not download the reports. Stock prices and market cap are simulated.

The live run checked 1,157 unique eligible URLs. Responses were 1,152 HTTP 403, three HTTP 404 and two HTTP 503. The 403 and 503 responses leave document availability inconclusive. The 404 responses report missing URLs for the HEAD request.

Open data/nifty100.db in Jupyter or a SQLite client. Run notebooks/exploratory_queries.sql to review the load. See output/build_summary.json and output/dq_rule_summary.csv for build and DQ results.

## Acceptance and review

| Gate | Result |
|---|---|
| Company count | 92 |
| Foreign-key check | 0 violations in the delivered SQLite database |
| Critical rejections in load audit | 787 source rows quarantined, pending owner disposition |
| ETL tests | 47 tests pass, including 40 normaliser cases |
| Manual sample | 20 values checked across BHEL, CANBK, IRCTC, LICI and TRENT, all matched the supplied Excel cells |
| Sprint sign-off | Pending Sprint Lead approval |

The 787 quarantined rows comprise 425 with unmatched company IDs alone, 13 with both unmatched company IDs and unsupported periods, 95 with unsupported periods alone, 253 superseded annual keys, and one superseded document key. Rows with duplicate keys retain the last eligible Excel row. Unparseable periods are preserved as supplied in output/quarantined_rows.csv. Unsupported periods include TTM, shortened periods and decimal labels with no defined date mapping.

| Main table | Source rows | Loaded rows |
|---|---:|---:|
| companies | 92 | 92 |
| profitandloss | 1,276 | 1,070 |
| balancesheet | 1,312 | 1,140 |
| cashflow | 1,187 | 1,056 |
| stock_prices | 5,520 | 5,520 |

The source workbooks are unchanged. Output/validation_failures.csv records every finding and the action taken. The sample worksheet cells are listed in output/sample_reconciliation.csv, and output/year_coverage.csv gives statement coverage for all 92 companies.

## Retrospective and board update

The source checksums, audit totals and reproducible sample made the load traceable. Future source releases need an approved company master, a single source-to-table mapping, and an explicit fiscal-period policy. The ABB row in the master identifies Abbott India through its name and NSE profile despite the ABB key. It requires owner verification.

Suggested board status is **In Progress**. Use the build for review, then obtain approval for the table mapping and quarantine decisions. For the zero-critical-rejection gate, obtain corrected or approved replacement inputs and rerun the audit, or get the Sprint Lead to approve a change to the gate. Record sign-off only after the owner reviews the evidence.

