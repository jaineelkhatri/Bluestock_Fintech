.PHONY: check test load ratios report dashboard api clean
PYTHON ?= python

check:
	$(PYTHON) check_setup.py

test:
	$(PYTHON) -m pytest tests/ --html=reports/pytest_report.html --self-contained-html

load:
	$(PYTHON) src/etl/loader.py

ratios:
	$(PYTHON) src/analytics/ratios.py

report:
	$(PYTHON) -m src.reports.build_sprint5

dashboard:
	$(PYTHON) -m streamlit run src/dashboard/app.py

api:
	$(PYTHON) -m uvicorn src.api.main:app --port 8000

clean:
	$(PYTHON) -c "from pathlib import Path; [p.unlink() for d in ('src', 'tests') for p in Path(d).rglob('*.pyc')]"
