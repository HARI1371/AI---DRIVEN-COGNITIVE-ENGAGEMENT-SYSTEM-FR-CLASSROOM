import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import cv2
import pickle
import face_recognition
import pandas as pd
import numpy as np
import os
import time
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from datetime import datetime

# Google Sheets Imports
import gspread
from google.oauth2.service_account import Credentials

from project.config import DATASET_PATH, MODEL_FILE, CREDENTIALS_FILE

# =============================
# CONFIGURATION
# =============================
CONFIDENCE_THRESHOLD = 60
FRAME_LIMIT = 150
PRESENCE_THRESHOLD_PERCENT = 40
CAMERA_INDEX = 1  

# Paths (Matched to your screenshot)

STUDENT_CSV = DATASET_PATH / "student_details.csv"


# Google Sheets Config
SPREADSHEET_ID = "14xI6rQg6G2NBd2y6eBVCQ6-Q8EoC-LhJap1B4Gz45RY"

# Aesthetic Palette (Dark Cyber UI)
BG_MAIN = "#09090b"
BG_CARD = "#18181b"
ACCENT_CYAN = "#06b6d4"
ACCENT_GREEN = "#10b981"
ACCENT_RED = "#ef4444"
TEXT_MAIN = "#f4f4f5"
TEXT_DIM = "#a1a1aa"

