@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run RUN_WINDOWS.bat once first to install dependencies.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pytest -q tests/test_task2_pipeline.py
if errorlevel 1 (pause & exit /b 1)
echo.
echo Task 2 tests passed.
pause
