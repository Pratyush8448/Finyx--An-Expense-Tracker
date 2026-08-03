"""
app/services/pdf_service.py

Generates the multi-page Fynix "Financial Summary Report" PDF from the
dictionary returned by ReportService.generate(). This module does not
touch models or ReportService — it only reads from the `report` dict
(and, defensively, from attribute-style sub-objects inside it — see
the `_get()` note below).

Assumed `report` shape (adjust key names here if ReportService differs):

    report = {
        "user_name": "Jane Doe",                 # optional
        "health_score": {"score": 92, "rating": "Excellent"},
        "summary": {
            "total_income": 50000.0,
            "total_expense": 32000.0,
            "net_savings": 18000.0,
            "transactions": 47,
            "savings_rate": 36.0,                # optional
            "expense_ratio": 64.0,                # optional
            "avg_daily_spending": 1032.25,        # optional
        },
        "budget_analysis": [
            {"category": "Groceries", "budget": 6000, "spent": 5200,
             "remaining": 800, "usage": 86.6, "status": "Near Limit"},
            ...
        ],
        "income_summary": [
            {"date": ..., "source": "Salary", "category": {"name": "Salary"},
             "notes": "...", "amount": 50000.0},
            ...
        ],
        "expense_summary": [
            {"expense_date": ..., "category": {"name": "Food"},
             "merchant": "Zomato", "payment_method": {"value": "UPI"},
             "notes": "...", "amount": 450.0},
            ...
        ],
        "spending_analysis": {
            "highest_spending_day": "...",
            "highest_spending_category": "...",
            "largest_expense": ...,
            "smallest_expense": ...,
            "average_expense": ...,
            "budget_used": ...,
        },
    }

Income/expense rows may be dicts OR lightweight objects with attributes
(e.g. SQLAlchemy rows) — `_get()` below handles both transparently, and
`category.name` / `payment_method.value` style nested access is handled
by `_nested()`.
"""

from datetime import datetime
from io import BytesIO
from functools import partial

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Flowable,
    KeepTogether,
)


# ============================================================================
# FONTS
# ----------------------------------------------------------------------------
# Spec requires Helvetica / Helvetica-Bold AND a ₹ currency symbol. The
# built-in Base-14 Helvetica does not contain the ₹ (U+20B9) glyph — it
# renders as a missing-glyph box. DejaVu Sans is metrically Helvetica-like
# and does contain ₹, so we register it *under the names* "Helvetica" and
# "Helvetica-Bold". Every style in this file keeps saying "Helvetica" as
# instructed; ReportLab just resolves it to the embedded font at draw time.
# If the TTFs aren't present at runtime we fall back to real Base-14
# Helvetica and swap the currency symbol to "Rs." so nothing crashes or
# renders a broken glyph.
# ============================================================================

import os

RUPEE = "\u20b9"
_FONT_REGULAR = "Helvetica"
_FONT_BOLD = "Helvetica-Bold"
CURRENCY_SYMBOL = RUPEE

# Fonts are bundled alongside this file at app/services/fonts/. Copy the
# two .ttf files shipped with this deliverable into that folder (or update
# _FONT_DIR below to wherever you place them in your project).
_FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_REGULAR_TTF = os.path.join(_FONT_DIR, "DejaVuSans.ttf")
_BOLD_TTF = os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf")

try:
    if not (os.path.isfile(_REGULAR_TTF) and os.path.isfile(_BOLD_TTF)):
        raise FileNotFoundError(
            f"DejaVuSans TTFs not found in {_FONT_DIR}. "
            "Copy DejaVuSans.ttf and DejaVuSans-Bold.ttf there to enable the "
            "rupee symbol; falling back to Rs. and Base-14 Helvetica."
        )
    pdfmetrics.registerFont(TTFont(_FONT_REGULAR, _REGULAR_TTF))
    pdfmetrics.registerFont(TTFont(_FONT_BOLD, _BOLD_TTF))
except Exception:
    # Fall back to Base-14 Helvetica (always available) and a safe symbol.
    CURRENCY_SYMBOL = "Rs."


# ============================================================================
# THEME
# ============================================================================

