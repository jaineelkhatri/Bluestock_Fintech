"""Company tearsheets, with layout bounds checked during rendering."""

from io import BytesIO
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import EngFormatter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

NAVY = "#142C47"
TEAL = "#007F76"
SLATE = "#48617A"
PLUM = "#7755A1"
RED = "#A3333C"
PAPER = "#EEF3F8"
WIDTH, HEIGHT = A4
MARGIN = 37
BODY = WIDTH - 2 * MARGIN
KPI = {
    "return_on_equity_pct": ("ROE", "%"),
    "return_on_capital_employed_pct": ("ROCE", "%"),
    "net_profit_margin_pct": ("Net profit margin", "%"),
    "debt_to_equity": ("Debt / equity", "x"),
    "revenue_cagr_5yr": ("Revenue CAGR (5Y)", "%"),
    "free_cash_flow_cr": ("Free cash flow", " cr"),
}


def format_value(value, suffix=""):
    """Format a report number or show an unavailable-value label."""
    if pd.isna(value):
        return "N/A"
    return f"{value:,.2f}{suffix}"


def paragraph(pdf, value, x, top, width, *, size=10, color=NAVY, bold=False):
    """Draw wrapped text at the given position and return its lower boundary."""
    style = ParagraphStyle(
        "wrapped",
        fontName="Helvetica-Bold" if bold else "Helvetica",
        fontSize=size,
        leading=size * 1.24,
        textColor=colors.HexColor(color),
        splitLongWords=True,
        wordWrap="LTR",
    )
    block = Paragraph(escape(str(value)), style)
    _, height = block.wrap(width, top - MARGIN)
    if top - height < MARGIN:
        raise ValueError(f"Text exceeds the page boundary: {value}")
    block.drawOn(pdf, x, top - height)
    return top - height


def frame(pdf, title, subtitle, number, document):
    """Draw the standard report header, page footer, and page number."""
    pdf.setFillColor(colors.HexColor(NAVY))
    pdf.rect(0, HEIGHT - 109, WIDTH, 109, fill=1, stroke=0)
    paragraph(
        pdf,
        document.upper(),
        MARGIN,
        HEIGHT - 23,
        BODY,
        size=9,
        color="#B7EBE4",
        bold=True,
    )
    title_bottom = paragraph(
        pdf, title, MARGIN, HEIGHT - 40, BODY, size=20, color="#FFFFFF", bold=True
    )
    paragraph(
        pdf,
        subtitle,
        MARGIN,
        min(HEIGHT - 76, title_bottom - 3),
        BODY,
        size=9,
        color="#D4E0ED",
    )
    pdf.setStrokeColor(colors.HexColor("#CDD9E4"))
    pdf.line(MARGIN, 36, WIDTH - MARGIN, 36)
    pdf.setFont("Helvetica", 8)
    pdf.setFillColor(colors.HexColor(SLATE))
    pdf.drawString(MARGIN, 23, "Nifty 100 Analytics  |  Historical project dataset")
    pdf.drawRightString(WIDTH - MARGIN, 23, str(number))


