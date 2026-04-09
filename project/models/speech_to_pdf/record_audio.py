import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np
import os
import time
import threading
import tkinter as tk
from tkinter import ttk



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_FILE = os.path.join(BASE_DIR, "input_audio.wav")

# 🔒 Lock Realtek system microphone
sd.default.device = 1

# ---------------- CONFIG ----------------

SAMPLE_RATE = 16000
MAX_DURATION = 15 * 60  # 15 minutes
BG_DARK = "#0b0e14"
ACCENT_BLUE = "#00d1ff"
ACCENT_RED = "#ff4b5c"
# ----------------------------------------

class FancyRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("400x350")
        self.root.configure(bg=BG_DARK)
        
        self.recording = False
        self.recorded_frames = []
        self.start_time = None
        self.volume_norm = 0

        # Delete old audio
        if os.path.exists(AUDIO_FILE):
            os.remove(AUDIO_FILE)

        self.setup_ui()

    def setup_ui(self):
        # Header
        tk.Label(self.root, text="VOICE ACQUISITION", font=("Bahnschrift", 16, "bold"), 
                 bg=BG_DARK, fg=ACCENT_BLUE).pack(pady=(30, 10))

        # Timer Display
        self.timer_label = tk.Label(self.root, text="00:00", font=("Consolas", 40, "bold"), 
                                    bg=BG_DARK, fg="white")
        self.timer_label.pack(pady=10)

        # Status
        self.status_label = tk.Label(self.root, text="READY TO RECORD", font=("Arial", 9), 
                                     bg=BG_DARK, fg="#5c5e75")
        self.status_label.pack()

        # --- SIMULATED VU METER (Visualizer) ---
        self.vu_frame = tk.Frame(self.root, bg=BG_DARK)
        self.vu_frame.pack(pady=20)
        self.vu_bars = []
        for i in range(15):
            bar = tk.Frame(self.vu_frame, bg="#1a1c2a", width=6, height=20)
            bar.pack(side="left", padx=2)
            self.vu_bars.append(bar)

        # --- CONTROLS ---
        self.btn_frame = tk.Frame(self.root, bg=BG_DARK)
        self.btn_frame.pack(pady=20)

        self.start_btn = tk.Button(self.btn_frame, text="● START", font=("Arial", 11, "bold"), 
                                   bg=ACCENT_BLUE, fg="black", width=12, height=2, 
                                   relief="flat", command=self.start_recording)
        self.start_btn.grid(row=0, column=0, padx=10)

        self.stop_btn = tk.Button(self.btn_frame, text="■ STOP", font=("Arial", 11, "bold"), 
                                  bg="#2c2f3d", fg="#5c5e75", width=12, height=2, 
                                  relief="flat", state="disabled", command=self.stop_recording)
        self.stop_btn.grid(row=0, column=1, padx=10)

    def audio_callback(self, indata, frames, time_info, status):
        if self.recording:
            self.recorded_frames.append(indata.copy())
            # Calculate volume for visualizer
            self.volume_norm = np.linalg.norm(indata) * 10

    def start_recording(self):
        self.recording = True
        self.recorded_frames = []
        self.start_time = time.time()
        
        self.start_btn.config(state="disabled", bg="#1a1c2a")
        self.stop_btn.config(state="normal", bg=ACCENT_RED, fg="white")
        self.status_label.config(text="SYSTEM CAPTURING AUDIO...", fg=ACCENT_BLUE)
        
        threading.Thread(target=self.record_logic, daemon=True).start()
        self.update_ui_elements()

    def stop_recording(self):
        self.recording = False
        self.status_label.config(text="FINALIZING FILE...", fg="#f9e2af")

    def record_logic(self):
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16", callback=self.audio_callback):
            while self.recording:
                if time.time() - self.start_time >= MAX_DURATION:
                    break
                sd.sleep(100)
        
        self.save_and_exit()

    def update_ui_elements(self):
        if self.recording:
            # Update Timer
            elapsed = int(time.time() - self.start_time)
            mins, secs = divmod(elapsed, 60)
            self.timer_label.config(text=f"{mins:02d}:{secs:02d}")
            
            # Update VU Meter (Randomly animate based on volume)
            for i, bar in enumerate(self.vu_bars):
                h = max(5, int(self.volume_norm * (i/10)))
                h = min(h, 40)
                bar.config(height=h, bg=ACCENT_BLUE if h > 10 else "#1a1c2a")
            
            self.root.after(100, self.update_ui_elements)
        else:
            # Reset Bars
            for bar in self.vu_bars:
                bar.config(height=20, bg="#1a1c2a")

    def save_and_exit(self):
        if self.recorded_frames:
            audio = np.concatenate(self.recorded_frames, axis=0)
            write(AUDIO_FILE, SAMPLE_RATE, audio)
            self.status_label.config(text="✅ SESSION SAVED", fg="#00ff94")
        
        self.root.after(800, self.root.destroy)

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-topmost', True)
    root.update()
    root.attributes('-topmost', False)
    # Crisp font fix
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = FancyRecorder(root)
    root.mainloop()