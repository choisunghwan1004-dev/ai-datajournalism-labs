@echo off
setlocal
cd /d "%~dp0"
if not defined SHAI_ENGINE_DIR set /p "SHAI_ENGINE_DIR=SHAI engine folder: "
if not defined SHAI_WORKSPACE set /p "SHAI_WORKSPACE=SHAI workspace folder: "
if not defined SHAI_P2_MODEL set /p "SHAI_P2_MODEL=Installed Ollama model name: "
set "SHAI_P2_TRANSPORT=mcp"
if not defined SHAI_PYTHON for /f "delims=" %%i in ('where python 2^>nul') do if not defined SHAI_PYTHON set "SHAI_PYTHON=%%i"
if not defined SHAI_PYTHON goto fail
"%SHAI_PYTHON%" -c "import mcp; print('MCP SDK found')"
if errorlevel 1 goto fail
"%SHAI_PYTHON%" CHECK_SHAI_MCP.py
if errorlevel 1 goto fail
call START.bat
exit /b
:fail
echo MCP setup failed. See MCP_SETUP_KO.md. Independent mode: START.bat
pause
exit /b 1
