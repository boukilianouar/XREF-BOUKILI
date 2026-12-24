@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv || goto error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
.venv\Scripts\python.exe -m unittest -v || goto error
call Lancer.cmd
exit /b
:error
echo Installation interrompue. Verifier Python 3.12 et la connexion.
pause
