import whisper
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import time
import os

# ---------------- CONFIG ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

AUDIO_FILE = os.path.join(BASE_DIR, "input_audio.wav")
OUTPUT_FILE = os.path.join(BASE_DIR, "output_text.txt")

WHISPER_MODEL = "small"
BG_DARK = "#0b0e14"
ACCENT_CYAN = "#89dceb"
TEXT_COLOR = "#c9d1d9"
# ---------------------------------------

class MultiWhisperUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("500x400")
        self.root.configure(bg=BG_DARK)

        self.is_processing = True
        self.setup_ui()

        # Start processing thread
        threading.Thread(target=self.run_whisper_logic, daemon=True).start()

    def setup_ui(self):
        tk.Label(self.root, text="AI PROCESSOR",
                 font=("Bahnschrift", 13, "bold"),
                 bg=BG_DARK, fg=ACCENT_CYAN).pack(pady=(35, 10))

        self.canvas = tk.Canvas(self.root, width=400, height=100,
                                bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(pady=10)

        self.nodes = []
        for i in range(5):
            node = self.canvas.create_oval(50 + i*75, 40, 70 + i*75, 60,
                                           outline="#313244", width=2)
            self.nodes.append(node)

        self.status_label = tk.Label(self.root,
                                    text="CONNECTING TO WHISPER CORE...",
                                    font=("Consolas", 10),
                                    bg=BG_DARK, fg=ACCENT_CYAN)
        self.status_label.pack(pady=10)

        style = ttk.Style()
        style.theme_use('default')
        style.configure("cyan.Horizontal.TProgressbar",
                        background=ACCENT_CYAN,
                        troughcolor="#181825",
                        borderwidth=0)

        self.progress = ttk.Progressbar(self.root, length=350,
                                       mode='indeterminate',
                                       style="cyan.Horizontal.TProgressbar")
        self.progress.pack(pady=20)
        self.progress.start(12)

        self.animate_nodes()

    def animate_nodes(self, step=0):
        if self.is_processing:
            idx = step % len(self.nodes)
            for n in self.nodes:
                self.canvas.itemconfig(n, outline="#313244", fill=BG_DARK)

            self.canvas.itemconfig(self.nodes[idx],
                                   outline=ACCENT_CYAN,
                                   fill="#1e1e2e")

            self.root.after(300, lambda: self.animate_nodes(step + 1))

    def run_whisper_logic(self):
        try:
            print("Looking for audio at:", AUDIO_FILE)

            # ❌ Check audio exists
            if not os.path.exists(AUDIO_FILE):
                self.update_status("❌ INPUT ERROR: FILE MISSING", "#f38ba8")
                time.sleep(2)
                self.root.destroy()
                return

            # 🔥 Load model
            self.update_status("LOADING MULTILINGUAL MODEL...")
            model = whisper.load_model(WHISPER_MODEL)

            # 🧠 Transcribe
            self.update_status("TRANSCRIBING AUDIO...")
            result = model.transcribe(AUDIO_FILE)

            text = result.get("text", "").strip()

            # ❌ Empty speech check
            if not text:
                raise ValueError("No speech detected in audio")

            # 💾 Save safely
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                f.write(text)

            print("Saved output at:", OUTPUT_FILE)

            self.update_status("✅ ANALYSIS COMPLETE", "#a6e3a1")
            self.is_processing = False

            time.sleep(1.5)
            self.root.destroy()

        except Exception as e:
            print("ERROR:", str(e))
            self.is_processing = False
            self.update_status("❌ CORE ENGINE ERROR", "#f38ba8")
            messagebox.showerror("Whisper Error", str(e))
            self.root.destroy()

    def update_status(self, message, color=ACCENT_CYAN):
        self.status_label.config(text=message, fg=color)
        self.root.update_idletasks()


# ---------------- MAIN ----------------
if __name__ == "__main__":
    root = tk.Tk()

    # High DPI support
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    app = MultiWhisperUI(root)
    root.mainloop()