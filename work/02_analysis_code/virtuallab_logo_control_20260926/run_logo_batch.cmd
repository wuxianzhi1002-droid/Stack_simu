@echo off
setlocal
cd /d "%~dp0"
"%~dp0..\virtuallab_python_probe_20260924\env\Scripts\python.exe" -B -u "%~dp0probe_logo.py" --mode batch
set "probe_exit=%ERRORLEVEL%"
echo.
echo Exit code: %probe_exit%. Inspect the evidence folder; this is not numerical validation.
pause
exit /b %probe_exit%
