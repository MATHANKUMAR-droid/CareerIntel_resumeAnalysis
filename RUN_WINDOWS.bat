@echo off
setlocal
cd /d "%~dp0"
echo ===============================================
echo CareerIntel - Windows setup and API launcher
echo ===============================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10+ and enable Add Python to PATH.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  python -m venv .venv
  if errorlevel 1 goto :error
)
echo Installing project dependencies...
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto :error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto :error
echo.
echo API starting at http://127.0.0.1:8000/docs
echo Keep this window open while using CareerIntel.
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
if errorlevel 1 goto :error
goto :eof
:error
echo.
echo Setup failed. Read the error above and check Python / internet connectivity.
pause
exit /b 1
