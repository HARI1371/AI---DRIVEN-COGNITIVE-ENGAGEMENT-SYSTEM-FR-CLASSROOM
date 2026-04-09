import tkinter as tk
from tkinter import ttk, messagebox

# --- PROFESSIONAL COLOR PALETTE ---
BG_COLOR = "#f8fafc"      # Slate 50 (Very light gray-blue)
CARD_BG = "#ffffff"       # Pure White
PRIMARY_BLUE = "#3b82f6"  # Blue 500 (Modern Brand Blue)
HOVER_BLUE = "#2563eb"    # Blue 600
TEXT_MAIN = "#1e293b"     # Slate 800
TEXT_SUB = "#64748b"      # Slate 500
BORDER_COLOR = "#e2e8f0"  # Slate 200

def get_student_details():
    student_data = {}

    def on_hover(e):
        submit_btn.config(bg=HOVER_BLUE)

    def off_hover(e):
        submit_btn.config(bg=PRIMARY_BLUE)

    def submit():
        if not name_entry.get() or not roll_entry.get():
            messagebox.showwarning("Incomplete", "Please provide your name and roll number.")
            return

        student_data["name"] = name_entry.get()
        student_data["roll"] = roll_entry.get()
        student_data["dept"] = dept_entry.get()
        student_data["year"] = year_box.get()
        window.destroy()

    window = tk.Tk()
    window.title("ZEN-BOT | INTAKE SESSION")
    window.geometry("500x720")
    window.configure(bg=BG_COLOR)
    window.resizable(False, False)

    # --- 1. CLEAN HEADER ---
    header = tk.Frame(window, bg=CARD_BG, pady=30)
    header.pack(fill="x")
    
    tk.Label(header, text="Student Profile", font=("Inter", 20, "bold"), 
             bg=CARD_BG, fg=TEXT_MAIN).pack()
    tk.Label(header, text="Enter your academic credentials to proceed", 
             font=("Inter", 10), bg=CARD_BG, fg=TEXT_SUB).pack(pady=(5, 0))

    # --- 2. CENTERED FORM CARD ---
    # This acts as the "inner shadow" card
    card = tk.Frame(window, bg=CARD_BG, padx=40, pady=20, 
                    highlightthickness=1, highlightbackground=BORDER_COLOR)
    card.place(relx=0.5, rely=0.48, anchor="center", width=420)

    def create_modern_field(parent, label_text, placeholder=""):
        # Label
        tk.Label(parent, text=label_text, font=("Inter", 9, "bold"), 
                 bg=CARD_BG, fg=TEXT_SUB).pack(anchor="w", pady=(15, 5))
        
        # Entry Wrap (for padding/border effect)
        entry_frame = tk.Frame(parent, bg="#f1f5f9", padx=10, pady=8)
        entry_frame.pack(fill="x")
        
        entry = tk.Entry(entry_frame, font=("Inter", 11), bg="#f1f5f9", 
                         fg=TEXT_MAIN, relief="flat", insertbackground=PRIMARY_BLUE)
        entry.pack(fill="x")
        return entry

    name_entry = create_modern_field(card, "FULL NAME")
    roll_entry = create_modern_field(card, "ROLL NUMBER / STUDENT ID")
    dept_entry = create_modern_field(card, "DEPARTMENT")

    # Year Selector with Modern Styling
    tk.Label(card, text="CURRENT ACADEMIC YEAR", font=("Inter", 9, "bold"), 
             bg=CARD_BG, fg=TEXT_SUB).pack(anchor="w", pady=(15, 5))
    
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("TCombobox", fieldbackground="#f1f5f9", background="#f1f5f9", 
                    arrowcolor=PRIMARY_BLUE, bordercolor="#f1f5f9", relief="flat")
    
    year_box = ttk.Combobox(card, values=["1st Year", "2nd Year", "3rd Year", "4th Year"],
                            state="readonly", font=("Inter", 11))
    year_box.current(3)
    year_box.pack(fill="x", ipady=5)

    # --- 3. PERSISTENT FOOTER ---
    footer = tk.Frame(window, bg=BG_COLOR, pady=30)
    footer.pack(side="bottom", fill="x")

    submit_btn = tk.Button(
        footer,
        text="START SESSION",
        font=("Inter", 11, "bold"),
        bg=PRIMARY_BLUE,
        fg="white",
        activebackground=HOVER_BLUE,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        command=submit,
        width=25,
        pady=12
    )
    submit_btn.pack()
    
    submit_btn.bind("<Enter>", on_hover)
    submit_btn.bind("<Leave>", off_hover)

    tk.Label(footer, text="🔒 Secure Student Data Entry", 
             font=("Inter", 8), bg=BG_COLOR, fg=TEXT_SUB).pack(pady=(10, 0))

    # Center window on screen
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    x = (window.winfo_screenwidth() // 2) - (width // 2)
    y = (window.winfo_screenheight() // 2) - (height // 2)
    window.geometry(f'{width}x{height}+{x}+{y}')

    window.mainloop()
    return student_data

if __name__ == "__main__":
    # Example execution
    user_info = get_student_details()
    if user_info:
        print(f"Verified: {user_info['name']} ({user_info['roll']})")