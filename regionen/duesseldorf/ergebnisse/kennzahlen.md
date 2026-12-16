# AED-Netz Düsseldorf: Kennzahlen

Automatisch erzeugt von werkzeug/aed_netz.py. Werte und Quellen: einstellungen.csv.

## Teil 1: Fahrzeit des Rettungsdienstes und Reichweite der Helfenden

Bewohnte Zellen im Modell: 7.691, Einwohner: 612.383. Zellen ohne Isochrone mit Zeit aus der Matrix: 15.

| Größe | Mittel | Median | 10. Perzentil | 90. Perzentil |
|---|---|---|---|---|
| Eintreffzeit Rettungsdienst beim Patienten | 6,4 min | 6,4 min | 4,8 min | 8,8 min |
| Grenzentfernung Laie (hin und zurück) | 232 m | 232 m | 146 m | 362 m |
| Reichweite App-Helfer zu Fuß | 249 m | 248 m | 76 m | 508 m |
| Reichweite App-Helfer Rad | 576 m | 575 m | 175 m | 1.176 m |
| Reichweite App-Helfer Auto | 1.023 m | 1.021 m | 311 m | 2.087 m |

Anfahrt bis 6 min: 90,4 % der bewohnten Zellen, 95,9 % der Einwohner. Mit dem Bedarfsplan vergleichen, um den Sonderrechtsfaktor zu prüfen.

Anteil der Einwohner, bei denen ein AED in dieser Entfernung noch vor dem Rettungsdienst wäre:

| Entfernung | Laie (hin und zurück) | App zu Fuß | App Rad | App Auto |
|---|---|---|---|---|
| 50 m | 100 % | 91 % | 91 % | 91 % |
| 100 m | 100 % | 73 % | 91 % | 91 % |
| 150 m | 73 % | 73 % | 91 % | 91 % |
| 200 m | 51 % | 51 % | 73 % | 91 % |
| 300 m | 21 % | 33 % | 73 % | 91 % |
| 500 m | 1 % | 13 % | 51 % | 73 % |
| 1000 m | 0 % | 0 % | 13 % | 51 % |

### Je Stadtteil (Median über Einwohner)

| Stadtteil | Einwohner | Eintreffzeit RD | Grenzentfernung Laie | Reichweite zu Fuß | Reichweite Rad | Reichweite Auto | RD über Hilfsfrist |
|---|---|---|---|---|---|---|---|
| Angermund | 6.748 | 12,0 min | 535 m | 853 m | 1.977 m | 3.508 m | 100 % |
| Hubbelrath | 1.578 | 12,0 min | 535 m | 853 m | 1.977 m | 3.508 m | 93 % |
| Knittkuhl | 2.047 | 11,2 min | 491 m | 767 m | 1.776 m | 3.152 m | 100 % |
| Volmerswerth | 2.180 | 10,4 min | 448 m | 680 m | 1.576 m | 2.797 m | 59 % |
| Wittlaer | 7.832 | 10,4 min | 448 m | 680 m | 1.576 m | 2.797 m | 51 % |
| Lichtenbroich | 6.232 | 9,6 min | 405 m | 594 m | 1.376 m | 2.442 m | 41 % |
| Unterrath | 20.751 | 9,6 min | 405 m | 594 m | 1.376 m | 2.442 m | 4 % |
| Hamm | 4.461 | 8,8 min | 362 m | 508 m | 1.176 m | 2.087 m | 5 % |
| Heerdt | 11.744 | 8,8 min | 362 m | 508 m | 1.176 m | 2.087 m | 22 % |
| Himmelgeist | 2.028 | 8,8 min | 362 m | 508 m | 1.176 m | 2.087 m | 2 % |
| Lohausen | 4.054 | 8,8 min | 362 m | 508 m | 1.176 m | 2.087 m | 24 % |
| Urdenbach | 10.255 | 8,8 min | 362 m | 508 m | 1.176 m | 2.087 m | 20 % |
| Flehe | 2.900 | 8,0 min | 319 m | 421 m | 976 m | 1.732 m | 0 % |
| Hassels | 17.097 | 8,0 min | 319 m | 421 m | 976 m | 1.732 m | 0 % |
| Itter | 2.543 | 8,0 min | 319 m | 421 m | 976 m | 1.732 m | 0 % |
| Reisholz | 3.515 | 8,0 min | 319 m | 421 m | 976 m | 1.732 m | 0 % |
| Altstadt | 2.143 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Benrath | 16.857 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Eller | 29.730 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Grafenberg | 5.505 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Hafen | 315 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 5 % |
| Kaiserswerth | 7.690 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Ludenberg | 7.484 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 1 % |
| Lörick | 7.311 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Stockum | 5.673 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Unterbach | 7.756 | 7,2 min | 275 m | 335 m | 776 m | 1.376 m | 0 % |
| Carlstadt | 2.140 | 6,4 min | 232 m | 248 m | 575 m | 1.021 m | 0 % |
| Düsseltal | 26.960 | 6,4 min | 232 m | 248 m | 575 m | 1.021 m | 0 % |
| Hellerhof | 5.416 | 6,4 min | 232 m | 248 m | 575 m | 1.021 m | 0 % |
| Holthausen | 12.102 | 6,4 min | 232 m | 248 m | 575 m | 1.021 m | 1 % |
| Oberbilk | 28.416 | 6,4 min | 232 m | 248 m | 575 m | 1.021 m | 0 % |
| Stadtmitte | 13.873 | 6,4 min | 232 m | 248 m | 575 m | 1.021 m | 0 % |
| Bilk | 38.371 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Derendorf | 19.735 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Garath | 17.770 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Gerresheim | 28.137 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Golzheim | 11.864 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Kalkum | 1.910 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 1 % |
| Lierenfeld | 9.921 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Mörsenbroich | 17.009 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Oberkassel | 18.372 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Pempelfort | 31.526 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Rath | 19.558 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Wersten | 25.730 | 5,6 min | 189 m | 162 m | 375 m | 666 m | 0 % |
| Flingern Nord | 24.290 | 4,8 min | 146 m | 76 m | 175 m | 311 m | 0 % |
| Flingern Süd | 9.256 | 4,8 min | 146 m | 76 m | 175 m | 311 m | 0 % |
| Niederkassel | 5.611 | 4,8 min | 146 m | 76 m | 175 m | 311 m | 0 % |
| Unterbilk | 18.224 | 4,8 min | 146 m | 76 m | 175 m | 311 m | 0 % |
| Vennhausen | 10.091 | 4,8 min | 146 m | 76 m | 175 m | 311 m | 0 % |
| Friedrichstadt | 18.423 | 4,0 min | 103 m | 0 m | 0 m | 0 m | 0 % |

