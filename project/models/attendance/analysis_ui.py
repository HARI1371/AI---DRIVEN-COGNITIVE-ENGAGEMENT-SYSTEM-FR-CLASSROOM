import sys
from pathlib import Path

# 🔥 ADD ROOT PATH (VERY IMPORTANT)
sys.path.append(str(Path(__file__).resolve().parents[3]))

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from database import get_attendance

# ✅ IMPORT CONFIG
from project.config import DB_FILE, REPORT_TXT, REPORT_PDF

# ---------------- DATABASE FUNCTIONS ----------------

def get_marks_by_roll(roll):
    conn = sqlite3.connect(DB_FILE)   # ✅ FIXED
    cursor = conn.cursor()

    roll = roll.strip()

    cursor.execute("SELECT exam_type, marks FROM marks WHERE roll_no=?", (roll,))
    data = cursor.fetchall()

    conn.close()
    return data


def get_class_data():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT roll_no, exam_type, marks FROM marks")
    data = cursor.fetchall()

    conn.close()

    students = {}

    for roll, exam, mark in data:
        roll = str(roll).strip()

        try:
            mark = int(mark)
        except:
            mark = 0

        if roll not in students:
            students[roll] = {
                "total": 0,
                "count": 0
            }

        students[roll]["total"] += mark
        students[roll]["count"] += 1

    # 🔥 Convert to list with average
    result = []

    for roll, info in students.items():
        total = info["total"]
        count = info["count"]
        avg = round(total / count, 2) if count > 0 else 0

        result.append((roll, total, count, avg))

    # 🔥 Sort by average (BEST LOGIC)
    result.sort(key=lambda x: x[3], reverse=True)

    return result


# ---------------- UI SETUP ----------------

root = tk.Tk()
root.attributes('-topmost', True)
root.update()
root.attributes('-topmost', False)
root.title("Student Analysis Dashboard")
root.attributes("-fullscreen", True)
root.configure(bg="white")
root.bind("<Return>", lambda e: show_by_roll())

# EXIT BUTTON (TOP RIGHT)
close_btn = tk.Button(root, text="❌", font=("Arial", 14, "bold"),
                      bg="red", fg="white", command=root.destroy)
close_btn.place(relx=0.97, rely=0.02)

# TITLE
tk.Label(root, text="Student Analysis Dashboard",
         font=("Arial", 24, "bold"),
         bg="white").pack(pady=20)

# INPUT FRAME
input_frame = tk.Frame(root, bg="white")
input_frame.pack()

tk.Label(input_frame, text="Enter Roll No:",
         font=("Arial", 16),
         bg="white").grid(row=0, column=0, padx=10)

entry_roll = tk.Entry(input_frame, font=("Arial", 16))
entry_roll.grid(row=0, column=1, padx=10)
entry_roll.focus()

# ---------------- TABLE ----------------

columns = ("Roll No", "Details")

tree = ttk.Treeview(root, columns=columns, show="headings", height=20)

tree.heading("Roll No", text="Roll No")
tree.heading("Details", text="Details")

tree.pack(fill="both", expand=True, padx=20, pady=20)

# CLEAR FUNCTION
def clear_table():
    tree.delete(*tree.get_children())

# ---------------- FUNCTIONS ----------------

# 🔍 BY ROLL
def show_by_roll():
    roll = entry_roll.get().strip()

    if not roll:
        messagebox.showerror("Error", "Enter Roll No")
        return

    data = get_marks_by_roll(roll)

    clear_table()

    if not data:
        messagebox.showwarning("No Data", "No marks found")
        return

    total = 0
    count = 0

    # ---------------- MARKS ----------------
    for exam, mark in data:
        tree.insert("", "end", values=(roll, f"{exam} : {mark}"))

        try:
            mark = int(mark)
            total += int(mark)
            count += 1
        except:
            pass

    # ---------------- TOTAL ----------------
    tree.insert("", "end", values=(roll, "----------------------"))
    # 🔥 Dynamic max total (VERY IMPORTANT)
    
    max_total = count * 100
    
    tree.insert("", "end", values=(roll, f"TOTAL : {total}/{max_total}"))
    
    
    
    tree.insert("", "end", values=(roll, "==== STUDENT REPORT ===="))
    
    # ---------------- AVERAGE ----------------
    avg = round(total / count, 2) if count > 0 else 0
    tree.insert("", "end", values=(roll, f"AVERAGE : {avg}"))
    
    tree.insert("", "end", values=(roll, "==== STUDENT REPORT ===="))

    # ---------------- ATTENDANCE ----------------
    att = get_attendance(roll)

    if att:
        total_classes, attended = att
        try:
            percentage = round((attended / total_classes) * 100, 2)
        except:
            percentage = 0

        tree.insert("", "end", values=(roll, f"ATTENDANCE : {percentage}%"))
    else:
        percentage = 0
        tree.insert("", "end", values=(roll, "ATTENDANCE : No Data"))

    # ---------------- FLAGS ----------------
    flag_msg = ""

    if avg < 40:
        flag_msg += "Low Marks ⚠ "

    if percentage < 75:
        flag_msg += "Low Attendance ⚠ "

    if flag_msg:
        tree.insert("", "end", values=(roll, f"FLAG: {flag_msg}"))
        messagebox.showwarning("Alert", flag_msg)


# 📊 WHOLE CLASS
def show_class():
    data = get_class_data()

    clear_table()

    if not data:
        messagebox.showwarning("No Data", "No records available")
        return

    rank = 1

    for roll, total, count, avg in data:
        max_total = count * 100

        tree.insert("", "end",
                    values=(roll, f"🏆 Rank {rank} → TOTAL: {total}/{max_total} | AVG: {avg}%"))

        rank += 1


