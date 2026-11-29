@echo off
rem Startet AED-Netz. Beim ersten Start wird einmalig eine eigene Python-Umgebung (.venv) mit allen Paketen angelegt.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Erster Start: Python-Pakete werden eingerichtet ^(einmalig, etwa 1 bis 3 Minuten^) ...
  python -m venv .venv || (echo Python 3 fehlt. Bitte von python.org installieren. & pause & exit /b 1)
  .venv\Scripts\python -m pip install -q --upgrade pip
  .venv\Scripts\python -m pip install -q -r requirements.txt || (rmdir /s /q .venv & echo Einrichtung fehlgeschlagen. Bitte noch einmal starten. & pause & exit /b 1)
)
.venv\Scripts\python werkzeug\start.py
pause
