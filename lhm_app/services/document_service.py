import io

from docx import Document
from docx.shared import Inches, Pt


def generate_hold_notice_docx(
    matter_name: str,
    custodian_name: str,
    hold_date: str,
    scope_description: str,
    obligations_text: str,
) -> bytes:
    doc = Document()

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    doc.add_heading("LEGAL HOLD NOTICE", level=0)

    doc.add_paragraph(f"Date: {hold_date}")
    doc.add_paragraph(f"To: {custodian_name}")
    doc.add_paragraph(f"Re: {matter_name}")

    doc.add_heading("Purpose", level=1)
    doc.add_paragraph(
        f"You are receiving this notice because you may have documents, "
        f"communications, or other materials relevant to the matter: {matter_name}."
    )

    doc.add_heading("Scope of Hold", level=1)
    doc.add_paragraph(scope_description)

    doc.add_heading("Your Obligations", level=1)
    doc.add_paragraph(obligations_text)

    doc.add_heading("Important", level=1)
    doc.add_paragraph(
        "Failure to preserve relevant materials may result in serious consequences, "
        "including court sanctions. If you have any questions about this hold or your "
        "obligations, please contact the Legal Department immediately."
    )

    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