PRIMARY = colors.HexColor("#1E3A8A")
GREEN = colors.HexColor("#16A34A")
RED = colors.HexColor("#DC2626")
ORANGE = colors.HexColor("#EA580C")
GRAY_BG = colors.HexColor("#F3F4F6")
TEXT_MUTED = colors.HexColor("#6B7280")
TEXT_DARK = colors.HexColor("#111827")
BORDER = colors.HexColor("#E5E7EB")
WHITE = colors.white

PAGE_SIZE = A4
MARGIN = 40

STATUS_COLORS = {
    "under budget": GREEN,
    "near limit": ORANGE,
    "overspent": RED,
}

RATING_COLORS = {
    "excellent": GREEN,
    "good": PRIMARY,
    "average": ORANGE,
    "needs improvement": RED,
}


# ============================================================================
# SMALL HELPERS
# ============================================================================

def _get(obj, key, default=None):
    """Read `key` from a dict OR an attribute-style object. Never raises."""
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _nested(obj, path, default="N/A"):
    """
    Resolve dotted paths like 'category.name' against dicts or objects,
    returning `default` at any missing step instead of raising.
    """
    current = obj
    for part in path.split("."):
        current = _get(current, part, None)
        if current is None:
            return default
    # payment_method.value may itself be an Enum
    if hasattr(current, "value"):
        current = current.value
    return current if current not in (None, "") else default


