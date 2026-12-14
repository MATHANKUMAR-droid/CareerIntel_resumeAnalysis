@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run RUN_WINDOWS.bat once first to install dependencies.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m app.evaluation.evaluate_extraction
if errorlevel 1 (pause & exit /b 1)
echo.
echo Report saved to outputs\task2_evaluation.json
pause
