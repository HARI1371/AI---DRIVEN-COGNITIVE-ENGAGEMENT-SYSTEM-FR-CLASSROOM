@echo off
title Create Desktop Shortcut

echo Creating Desktop Shortcut for AI Cognitive Engagement System...

:: Define the temporary VBScript file
set SCRIPT="%TEMP%\%RANDOM%_shortcut_maker.vbs"

:: 👇 CHANGE YOUR APP NAME HERE
set APPNAME= AI CLASSROOM

:: 👇 ICON FILE (must be .ico)
set ICON=%~dp0logo.ico

:: Write VBScript
echo Set oWS = WScript.CreateObject("WScript.Shell") > %SCRIPT%
echo sLinkFile = oWS.SpecialFolders("Desktop") ^& "\%APPNAME%.lnk" >> %SCRIPT%
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> %SCRIPT%
echo oLink.TargetPath = "%~dp0launch.bat" >> %SCRIPT%
echo oLink.WorkingDirectory = "%~dp0" >> %SCRIPT%
echo oLink.Description = "Launch %APPNAME%" >> %SCRIPT%

:: ✅ Enable icon
echo oLink.IconLocation = "%ICON%,0" >> %SCRIPT%

echo oLink.Save >> %SCRIPT%

:: Run script
cscript /nologo %SCRIPT%

:: Delete temp file
del %SCRIPT%

echo.
echo ✅ Shortcut created successfully!
pause