## Teil 2: AED vor dem Rettungsdienst?

Anteil der Einwohner, bei denen ein zugänglicher AED vor dem Rettungsdienst beim Patienten wäre. App-Helfer stehen am AED (obere Grenze). Laie: läuft sofort los, hin und zurück. Auto: ohne Sonderrechte, Start wie alle nach der Disposition. Einwohner im Modell: 612.383.

### Alle bekannten AEDs

| Helfer | rund um die Uhr | Werktag | Nacht 3 Uhr |
|---|---|---|---|
| Laie vor Ort | 9,4 % | 9,0 % | 2,3 % |
| App-Helfer zu Fuß | 10,4 % | 10,0 % | 2,7 % |
| App-Helfer Rad | 34,3 % | 32,9 % | 10,0 % |
| App-Helfer Auto | 54,9 % | 53,7 % | 16,0 % |

### Nur AEDs im App-Register

| Helfer | rund um die Uhr | Werktag | Nacht 3 Uhr |
|---|---|---|---|
| Laie vor Ort | 5,9 % | 5,5 % | 1,6 % |
| App-Helfer zu Fuß | 6,7 % | 6,3 % | 2,1 % |
| App-Helfer Rad | 24,6 % | 22,9 % | 7,4 % |
| App-Helfer Auto | 44,4 % | 41,8 % | 12,9 % |

### Fläche statt Einwohner

Alle 21.349 Zellen im Modell, davon 13.658 unbewohnt (Parks, Arbeitsorte, Innenstadt). Viele Stillstände passieren an öffentlichen Orten, wo niemand wohnt.

| Helfer | rund um die Uhr | Werktag | Nacht 3 Uhr |
|---|---|---|---|
| Laie vor Ort | 6,0 % | 5,6 % | 1,1 % |
| App-Helfer zu Fuß | 8,1 % | 7,7 % | 1,9 % |
| App-Helfer Rad | 31,8 % | 30,7 % | 9,2 % |
| App-Helfer Auto | 59,4 % | 58,6 % | 19,0 % |

Weg zum nächsten AED (Median über Einwohner): rund um die Uhr 625 m, Werktag 625 m, Nacht 2.000 m
Fahrzeit Auto zum nächsten AED (Median über Einwohner mit AED in 10 min): rund um die Uhr 105 s, Werktag 105 s, Nacht 270 s

## Regel für die Leitstelle

Helfer zum AED schicken, wenn: Luftlinie Helfer bis AED + Luftlinie AED bis Patient ≤ k × (Restzeit Rettungsdienst in min − Entnahme in min)

- zu Fuß: k = 60 × 1,80 ÷ 1,3 = 83 m je Minute
- Rad: k = 60 × 4,17 ÷ 1,3 = 192 m je Minute
- Auto: k = 60 × 7,40 ÷ 1,3 = 342 m je Minute

| Restzeit Rettungsdienst | max. Luftlinie zu Fuß | max. Luftlinie Rad | max. Luftlinie Auto |
|---|---|---|---|
| 1 min | 42 m | 96 m | 171 m |
| 2 min | 125 m | 289 m | 512 m |
| 3 min | 208 m | 481 m | 854 m |
| 4 min | 291 m | 674 m | 1.195 m |
| 5 min | 374 m | 866 m | 1.537 m |
| 6 min | 457 m | 1.059 m | 1.878 m |
| 8 min | 623 m | 1.443 m | 2.562 m |
| 10 min | 789 m | 1.828 m | 3.245 m |

Wie oft geht die Regel heute auf? Helfer steht h Meter Luftlinie vom AED entfernt (Weg = h × 1,3).

