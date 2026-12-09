@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 ABRIR_EN_NAVEGADOR.py
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python no disponible. Abre ABRIR_RITMO.html con Chrome, Edge o Firefox.
    start "" "%~dp0ABRIR_RITMO.html"
  ) else (
    python ABRIR_EN_NAVEGADOR.py
  )
)
pause
