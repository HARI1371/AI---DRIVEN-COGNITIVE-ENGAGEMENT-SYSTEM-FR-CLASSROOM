import os
import time
import subprocess

# -------- BASE DIRECTORY (VERY IMPORTANT) --------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# -------- FORCE VENV PYTHON --------
PYTHON = os.path.join(BASE_DIR, "..", "..", "..", "venv", "Scripts", "python.exe")
PYTHON = os.path.abspath(PYTHON)

print("========================================")
print(" AI-Based Speech to Smart Notes System ")
print("========================================\n")

# -------- CLEAN OLD FILES --------
files_to_clear = [
    os.path.join(BASE_DIR, "input_audio.wav"),
    os.path.join(BASE_DIR, "output_text.txt"),
    os.path.join(BASE_DIR, "ai_notes.txt"),
    os.path.join(BASE_DIR, "Speech_Notes.pdf")
]

for file in files_to_clear:
    if os.path.exists(file):
        os.remove(file)

# ---------------- STEP 1: RECORD AUDIO ----------------
print("🎤 Opening recorder...")
subprocess.run([PYTHON, os.path.join(BASE_DIR, "record_audio.py")])

# Wait for audio file
audio_path = os.path.join(BASE_DIR, "input_audio.wav")

print("⏳ Waiting for audio file...")
while not os.path.exists(audio_path):
    time.sleep(1)

print("✅ Audio captured\n")

# ---------------- STEP 2: WHISPER TRANSCRIPTION ----------------
print("🧠 Running Whisper (Speech → English Text)...")
subprocess.run([PYTHON, os.path.join(BASE_DIR, "whisper_transcribe.py")])
print("✅ Transcription completed\n")

# ---------------- STEP 3: GEMINI AI NOTES ----------------
print("🤖 Generating AI summary & key points...")
subprocess.run([PYTHON, os.path.join(BASE_DIR, "gemini_notes.py")])
print("✅ AI notes generated\n")

# ---------------- STEP 4: SMART PDF GENERATION ----------------
print("📄 Creating smart PDF (Class + AI notes)...")
subprocess.run([PYTHON, os.path.join(BASE_DIR, "generate_pdf.py")])
print("✅ PDF generated\n")

# ---------------- STEP 5: SEND EMAIL + CLEANUP ----------------
print("📧 Sending email and cleaning up...")
subprocess.run([PYTHON, os.path.join(BASE_DIR, "send_email.py")])

print("\n========================================")
print(" ✅ PROCESS COMPLETED SUCCESSFULLY ")
print(" 📘 Smart notes generated & emailed ")
print("========================================")