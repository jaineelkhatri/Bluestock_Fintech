"""Sprint 1 data quality checks and per-row decisions."""

from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from urllib.parse import urlsplit

import requests

try:
    from .normaliser import normalize_ticker, normalize_year
except ImportError:
    from normaliser import normalize_ticker, normalize_year


SEVERITIES = {
    "DQ-01": "CRITICAL",
    "DQ-02": "CRITICAL",
    "DQ-03": "CRITICAL",
    "DQ-04": "WARNING",
    "DQ-05": "WARNING",
    "DQ-06": "WARNING",
    "DQ-07": "CRITICAL",
    "DQ-08": "CRITICAL",
    "DQ-09": "WARNING",
    "DQ-10": "WARNING",
    "DQ-11": "WARNING",
    "DQ-12": "WARNING",
    "DQ-13": "WARNING",
    "DQ-14": "WARNING",
    "DQ-15": "INFO",
    "DQ-16": "WARNING",
    "SCHEMA": "WARNING",
    "KEY": "CRITICAL",
}
STATEMENTS = ("profitandloss", "balancesheet", "cashflow")
ANNUAL = (*STATEMENTS, "financial_ratios")
BANK_SUBSECTORS = {"private banks", "public sector banks", "public banks"}
REPORT_HOSTS = {
    "www.bseindia.com",
    "bseindia.com",
    "licindia.in",
    "archives.nseindia.com",
    "www.infosys.com",
    "www.kotak.com",
}


@dataclass
class SourceRow:
    excel_row: int
    values: dict


@dataclass
class Finding:
    rule_id: str
    severity: str
    table: str
    source_row: int | None
    source_id: object
    company_id: object
    year: object
    field: str
    issue: str
    action: str


@dataclass
class Rejection:
    table: str
    source_row: int
    source_id: object
    reason: str
    source_values: dict


def is_report_url(value: object) -> bool:
    """Check whether a URL uses an approved report host and scheme."""
    if not isinstance(value, str):
        return False
    try:
        url = urlsplit(value.strip())
        return bool(
            url.scheme in {"http", "https"}
            and url.hostname in REPORT_HOSTS
            and url.username is None
            and url.password is None
            and url.port in {None, 80, 443}
        )
    except ValueError:
        return False


def probe_report(url: str) -> int | None:
    """Make a bounded HEAD request to an approved workbook URL."""
    if not is_report_url(url):
        return None
    try:
        response = requests.head(url, timeout=(3, 4), allow_redirects=False)
        return response.status_code
    except requests.RequestException:
        return None


def check_report_urls(values: Iterable[object]) -> dict[str, int | None]:
    """Check the recorded candidates with bounded HTTP HEAD requests."""
    urls = sorted({value.strip() for value in values if is_report_url(value)})
    with ThreadPoolExecutor(max_workers=12) as pool:
        return dict(zip(urls, pool.map(probe_report, urls)))


