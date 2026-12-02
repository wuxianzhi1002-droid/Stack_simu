@echo off
setlocal
cd /d "%~dp0"
"%~dp0..\virtuallab_python_probe_20260924\env\Scripts\python.exe" -B -u "%~dp0probe_v761.py"
set "probe_exit=%ERRORLEVEL%"
echo.
echo Test exit code: %probe_exit%
echo Evidence is saved in the runs folder next to this launcher.
pause
exit /b %probe_exit%
