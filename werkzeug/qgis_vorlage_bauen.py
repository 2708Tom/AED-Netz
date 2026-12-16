"""Baut werkzeug/qgis_vorlage.qgs aus den Ergebnissen einer gerechneten Region (nur nötig, wenn sich die Darstellung ändern soll).

Läuft mit dem Python, das QGIS mitbringt (auf dem Mac in /Applications/QGIS.app). QGIS_PREFIX_PATH zeigt auf den
Programmordner von QGIS (Vorgabe: /Applications/QGIS.app/Contents/MacOS). Aufruf:
  python werkzeug/qgis_vorlage_bauen.py regionen/duesseldorf
"""
import os, sys
from pathlib import Path
from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsRasterLayer, QgsCoordinateReferenceSystem, QgsSymbol,
                       QgsRendererRange, QgsGraduatedSymbolRenderer, QgsCategorizedSymbolRenderer, QgsRendererCategory,
                       QgsSingleSymbolRenderer, QgsFillSymbol, QgsMarkerSymbol, QgsPalLayerSettings, QgsVectorLayerSimpleLabeling,
                       QgsTextFormat, QgsTextBufferSettings, QgsSimpleMarkerSymbolLayerBase)
from qgis.PyQt.QtGui import QColor, QFont

ordner = Path(sys.argv[1]).resolve()
QgsApplication.setPrefixPath(os.environ.get("QGIS_PREFIX_PATH", "/Applications/QGIS.app/Contents/MacOS"), True)
if "QGIS_PLUGINPATH" not in os.environ and Path("/Applications/QGIS.app/Contents/PlugIns/qgis").exists():
    QgsApplication.setPluginPath("/Applications/QGIS.app/Contents/PlugIns/qgis")        # Mac: sonst fehlt der Treiber für den Hintergrund
app = QgsApplication([], False); app.initQgis()
P = QgsProject.instance(); P.setFileName(str(ordner / "vorlage_tmp.qgs")); P.setTitle("AED-Netz __ORT__")
P.setCrs(QgsCoordinateReferenceSystem("EPSG:3035")); P.writeEntryBool("Paths", "/Absolute", False)
wurzel = P.layerTreeRoot()


def ebene(datei, name, filter_=""):
    q = f"{ordner / 'ergebnisse' / datei}" + (f"|subset={filter_}" if filter_ else "")
    l = QgsVectorLayer(q, name, "ogr"); assert l.isValid(), datei
    P.addMapLayer(l, False); return l


def flaeche(farbe, rand="none"):
    return QgsFillSymbol.createSimple({"color": farbe, "outline_style": "no" if rand == "none" else "solid", "outline_color": rand, "outline_width": "0.2"})


def stufen(l, feld, klassen):
    """klassen: (von, bis, Farbe, Beschriftung); Zellen ohne Wert zählen zur untersten Klasse."""
    r = [QgsRendererRange(a, b, flaeche(f), t) for a, b, f, t in klassen]
    l.setRenderer(QgsGraduatedSymbolRenderer(f'coalesce("{feld}", -1e9)', r))


def beschriften(l, ausdruck, groesse=8):
    s = QgsPalLayerSettings(); s.fieldName = ausdruck; s.isExpression = True
    f = QgsTextFormat(); f.setFont(QFont("Arial")); f.setSize(groesse)
    b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(0.8); f.setBuffer(b); s.setFormat(f)
    l.setLabeling(QgsVectorLayerSimpleLabeling(s)); l.setLabelsEnabled(True)


def gruppe(name, ebenen, an=()):
    g = wurzel.addGroup(name)
    for l in ebenen:
        k = g.addLayer(l); k.setItemVisibilityChecked(l.name() in an); k.setExpanded(False)
    return g


GRAU, ROSA, HELLGRUEN, GRUEN = "#d9d9d9", "#f4a6a6", "#a1d99b", "#238b45"

