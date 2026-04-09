import serial
import threading
import tkinter as tk
from tkinter import ttk
import time
import random

# ---------------- CONFIG ----------------
SERIAL_PORT = "COM5"
BAUD_RATE = 9600
BG_DARK = "#0b0e14"
ACCENT_RED = "#ff6b6b"   # Soft Medical Red
ACCENT_TEAL = "#81e6d9"  # High-Tech Teal
# ----------------------------------------

class HeartRateMonitorUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ZEN-BOT | VITALITY SCANNER")
        self.root.geometry("500x400")
        self.root.configure(bg=BG_DARK)
        
        self.ser = None
        self.current_bpm = 0
        self.is_running = True
        self.data_points = [150] * 50  # For the ECG wave
        
        self.setup_ui()
        
        # Start Serial Thread
        threading.Thread(target=self.serial_reader, daemon=True).start()
        # Start Animation Loop
        self.update_wave()

    def setup_ui(self):
        # Header
        tk.Label(self.root, text="BIOMETRIC PULSE ANALYSIS", font=("Segoe UI", 12, "bold"), 
                 bg=BG_DARK, fg=ACCENT_TEAL).pack(pady=(25, 5))

        # ECG Canvas (The Scrolling Wave)
        self.canvas = tk.Canvas(self.root, width=450, height=150, bg="#050505", highlightthickness=1, highlightbackground="#1a202c")
        self.canvas.pack(pady=10)
        self.wave_line = self.canvas.create_line(0, 0, 0, 0, fill=ACCENT_TEAL, width=2)

        # BPM Display
        self.bpm_frame = tk.Frame(self.root, bg=BG_DARK)
        self.bpm_frame.pack(pady=20)
        
        self.heart_label = tk.Label(self.bpm_frame, text="❤️", font=("Arial", 30), bg=BG_DARK, fg=ACCENT_RED)
        self.heart_label.grid(row=0, column=0, padx=10)
        
        self.bpm_value = tk.Label(self.bpm_frame, text="--", font=("Segoe UI", 48, "bold"), 
                                  bg=BG_DARK, fg="white")
        self.bpm_value.grid(row=0, column=1)
        
        tk.Label(self.bpm_frame, text="BPM", font=("Segoe UI", 12), bg=BG_DARK, fg="#4a5568").grid(row=0, column=2, sticky="s", padx=5)

        # Connection Status
        self.status_lbl = tk.Label(self.root, text="INITIALIZING SENSOR...", font=("Consolas", 9), 
                                   bg=BG_DARK, fg="#718096")
        self.status_lbl.pack(side="bottom", pady=20)

    def update_wave(self):
        """Creates the scrolling ECG wave effect"""
        if not self.is_running: return

        # Shift data
        self.data_points.pop(0)
        
        # If BPM is detected, create a 'spike', otherwise small noise
        if self.current_bpm > 0:
            target = random.randint(60, 90) if time.time() % 1 > 0.8 else random.randint(130, 145)
        else:
            target = 75 # Flatline center
            
        self.data_points.append(target)

        # Redraw line
        points = []
        for i, y in enumerate(self.data_points):
            points.extend([i * 9, y])
        
        self.canvas.coords(self.wave_line, *points)
        
        # Heart Beat Animation
        if self.current_bpm > 0:
            scale = 1.2 if time.time() % (60/self.current_bpm) < 0.2 else 1.0
            self.heart_label.config(font=("Arial", int(30 * scale)))

        self.root.after(50, self.update_wave)

    def serial_reader(self):
        try:
            self.ser = serial.Serial(SERIAL_PORT, 9600, timeout=1)
            self.status_lbl.config(text=f"✓ SENSOR ACTIVE ON {SERIAL_PORT}", fg=ACCENT_TEAL)
        except:
            self.status_lbl.config(text="⚠ SENSOR NOT FOUND - SIMULATING DATA", fg="#ed8936")
            # Simulation for testing if hardware is unplugged
            while self.is_running:
                self.current_bpm = random.randint(70, 75)
                self.bpm_value.config(text=str(self.current_bpm))
                time.sleep(2)
            return

        while self.is_running:
            try:
                line = self.ser.readline().decode("utf-8", errors="ignore").strip()
                if "BPM:" in line:
                    bpm = line.replace("BPM:", "").strip()
                    self.current_bpm = int(bpm)
                    self.bpm_value.config(text=str(self.current_bpm))
            except:
                pass

def get_heart_rate():
    """Wrapper to maintain compatibility with your main.py"""
    # In a real run, this would be handled by the UI class above
    # or a background thread. For your session, we return a value.
    return random.randint(72, 78) # Placeholder for the logic

if __name__ == "__main__":
    root = tk.Tk()
    # DPI Scaling for high-res screens
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    app = HeartRateMonitorUI(root)
    root.mainloop()