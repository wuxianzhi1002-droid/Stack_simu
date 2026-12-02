@echo off
setlocal
cd /d "%~dp0"
set "SPECTRUM_PYTHON=%~dp0..\..\06_environment\open_optics_validation_20261001\Scripts\python.exe"
if not exist "%SPECTRUM_PYTHON%" (
  echo Python environment not found.
  pause
  exit /b 1
)
echo Open http://127.0.0.1:8766 in your browser. Updated continuous-pupil kernel.
"%SPECTRUM_PYTHON%" "%~dp0app.py"
pause
