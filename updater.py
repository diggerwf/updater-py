import os
import subprocess
import shutil
import sys
import requests # NEUE Bibliothek für HTTP-Downloads

# --- Konfiguration ---
REPO_URL = "https://github.com/diggerwf/updater-py.git"
BRANCH = "main"

# Der Pfad zum Repository
REPO_DIR = os.path.dirname(os.path.abspath(__file__))
UPDATE_SCRIPT_NAME = "update.sh"
UPDATE_SCRIPT = os.path.join(REPO_DIR, UPDATE_SCRIPT_NAME)
TEMP_UPDATE_SCRIPT = os.path.join(REPO_DIR, f"{UPDATE_SCRIPT_NAME}.temp")

# --- NEU: Liste von Dateien, die von einer externen URL heruntergeladen werden sollen ---
# Struktur: [(URL zum Download, Zieldateiname im REPO_DIR), ...]
EXTERNAL_DOWNLOADS = [
    # Beispiel: Wenn du eine Konfigurationsdatei von einer anderen Quelle holen möchtest:
    # ("https://example.com/latest/config.ini", "config.ini"),
    # ("https://meinserver.de/neue_assets.zip", "assets.zip"),
]

# --- Hilfsfunktionen (unverändert) ---

def run_command(command, check_error=True):
    """Führt einen Shell-Befehl aus und gibt die Ausgabe zurück."""
    try:
        result = subprocess.run(
            command,
            cwd=REPO_DIR,
            check=check_error,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        if check_error:
            print(f"Fehler beim Ausführen von '{' '.join(command)}':")
            print(f"Stdout: {e.stdout}")
            print(f"Stderr: {e.stderr}")
            sys.exit(1)
        return None
    except FileNotFoundError:
        print(f"Fehler: Befehl nicht gefunden. Ist Git installiert und im PATH?")
        sys.exit(1)

def get_current_hash():
    """Ruft den lokalen Commit-Hash ab."""
    return run_command(["git", "rev-parse", "HEAD"], check_error=False)

def get_remote_hash():
    """Ruft den Remote-Commit-Hash ab."""
    output = run_command(["git", "ls-remote", REPO_URL, BRANCH])
    if output:
        return output.split('\t')[0]
    return None

# --- NEUE Funktion: Download von externen URLs ---

def download_external_files():
    """Lädt Dateien von den in EXTERNAL_DOWNLOADS definierten URLs herunter."""
    if not EXTERNAL_DOWNLOADS:
        return

    print("\n--- Starte externen Dateidownload ---")

    for url, filename in EXTERNAL_DOWNLOADS:
        target_path = os.path.join(REPO_DIR, filename)
        print(f"Lade '{filename}' von {url} herunter...")

        try:
            # Sende eine GET-Anfrage
            response = requests.get(url, stream=True)
            response.raise_for_status() # Löst einen HTTPError für schlechte Antworten (4xx oder 5xx) aus

            # Schreibe den Inhalt in die Zieldatei
            with open(target_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"Download von '{filename}' abgeschlossen.")

        except requests.exceptions.RequestException as e:
            print(f"FEHLER beim Download von '{filename}': {e}")
            # Hier könntest du entscheiden, ob das Programm stoppen soll oder weiterläuft
            continue

# --- Hauptlogik (mit Integration des Downloads) ---

def main():
    """Die Hauptfunktion des Updaters."""
    print(f"Arbeitsverzeichnis: {REPO_DIR}")

    # 1. --- Git-Update-Logik (unverändert) ---
    if os.path.isdir(os.path.join(REPO_DIR, ".git")):
        print("Repository gefunden. Prüfe auf Updates...")
        run_command(["git", "reset", "--hard"])
        run_command(["git", "fetch", "origin"])

        local_hash = get_current_hash()
        remote_hash = get_remote_hash()

        if local_hash and remote_hash and local_hash != remote_hash:
            print("Update erkannt.")
            if os.path.exists(UPDATE_SCRIPT):
                shutil.copy(UPDATE_SCRIPT, TEMP_UPDATE_SCRIPT)

            print("Ziehe Änderungen vom Remote (git pull)...")
            run_command(["git", "pull", "origin", BRANCH])

            if os.path.exists(UPDATE_SCRIPT):
                print(f"Setze Ausführungsrechte für {UPDATE_SCRIPT_NAME}...")
                os.chmod(UPDATE_SCRIPT, os.stat(UPDATE_SCRIPT).st_mode | 0o100)
                
                print(f"Führe das neue Skript {UPDATE_SCRIPT_NAME} aus...")
                subprocess.run(["bash", UPDATE_SCRIPT], cwd=REPO_DIR) 

            if os.path.exists(TEMP_UPDATE_SCRIPT):
                os.remove(TEMP_UPDATE_SCRIPT)

            print("Git-Update erfolgreich abgeschlossen.")
        else:
            print("Das Repository ist bereits aktuell.")

    else:
        # Repository existiert nicht, klonen
        print("Repository nicht gefunden. Klone es...")
        run_command(["git", "clone", REPO_URL, REPO_DIR])
        print("Klonen abgeschlossen.")
    
    # 2. --- Externe Downloads (NEU) ---
    download_external_files()

    # 3. --- Abschluss ---
    if os.path.exists(UPDATE_SCRIPT):
        os.chmod(UPDATE_SCRIPT, os.stat(UPDATE_SCRIPT).st_mode | 0o100)

    print("Updater-Lauf abgeschlossen.")


if __name__ == "__main__":
    main()