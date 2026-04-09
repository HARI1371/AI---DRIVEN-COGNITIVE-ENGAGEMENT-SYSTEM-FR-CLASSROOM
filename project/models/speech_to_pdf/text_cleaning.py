import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))
from project.config import BASE_DIR

import whisper
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import time
import os

# ---------------- CONFIG ----------------
AUDIO_FILE = BASE_DIR / "project/models/speech_to_pdf/input_audio.wav"
OUTPUT_FILE = BASE_DIR / "project/models/speech_to_pdf/output_text.txt"

WHISPER_MODEL = "small" 
BG_DARK = "#0b0e14"
ACCENT_BLUE = "#00d1ff"
TEXT_COLOR = "#c9d1d9"
# ---------------------------------------

class WhisperTranscriberUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("500x380")
        self.root.configure(bg=BG_DARK)
        
        self.is_processing = True
        self.setup_ui()
        
        # Start processing immediately in a separate thread
        threading.Thread(target=self.run_whisper_logic, daemon=True).start()

    def setup_ui(self):
        # Header
        tk.Label(self.root, text="SPEECH-TO-TEXT ENGINE", font=("Bahnschrift", 14, "bold"), 
                 bg=BG_DARK, fg=ACCENT_BLUE).pack(pady=(30, 10))

        # Animated Brain/Waveform Icon
        self.canvas = tk.Canvas(self.root, width=300, height=80, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(pady=10)
        self.lines = []
        for i in range(20):
            line = self.canvas.create_line(10 + i*15, 40, 10 + i*15, 40, fill="#1a1c2a", width=3)
            self.lines.append(line)

        # Status Label
        self.status_label = tk.Label(self.root, text="INITIALIZING WHISPER MODEL...", 
                                     font=("Consolas", 10), bg=BG_DARK, fg=ACCENT_BLUE)
        self.status_label.pack(pady=10)

        # Progress Bar (Custom Styled)
        style = ttk.Style()
        style.theme_use('default')
        style.configure("blue.Horizontal.TProgressbar", background=ACCENT_BLUE, troughcolor="#1a1c2a", borderwidth=0)
        
        self.progress = ttk.Progressbar(self.root, length=350, mode='indeterminate', style="blue.Horizontal.TProgressbar")
        self.progress.pack(pady=20)
        self.progress.start(15)

        # Detail Info
        self.detail_label = tk.Label(self.root, text="Model: OpenAI Whisper (Small)\nTask: Auto-Translate to English", 
                                     font=("Arial", 8), bg=BG_DARK, fg="#484f58", justify="center")
        self.detail_label.pack(side="bottom", pady=20)

        self.animate_wave()

    def animate_wave(self):
        """Creates a moving waveform effect during transcription"""
        if self.is_processing:
            import random
            for line in self.lines:
                h = random.randint(10, 60)
                self.canvas.coords(line, self.canvas.coords(line)[0], 40-h/2, self.canvas.coords(line)[2], 40+h/2)
                self.canvas.itemconfig(line, fill=ACCENT_BLUE if h > 30 else "#1a1c2a")
            self.root.after(100, self.animate_wave)

    def run_whisper_logic(self):
        try:
            if not os.path.exists(str(AUDIO_FILE)):
                self.is_processing = False
                messagebox.showerror("Error", f"Critical: {AUDIO_FILE} not found!")
                self.root.destroy()
                return

            # Load Model
            self.status_label.config(text="LOADING NEURAL WEIGHTS...")
            model = whisper.load_model(WHISPER_MODEL)

            # Transcribe
            self.status_label.config(text="DECODING AUDIO & TRANSLATING...")
            result = model.transcribe(str(AUDIO_FILE), task="translate")
            
            # Save
            
            with open(str(OUTPUT_FILE), "w", encoding="utf-8") as f:
                f.write(result["text"])

            self.status_label.config(text="✅ TRANSCRIPTION SECURED", fg="#00ff94")
            self.is_processing = False
            time.sleep(1.5)
            self.root.destroy()

        except Exception as e:
            self.is_processing = False
            self.status_label.config(text="❌ ENGINE FAILURE", fg="#ff4b5c")
            messagebox.showerror("Whisper Error", f"Model Error: {str(e)}")
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-topmost', True)
    root.update()
    root.attributes('-topmost', False)
    # Support for high-resolution displays
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = WhisperTranscriberUI(root)
    root.mainloop()