def fmt_currency(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return "Not Available"
    return f"{CURRENCY_SYMBOL} {amount:,.2f}"


def fmt_percent(value):
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return "Not Available"


def fmt_number(value):
    if value is None:
        return "Not Available"
    return str(value)


def fmt_date(value):
    if not value:
        return "N/A"
    if isinstance(value, (datetime,)):
        return value.strftime("%d %b %Y")
    if hasattr(value, "strftime"):
        return value.strftime("%d %b %Y")
    return str(value)


def status_color(status):
    return STATUS_COLORS.get(str(status).strip().lower(), TEXT_MUTED)


def rating_color(rating):
    return RATING_COLORS.get(str(rating).strip().lower(), TEXT_MUTED)


# ============================================================================
# CUSTOM FLOWABLES (cards / badges / rounded boxes — Platypus Tables can't
# do rounded corners, so these draw directly on the canvas)
# ============================================================================

class MetricCard(Flowable):
    """A small rounded, filled box with a bold value and a muted label."""

    def __init__(self, label, value, width=1.55 * inch, height=0.85 * inch,
                 bg=GRAY_BG, value_color=PRIMARY, border_color=None,
                 value_font_size=15, label_font_size=8):
        Flowable.__init__(self)
        self.label = label
        self.value = value
        self.width = width
        self.height = height
        self.bg = bg
        self.value_color = value_color
        self.border_color = border_color
        self.value_font_size = value_font_size
        self.label_font_size = label_font_size

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(self.bg)
        if self.border_color:
            c.setStrokeColor(self.border_color)
            c.setLineWidth(0.75)
            c.roundRect(0, 0, self.width, self.height, 6, stroke=1, fill=1)
        else:
            c.roundRect(0, 0, self.width, self.height, 6, stroke=0, fill=1)

        c.setFillColor(self.value_color)
        c.setFont(_FONT_BOLD, self.value_font_size)
        c.drawCentredString(self.width / 2, self.height * 0.55, str(self.value))

        c.setFillColor(TEXT_MUTED)
        c.setFont(_FONT_REGULAR, self.label_font_size)
        c.drawCentredString(self.width / 2, self.height * 0.20, str(self.label))
        c.restoreState()


class Badge(Flowable):
    """A small pill/rounded-rect label used for ratings and statuses."""

    def __init__(self, text, bg, width=1.8 * inch, height=0.34 * inch, text_color=WHITE):
        Flowable.__init__(self)
        self.text = text
        self.bg = bg
        self.width = width
        self.height = height
        self.text_color = text_color

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(self.bg)
        c.roundRect(0, 0, self.width, self.height, self.height / 2, stroke=0, fill=1)
        c.setFillColor(self.text_color)
        c.setFont(_FONT_BOLD, 10)
        c.drawCentredString(self.width / 2, self.height * 0.32, self.text)
        c.restoreState()


class LogoPlaceholder(Flowable):
    """Simple rounded-square 'FYNIX' logo placeholder for the cover page."""

    def __init__(self, size=0.9 * inch):
        Flowable.__init__(self)
        self.size = size

    def wrap(self, avail_w, avail_h):
        return self.size, self.size

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(PRIMARY)
        c.roundRect(0, 0, self.size, self.size, 12, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont(_FONT_BOLD, self.size * 0.42)
        c.drawCentredString(self.size / 2, self.size * 0.32, "F")
        c.restoreState()


# ============================================================================
# PAGE-NUMBERING CANVAS  ("Page X of Y" requires a two-pass count)
# ============================================================================

class _NumberedCanvas(pdfcanvas.Canvas):
    def __init__(self, *args, **kwargs):
        pdfcanvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_page_number(total_pages)
            pdfcanvas.Canvas.showPage(self)
        pdfcanvas.Canvas.save(self)

    def _draw_page_number(self, total_pages):
        self.setFont(_FONT_REGULAR, 7.5)
        self.setFillColor(TEXT_MUTED)
        self.drawRightString(
            PAGE_SIZE[0] - MARGIN, 20, f"Page {self._pageNumber} of {total_pages}"
        )


# ============================================================================
# HEADER / FOOTER  (drawn on every page, inside the 40pt margins)
# ============================================================================

def _draw_header_footer(canvas_obj, doc, generated_on):
    width, height = PAGE_SIZE
    canvas_obj.saveState()

    # ---- Header ----
    canvas_obj.setFont(_FONT_BOLD, 11)
    canvas_obj.setFillColor(PRIMARY)
    canvas_obj.drawString(MARGIN, height - 25, "FYNIX")

    canvas_obj.setFont(_FONT_REGULAR, 8)
    canvas_obj.setFillColor(TEXT_MUTED)
    canvas_obj.drawRightString(width - MARGIN, height - 24, "Financial Summary Report")

    canvas_obj.setStrokeColor(BORDER)
    canvas_obj.setLineWidth(0.75)
    canvas_obj.line(MARGIN, height - 32, width - MARGIN, height - 32)

    # ---- Footer ----
    canvas_obj.setFont(_FONT_REGULAR, 7.5)
    canvas_obj.setFillColor(TEXT_MUTED)
    canvas_obj.drawString(MARGIN, 20, "Generated by Fynix")
    canvas_obj.drawCentredString(width / 2, 20, f"Generated on: {generated_on}")
    # Page X of Y is drawn separately by _NumberedCanvas (needs total count)

    canvas_obj.setStrokeColor(BORDER)
    canvas_obj.line(MARGIN, 30, width - MARGIN, 30)
    canvas_obj.restoreState()


# ============================================================================
# STYLES
# ============================================================================

def _build_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="FynixTitle", fontName=_FONT_BOLD, fontSize=26,
        textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="FynixSubtitle", fontName=_FONT_REGULAR, fontSize=13,
        textColor=TEXT_MUTED, alignment=TA_CENTER, spaceAfter=18,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", fontName=_FONT_BOLD, fontSize=16,
        textColor=PRIMARY, spaceBefore=0, spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        name="SubHeading", fontName=_FONT_BOLD, fontSize=11,
        textColor=TEXT_DARK, spaceBefore=10, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="BodyMuted", fontName=_FONT_REGULAR, fontSize=9.5,
        textColor=TEXT_MUTED, alignment=TA_LEFT, leading=14,
    ))
    styles.add(ParagraphStyle(
        name="BodyCenterMuted", fontName=_FONT_REGULAR, fontSize=10,
        textColor=TEXT_MUTED, alignment=TA_CENTER, leading=15,
    ))
    styles.add(ParagraphStyle(
        name="LabelCenter", fontName=_FONT_BOLD, fontSize=10,
        textColor=TEXT_DARK, alignment=TA_CENTER, spaceBefore=14, spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="ValueCenter", fontName=_FONT_REGULAR, fontSize=11,
        textColor=TEXT_DARK, alignment=TA_CENTER, spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="HugeScore", fontName=_FONT_BOLD, fontSize=54,
        textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=0,
    ))
    styles.add(ParagraphStyle(
        name="HugeScoreSuffix", fontName=_FONT_REGULAR, fontSize=14,
        textColor=TEXT_MUTED, alignment=TA_CENTER, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="InsightBullet", fontName=_FONT_REGULAR, fontSize=10,
        textColor=TEXT_DARK, leading=16, spaceAfter=6, leftIndent=10,
    ))
    styles.add(ParagraphStyle(
        name="TableCell", fontName=_FONT_REGULAR, fontSize=8.5,
        textColor=TEXT_DARK, leading=11,
    ))
    styles.add(ParagraphStyle(
        name="TableHeaderCell", fontName=_FONT_BOLD, fontSize=8.5,
        textColor=WHITE, leading=11, alignment=TA_CENTER,
    ))
    return styles


