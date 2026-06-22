from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import datetime

STATUS_COLORS = {
    "pass": colors.HexColor("#22c55e"),
    "fail": colors.HexColor("#ef4444"),
    "warning": colors.HexColor("#f59e0b"),
}

STATUS_LABELS = {
    "pass": "✓ PASS",
    "fail": "✗ FAIL",
    "warning": "⚠ WARN",
}

def generate_pdf_report(result, output_path):
    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle("Title", fontSize=22, textColor=colors.HexColor("#1e293b"),
                                 spaceAfter=4, alignment=TA_CENTER, fontName="Helvetica-Bold")
    sub_style = ParagraphStyle("Sub", fontSize=11, textColor=colors.HexColor("#64748b"),
                               spaceAfter=2, alignment=TA_CENTER)

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Automated Compliance Report", title_style))
    story.append(Paragraph(f"URL: {result.get('url', 'N/A')}", sub_style))
    story.append(Paragraph(f"Scanned: {result.get('timestamp', 'N/A')}", sub_style))
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#3b82f6")))
    story.append(Spacer(1, 0.5*cm))

    # Score Summary
    score = result.get("score", 0)
    risk = result.get("risk", "Unknown")
    risk_color = {"Low": colors.HexColor("#22c55e"), "Medium": colors.HexColor("#f59e0b"),
                  "High": colors.HexColor("#ef4444")}.get(risk, colors.grey)

    summary_data = [
        ["Compliance Score", "Risk Level", "Passed", "Failed", "Warnings"],
        [f"{score}/100", risk,
         str(result.get("passed", 0)),
         str(result.get("failed", 0)),
         str(result.get("warnings", 0))],
    ]

    summary_table = Table(summary_data, colWidths=[3.5*cm, 3*cm, 2.5*cm, 2.5*cm, 2.5*cm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
        ("FONTSIZE", (0, 1), (-1, -1), 14),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (1, 1), (1, 1), risk_color),
        ("TEXTCOLOR", (2, 1), (2, 1), colors.HexColor("#22c55e")),
        ("TEXTCOLOR", (3, 1), (3, 1), colors.HexColor("#ef4444")),
        ("TEXTCOLOR", (4, 1), (4, 1), colors.HexColor("#f59e0b")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 0.8*cm))

    # Detailed Checks by Category
    cat_title_style = ParagraphStyle("CatTitle", fontSize=13, textColor=colors.HexColor("#1e293b"),
                                     spaceBefore=12, spaceAfter=4, fontName="Helvetica-Bold")
    cell_style = ParagraphStyle("Cell", fontSize=9, leading=12)

    categories = result.get("categories", {})
    for cat_name, cat_data in categories.items():
        story.append(Paragraph(f"📋 {cat_name}", cat_title_style))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e1")))
        story.append(Spacer(1, 0.2*cm))

        table_data = [["Check", "Status", "Details", "Recommendation"]]
        for check in cat_data["checks"]:
            status = check["status"]
            row = [
                Paragraph(check["name"], cell_style),
                Paragraph(STATUS_LABELS[status], ParagraphStyle("s", fontSize=9, textColor=STATUS_COLORS[status], fontName="Helvetica-Bold")),
                Paragraph(check["message"][:120], cell_style),
                Paragraph(check.get("recommendation", "-")[:120], cell_style),
            ]
            table_data.append(row)

        t = Table(table_data, colWidths=[4*cm, 1.8*cm, 5.5*cm, 5.5*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#334155")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e2e8f0")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.3*cm))

    # Footer
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")))
    footer_style = ParagraphStyle("Footer", fontSize=8, textColor=colors.grey, alignment=TA_CENTER, spaceBefore=6)
    story.append(Paragraph("Generated by Automated Compliance Checker • For informational purposes only • Consult a legal professional for advice", footer_style))

    doc.build(story)
