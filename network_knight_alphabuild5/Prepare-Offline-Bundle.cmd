@echo off
setlocal
cd /d "%~dp0"
py -3 tools\prepare_offline.py %*
pause
