@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
 ".venv\Scripts\python.exe" bootstrap.py --agent %*
) else (
 py -3 bootstrap.py --agent %*
)
if errorlevel 1 (
 echo Agent setup or startup failed. Check Python and the error above.
 pause
 exit /b 1
)
