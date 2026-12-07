@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto fallback
py -3 -m pip install -r requirements-stat.txt
if errorlevel 1 goto failed
pause
exit /b 0
:fallback
python -m pip install -r requirements-stat.txt
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Installation failed. Check Python and pip.
pause
exit /b 1