# Grundlagen
gebiet = ebene("gebiet.gpkg", "Gebiet"); gebiet.setRenderer(QgsSingleSymbolRenderer(flaeche("0,0,0,0", "#7f0000")))
gebiet.renderer().symbol().symbolLayer(0).setStrokeWidth(0.6)
wachen = ebene("wachen.gpkg", "Rettungswachen")
wachen.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({"name": "square", "color": "#c00009", "outline_color": "white", "size": "3"})))
aed = ebene("aed.gpkg", "AEDs nach Zugänglichkeit")
kat = [("rund um die Uhr", "#1a9850"), ("nur tagsüber", "#fdae61"), ("nicht öffentlich", "#636363"), ("unklar", "#ffffff")]
aed.setRenderer(QgsCategorizedSymbolRenderer(
    "CASE WHEN \"oeffentlich\" = 0 THEN 'nicht öffentlich' WHEN \"nacht\" = 1 THEN 'rund um die Uhr' WHEN \"werktag\" = 1 THEN 'nur tagsüber' ELSE 'unklar' END",
    [QgsRendererCategory(k, QgsMarkerSymbol.createSimple({"name": "circle", "color": f, "outline_color": "#333333", "size": "2.2"}), k) for k, f in kat]))
stadtteile = ebene("stadtteile.gpkg", "Stadtteile"); stadtteile.setRenderer(QgsSingleSymbolRenderer(flaeche("0,0,0,0", "#737373")))
beschriften(stadtteile, '"stadtteil"', 7)

# Teil 1
eintreff = ebene("zellen.gpkg", "Eintreffzeit Rettungsdienst", '"ew" > 0')
stufen(eintreff, "t_rd_min", [(-1e9, 6, "#1a9850", "bis 6 min"), (6, 8, "#a6d96a", "6 bis 8 min"), (8, 10, "#fee08b", "8 bis 10 min"),
                              (10, 12, "#f46d43", "10 bis 12 min"), (12, 1e9, "#a50026", "über 12 min")])

# Teil 2
def spielraum(feld, name):
    l = ebene("zellen.gpkg", name, '"ew" > 0')
    stufen(l, feld, [(-1e9, -500, GRAU, "viel zu weit (mehr als 500 m)"), (-500, 0, ROSA, "knapp zu weit (bis 500 m)"),
                     (0, 250, HELLGRUEN, "rechtzeitig (Spielraum bis 250 m)"), (250, 1e9, GRUEN, "rechtzeitig (Spielraum über 250 m)")])
    return l
def auto(feld, name):
    l = ebene("zellen.gpkg", name, '"ew" > 0')
    stufen(l, feld, [(-1e9, -120, GRAU, "zu spät (mehr als 2 min)"), (-120, 0, ROSA, "knapp zu spät (bis 2 min)"),
                     (0, 60, HELLGRUEN, "rechtzeitig (bis 1 min früher)"), (60, 1e9, GRUEN, "rechtzeitig (über 1 min früher)")])
    return l
teil2 = [spielraum("spielraum_fuss_tag", "App-Helfer zu Fuß, werktags"), spielraum("spielraum_fuss_nacht", "App-Helfer zu Fuß, nachts"),
         spielraum("spielraum_rad_tag", "App-Helfer Rad, werktags"), spielraum("spielraum_rad_nacht", "App-Helfer Rad, nachts"),
         auto("vorsprung_auto_tag", "App-Helfer Auto, werktags"), auto("vorsprung_auto_nacht", "App-Helfer Auto, nachts"),
         spielraum("spielraum_laie_tag", "Laie vor Ort, werktags")]

# Teil 3
def saeulen(v, form, farbe, auto=False):
    w = v + (" Auto" if auto else "")
    l = ebene("saeulen.gpkg", f"Neue Säulen Variante {w}", f"\"variante\" = '{w}'")
    l.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({"name": form, "color": farbe, "outline_color": "white", "size": "5"})))
    beschriften(l, '"runde"' if v == "A" else "'B' || \"runde\"", 9); return l
