import tkinter as tk
from database import add_student
from tkinter import messagebox


def save_student():
    roll = entry_roll.get()
    name = entry_name.get()
    dept = entry_dept.get()
    email = entry_email.get()

    success = add_student(roll, name, dept, email)

    if success:
        from tkinter import messagebox
        messagebox.showinfo("Success", "Student added successfully ✅")

        root.destroy()   # 🔥 CLOSE WINDOW

    else:
        from tkinter import messagebox
        messagebox.showerror("Error", "Roll number already exists ❌")
        
        
# MAIN WINDOW
root = tk.Tk()
root.attributes('-topmost', True)
root.update()
root.attributes('-topmost', False)
root.title("Student Manager")

# FULL SCREEN
root.attributes('-fullscreen', True)

# EXIT FULLSCREEN (ESC)
root.bind("<Escape>", lambda e: root.destroy())

# BACKGROUND COLOR
root.configure(bg="#0f172a")  # dark blue

# MAIN FRAME (CENTER CARD)
frame = tk.Frame(root, bg="#1e293b", padx=40, pady=40)
frame.place(relx=0.5, rely=0.5, anchor="center")

# TITLE
tk.Label(frame, text="Add Student",
         font=("Segoe UI", 24, "bold"),
         fg="white", bg="#1e293b").pack(pady=10)

# ENTRY STYLE FUNCTION
def create_entry(label_text):
    tk.Label(frame, text=label_text,
             font=("Segoe UI", 12),
             fg="white", bg="#1e293b").pack(anchor="w")

    entry = tk.Entry(frame,
                     font=("Segoe UI", 12),
                     bg="#334155",
                     fg="white",
                     insertbackground="white",
                     relief="flat")
    entry.pack(fill="x", pady=8, ipady=6)
    return entry

entry_roll = create_entry("Roll No")
entry_name = create_entry("Name")
entry_dept = create_entry("Department")
entry_email = create_entry("Email")

# BUTTON
btn = tk.Button(frame,
                text="Add Student",
                font=("Segoe UI", 14, "bold"),
                bg="#22c55e",
                fg="white",
                activebackground="#16a34a",
                relief="flat",
                command=save_student)
btn.pack(pady=20, fill="x", ipady=8)

root.mainloop()