def export_report():
    data = tree.get_children()

    if not data:
        messagebox.showerror("Error", "No data to export")
        return

    with open(REPORT_TXT, "w") as f:   # ✅ FIXED
        for row in data:
            values = tree.item(row)["values"]
            f.write(f"{values[0]} - {values[1]}\n")

    messagebox.showinfo("Success", "Report saved as report.txt")
    

def show_graph():
    import matplotlib.pyplot as plt

    roll = entry_roll.get().strip()

    if not roll:
        messagebox.showerror("Error", "Enter Roll No")
        return

    data = get_marks_by_roll(roll)

    if not data:
        messagebox.showwarning("No Data", "No marks found")
        return

    exams = []
    marks = []

    for exam, mark in data:
        exams.append(exam)
        try:
            marks.append(int(mark))
        except:
            marks.append(0)

    plt.figure()
    plt.plot(exams, marks, marker='o')
    plt.title(f"Marks Graph - Roll {roll}")
    plt.xlabel("Exam")
    plt.ylabel("Marks")
    plt.grid()

    plt.show()
    

def export_pdf(mode="single"):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    doc = SimpleDocTemplate(str(REPORT_PDF))   # ✅ FIXED
    styles = getSampleStyleSheet()

    content = []

    if mode == "single":
        roll = entry_roll.get().strip()

        if not roll:
            messagebox.showerror("Error", "Enter Roll No")
            return

        data = get_marks_by_roll(roll)

        if not data:
            messagebox.showwarning("No Data", "No marks found")
            return

        content.append(Paragraph(f"Student Report - {roll}", styles["Title"]))
        content.append(Spacer(1, 10))

        total = 0
        count = 0

        for exam, mark in data:
            if exam in selected_exams and not selected_exams[exam].get():
                continue

            content.append(Paragraph(f"{exam} : {mark}", styles["Normal"]))
            try:
                total += int(mark)
                count += 1
            except:
                pass

        avg = round(total / count, 2) if count else 0

        content.append(Spacer(1, 10))
        content.append(Paragraph(f"TOTAL : {total}", styles["Normal"]))
        content.append(Paragraph(f"AVERAGE : {avg}", styles["Normal"]))

    elif mode == "class":
        data = get_total_marks()

        content.append(Paragraph("Class Report", styles["Title"]))
        content.append(Spacer(1, 10))

        rank = 1
        for roll, total in data:
            content.append(Paragraph(f"Rank {rank} - {roll} : {total}", styles["Normal"]))
            rank += 1

    doc.build(content)

    messagebox.showinfo("Success", "PDF Exported as report.pdf")
    

def send_email():
    import smtplib
    from email.message import EmailMessage
    import os
    from tkinter import messagebox

    try:
        msg = EmailMessage()
        msg['Subject'] = "Student Report"
        msg['From'] = "harih1371@gmail.com"
        msg['To'] = "harih1371@gmail.com"

        msg.set_content("Attached is the student report.")

        with open(REPORT_PDF, "rb") as f:   # ✅ FIXED
            msg.add_attachment(
                f.read(),
                maintype='application',
                subtype='pdf',
                filename="report.pdf"
            )

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login("harih1371@gmail.com", "kppl csqt tzxj otpi")
        print(os.path.exists(REPORT_PDF))
        server.send_message(msg)
        server.quit()

        if REPORT_PDF.exists():   # ✅ FIXED
            os.remove(REPORT_PDF)

        messagebox.showinfo("Success", "Email sent and PDF deleted!")

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ---------------- BUTTONS ----------------

btn_frame = tk.Frame(root, bg="white")
btn_frame.pack(pady=10)

selected_exams = {}

filter_frame = tk.Frame(root, bg="white")
filter_frame.pack(pady=5)

tk.Label(filter_frame, text="Select Exams:",
         font=("Arial", 12, "bold"),
         bg="white").pack()

for exam in ["CAT1", "CAT2", "MODEL"]:
    var = tk.BooleanVar(value=True)
    tk.Checkbutton(filter_frame,
                   text=exam,
                   variable=var,
                   bg="white",
                   font=("Arial", 11)).pack(side="left", padx=10)
    selected_exams[exam] = var

tk.Button(btn_frame, text="By Roll No",
          font=("Arial", 14),
          bg="blue", fg="white",
          padx=20, command=show_by_roll).grid(row=0, column=0, padx=20)

tk.Button(btn_frame, text="Whole Class",
          font=("Arial", 14),
          bg="green", fg="white",
          padx=20, command=show_class).grid(row=0, column=1, padx=20)

tk.Button(btn_frame, text="Show Graph",
          font=("Arial", 14),
          bg="orange", fg="white",
          command=show_graph).grid(row=0, column=4, padx=20)

tk.Button(btn_frame, text="Export Single PDF",
          font=("Arial", 14),
          bg="purple", fg="white",
          command=lambda: export_pdf("single")).grid(row=0, column=5, padx=10)

tk.Button(btn_frame, text="Export Class PDF",
          font=("Arial", 14),
          bg="brown", fg="white",
          command=lambda: export_pdf("class")).grid(row=0, column=6, padx=10)

tk.Button(btn_frame, text="Send Email",
          font=("Arial", 14),
          bg="orange", fg="white",
          command=send_email).grid(row=0, column=7, padx=10)

root.bind("<Escape>", lambda e: root.destroy())

root.mainloop()