| Helfer | Abstand Helfer bis AED | Werktag | Nacht 3 Uhr | rund um die Uhr |
|---|---|---|---|---|
| zu Fuß | 0 m | 10,0 % | 2,7 % | 10,4 % |
| zu Fuß | 100 m | 4,1 % | 1,5 % | 4,2 % |
| zu Fuß | 200 m | 1,4 % | 0,8 % | 1,4 % |
| zu Fuß | 300 m | 0,5 % | 0,4 % | 0,5 % |
| Rad | 0 m | 32,9 % | 10,0 % | 34,3 % |
| Rad | 100 m | 22,1 % | 6,5 % | 23,4 % |
| Rad | 200 m | 16,3 % | 4,6 % | 17,6 % |
| Rad | 300 m | 10,8 % | 3,2 % | 11,6 % |
| Auto | 0 m | 53,7 % | 16,0 % | 54,9 % |
| Auto | 100 m | 49,0 % | 13,2 % | 50,2 % |
| Auto | 200 m | 41,6 % | 11,2 % | 43,0 % |
| Auto | 300 m | 34,9 % | 9,4 % | 36,3 % |

Anfahrt des Rettungsdienstes (Median über Einwohner): 2,8 min

## Teil 3: Neue AED-Säulen rund um die Uhr

Nachts, App-Helfer zu Fuß, nur rund um die Uhr zugängliche AEDs. Hilfsfrist im Modell: Anfahrt bis 6 min. Zeitgewinn = Anfahrt Rettungsdienst − (Entnahme + Weg ÷ Gehgeschwindigkeit).

### Ausgangslage nachts

| Gruppe | Einwohner | Anteil |
|---|---|---|
| Rettungsdienst in der Hilfsfrist | 587.111 | 95,9 % |
| davon AED trotzdem schneller | 13.883 | 2,3 % |
| Hilfsfrist überschritten | 25.272 | 4,1 % |
| davon AED schneller | 2.954 | 0,5 % |
| davon Lücke (kein AED schneller) | 22.318 | 3,6 % |
| AED schneller als Rettungsdienst | 16.837 | 2,7 % |

Zeitgewinn heute, wo der AED schneller ist: Median 1,3 min, Mittel 1,8 min.

### Variante A: größter Nutzen, alle Einwohner zählen

| Säule | Stadtteil | Auswahl: Einwohner neu (Prüttingkreis) | Einwohner neu (Isochrone) | Zeitgewinn Median | Zeitgewinn Mittel | davon außerhalb Hilfsfrist |
|---|---|---|---|---|---|---|
| 1 | Hassels | 6.410 | 5.899 | 1,5 min | 1,5 min | 0 |
| 2 | Unterrath | 6.062 | 3.880 | 2,3 min | 2,2 min | 570 |
| 3 | Urdenbach | 4.433 | 3.901 | 1,5 min | 1,8 min | 1.328 |
| 4 | Angermund | 4.241 | 3.821 | 2,1 min | 2,8 min | 3.821 |
| 5 | Wittlaer | 3.662 | 2.924 | 2,3 min | 2,4 min | 1.460 |
| 6 | Unterrath | 3.626 | 2.673 | 1,3 min | 1,7 min | 170 |
| 7 | Holthausen | 3.363 | 1.888 | 0,9 min | 1,2 min | 0 |
| 8 | Benrath | 3.253 | 3.374 | 1,6 min | 1,8 min | 0 |
| 9 | Unterrath | 3.236 | 3.548 | 2,3 min | 2,1 min | 0 |
| 10 | Oberbilk | 3.186 | 3.276 | 1,7 min | 1,5 min | 0 |

- Neu versorgt: 35.184 Einwohner (Schätzung mit Prüttingkreisen: 41.472)
- AED nachts schneller als Rettungsdienst: 2,7 % auf 8,5 %
- Lücke der Hilfsfrist: 22.318 auf 14.969 Einwohner
- Zeitgewinn der neu Versorgten: Median 1,6 min, Mittel 1,9 min; davon außerhalb der Hilfsfrist 7.349 Einwohner, Median 2,1 min

### Variante B: Lücken der Hilfsfrist, nur Einwohner mit Anfahrt über der Hilfsfrist

| Säule | Stadtteil | Auswahl: Einwohner neu (Prüttingkreis) | Einwohner neu (Isochrone) | Zeitgewinn Median | Zeitgewinn Mittel | davon außerhalb Hilfsfrist |
|---|---|---|---|---|---|---|
| 1 | Angermund | 4.241 | 3.703 | 2,9 min | 2,9 min | 3.703 |
| 2 | Heerdt | 2.512 | 2.849 | 3,1 min | 3,1 min | 2.485 |
| 3 | Angermund | 2.126 | 2.219 | 3,7 min | 3,5 min | 2.219 |
| 4 | Knittkuhl | 2.057 | 364 | 1,3 min | 1,4 min | 364 |
| 5 | Urdenbach | 2.043 | 2.429 | 0,5 min | 1,2 min | 1.546 |
| 6 | Wittlaer | 1.550 | 1.429 | 4,5 min | 4,3 min | 1.429 |
| 7 | Wittlaer | 1.533 | 2.425 | 2,3 min | 2,5 min | 1.466 |
| 8 | Volmerswerth | 1.280 | 1.750 | 4,0 min | 3,9 min | 1.280 |
| 9 | Lohausen | 896 | 849 | 2,9 min | 3,2 min | 712 |
| 10 | Unterrath | 867 | 2.949 | 2,3 min | 2,3 min | 867 |