def zeitgewinn(v, auto=False):
    f = f"zeitgewinn_{v.lower()}" + ("_auto" if auto else "")
    l = ebene("zellen.gpkg", f"Zeitgewinn Variante {v}" + (" Auto" if auto else ""), f'"{f}" IS NOT NULL')
    stufen(l, f, [(-1e9, 1, "#c7e9c0", "unter 1 min"), (1, 2, "#74c476", "1 bis 2 min"),
                                          (2, 3, "#31a354", "2 bis 3 min"), (3, 1e9, "#006d2c", "ab 3 min")])
    return l
teil3 = [saeulen("A", "star", "#dc143c"), saeulen("B", "diamond", "#7b3294"), zeitgewinn("A"), zeitgewinn("B")]
teil3_auto = [saeulen("A", "star", "#dc143c", True), saeulen("B", "diamond", "#7b3294", True), zeitgewinn("A", True), zeitgewinn("B", True)]

# Kennziffer
farben = [("gering", "#dce5de"), ("mäßig", "#f2c14e"), ("mittel", "#e8862e"), ("erhöht", "#c00009"), ("hoch", "#7a0006")]   # DIN EN ISO 22324
def kennziffer(nach, name):
    l = ebene("stadtteile.gpkg", name)
    l.setRenderer(QgsCategorizedSymbolRenderer("rkz_stufe" + nach, [QgsRendererCategory(k, flaeche(f, "#ffffff"), k) for k, f in farben]))
    l.setOpacity(0.8); return l
def zeit_defi(nach, name):
    l = ebene("zellen.gpkg", name, '"ew" > 0')
    stufen(l, "t_heute" + nach, [(-1e9, 7.6, "#1a9850", "bis 7,6 min"), (7.6, 9.6, "#a6d96a", "7,6 bis 9,6 min"), (9.6, 11.6, "#fee08b", "9,6 bis 11,6 min"),
                                 (11.6, 13.6, "#f46d43", "11,6 bis 13,6 min"), (13.6, 1e9, "#a50026", "über 13,6 min")])
    return l
rkz, zeit = kennziffer("", "Risikokennziffer je Stadtteil"), zeit_defi("", "Zeit bis zur Defibrillation")
rkz_auto, zeit_auto = kennziffer("_auto", "Risikokennziffer mit Auto"), zeit_defi("_auto", "Zeit bis zur Defibrillation mit Auto")

osm = QgsRasterLayer("type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0", "OpenStreetMap", "wms")
assert osm.isValid(), "Hintergrund (XYZ) ließ sich nicht laden"
P.addMapLayer(osm, False); osm.setOpacity(0.6)

gruppe("Grundlagen", [gebiet, wachen, aed, stadtteile], an=("Gebiet", "Rettungswachen", "AEDs nach Zugänglichkeit", "Stadtteile")).setExpanded(True)
gruppe("Teil 1: Rettungsdienst", [eintreff])
gruppe("Teil 2: AED vor dem Rettungsdienst?", teil2, an=("App-Helfer zu Fuß, werktags",)).setExpanded(True)
gruppe("Teil 3: Neue Säulen", teil3)
gruppe("Teil 3: Neue Säulen mit Auto", teil3_auto)
gruppe("Risikokennziffer", [rkz, zeit])
gruppe("Risikokennziffer mit Auto", [rkz_auto, zeit_auto])
wurzel.addLayer(osm)

from qgis.core import QgsReferencedRectangle
P.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(gebiet.extent(), gebiet.crs()))
assert P.write()
text = (ordner / "vorlage_tmp.qgs").read_text(encoding="utf-8")
assert str(ordner) not in text, "absolute Pfade in der Vorlage"
(Path(__file__).resolve().parent / "qgis_vorlage.qgs").write_text(text, encoding="utf-8")
for f in ordner.glob("vorlage_tmp*"): f.unlink()
print("Vorlage geschrieben:", len(text), "Zeichen")
app.exitQgis()
