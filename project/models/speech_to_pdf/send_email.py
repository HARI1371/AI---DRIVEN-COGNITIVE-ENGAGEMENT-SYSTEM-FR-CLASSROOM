import smtplib
import os
import time
import threading
import tkinter as tk
from tkinter import messagebox
from email.message import EmailMessage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# ---------------- CONFIG ----------------
SENDER_EMAIL = "harih1371@gmail.com"           
APP_PASSWORD = "kppl csqt tzxj otpi"        
RECEIVER_EMAIL = "harih1371@gmail.com"          
PDF_FILE = os.path.join(BASE_DIR, "Speech_Notes.pdf")



BG_DARK = "#0b0e14"
ACCENT_GOLD = "#f9e2af"  # Warm Gold for Email
SUCCESS_GREEN = "#a6e3a1"
# ----------------------------------------

class EmailDispatcherUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASS NOTES TO PDF")
        self.root.geometry("500x450")
        self.root.configure(bg=BG_DARK)
        
        self.is_sending = False
        self.setup_ui()

    def setup_ui(self):
        # Header
        tk.Label(self.root, text="SENDING MAIL TO COUNSELOR", font=("Bahnschrift", 14, "bold"), 
                 bg=BG_DARK, fg=ACCENT_GOLD).pack(pady=(40, 10))

        # Animated Email Icon
        self.canvas = tk.Canvas(self.root, width=150, height=100, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(pady=10)
        # Draw a simple envelope
        self.env_body = self.canvas.create_rectangle(30, 30, 120, 80, outline=ACCENT_GOLD, width=2)
        self.env_flap = self.canvas.create_line(30, 30, 75, 55, 120, 30, fill=ACCENT_GOLD, width=2)

        # Status Label
        self.status_label = tk.Label(self.root, text="READY TO DISPATCH PDF", font=("Consolas", 10), 
                                     bg=BG_DARK, fg="#5c5e75")
        self.status_label.pack(pady=10)

        # Dispatch Button
        self.send_btn = tk.Button(self.root, text="🚀 SEND SECURE EMAIL", font=("Arial", 11, "bold"), 
                                  bg=ACCENT_GOLD, fg="#11111b", width=22, height=2, 
                                  relief="flat", command=self.start_dispatch)
        self.send_btn.pack(pady=10)

        # Cleanup Status
        self.cleanup_label = tk.Label(self.root, text="", font=("Arial", 8, "italic"), 
                                      bg=BG_DARK, fg="#313244")
        self.cleanup_label.pack(side="bottom", pady=20)

    def animate_send(self):
        """Animates the envelope flying off screen"""
        if self.is_sending:
            for _ in range(20):
                self.canvas.move(self.env_body, 5, -2)
                self.canvas.move(self.env_flap, 5, -2)
                self.root.update()
                time.sleep(0.02)

    def start_dispatch(self):
        if not os.path.exists(PDF_FILE):
            messagebox.showerror("File Error", "Speech_Notes.pdf not found!")
            return
            
        self.send_btn.config(state="disabled", bg="#313244", text="SENDING...")
        self.is_sending = True
        self.animate_send()
        
        threading.Thread(target=self.email_logic, daemon=True).start()

    def email_logic(self):
        try:
            self.status_label.config(text="ESTABLISHING SMTP_SSL CONNECTION...", fg=ACCENT_GOLD)
            
            # Create email
            msg = EmailMessage()
            msg["Subject"] = "AI-Based Speech Notes"
            msg["From"] = SENDER_EMAIL
            msg["To"] = RECEIVER_EMAIL
            msg.set_content("Hello,\n\nPlease find the attached speech notes generated automatically.\n\nRegards,\nAI Speech Notes System")

            # Attach PDF
            with open(PDF_FILE, "rb") as f:
                pdf_data = f.read()
                msg.add_attachment(pdf_data, maintype="application", subtype="pdf", filename=PDF_FILE)

            # Send
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(SENDER_EMAIL, APP_PASSWORD)
                server.send_message(msg)

            self.status_label.config(text="✅ DISPATCH SUCCESSFUL", fg=SUCCESS_GREEN)
            time.sleep(1)
            
            # --- AUTO CLEANUP PHASE ---
            self.perform_cleanup()

        except Exception as e:
            self.status_label.config(text="❌ DISPATCH FAILED", fg="#ff4b5c")
            messagebox.showerror("SMTP Error", f"Connection failed: {str(e)}")
            self.send_btn.config(state="normal", bg=ACCENT_GOLD, text="RETRY")

    def perform_cleanup(self):
        self.status_label.config(text="🧹 INITIALIZING DATA PURGE...", fg="#89b4fa")
        files = ["input_audio.wav", "output_text.txt", "ai_notes.txt", "Speech_Notes.pdf"]
        
        for f in files:
           
            file_path = os.path.join(BASE_DIR, f)
           
            if os.path.exists(file_path):
                os.remove(file_path)
               
                self.cleanup_label.config(text=f"Purged: {f}")
                time.sleep(0.3)
        
        self.cleanup_label.config(text="SYSTEM CLEAN - ALL TEMPORARY DATA WIPED", fg=SUCCESS_GREEN)
        time.sleep(1.5)
        self.root.destroy()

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
    app = EmailDispatcherUI(root)
    root.mainloop()