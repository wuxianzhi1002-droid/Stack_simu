@echo off
setlocal
cd /d "%~dp0"
"%~dp0env\Scripts\python.exe" -u "%~dp0probe.py" --mode coreclr
set "probe_exit=%ERRORLEVEL%"
echo.
echo Test exit code: %probe_exit%
echo Evidence is saved in the runs folder next to this launcher.
pause
exit /b %probe_exit%
