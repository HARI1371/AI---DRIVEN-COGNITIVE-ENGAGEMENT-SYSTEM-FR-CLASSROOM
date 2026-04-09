import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# --- IMPORT YOUR EXISTING MODULES ---
from project.models.counselling.modules.student_form import get_student_details
from project.models.counselling.modules.question_ui import ask_questions
from project.models.counselling.modules.sentiment import detect_sentiment
from project.models.counselling.modules.gemini_analysis import generate_ai_report
from project.models.counselling.modules.pdf_report import generate_pdf_report
from project.models.counselling.modules.heartbeat_reader import get_heart_rate
from project.models.counselling.modules.cleanup import cleanup_files
from project.models.counselling.modules.data_saver import save_session_data
from project.models.counselling.modules.blink_detector import start_blink_detection, stop_blink_detection, get_blink_stats
from project.models.counselling.modules.email_sender import send_email

# --- UI CONFIG ---
BG_COLOR = "#f0f4f8"      # Soft Cloud Blue
PANEL_COLOR = "#ffffff"   # Clean White
ACCENT_COLOR = "#64b5f6"  # Calm Sky Blue
TEXT_COLOR = "#2c3e50"    # Deep Navy
SUCCESS_COLOR = "#81c784" # Soft Sage Green
CAMERA_INDEX = 1
ACCENT_BLUE = "#89b4fa"

class CounsellingSystemUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI STUDENT COUNSELLOR")
        self.root.geometry("700x650")
        self.root.configure(bg=BG_COLOR)
        
        self.setup_styles()
        self.setup_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TProgressbar", thickness=10, troughcolor=BG_COLOR, background=ACCENT_COLOR, borderwidth=0)

    def setup_ui(self):
        # Header Area
        header = tk.Frame(self.root, bg=PANEL_COLOR, height=100)
        header.pack(fill="x", side="top")
        
        tk.Label(header, text="✨ ZEN-BOT", font=("Segoe UI", 24, "bold"), 
                 bg=PANEL_COLOR, fg=ACCENT_COLOR).pack(pady=(15, 0))
        tk.Label(header, text="Supportive AI Counselling Environment", font=("Segoe UI", 10, "italic"), 
                 bg=PANEL_COLOR, fg="#7f8c8d").pack(pady=(0, 15))

        # Central Illustration Area (The "Cute" Part)
        self.status_canvas = tk.Canvas(self.root, width=120, height=120, bg=BG_COLOR, highlightthickness=0)
        self.status_canvas.pack(pady=20)
        # Draw a cute simplified robot face
        self.status_canvas.create_oval(10, 10, 110, 110, fill=PANEL_COLOR, outline=ACCENT_COLOR, width=3)
        self.eye_l = self.status_canvas.create_oval(35, 45, 45, 55, fill=ACCENT_COLOR)
        self.eye_r = self.status_canvas.create_oval(65, 45, 75, 55, fill=ACCENT_COLOR)
        self.smile = self.status_canvas.create_arc(35, 60, 75, 80, start=0, extent=-180, outline=ACCENT_COLOR, width=2)

        # Main Log Terminal (The "Fancy" Part)
        tk.Label(self.root, text="SESSION ACTIVITY LOG", font=("Consolas", 9, "bold"), 
                 bg=BG_COLOR, fg="#546e7a").pack()
        
        self.log_box = tk.Text(self.root, height=10, width=70, font=("Consolas", 10), 
                               bg="#1e272e", fg="#dff9fb", borderwidth=0, padx=10, pady=10)
        self.log_box.pack(pady=10, padx=40)
        self.log_box.tag_configure("highlight", foreground=ACCENT_COLOR)
        self.log_box.config(state="disabled")

        # Progress Section
        self.progress = ttk.Progressbar(self.root, length=500, mode='determinate')
        self.progress.pack(pady=10)

        # Action Button
        self.start_btn = tk.Button(self.root, text="START NEW SESSION", font=("Segoe UI", 12, "bold"), 
                                   bg=ACCENT_COLOR, fg="white", width=25, height=2, 
                                   relief="flat", cursor="hand2", command=self.start_thread)
        self.start_btn.pack(pady=20)

    def log(self, message, highlight=False):
        self.log_box.config(state="normal")
        tag = "highlight" if highlight else ""
        self.log_box.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {message}\n", tag)
        self.log_box.see("end")
        self.log_box.config(state="disabled")
        self.root.update()

    def update_eyes(self, mood="happy"):
        if mood == "processing":
            self.status_canvas.itemconfig(self.eye_l, fill="#ff9f43")
            self.status_canvas.itemconfig(self.eye_r, fill="#ff9f43")
        else:
            self.status_canvas.itemconfig(self.eye_l, fill=ACCENT_COLOR)
            self.status_canvas.itemconfig(self.eye_r, fill=ACCENT_COLOR)

    def start_thread(self):
        self.start_btn.config(state="disabled", bg="#bdc3c7", text="SESSION IN PROGRESS")
        threading.Thread(target=self.main_logic, daemon=True).start()

    def main_logic(self):
        try:
            self.log("Initializing Zen-Bot Environment...", True)
            self.progress['value'] = 5
            
            # Start Blink Detection
            self.log(f"Activating Camera {CAMERA_INDEX} for Blink Analysis")
            start_blink_detection(camera_index=CAMERA_INDEX)
            self.update_eyes("processing")
            time.sleep(1)

            # Student Details
            self.log("Waiting for Student Details entry...")
            student_data = get_student_details()
            self.log(f"Profile Loaded: {student_data.get('name', 'Unknown')}")
            self.progress['value'] = 20

            # Questions
            self.log("Opening Interactive Question Interface...")
            answers = ask_questions()
            self.log("All responses recorded.")
            self.progress['value'] = 40

            # AI Prep
            questions = [
                "How are you feeling today?",
                "What challenges are you currently facing?",
                "How do you manage stress?",
                "What are your academic concerns?"
            ]
            qa_pairs = list(zip(questions, answers))

            # Analysis
            self.log("Analyzing Vitals and Sentiments...")
            blink_stats = get_blink_stats()
            blink_rate = blink_stats['blink_rate_per_minute'] if blink_stats else 0
            stop_blink_detection()
            
            self.log(f"Biometrics: {blink_rate} BPM (Blinks per Min)")
            
            # Heart Rate
            self.log("Capturing Pulse via Sensor...")
            heart_rate = self.capture_heart_rate_logic()
            self.log(f"Average Heart Rate: {heart_rate} BPM")
            self.progress['value'] = 60

            # Gemini Report
            self.log("Generating AI Clinical Analysis...", True)
            report_text = generate_ai_report(student_data, qa_pairs, blink_rate)
            self.progress['value'] = 80

            # Finalize
            self.log("Synthesizing PDF Report...")
            pdf_file = generate_pdf_report(student_data, report_text)
            
            self.log("Dispatching secure email to counsellor...")
            send_email(pdf_file)
            
            self.log("Performing System Cleanup...")
            cleanup_files()
            
            self.progress['value'] = 100
            self.update_eyes("happy")
            self.log("✨ SESSION COMPLETED SUCCESSFULLY", True)
            messagebox.showinfo("Success", "Counselling Report has been sent successfully!")

        except Exception as e:
            self.log(f"CRITICAL ERROR: {str(e)}")
            stop_blink_detection()
        
        finally:
            self.start_btn.config(state="normal", bg=ACCENT_BLUE, text="START NEW SESSION")

    def capture_heart_rate_logic(self):
        readings = []
        start = time.time()
        while time.time() - start < 5: # Faster for UI demo
            bpm = get_heart_rate()
            if bpm: readings.append(bpm)
            time.sleep(0.5)
        return int(sum(readings) / len(readings)) if readings else 72

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-topmost', True)
    root.update()
    root.attributes('-topmost', False)
    # High DPI Fix for 4K
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    app = CounsellingSystemUI(root)
    root.mainloop()