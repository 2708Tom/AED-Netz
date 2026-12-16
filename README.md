<img src=".github/bilder/link-vorschau.png" alt="Erreichbarkeit öffentlicher AEDs" width="100%">

**Ist bei einem Kreislaufstillstand ein öffentlicher AED vor dem Rettungsdienst beim Patienten? Das Werkzeug rechnet das für jede 100-m-Zelle einer Stadt oder eines Kreises aus und zeigt, wo neue AED-Säulen am meisten bringen.**

Man gibt eine Liste der AEDs und eine Liste der Rettungswachen ein, den Rest erledigt das Programm: Einwohner aus dem Zensus, Wege und Fahrzeiten aus OpenStreetMap, am Ende ein fertiges QGIS-Projekt mit allen Karten. Wer keine Listen hat, nimmt die Daten aus OpenStreetMap.

![Ist ein AED vor dem Rettungsdienst beim Patienten? Düsseldorf zu Fuß, mit Rad und Auto, werktags und nachts](abbildungen/karte_helfer.png)

## Die Idee

Bei einem Kreislaufstillstand zählt jede Minute bis zum ersten Schock. App-Helfende, etwa über die Region der Lebensretter, werden zusammen mit dem Rettungsdienst alarmiert. Holt ein Helfender vorher einen AED, lohnt sich der Umweg nur, wenn er trotzdem vor dem Rettungsdienst beim Patienten ist.

![Wer ist zuerst beim Patienten? Zeitverlauf für Rettungsdienst, App-Helfende und Laien](abbildungen/zeitverlauf.png)

Alarmierung und Zugang zum Patienten sind für alle gleich und heben sich auf. Übrig bleibt eine einfache Rechnung:

> **Reichweite = (Anfahrt des Rettungsdienstes − 30 s für die Entnahme) × Tempo**
>
> **Spielraum = Reichweite − Weg vom AED zum Patienten**

Ab einem Spielraum von 0 ist der AED vor dem Rettungsdienst da. Das Werkzeug rechnet das für jede bewohnte 100-m-Zelle, zu Fuß, mit dem Rad und mit dem Auto, werktags und nachts.

### Warum nicht einfach Kreise um die AEDs?

- **Ein Radius sagt nichts über die Zeit.** Ob 300 m reichen, hängt davon ab, wie lange der Rettungsdienst braucht. In der Innenstadt ist er oft nach drei Minuten Fahrt da, am Stadtrand erst nach acht.
- **Luftlinie ist nicht der Weg.** Gleise, Flüsse und Autobahnen machen Umwege. Gerechnet wird auf dem Wegenetz.
- **Viele AEDs sind nachts zu.** Ein AED in einer Schule hilft um 3 Uhr nicht. Das Werkzeug unterscheidet werktags und nachts.

## Was herauskommt

| | Frage | Ergebnis |
|---|---|---|
| **Teil 1: Rettungsdienst** | Wie lange braucht der Rettungsdienst, wie weit kommt ein Helfender bis dahin? | Eintreffzeit und Reichweite je Zelle |
| **Regel für die Leitstelle** | Wann lohnt es sich, einen Helfer zum AED zu schicken? | Faustregel in Metern je Minute Restzeit |
| **Teil 2: AED heute** | Wo ist ein zugänglicher AED vor dem Rettungsdienst da? | Anteil der Einwohner zu Fuß, mit Rad und Auto, werktags und nachts |
| **Teil 3: neue Säulen** | Wo bringen neue, rund um die Uhr zugängliche Säulen am meisten? | 10 Standorte in zwei Varianten, mit Zeitgewinn; für Helfende zu Fuß geplant, mit Auto nur als Obergrenze mitgerechnet |
| **Risikokennziffer** | Wo ist das Risiko am höchsten, nach einem Stillstand zu versterben? | RKZ = EW × SH je Stadtteil, fünf Stufen, mit Helfenden zu Fuß und mit Auto |

