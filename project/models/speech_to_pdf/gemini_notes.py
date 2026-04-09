import os
import threading
import tkinter as tk
from tkinter import messagebox
import google.generativeai as genai   # ✅ FIXED IMPORT



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_TEXT_FILE = os.path.join(BASE_DIR, "output_text.txt")
AI_NOTES_FILE = os.path.join(BASE_DIR, "ai_notes.txt")

# ---------------- CONFIG ----------------
API_KEY = "AIzaSyD4feKfSQ5V9MTm_v65gE5MRq23ZxNoi6Q"   # ⚠️ Replace this

MODEL_NAME = "gemini-2.5-flash"   # ✅ stable working model

BG_DARK = "#0b0e14"
ACCENT_PURPLE = "#b4befe"
TEXT_COLOR = "#cdd6f4"
# ---------------------------------------


class GeminiProcessor:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("500x400")
        self.root.configure(bg=BG_DARK)

        self.is_processing = False
        self.setup_ui()

    def setup_ui(self):
        tk.Label(self.root, text="AI PROCESSING UINT",
                 font=("Bahnschrift", 14, "bold"),
                 bg=BG_DARK, fg=ACCENT_PURPLE).pack(pady=(40, 10))

        self.canvas = tk.Canvas(self.root, width=100, height=100,
                                bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(pady=10)

        self.glow_circle = self.canvas.create_oval(
            10, 10, 90, 90, outline=ACCENT_PURPLE, width=2)
        self.brain_text = self.canvas.create_text(
            50, 50, text="🧠", font=("Arial", 30), fill=ACCENT_PURPLE)

        self.status_label = tk.Label(self.root,
                                    text="AWAITING INPUT TEXT...",
                                    font=("Consolas", 10),
                                    bg=BG_DARK, fg="#5c5e75")
        self.status_label.pack(pady=10)

        self.process_btn = tk.Button(self.root,
                                     text="GENERATE AI NOTES",
                                     font=("Arial", 11, "bold"),
                                     bg=ACCENT_PURPLE,
                                     fg="#11111b",
                                     width=20, height=2,
                                     relief="flat",
                                     command=self.start_thread)
        self.process_btn.pack(pady=20)

        tk.Label(self.root,
                 text="Powered by Google Gemini Flash",
                 font=("Arial", 8),
                 bg=BG_DARK, fg="#313244").pack(side="bottom", pady=10)

    def animate_glow(self, alpha=0):
        if self.is_processing:
            colors = ["#b4befe", "#9399b2", "#7f849c", "#585b70"]
            color = colors[int(alpha) % len(colors)]
            self.canvas.itemconfig(self.glow_circle, outline=color)
            self.root.after(200, lambda: self.animate_glow(alpha + 1))

    def start_thread(self):
        if not os.path.exists(INPUT_TEXT_FILE):
            messagebox.showerror("File Error", "output_text.txt not found!")
            return

        self.process_btn.config(state="disabled",
                                bg="#313244",
                                text="THINKING...")

        self.status_label.config(
            text="CONSULTING AI KNOWLEDGE BASE...",
            fg=ACCENT_PURPLE
        )

        self.is_processing = True
        self.animate_glow()

        threading.Thread(target=self.generate_notes_logic,
                         daemon=True).start()

    def generate_notes_logic(self):
        try:
            # -------- READ INPUT --------
            with open(INPUT_TEXT_FILE, "r", encoding="utf-8") as f:
                class_notes = f.read().strip()

            if not class_notes:
                raise Exception("Input text is empty!")

            # -------- GEMINI SETUP --------
            genai.configure(api_key=API_KEY)
            model = genai.GenerativeModel(MODEL_NAME)

            # -------- PROMPT --------
            prompt = f"""
You are an AI academic assistant.

From the following class notes, generate:

1. A concise summary (5–6 lines)
2. Important keywords (bullet points)
3. Things to remember for exams (bullet points)
4. Extra helpful points for understanding

Class Notes:
{class_notes}
"""

            # -------- API CALL --------
            response = model.generate_content(prompt)

            if not response.text:
                raise Exception("Empty response from Gemini")

            # -------- SAVE OUTPUT --------
            with open(AI_NOTES_FILE, "w", encoding="utf-8") as f:
                f.write(response.text)

            # -------- UI SUCCESS --------
            self.status_label.config(
                text="✅ COGNITIVE ANALYSIS COMPLETE",
                fg="#00ff94"
            )

            self.root.after(1500, self.root.destroy)

        except Exception as e:
            self.is_processing = False
            self.status_label.config(text="❌ API ERROR", fg="#ff4b5c")

            messagebox.showerror(
                "AI Error",
                f"Failed to process:\n{str(e)}"
            )

            self.process_btn.config(
                state="normal",
                bg=ACCENT_PURPLE,
                text="RETRY"
            )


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

    app = GeminiProcessor(root)
    root.mainloop()