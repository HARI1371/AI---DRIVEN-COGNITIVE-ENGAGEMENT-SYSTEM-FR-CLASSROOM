import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))
from project.config import BASE_DIR

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime



def generate_report(student, answers, ai_report):

    filename = BASE_DIR / f"report_{student['roll']}.pdf"

    c = canvas.Canvas(str(filename), pagesize=letter)
    width, height = letter

    y = height - 50


    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, y, "AI COUNSELLING REPORT")

    y -= 40


    # Student Details
    c.setFont("Helvetica", 12)

    c.drawString(50, y, f"Name: {student['name']}")
    y -= 20

    c.drawString(50, y, f"Roll: {student['roll']}")
    y -= 20

    c.drawString(50, y, f"Department: {student['dept']}")
    y -= 20

    c.drawString(50, y, f"Year: {student['year']}")
    y -= 30


    # Questions & Answers
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Question Analysis")
    y -= 20

    c.setFont("Helvetica", 11)

    for q, a in answers:

        c.drawString(50, y, f"Q: {q}")
        y -= 15

        c.drawString(70, y, f"A: {a}")
        y -= 25


    # AI Analysis
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "AI Psychological Analysis")
    y -= 20

    c.setFont("Helvetica", 11)

    c.drawString(50, y, f"Stress Score: {ai_report['stress_score']}")
    y -= 20

    c.drawString(50, y, f"Anxiety Level: {ai_report['anxiety']}")
    y -= 30


    # Observations
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Behaviour Observations")
    y -= 20

    c.setFont("Helvetica", 11)

    for obs in ai_report["observations"]:
        c.drawString(60, y, f"- {obs}")
        y -= 15


    y -= 20


    # Activities
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Recommended Student Activities")
    y -= 20

    c.setFont("Helvetica", 11)

    for act in ai_report["activities"]:
        c.drawString(60, y, f"- {act}")
        y -= 15


    y -= 20


    # Counsellor Suggestions
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Counsellor Suggested Actions")
    y -= 20

    c.setFont("Helvetica", 11)

    for act in ai_report["counsellor_actions"]:
        c.drawString(60, y, f"- {act}")
        y -= 15


    y -= 20


    # Timestamp
    c.drawString(50, y, f"Generated on: {datetime.now()}")


    c.save()

    return filename