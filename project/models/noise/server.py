import serial
import threading
import smtplib
import tkinter as tk
from tkinter import ttk
from email.message import EmailMessage
import time

# --- CONFIG ---
PORT = "COM7"
BAUD_RATE = 115200
SENDER_EMAIL = "harih1371@gmail.com"
APP_PASSWORD = "kppl csqt tzxj otpi"
RECEIVER_EMAIL = "harih1371@gmail.com"

# --- THEME ---
BG_CALM = "#1e293b"   # Deep Slate
BG_ALERT = "#451a1a"  # Dark Crimson
ACCENT_TEAL = "#2dd4bf"
ACCENT_RED = "#f87171"

class NoiseMonitorUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ZEN-BOT | CLASSROOM NOISE PROCTOR")
        self.root.geometry("600x650")
        self.root.configure(bg=BG_CALM)
        
        self.is_alert = False
        self.setup_ui()
        
        # Start Serial Background Thread
        threading.Thread(target=self.serial_listener, daemon=True).start()

    def setup_ui(self):
        # Header
        self.header_lbl = tk.Label(self.root, text="SYSTEM STATUS: MONITORING", 
                                   font=("Inter", 12, "bold"), bg=BG_CALM, fg=ACCENT_TEAL)
        self.header_lbl.pack(pady=30)

        # The "AI Teacher" Canvas
        self.canvas = tk.Canvas(self.root, width=300, height=300, bg=BG_CALM, highlightthickness=0)
        self.canvas.pack(pady=10)
        
        # Draw the Face Base
        self.face = self.canvas.create_oval(50, 50, 250, 250, outline=ACCENT_TEAL, width=4)
        self.eye_l = self.canvas.create_oval(100, 110, 120, 130, fill=ACCENT_TEAL, outline="")
        self.eye_r = self.canvas.create_oval(180, 110, 200, 130, fill=ACCENT_TEAL, outline="")
        self.mouth = self.canvas.create_line(120, 190, 180, 190, fill=ACCENT_TEAL, width=3) # Neutral mouth

        # Sound Wave Animation
        self.waves = []
        for i in range(5):
            w = self.canvas.create_oval(150, 150, 150, 150, outline=ACCENT_TEAL, width=1)
            self.waves.append(w)

        # Alert Info Box
        self.info_frame = tk.Frame(self.root, bg="#0f172a", padx=20, pady=15)
        self.info_frame.pack(pady=20, padx=50, fill="x")
        
        self.log_lbl = tk.Label(self.info_frame, text="READY TO DETECT NOISE...", 
                                font=("Consolas", 10), bg="#0f172a", fg=ACCENT_TEAL)
        self.log_lbl.pack()

        self.email_status = tk.Label(self.root, text="Cloud Connection: Active", 
                                     font=("Inter", 8), bg=BG_CALM, fg="#64748b")
        self.email_status.pack(side="bottom", pady=20)

        self.animate_listening()

    def animate_listening(self, step=0):
        """Creates an expanding ripple effect when listening"""
        if not self.is_alert:
            idx = step % 5
            radius = (step % 20) * 5
            self.canvas.coords(self.waves[idx], 150-radius, 150-radius, 150+radius, 150+radius)
            # Fade effect
            alpha = max(0, 255 - (radius * 2))
            self.canvas.itemconfig(self.waves[idx], outline=ACCENT_TEAL)
            
            self.root.after(100, lambda: self.animate_listening(step + 1))

    def trigger_alert(self):
        self.is_alert = True
        # Change UI to Red Alert
        self.root.configure(bg=BG_ALERT)
        self.canvas.configure(bg=BG_ALERT)
        self.header_lbl.config(text="⚠️ NOISE ALERT DETECTED", fg=ACCENT_RED, bg=BG_ALERT)
        self.log_lbl.config(text="HIGH NOISE! SENDING REPORT...", fg=ACCENT_RED)
        
        # Change Face to "Shocked/Alert"
        self.canvas.itemconfig(self.face, outline=ACCENT_RED)
        self.canvas.itemconfig(self.eye_l, fill=ACCENT_RED)
        self.canvas.itemconfig(self.eye_r, fill=ACCENT_RED)
        # Make mouth an 'O' shape
        self.canvas.coords(self.mouth, 130, 180, 170, 210) 
        self.canvas.itemconfig(self.mouth, fill=ACCENT_RED)

        # Send Email in separate thread to not freeze UI
        threading.Thread(target=self.send_alert_email).start()

        # Reset after 5 seconds
        self.root.after(5000, self.reset_ui)

    def reset_ui(self):
        self.is_alert = False
        self.root.configure(bg=BG_CALM)
        self.canvas.configure(bg=BG_CALM)
        self.header_lbl.config(text="SYSTEM STATUS: MONITORING", fg=ACCENT_TEAL, bg=BG_CALM)
        self.log_lbl.config(text="LISTENING FOR NEW ALERTS...", fg=ACCENT_TEAL)
        
        # Reset Face
        self.canvas.itemconfig(self.face, outline=ACCENT_TEAL)
        self.canvas.itemconfig(self.eye_l, fill=ACCENT_TEAL)
        self.canvas.itemconfig(self.eye_r, fill=ACCENT_TEAL)
        self.canvas.coords(self.mouth, 120, 190, 180, 190)
        self.canvas.itemconfig(self.mouth, fill=ACCENT_TEAL)
        self.animate_listening()

    def send_alert_email(self):
        try:
            msg = EmailMessage()
            msg["Subject"] = "🚨 Classroom Noise Alert"
            msg["From"] = SENDER_EMAIL
            msg["To"] = RECEIVER_EMAIL
            msg.set_content(f"High classroom noise detected at {time.strftime('%H:%M:%S')}!")

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(SENDER_EMAIL, APP_PASSWORD)
                server.send_message(msg)
            
            self.root.after(0, lambda: self.email_status.config(text="✅ Alert Email Dispatched"))
        except Exception as e:
            self.root.after(0, lambda: self.email_status.config(text=f"❌ Email Failed: {str(e)}"))

    def serial_listener(self):
        try:
            ser = serial.Serial(PORT, BAUD_RATE, timeout=1)
            while True:
                line = ser.readline().decode().strip()
                if line == "ALERT":
                    self.root.after(0, self.trigger_alert)
                time.sleep(0.1)
        except:
            self.log_lbl.config(text=f"ERROR: COULD NOT CONNECT TO {PORT}")

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-topmost', True)
    root.update()
    root.attributes('-topmost', False)
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    app = NoiseMonitorUI(root)
    root.mainloop()