- Neu versorgt: 20.966 Einwohner (Schätzung mit Prüttingkreisen: 27.542)
- AED nachts schneller als Rettungsdienst: 2,7 % auf 6,2 %
- Lücke der Hilfsfrist: 22.318 auf 6.247 Einwohner
- Zeitgewinn der neu Versorgten: Median 2,9 min, Mittel 2,8 min; davon außerhalb der Hilfsfrist 16.071 Einwohner, Median 3,0 min

## Teil 3 mit Auto: Neue AED-Säulen rund um die Uhr

Nachts, App-Helfer mit Auto, steht am AED, nur rund um die Uhr zugängliche AEDs. Hilfsfrist im Modell: Anfahrt bis 6 min. Auswahl mit Prüttingkreis, Radius = Reichweite Auto ÷ Umwegfaktor; Prüfung mit Zeit-Isochronen (driving-car). Zeitgewinn = Anfahrt Rettungsdienst − (Entnahme + Fahrzeit Säule bis Patient).

### Ausgangslage nachts

| Gruppe | Einwohner | Anteil |
|---|---|---|
| Rettungsdienst in der Hilfsfrist | 587.111 | 95,9 % |
| davon AED trotzdem schneller | 86.510 | 14,1 % |
| Hilfsfrist überschritten | 25.272 | 4,1 % |
| davon AED schneller | 11.448 | 1,9 % |
| davon Lücke (kein AED schneller) | 13.824 | 2,3 % |
| AED schneller als Rettungsdienst | 97.958 | 16,0 % |

Zeitgewinn heute, wo der AED schneller ist: Median 1,1 min, Mittel 1,5 min.

### Variante A mit Auto: größter Nutzen, alle Einwohner zählen

| Säule | Stadtteil | Auswahl: Einwohner neu (Prüttingkreis) | Einwohner neu (Isochrone) | Zeitgewinn Median | Zeitgewinn Mittel | davon außerhalb Hilfsfrist |
|---|---|---|---|---|---|---|
| 1 | Oberbilk | 20.385 | 17.907 | 0,8 min | 0,9 min | 0 |
| 2 | Benrath | 19.709 | 15.385 | 0,8 min | 1,0 min | 1.801 |
| 3 | Pempelfort | 19.650 | 11.576 | 0,8 min | 0,7 min | 0 |
| 4 | Hassels | 19.502 | 16.822 | 2,1 min | 1,8 min | 0 |
| 5 | Bilk | 16.672 | 12.574 | 0,6 min | 0,8 min | 432 |
| 6 | Derendorf | 16.159 | 7.515 | 0,4 min | 0,5 min | 0 |
| 7 | Flingern Nord | 15.493 | 12.038 | 0,6 min | 1,0 min | 0 |
| 8 | Gerresheim | 11.266 | 1.436 | 0,6 min | 0,8 min | 0 |
| 9 | Eller | 10.994 | 10.961 | 0,6 min | 0,6 min | 0 |
| 10 | Rath | 10.717 | 6.293 | 0,8 min | 0,8 min | 0 |

- Neu versorgt: 112.507 Einwohner (Schätzung mit Prüttingkreisen: 163.478)
- AED nachts schneller als Rettungsdienst: 16,0 % auf 34,4 %
- Lücke der Hilfsfrist: 13.824 auf 11.591 Einwohner
- Zeitgewinn der neu Versorgten: Median 0,8 min, Mittel 1,0 min; davon außerhalb der Hilfsfrist 2.233 Einwohner, Median 1,6 min

### Variante B mit Auto: Lücken der Hilfsfrist, nur Einwohner mit Anfahrt über der Hilfsfrist

| Säule | Stadtteil | Auswahl: Einwohner neu (Prüttingkreis) | Einwohner neu (Isochrone) | Zeitgewinn Median | Zeitgewinn Mittel | davon außerhalb Hilfsfrist |
|---|---|---|---|---|---|---|
| 1 | Angermund | 8.359 | 7.986 | 4,4 min | 4,0 min | 7.649 |
| 2 | Benrath | 2.155 | 8.391 | 1,4 min | 1,7 min | 2.070 |
| 3 | Hamm | 1.537 | 5.868 | 1,0 min | 1,1 min | 793 |
| 4 | Lohausen | 896 | 6.723 | 0,6 min | 0,8 min | 753 |
| 5 | Ludenberg | 427 | 2.963 | 2,2 min | 2,5 min | 367 |
| 6 | nan | 371 | 1.010 | 5,2 min | 6,0 min | 1.010 |
| 7 | Wersten | 50 | 278 | 0,5 min | 0,8 min | 0 |
| 8 | Unterbach | 12 | 7.376 | 1,1 min | 1,0 min | 8 |
| 9 | Garath | 9 | 12.707 | 0,6 min | 0,6 min | 27 |
| 10 | Rath | 8 | 4.869 | 0,8 min | 0,8 min | 11 |

- Neu versorgt: 58.171 Einwohner (Schätzung mit Prüttingkreisen: 71.560)
- AED nachts schneller als Rettungsdienst: 16,0 % auf 25,5 %
- Lücke der Hilfsfrist: 13.824 auf 1.136 Einwohner
- Zeitgewinn der neu Versorgten: Median 1,2 min, Mittel 1,6 min; davon außerhalb der Hilfsfrist 12.688 Einwohner, Median 4,2 min

