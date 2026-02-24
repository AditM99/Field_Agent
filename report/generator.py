"""
PDF service report generator using ReportLab.
Produces a single-page professional service report.
"""

import os
import uuid
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")

# ── Color palette ─────────────────────────────────────────────────────────────
DARK_BLUE = colors.HexColor("#1a2e4a")
ACCENT_ORANGE = colors.HexColor("#e87722")
LIGHT_GRAY = colors.HexColor("#f4f4f4")
MID_GRAY = colors.HexColor("#888888")
WHITE = colors.white
BLACK = colors.black

CONFIDENCE_COLORS = {
    "High": colors.HexColor("#2ecc71"),
    "Medium": colors.HexColor("#f39c12"),
    "Low": colors.HexColor("#e74c3c"),
}


def generate_pdf_report(
    fault_description: str,
    fault_analysis: dict,
    recommendations: list,
) -> str:
    """
    Generate a PDF service report and return its absolute file path.
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)

    report_id = f"FB-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
    filename = f"service_report_{report_id}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=LETTER,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    story = []

    # ── Header ────────────────────────────────────────────────────────────────
    header_style = ParagraphStyle(
        "HeaderTitle",
        fontSize=22,
        textColor=WHITE,
        fontName="Helvetica-Bold",
        alignment=TA_LEFT,
    )
    sub_style = ParagraphStyle(
        "HeaderSub",
        fontSize=9,
        textColor=colors.HexColor("#ccddee"),
        fontName="Helvetica",
        alignment=TA_LEFT,
    )
    right_style = ParagraphStyle(
        "HeaderRight",
        fontSize=9,
        textColor=WHITE,
        fontName="Helvetica",
        alignment=TA_RIGHT,
    )

    now = datetime.now()
    header_data = [[
        Paragraph("FieldBrain", header_style),
        Paragraph(
            f"Report ID: {report_id}<br/>"
            f"Date: {now.strftime('%B %d, %Y')}<br/>"
            f"Time: {now.strftime('%H:%M:%S')}",
            right_style,
        ),
    ]]
    header_table = Table(header_data, colWidths=[4 * inch, 3 * inch])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK_BLUE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LEFTPADDING", (0, 0), (0, -1), 14),
        ("RIGHTPADDING", (-1, 0), (-1, -1), 14),
    ]))
    story.append(header_table)

    sub_header_data = [[
        Paragraph("Edge-Native Field Technician AI Assistant", sub_style),
        Paragraph("Running fully offline  |  FieldBrain v1.0", right_style),
    ]]
    sub_header_table = Table(sub_header_data, colWidths=[4 * inch, 3 * inch])
    sub_header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#243b55")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (0, -1), 14),
        ("RIGHTPADDING", (-1, 0), (-1, -1), 14),
    ]))
    story.append(sub_header_table)
    story.append(Spacer(1, 0.2 * inch))

    # ── Shared styles ─────────────────────────────────────────────────────────
    section_title_style = ParagraphStyle(
        "SectionTitle",
        fontSize=11,
        fontName="Helvetica-Bold",
        textColor=WHITE,
        backColor=ACCENT_ORANGE,
        spaceAfter=6,
        leftIndent=-8,
        rightIndent=-8,
        leading=18,
    )
    body_style = ParagraphStyle(
        "Body",
        fontSize=9,
        fontName="Helvetica",
        textColor=BLACK,
        leading=14,
    )
    label_style = ParagraphStyle(
        "Label",
        fontSize=9,
        fontName="Helvetica-Bold",
        textColor=DARK_BLUE,
    )

    def section_header(title: str):
        return Table(
            [[Paragraph(f"  {title}", section_title_style)]],
            colWidths=[7 * inch],
        )

    # ── Section 1: Fault Description ──────────────────────────────────────────
    story.append(section_header("1.  FAULT DESCRIPTION"))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph(fault_description or "(No description provided)", body_style))
    story.append(Spacer(1, 0.18 * inch))

    # ── Section 2: AI Analysis ────────────────────────────────────────────────
    story.append(section_header("2.  AI FAULT ANALYSIS"))
    story.append(Spacer(1, 0.08 * inch))

    analysis_rows = [
        ["Equipment Type", fault_analysis.get("equipment_type", "Unknown")],
        ["Symptoms", ", ".join(fault_analysis.get("symptoms", []))],
        ["Severity", fault_analysis.get("severity", "Unknown")],
        ["Likely Root Cause", fault_analysis.get("likely_root_cause", "Unknown")],
    ]
    analysis_table = Table(analysis_rows, colWidths=[1.5 * inch, 5.5 * inch])
    analysis_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1), DARK_BLUE),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [LIGHT_GRAY, WHITE]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
    ]))
    story.append(analysis_table)
    story.append(Spacer(1, 0.18 * inch))

    # ── Section 3: Parts Recommendations ─────────────────────────────────────
    story.append(section_header("3.  PARTS RECOMMENDATIONS"))
    story.append(Spacer(1, 0.08 * inch))

    # Table header
    parts_header = ["#", "SKU", "Part Name", "Conf.", "Reason", "Price", "Avail."]
    parts_data = [parts_header]

    for rec in recommendations:
        conf = rec.get("confidence", "Low")
        conf_color = CONFIDENCE_COLORS.get(conf, BLACK)
        parts_data.append([
            str(rec.get("rank", "")),
            rec.get("sku", ""),
            rec.get("name", ""),
            conf,
            rec.get("reason", ""),
            f"${rec.get('price_usd', 0):.2f}",
            rec.get("availability", ""),
        ])

    col_widths = [0.3 * inch, 0.85 * inch, 1.55 * inch, 0.45 * inch, 2.45 * inch, 0.6 * inch, 0.7 * inch]
    parts_table = Table(parts_data, colWidths=col_widths)

    # Build per-cell confidence colors
    table_styles = [
        ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (5, 0), (5, -1), "RIGHT"),
    ]
    # Color confidence cells
    for row_idx, rec in enumerate(recommendations, start=1):
        conf = rec.get("confidence", "Low")
        conf_color = CONFIDENCE_COLORS.get(conf, BLACK)
        table_styles.append(("TEXTCOLOR", (3, row_idx), (3, row_idx), conf_color))
        table_styles.append(("FONTNAME", (3, row_idx), (3, row_idx), "Helvetica-Bold"))

    parts_table.setStyle(TableStyle(table_styles))
    story.append(parts_table)
    story.append(Spacer(1, 0.18 * inch))

    # ── Section 4: Technician Notes ───────────────────────────────────────────
    story.append(section_header("4.  TECHNICIAN NOTES"))
    story.append(Spacer(1, 0.08 * inch))

    # Ruled lines for handwriting
    notes_style = ParagraphStyle("Notes", fontSize=9, fontName="Helvetica", textColor=MID_GRAY, leading=20)
    for _ in range(5):
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
        story.append(Spacer(1, 0.22 * inch))

    story.append(Spacer(1, 0.1 * inch))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE))
    story.append(Spacer(1, 0.06 * inch))
    footer_style = ParagraphStyle(
        "Footer", fontSize=8, fontName="Helvetica", textColor=MID_GRAY, alignment=TA_CENTER
    )
    story.append(Paragraph(
        f"Generated offline by FieldBrain v1.0  |  Report ID: {report_id}  |  "
        f"All AI processing performed locally — no data transmitted",
        footer_style,
    ))

    doc.build(story)
    return filepath
