import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import tkinter as tk
from tkinter import ttk, messagebox
from database import get_all_students, delete_student

root = tk.Tk()
root.attributes('-topmost', True)
root.update()
root.attributes('-topmost', False)
root.title("Student Records")
root.attributes("-fullscreen", True)
root.configure(bg="white")

# ------------------ TOP BAR ------------------
top_bar = tk.Frame(root, bg="#f1f5f9", height=60)
top_bar.pack(fill="x")

title = tk.Label(top_bar, text="Student Dashboard",
                 font=("Segoe UI", 20, "bold"),
                 bg="#f1f5f9", fg="black")
title.pack(side="left", padx=20)

# CLOSE BUTTON ❌
def close_app():
    root.destroy()

close_btn = tk.Label(top_bar, text="✖",
                     font=("Segoe UI", 18, "bold"),
                     bg="#f1f5f9", fg="black", cursor="hand2")
close_btn.pack(side="right", padx=20)

def on_enter(e):
    close_btn.config(fg="red")

def on_leave(e):
    close_btn.config(fg="black")

close_btn.bind("<Enter>", on_enter)
close_btn.bind("<Leave>", on_leave)
close_btn.bind("<Button-1>", lambda e: close_app())

# ------------------ TABLE FRAME ------------------
frame = tk.Frame(root, bg="white")
frame.pack(fill="both", expand=True, padx=20, pady=20)

# STYLE
style = ttk.Style()
style.theme_use("default")

style.configure("Treeview",
                font=("Segoe UI", 14),
                rowheight=35,
                background="white",
                foreground="black",
                fieldbackground="white")

style.configure("Treeview.Heading",
                font=("Segoe UI", 16, "bold"),
                background="#e2e8f0",
                foreground="black")

style.map("Treeview",
          background=[("selected", "#93c5fd")])

# TABLE
columns = ("Roll No", "Name", "Department", "Email")

tree = ttk.Treeview(frame, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")

tree.pack(fill="both", expand=True)

# SCROLLBAR
scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
tree.configure(yscroll=scrollbar.set)
scrollbar.pack(side="right", fill="y")

# LOAD DATA
def load_data():
    for row in tree.get_children():
        tree.delete(row)

    for student in get_all_students():
        tree.insert("", "end", values=student)

load_data()

# ------------------ DELETE BUTTON ------------------
btn_frame = tk.Frame(root, bg="white")
btn_frame.pack(pady=10)

def delete_selected():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a student first")
        return

    values = tree.item(selected[0], "values")
    roll = values[0]

    confirm = messagebox.askyesno("Confirm", "Delete this student?")
    if confirm:
        delete_student(roll)
        load_data()
        messagebox.showinfo("Deleted", "Student removed")

delete_btn = tk.Button(btn_frame,
                       text="Delete Selected",
                       font=("Segoe UI", 16, "bold"),
                       bg="#ef4444",
                       fg="white",
                       padx=20, pady=10,
                       command=delete_selected)
delete_btn.pack()

# ESC EXIT
root.bind("<Escape>", lambda e: root.destroy())

root.mainloop()