## Risikokennziffer

App-Helfer zu Fuß, 100 m vom AED entfernt.

Risiko = Eintrittswahrscheinlichkeit (erwartete Stillstände mit schockbarem Rhythmus pro Jahr) × Sterbewahrscheinlichkeit.
Fahrzeiten per Quantilabgleich an die reale Verteilung (fahrzeiten_ist.csv) angepasst.

Reanimationen je 100.000 Einwohner und Jahr nach Alter: unter60: 21,2, 60: 105,2, 70: 163,5, 80: 283,1

- Einwohner: 612.383; erwartete Stillstände mit schockbarem Rhythmus: 80,6 pro Jahr
- erwartete Todesfälle (heutiges AED-Netz): 48,1 pro Jahr; mit Modellzeiten: 44,2
- Mittel: 7,9 Todesfälle je 100.000 Einwohner und Jahr
- vermiedene Todesfälle pro Jahr gegenüber „nur Rettungsdienst“: heutiges AED-Netz 0,29; zusätzlich Säulen A 0,38, Säulen B 0,30, Rettungsdienst-Ziel 2,10

EW-Klassen, Stillstände je 10.000 Einwohner und Jahr (Bundesmittel 1,44): 1 bis 1,23 · 2 bis 1,37 · 3 bis 1,52 · 4 bis 1,66 · 5 darüber
SH-Klassen, Minuten bis zur ersten Defibrillation (Hilfsfrist gerade eingehalten = 9,6 min): 1 bis 7,6 · 2 bis 9,6 · 3 bis 11,6 · 4 bis 13,6 · 5 darüber
Stufen: 1–4 gering · 5–8 mäßig · 9–12 mittel · 15–16 erhöht · 20–25 hoch

Einwohner, deren SH-Klasse durch die Maßnahme um mindestens eine Stufe sinkt: heutiges AED-Netz (gegenüber nur Rettungsdienst): 35.897; Säulen A: 41.339; Säulen B: 27.766; Rettungsdienst-Ziel 90 %: 260.105

