import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
from datetime import datetime

from project.config import CREDENTIALS_FILE, DATASET_PATH, ATTENDANCE_RESULT

# =============================
# CONFIGURATION
# =============================
SPREADSHEET_ID = "14xI6rQg6G2NBd2y6eBVCQ6-Q8EoC-LhJap1B4Gz45RY"
DATE_TODAY = datetime.now().strftime("%d-%m-%Y")

# Ask period & subject
period = int(input("Enter Period Number (1-8): "))
subject = input("Enter Subject Name: ").strip()

period_column = f"P{period}_{subject}"

# =============================
# GOOGLE AUTH
# =============================
scopes = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(str(CREDENTIALS_FILE), scopes=scopes)

client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID)

# =============================
# LOAD STUDENTS
# =============================
students_df = pd.read_csv(DATASET_PATH / "student_details.csv")
students_df = students_df.sort_values("RollNo")

# =============================
# LOAD ATTENDANCE RESULT
# =============================
attendance_df = pd.read_csv(ATTENDANCE_RESULT)
attendance_df = attendance_df.set_index("RollNo")

# =============================
# GET / CREATE DATE SHEET
# =============================
try:
    worksheet = sheet.worksheet(DATE_TODAY)
except:
    worksheet = sheet.add_worksheet(
        title=DATE_TODAY,
        rows="200",
        cols="20"
    )
    worksheet.append_row(
        ["RollNo", "Name", "Dept", "Year"]
    )

# =============================
# READ HEADER
# =============================
header = worksheet.row_values(1)

if period_column not in header:
    worksheet.update_cell(1, len(header) + 1, period_column)
    header.append(period_column)

col_index = header.index(period_column) + 1

# =============================
# UPDATE ROWS
# =============================
row = 2
for _, student in students_df.iterrows():
    roll = student["RollNo"]
    name = student["Name"]
    dept = student["Department"]
    year = student["Year"]

    worksheet.update_cell(row, 1, roll)
    worksheet.update_cell(row, 2, name)
    worksheet.update_cell(row, 3, dept)
    worksheet.update_cell(row, 4, year)

    status = attendance_df.loc[roll]["Status"]
    worksheet.update_cell(row, col_index, status)

    row += 1

print(f"[SUCCESS] Attendance updated for {DATE_TODAY}, Period {period}")

