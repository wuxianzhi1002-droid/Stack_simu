@echo off
rem Legacy source preserved; default 8769 now uses the corrected-OAP cloud app.
cd /d "%~dp0..\optical_spectrum_web_cloud_oap_20261021_v3"
"..\..\06_environment\open_optics_validation_20261001\Scripts\python.exe" -B -X utf8 app.py
pause