| Stadtteil | Einwohner | EW je 10.000 | EW-Klasse | Zeit bis Defi | SH-Klasse | RKZ | Stufe | AED zuerst | ohne AED | Säulen A | Säulen B | RD-Ziel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Urdenbach | 10.255 | 1,64 | 4 | 11,7 min | 4 | 16 | erhöht | 2,0 % | 16 | 12 | 12 | 12 |
| Angermund | 6.748 | 1,51 | 3 | 16,2 min | 5 | 15 | erhöht | 0,0 % | 15 | 12 | 9 | 12 |
| Knittkuhl | 2.047 | 1,45 | 3 | 15,2 min | 5 | 15 | erhöht | 0,0 % | 15 | 15 | 15 | 12 |
| Hubbelrath | 1.578 | 1,52 | 3 | 13,3 min | 4 | 12 | mittel | 45,8 % | 15 | 12 | 12 | 9 |
| Volmerswerth | 2.180 | 1,48 | 3 | 13,2 min | 4 | 12 | mittel | 0,1 % | 12 | 12 | 6 | 9 |
| Itter | 2.543 | 1,54 | 4 | 10,9 min | 3 | 12 | mittel | 0,0 % | 12 | 12 | 12 | 8 |
| Unterbach | 7.756 | 1,57 | 4 | 9,6 min | 3 | 12 | mittel | 0,0 % | 12 | 12 | 12 | 8 |
| Lörick | 7.311 | 1,70 | 5 | 8,8 min | 2 | 10 | mittel | 13,0 % | 10 | 10 | 10 | 10 |
| Stockum | 5.673 | 1,67 | 5 | 9,0 min | 2 | 10 | mittel | 6,2 % | 10 | 10 | 10 | 10 |
| Kalkum | 1.910 | 1,68 | 5 | 7,6 min | 2 | 10 | mittel | 2,0 % | 10 | 10 | 10 | 5 |
| Unterrath | 20.751 | 1,44 | 3 | 11,5 min | 3 | 9 | mittel | 7,1 % | 12 | 9 | 9 | 9 |
| Grafenberg | 5.505 | 1,43 | 3 | 9,8 min | 3 | 9 | mittel | 7,4 % | 9 | 9 | 9 | 6 |
| Hassels | 17.097 | 1,37 | 3 | 9,8 min | 3 | 9 | mittel | 0,0 % | 9 | 6 | 9 | 6 |
| Hellerhof | 5.416 | 1,59 | 4 | 9,1 min | 2 | 8 | mäßig | 0,0 % | 8 | 8 | 8 | 8 |
| Kaiserswerth | 7.690 | 1,59 | 4 | 8,1 min | 2 | 8 | mäßig | 17,0 % | 8 | 8 | 8 | 4 |
| Wittlaer | 7.832 | 1,32 | 2 | 13,1 min | 4 | 8 | mäßig | 17,2 % | 8 | 8 | 6 | 6 |
| Ludenberg | 7.484 | 1,49 | 3 | 9,4 min | 2 | 6 | mäßig | 1,4 % | 6 | 6 | 6 | 6 |
| Gerresheim | 28.137 | 1,50 | 3 | 8,1 min | 2 | 6 | mäßig | 5,8 % | 6 | 6 | 6 | 3 |
| Eller | 29.730 | 1,40 | 3 | 9,0 min | 2 | 6 | mäßig | 20,9 % | 6 | 6 | 6 | 6 |
| Garath | 17.770 | 1,45 | 3 | 7,9 min | 2 | 6 | mäßig | 0,9 % | 6 | 6 | 6 | 3 |
| Benrath | 16.857 | 1,38 | 3 | 9,1 min | 2 | 6 | mäßig | 20,1 % | 6 | 6 | 6 | 6 |
| Flehe | 2.900 | 1,38 | 3 | 9,2 min | 2 | 6 | mäßig | 0,0 % | 6 | 6 | 6 | 6 |
| Lohausen | 4.054 | 1,29 | 2 | 10,9 min | 3 | 6 | mäßig | 0,0 % | 6 | 6 | 6 | 4 |
| Reisholz | 3.515 | 1,25 | 2 | 10,5 min | 3 | 6 | mäßig | 0,0 % | 6 | 6 | 6 | 4 |
| Heerdt | 11.744 | 1,25 | 2 | 10,4 min | 3 | 6 | mäßig | 32,4 % | 6 | 6 | 4 | 4 |
| Vennhausen | 10.091 | 1,54 | 4 | 7,0 min | 1 | 4 | gering | 0,0 % | 4 | 4 | 4 | 4 |
| Düsseltal | 26.960 | 1,30 | 2 | 8,2 min | 2 | 4 | gering | 11,0 % | 4 | 4 | 4 | 2 |
| Rath | 19.558 | 1,28 | 2 | 7,9 min | 2 | 4 | gering | 5,0 % | 4 | 4 | 4 | 2 |
| Holthausen | 12.102 | 1,25 | 2 | 8,6 min | 2 | 4 | gering | 27,5 % | 4 | 4 | 4 | 2 |
| Lichtenbroich | 6.232 | 1,25 | 2 | 8,5 min | 2 | 4 | gering | 96,1 % | 8 | 4 | 4 | 4 |
| Carlstadt | 2.140 | 1,48 | 3 | 7,3 min | 1 | 3 | gering | 46,1 % | 6 | 3 | 3 | 3 |
| Wersten | 25.730 | 1,37 | 3 | 7,3 min | 1 | 3 | gering | 1,5 % | 3 | 3 | 3 | 3 |
| Niederkassel | 5.611 | 1,43 | 3 | 6,4 min | 1 | 3 | gering | 2,3 % | 3 | 3 | 3 | 3 |
| Hamm | 4.461 | 1,16 | 1 | 11,5 min | 3 | 3 | gering | 0,0 % | 3 | 3 | 3 | 2 |
| Oberkassel | 18.372 | 1,42 | 3 | 6,0 min | 1 | 3 | gering | 0,2 % | 3 | 3 | 3 | 3 |
| Himmelgeist | 2.028 | 1,12 | 1 | 11,0 min | 3 | 3 | gering | 0,0 % | 3 | 3 | 3 | 2 |
| Golzheim | 11.864 | 1,36 | 2 | 7,5 min | 1 | 2 | gering | 14,6 % | 4 | 2 | 2 | 2 |
| Lierenfeld | 9.921 | 1,26 | 2 | 7,5 min | 1 | 2 | gering | 1,7 % | 2 | 2 | 2 | 2 |
| Mörsenbroich | 17.009 | 1,24 | 2 | 7,2 min | 1 | 2 | gering | 0,5 % | 2 | 2 | 2 | 2 |
| Derendorf | 19.735 | 1,24 | 2 | 6,9 min | 1 | 2 | gering | 3,8 % | 2 | 2 | 2 | 2 |
| Altstadt | 2.143 | 1,16 | 1 | 7,8 min | 2 | 2 | gering | 69,1 % | 2 | 2 | 2 | 1 |
| Oberbilk | 28.416 | 1,08 | 1 | 8,0 min | 2 | 2 | gering | 12,2 % | 2 | 2 | 2 | 1 |
| Hafen | 315 | 0,81 | 1 | 9,1 min | 2 | 2 | gering | 25,3 % | 2 | 2 | 2 | 2 |
| Bilk | 38.371 | 1,23 | 1 | 7,1 min | 1 | 1 | gering | 9,1 % | 1 | 1 | 1 | 1 |
| Flingern Nord | 24.290 | 1,16 | 1 | 7,2 min | 1 | 1 | gering | 1,6 % | 1 | 1 | 1 | 1 |
| Pempelfort | 31.526 | 1,16 | 1 | 6,6 min | 1 | 1 | gering | 2,9 % | 1 | 1 | 1 | 1 |
| Unterbilk | 18.224 | 1,17 | 1 | 6,2 min | 1 | 1 | gering | 16,7 % | 1 | 1 | 1 | 1 |
| Stadtmitte | 13.873 | 1,06 | 1 | 7,4 min | 1 | 1 | gering | 14,7 % | 1 | 1 | 1 | 1 |
| Flingern Süd | 9.256 | 1,11 | 1 | 6,3 min | 1 | 1 | gering | 0,0 % | 1 | 1 | 1 | 1 |
| Friedrichstadt | 18.423 | 1,02 | 1 | 5,2 min | 1 | 1 | gering | 0,3 % | 1 | 1 | 1 | 1 |

## Risikokennziffer mit Auto

