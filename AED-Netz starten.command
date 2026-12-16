#!/bin/bash
# Startet AED-Netz. Beim ersten Start wird einmalig eine eigene Python-Umgebung (.venv) mit allen Paketen angelegt.
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  if ! command -v python3 >/dev/null; then
    echo "Python 3 fehlt. Bitte von python.org installieren und dann noch einmal starten."; read -p "Enter schließt das Fenster."; exit 1
  fi
  echo "Erster Start: Python-Pakete werden eingerichtet (einmalig, etwa 1 bis 3 Minuten) …"
  if ! (python3 -m venv .venv && .venv/bin/python -m pip install -q --upgrade pip && .venv/bin/python -m pip install -q -r requirements.txt); then
    rm -rf .venv; echo "Einrichtung fehlgeschlagen (Internetverbindung?). Bitte noch einmal starten."; read -p "Enter schließt das Fenster."; exit 1
  fi
fi
.venv/bin/python werkzeug/start.py
read -p "Fertig. Enter schließt das Fenster."
