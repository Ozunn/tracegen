"""PDF della guida Must review/COME_FUNZIONA_OGGI.md, con le schede GUI."""
from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    ListFlowable,
    ListItem,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "Must review" / "COME_FUNZIONA_OGGI.md"
OUT = ROOT / "Must review" / "COME_FUNZIONA_OGGI.pdf"
IMG = re.compile(r"schede_gui/([A-Za-z0-9_]+\.png)")


def _fonts() -> None:
    windir = Path(r"C:\Windows\Fonts")
    pdfmetrics.registerFont(TTFont("Segoe", str(windir / "segoeui.ttf")))
    pdfmetrics.registerFont(TTFont("SegoeBold", str(windir / "segoeuib.ttf")))
    pdfmetrics.registerFont(TTFont("Consolas", str(windir / "consola.ttf")))


def _styles() -> dict:
    return {
        "h1": ParagraphStyle("h1", fontName="SegoeBold", fontSize=16, leading=20, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="SegoeBold", fontSize=13, leading=16, spaceBefore=10, spaceAfter=6),
        "body": ParagraphStyle("body", fontName="Segoe", fontSize=9.5, leading=13, spaceAfter=4),
        "bullet": ParagraphStyle("bullet", fontName="Segoe", fontSize=9.5, leading=12),
        "code": ParagraphStyle("code", fontName="Consolas", fontSize=8, leading=10),
        "cell": ParagraphStyle("cell", fontName="Segoe", fontSize=8, leading=10),
    }


def _esc(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", r"<font face='Consolas'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def _image(name: str, width: float):
    path = ROOT / "Must review" / "schede_gui" / name
    img = Image(str(path))
    img.drawWidth = width
    img.drawHeight = width * img.imageHeight / img.imageWidth
    return img


def build() -> None:
    _fonts()
    st = _styles()
    story = []
    lines = DOC.read_text(encoding="utf-8").splitlines()
    i = 0
    usable = A4[0] - 28 * mm
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            story.append(Preformatted("\n".join(block), st["code"]))
            story.append(Spacer(1, 4))
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append([Paragraph(_esc(c), st["cell"]) for c in cells])
                i += 1
            if rows:
                col = usable / max(len(rows[0]), 1)
                table = Table(rows, colWidths=[col] * len(rows[0]))
                table.setStyle(TableStyle([
                    ("FONTNAME", (0, 0), (-1, 0), "SegoeBold"),
                    ("BACKGROUND", (0, 0), (-1, 0), "#e8efe9"),
                    ("GRID", (0, 0), (-1, -1), 0.3, "#b7c4bc"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]))
                story.append(table)
                story.append(Spacer(1, 6))
            continue
        names = IMG.findall(line)
        if line.startswith("# "):
            story.append(Paragraph(_esc(line[2:]), st["h1"]))
        elif line.startswith("## "):
            story.append(Paragraph(_esc(line[3:]), st["h2"]))
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(ListItem(Paragraph(_esc(lines[i][2:]), st["bullet"])))
                i += 1
            story.append(ListFlowable(items, bulletType="bullet", start="•", leftIndent=12))
            continue
        elif line.strip():
            story.append(Paragraph(_esc(line), st["body"]))
        for name in names:
            story.append(Spacer(1, 3))
            story.append(_image(name, usable))
            story.append(Spacer(1, 6))
        i += 1
    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=14 * mm, rightMargin=14 * mm,
        topMargin=12 * mm, bottomMargin=12 * mm,
        title="Come funziona Tracegen oggi",
    )
    doc.build(story)
    print(OUT)
    print(OUT.stat().st_size)


if __name__ == "__main__":
    build()
