@echo off
setlocal EnableExtensions
REM Arranque en Windows (doble clic o desde CMD/PowerShell)
cd /d "%~dp0\.."

REM Preferir el launcher "py" (Python.org en Windows); si no, "python"
set "PYEXE="
where py >nul 2>&1 && set "PYEXE=py -3"
if not defined PYEXE (
  where python >nul 2>&1 && set "PYEXE=python"
)
if not defined PYEXE (
  echo No se encontro Python en el PATH.
  echo Instale Python 3.10+ desde https://www.python.org/downloads/
  echo y marque: "Add python.exe to PATH" y "tcl/tk and IDLE".
  pause
  exit /b 1
)

echo Usando: %PYEXE%
%PYEXE% -c "import sys; print(sys.version)"
if errorlevel 1 (
  echo No se pudo ejecutar Python.
  pause
  exit /b 1
)

REM Comprobar dependencias minimas; si faltan, instalar requirements.txt
%PYEXE% -c "import numpy,matplotlib,openpyxl" >nul 2>&1
if errorlevel 1 (
  echo Faltan dependencias. Instalando requirements.txt ...
  %PYEXE% -m pip install -r requirements.txt
  if errorlevel 1 (
    echo.
    echo Fallo pip. Pruebe manualmente:
    echo   %PYEXE% -m pip install -r requirements.txt
    pause
    exit /b 1
  )
)

REM reportlab es necesario solo para el PDF; se intenta instalar si falta
%PYEXE% -c "import reportlab" >nul 2>&1
if errorlevel 1 (
  echo Instalando reportlab ^(informe ejecutivo PDF^)...
  %PYEXE% -m pip install "reportlab>=4.0,<5.1.1" "pillow>=9,<13"
)

echo.
echo Iniciando Laboratorio Markov Streaming...
%PYEXE% -m app.main
set "ERR=%ERRORLEVEL%"
if not "%ERR%"=="0" (
  echo.
  echo La app salio con codigo %ERR%.
  echo Si el error menciona tkinter: reinstale Python marcando "tcl/tk and IDLE".
  echo Si falta un modulo: %PYEXE% -m pip install -r requirements.txt
  pause
  exit /b %ERR%
)
endlocal
