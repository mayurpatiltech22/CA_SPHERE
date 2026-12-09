import os
import re
from pathlib import Path
from datetime import datetime

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


# ==========================================
# CONFIGURATION
# ==========================================

BACKEND_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BACKEND_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# FILE NAME GENERATOR
# ==========================================

def generate_filename(report_name, extension):

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        report_name
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    return f"{safe_name}_{timestamp}.{extension}"


# ==========================================
# PDF REPORT GENERATOR
# ==========================================

def generate_pdf_report(
    report_title,
    sections,
    filename=None
):

    if not report_title:
        raise ValueError("Report title is required")

    if not isinstance(sections, list):
        raise ValueError("Sections must be a list")

    if filename is None:
        filename = generate_filename(
            report_title,
            "pdf"
        )

    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise ValueError("Invalid PDF filename")

    file_path = REPORT_DIR / filename

    document = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=50,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1F4E78"),
        spaceBefore=15,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    elements = []

    elements.append(
        Paragraph(report_title, title_style)
    )

    elements.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            normal_style
        )
    )

    elements.append(Spacer(1, 20))

    for section in sections:

        heading = section.get("heading", "")

        content = section.get("content", "")

        elements.append(
            Paragraph(str(heading), heading_style)
        )

        if isinstance(content, list):

            table = Table(
                content,
                repeatRows=1
            )

            table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#17365D")),

                    ("TEXTCOLOR", (0, 0), (-1, 0),
                     colors.white),

                    ("GRID", (0, 0), (-1, -1), 0.5,
                     colors.grey),

                    ("PADDING", (0, 0), (-1, -1), 7),

                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
                ])
            )

            elements.append(table)

        else:

            safe_content = str(content).replace(
                "&", "&amp;"
            ).replace(
                "<", "&lt;"
            ).replace(
                ">", "&gt;"
            ).replace(
                "\n", "<br/>"
            )

            elements.append(
                Paragraph(
                    safe_content,
                    normal_style
                )
            )

        elements.append(Spacer(1, 12))

    document.build(elements)

    return {
        "success": True,
        "file_path": str(file_path),
        "filename": filename,
        "format": "PDF"
    }


# ==========================================
# EXCEL REPORT GENERATOR
# ==========================================

def generate_excel_report(
    report_title,
    sheets,
    filename=None
):

    if not report_title:
        raise ValueError("Report title is required")

    if not isinstance(sheets, dict) or not sheets:
        raise ValueError("Sheets must be a non-empty dictionary")

    if filename is None:
        filename = generate_filename(
            report_title,
            "xlsx"
        )

    if Path(filename).name != filename or not filename.lower().endswith(".xlsx"):
        raise ValueError("Invalid Excel filename")

    file_path = REPORT_DIR / filename

    with pd.ExcelWriter(
        file_path,
        engine="openpyxl"
    ) as writer:

        for sheet_name, data in sheets.items():

            safe_sheet_name = re.sub(
                r"[\[\]:*?/\\]",
                "_",
                str(sheet_name)
            )[:31] or "Sheet"

            if isinstance(data, pd.DataFrame):

                dataframe = data

            else:

                dataframe = pd.DataFrame(data)

            dataframe.to_excel(
                writer,
                sheet_name=safe_sheet_name,
                index=False
            )

            worksheet = writer.sheets[safe_sheet_name]

            # Format header
            for cell in worksheet[1]:

                cell.font = cell.font.copy(
                    bold=True,
                    color="FFFFFF"
                )

                cell.fill = cell.fill.copy(
                    fill_type="solid",
                    fgColor="17365D"
                )

            # Automatic column width
            for column in worksheet.columns:

                max_length = 0

                column_letter = column[0].column_letter

                for cell in column:

                    if cell.value is not None:

                        max_length = max(
                            max_length,
                            len(str(cell.value))
                        )

                worksheet.column_dimensions[
                    column_letter
                ].width = min(max_length + 4, 40)

    return {
        "success": True,
        "file_path": str(file_path),
        "filename": filename,
        "format": "Excel"
    }