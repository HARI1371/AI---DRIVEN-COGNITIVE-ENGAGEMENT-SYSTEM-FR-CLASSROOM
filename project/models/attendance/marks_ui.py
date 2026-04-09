import tkinter as tk
from tkinter import messagebox, ttk
from database import add_mark

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

from project.config import DB_FILE

import os
print("DB PATH:", DB_FILE)

root = tk.Tk()
root.attributes('-topmost', True)
root.update()
root.attributes('-topmost', False)
root.title("Marks Entry")
root.attributes("-fullscreen", True)
root.configure(bg="#0f172a")

# ------------------ CENTER FRAME ------------------
frame = tk.Frame(root, bg="#1e293b", padx=40, pady=40)
frame.place(relx=0.5, rely=0.5, anchor="center")

# TITLE
tk.Label(frame, text="Marks Entry",
         font=("Segoe UI", 22, "bold"),
         bg="#1e293b", fg="white").grid(row=0, column=0, columnspan=2, pady=20)

# ENTRY STYLE
def create_entry(label, row):
    tk.Label(frame, text=label,
             font=("Segoe UI", 14),
             bg="#1e293b", fg="white").grid(row=row, column=0, pady=10, sticky="w")

    entry = tk.Entry(frame,
                     font=("Segoe UI", 14),
                     bg="#334155",
                     fg="white",
                     insertbackground="white",
                     relief="flat")
    entry.grid(row=row, column=1, pady=10, ipady=6, padx=10)
    return entry

# INPUTS
entry_roll = create_entry("Roll No", 1)

# EXAM DROPDOWN
tk.Label(frame, text="Exam Type",
         font=("Segoe UI", 14),
         bg="#1e293b", fg="white").grid(row=2, column=0, pady=10, sticky="w")

exam_var = tk.StringVar()
exam_dropdown = ttk.Combobox(frame,
                             textvariable=exam_var,
                             values=["CAT1", "CAT2", "MODEL"],
                             font=("Segoe UI", 14),
                             state="readonly")
exam_dropdown.grid(row=2, column=1, pady=10)

# CLASS TEST
entry_ct = create_entry("Class Test No", 3)

# MARKS
entry_marks = create_entry("Marks", 4)

# ------------------ SAVE FUNCTION ------------------
def save_marks():
    roll = entry_roll.get().strip()
    exam = exam_var.get()
    ct_no = entry_ct.get()
    marks = entry_marks.get()

    # VALIDATION
    if not roll or not marks:
        messagebox.showerror("Error", "Fill required fields")
        return

    if not exam and not ct_no:
        messagebox.showerror("Error", "Select exam type or enter CT number")
        return

    # EXAM LOGIC
    if ct_no:
        exam_type = f"CT{ct_no}"
    else:
        exam_type = exam

    add_mark(roll, exam_type, marks)

    # SUCCESS MESSAGE (small)
    status_label.config(text="✔ Saved", fg="lightgreen")

    # 🔥 CLEAR FIELDS (FAST ENTRY)
    entry_marks.delete(0, tk.END)
    entry_ct.delete(0, tk.END)

    # KEEP ROLL NO (important for same student multiple entries)

    # FOCUS BACK TO MARKS
    entry_marks.focus()

# ------------------ BUTTON ------------------
btn = tk.Button(frame,
                text="Save Marks",
                font=("Segoe UI", 16, "bold"),
                bg="#22c55e",
                fg="white",
                padx=20, pady=10,
                relief="flat",
                command=save_marks)
btn.grid(row=5, column=0, columnspan=2, pady=20)

# HOVER EFFECT
def on_enter(e):
    btn.config(bg="#16a34a")

def on_leave(e):
    btn.config(bg="#22c55e")

btn.bind("<Enter>", on_enter)
btn.bind("<Leave>", on_leave)

status_label = tk.Label(frame, text="", bg="#1e293b",
                        font=("Segoe UI", 12))
status_label.grid(row=6, column=0, columnspan=2)

# CLOSE BUTTON (TOP RIGHT ❌)
def close_app():
    root.destroy()

close_btn = tk.Label(root, text="✖",
                     font=("Segoe UI", 18, "bold"),
                     bg="#0f172a", fg="white",
                     cursor="hand2")
close_btn.place(relx=0.98, rely=0.02)

close_btn.bind("<Enter>", lambda e: close_btn.config(fg="red"))
close_btn.bind("<Leave>", lambda e: close_btn.config(fg="white"))
close_btn.bind("<Button-1>", lambda e: close_app())

# ESC EXIT
root.bind("<Escape>", lambda e: root.destroy())

root.mainloop()