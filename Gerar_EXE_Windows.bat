@echo off
setlocal
cd /d "%~dp0"
py -3 -m venv .venv
if errorlevel 1 goto erro
.venv\Scripts\python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto erro
.venv\Scripts\python tools\generate_assets.py
if errorlevel 1 goto erro
.venv\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed --name BombBeach --add-data "assets\painted;assets\painted" --add-data "assets\music;assets\music" --add-data "assets\sfx;assets\sfx" --add-data "assets\licenses;assets\licenses" main.py
if errorlevel 1 goto erro
echo.
echo Pronto: dist\BombBeach.exe - arquivo unico, sem pasta de assets ao lado.
pause
exit /b 0
:erro
echo Falha ao gerar o executavel. Confira as mensagens acima.
pause
exit /b 1
