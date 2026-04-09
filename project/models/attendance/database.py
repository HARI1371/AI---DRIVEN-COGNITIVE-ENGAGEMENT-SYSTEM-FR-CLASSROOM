import sqlite3

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))


from project.config import DB_FILE

def connect_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # STUDENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no TEXT PRIMARY KEY,
            name TEXT,
            department TEXT,
            email TEXT
        )
    """)

    # MARKS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT,
            exam_type TEXT,
            marks INTEGER
        )
    """)

    # ✅ ATTENDANCE TABLE (NOW CORRECT)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            roll_no TEXT,
            total_classes INTEGER,
            attended INTEGER
        )
    """)

    conn.commit()
    conn.close()

# CALL FUNCTION
connect_db()





def add_student(roll, name, dept, email):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO students VALUES (?, ?, ?, ?)",
                       (roll, name, dept, email))
        conn.commit()
        conn.close()
        return True   # success

    except sqlite3.IntegrityError:
        conn.close()
        return False  # duplicate roll no
    
def get_all_students():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    conn.close()
    return data


def delete_student(roll):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE roll_no=?", (roll,))
    conn.commit()
    conn.close()
    
    
def add_mark(roll, exam, mark):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # CHECK EXISTING
    cursor.execute("""
        SELECT * FROM marks
        WHERE roll_no=? AND exam_type=?
    """, (roll, exam))

    data = cursor.fetchone()

    if data:
        # 🔄 UPDATE
        cursor.execute("""
            UPDATE marks
            SET marks=?
            WHERE roll_no=? AND exam_type=?
        """, (mark, roll, exam))
    else:
        # ➕ INSERT
        cursor.execute("""
            INSERT INTO marks (roll_no, exam_type, marks)
            VALUES (?, ?, ?)
        """, (roll, exam, mark))

    conn.commit()
    conn.close()
    
    
def get_marks_by_roll(roll):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT exam_type, marks FROM marks WHERE roll_no=?", (roll,))
    data = cursor.fetchall()

    conn.close()
    return data

def get_total_marks():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT roll_no, SUM(marks) as total
        FROM marks
        GROUP BY roll_no
        ORDER BY total DESC
    """)

    data = cursor.fetchall()
    conn.close()
    return data

def get_students():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT roll_no, name FROM students")
    data = cursor.fetchall()

    conn.close()
    return data


def add_attendance(roll, total, attended):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    roll = str(roll).strip()

    cursor.execute("DELETE FROM attendance WHERE roll_no=?", (roll,))
    cursor.execute("INSERT INTO attendance VALUES (?, ?, ?)", (roll, total, attended))

    conn.commit()
    conn.close()


def get_attendance(roll):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    roll = str(roll).strip()

    cursor.execute("SELECT total_classes, attended FROM attendance WHERE roll_no=?", (roll,))
    data = cursor.fetchone()

    conn.close()
    return data