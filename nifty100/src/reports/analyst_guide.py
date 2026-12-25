"""Write the illustrated-by-example analyst workflow guide."""

from reportlab.pdfgen import canvas

from src.reports.tearsheet import (
    A4,
    BODY,
    HEIGHT,
    MARGIN,
    SLATE,
    TEAL,
    frame,
    paragraph,
)
from src.screener.engine import ROOT

TOPICS = [
    (
        "Get started",
        [
            (
                "Open the dashboard",
                "Run the Streamlit command from the nifty100 project folder. Keep that terminal open and visit http://localhost:8501. The eight screens appear in the left sidebar.",
            ),
            (
                "Read the data context",
                "Financial statements come from the supplied workbooks. Market-cap, market multiple, dividend-yield and stock-price reference inputs are simulated. Monetary values are in INR crore unless a metric is explicitly per share.",
            ),
            (
                "Start the dashboard",
                r".\.venv\Scripts\python.exe -m streamlit run src/dashboard/app.py --server.port 8501",
            ),
            (
                "Check what is missing",
                "N/A indicates an unavailable value or an unsupported calculation. Review fiscal closing months, cash-flow coverage and data notes before comparing companies.",
            ),
        ],
    ),
    (
        "Overview and reporting years",
        [
            (
                "Change the reporting year",
                "Choose 2019 through 2024 in the sidebar. The six KPI tiles and sector donut update to use that year's latest available profit and loss observation per company.",
            ),
            (
                "Read the coverage count",
                "The total counts companies with a profit and loss record for that year. The supplied sectors are shown by their source labels. Company coverage can vary by year.",
            ),
            (
                "Inspect the quality ranking",
                "The top-five table ranks companies by the Sprint 3 sector-relative score. Missing score components reduce coverage. Score inputs include profitability, cash quality, growth and leverage.",
            ),
        ],
    ),
    (
        "Company profile",
        [
            (
                "Find a ticker",
                "Type part of the company name or the NSE ticker. Choose the company from the dropdown. A friendly message is shown if the query has no matches.",
            ),
            (
                "Read the current snapshot",
                "The profile card gives the company description and sector. The six tiles use its latest available profit and loss period. The valuation caption uses the latest historical reference figures.",
            ),
            (
                "Read the historical charts",
                "Inspect the revenue and net profit bars together. In the returns chart, read ROE from the left scale and ROCE from the right. A note identifies a company with fewer than ten reporting years.",
            ),
        ],
    ),
    (
        "Screener presets",
        [
            (
                "Apply a preset",
                "Select Quality Compounder, Value Pick, Growth Accelerator, Dividend Champion, Debt-Free Blue Chip, or Turnaround Watch. Active sliders move to the preset thresholds.",
            ),
            (
                "Interpret exact-match rules",
                "The Debt-Free preset uses D/E equal to zero. Turnaround uses positive free cash flow, three-year revenue growth, and a decline in D/E from the same fiscal month in the preceding year.",
            ),
            (
                "Read the result count",
                "The count reflects the applied rules on the latest 92-company dataset. Value Pick and Debt-Free Blue Chip are below the sprint's five-match target on the supplied data.",
            ),
        ],
    ),
    (
        "Custom screening and CSV",
        [
            (
                "Enable a threshold",
                "Select a checkbox beside the metric and adjust its slider. Thresholds can combine profitability, free cash flow, growth, valuation and coverage. Financials are excluded when applying a maximum D/E threshold.",
            ),
            (
                "Read the results",
                "Results are ordered by the composite quality score. A Debt Free interest-coverage label passes a minimum coverage threshold. Missing inputs fail a filter that needs the value.",
            ),
            (
                "Download the table",
                "Click Download results CSV. The file contains all visible columns with headers and matching companies in ranking order. Clear filters to return to the full universe.",
            ),
            (
                "Use the live API",
                "When FastAPI is running, enable Use local FastAPI server in the sidebar. Look for Data source: FastAPI above the results. A local fallback is available if the server cannot be reached.",
            ),
        ],
    ),
    (
        "Peer comparison",
        [
            (
                "Select a group and company",
                "Choose one of the eleven supplied peer groups. Then select a member. The chart shows eight company percentiles and the dashed peer average.",
            ),
            (
                "Read the axes",
                "Percentiles compare companies within the displayed group. Lower D/E ranks higher. Larger values rank higher for the other selected metrics. Missing values leave a gap.",
            ),
            (
                "Find the benchmark",
                "The amber row identifies the source benchmark. Use the fiscal period displayed beside each company when comparing results. The API returns an empty group list when a ticker has no peer assignment.",
            ),
        ],
    ),
    (
        "Trend analysis",
        [
            (
                "Select measures",
                "Choose a company and up to three metrics. The chart uses up to ten available reporting years and shows each metric's units in the legend.",
            ),
            (
                "Read the YoY labels",
                "A label compares with the same fiscal closing month a year earlier. A zero or unavailable prior value leaves the label blank. Compare metrics with similar units when overlaying.",
            ),
            (
                "Check for gaps",
                "Recent entrants can have shorter histories. A gap represents unavailable data. Review the period and statement coverage before interpreting the slope.",
            ),
        ],
    ),
    (
        "Sector and capital views",
        [
            (
                "Explore a sector",
                "Select a source sector to view the revenue versus ROE bubble chart. Bubble size represents market cap. Colour identifies the sub-sector.",
            ),
            (
                "Compare the medians",
                "Read the sector median bar chart alongside the bubble plot. The chart notes how many companies have all three bubble inputs.",
            ),
            (
                "Drill into capital allocation",
                "Open Capital Allocation and click a treemap pattern to expand its member tiles. Use the pattern dropdown to show its company table. Unclassified cash flow is called out in its own group.",
            ),
        ],
    ),
    (
        "Annual reports and tearsheets",
        [
            (
                "Open an annual report",
                "Search for the company and open the link by year. Report unavailable marks an invalid link or recorded HTTP 404. A status note identifies links whose availability could not be confirmed.",
            ),
            (
                "Read the PDF tearsheet",
                "Page one shows profitability tiles and trends in revenue, profit and returns. Page two shows the balance-sheet composition, cash-flow waterfall and the strongest rule-generated signals.",
            ),
            (
                "Rebuild the PDF set",
                r".\.venv\Scripts\python.exe -m src.reports.build_sprint5",
            ),
            (
                "Check report coverage",
                "JIOFIN has two profit and loss reporting years and is skipped under the three-year rule. It appears in the portfolio PDF. The sector report count follows the ten sectors supplied.",
            ),
        ],
    ),
    (
        "Use the API and its docs",
        [
            (
                "Launch FastAPI",
                r".\.venv\Scripts\python.exe -m uvicorn src.api.main:app --port 8000",
            ),
            (
                "Open Swagger UI",
                "Go to http://localhost:8000/docs. Expand an endpoint, choose Try it out, and execute. Import docs/openapi.json or docs/postman_collection.json into Postman for repeatable requests.",
            ),
            ("Check the installation", "curl.exe http://localhost:8000/api/v1/health"),
            ("Get a company", "curl.exe http://localhost:8000/api/v1/companies/TCS"),
            (
                "Get a single year's ratios",
                'curl.exe "http://localhost:8000/api/v1/companies/TCS/ratios?year=2024-03"',
            ),
        ],
    ),
    (
        "API screening and files",
        [
            (
                "Apply simple thresholds",
                'curl.exe "http://localhost:8000/api/v1/screener?min_roe=15&max_de=1"',
            ),
            (
                "Run the exact preset",
                'curl.exe "http://localhost:8000/api/v1/screener?preset=Quality%20Compounder"',
            ),
            (
                "Read statement periods",
                'curl.exe "http://localhost:8000/api/v1/companies/TCS/pl?from_year=2021-03&to_year=2024-03"',
            ),
            (
                "Download a PDF",
                "curl.exe -o TCS_tearsheet.pdf http://localhost:8000/api/v1/companies/TCS/tearsheet",
            ),
            (
                "Read errors",
                "An unknown ticker, sector or peer group returns 404. Invalid screener numbers return 400. Date parameters expect a valid YYYY-MM value.",
            ),
        ],
    ),
    (
        "Clustering and troubleshooting",
        [
            (
                "Read cluster assignments",
                "Open output/cluster_labels.csv. Five standardized financial inputs drive the KMeans model. Missing features use sector medians with a universe median fallback.",
            ),
            (
                "Keep clusters in context",
                "An assignment describes resemblance to the company's cluster centre. Small clusters reflect outliers in the input data. Review cluster profiles, outliers and the correlation heatmap before drawing conclusions.",
            ),
            (
                "If a server will not start",
                "Check whether its port is already in use. Open the existing localhost page or stop your own old terminal session with Ctrl+C. Keep both terminals running for API-assisted screening.",
            ),
            (
                "If imports fail",
                "Open the project folder, use its .venv interpreter and install requirements-lock.txt in that environment. Run python -m pytest to verify the local project.",
            ),
        ],
    ),
]


def build_guide(path):
    """Create the twelve-page dashboard and API quick-reference guide."""
    pdf = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    pdf.setTitle("Nifty 100 Analyst Guide")
    for page, (topic, sections) in enumerate(TOPICS, 1):
        frame(
            pdf,
            topic,
            f"Dashboard and API workflows  |  Section {page} of {len(TOPICS)}",
            page,
            "Analyst guide",
        )
        top = HEIGHT - 142
        for name, text in sections:
            top = (
                paragraph(pdf, name, MARGIN, top, BODY, size=13, color=TEAL, bold=True)
                - 8
            )
            top = paragraph(pdf, text, MARGIN, top, BODY, size=11, color=SLATE) - 29
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    build_guide(ROOT / "docs/analyst_guide.pdf")
