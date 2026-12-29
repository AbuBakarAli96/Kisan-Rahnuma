@echo off
cd /d "%~dp0"
if not exist backend\.venv\Scripts\python.exe (
  echo Run setup-windows.bat first.
  pause
  exit /b 1
)
if not exist frontend\node_modules (
  cd frontend
  call npm ci
  if errorlevel 1 exit /b 1
  cd ..
)
start "Kisan Rahnuma API" /D "%~dp0backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000 --no-access-log"
start "Kisan Rahnuma Frontend" /D "%~dp0frontend" cmd /k "npm run dev"
echo Open http://localhost:5173 after both terminals are ready.
