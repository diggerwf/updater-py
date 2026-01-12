@echo off
REM Dieses Skript dient zum Starten des Python-Updaters (updater.py) unter Windows

SET PYTHON_SCRIPT=updater.py

REM Stellt sicher, dass das Skript im gleichen Verzeichnis ausgeführt wird,
REM wo die Batch-Datei liegt.
cd /d "%~dp0"

echo Starte Updater...

REM Prüfe, ob "python" oder "python3" im PATH ist und führe das Skript aus.
REM Wir verwenden 'where' (Windows-Äquivalent zu 'which'/'command -v').

where python >nul 2>nul
if %errorlevel% equ 0 (
    echo Verwende 'python'
    python "%PYTHON_SCRIPT%"
    goto :EOF
)

where python3 >nul 2>nul
if %errorlevel% equ 0 (
    echo Verwende 'python3'
    python3 "%PYTHON_SCRIPT%"
    goto :EOF
)

REM Wenn keine der Optionen funktioniert hat
echo.
echo FEHLER: Weder 'python' noch 'python3' wurde im Systempfad (PATH) gefunden.
echo Bitte stellen Sie sicher, dass Python installiert ist und zur Umgebungsvariable PATH hinzugefügt wurde.
pause