Alles landet in einem QGIS-Projekt, nach diesen Teilen gruppiert und fertig eingefärbt, dazu eine Datei mit allen Zahlen.

## Was man braucht

1. **Python 3.** Auf dem Mac ist es schon da. Unter Windows von [python.org](https://www.python.org/downloads/) installieren und dabei „Add Python to PATH“ anhaken.
2. **Einen kostenlosen Schlüssel für openrouteservice.** Konto auf [account.heigit.org](https://account.heigit.org/) anlegen, unter „API Keys“ einen Schlüssel erzeugen und kopieren. Das Programm fragt beim ersten Start danach.
3. **[QGIS](https://qgis.org)**, um die Karten anzusehen.
4. **Empfohlen:** eine Liste der AEDs und eine Liste der Rettungswachen. Ohne Listen kommen beide aus OpenStreetMap, das ist aber meist lückenhaft.

Die Einwohnerdaten des Zensus lädt das Programm beim ersten Start selbst herunter.

## So geht es

### Schritt 1: Herunterladen

Oben auf dieser Seite auf den grünen Knopf **Code** und dann **Download ZIP** klicken, die Datei entpacken.

### Schritt 2: Starten

- **Mac:** Doppelklick auf `AED-Netz starten.command`. Beim allerersten Mal blockt macOS die Datei aus dem Internet: Rechtsklick, **Öffnen**, noch einmal **Öffnen**. Bietet macOS das nicht an: **Systemeinstellungen**, **Datenschutz & Sicherheit**, ganz unten **Dennoch öffnen**.
- **Windows:** Doppelklick auf `AED-Netz starten.bat`.

Beim ersten Start richtet sich das Programm selbst ein. Das dauert ein bis drei Minuten.

### Schritt 3: Vier Fragen beantworten

```text
Schritt 1 von 4: Ort
  Name der Stadt, der Gemeinde oder des Kreises (oder Gemeindeschlüssel): krefeld
   1 = Krefeld, Kreis/kreisfreie Stadt, Gemeindeschlüssel 05114000
  Welche Nummer? Enter = 1:

Schritt 2 von 4: Hilfsfrist
  Hilfsfrist vom Notruf bis zum Eintreffen in Minuten (steht im Bedarfsplan). Enter = 8:

Schritt 3 von 4: AEDs
  Datei mit AEDs (CSV, Excel oder GeoJSON, gern in dieses Fenster ziehen). Enter = aus OpenStreetMap:

Schritt 4 von 4: Rettungswachen
  Datei mit Rettungswachen (...). Enter = aus OpenStreetMap:
```

**Ort:** Groß- und Kleinschreibung sind egal. Für einen Kreis „Kreis …“ eingeben, zum Beispiel „Kreis Mettmann“ oder „Rhein-Kreis Neuss“.

**Listen:** Die Datei einfach ins Fenster ziehen. Sie kann so aussehen, wie sie gerade vorliegt:

| | erkannt wird zum Beispiel |
|---|---|
| Dateiformat | CSV (Semikolon oder Komma), Excel, GeoJSON, GeoPackage |
| Koordinaten | lat / lon, Breite / Länge, Breitengrad / Längengrad, Rechtswert / Hochwert (UTM) |
| Name | Name, Bezeichnung, Standort, Einrichtung |
| Zugänglichkeit (nur AEDs) | Spalten `werktag` und `nacht` mit ja / nein oder 1 / 0 |

Fehlt die Zugänglichkeit, schätzt das Programm sie aus OpenStreetMap: Öffnungszeiten, Art der Einrichtung, Gebäude. Bei den Wachen gern auch die Standorte knapp hinter der Grenze aufnehmen, sie fahren den Rand mit an.

### Schritt 4: Warten

Eine Großstadt braucht beim ersten Lauf drei bis fünf Minuten. Die Fahrzeiten und Wege kommen von openrouteservice, das 500 Abfragen am Tag erlaubt. Eine Großstadt braucht etwa 110. Alles Abgefragte wird gespeichert, jeder weitere Lauf dauert nur Sekunden. Für Düsseldorf liegen die Abfragen der Projektarbeit im Ordner `zwischenstand` bei. Damit rechnet das Beispiel ohne Schlüssel in wenigen Sekunden genau die Zahlen der Arbeit nach.

### Schritt 5: Ergebnis ansehen

Am Ende stehen die wichtigsten Zahlen im Fenster, hier für Düsseldorf:

```text
Ergebnis für Düsseldorf

  Einwohner: 612.383
  Rettungswachen: 16
  AEDs: 214, davon öffentlich 209, werktags zugänglich 196, nachts 22, unklar 8
  Rettungsdienst: Eintreffzeit im Median 6,4 min, Anfahrt in der Hilfsfrist für 95,9 % der Einwohner

  AED vor dem Rettungsdienst beim Patienten (Anteil der Einwohner, Helfer steht am AED):
                 Werktag     Nacht
    zu Fuß        10,0 %     2,7 %
    Rad           32,9 %    10,0 %
    Auto          53,7 %    16,0 %

  10 neue Säulen, nachts zu Fuß: Variante A 2,7 % auf 8,5 % der Einwohner, Variante B Lücke der Hilfsfrist 22.318 auf 6.247 Einwohner
  10 neue Säulen, nachts mit Auto: Variante A 16,0 % auf 34,4 % der Einwohner, Variante B Lücke der Hilfsfrist 13.824 auf 1.136 Einwohner
  Kennziffer erhöht oder hoch: Urdenbach, Angermund, Knittkuhl
  Kennziffer mit Auto erhöht oder hoch: Angermund

  Öffnen: regionen/duesseldorf/AED-Netz Düsseldorf.qgz (QGIS)
  Alle Zahlen: regionen/duesseldorf/ergebnisse/kennzahlen.md
```

Im Ordner `regionen/<ort>` liegt das QGIS-Projekt **`AED-Netz <Ort>.qgz`**. Doppelklick, und alle Karten sind da:

| Gruppe im Projekt | Karten |
|---|---|
| Grundlagen | Gebiet, Rettungswachen, AEDs nach Zugänglichkeit (grün rund um die Uhr, orange nur tagsüber), Stadtteile |
| Teil 1: Rettungsdienst | Eintreffzeit je Zelle |
| Teil 2: AED vor dem Rettungsdienst? | Spielraum zu Fuß, mit Rad und Auto, werktags und nachts, Laie vor Ort |
| Teil 3: Neue Säulen | Standorte Variante A und B, Zeitgewinn |
| Teil 3: Neue Säulen mit Auto | dasselbe als Obergrenze für Helfende mit Auto |
| Risikokennziffer | Stufe je Stadtteil, Zeit bis zur Defibrillation je Zelle |
| Risikokennziffer mit Auto | dasselbe mit Helfenden mit Auto |

Alle Zahlen mit Tabellen je Stadtteil stehen in `ergebnisse/kennzahlen.md`.

### Werte anpassen

Alle Annahmen stehen in `regionen/<ort>/einstellungen.csv`, eine Zeile je Wert mit Quelle. Die Datei lässt sich in Excel öffnen und ändern. Die wichtigsten:

| Wert | Düsseldorf | Bedeutung |
|---|---|---|
| `sonderrechtsfaktor` | 1,25 | Fahrzeit mit Sonderrechten = Navigationszeit ÷ Faktor. Am eigenen Bedarfsplan prüfen. |
| `dispo` | 2,0 min | Notruf bis Ausrücken, für alle gleich |
| `zugang` | 1,6 min | vom Fahrzeug zum Patienten |
| `entnahme` | 30 s | AED aus dem Kasten nehmen |
| `v_fuss`, `v_rad`, `v_auto` | 1,8 m/s, 15 km/h, 7,4 m/s | Tempo der Helfenden; das Auto fährt ohne Sonderrechte und startet wie alle nach `dispo`. Vom AED zum Patienten zählt beim Auto die Fahrzeit aus dem Wegenetz |
| `saeulen` | 10 | neue Säulen je Variante |

Danach das Programm noch einmal starten, denselben Ort wählen und „Damit neu rechnen?“ mit Enter bestätigen. Wer neue Listen eingeben will, antwortet dort mit **n**.

Zwei Dateien machen das Ergebnis genauer, wenn man sie in den Ordner der Region legt:

- `stadtteile.geojson`: eigene Stadtteilgrenzen. Ohne sie nimmt das Programm die Stadtteile aus OpenStreetMap, bei einem Kreis die Gemeinden.
- `fahrzeiten_ist.csv`: die reale Verteilung der Anfahrtszeiten aus dem Bedarfsplan (Spalten `sekunden` und `anteil`). Ohne sie rechnet die Risikokennziffer mit den Modellzeiten, die eher zu kurz sind.

## Beispiel: Düsseldorf

612.383 Einwohner, 16 Rettungswachen, 209 öffentliche AEDs aus DEFI-Map, OpenStreetMap und Open Data der Stadt, davon 196 werktags und 22 nachts zugänglich. Das Flughafengelände mit seinen AEDs und seiner Rettungswache ist nicht enthalten.

- **Heute** ist ein AED nachts nur für 2,7 % der Einwohner zu Fuß vor dem Rettungsdienst da, selbst wenn der Helfer direkt am AED steht. Mit dem Rad sind es 10,0 %, mit dem Auto 16,0 %.
- **Zehn neue Säulen** heben den Anteil nachts von 2,7 % auf 8,5 % (Variante A). Gezielt in die Lücken der Hilfsfrist gestellt (Variante B), schrumpft die Versorgungslücke von 22.318 auf 6.247 Einwohner, mit 2,8 min Zeitgewinn im Mittel.
- **Mit Auto** (nur Obergrenze, die Säulen sind für Helfende zu Fuß geplant) kämen nachts 16,0 % auf 34,4 % (Variante A); die Versorgungslücke schrumpft von 13.824 auf 1.136 Einwohner (Variante B).
- **Erhöhtes Risiko** haben Urdenbach, Angermund und Knittkuhl, alle am Stadtrand, wo der Rettungsdienst lange braucht. Mit Helfenden im Auto bleibt nur Angermund in der Stufe „erhöht“. Für die Stadt insgesamt ist die Kennziffer gering.

![Zehn neue AED-Säulen: Variante A und B mit Zeitgewinn](abbildungen/karte_saeulen.png)

<img src="abbildungen/karte_kennziffer.png" alt="Risikokennziffer je Stadtteil in Düsseldorf" width="60%">

## Grenzen

- **Annahmen wirken unterschiedlich stark:** In der Hausarbeit wurden Gehtempo, Entnahmezeit, Vorlauf und Abstand der Helfenden einzeln verändert. Am stärksten wirkt der Vorlauf bis zum Loslaufen: Mit 120 s mehr sinkt der Anteil nachts zu Fuß von 2,7 % auf 1,1 %. Die Säulenstandorte waren dabei fest.
- **Bestwert:** Der App-Helfer steht direkt am AED. Wie weit Helfende wirklich entfernt sind, ob überhaupt jemand verfügbar ist und wie lange sie bis zum Loslaufen brauchen, ist nicht modelliert. Die Regel für die Leitstelle zeigt, was 100 bis 300 m Abstand kosten.
- **Rettungsdienst im Modell:** Die Fahrzeuge starten an der Wache und sind immer frei. Die Modellzeiten sind daher eher zu kurz. Die Risikokennziffer gleicht sie an die reale Verteilung an, wenn `fahrzeiten_ist.csv` vorliegt.
- **Nur Wohnbevölkerung:** Pendler, Arbeitsplätze und Innenstadtbesucher fehlen. Die Kennzahlen enthalten deshalb auch eine Auswertung nach Fläche.
- **Zugänglichkeit geschätzt:** In Düsseldorf an 27 AEDs geprüft: werktags 89 %, nachts 96 % richtig. Die Regeln wurden an derselben Stichprobe angepasst, die Werte sind daher eher zu günstig.
- **OpenStreetMap ist lückenhaft:** Ohne eigene Listen fehlen oft AEDs und Wachen. In Krefeld kennt OpenStreetMap 22 AEDs.
- **Gerundete Wege:** Wege und Fahrzeiten kommen aus Isochronen in Stufen (50 bis 2.500 m, Auto 30 s bis 10 min), gerechnet wird mit der Mitte der Stufe.
- Proof of Concept einer Hochschularbeit, kein amtliches Produkt.

## Herkunft

Entstanden in der Projektarbeit „Wen schützt das öffentliche AED-Netz Düsseldorfs?“ im Bachelorstudiengang Rettungsingenieurwesen, Institut für Rettungsingenieurwesen und Gefahrenabwehr, Technische Hochschule Köln, 2026. Betreuung: Moritz Schneider (DLR), Modulverantwortung: Prof. Mudimu.

## Daten und Quellen

- Einwohner: Zensus 2022, Gitterzellen, © Statistische Ämter des Bundes und der Länder, [Datenlizenz Deutschland – Namensnennung 2.0](https://www.govdata.de/dl-de/by-2-0)
- Wege, Gebäude, Grenzen, AEDs und Wachen: © [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright), ODbL; Fahrzeiten und Isochronen: [openrouteservice](https://openrouteservice.org), HeiGIT
- AEDs Düsseldorf: DEFI-Map (Region der Lebensretter), Open Data Düsseldorf (Herzsicher-Säulen, AEDs der Stadtverwaltung), eigene Prüfung in der App
- Rettungswachen, Hilfsfrist und reale Anfahrtszeiten Düsseldorf: Rettungsdienstbedarfsplan der Stadt Düsseldorf 2025
- Reanimationen nach Alter, Anteil schockbarer Rhythmus, Laienreanimation: [Deutsches Reanimationsregister](https://www.reanimationsregister.de), Jahresbericht 2024
- Überleben je Minute: Larsen et al. 1993, Valenzuela et al. 1997, nach Telec et al. 2018
- Zugang zum Patienten: Morrison et al. 2005; Gehgeschwindigkeit: Jonsson et al. 2020; Radfahren: Schuhmacher et al. 2025; Umwegfaktor: Prütting 2016
- Standortwahl in Runden: Ganter et al. 2025; Smart Alerting und Ankunft vor dem Rettungsdienst: Ganter et al. 2026, [doi:10.1161/JAHA.126.051900](https://doi.org/10.1161/JAHA.126.051900)

## Für Fortgeschrittene

Das Programm lässt sich auch ohne Fragen starten, etwa um nach einer Änderung neu zu rechnen:

```bash
python werkzeug/aed_netz.py regionen/duesseldorf
```

| Ordner | Inhalt |
|---|---|
| `werkzeug/` | Python-Skripte, ein Modul je Teil; `qgis_vorlage.qgs` ist die Vorlage für das QGIS-Projekt, `qgis_vorlage_bauen.py` erzeugt sie neu |
| `regionen/<ort>/` | Eingaben, `zwischenstand/` mit allen Abfragen, `ergebnisse/` |
| `regionen/vorlage/` | leere Vorlage für eine neue Region |
| `daten_bund/` | Zensus-Datei |

## Lizenz

Eigene Inhalte dieses Repositorys (Code, Texte, Bilder und Karten): © 2026 Tom Thum, veröffentlicht unter [Creative Commons Namensnennung 4.0 International (CC BY 4.0)](LICENSE). Weiterverwenden, verändern und weitergeben ist erlaubt, auch kommerziell, mit Nennung des Urhebers, einem Link zur Lizenz und dem Hinweis, ob etwas verändert wurde.

Die Daten gehören ihren Quellen und stehen unter deren eigenen Lizenzen (siehe [Daten und Quellen](#daten-und-quellen)).
