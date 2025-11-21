@echo off
echo Starting Traffic Watch AI Detector...
cd /d "%~dp0"
call venv\Scripts\activate.bat
python detector.py
pause
