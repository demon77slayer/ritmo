@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 PROBAR_MOVIL.py
) else (
  python PROBAR_MOVIL.py
)
pause
