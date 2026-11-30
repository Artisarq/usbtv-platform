@echo off
rem USBTV - Preparar USB (Windows). Doble clic para empezar.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0preparar-usbtv.ps1" %*
pause
