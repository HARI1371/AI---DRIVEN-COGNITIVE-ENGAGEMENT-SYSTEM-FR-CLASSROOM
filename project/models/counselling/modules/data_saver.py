import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[4]))

import csv
from datetime import datetime

from project.config import BASE_DIR

def save_session(student, question, answer):

    file = BASE_DIR / "project/models/counselling/data/session_data.csv"

    with open(str(file), "a", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            student["name"],
            student["roll"],
            student["dept"],
            student["year"],
            question,
            answer,
            datetime.now()
        ])


def save_session_data(student, answers):
    """Save all session answers to CSV"""
    questions = [
        "How are you feeling today?",
        "What challenges are you currently facing?",
        "How do you manage stress?",
        "What are your academic concerns?"
    ]
    
    for question, answer in zip(questions, answers):
        save_session(student, question, answer)