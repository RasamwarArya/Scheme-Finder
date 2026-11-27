"""Build the final report PDF for the Scheme Finder capstone.

Mirrors the structure of the X-LearnNet KLH final report:
  title page, certificate, abstract, acknowledgement, TOC, list of tables/figures,
  Chapters 1-8, references, appendices (source code, screenshots, datasets).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "docs" / "figures"
SHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "docs" / "Scheme_Finder_Final_Report.pdf"

GREEN = colors.HexColor("#0f5132")
GREEN2 = colors.HexColor("#1c7d52")
GREEN_L = colors.HexColor("#e6f4ec")
SAFF = colors.HexColor("#f0a202")
INK = colors.HexColor("#14201a")
MUTED = colors.HexColor("#5a6862")
RULE = colors.HexColor("#dce5e0")

TEAM = [
    ("Srivalli", "2310030358"),
    ("G V K N Chaitanya", "2310030253"),
    ("R. Arya", "2310030100"),
    ("M B Ram Mohan Rao", "2310030261"),
]
GUIDE = "Dr. B. Uma Rani, Associate Professor"
DEPT = "Department of Computer Science and Engineering"
UNI = "K L University Hyderabad"
PROJECT = "AI Scheme Finder for Rural and Low-Literacy Users"

# ------------------------------------------------------------------ fonts
try:
    pdfmetrics.registerFont(TTFont("Nirmala", r"C:\Windows\Fonts\Nirmala.ttc"))
    TELUGU_FONT = "Nirmala"
except Exception:
    TELUGU_FONT = "Helvetica"


_TELUGU_RE = re.compile(
    r"([\u0C00-\u0C7F\u0C80-\u0CFF]+[\u0964\u0965\u200C\u200D]*"
    r"|(\u20B9))"   # the rupee sign is also missing from the base-14 fonts
)


def te(text: str) -> str:
    """Wrap a run of Telugu characters in the Telugu-capable font."""
    return f'<font name="{TELUGU_FONT}">{text}</font>'


def auto_te(text: str) -> str:
    """Wrap every Telugu run in `text` so the PDF renders it with the right font.

    The Telugu ranges are U+0C00-U+0C7F (Telugu block) and U+0C80-U+0CFF (Telugu
    supplement), plus the danda and zero-width joiners that accompany them.
    """
    if not text:
        return text
    return _TELUGU_RE.sub(lambda m: te(m.group(0)), text)


# ------------------------------------------------------------------ styles
ss = getSampleStyleSheet()

TITLE = ParagraphStyle("TITLE", parent=ss["Title"], fontName="Helvetica-Bold",
                       fontSize=26, leading=32, textColor=GREEN, spaceAfter=10)
SUBTITLE = ParagraphStyle("SUBTITLE", parent=ss["Normal"], fontName="Helvetica",
                           fontSize=15, leading=20, textColor=INK, alignment=TA_CENTER)
COVER_META = ParagraphStyle("COVER_META", parent=ss["Normal"], fontName="Helvetica",
                             fontSize=11, leading=17, alignment=TA_CENTER)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=17,
                    leading=22, textColor=GREEN, spaceBefore=16, spaceAfter=9)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=13,
                    leading=17, textColor=GREEN2, spaceBefore=12, spaceAfter=6)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=11.5,
                    leading=15, textColor=INK, spaceBefore=9, spaceAfter=4)
BODY = ParagraphStyle("BODY", parent=ss["BodyText"], fontName="Helvetica", fontSize=10,
                      leading=15, alignment=TA_JUSTIFY, spaceAfter=6, textColor=INK)
BULLET = ParagraphStyle("BULLET", parent=BODY, leftIndent=14, bulletIndent=4,
                        spaceAfter=3, alignment=TA_LEFT)
CAPTION = ParagraphStyle("CAPTION", parent=ss["Normal"], fontName="Helvetica-Oblique",
                         fontSize=8.6, leading=11, textColor=MUTED, alignment=TA_CENTER,
                         spaceBefore=4, spaceAfter=10)
TOC_LEV = ParagraphStyle("TOC_LEV", parent=ss["Normal"], fontName="Helvetica",
                         fontSize=10, leading=16)
NOTE = ParagraphStyle("NOTE", parent=BODY, fontSize=9.4, leading=13.6,
                      leftIndent=8, rightIndent=8, spaceBefore=5, spaceAfter=8)
CODE = ParagraphStyle("CODE", parent=ss["Normal"], fontName="Courier", fontSize=7.6,
                      leading=10, textColor=INK, leftIndent=10, spaceAfter=2)


def P(text, style=BODY):
    return Paragraph(auto_te(text), style)


def B(text):
    return Paragraph(text, BULLET, bulletText="•")


def table(data, widths, header=True, align=None, fs=8.6):
    rows = []
    for i, row in enumerate(data):
        cells = []
        for c in row:
            if isinstance(c, Paragraph):
                cells.append(c)
            else:
                st = ParagraphStyle(f"t{i}", parent=BODY, fontSize=fs, leading=fs + 2.6,
                                    alignment=TA_LEFT, spaceAfter=0)
                cells.append(Paragraph(auto_te(str(c)), st))
        rows.append(cells)
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), GREEN),
                  ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
        for r in range(1, len(rows)):
            if r % 2 == 0:
                style.append(("BACKGROUND", (0, r), (-1, r), GREEN_L))
    if align:
        for col, a in align.items():
            style.append(("ALIGN", (col, 0), (col, -1), a))
    t.setStyle(TableStyle(style))
    return t


MAX_IMG_H = 185 * mm


def figure(path, width=165 * mm, caption=None, num=None):
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth = width
    img.drawHeight = width * ratio
    if img.drawHeight > MAX_IMG_H:          # keep tall screenshots inside the frame
        img.drawHeight = MAX_IMG_H
        img.drawWidth = MAX_IMG_H / ratio
    img.hAlign = "CENTER"
    parts = [img]
    if caption:
        text = f"<b>Figure {num}:</b> {caption}" if num else caption
        parts.append(Paragraph(text, CAPTION))
    return parts


# ------------------------------------------------------------------ doc
class Report(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(path, pagesize=A4, leftMargin=25 * mm, rightMargin=22 * mm,
                         topMargin=24 * mm, bottomMargin=20 * mm,
                         title=f"Final Report - {PROJECT}", author="Team 2310030xxx")
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=self.decorate)])

    def decorate(self, canvas, doc):
        canvas.saveState()
        w, h = A4
        if doc.page > 1:
            canvas.setFont("Helvetica", 7.6)
            canvas.setFillColor(MUTED)
            canvas.drawString(25 * mm, h - 15 * mm, PROJECT)
            canvas.drawRightString(w - 22 * mm, h - 15 * mm, "K L University Hyderabad")
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.4)
            canvas.line(25 * mm, h - 18 * mm, w - 22 * mm, h - 18 * mm)
            canvas.line(25 * mm, 15 * mm, w - 22 * mm, 15 * mm)
            canvas.drawCentredString(w / 2, 10.5 * mm, str(doc.page))
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        style = flowable.style.name
        if style == "H1":
            text = flowable.getPlainText()
            self.notify("TOCEntry", (0, text, self.page))
            self.canv.bookmarkPage(f"h1_{text}")
            self.canv.addOutlineEntry(text, f"h1_{text}", level=0)
        elif style == "H2":
            text = flowable.getPlainText()
            self.notify("TOCEntry", (1, text, self.page))
            self.canv.bookmarkPage(f"h2_{text}")
            self.canv.addOutlineEntry(text, f"h2_{text}", level=1)
        elif style == "H3":
            self.notify("TOCEntry", (2, flowable.getPlainText(), self.page))


def build_toc():
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle("toc0", fontName="Helvetica-Bold", fontSize=10.5, leading=19,
                       textColor=GREEN, leftIndent=0, firstLineIndent=0),
        ParagraphStyle("toc1", fontName="Helvetica", fontSize=9.6, leading=15,
                       textColor=INK, leftIndent=16),
        ParagraphStyle("toc2", fontName="Helvetica", fontSize=9, leading=13,
                       textColor=MUTED, leftIndent=34),
    ]
    return toc
