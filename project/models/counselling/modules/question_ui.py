import tkinter as tk
from tkinter import ttk, messagebox
import random

# --- MOCK IMPORTS (Using a dummy to ensure the code runs for you) ---
try:
    from modules.voice_recorder import start_recording, stop_recording
except ImportWarning:
    def start_recording(): pass
    def stop_recording(): return "Sample User Voice Data"

# --- PRO THEME PALETTE ---
BG_MAIN = "#0F172A"       # Deep Space Blue
CARD_BG = "#1E293B"       # Slate Blue
ACCENT_CYAN = "#22D3EE"   # Neon Cyan
ACCENT_PURPLE = "#818CF8" # Soft Indigo
REC_GLOW = "#F43F5E"      # Rose Red
TEXT_MAIN = "#F8FAFC"     # Ghost White

class QuestionWindow:
    def __init__(self, question, q_number, total_qs):
        self.window = tk.Tk()
        self.window.title(f"ZEN-BOT AI | STAGE {q_number}")
        self.window.geometry("850x600")
        self.window.configure(bg=BG_MAIN)
        
        self.question = question
        self.answer = ""
        self.is_recording = False
        
        self.setup_ui(q_number, total_qs)

    def setup_ui(self, q_num, total_qs):
        # 1. Glass-morphism Header
        header = tk.Frame(self.window, bg=CARD_BG, height=70)
        header.pack(fill="x", side="top")
        
        # Progress Bar
        progress_val = (q_num / total_qs) * 100
        style = ttk.Style()
        style.theme_use('default')
        style.configure("Ultra.Horizontal.TProgressbar", background=ACCENT_CYAN, troughcolor=BG_MAIN, thickness=4)
        self.bar = ttk.Progressbar(header, length=850, mode='determinate', style="Ultra.Horizontal.TProgressbar")
        self.bar.pack(side="bottom")
        self.bar['value'] = progress_val

        tk.Label(header, text=f"ASSESSMENT PHASE {q_num} / {total_qs}", 
                 font=("Inter", 9, "bold"), bg=CARD_BG, fg=ACCENT_PURPLE).pack(pady=(15, 0))

        # 2. Hero Question Section
        self.q_label = tk.Label(
            self.window, 
            text=self.question, 
            font=("Lexend", 22, "bold"), 
            fg=TEXT_MAIN, 
            bg=BG_MAIN, 
            wraplength=700,
            justify="center"
        )
        self.q_label.pack(pady=(60, 20))

        # 3. Visualizer
        self.canvas = tk.Canvas(self.window, width=300, height=180, bg=BG_MAIN, highlightthickness=0)
        self.canvas.pack()
        self.canvas.create_oval(100, 40, 200, 140, outline="#334155", width=2)
        self.core = self.canvas.create_oval(110, 50, 190, 130, fill=CARD_BG, outline=ACCENT_CYAN, width=2)
        
        self.status_lbl = tk.Label(self.window, text="READY FOR VOICE CAPTURE", 
                                   font=("Consolas", 10), bg=BG_MAIN, fg="#64748B")
        self.status_lbl.pack(pady=5)

        # 4. CONTROL CONTAINER (This keeps buttons in the same spot)
        self.control_frame = tk.Frame(self.window, bg=BG_MAIN)
        self.control_frame.pack(pady=20)

        self.start_btn = tk.Button(
            self.control_frame, text="START LISTENING", font=("Inter", 11, "bold"),
            bg=ACCENT_CYAN, fg=BG_MAIN, padx=40, pady=12, relief="flat",
            activebackground=ACCENT_CYAN, cursor="hand2", command=self.start_rec
        )
        self.start_btn.pack()

        # Next Button (Moving it "Higher" by placing it in the same frame later)
        self.next_btn = tk.Button(
            self.control_frame, text="FINALIZE RESPONSE →", font=("Inter", 11, "bold"),
            bg=BG_MAIN, fg=ACCENT_PURPLE, activebackground=ACCENT_PURPLE, 
            activeforeground="white", relief="flat", bd=1, highlightthickness=1,
            padx=40, pady=12, cursor="hand2", command=self.window.destroy
        )

    def animate_visualizer(self):
        if self.is_recording:
            s = random.randint(2, 10)
            self.canvas.coords(self.core, 110-s, 50-s, 190+s, 130+s)
            self.canvas.itemconfig(self.core, outline=REC_GLOW)
            self.window.after(60, self.animate_visualizer)
        else:
            self.canvas.coords(self.core, 110, 50, 190, 130)
            self.canvas.itemconfig(self.core, outline=ACCENT_CYAN)

    def start_rec(self):
        self.is_recording = True
        self.status_lbl.config(text="● SYSTEM IS RECORDING...", fg=REC_GLOW)
        self.start_btn.config(text="STOP & ANALYZE", bg=REC_GLOW, fg="white", command=self.stop_rec)
        self.animate_visualizer()
        try: start_recording()
        except: pass

    def stop_rec(self):
        self.is_recording = False
        try: self.answer = stop_recording()
        except: self.answer = "Voice capture simulated"
        
        self.status_lbl.config(text="✓ ANALYSIS STORED", fg="#10B981")
        
        # Pull the next button UP into the spot where the start button was
        self.start_btn.pack_forget() 
        self.next_btn.pack() # Appears immediately in the center frame

def ask_question(question, q_num, total_qs):
    app = QuestionWindow(question, q_num, total_qs)
    app.window.lift()
    app.window.attributes('-topmost', True)
    app.window.after(500, lambda: app.window.attributes('-topmost', False))
    app.window.mainloop()
    return app.answer

def ask_questions():
    questions = [
        "How are you feeling today?",
        "What challenges are you currently facing?",
        "How do you manage stress?",
        "What are your academic concerns?"
    ]
    answers = []
    total = len(questions)
    for idx, question in enumerate(questions, 1):
        answer = ask_question(question, idx, total)
        answers.append(answer)
    return answers

if __name__ == "__main__":
    results = ask_questions()
    print("Assessment Complete:", results)