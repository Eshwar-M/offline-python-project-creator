@echo off
setlocal
cd /d "%~dp0"
python project_creator_gui.py
if errorlevel 1 pause
