@echo off
setlocal EnableExtensions
REM Genera dist\MarkovStreaming.exe (onefile: un solo .exe, sin carpeta _internal)
cd /d "%~dp0\.."

set "PYEXE="
where py >nul 2>&1 && set "PYEXE=py -3"
if not defined PYEXE (
  where python >nul 2>&1 && set "PYEXE=python"
)
if not defined PYEXE (
  echo No se encontro Python en el PATH.
  pause
  exit /b 1
)

echo Usando: %PYEXE%
%PYEXE% -c "import sys; print(sys.version)"

echo.
echo Instalando dependencias de la app + PyInstaller...
%PYEXE% -m pip install -r requirements.txt "pyinstaller>=6.0"
if errorlevel 1 (
  echo Fallo pip.
  pause
  exit /b 1
)

echo.
echo Empaquetando MarkovStreaming.exe ^(onefile / windowed^)...
%PYEXE% -m PyInstaller --noconfirm --windowed --onefile --name MarkovStreaming ^
  --add-data "markov_streaming;markov_streaming" ^
  --hidden-import=app ^
  --hidden-import=markov_streaming ^
  --collect-submodules=app ^
  --collect-submodules=markov_streaming ^
  app\main.py
if errorlevel 1 (
  echo.
  echo Fallo PyInstaller.
  pause
  exit /b 1
)

echo.
echo Listo: dist\MarkovStreaming.exe
echo Puede copiar solo ese .exe; no hace falta ninguna carpeta _ junto a el.
explorer dist
endlocal