class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CLASSROOM ATTENDANCE BOT")
        
        # 1. INITIALIZE FULL SCREEN
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg=BG_MAIN)
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))

        # Variables
        self.is_running = False
        self.frame_count = 0
        self.attendance_counter = {}
        self.known_encodings = []
        self.known_labels = []
        self.cap = None
        
        self.setup_ui()
        self.load_resources()

    def setup_ui(self):
        # --- HEADER ---
        header = tk.Frame(self.root, bg=BG_MAIN)
        header.pack(fill="x", pady=20)
        tk.Label(header, text="ATTENDANCE SCANNER", font=("Orbitron", 28, "bold"), bg=BG_MAIN, fg=ACCENT_CYAN).pack()
        
        self.session_info = tk.Label(header, text="SYSTEM STATUS: WAITING FOR SESSION DATA", font=("Consolas", 12), bg=BG_MAIN, fg=ACCENT_CYAN)
        self.session_info.pack()

        # --- MAIN CONTAINER (Side by Side) ---
        main_layout = tk.Frame(self.root, bg=BG_MAIN)
        main_layout.pack(fill="both", expand=True, padx=40, pady=20)

        # ==========================================
        # LEFT PANEL: SESSION SETTINGS & CONTROLS
        # ==========================================
        left_panel = tk.Frame(main_layout, bg=BG_CARD, bd=1, highlightbackground="#333", highlightthickness=1)
        left_panel.pack(side="left", fill="y", expand=False, ipadx=20, ipady=20)

        tk.Label(left_panel, text="[ SESSION PARAMETERS ]", font=("Consolas", 14, "bold"), 
                 bg=BG_CARD, fg=ACCENT_CYAN).pack(pady=(20, 30))

        input_wrapper = tk.Frame(left_panel, bg=BG_CARD)
        input_wrapper.pack(fill="x", padx=20)

        # Period Input
        tk.Label(input_wrapper, text="PERIOD (1-8):", bg=BG_CARD, fg=TEXT_DIM, font=("Consolas", 10, "bold")).pack(anchor="w", pady=(10, 2))
        self.period_entry = tk.Entry(input_wrapper, font=("Arial", 14), bg="#000", fg=TEXT_MAIN, 
                                     insertbackground=ACCENT_CYAN, relief="solid", highlightcolor=ACCENT_CYAN, highlightthickness=1)
        self.period_entry.pack(fill="x", ipady=5)

        # Subject Input
        tk.Label(input_wrapper, text="SUBJECT NAME:", bg=BG_CARD, fg=TEXT_DIM, font=("Consolas", 10, "bold")).pack(anchor="w", pady=(20, 2))
        self.subject_entry = tk.Entry(input_wrapper, font=("Arial", 14), bg="#000", fg=TEXT_MAIN, 
                                      insertbackground=ACCENT_CYAN, relief="solid", highlightcolor=ACCENT_CYAN, highlightthickness=1)
        self.subject_entry.pack(fill="x", ipady=5)

        # Status & Progress
        self.status_label = tk.Label(left_panel, text="VERIFY SESSION TO INITIALIZE", font=("Consolas", 12, "bold"), bg=BG_CARD, fg="#eab308")
        self.status_label.pack(pady=(40, 10))

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Cyan.Horizontal.TProgressbar", troughcolor="#000", background=ACCENT_CYAN)
        
        self.progress = ttk.Progressbar(left_panel, length=350, mode='determinate', 
                                        maximum=FRAME_LIMIT, style="Cyan.Horizontal.TProgressbar")
        self.progress.pack(padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(left_panel, bg=BG_CARD)
        btn_frame.pack(pady=30)

        self.start_btn = tk.Button(btn_frame, text="BEGIN SCAN", font=("Arial Black", 11), bg=ACCENT_CYAN, fg="#000", 
                                   width=16, height=2, cursor="hand2", relief="flat", command=self.start_attendance_process)
        self.start_btn.pack(side="left", padx=10)

        tk.Button(btn_frame, text="ABORT", font=("Arial Black", 11), bg=ACCENT_RED, fg="#fff", 
                  width=12, height=2, cursor="hand2", relief="flat", command=self.close_app).pack(side="left", padx=10)

        # ==========================================
        # RIGHT PANEL: STABLE CAMERA FEED
        # ==========================================
        right_panel = tk.Frame(main_layout, bg="#000", highlightbackground=ACCENT_CYAN, highlightthickness=2)
        right_panel.pack(side="right", fill="both", expand=True, padx=(20, 0))

        # Fixed size camera label
        self.cam_label = tk.Label(right_panel, bg="black", width=800, height=600)
        self.cam_label.pack(expand=True)

    def load_resources(self):
        try:
            if os.path.exists(MODEL_FILE):
                with open(MODEL_FILE, "rb") as f:
                    self.known_encodings, self.known_labels = pickle.load(f)
            else:
                messagebox.showerror("Error", f"Model file '{MODEL_FILE}' not found! Train the model first.")
                return

            if os.path.exists(STUDENT_CSV):
                self.students_df = pd.read_csv(STUDENT_CSV).sort_values("RollNo")
                for _, row in self.students_df.iterrows():
                    self.attendance_counter[int(row["RollNo"])] = 0
            else:
                messagebox.showerror("Error", f"CSV file '{STUDENT_CSV}' not found!")
                return
            
            if not os.path.exists(CREDENTIALS_FILE):
                messagebox.showwarning("Warning", f"Google credentials '{CREDENTIALS_FILE}' not found! Cloud sync will fail.")

            self.session_info.config(text="DATABASE CONNECTED: READY", fg=ACCENT_GREEN)
        except Exception as e:
            messagebox.showerror("Resource Error", f"Failed to load resources: {e}")

    def start_attendance_process(self):
        if not self.period_entry.get() or not self.subject_entry.get():
            messagebox.showwarning("PROTOCOL ERROR", "Session parameters missing.")
            return

        self.period_column = f"P{self.period_entry.get()}_{self.subject_entry.get()}"
        
        self.is_running = True
        self.frame_count = 0
        self.start_btn.config(state="disabled", text="SCANNING...", bg="#3f3f46", fg="#fff")
        
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        
        # Use Tkinter's native loop instead of threading
        self.scan_frame()

    def scan_frame(self):
        if not self.is_running:
            return

        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            display_frame = frame.copy()
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            face_locations = face_recognition.face_locations(rgb_frame)
            
            if face_locations:
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

                for face_encoding, face_loc in zip(face_encodings, face_locations):
                    y1, x2, y2, x1 = face_loc
                    
                    if len(self.known_encodings) > 0:
                        face_distances = face_recognition.face_distance(self.known_encodings, face_encoding)
                        best_match_index = np.argmin(face_distances)
                        confidence = (1 - face_distances[best_match_index]) * 100

                        if confidence >= CONFIDENCE_THRESHOLD:
                            label = self.known_labels[best_match_index]
                            roll_no = int(label.split("_")[0])
                            
                            # Increment their attendance counter
                            if roll_no in self.attendance_counter:
                                self.attendance_counter[roll_no] += 1
                            
                            cv2.rectangle(display_frame, (x1, y1), (x2, y2), (161, 227, 166), 2)
                            cv2.putText(display_frame, f"ID:{roll_no} | {int(confidence)}%", (x1, y1-10), 
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 242, 255), 2)
                        else:
                            cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                            cv2.putText(display_frame, "UNKNOWN", (x1, y1-10), 
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

            self.frame_count += 1
            self.progress['value'] = self.frame_count
            self.status_label.config(text=f"NEURAL ANALYSIS: FRAME {self.frame_count}/{FRAME_LIMIT}")

            # Fixed resize prevents window shaking
            display_frame = cv2.resize(display_frame, (800, 600))
            img = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.cam_label.imgtk = imgtk
            self.cam_label.configure(image=imgtk)

        # Loop Control
        if self.frame_count < FRAME_LIMIT:
            self.root.after(10, self.scan_frame)
        else:
            self.process_results()

    def process_results(self):
        self.is_running = False
        if self.cap: 
            self.cap.release()
            
        self.status_label.config(text="SCAN COMPLETE. SYNCING TO CLOUD...", fg=ACCENT_CYAN)
        self.root.update()
        
        # Calculate who was present
        present_students = []
        for roll_no, count in self.attendance_counter.items():
            presence_percentage = (count / FRAME_LIMIT) * 100
            if presence_percentage >= PRESENCE_THRESHOLD_PERCENT:
                present_students.append(roll_no)
        
        # Trigger the Cloud Sync automatically
        self.sync_to_cloud(present_students)

    def sync_to_cloud(self, present_students):
        """Automatically pushes the computed attendance to Google Sheets"""
        try:
            scopes = [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=scopes)
            client = gspread.authorize(creds)
            sheet = client.open_by_key(SPREADSHEET_ID)

            date_today = datetime.now().strftime("%d-%m-%Y")

            # Try to open today's sheet, or create it if it doesn't exist
            try:
                worksheet = sheet.worksheet(date_today)
            except gspread.exceptions.WorksheetNotFound:
                worksheet = sheet.add_worksheet(title=date_today, rows="200", cols="20")
                worksheet.append_row(["RollNo", "Name", "Department", "Year"])

            header = worksheet.row_values(1)

            # Ensure the current period/subject column exists
            if self.period_column not in header:
                worksheet.update_cell(1, len(header) + 1, self.period_column)
                header.append(self.period_column)

            col_index = header.index(self.period_column) + 1

            # Update rows for every student
            row = 2
            for _, student in self.students_df.iterrows():
                roll = int(student["RollNo"])
                name = student["Name"]
                dept = student["Department"]
                year = student["Year"]
                
                # Assign status based on the scanner results
                status = "Present" if roll in present_students else "Absent"

                worksheet.update_cell(row, 1, roll)
                worksheet.update_cell(row, 2, name)
                worksheet.update_cell(row, 3, dept)
                worksheet.update_cell(row, 4, year)
                worksheet.update_cell(row, col_index, status)

                row += 1

            messagebox.showinfo("SUCCESS", f"Attendance successfully synced to Google Sheets!\n\nStudents Present: {len(present_students)}")

        except Exception as e:
            messagebox.showerror("CLOUD ERROR", f"Failed to sync with Google Sheets. Check your internet connection and credentials.\n\nError Details:\n{e}")
        finally:
            self.close_app()

    def close_app(self):
        if self.cap:
            self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceApp(root)
    root.mainloop()