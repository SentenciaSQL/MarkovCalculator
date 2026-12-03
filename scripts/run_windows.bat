@echo off
REM Arranque rápido en Windows (doble clic o desde CMD)
cd /d "%~dp0\.."
python -m app.main
if errorlevel 1 (
  echo.
  echo Si falla, instale dependencias con:
  echo   python -m pip install -r requirements.txt
  pause
)
