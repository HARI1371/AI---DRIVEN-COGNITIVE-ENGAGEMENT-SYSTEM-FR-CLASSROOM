import sys
from pathlib import Path

# ROOT DIRECTORY
BASE_DIR = Path(__file__).resolve().parent.parent

# ATTENDANCE PATHS
ATTENDANCE_DIR = BASE_DIR / "project" / "models" / "attendance"

DATASET_PATH = ATTENDANCE_DIR / "dataset"
MODEL_FILE = ATTENDANCE_DIR / "face_encodings.pkl"
CREDENTIALS_FILE = ATTENDANCE_DIR / "credentials.json"
DB_FILE = ATTENDANCE_DIR / "students.db"
ATTENDANCE_RESULT = ATTENDANCE_DIR / "attendance_result.csv"

# OUTPUT FILES
REPORT_TXT = BASE_DIR / "report.txt"
REPORT_PDF = BASE_DIR / "report.pdf"