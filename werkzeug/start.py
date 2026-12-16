"""Neue Region Schritt für Schritt anlegen und rechnen. Start: python werkzeug/start.py (oder Doppelklick auf „AED-Netz starten“).

Das Programm fragt nach Ort, Hilfsfrist, AED-Liste und Liste der Rettungswachen. Wer keine Liste hat, drückt Enter,
dann kommen die Daten aus OpenStreetMap. Alles landet im Ordner regionen/<ort>; dort lassen sich Werte später ändern.
"""
import csv, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grundlagen as G
from aed_netz import main

REGIONEN = G.WURZEL / "regionen"


def frage(text, vorgabe=""):
    antwort = input(text).strip()
    return antwort or vorgabe


def ja(text):
    return frage(text + " [J/n] ", "j").lower().startswith("j")


def pfad(text):
    """Pfad aus der Eingabe; hineingezogene Dateien kommen mit Anführungszeichen oder \\-Leerzeichen."""
    while True:
        p = frage(text).strip("'\"").replace("\\ ", " ")
        if not p or Path(p).expanduser().exists(): return Path(p).expanduser() if p else None
        print(f"  Datei nicht gefunden: {p}")


def ordnername(name):
    s = name.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def liste(text, art):
    """Liest eine eigene Liste ein und zeigt, was erkannt wurde. Ergebnis: DataFrame oder None (dann OpenStreetMap)."""
    while True:
        datei = pfad(f"  Datei mit {text} (CSV, Excel oder GeoJSON, gern in dieses Fenster ziehen). Enter = aus OpenStreetMap: ")
        if datei is None: return None
        try:
            d = G.lies_punkte(datei, frage=input)
        except Exception as e:
            print(f"  Die Datei ließ sich nicht lesen ({e}). Bitte eine andere Datei wählen."); continue
        zusatz = [c for c in ("werktag", "nacht", "oeffentlich", "in_app") if c in d]
        print(f"  {len(d)} {art} gelesen. Beispiel: {d.name.iloc[0]} ({d.lon.iloc[0]:.5f}, {d.lat.iloc[0]:.5f})"
              + (f". Angaben zur Zugänglichkeit: {', '.join(zusatz)}" if zusatz else ""))
        if ja("  Passt das?"): return d


def main_start():
    print("\nAED-Netz: Ist ein öffentlicher AED vor dem Rettungsdienst beim Patienten?\n")

    print("Schritt 1 von 4: Ort")
    while True:
        eingabe = frage("  Name der Stadt, der Gemeinde oder des Kreises (oder Gemeindeschlüssel): ")
        if eingabe.isdigit(): name, ags = frage("  Name für die Berichte: ", eingabe), eingabe; break
        print("  Suche in OpenStreetMap …")
        t = G.suche_gebiet(eingabe)
        if not t: print("  Nichts gefunden. Bitte anders schreiben, zum Beispiel „Kreis Mettmann“, oder den Gemeindeschlüssel eingeben."); continue
        for i, (n, a, ebene) in enumerate(t, 1): print(f"   {i} = {n}, {ebene}, Gemeindeschlüssel {a}")
        wahl = frage("  Welche Nummer? Enter = 1: ", "1")
        if wahl.isdigit() and 1 <= int(wahl) <= len(t): name, ags = t[int(wahl) - 1][:2]; break
    ordner = REGIONEN / ordnername(name)

    if (ordner / "einstellungen.csv").exists() and ja(f"  Für {name} gibt es schon Daten in {ordner.name}/. Damit neu rechnen?"):
        return main(ordner)
    ordner.mkdir(parents=True, exist_ok=True)

    print("\nSchritt 2 von 4: Hilfsfrist")
    hf = G.zahl(frage("  Hilfsfrist vom Notruf bis zum Eintreffen in Minuten (steht im Bedarfsplan). Enter = 8: ", "8"))

    print("\nSchritt 3 von 4: AEDs")
    a = liste("AEDs", "AEDs")
    print("\nSchritt 4 von 4: Rettungswachen")
    w = liste("Rettungswachen (auch Notarztstandorte, gern auch knapp außerhalb)", "Standorte")

    # Dateien der Region schreiben
    for datei, d in [("aed.csv", a), ("wachen.csv", w)]:
        if d is not None: d.to_csv(ordner / datei, sep=";", index=False, decimal=",", encoding="utf-8-sig")
        elif (ordner / datei).exists(): (ordner / datei).unlink()
    if (ordner / "gebiet.geojson").exists() and G.einstellungen(ordner).get("gemeindeschluessel") != ags:
        (ordner / "gebiet.geojson").unlink()                                   # anderer Ort im selben Ordner
    zeilen = list(csv.reader(open(REGIONEN / "vorlage" / "einstellungen.csv", encoding="utf-8-sig"), delimiter=";"))
    dispo = next(float(r[2].replace(",", ".")) for r in zeilen if r[1] == "dispo")
    for r in zeilen:
        if r[1] == "name": r[2] = name
        if r[1] == "gemeindeschluessel": r[2] = ags
        if r[1] == "hilfsfrist_anfahrt": r[2] = f"{hf - dispo:g}".replace(".", ","); r[5] = "Hilfsfrist laut Eingabe minus dispo"
    with open(ordner / "einstellungen.csv", "w", encoding="utf-8-sig", newline="") as f: csv.writer(f, delimiter=";").writerows(zeilen)

    # Voraussetzungen
    while True:
        try: G.zensus_datei(); break
        except FileNotFoundError as e:
            if ja("\nDie Einwohnerdaten des Zensus 2022 fehlen noch (einmalig, 37 MB). Jetzt herunterladen?"):
                try: G.zensus_laden(); continue
                except Exception as f: print(f"  Herunterladen ging nicht ({f}).")
            print(f"\n{e}"); frage("  Wenn die Datei liegt, Enter drücken. ")
    if not G.ORS().key:
        k = frage("\nSchlüssel für openrouteservice (kostenlos unter account.heigit.org, dort „API Keys“): ")
        (G.WURZEL / "ors_schluessel.txt").write_text(k + "\n")
    print(f"\nAlles da. Die Werte stehen in {ordner.relative_to(G.WURZEL)}/einstellungen.csv und lassen sich dort ändern.\n")
    main(ordner)


if __name__ == "__main__":
    try:
        main_start()
    except KeyboardInterrupt:
        print("\nAbgebrochen.")
    except RuntimeError as e:
        print(f"\n{e}")
