import cv2
import os
import time
import csv
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

# Import your training script
from train_model import train_model 

# =============================
# CONFIGURATION
# =============================
TOTAL_IMAGES = 150

# Changed to match your screenshot
from project.config import DATASET_PATH
 
CAPTURE_DELAY = 0.1
DUPLICATE_THRESHOLD = 5
CAMERA_INDEX = 1  

# Saves the CSV inside the attendancedataset folder
STUDENT_CSV = DATASET_PATH / "student_details.csv"

# Color Palette (Dark Cyber UI)
BG_MAIN = "#09090b"
BG_CARD = "#18181b"
ACCENT_CYAN = "#06b6d4"
ACCENT_GREEN = "#10b981"
ACCENT_RED = "#ef4444"
TEXT_MAIN = "#f4f4f5"
TEXT_DIM = "#a1a1aa"

class RegistrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ATTENDANCE DATASET COLLECTION")
        
        # Setup Window
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg=BG_MAIN)
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))

        # Core Variables
        self.count = 0
        self.last_capture_time = 0
        self.last_face_image = None
        self.is_capturing = False
        self.cap = None
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

        self.setup_ui()

    def setup_ui(self):
        # --- HEADER ---
        header = tk.Frame(self.root, bg=BG_MAIN)
        header.pack(fill="x", pady=20)
        tk.Label(header, text="ATTENDANCE DATASET LOADING", font=("Orbitron", 28, "bold"), bg=BG_MAIN, fg=ACCENT_CYAN).pack()
        tk.Label(header, text="SYSTEM ONLINE", font=("Consolas", 12), bg=BG_MAIN, fg=ACCENT_GREEN).pack()

        # --- MAIN CONTAINER (Side by Side) ---
        main_layout = tk.Frame(self.root, bg=BG_MAIN)
        main_layout.pack(fill="both", expand=True, padx=40, pady=20)

        # ==========================================
        # LEFT PANEL: FORM & CONTROLS
        # ==========================================
        left_panel = tk.Frame(main_layout, bg=BG_CARD, bd=1, highlightbackground="#333", highlightthickness=1)
        left_panel.pack(side="left", fill="y", expand=False, ipadx=20, ipady=20)

        tk.Label(left_panel, text="[ IDENTITY REGISTRATION ]", font=("Consolas", 14, "bold"), 
                 bg=BG_CARD, fg=ACCENT_CYAN).pack(pady=(20, 30))

        # Inputs
        labels = ["ROLL NO", "FULL NAME", "DOB (DD-MM-YYYY)", "DEPARTMENT", "YEAR"]
        keys = ["roll", "name", "dob", "dept", "year"]
        self.entries = {}

        for i, text in enumerate(labels):
            tk.Label(left_panel, text=text, font=("Consolas", 10, "bold"), bg=BG_CARD, fg=TEXT_DIM).pack(anchor="w", padx=20)
            ent = tk.Entry(left_panel, font=("Arial", 14), bg="#000000", fg=TEXT_MAIN, 
                           insertbackground=ACCENT_CYAN, relief="solid", highlightcolor=ACCENT_CYAN, highlightthickness=1)
            ent.pack(fill="x", padx=20, pady=(5, 15), ipady=5)
            self.entries[keys[i]] = ent

        # Status & Progress
        self.status_label = tk.Label(left_panel, text="STATUS: STANDBY", font=("Consolas", 12, "bold"), bg=BG_CARD, fg="#eab308")
        self.status_label.pack(pady=(20, 10))

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Cyan.Horizontal.TProgressbar", troughcolor="#000", background=ACCENT_CYAN)
        
        self.progress = ttk.Progressbar(left_panel, length=350, mode='determinate', 
                                        maximum=TOTAL_IMAGES, style="Cyan.Horizontal.TProgressbar")
        self.progress.pack(padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(left_panel, bg=BG_CARD)
        btn_frame.pack(pady=30)

        self.start_btn = tk.Button(btn_frame, text="INITIATE SCAN", font=("Arial Black", 11), bg=ACCENT_CYAN, fg="#000", 
                                   width=16, height=2, cursor="hand2", relief="flat", command=self.validate_and_start)
        self.start_btn.pack(side="left", padx=10)

        tk.Button(btn_frame, text="TERMINATE", font=("Arial Black", 11), bg=ACCENT_RED, fg="#fff", 
                  width=12, height=2, cursor="hand2", relief="flat", command=self.close_app).pack(side="left", padx=10)

        # ==========================================
        # RIGHT PANEL: STABLE CAMERA FEED
        # ==========================================
        right_panel = tk.Frame(main_layout, bg="#000", highlightbackground=ACCENT_CYAN, highlightthickness=2)
        right_panel.pack(side="right", fill="both", expand=True, padx=(20, 0))

        self.cam_label = tk.Label(right_panel, bg="black", width=800, height=600)
        self.cam_label.pack(expand=True)

    def validate_and_start(self):
        data = {k: v.get().strip() for k, v in self.entries.items()}
        
        if any(not val for val in data.values()):
            messagebox.showwarning("Incomplete Data", "Please fill in all student details.")
            return

        if os.path.exists(STUDENT_CSV):
            with open(STUDENT_CSV, "r") as file:
                for row in csv.reader(file):
                    if row and row[0] == data['roll']:
                        messagebox.showerror("Duplicate", f"Roll No {data['roll']} is already registered.")
                        return

        self.folder_name = f"{data['roll']}_{data['dept']}_{data['year']}"
        self.student_path = DATASET_PATH / self.folder_name
        
        if os.path.exists(self.student_path):
            messagebox.showerror("Error", "Dataset folder for this student already exists.")
            return
            
        os.makedirs(self.student_path, exist_ok=True)

        file_exists = os.path.isfile(STUDENT_CSV)
        with open(STUDENT_CSV, "a", newline="") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["RollNo", "Name", "DOB", "Department", "Year"])
            writer.writerow([data['roll'], data['name'], data['dob'], data['dept'], data['year']])

        self.is_capturing = True
        self.start_btn.config(state="disabled", text="SCANNING...", bg="#3f3f46", fg="#fff")
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        self.update_frame()

    def update_frame(self):
        if not self.is_capturing:
            return

        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            instruction = "LOOK AT LENS"
            if 30 <= self.count < 60: instruction = "MOVE HEAD UP & DOWN"
            elif 60 <= self.count < 90: instruction = "TURN HEAD LEFT & RIGHT"
            elif 90 <= self.count < 120: instruction = "TILT HEAD SLIGHTLY"
            
            self.status_label.config(text=f"PROTOCOL: {instruction}", fg=ACCENT_CYAN)
            current_time = time.time()

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 242, 255), 2)
                
                if current_time - self.last_capture_time >= CAPTURE_DELAY:
                    face_img = gray[y:y+h, x:x+w]
                    face_img = cv2.resize(face_img, (200, 200))

                    is_dup = False
                    if self.last_face_image is not None:
                        diff = cv2.absdiff(face_img, self.last_face_image)
                        if diff.mean() < DUPLICATE_THRESHOLD:
                            is_dup = True

                    if not is_dup:
                        self.count += 1
                        self.last_capture_time = current_time
                        self.last_face_image = face_img.copy()
                        cv2.imwrite(os.path.join(self.student_path, f"img_{self.count}.jpg"), face_img)
                        self.progress['value'] = self.count
                    else:
                        cv2.putText(frame, "MOVE SLIGHTLY", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            frame = cv2.resize(frame, (800, 600))
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.cam_label.imgtk = imgtk
            self.cam_label.configure(image=imgtk)

        if self.count < TOTAL_IMAGES:
            self.root.after(15, self.update_frame)
        else:
            self.complete_process()

    def complete_process(self):
        self.is_capturing = False
        if self.cap:
            self.cap.release()
        
        self.status_label.config(text="SCAN COMPLETE. TRAINING...", fg=ACCENT_GREEN)
        self.root.update()
        
        # Trigger model training seamlessly!
        try:
            train_model()
            messagebox.showinfo("Success", f"Registration Complete!\nImages captured and Model Trained successfully.")
        except Exception as e:
            messagebox.showerror("Training Error", f"Images saved, but training failed:\n{e}")

        self.close_app()

    def close_app(self):
        if self.cap:
            self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    if not os.path.exists(DATASET_PATH):
        os.makedirs(DATASET_PATH, exist_ok=True)
        
    root = tk.Tk()
    app = RegistrationApp(root)
    root.mainloop()