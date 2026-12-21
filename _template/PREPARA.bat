@echo off
rem Doppio clic: dice cosa scaricare da Fab e rifa' le nostre modifiche. Si puo' rilanciare quando si vuole.
set "T=%~dp0..\_tools\prepara.ps1"
if not exist "%T%" set "T=%~dp0..\..\_tools\prepara.ps1"
if not exist "%T%" (echo Questa cartella va dentro "giochi": git clone https://github.com/GiornoGaming/giochi & pause & exit /b 1)
powershell -NoProfile -ExecutionPolicy Bypass -File "%T%" -Gioco "%~dp0."
pause
