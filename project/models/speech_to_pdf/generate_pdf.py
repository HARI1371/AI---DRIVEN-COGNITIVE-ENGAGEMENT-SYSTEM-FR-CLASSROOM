import os
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
from textwrap import wrap

# ---------------- CONFIG ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CLASS_NOTES_FILE = os.path.join(BASE_DIR, "output_text.txt")
AI_NOTES_FILE = os.path.join(BASE_DIR, "ai_notes.txt")
PDF_FILE = os.path.join(BASE_DIR, "Speech_Notes.pdf")

BG_DARK = "#0b0e14"
ACCENT_GREEN = "#a6e3a1"  # Fresh Mint Green
TEXT_COLOR = "#cdd6f4"
# ---------------------------------------

class PDFGeneratorUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("500x400")
        self.root.configure(bg=BG_DARK)
        
        self.setup_ui()

    def setup_ui(self):
        # Header
        tk.Label(self.root, text="DOCUMENT SYNTHESIS", font=("Bahnschrift", 14, "bold"), 
                 bg=BG_DARK, fg=ACCENT_GREEN).pack(pady=(40, 10))

        # Icon Area
        self.icon_label = tk.Label(self.root, text="📄", font=("Arial", 50), bg=BG_DARK)
        self.icon_label.pack(pady=10)

        # Status
        self.status_label = tk.Label(self.root, text="WAITING FOR AI ANALYSIS...", font=("Consolas", 10), 
                                     bg=BG_DARK, fg="#5c5e75")
        self.status_label.pack(pady=10)

        # Progress Bar
        style = ttk.Style()
        style.theme_use('default')
        style.configure("green.Horizontal.TProgressbar", background=ACCENT_GREEN, troughcolor="#1a1c2a", borderwidth=0)
        
        self.progress = ttk.Progressbar(self.root, length=300, mode='determinate', style="green.Horizontal.TProgressbar")
        self.progress.pack(pady=20)

        # Action Button
        self.gen_btn = tk.Button(self.root, text="CONSTRUCT SMART PDF", font=("Arial", 11, "bold"), 
                                 bg=ACCENT_GREEN, fg="#11111b", width=22, height=2, 
                                 relief="flat", command=self.start_generation)
        self.gen_btn.pack(pady=10)

    def log(self, text, color="#5c5e75"):
        self.status_label.config(text=text, fg=color)
        self.root.update()

    def start_generation(self):
        print("Looking for CLASS FILE:", CLASS_NOTES_FILE)
        print("Looking for AI FILE:", AI_NOTES_FILE)

        if not os.path.exists(CLASS_NOTES_FILE) or not os.path.exists(AI_NOTES_FILE):
            messagebox.showerror("Error", "Missing input files! Ensure Transcription and AI steps are done.")
            return

        self.gen_btn.config(state="disabled", bg="#313244")
        threading.Thread(target=self.generate_pdf_logic, daemon=True).start()

    def write_text_logic(self, c, text, y_start, width, height):
        """Helper to handle text wrapping and page breaks"""
        c.setFont("Helvetica", 12)
        y = y_start
        max_chars = 90
        line_height = 18

        for paragraph in text.split("\n"):
            lines = wrap(paragraph, max_chars)
            for line in lines:
                if y < 60:
                    c.showPage()
                    c.setFont("Helvetica", 12)
                    y = height - 60

                c.drawString(60, y, line)
                y -= line_height
            y -= 8
        return y

    def generate_pdf_logic(self):
        try:
            self.log("INITIALIZING ENGINE...", ACCENT_GREEN)
            time.sleep(0.5)
            self.progress['value'] = 20
            
            # Read Data
            with open(CLASS_NOTES_FILE, "r", encoding="utf-8") as f:
                class_notes = f.read().strip()
            with open(AI_NOTES_FILE, "r", encoding="utf-8") as f:
                ai_notes = f.read().strip()

            # Create PDF
            self.log("BUILDING PAGE LAYOUT...", ACCENT_GREEN)
            c = canvas.Canvas(PDF_FILE, pagesize=A4)
            width, height = A4
            self.progress['value'] = 40

            # Title Section
            c.setFont("Helvetica-Bold", 18)
            c.drawCentredString(width / 2, height - 80, "AI-Based Smart Class Notes")
            c.setFont("Helvetica", 10)
            date_str = datetime.now().strftime("%d %B %Y")
            c.drawCentredString(width / 2, height - 110, f"Generated on: {date_str}")
            
            y_position = height - 160

            # Class Notes Section
            self.log("WRITING TRANSCRIPTION DATA...", ACCENT_GREEN)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(60, y_position, "CLASS NOTES")
            y_position -= 30
            y_position = self.write_text_logic(c, class_notes, y_position, width, height)
            self.progress['value'] = 70

            # AI Section
            self.log("APPENDING AI INTELLIGENCE...", ACCENT_GREEN)
            if y_position < 200:
                c.showPage()
                y_position = height - 60
            
            c.setFont("Helvetica-Bold", 14)
            c.drawString(60, y_position, "AI-GENERATED NOTES")
            y_position -= 30
            self.write_text_logic(c, ai_notes, y_position, width, height)
            
            # Save
            self.progress['value'] = 90
            self.log("FINALIZING FILE SYSTEM...", ACCENT_GREEN)
            c.save()
            
            self.progress['value'] = 100
            self.log("✅ PDF EXPORTED SUCCESSFULLY", "#00ff94")
            self.root.after(1200, self.root.destroy)

        except Exception as e:
            self.log("❌ CRITICAL ERROR", "#ff4b5c")
            messagebox.showerror("PDF Error", f"Generation failed: {str(e)}")
            self.gen_btn.config(state="normal", bg=ACCENT_GREEN)

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-topmost', True)
    root.update()
    root.attributes('-topmost', False)
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = PDFGeneratorUI(root)
    root.mainloop()