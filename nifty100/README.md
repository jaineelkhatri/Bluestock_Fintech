# Bluestock NIFTY 100

Day 01 environment for Sprint 1. This folder contains byte-for-byte source copies.
The original archive member names and checksums are in data/source_manifest.csv.

## Day 01 checks in PowerShell

    .\.venv\Scripts\python.exe .\check_setup.py
    .\.venv\Scripts\python.exe -m pip check

In Jupyter, select **Python (Bluestock NIFTY 100)**. With GNU Make, use
make check PYTHON=.venv/Scripts/python.exe. The other Make targets document
commands for modules and tests scheduled later.

## Decisions before the loader and schema

- Confirm the Sprint 1 table list and the destination for all 12 workbooks.
  The PDF says 10 tables, names 12 on page 19, and schedules ratios in Sprint 2.
- Confirm the 92-company master and treatment of the 438 unmatched child rows.
  Cross-check the identity of ABB.
- Confirm accepted row counts and the handling of repeated period keys, unusual
  period labels, and missing required values. The detailed DQ section lists 16 rules.
- The direct requirements are proposed from the PDF. The Jupyter requirements
  add the kernel and the HTML test report package. The lock records the versions
  installed and verified on Windows.

## Sprint 1 build and review

See [the Sprint 1 review](reports/sprint1_review.md) for build commands, audit results, and the sign-off decision.

## Sprint 1 in Jupyter

Open [Sprint 1 Data Foundation](notebooks/sprint1_data_foundation.ipynb), select **Python (Bluestock NIFTY 100)**, and choose **Run All**. The notebook uses the delivered database and reports by default. Enable the rebuild option in the load cell to regenerate them.

### Python files as Jupyter notebooks

- [Environment check](notebooks/python/check_setup.ipynb)
- [Normaliser](notebooks/python/normaliser.ipynb)
- [Validator](notebooks/python/validator.ipynb)
- [SQLite loader](notebooks/python/loader.ipynb)
- [Normaliser tests](notebooks/python/test_normaliser.ipynb)
- [Loader tests](notebooks/python/test_loader.ipynb)

Use the Bluestock NIFTY 100 kernel and choose **Run All**. The loader notebook builds a temporary database. The test notebooks run the matching Python test files.

## Sprint 2

Open [Sprint 2 Financial Ratios](notebooks/sprint2_financial_ratios.ipynb) in the Bluestock kernel. See the [Sprint 2 review](reports/sprint2_retro.md) for commands, formulas and acceptance results.