# ============================================================================
# TABLE BUILDER
# ============================================================================

def _data_table(header, rows, col_widths, styles, status_col=None,
                 status_lookup=None, align_cols=None):
    """
    Builds a themed table: dark-blue header / white text, light-gray
    zebra striping, thin borders. Optionally colors + bolds one column
    (`status_col`, 0-indexed) per-row using `status_lookup(row_index)`.
    """
    header_row = [Paragraph(h, styles["TableHeaderCell"]) for h in header]
    wrapped_rows = []
    for row in rows:
        wrapped_rows.append([Paragraph(str(cell), styles["TableCell"]) for cell in row])

    table = Table([header_row] + wrapped_rows, colWidths=col_widths, repeatRows=1)

    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), _FONT_BOLD),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
    ]

    for i in range(1, len(wrapped_rows) + 1):
        bg = GRAY_BG if i % 2 == 0 else WHITE
        style_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))

    if align_cols:
        for col in align_cols:
            style_cmds.append(("ALIGN", (col, 1), (col, -1), "RIGHT"))

    table.setStyle(TableStyle(style_cmds))

    if status_col is not None and status_lookup is not None:
        extra = []
        for i in range(1, len(wrapped_rows) + 1):
            color = status_lookup(i - 1)
            extra.append(("TEXTCOLOR", (status_col, i), (status_col, i), color))
            extra.append(("FONTNAME", (status_col, i), (status_col, i), _FONT_BOLD))
        table.setStyle(TableStyle(extra))

    return table


def _empty_notice(styles, message="No data available for this period."):
    return Paragraph(f'<i>{message}</i>', styles["BodyMuted"])


# ============================================================================
# PAGE BUILDERS
# ============================================================================

def _page_cover(report, start_date, end_date, styles):
    health = _get(report, "health_score", {}) or {}
    score = _get(health, "score", "N/A")
    rating = _get(health, "rating", "N/A")
    user_name = _get(report, "user_name") or _nested(report, "user.name", "Fynix User")
    generated_on = datetime.now().strftime("%d %b %Y")

    flow = [Spacer(1, 0.9 * inch)]
    flow.append(_centered(LogoPlaceholder()))
    flow.append(Spacer(1, 0.2 * inch))
    flow.append(Paragraph("FYNIX", styles["FynixTitle"]))
    flow.append(Paragraph("Financial Summary Report", styles["FynixSubtitle"]))

    flow.append(Paragraph("Report Period", styles["LabelCenter"]))
    flow.append(Paragraph(f"{fmt_date(start_date)} &nbsp;to&nbsp; {fmt_date(end_date)}",
                           styles["ValueCenter"]))

    flow.append(Paragraph("Generated On", styles["LabelCenter"]))
    flow.append(Paragraph(generated_on, styles["ValueCenter"]))

    flow.append(Paragraph("Prepared For", styles["LabelCenter"]))
    flow.append(Paragraph(str(user_name), styles["ValueCenter"]))

    flow.append(Spacer(1, 0.35 * inch))
    flow.append(Paragraph("Financial Health Score", styles["LabelCenter"]))
    flow.append(Paragraph(str(score), styles["HugeScore"]))
    flow.append(Paragraph("/ 100", styles["HugeScoreSuffix"]))
    flow.append(_centered(Badge(str(rating), rating_color(rating))))

    return flow


