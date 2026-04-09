import webview
import threading
import time
import subprocess
import sys
import os

# Fix working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

def start_flask():
    # Start Flask in background (NON-BLOCKING)
    subprocess.Popen([sys.executable, "app.py"])

# Start Flask in background thread
threading.Thread(target=start_flask, daemon=True).start()

# Wait for server to start
time.sleep(5)

# Create window (normal size first)
window = webview.create_window(
    "AI Cognitive Engagement System",
    "http://127.0.0.1:5000",
    width=1200,
    height=800,
    resizable=True
)

# 🔥 Start and maximize
webview.start(lambda: window.maximize())