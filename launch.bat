@echo off
cd /d %~dp0

:: Activate not needed if using pythonw directly
start "" venv\Scripts\pythonw.exe project\run_app.py
exit