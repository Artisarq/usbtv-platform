@echo off
rem USBTV Installer con interfaz grafica (Windows). Requiere Python 3.8+; si no esta, usa el asistente de Rufus.
cd /d "%~dp0"
where py >nul 2>nul && (py -3 installer_gui\servidor.py %* & goto :fin)
where python >nul 2>nul && (python installer_gui\servidor.py %* & goto :fin)
echo No se encontro Python. Se abre el asistente de Rufus sin interfaz grafica.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0windows\preparar-usbtv.ps1"
:fin
pause
