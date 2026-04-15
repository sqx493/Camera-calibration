@echo off
chcp 65001 >nul 2>&1

start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0main.py"