App-Helfer mit Auto statt zu Fuß: fährt 100 m × Umweg zum AED und dann zum Patienten (Zeit-Isochronen). Säulen A und B: die Auto-Varianten aus Teil 3.

Risiko = Eintrittswahrscheinlichkeit (erwartete Stillstände mit schockbarem Rhythmus pro Jahr) × Sterbewahrscheinlichkeit.
Fahrzeiten per Quantilabgleich an die reale Verteilung (fahrzeiten_ist.csv) angepasst.

Reanimationen je 100.000 Einwohner und Jahr nach Alter: unter60: 21,2, 60: 105,2, 70: 163,5, 80: 283,1

- Einwohner: 612.383; erwartete Stillstände mit schockbarem Rhythmus: 80,6 pro Jahr
- erwartete Todesfälle (heutiges AED-Netz): 45,8 pro Jahr; mit Modellzeiten: 43,4
- Mittel: 7,5 Todesfälle je 100.000 Einwohner und Jahr
- vermiedene Todesfälle pro Jahr gegenüber „nur Rettungsdienst“: heutiges AED-Netz 2,61; zusätzlich Säulen A 0,91, Säulen B 0,68, Rettungsdienst-Ziel 1,07

EW-Klassen, Stillstände je 10.000 Einwohner und Jahr (Bundesmittel 1,44): 1 bis 1,23 · 2 bis 1,37 · 3 bis 1,52 · 4 bis 1,66 · 5 darüber
SH-Klassen, Minuten bis zur ersten Defibrillation (Hilfsfrist gerade eingehalten = 9,6 min): 1 bis 7,6 · 2 bis 9,6 · 3 bis 11,6 · 4 bis 13,6 · 5 darüber
Stufen: 1–4 gering · 5–8 mäßig · 9–12 mittel · 15–16 erhöht · 20–25 hoch

Einwohner, deren SH-Klasse durch die Maßnahme um mindestens eine Stufe sinkt: heutiges AED-Netz (gegenüber nur Rettungsdienst): 259.115; Säulen A: 80.739; Säulen B: 66.701; Rettungsdienst-Ziel 90 %: 99.272