def _centered(flowable):
    """Wraps a fixed-width Flowable in a single-cell table so it centers
    on the page (Platypus flowables are left-aligned by default)."""
    t = Table([[flowable]], colWidths=[PAGE_SIZE[0] - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def _page_executive_summary(report, styles):
    summary = _get(report, "summary", {}) or {}
    flow = [Paragraph("Executive Summary", styles["SectionHeading"])]

    if not summary:
        flow.append(_empty_notice(styles))
        return flow

    cards = [
        MetricCard("Total Income", fmt_currency(_get(summary, "total_income")),
                   value_color=GREEN),
        MetricCard("Total Expense", fmt_currency(_get(summary, "total_expense")),
                   value_color=RED),
        MetricCard("Net Savings", fmt_currency(_get(summary, "net_savings")),
                   value_color=PRIMARY),
        MetricCard("Transactions", fmt_number(_get(summary, "transactions")),
                   value_color=TEXT_DARK),
    ]
    card_row = Table([cards], colWidths=[1.7 * inch] * 4, hAlign="CENTER")
    card_row.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    flow.append(card_row)
    flow.append(Spacer(1, 0.3 * inch))

    flow.append(Paragraph("Key Ratios", styles["SubHeading"]))
    ratio_rows = [
        ["Savings Rate", fmt_percent(_get(summary, "savings_rate"))
         if _get(summary, "savings_rate") is not None else "Not Available"],
        ["Expense Ratio", fmt_percent(_get(summary, "expense_ratio"))
         if _get(summary, "expense_ratio") is not None else "Not Available"],
        ["Average Daily Spending", fmt_currency(_get(summary, "avg_daily_spending"))
         if _get(summary, "avg_daily_spending") is not None else "Not Available"],
    ]
    ratio_table = _data_table(["Metric", "Value"], ratio_rows,
                               [3.3 * inch, 3.3 * inch], styles, align_cols=[1])
    flow.append(ratio_table)
    return flow


def _page_budget_analysis(report, styles):
    items = _get(report, "budget_analysis", []) or []
    flow = [Paragraph("Budget Analysis", styles["SectionHeading"])]

    if not items:
        flow.append(_empty_notice(styles))
        return flow

    rows = []
    for item in items:
        rows.append([
            _get(item, "category", "N/A"),
            fmt_currency(_get(item, "budget")),
            fmt_currency(_get(item, "spent")),
            fmt_currency(_get(item, "remaining")),
            fmt_percent(_get(item, "usage")),
            str(_get(item, "status", "N/A")),
        ])

    table = _data_table(
        ["Category", "Budget", "Spent", "Remaining", "Usage %", "Status"],
        rows,
        [1.3 * inch, 1.05 * inch, 1.05 * inch, 1.05 * inch, 0.85 * inch, 1.1 * inch],
        styles,
        status_col=5,
        status_lookup=lambda i: status_color(rows[i][5]),
        align_cols=[1, 2, 3, 4],
    )
    flow.append(table)

    flow.append(Spacer(1, 0.2 * inch))
    legend = Table([[
        Badge("Under Budget", GREEN, width=1.3 * inch, height=0.28 * inch),
        Badge("Near Limit", ORANGE, width=1.3 * inch, height=0.28 * inch),
        Badge("Overspent", RED, width=1.3 * inch, height=0.28 * inch),
    ]], colWidths=[1.4 * inch] * 3)
    legend.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    flow.append(legend)
    return flow


def _page_income_summary(report, styles):
    items = _get(report, "income_summary", []) or []
    flow = [Paragraph("Income Summary", styles["SectionHeading"])]

    if not items:
        flow.append(_empty_notice(styles))
        return flow

    rows = []
    amounts = []
    for item in items:
        amount = _get(item, "amount", 0) or 0
        try:
            amounts.append(float(amount))
        except (TypeError, ValueError):
            amounts.append(0.0)
        rows.append([
            fmt_date(_get(item, "date")),
            _get(item, "source", "N/A"),
            _nested(item, "category.name", "Uncategorized"),
            _get(item, "notes") or "-",
            fmt_currency(amount),
        ])

    table = _data_table(
        ["Date", "Source", "Category", "Notes", "Amount"],
        rows,
        [0.9 * inch, 1.3 * inch, 1.2 * inch, 1.9 * inch, 1.1 * inch],
        styles,
        align_cols=[4],
    )
    flow.append(table)
    flow.append(Spacer(1, 0.25 * inch))
    flow.append(_income_expense_footer_stats(
        styles,
        total_label="Total Income",
        total=sum(amounts),
        count_label="Total Income Entries",
        count=len(amounts),
        extremes=[("Largest Income", max(amounts) if amounts else None),
                  ("Average Income", (sum(amounts) / len(amounts)) if amounts else None)],
    ))
    return flow


def _page_expense_summary(report, styles):
    items = _get(report, "expense_summary", []) or []
    flow = [Paragraph("Expense Summary", styles["SectionHeading"])]

    if not items:
        flow.append(_empty_notice(styles))
        return flow

    rows = []
    amounts = []
    for item in items:
        amount = _get(item, "amount", 0) or 0
        try:
            amounts.append(float(amount))
        except (TypeError, ValueError):
            amounts.append(0.0)
        rows.append([
            fmt_date(_get(item, "expense_date")),
            _nested(item, "category.name", "Uncategorized"),
            _get(item, "merchant") or "-",
            _nested(item, "payment_method.value", "N/A"),
            _get(item, "notes") or "-",
            fmt_currency(amount),
        ])

    table = _data_table(
        ["Date", "Category", "Merchant", "Payment", "Notes", "Amount"],
        rows,
        [0.8 * inch, 1.0 * inch, 1.0 * inch, 0.85 * inch, 1.35 * inch, 1.0 * inch],
        styles,
        align_cols=[5],
    )
    flow.append(table)
    flow.append(Spacer(1, 0.25 * inch))
    flow.append(_income_expense_footer_stats(
        styles,
        total_label="Total Expenses",
        total=sum(amounts),
        count_label=None,
        count=None,
        extremes=[("Largest Expense", max(amounts) if amounts else None),
                  ("Smallest Expense", min(amounts) if amounts else None),
                  ("Average Expense", (sum(amounts) / len(amounts)) if amounts else None)],
    ))
    return flow


def _income_expense_footer_stats(styles, total_label, total, count_label, count, extremes):
    cards = []
    for label, value in extremes:
        cards.append(MetricCard(label, fmt_currency(value) if value is not None else "N/A",
                                 width=1.7 * inch, value_font_size=12))
    if count_label is not None:
        cards.append(MetricCard(count_label, fmt_number(count),
                                 width=1.7 * inch, value_font_size=12))
    cards.append(MetricCard(total_label, fmt_currency(total),
                             width=1.7 * inch, value_color=PRIMARY, value_font_size=12))

    row = Table([cards], colWidths=[1.75 * inch] * len(cards), hAlign="CENTER")
    row.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return row


def _page_spending_analysis(report, styles):
    data = _get(report, "spending_analysis", {}) or {}
    flow = [Paragraph("Spending Analysis", styles["SectionHeading"])]

    if not data:
        flow.append(_empty_notice(styles))
        return flow

    field_labels = [
        ("Highest Spending Day", "highest_spending_day", fmt_date),
        ("Highest Spending Category", "highest_spending_category", str),
        ("Largest Expense", "largest_expense", fmt_currency),
        ("Smallest Expense", "smallest_expense", fmt_currency),
        ("Average Expense", "average_expense", fmt_currency),
        ("Budget Used", "budget_used", fmt_percent),
    ]

    cards = []
    for label, key, fmt_fn in field_labels:
        raw = _get(data, key)
        value = fmt_fn(raw) if raw is not None else "Not Available"
        cards.append(MetricCard(label, value, width=2.15 * inch, height=1.0 * inch,
                                 value_font_size=12, label_font_size=8))

    row1 = Table([cards[0:3]], colWidths=[2.2 * inch] * 3, hAlign="CENTER")
    row2 = Table([cards[3:6]], colWidths=[2.2 * inch] * 3, hAlign="CENTER")
    for t in (row1, row2):
        t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                ("TOPPADDING", (0, 0), (-1, -1), 6),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    flow.append(row1)
    flow.append(row2)
    return flow


def _page_financial_health(report, styles):
    health = _get(report, "health_score", {}) or {}
    score = _get(health, "score")
    rating = _get(health, "rating")
    flow = [Paragraph("Financial Health", styles["SectionHeading"])]

    if score is None and rating is None:
        flow.append(_empty_notice(styles))
        return flow

    flow.append(Spacer(1, 0.2 * inch))
    flow.append(Paragraph(str(score) if score is not None else "N/A", styles["HugeScore"]))
    flow.append(Paragraph("/ 100", styles["HugeScoreSuffix"]))
    flow.append(_centered(Badge(str(rating) if rating else "N/A", rating_color(rating))))
    flow.append(Spacer(1, 0.35 * inch))

    flow.append(Paragraph("How This Score Is Calculated", styles["SubHeading"]))
    flow.append(Paragraph(
        "Financial Health is calculated using a combination of four factors: "
        "how much of your income you save each month (Savings Rate), how much "
        "of your income goes toward expenses (Expense Ratio), how closely your "
        "spending tracks your set budgets (Budget Utilization), and the number "
        "of categories where spending exceeded budget (Overspent Categories). "
        "A higher score reflects stronger savings discipline and more "
        "consistent budget adherence.",
        styles["BodyMuted"],
    ))
    return flow


def _page_monthly_insights(report, styles):
    flow = [Paragraph("Monthly Insights", styles["SectionHeading"])]

    summary = _get(report, "summary", {}) or {}
    spending = _get(report, "spending_analysis", {}) or {}
    budget_items = _get(report, "budget_analysis", []) or []

    insights = []

    cat = _get(spending, "highest_spending_category")
    if cat:
        insights.append(f"Your highest spending category this period was {cat}.")

    day = _get(spending, "highest_spending_day")
    if day:
        insights.append(f"You spent the most on {fmt_date(day)}.")

    budget_used = _get(spending, "budget_used")
    if budget_used is not None:
        insights.append(f"You used {fmt_percent(budget_used)} of your total budget this period.")

    txns = _get(summary, "transactions")
    if txns is not None:
        insights.append(f"A total of {txns} transactions were recorded this period.")

    net_savings = _get(summary, "net_savings")
    if net_savings is not None:
        insights.append(f"Your net savings for this period came to {fmt_currency(net_savings)}.")

    largest_expense = _get(spending, "largest_expense")
    if largest_expense is not None:
        insights.append(f"The largest single expense recorded was {fmt_currency(largest_expense)}.")

    overspent = [b for b in budget_items if str(_get(b, "status", "")).lower() == "overspent"]
    if overspent:
        names = ", ".join(str(_get(b, "category", "")) for b in overspent)
        insights.append(f"You went over budget in {len(overspent)} "
                         f"categor{'y' if len(overspent) == 1 else 'ies'}: {names}.")
    elif budget_items:
        insights.append("You stayed within budget across all tracked categories this period.")

    if not insights:
        flow.append(_empty_notice(styles))
        return flow

    for line in insights:
        flow.append(Paragraph(f"&bull;&nbsp;&nbsp;{line}", styles["InsightBullet"]))
    return flow


def _page_ai_placeholder(styles):
    flow = [Spacer(1, 1.4 * inch)]
    flow.append(Paragraph("AI Financial Advisor", styles["FynixTitle"]))
    flow.append(Paragraph("Coming Soon", styles["FynixSubtitle"]))

    body = Table([[Paragraph(
        "Version 3.0 will include:<br/><br/>"
        "&bull;&nbsp; AI Spending Analysis<br/>"
        "&bull;&nbsp; Saving Suggestions<br/>"
        "&bull;&nbsp; Budget Optimization<br/>"
        "&bull;&nbsp; Future Expense Prediction<br/>"
        "&bull;&nbsp; Monthly Financial Advice",
        styles["BodyCenterMuted"],
    )]], colWidths=[4.5 * inch])
    body.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GRAY_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 24),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 24),
        ("LEFTPADDING", (0, 0), (-1, -1), 24),
        ("RIGHTPADDING", (0, 0), (-1, -1), 24),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    flow.append(_centered(body))
    return flow


