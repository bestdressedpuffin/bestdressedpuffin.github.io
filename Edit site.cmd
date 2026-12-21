@echo off
rem Double-click to edit the site. Close this window to stop the editor.
cd /d "%~dp0"
python editor.py
if errorlevel 1 pause
