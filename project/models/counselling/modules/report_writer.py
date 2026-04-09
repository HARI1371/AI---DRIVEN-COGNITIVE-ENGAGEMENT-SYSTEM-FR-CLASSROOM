import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))
from project.config import BASE_DIR

def save_report(report_text):

    filename = BASE_DIR / "ai_counselling_report.txt"

    with open(str(filename), "w", encoding="utf-8") as file:
        file.write(report_text)

    return filename