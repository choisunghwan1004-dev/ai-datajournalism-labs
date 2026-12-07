@echo off
setlocal
cd /d "%~dp0"
if not exist "data\Korea_Japan_Integrated_V1.2.sqlite" goto missing
if exist ".venv-web\Scripts\python.exe" goto deps
py -3.12 -m venv .venv-web
if errorlevel 1 py -3.11 -m venv .venv-web
if errorlevel 1 goto fail
:deps
".venv-web\Scripts\python.exe" -c "import numpy,pandas,scipy,sklearn"
if errorlevel 1 (
  ".venv-web\Scripts\python.exe" -m pip install -r requirements-stat.txt
  if errorlevel 1 goto fail
)
".venv-web\Scripts\python.exe" -u web_start.py --open
if errorlevel 1 goto fail
exit /b 0
:missing
echo Database missing. Extract the full ZIP.
goto fail
:fail
echo Startup failed. Check Python 3.11/3.12, port 8877 and WEB_SETUP_KO.md.
pause
exit /b 1
