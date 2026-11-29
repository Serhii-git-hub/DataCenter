from datetime import datetime
from io import BytesIO
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

FONT_PATH = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "DejaVuSans.ttf"
pdfmetrics.registerFont(TTFont("DejaVu", str(FONT_PATH)))

TITLE_STYLE = ParagraphStyle("title", fontName="DejaVu", fontSize=14, leading=18)
TEXT_STYLE = ParagraphStyle("text", fontName="DejaVu", fontSize=9, leading=12)
CELL_STYLE = ParagraphStyle("cell", fontName="DejaVu", fontSize=9, leading=11)


def render_table_pdf(title: str, headers: list[str], rows: list[list],
                     summary: str, author: str) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title=title)

    meta = f"Сформовано: {datetime.now():%d.%m.%Y %H:%M}. Користувач: {author}"

    data = [[Paragraph(h, CELL_STYLE) for h in headers]]
    data += [[Paragraph(str(cell), CELL_STYLE) for cell in row] for row in rows]

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    elements = [
        Paragraph(title, TITLE_STYLE),
        Paragraph(meta, TEXT_STYLE),
        Spacer(1, 12),
        table,
        Spacer(1, 12),
        Paragraph(summary, TEXT_STYLE),
    ]
    doc.build(elements)
    return buffer.getvalue()