def tiles(pdf, values, top):
    """Lay out labeled KPI tiles in three columns."""
    width = (BODY - 20) / 3
    for index, (label, value) in enumerate(values):
        x = MARGIN + (index % 3) * (width + 10)
        y = top - (index // 3) * 63
        pdf.setFillColor(colors.HexColor(PAPER))
        pdf.roundRect(x, y - 53, width, 53, 7, fill=1, stroke=0)
        paragraph(pdf, label, x + 11, y - 9, width - 22, size=9, color=SLATE)
        paragraph(pdf, value, x + 11, y - 24, width - 22, size=14, bold=True)


def chart(title, height, draw):
    """Render a Matplotlib chart to an image for the PDF."""
    fig, ax = plt.subplots(figsize=(7.2, height), layout="constrained")
    try:
        ax.set_title(title, loc="left", color=NAVY, weight="bold", fontsize=11, pad=8)
        ax.tick_params(labelsize=7.5, colors=SLATE)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", linewidth=0.55, alpha=0.25, zorder=0)
        ax.set_axisbelow(True)
        draw(ax)
        buffer = BytesIO()
        fig.savefig(buffer, format="png", dpi=155)
        buffer.seek(0)
        return ImageReader(buffer)
    finally:
        plt.close(fig)


def draw_amounts(ax, data):
    """Plot revenue and net profit as grouped bars."""
    pos = np.arange(len(data))
    ax.bar(pos - 0.19, data.sales, 0.38, label="Revenue", color=TEAL)
    ax.bar(pos + 0.19, data.net_profit, 0.38, label="Net profit", color=PLUM)
    tick_years(ax, data, pos)
    ax.legend(loc="best", fontsize=7, frameon=False)


def tick_years(ax, data, pos):
    """Apply reporting year labels and compact amount formatting."""
    ax.set_xticks(pos, data.year.str[:4])
    ax.yaxis.set_major_formatter(EngFormatter(sep=""))


def draw_returns(ax, data):
    """Plot ROE and ROCE on separate axes."""
    pos = np.arange(len(data))
    second = ax.twinx()
    (a,) = ax.plot(
        pos, data.return_on_equity_pct, color=TEAL, marker="o", label="ROE (left)"
    )
    (b,) = second.plot(
        pos,
        data.return_on_capital_employed_pct,
        color=PLUM,
        marker="s",
        label="ROCE (right)",
    )
    ax.set_xticks(pos, data.year.str[:4])
    ax.set_ylabel("ROE (%)", color=TEAL, fontsize=8)
    second.set_ylabel("ROCE (%)", color=PLUM, fontsize=8)
    second.tick_params(labelsize=7.5, colors=PLUM)
    second.spines["top"].set_visible(False)
    ax.legend(handles=[a, b], loc="best", fontsize=7, frameon=False)


def draw_balance(ax, data):
    """Plot the balance-sheet composition by reporting year."""
    if data.empty:
        no_chart_data(ax)
        return
    pos = np.arange(len(data))
    positive, negative = np.zeros(len(data)), np.zeros(len(data))
    for values, label, color in [
        (data.equity_capital + data.reserves, "Equity and reserves", TEAL),
        (data.borrowings, "Borrowings", PLUM),
        (data.other_liabilities, "Other liabilities", SLATE),
    ]:
        base = np.where(values >= 0, positive, negative)
        ax.bar(pos, values, bottom=base, label=label, color=color)
        positive += np.where(values.gt(0), values, 0)
        negative += np.where(values.lt(0), values, 0)
    tick_years(ax, data, pos)
    ax.legend(loc="best", fontsize=7, frameon=False)


def no_chart_data(ax):
    """Show an unavailable-data note inside an empty chart."""
    ax.set_xticks([])
    ax.set_yticks([])
    ax.text(
        0.5,
        0.5,
        "Data unavailable",
        ha="center",
        va="center",
        transform=ax.transAxes,
        color=SLATE,
    )


def draw_cash(ax, cash):
    """Plot the latest cash-flow movements and reported net total."""
    fields = [
        "operating_activity",
        "investing_activity",
        "financing_activity",
        "net_cash_flow",
    ]
    if cash.empty or cash.iloc[-1][fields].isna().any():
        no_chart_data(ax)
        return
    flows = cash.iloc[-1][fields].astype(float).to_numpy()
    starts = np.r_[0, np.cumsum(flows[:2]), 0]
    ax.bar(
        range(4),
        flows,
        bottom=starts,
        color=[TEAL if val >= 0 else RED for val in flows[:3]] + [NAVY],
        width=0.56,
    )
    for index in range(3):
        end = starts[index] + flows[index]
        ax.hlines(end, index + 0.28, index + 0.72, color=SLATE, linewidth=0.7)
    ax.set_xticks(range(4), ["Operating", "Investing", "Financing", "Reported net"])
    ax.axhline(0, color=SLATE, linewidth=0.7)
    ax.yaxis.set_major_formatter(EngFormatter(sep=""))


def last_years(data):
    """Keep the latest available observation in each of up to ten years."""
    return (
        data.sort_values("year")
        .assign(report_year=lambda frame: frame.year.str[:4])
        .drop_duplicates("report_year", keep="last")
        .tail(10)
    )


def render(path, company, ratios, balances, cash, signals, capital):
    """Write a two-page company tearsheet."""
    annual = last_years(ratios.loc[ratios.has_pl.eq(1)])
    current = annual.iloc[-1]
    pdf = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    pdf.setTitle(f"{company.company_id} company tearsheet")
    frame(
        pdf,
        company.company_name,
        f"{company.company_id}  |  {company.sector}  |  {current.year}",
        1,
        "Company tearsheet",
    )
    tiles(
        pdf,
        [
            (name, format_value(current[key], suffix))
            for key, (name, suffix) in KPI.items()
        ],
        713,
    )
    for bottom, title, drawer in [
        (359, "Revenue and net profit (INR crore)", draw_amounts),
        (113, "Return on equity and capital employed", draw_returns),
    ]:
        pdf.drawImage(
            chart(title, 3.0, lambda ax, draw=drawer: draw(ax, annual)),
            MARGIN,
            bottom,
            width=BODY,
            height=218,
        )
    paragraph(
        pdf,
        f"{len(annual)} reporting years shown. Fiscal closing periods follow the source statements.",
        MARGIN,
        86,
        BODY,
        size=9,
        color=SLATE,
    )
    pdf.showPage()

    frame(
        pdf,
        "Cash flow and financial signals",
        f"{company.company_id}  |  {company.sector}",
        2,
        "Company tearsheet",
    )
    pdf.drawImage(
        chart(
            "Balance sheet composition (INR crore)",
            2.25,
            lambda ax: draw_balance(ax, last_years(balances)),
        ),
        MARGIN,
        539,
        width=BODY,
        height=174,
    )
    cash_period = cash.iloc[-1].year if not cash.empty else "period unavailable"
    pdf.drawImage(
        chart(
            f"Cash flow waterfall (INR crore) | {cash_period}",
            2.25,
            lambda ax: draw_cash(ax, cash),
        ),
        MARGIN,
        352,
        width=BODY,
        height=174,
    )
    top = 332
    for label, key, color in [("Pros", "pro", TEAL), ("Cons", "con", RED)]:
        top = (
            paragraph(pdf, label, MARGIN, top, BODY, size=12, color=color, bold=True)
            - 4
        )
        matches = signals.loc[signals.type.eq(key)].head(3)
        if matches.empty:
            top = (
                paragraph(
                    pdf,
                    "No qualifying signal in the available data.",
                    MARGIN + 9,
                    top,
                    BODY - 9,
                )
                - 5
            )
        for row in matches.itertuples():
            top = (
                paragraph(
                    pdf,
                    f"•  {row.text} ({row.confidence_pct}% confidence)",
                    MARGIN + 9,
                    top,
                    BODY - 9,
                )
                - 5
            )
        top -= 8
    paragraph(
        pdf, f"Capital allocation  |  {capital}", MARGIN, top, BODY, size=10, bold=True
    )
    pdf.showPage()
    pdf.save()