class Validator:
    def __init__(self, url_status: dict[str, int | None] | None = None) -> None:
        self.url_status = url_status
        self.findings: list[Finding] = []
        self.rejected: list[Rejection] = []

    def add(
        self,
        rule: str,
        table: str,
        row: SourceRow,
        field: str,
        issue: str,
        action: str = "retained for review",
    ) -> None:
        """Record a validation finding with source row context."""
        values = row.values
        self.findings.append(
            Finding(
                rule,
                SEVERITIES[rule],
                table,
                row.excel_row,
                values.get("id"),
                values.get(
                    "company_id", values.get("id") if table == "companies" else None
                ),
                values.get("year", values.get("Year")),
                field,
                issue,
                action,
            )
        )

    def validate(
        self,
        table: str,
        source: list[SourceRow],
        companies: set[str],
        bank_ids: set[str],
    ) -> list[dict]:
        """Normalize and validate source records before insertion."""
        by_key: dict[tuple, tuple[SourceRow, dict]] = {}
        ids: set[object] = set()
        ticker_field = "id" if table == "companies" else "company_id"

        for row in source:
            values = row.values.copy()
            failures = []
            try:
                values[ticker_field] = normalize_ticker(values[ticker_field])
            except ValueError as error:
                self.add("DQ-08", table, row, ticker_field, str(error), "quarantined")
                failures.append("DQ-08")

            if (
                table != "companies"
                and "DQ-08" not in failures
                and values["company_id"] not in companies
            ):
                self.add(
                    "DQ-03",
                    table,
                    row,
                    "company_id",
                    "Company absent from master",
                    "quarantined",
                )
                failures.append("DQ-03")

            if table in ANNUAL:
                try:
                    values["year"] = normalize_year(values["year"])
                except ValueError as error:
                    self.add("DQ-07", table, row, "year", str(error), "quarantined")
                    failures.append("DQ-07")

            self.check_values(table, row, values, bank_ids)
            if failures:
                self.reject(table, row, ", ".join(failures))
                continue

            row_id = values["id"]
            if table != "companies":
                try:
                    row_id = int(str(row_id))
                except (ValueError, TypeError):
                    self.add(
                        "KEY",
                        table,
                        row,
                        "id",
                        "Expected integer source ID",
                        "quarantined",
                    )
                    self.reject(table, row, "KEY")
                    continue
                values["id"] = row_id

            key = self.key(table, values)
            if table == "companies" and key in by_key:
                self.add(
                    "DQ-01",
                    table,
                    row,
                    "id",
                    "Duplicate master company ID",
                    "load halted",
                )
                raise ValueError(f"Duplicate company master ID: {row_id}")
            if row_id in ids:
                self.add(
                    "KEY", table, row, "id", "Repeated source row ID", "quarantined"
                )
                self.reject(table, row, "KEY")
                continue
            ids.add(row_id)

            previous = by_key.get(key)
            if previous:
                rule = "DQ-02" if table in ANNUAL else "KEY"
                prior_row, _ = previous
                self.add(
                    rule,
                    table,
                    prior_row,
                    "key",
                    f"Duplicate key {key!r}; kept Excel row {row.excel_row}",
                    "quarantined",
                )
                self.reject(table, prior_row, rule)
            by_key[key] = (row, values)

        return [values for _, values in by_key.values()]

    def reject(self, table: str, row: SourceRow, reason: str) -> None:
        """Retain the source row and reason for the quarantine audit."""
        self.rejected.append(
            Rejection(table, row.excel_row, row.values["id"], reason, row.values)
        )

    @staticmethod
    def key(table: str, values: dict) -> tuple:
        """Return the business key used to detect duplicate rows."""
        fields = {
            "companies": ("id",),
            "documents": ("company_id", "Year"),
            "sectors": ("company_id",),
            "stock_prices": ("company_id", "date"),
            "market_cap": ("company_id", "year"),
            "peer_groups": ("peer_group_name", "company_id"),
        }
        columns = (
            ("company_id", "year") if table in ANNUAL else fields.get(table, ("id",))
        )
        return tuple(values[column] for column in columns)

    def check_values(
        self, table: str, row: SourceRow, values: dict, bank_ids: set[str]
    ) -> None:
        """Run table-specific checks and apply permitted corrections."""

        def report(
            rule: str, field: str, message: str, action: str = "retained for review"
        ) -> None:
            self.add(rule, table, row, field, message, action)

        required = {
            "companies": ("face_value",),
            "profitandloss": ("operating_profit", "opm_percentage"),
            "cashflow": (
                "operating_activity",
                "investing_activity",
                "financing_activity",
                "net_cash_flow",
            ),
        }
        for field in required.get(table, ()):
            if values[field] is None:
                report("SCHEMA", field, "Source value is blank; retained as NULL")

        if table == "companies":
            values["company_name"] = values["company_name"].strip()
        elif table == "balancesheet":
            assets, liabilities = values["total_assets"], values["total_liabilities"]
            if not assets or abs(assets - liabilities) / abs(assets) >= 0.01:
                report(
                    "DQ-04",
                    "total_assets",
                    f"Balance difference {assets - liabilities}; expected <1%",
                )
            if assets != liabilities:
                report(
                    "DQ-15",
                    "total_liabilities",
                    f"Strict balance difference {assets - liabilities}",
                )
            if values["fixed_assets"] < 0:
                report(
                    "DQ-10",
                    "fixed_assets",
                    f"Negative value {values['fixed_assets']}",
                    "replaced with zero",
                )
                values["fixed_assets"] = 0
        elif table == "profitandloss":
            sales = values["sales"]
            profit, margin = values["operating_profit"], values["opm_percentage"]
            if sales and profit is not None and margin is not None:
                expected = profit * 100 / sales
                if abs(margin - expected) >= 1:
                    report(
                        "DQ-05",
                        "opm_percentage",
                        f"Source {margin}; calculated {expected:.3f}",
                    )
            if sales <= 0 and values["company_id"] not in bank_ids:
                report("DQ-06", "sales", f"Non-bank sales are {sales}")
            tax, dividend, eps = (
                values[name] for name in ("tax_percentage", "dividend_payout", "eps")
            )
            if tax is not None and not 0 <= tax <= 60:
                report("DQ-11", "tax_percentage", f"Tax rate {tax} is outside 0–60%")
            if dividend is not None and dividend > 200:
                report(
                    "DQ-12",
                    "dividend_payout",
                    f"Dividend payout {dividend} exceeds 200%",
                )
            if values["net_profit"] > 0 and (eps is None or eps <= 0):
                report("DQ-14", "eps", f"EPS {eps!r} with positive net profit")
        elif table == "cashflow":
            parts = [
                values[name]
                for name in (
                    "operating_activity",
                    "investing_activity",
                    "financing_activity",
                )
            ]
            source_net = values["net_cash_flow"]
            if (
                source_net is not None
                and None not in parts
                and abs(sum(parts) - source_net) > 10
            ):
                report(
                    "DQ-09",
                    "net_cash_flow",
                    f"Source {source_net}; components total {sum(parts)}",
                    "recalculated",
                )
                values["net_cash_flow"] = sum(parts)
        elif table == "documents":
            url = values["Annual_Report"]
            if not is_report_url(url):
                report(
                    "DQ-13",
                    "Annual_Report",
                    "Missing, malformed, or unsupported report URL",
                )
            elif self.url_status is not None:
                status = self.url_status[url.strip()]
                if status != 200:
                    outcome = (
                        "HEAD returned no response"
                        if status is None
                        else f"HEAD returned HTTP {status}"
                    )
                    report("DQ-13", "Annual_Report", outcome)

    def check_coverage(
        self, companies: set[str], data: dict[str, list[dict]]
    ) -> list[dict]:
        """Count distinct financial years per company and flag short histories."""
        years = {
            table: {company: set() for company in companies} for table in STATEMENTS
        }
        for table in STATEMENTS:
            for values in data[table]:
                years[table][values["company_id"]].add(values["year"][:4])

        coverage = []
        for company in sorted(companies):
            counts = {
                f"{table}_years": len(years[table][company]) for table in STATEMENTS
            }
            coverage.append({"company_id": company, **counts})
            for column, count in counts.items():
                if count < 5:
                    self.findings.append(
                        Finding(
                            "DQ-16",
                            "WARNING",
                            column.removesuffix("_years"),
                            None,
                            None,
                            company,
                            None,
                            "year",
                            f"{count} distinct financial years; expected at least 5",
                            "flagged for review",
                        )
                    )
        return coverage
