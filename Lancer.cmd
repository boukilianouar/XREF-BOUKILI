@echo off
cd /d "%~dp0"
echo Ouvrir http://127.0.0.1:8765 apres le demarrage.
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8765
pause
