@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
 ".venv\Scripts\python.exe" tools\manage_fleet.py network
) else (
 py -3 tools\manage_fleet.py network
)
pause
