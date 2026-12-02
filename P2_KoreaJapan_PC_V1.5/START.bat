@echo off
setlocal
cd /d "%~dp0"
set "PORT=8875"
if not exist "data\Korea_Japan_Integrated_V1.2.sqlite" (
  echo Database missing. Extract the ENTIRE ZIP first.
  pause
  exit /b 1
)
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sqlite3" >nul 2>&1
  if not errorlevel 1 goto launchpy
)
python -c "import sqlite3" >nul 2>&1
if errorlevel 1 (
  echo Python 3 is required. Install Python or check PATH.
  pause
  exit /b 1
)
python -u app.py
goto end
:launchpy
py -3 -u app.py
:end
echo Server stopped. See messages above.
pause