# ============================================================================
# PUBLIC SERVICE
# ============================================================================

class PDFService:

    @staticmethod
    def generate(report, start_date, end_date):
        report = report or {}
        styles = _build_styles()
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=PAGE_SIZE,
            topMargin=MARGIN,
            bottomMargin=MARGIN,
            leftMargin=MARGIN,
            rightMargin=MARGIN,
            title="Fynix Financial Summary Report",
        )

        generated_on = datetime.now().strftime("%d %b %Y")
        header_footer = partial(_draw_header_footer, generated_on=generated_on)

        story = []
        sections = [
            _page_cover(report, start_date, end_date, styles),
            _page_executive_summary(report, styles),
            _page_budget_analysis(report, styles),
            _page_income_summary(report, styles),
            _page_expense_summary(report, styles),
            _page_spending_analysis(report, styles),
            _page_financial_health(report, styles),
            _page_monthly_insights(report, styles),
            _page_ai_placeholder(styles),
        ]

        for i, section in enumerate(sections):
            story.extend(section)
            if i != len(sections) - 1:
                story.append(PageBreak())

        doc.build(
            story,
            onFirstPage=header_footer,
            onLaterPages=header_footer,
            canvasmaker=_NumberedCanvas,
        )

        buffer.seek(0)
        return buffer