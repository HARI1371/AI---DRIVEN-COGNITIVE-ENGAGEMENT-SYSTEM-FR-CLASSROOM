from flask import Flask, render_template, request, redirect, url_for, session, flash
import subprocess

import sys
print("Python Path:", sys.executable)

# ---------------- INIT ----------------
app = Flask(__name__)
app.secret_key = "spidey_secret_key"

# ---------------- LOGIN CREDENTIALS ----------------
USERNAME = "Admin"
PASSWORD = "1234"

# ---------------- HOME ROUTE ----------------
@app.route('/')
def home():
    return redirect(url_for('login'))

# ---------------- LOGIN LOGIC ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        if user == USERNAME and pwd == PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid Credentials ❌", "error")
            return redirect(url_for('login'))

    return render_template('login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('dashboard.html')

# ---------------- ATTENDANCE MENU ----------------
@app.route('/attendance_menu')
def attendance_menu():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('attendance.html')

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# =====================================================
# 🔥 MODULE ROUTES (LOGIC UNCHANGED)
# =====================================================

@app.route('/collect_images', methods=['POST'])
def collect_images():
    subprocess.Popen(["python", "models/attendance/collect_images.py"])
    flash("Biometric Enrollment Started 📸", "success")
    return redirect(url_for('attendance_menu'))

@app.route('/take_attendance', methods=['POST'])
def take_attendance():
    subprocess.Popen(["python", "models/attendance/take_attendance.py"])
    flash("AI Scanning Protocol Active 🎯", "success")
    return redirect(url_for('attendance_menu'))

@app.route('/add_student_ui', methods=['POST'])
def add_student_ui():
    subprocess.Popen(["python", "models/attendance/add_student_ui.py"])
    flash("Student Enrollment Interface Opened ✅", "success")
    return redirect(url_for('dashboard'))

@app.route('/view_students', methods=['POST'])
def view_students():
    subprocess.Popen(["python", "models/attendance/view_students.py"])
    flash("Accessing Student Database... ✅", "success")
    return redirect(url_for('dashboard'))

@app.route('/marks_ui', methods=['POST'])
def marks_ui():
    subprocess.Popen(["python", "models/attendance/marks_ui.py"])
    flash("Academic Grading Portal Opened ✅", "success")
    return redirect(url_for('dashboard'))

@app.route('/analysis_ui', methods=['POST'])
def analysis_ui():
    subprocess.Popen(["python", "models/attendance/analysis_ui.py"])
    flash("Generating Performance Analytics... 📊", "success")
    return redirect(url_for('dashboard'))

@app.route('/counselling', methods=['POST'])
def counselling():
    subprocess.Popen(["python", "models/counselling/main.py"])
    flash("AI Counselling Session Initialized 🧠", "success")
    return redirect(url_for('dashboard'))

@app.route('/noise', methods=['POST'])
def noise():
    subprocess.Popen(["python", "models/noise/server.py"])
    flash("Acoustic Monitoring System Online 🔊", "success")
    return redirect(url_for('dashboard'))

@app.route('/speech_to_pdf', methods=['POST'])
def speech_to_pdf():
    subprocess.Popen(["python", "models/speech_to_pdf/run_all.py"])
    flash("Speech-to-Text Transcription Started 🎤", "success")
    return redirect(url_for('dashboard'))



# ---------------- RUN SYSTEM ----------------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=True)