| Stadtteil | Einwohner | EW je 10.000 | EW-Klasse | Zeit bis Defi | SH-Klasse | RKZ | Stufe | AED zuerst | ohne AED | Säulen A | Säulen B | RD-Ziel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Angermund | 6.748 | 1,51 | 3 | 14,1 min | 5 | 15 | erhöht | 56,6 % | 15 | 15 | 6 | 12 |
| Urdenbach | 10.255 | 1,64 | 4 | 10,1 min | 3 | 12 | mittel | 43,0 % | 16 | 8 | 8 | 8 |
| Unterbach | 7.756 | 1,57 | 4 | 9,6 min | 3 | 12 | mittel | 0,7 % | 12 | 12 | 4 | 8 |
| Stockum | 5.673 | 1,67 | 5 | 8,0 min | 2 | 10 | mittel | 36,9 % | 10 | 5 | 5 | 5 |
| Volmerswerth | 2.180 | 1,48 | 3 | 11,5 min | 3 | 9 | mittel | 52,8 % | 12 | 9 | 9 | 9 |
| Knittkuhl | 2.047 | 1,45 | 3 | 9,8 min | 3 | 9 | mittel | 100,0 % | 15 | 9 | 6 | 9 |
| Hellerhof | 5.416 | 1,59 | 4 | 8,9 min | 2 | 8 | mäßig | 39,0 % | 8 | 8 | 8 | 8 |
| Itter | 2.543 | 1,54 | 4 | 8,0 min | 2 | 8 | mäßig | 100,0 % | 12 | 8 | 8 | 8 |
| Ludenberg | 7.484 | 1,49 | 3 | 8,4 min | 2 | 6 | mäßig | 49,1 % | 6 | 6 | 3 | 6 |
| Hubbelrath | 1.578 | 1,52 | 3 | 8,0 min | 2 | 6 | mäßig | 98,1 % | 15 | 6 | 6 | 6 |
| Grafenberg | 5.505 | 1,43 | 3 | 8,6 min | 2 | 6 | mäßig | 39,0 % | 9 | 3 | 6 | 6 |
| Unterrath | 20.751 | 1,44 | 3 | 8,3 min | 2 | 6 | mäßig | 85,8 % | 12 | 6 | 6 | 6 |
| Hassels | 17.097 | 1,37 | 3 | 9,1 min | 2 | 6 | mäßig | 39,9 % | 9 | 3 | 6 | 6 |
| Wittlaer | 7.832 | 1,32 | 2 | 9,6 min | 3 | 6 | mäßig | 97,9 % | 8 | 6 | 4 | 4 |
| Flehe | 2.900 | 1,38 | 3 | 8,3 min | 2 | 6 | mäßig | 40,9 % | 6 | 3 | 6 | 3 |
| Lohausen | 4.054 | 1,29 | 2 | 10,2 min | 3 | 6 | mäßig | 63,4 % | 6 | 6 | 4 | 4 |
| Benrath | 16.857 | 1,38 | 3 | 8,1 min | 2 | 6 | mäßig | 43,0 % | 6 | 3 | 3 | 3 |
| Lörick | 7.311 | 1,70 | 5 | 6,6 min | 1 | 5 | mäßig | 100,0 % | 10 | 5 | 5 | 5 |
| Kalkum | 1.910 | 1,68 | 5 | 7,0 min | 1 | 5 | mäßig | 31,8 % | 10 | 5 | 5 | 5 |
| Kaiserswerth | 7.690 | 1,59 | 4 | 6,5 min | 1 | 4 | gering | 83,0 % | 8 | 4 | 4 | 4 |
| Vennhausen | 10.091 | 1,54 | 4 | 7,0 min | 1 | 4 | gering | 2,0 % | 4 | 4 | 4 | 4 |
| Reisholz | 3.515 | 1,25 | 2 | 9,2 min | 2 | 4 | gering | 85,9 % | 6 | 2 | 4 | 4 |
| Gerresheim | 28.137 | 1,50 | 3 | 7,4 min | 1 | 3 | gering | 35,1 % | 6 | 3 | 3 | 3 |
| Garath | 17.770 | 1,45 | 3 | 7,4 min | 1 | 3 | gering | 37,4 % | 6 | 3 | 3 | 3 |
| Carlstadt | 2.140 | 1,48 | 3 | 6,0 min | 1 | 3 | gering | 100,0 % | 6 | 3 | 3 | 3 |
| Eller | 29.730 | 1,40 | 3 | 7,0 min | 1 | 3 | gering | 82,9 % | 6 | 3 | 3 | 3 |
| Niederkassel | 5.611 | 1,43 | 3 | 5,9 min | 1 | 3 | gering | 41,7 % | 3 | 3 | 3 | 3 |
| Wersten | 25.730 | 1,37 | 3 | 6,5 min | 1 | 3 | gering | 67,8 % | 3 | 3 | 3 | 3 |
| Oberkassel | 18.372 | 1,42 | 3 | 5,6 min | 1 | 3 | gering | 59,7 % | 3 | 3 | 3 | 3 |
| Golzheim | 11.864 | 1,36 | 2 | 6,8 min | 1 | 2 | gering | 37,8 % | 4 | 2 | 2 | 2 |
| Düsseltal | 26.960 | 1,30 | 2 | 7,2 min | 1 | 2 | gering | 43,6 % | 4 | 2 | 2 | 2 |
| Rath | 19.558 | 1,28 | 2 | 7,2 min | 1 | 2 | gering | 43,8 % | 4 | 2 | 2 | 2 |
| Hamm | 4.461 | 1,16 | 1 | 9,4 min | 2 | 2 | gering | 97,1 % | 3 | 2 | 2 | 2 |
| Himmelgeist | 2.028 | 1,12 | 1 | 9,4 min | 2 | 2 | gering | 96,1 % | 3 | 2 | 2 | 2 |
| Lierenfeld | 9.921 | 1,26 | 2 | 6,5 min | 1 | 2 | gering | 59,4 % | 2 | 2 | 2 | 2 |
| Mörsenbroich | 17.009 | 1,24 | 2 | 6,8 min | 1 | 2 | gering | 26,6 % | 2 | 2 | 2 | 2 |
| Derendorf | 19.735 | 1,24 | 2 | 6,6 min | 1 | 2 | gering | 30,1 % | 2 | 2 | 2 | 2 |
| Heerdt | 11.744 | 1,25 | 2 | 6,3 min | 1 | 2 | gering | 100,0 % | 6 | 2 | 2 | 2 |
| Holthausen | 12.102 | 1,25 | 2 | 6,0 min | 1 | 2 | gering | 99,9 % | 4 | 2 | 2 | 2 |
| Lichtenbroich | 6.232 | 1,25 | 2 | 5,1 min | 1 | 2 | gering | 100,0 % | 8 | 2 | 2 | 2 |
| Bilk | 38.371 | 1,23 | 1 | 6,4 min | 1 | 1 | gering | 55,1 % | 1 | 1 | 1 | 1 |
| Flingern Nord | 24.290 | 1,16 | 1 | 6,6 min | 1 | 1 | gering | 43,2 % | 1 | 1 | 1 | 1 |
| Pempelfort | 31.526 | 1,16 | 1 | 6,1 min | 1 | 1 | gering | 45,2 % | 1 | 1 | 1 | 1 |
| Unterbilk | 18.224 | 1,17 | 1 | 5,3 min | 1 | 1 | gering | 71,4 % | 1 | 1 | 1 | 1 |
| Altstadt | 2.143 | 1,16 | 1 | 5,5 min | 1 | 1 | gering | 100,0 % | 2 | 1 | 1 | 1 |
| Oberbilk | 28.416 | 1,08 | 1 | 6,7 min | 1 | 1 | gering | 79,3 % | 2 | 1 | 1 | 1 |
| Flingern Süd | 9.256 | 1,11 | 1 | 5,9 min | 1 | 1 | gering | 41,0 % | 1 | 1 | 1 | 1 |
| Stadtmitte | 13.873 | 1,06 | 1 | 5,5 min | 1 | 1 | gering | 99,7 % | 1 | 1 | 1 | 1 |
| Friedrichstadt | 18.423 | 1,02 | 1 | 5,0 min | 1 | 1 | gering | 27,2 % | 1 | 1 | 1 | 1 |
| Hafen | 315 | 0,81 | 1 | 6,8 min | 1 | 1 | gering | 100,0 % | 2 | 1 | 1 | 1 |
