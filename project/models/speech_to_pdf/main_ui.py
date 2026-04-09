import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import tkinter as tk
from tkinter import messagebox
import threading
import time
import os
import sys

from project.models.speech_to_pdf import record_audio

# --- UI CONSTANTS ---
BG_DARK = "#0b0e14"
BG_PANEL = "#161b22"
ACCENT_BLUE = "#58a6ff"
ACCENT_NEON = "#7ee787"
TEXT_COLOR = "#c9d1d9"

class SystemLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("600x500")
        self.root.configure(bg=BG_DARK)
        
        self.is_active = False
        self.setup_ui()
        
    def setup_ui(self):
        # Top Header
        header_frame = tk.Frame(self.root, bg=BG_DARK, pady=20)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="AI EXECUTOR", font=("Consolas", 10), 
                 bg=BG_DARK, fg=ACCENT_BLUE).pack()
        tk.Label(header_frame, text="AI SPEECH TO NOTES", font=("Bahnschrift", 24, "bold"), 
                 bg=BG_DARK, fg=TEXT_COLOR).pack()

        # Status Ring
        self.canvas = tk.Canvas(self.root, width=200, height=200, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(pady=20)
        self.ring = self.canvas.create_oval(20, 20, 180, 180, outline="#30363d", width=3)
        self.mic_icon = self.canvas.create_text(100, 100, text="🎙️", font=("Arial", 50), fill="#30363d")

        # Instruction Text
        self.instruction_lbl = tk.Label(self.root, text="PRESS [SPACE] TO INITIALIZE", 
                                        font=("Segoe UI", 12, "bold"), bg=BG_DARK, fg="#8b949e")
        self.instruction_lbl.pack(pady=10)

        # Bottom Log/Hint
        self.hint_lbl = tk.Label(self.root, text="System Standby | ESC to Exit", 
                                 font=("Consolas", 9), bg=BG_DARK, fg="#484f58")
        self.hint_lbl.pack(side="bottom", pady=20)

        # Bind Keys
        self.root.bind("<space>", lambda e: self.launch_sequence())
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def animate_pulse(self):
        """Creates a glowing pulse effect when the spacebar is hit."""
        if self.is_active:
            self.canvas.itemconfig(self.ring, outline=ACCENT_NEON, width=5)
            self.canvas.itemconfig(self.mic_icon, fill=ACCENT_NEON)
            self.instruction_lbl.config(text="SYSTEM ACTIVE - PREPARING RECORDER", fg=ACCENT_NEON)
            self.root.update()
            time.sleep(0.5)
            self.canvas.itemconfig(self.ring, outline=ACCENT_BLUE, width=3)
            self.root.update()

    def launch_sequence(self):
        if self.is_active:
            return
            
        self.is_active = True
        self.animate_pulse()
        
        # Log to "Console" effect
        print(">>> KEYBOARD TRIGGER DETECTED: SPACE")
        print(">>> INITIALIZING AUDIO DRIVERS...")
        
        # Delay for UI effect
        self.root.after(1000, self.run_external_script)

    def run_external_script(self):
        try:
            # We use a separate thread so the UI doesn't freeze
            self.root.withdraw() # Hide the launcher while recording
            
            # Call your recording script
            import record_audio
            # Note: Ensure record_audio.py has a main function or logic that runs on import
            
            self.root.deiconify() # Bring launcher back after recording finishes
            self.reset_ui()
            
        except Exception as e:
            messagebox.showerror("Execution Error", f"Could not launch recorder: {str(e)}")
            self.root.deiconify()
            self.reset_ui()

    def reset_ui(self):
        self.is_active = False
        self.instruction_lbl.config(text="PRESS [SPACE] TO START AGAIN", fg="#8b949e")
        self.canvas.itemconfig(self.ring, outline="#30363d", width=3)
        self.canvas.itemconfig(self.mic_icon, fill="#30363d")

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-topmost', True)
    root.update()
    root.attributes('-topmost', False)
    # High-DPI support for sharp fonts
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = SystemLauncher(root)
    root.mainloop()