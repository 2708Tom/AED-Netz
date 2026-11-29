# AED-Netz

Ist ein öffentlicher AED vor dem Rettungsdienst beim Patienten, und wo fehlen neue Säulen? Das Werkzeug rechnet das für jede 100-m-Zelle einer Stadt oder eines Kreises, zu Fuß, mit dem Rad und mit dem Auto. Beispiel: Düsseldorf.

*Entwurf. Die ausführliche Beschreibung (Idee, Beispiel, Grenzen, Quellen) folgt.*

## Was man braucht

- Python ab 3.10 und die Pakete aus `requirements.txt`: `pip install -r requirements.txt`
- die Zensus-Datei „Alter in 10er-Jahresgruppen“ im Ordner `daten_bund/` (siehe [LIESMICH](daten_bund/LIESMICH.md))
- einen kostenlosen Schlüssel von [openrouteservice](https://openrouteservice.org), als `ors_schluessel.txt` im Hauptordner (eine Zeile)
- die Standorte des Rettungsdienstes, meist aus dem Bedarfsplan

## So geht es

Doppelklick auf `AED-Netz starten.command` (Mac) oder `AED-Netz starten.bat` (Windows), oder `python werkzeug/start.py`. Das Programm fragt nacheinander:

1. **Ort:** Name der Stadt, der Gemeinde oder des Kreises. Die Grenze kommt aus OpenStreetMap.
2. **Hilfsfrist:** in Minuten, laut Bedarfsplan.
3. **AEDs:** eine eigene Liste als CSV, Excel oder GeoJSON, einfach ins Fenster ziehen. Die Spalten werden erkannt (zum Beispiel Breite/Länge, lat/lon, Rechtswert/Hochwert). Spalten `werktag` und `nacht` (ja/nein oder 1/0) werden übernommen, sonst wird die Zugänglichkeit aus OpenStreetMap geschätzt.
4. **Rettungswachen:** eine eigene Liste, gern mit Wachen knapp außerhalb.

Wer keine Liste hat, drückt Enter, dann kommen AEDs oder Wachen aus OpenStreetMap. Das geht, ist aber meist lückenhaft: In Erkrath kennt OpenStreetMap einen einzigen AED. Eigene Listen gehen deshalb vor.

Danach rechnet das Programm. Alles liegt im Ordner `regionen/<ort>`. Dort lassen sich alle Werte in `einstellungen.csv` mit Excel ändern (jede Zeile nennt ihre Quelle). Neu rechnen: Programm noch einmal starten und denselben Ort wählen, oder `python werkzeug/aed_netz.py regionen/<ort>`.

Optional im Ordner der Region: `stadtteile.geojson` (Auswertung je Stadtteil, sonst gilt der ganze Ort als ein Teil) und `fahrzeiten_ist.csv` (reale Anfahrtszeiten aus dem Bedarfsplan für die Kennziffer).

## Was herauskommt

Am Ende zeigt das Fenster die wichtigsten Zahlen. Im Ordner der Region liegt `AED-Netz <Ort>.qgz`: ein fertiges QGIS-Projekt mit allen Karten, nach Teilen gruppiert (Rettungsdienst, AED vor dem Rettungsdienst zu Fuß, mit Rad und Auto, neue Säulen, Risikokennziffer), mit Hintergrundkarte. Die Darstellung stammt aus `werkzeug/qgis_vorlage.qgs` und lässt sich mit `werkzeug/qgis_vorlage_bauen.py` ändern.

Im Ordner `ergebnisse/` der Region:

| Datei | Inhalt |
|---|---|
| `kennzahlen.md` | alle Kennzahlen: Teil 1 bis 3, Regel für die Leitstelle, Risikokennziffer |
| `zellen.gpkg` | jede 100-m-Zelle mit Fahrzeit, Reichweite, Weg zum AED, Spielraum, Kennziffer (für QGIS) |
| `aed.gpkg` | alle AEDs mit Zugänglichkeit und woher die Einschätzung stammt |
| `saeulen.gpkg` | vorgeschlagene neue Säulen, Variante A und B |
| `stadtteile.csv`, `.gpkg` | Kennziffer und Wirkung der Maßnahmen je Stadtteil |
| `wachen.gpkg`, `gebiet.gpkg` | Rettungswachen und Gebietsgrenze |

Abfragen an openrouteservice und OpenStreetMap werden im Ordner `zwischenstand/` gespeichert und beim nächsten Lauf wiederverwendet. Wer eine Einstellung ändert, rechnet in Sekunden neu. openrouteservice erlaubt 500 Abfragen am Tag; eine Großstadt braucht beim ersten Lauf etwa 110.
