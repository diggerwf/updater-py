#!/bin/bash

# Dieses Skript dient zum Starten des Python-Updaters (updater.py)

# Pfad zum Python-Skript definieren
PYTHON_SCRIPT="updater.py"

# Sicherstellen, dass das Skript im gleichen Verzeichnis wie das Start-Skript liegt
# und das Arbeitsverzeichnis auf dieses Verzeichnis setzen.
cd "$(dirname "$0")" || exit 1

# Prüfen, ob der Python-Interpreter verfügbar ist und das Skript ausführen.
# Wir verwenden 'python3', da moderne Linux-Systeme oft 'python' als Python 2.x beibehalten.
if command -v python3 &> /dev/null
then
    echo "Starte Updater mit Python 3..."
    python3 "$PYTHON_SCRIPT"
else
    echo "FEHLER: Python 3 (python3) wurde nicht gefunden."
    echo "Bitte stellen Sie sicher, dass Python 3 installiert ist und im PATH verfügbar ist."
    exit 1
fi

echo "Startvorgang abgeschlossen."