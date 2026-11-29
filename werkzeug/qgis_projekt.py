"""QGIS-Projekt je Region: Kopie von qgis_vorlage.qgs mit Ortsname und Kartenausschnitt.

Die Vorlage enthält alle Ebenen mit fertiger Darstellung und relativen Pfaden (./ergebnisse/…). Sie wird mit
qgis_vorlage_bauen.py in QGIS erzeugt; das Werkzeug selbst braucht kein QGIS.
"""
import re, zipfile
from pathlib import Path


VORLAGE = Path(__file__).resolve().parent / "qgis_vorlage.qgs"
PLATZHALTER = "__ORT__"


def schreiben(ordner, name, flaeche):
    if not VORLAGE.exists(): return None
    x = VORLAGE.read_text(encoding="utf-8").replace(PLATZHALTER, name)
    x0, y0, x1, y1 = flaeche.bounds                                      # Startausschnitt in WGS84, wie in der Vorlage
    r = 0.05 * max(x1 - x0, y1 - y0); neu = dict(xmin=x0 - r, ymin=y0 - r, xmax=x1 + r, ymax=y1 + r)
    tag = re.search(r"<DefaultViewExtent [^>]*>", x)[0]
    x = x.replace(tag, re.sub(r'(xmin|ymin|xmax|ymax)="[^"]*"', lambda m: f'{m[1]}="{neu[m[1]]}"', tag), 1)
    ziel = ordner / f"AED-Netz {name}.qgz"
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"AED-Netz {name}.qgs", x)
    return ziel
