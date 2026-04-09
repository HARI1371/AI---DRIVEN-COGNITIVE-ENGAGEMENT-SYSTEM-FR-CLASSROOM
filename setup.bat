@echo off
title AI System Setup

echo Checking if Python is installed...
python --version >nul 2>&1

IF %ERRORLEVEL% NEQ 0 (
    echo Python is not installed or not in PATH. 
    echo Installing Python 3.9.6 silently...
    :: Runs the installer silently and adds it to the system PATH automatically
    start /wait python-3.9.6.exe /quiet PrependPath=1
    echo Python installation complete!
    
    :: The terminal needs to be restarted to recognize the new PATH
    echo Please close this window and run setup.bat one more time to install the libraries.
    pause
    exit
) ELSE (
    echo Python is already installed!
)

echo.
echo Installing libraries from requirements.txt...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo All requirements installed successfully! Your system is ready.
call create_shortcut.bat
pause