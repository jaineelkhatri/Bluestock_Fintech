"""Sector KPI summaries and the portfolio one-page-per-company report."""

from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from src.analytics.cagr import previous_period
from src.reports.tearsheet import (
    A4,
    BODY,
    HEIGHT,
    KPI,
    MARGIN,
    NAVY,
    PAPER,
    RED,
    SLATE,
    TEAL,
    format_value,
    frame,
    paragraph,
    tiles,
)

SECTOR_KPI = {**KPI, "sales": ("Revenue", " cr"), "net_profit": ("Net profit", " cr")}


def render_sector(path, sector, members):
    """Render a sector summary and its company metric tables."""
    pdf = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    pdf.setTitle(f"{sector} sector summary")
    frame(
        pdf,
        sector,
        f"{len(members)} companies  |  Latest available fiscal period per company",
        1,
        "Sector report",
    )
    paragraph(pdf, "Sector median KPIs", MARGIN, HEIGHT - 129, BODY, size=13, bold=True)
    tiles(
        pdf,
        [
            (label, format_value(members[key].median(), suffix))
            for key, (label, suffix) in SECTOR_KPI.items()
        ],
        HEIGHT - 155,
    )
    paragraph(
        pdf,
        "Amounts are in INR crore. Medians exclude unavailable values.",
        MARGIN,
        HEIGHT - 358,
        BODY,
        size=9,
        color=SLATE,
    )
    pdf.showPage()

    cols = [
        "Company",
        "ROE %",
        "ROCE %",
        "Margin %",
        "D/E",
        "Sales CAGR %",
        "FCF cr",
        "Revenue cr",
        "Profit cr",
    ]
    widths = [92, 44, 44, 48, 36, 62, 59, 67, BODY - 452]
    cell = ParagraphStyle(
        "sector_table",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        splitLongWords=True,
    )
    header = ParagraphStyle(
        "sector_header", parent=cell, textColor=colors.white, fontName="Helvetica-Bold"
    )
    rows = [[Paragraph(name, header) for name in cols]]
    for _, row in members.sort_values("company_id").iterrows():
        label = Paragraph(
            f"<b>{escape(row.company_id)}</b><br/>{escape(row.company_name)}", cell
        )
        rows.append(
            [label, *[Paragraph(format_value(row[key]), cell) for key in SECTOR_KPI]]
        )
    number = 2
    while len(rows) > 1:
        frame(
            pdf,
            sector,
            "Company metrics  |  Latest available fiscal period",
            number,
            "Sector report",
        )
        tab = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        tab.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor(PAPER)],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        available = HEIGHT - 174
        parts = tab.split(BODY, available)
        if not parts:
            raise ValueError(f"Company table cannot fit on a page: {sector}")
        first = parts[0]
        _, height = first.wrap(BODY, available)
        first.drawOn(pdf, MARGIN, HEIGHT - 121 - height)
        consumed = first._nrows - 1
        rows = [rows[0], *rows[1 + consumed :]]
        pdf.showPage()
        number += 1
    pdf.save()


def trend(current, prior, direction):
    """Classify the year-over-year change using a two-percent flat band."""
    if pd.isna(current) or pd.isna(prior):
        return "N/A"
    if current == prior:
        return "Flat"
    if prior != 0 and abs((current - prior) / prior) <= 0.02:
        return "Flat"
    return "Improved" if (current - prior) * direction > 0 else "Declined"


def marker(pdf, x, y, state):
    """Draw the arrow corresponding to a known trend direction."""
    vectors = {
        "Improved": (0, 1, TEAL),
        "Declined": (0, -1, RED),
        "Flat": (1, 0, SLATE),
    }
    if state not in vectors:
        return
    dx, dy, color = vectors[state]
    pdf.setStrokeColor(colors.HexColor(color))
    pdf.setLineWidth(1.4)
    pdf.line(x - dx * 5, y - dy * 5, x + dx * 5, y + dy * 5)
    for side in (-1, 1):
        pdf.line(x + dx * 5, y + dy * 5, x + dx - dy * side * 4, y + dy + dx * side * 4)


def render_portfolio(path, companies, latest, ratios):
    """Write one portfolio summary page per company in ticker order."""
    pdf = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    pdf.setTitle("Nifty 100 portfolio summary")
    indexed = ratios.set_index(["company_id", "year"])
    latest = latest.set_index("company_id")
    for number, company in enumerate(
        companies.sort_values("company_id").itertuples(), 1
    ):
        current = latest.loc[company.company_id]
        prior = indexed.reindex(
            [(company.company_id, previous_period(current.year, 1))]
        ).iloc[0]
        frame(
            pdf,
            company.company_name,
            f"{company.company_id}  |  {company.sector}  |  {current.year}",
            number,
            "Portfolio summary",
        )
        tiles(
            pdf,
            [
                (label, format_value(current[key], suffix))
                for key, (label, suffix) in KPI.items()
            ],
            HEIGHT - 148,
        )
        y = (
            paragraph(
                pdf,
                "Change from the same fiscal month one year earlier",
                MARGIN,
                HEIGHT - 303,
                BODY,
                size=13,
                bold=True,
            )
            - 18
        )
        for key, (label, suffix) in KPI.items():
            state = trend(
                current[key], prior[key], -1 if key == "debt_to_equity" else 1
            )
            paragraph(pdf, label, MARGIN + 4, y, 183)
            paragraph(
                pdf, format_value(prior[key], suffix), MARGIN + 193, y, 102, color=SLATE
            )
            marker(pdf, MARGIN + 314, y - 5, state)
            paragraph(pdf, state, MARGIN + 330, y, 108, color=SLATE)
            y -= 27
        paragraph(
            pdf,
            "Prior-year values are shown in the change table. Changes within 2% are flat. Lower D/E is treated as improvement.",
            MARGIN,
            y - 9,
            BODY,
            size=9,
            color=SLATE,
        )
        pdf.showPage()
    pdf.save()
