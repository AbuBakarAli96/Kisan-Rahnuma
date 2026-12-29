@echo off
cd /d "%~dp0"
if not exist backend\.venv\Scripts\python.exe (
  echo Run setup-windows.bat first.
  pause
  exit /b 1
)
start "Kisan Rahnuma" /D "%~dp0backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log"
timeout /t 4 /nobreak >nul
start "" "http://127.0.0.1:8000"
echo If the browser loads before the API starts, refresh after the terminal says Application startup complete.
exit /b 0
