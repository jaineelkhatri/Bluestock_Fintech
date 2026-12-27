# Sprint 2 — Financial Ratio Engine

The live Bluestock checklist defines the Sprint 2 acceptance threshold as at least 1,100 company-period records and no entirely empty required KPI columns. The technical checks pass. The team lead review and sign-off are pending.

## Run in Jupyter

Open [the Sprint 2 notebook](../notebooks/sprint2_financial_ratios.ipynb) and select **Python (Bluestock NIFTY 100)**. Choose **Run All** to check the outputs and run the KPI tests. The notebook rebuilds only if that option is enabled.

To build from PowerShell at the project root:

    .\.venv\Scripts\python.exe -m src.analytics.ratios
    .\.venv\Scripts\python.exe -m pytest tests/kpi -q

The command takes a read-only snapshot of Sprint 1 and writes data/nifty100_sprint2.db, which contains the Sprint 1 tables plus financial_ratios and capital_allocation. Run make ratios with the project environment to use the same entry point.

## Results

| Check | Result |
|---|---|
| Company coverage | 92 companies and 1,155 distinct delivered company-period records |
| Statement coverage | 1,041 periods have P&L, balance sheet and cash flow |
| KPI columns | 64 numeric outputs, including the 14 core columns, growth, cash flow and simulated valuation measures |
| Complete core KPI coverage | 974 periods have all 14 core values |
| Formula reconciliation | 20 checks from original Excel cells across five companies, including five five-year revenue CAGR checks. The Excel spot-check workbook independently confirms ROE and five-year revenue CAGR for all five companies |
| Integrity | Zero SQLite foreign-key violations |
| Live coverage target | Pass. 1,155 rows versus a 1,100-row minimum. All 17 expressly named KPI columns have at least one value. |
| Screener preview | Pass. 38 companies meet ROE > 15% and D/E < 1 using each company's most recent period with both ratios. |
| Tests | 49 Sprint 2 cases and 47 Sprint 1 cases passed. |
| Lead review | Pending. The notebook includes five complete company records for the demo. |

The project's bundled PDF also lists 1,184 rows in its deliverables table. There are 1,155 distinct periods in the validated statement union and zero additional valid periods in the supplied ratios reference. The live task's 1,100-row requirement passes.

Open output/ratio_build_summary.json for null counts by core KPI. The approved data and fiscal-period policy determine whether the remaining source periods can be brought into scope.

## Calculation decisions

- Statements join on exact company ID and YYYY-MM. The engine keeps periods with partial source coverage and leaves unsupported KPI cells NULL. Growth uses the same closing month and the exact lookback year. The data does not independently establish equal statement duration.
- ROE and D/E require positive equity. Interest coverage is NULL for zero interest and has a separate status field, with Debt Free used when borrowing is also zero. Banks and NBFCs are compared with their own subsector peers for ROCE, with a median displayed from two or more comparable observations. The workbook's undated ROCE is included for review.
- The cash-flow outputs follow the specification's CFO plus CFI definition of FCF and use absolute investing cash flow as the CapEx proxy. Net debt uses investments as a liquid-assets proxy because historical cash balances are absent. The cash-quality score requires five same-month periods with nonzero PAT.
- Valuation metrics use the simulated annual market-cap reference matched by company and calendar year. They are indicative and do not establish as-of valuation. The engine retains the capital allocation sign pattern separately and labels the shareholder-return heuristic as a proxy.
- Output/ratio_workbook_review.csv records the Excel cell references, formulas, calculated values and tolerances. The workbook comparisons were recalculated directly from source cells. The output does not imply approval by the Sprint Lead.

CAGR flags are stored beside their values. The D/E warning excludes Financials, the interest coverage warning is below 1.5×, and zero interest has a separate display label. The composite score uses ROE (30%), FCF (25%), ROCE (25%) and inverse D/E (20%), scaled within each reporting period using the 10th and 90th percentiles. A missing component leaves the score unavailable.

The edge-case log categorizes rows as data source issues, version differences or formula discrepancies. ROE and ROCE differences against the undated workbook snapshots are review flags. A computed ratio remains the analytics value.

## Deliverables

- data/nifty100_sprint2.db and output/financial_ratios.csv
- output/capital_allocation.csv
- output/sector_roce_notes.csv
- output/ratio_edge_cases.log
- output/ratio_workbook_review.csv and output/ratio_build_summary.json
- reports/sprint2_formula_spotchecks.xlsx and output/sprint2_screener_preview.csv
- tests/kpi/test_ratios.py and notebooks/sprint2_financial_ratios.ipynb

## Retrospective

Exact month joins and raw-cell checks made the engine reproducible. The delivered snapshot still uses the Sprint 1 approved-for-review rows. Record the Sprint 2 team lead sign-off after the demo and note the PDF row target discrepancy.

