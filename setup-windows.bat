@echo off
cd /d "%~dp0"
if exist backend\.venv\Scripts\python.exe goto install
py -3.11 --version >nul 2>nul
if not errorlevel 1 (
  py -3.11 -m venv backend\.venv
  if errorlevel 1 goto failed
  goto install
)
py -3.12 --version >nul 2>nul
if not errorlevel 1 (
  py -3.12 -m venv backend\.venv
  if errorlevel 1 goto failed
  goto install
)
python -c "import sys; assert sys.version_info[:2] in ((3,11),(3,12))" >nul 2>nul
if errorlevel 1 goto failed
python -m venv backend\.venv
if errorlevel 1 goto failed
:install
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if errorlevel 1 goto failed
echo Setup finished. Run start-windows.bat.
pause
exit /b 0
:failed
echo Setup failed. Check Python 3.11 or 3.12, internet, and the error above.
pause
exit /b 1
