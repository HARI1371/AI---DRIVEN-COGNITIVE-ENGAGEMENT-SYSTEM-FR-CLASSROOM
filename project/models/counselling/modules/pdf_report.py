import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from datetime import datetime

from project.config import BASE_DIR

def generate_pdf_report(student, ai_report):

    filename = str(BASE_DIR / f"Counselling_Report_{student['roll']}.pdf")
    
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'Title',
        parent=styles['Title'],
        alignment=1
    )

    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2']
    )

    normal_style = styles['Normal']

    story = []

    # ----------------------
    # LOGO
    # ----------------------

    try:
        logo = Image(str(BASE_DIR / "project/logo.png"), width=70, height=70)
        logo.hAlign = "LEFT"
        story.append(logo)
    except:
        pass

    story.append(Spacer(1,20))

    # ----------------------
    # TITLE
    # ----------------------

    story.append(Paragraph("AI STUDENT COUNSELLING REPORT", title_style))

    story.append(Spacer(1,20))

    # ----------------------
    # STUDENT DETAILS
    # ----------------------

    story.append(Paragraph("<b>Student Information</b>", heading_style))

    story.append(Spacer(1,10))

    story.append(Paragraph(f"Name: {student['name']}", normal_style))
    story.append(Paragraph(f"Roll Number: {student['roll']}", normal_style))
    story.append(Paragraph(f"Department: {student['dept']}", normal_style))
    story.append(Paragraph(f"Year: {student['year']}", normal_style))

    story.append(Spacer(1,20))

    # ----------------------
    # AI REPORT CONTENT
    # ----------------------

    story.append(Paragraph("<b>AI Counselling Analysis</b>", heading_style))

    story.append(Spacer(1,10))

    for line in ai_report.split("\n"):

        if line.strip() == "":
            story.append(Spacer(1,10))
        else:
            story.append(Paragraph(line, normal_style))

    story.append(Spacer(1,30))

    # ----------------------
    # SIGNATURE
    # ----------------------

    story.append(Paragraph(
        "Counsellor Signature: ____________________________",
        normal_style
    ))

    story.append(Spacer(1,10))

    story.append(Paragraph(
        f"Report Generated On: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
        normal_style
    ))

    # ----------------------
    # BUILD PDF
    # ----------------------

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=40,
        bottomMargin=40
    )

    doc.build(story)

    return filename