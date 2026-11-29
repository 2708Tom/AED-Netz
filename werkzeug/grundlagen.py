"""Grundlagen: Einstellungen, Gebiet, 100-m-Zellen mit Einwohnern, Abfragen an Overpass und openrouteservice (ORS).

Alles, was aus dem Netz kommt, landet im Ordner zwischenstand/ der Region und wird beim nächsten Lauf wiederverwendet.
Wer neu abfragen will, löscht die betreffende Datei.
"""
import json, os, time, warnings, zipfile
from pathlib import Path
warnings.filterwarnings("ignore", message=".*OpenSSL.*")          # Hinweis von urllib3 beim Python von macOS, für die Abfragen ohne Belang
import numpy as np, pandas as pd, geopandas as gpd, requests, shapely
from shapely.ops import polygonize, unary_union

WURZEL = Path(__file__).resolve().parent.parent
ORS_URL = "https://api.heigit.org/openrouteservice"
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
            "https://overpass.private.coffee/api/interpreter"]
KOPF = {"User-Agent": "AED-Netz (github.com/2708Tom)"}
ALTER = ["Unter10", "a10bis19", "a20bis29", "a30bis39", "a40bis49", "a50bis59", "a60bis69", "a70bis79", "a80undaelter"]


def zahl(w):
    """'1,25' und '1.25' werden zu 1.25, Text bleibt Text."""
    if pd.isna(w): return None
    s = str(w).strip()
    try: return float(s.replace(",", "."))
    except ValueError: return s


def lies_csv(datei):
    """CSV aus Excel (Semikolon, Komma als Dezimalzeichen) oder mit Punkt; Zahlenspalten werden umgewandelt."""
    d = pd.read_csv(datei, sep=";", dtype=str, encoding="utf-8-sig").dropna(how="all")
    for c in d.columns:
        v = d[c].map(zahl)
        if v.dropna().map(lambda x: isinstance(x, float)).all() and v.notna().any(): d[c] = v.astype(float)
    return d


def einstellungen(ordner):
    d = pd.read_csv(ordner / "einstellungen.csv", sep=";", dtype=str, encoding="utf-8-sig")
    E = {p.strip(): zahl(w) for p, w in zip(d.parameter, d.wert) if isinstance(p, str)}
    E["gemeindeschluessel"] = str(d.set_index("parameter").wert.get("gemeindeschluessel", "")).strip()
    return E


# ---------------------------------------------------------------- Overpass
def overpass(abfrage):
    for url in OVERPASS:
        for versuch in range(2):
            try:
                r = requests.post(url, data={"data": abfrage}, headers=KOPF, timeout=300)
                if r.status_code == 200: return r.json()["elements"]
            except (requests.RequestException, ValueError):
                pass
            time.sleep(10)
    raise RuntimeError("Overpass ist gerade nicht erreichbar. Später noch einmal starten.")


def gebiet(ordner, E):
    """Gebietsgrenze aus gebiet.geojson, sonst aus OpenStreetMap über den Gemeindeschlüssel (wird dann gespeichert)."""
    datei = ordner / "gebiet.geojson"
    if not datei.exists():
        ags = E["gemeindeschluessel"]
        el = overpass(f'[out:json][timeout:120];rel["boundary"="administrative"]'
                      f'[~"^de:(amtlicher_gemeindeschluessel|regionalschluessel)$"~"^{ags}(0*)$"];out geom;')
        if not el: raise RuntimeError(f"Kein Gebiet mit Gemeindeschlüssel {ags} in OpenStreetMap gefunden.")
        el.sort(key=lambda e: int(e["tags"].get("admin_level", 99)))
        linien = [shapely.LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
                  for m in el[0]["members"] if m["type"] == "way" and m.get("role") == "outer"]
        flaeche = unary_union(list(polygonize(unary_union(linien))))
        gpd.GeoDataFrame({"name": [E["name"]]}, geometry=[flaeche], crs=4326).to_file(datei, driver="GeoJSON")
        print(f"  Gebietsgrenze aus OpenStreetMap gespeichert: {datei.name}")
    return gpd.read_file(datei).to_crs(4326).union_all()


def _einfach(s):
    s = s.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    return " ".join("".join(c if c.isalnum() else " " for c in s).split())


def suche_gebiet(name):
    """Deutsche Gemeinden und Kreise zur Eingabe, über die Ortssuche von OpenStreetMap (Nominatim): unempfindlich gegen
    Groß- und Kleinschreibung, Bindestriche und ue statt ü. Liste (Name, Gemeindeschlüssel, Ebene), genaue Treffer zuerst."""
    r = requests.get("https://nominatim.openstreetmap.org/search", headers=KOPF, timeout=30,
                     params={"q": name, "countrycodes": "de", "format": "jsonv2", "limit": 10, "extratags": 1})
    r.raise_for_status()
    ebenen = {"4": "Land", "5": "Regierungsbezirk", "6": "Kreis/kreisfreie Stadt", "7": "Amt", "8": "Gemeinde"}
    treffer = []
    for e in r.json():
        t = e.get("extratags") or {}; rs = t.get("de:regionalschluessel", "")
        ags = t.get("de:amtlicher_gemeindeschluessel") or (rs[:5] if rs[5:].strip("0") == "" else rs[:5] + rs[9:12])
        if e["osm_type"] == "relation" and e["type"] == "administrative" and ags and t.get("admin_level") in ebenen:
            treffer.append((e["name"], ags, ebenen[t["admin_level"]]))
    return sorted(dict.fromkeys(treffer), key=lambda x: _einfach(x[0]) != _einfach(name))


def wachen(ordner, flaeche):
    """Rettungswachen aus wachen.csv, sonst aus OpenStreetMap (emergency=ambulance_station, Gebiet plus etwa 5 km Rand)."""
    datei = ordner / "wachen.csv"
    if not datei.exists():
        x0, y0, x1, y1 = flaeche.bounds
        el = overpass(f'[out:json][timeout:120];nwr["emergency"="ambulance_station"]({y0 - .045},{x0 - .07},{y1 + .045},{x1 + .07});out center tags;')
        w = pd.DataFrame([dict(quelle="OpenStreetMap", name=e.get("tags", {}).get("name") or f"Wache {i + 1}",
                               lon=e["lon"] if e["type"] == "node" else e["center"]["lon"],
                               lat=e["lat"] if e["type"] == "node" else e["center"]["lat"]) for i, e in enumerate(el)])
        if w.empty: raise RuntimeError("Keine Rettungswachen in OpenStreetMap gefunden. Bitte eine Liste der Wachen angeben.")
        w.to_csv(datei, sep=";", index=False, decimal=",", encoding="utf-8-sig")
        print(f"  {len(w)} Rettungswachen aus OpenStreetMap gespeichert in wachen.csv. Bitte prüfen: OSM ist hier oft unvollständig.")
    w = lies_csv(datei)
    w["id"] = w.name.astype(str)
    return w[["id", "lon", "lat"] + (["quelle"] if "quelle" in w else [])]


# ---------------------------------------------------------------- eigene Listen in beliebiger Form
SPALTEN = {"lat": ["lat", "latitude", "breite", "breitengrad", "geolat", "latwgs84", "hochwert", "nordwert", "northing", "ykoordinate", "y"],
           "lon": ["lon", "lng", "long", "longitude", "laenge", "laengengrad", "geolon", "lonwgs84", "rechtswert", "ostwert", "easting", "xkoordinate", "x"],
           "name": ["name", "bezeichnung", "standort", "titel", "kurzname", "wache", "einrichtung", "ort", "beschreibung", "adresse"]}
ZUSATZ = {"werktag": "werktag", "nacht": "nacht", "oeffentlich": "oeffentlich", "inapp": "in_app", "quelle": "quelle", "grundlage": "grundlage"}


def _norm(c):
    c = str(c).lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    return "".join(ch for ch in c if ch.isalnum())


def lies_punkte(datei, frage=input):
    """CSV, Excel, GeoJSON oder GeoPackage mit Punkten. Ergebnis: name, lon, lat (WGS84) und die Zusatzspalten, falls vorhanden.
    Unklare Spalten oder Koordinatensysteme werden über frage() erfragt."""
    datei = Path(datei); end = datei.suffix.lower()
    if end in (".geojson", ".json", ".gpkg", ".shp", ".kml"):
        g = gpd.read_file(datei)
        g = g.to_crs(4326) if g.crs else g.set_crs(4326)
        p = g.geometry.representative_point()
        d = pd.DataFrame(g.drop(columns="geometry")); d["lon"], d["lat"] = p.x.values, p.y.values
    else:
        if end in (".xlsx", ".xls"): d = pd.read_excel(datei, dtype=str)
        else:
            roh = datei.read_bytes()
            try: text = roh.decode("utf-8-sig")
            except UnicodeDecodeError: text = roh.decode("cp1252")             # ältere Excel-Exporte unter Windows
            kopf = text.splitlines()[0]
            sep = max([";", ",", "\t", "|"], key=kopf.count)
            from io import StringIO
            d = pd.read_csv(StringIO(text), sep=sep, dtype=str)
    d = d.dropna(how="all")
    norm = {_norm(c): c for c in d.columns}
    def spalte(art):
        for k in SPALTEN[art]:
            if k in norm: return norm[k]
        for k in SPALTEN[art][:-1]:
            for n, c in norm.items():
                if n.startswith(k): return c
        return None
    wahl = {a: spalte(a) for a in SPALTEN}
    for a, text in [("lon", "Länge (Ost-West, z. B. 6,77)"), ("lat", "Breite (Nord-Süd, z. B. 51,22)")]:
        if wahl[a] is None:
            print("  Spalten: " + ", ".join(f"{i + 1} = {c}" for i, c in enumerate(d.columns)))
            wahl[a] = d.columns[int(frage(f"  Welche Spalte enthält die {text}? Nummer: ")) - 1]
    out = pd.DataFrame({"name": d[wahl["name"]].astype(str) if wahl["name"] else [f"Eintrag {i + 1}" for i in range(len(d))],
                        "lon": d[wahl["lon"]].map(zahl), "lat": d[wahl["lat"]].map(zahl)})
    for c in d.columns:
        if _norm(c) in ZUSATZ:
            jn = lambda v: {"ja": 1.0, "j": 1.0, "x": 1.0, "nein": 0.0, "n": 0.0}.get(str(v).strip().lower(), zahl(v))
            out[ZUSATZ[_norm(c)]] = d[c].map(jn).values
    ohne = out.lon.isna() | out.lat.isna() | ~out.lon.map(lambda v: isinstance(v, float)) | ~out.lat.map(lambda v: isinstance(v, float))
    if ohne.any(): print(f"  {int(ohne.sum())} Einträge ohne lesbare Koordinaten übersprungen.")
    out = out[~ohne].astype({"lon": float, "lat": float}).reset_index(drop=True)
    if out.lon.abs().max() > 180 or out.lat.abs().max() > 90:                 # Meter statt Grad
        epsg = frage("  Die Koordinaten sind in Metern. Koordinatensystem (EPSG), Enter = 25832 (UTM 32N): ").strip() or "25832"
        p = gpd.GeoSeries(gpd.points_from_xy(out.lon, out.lat), crs=int(epsg)).to_crs(4326)
        out["lon"], out["lat"] = p.x.values, p.y.values
    elif out.lat.median() < out.lon.median():                                 # in Deutschland ist die Breite größer als die Länge
        out["lon"], out["lat"] = out.lat.values, out.lon.values
        print("  Länge und Breite waren vertauscht und wurden getauscht.")
    return out


# ---------------------------------------------------------------- Zellen und Einwohner
def zensus_datei():
    for d in [WURZEL / "daten_bund", WURZEL]:
        for f in d.glob("*Alter_in_10er-Jahresgruppen*.zip"): return f
    raise FileNotFoundError(f"Zensus-Datei fehlt: {ZENSUS_URL} herunterladen und in den Ordner daten_bund/ legen.")


ZENSUS_URL = "https://www.destatis.de/static/DE/zensus/gitterdaten/Alter_in_10er-Jahresgruppen.zip"


def zensus_laden():
    """Lädt die Zensus-Datei (Alter in 10er-Jahresgruppen, 100-m-Gitter) nach daten_bund/."""
    ziel = WURZEL / "daten_bund" / "Alter_in_10er-Jahresgruppen.zip"; tmp = ziel.with_suffix(".teil")
    with requests.get(ZENSUS_URL, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=60) as r:
        r.raise_for_status(); n = 0
        with open(tmp, "wb") as f:
            for block in r.iter_content(1 << 20):
                f.write(block); n += len(block); print(f"\r  {n >> 20} MB geladen …", end="", flush=True)
    tmp.rename(ziel); print(" fertig.")


def zellen(flaeche, zw):
    """Alle 100-m-Zellen des Zensus-Gitters (EPSG:3035), die das Gebiet schneiden, mit Einwohnern und Altersgruppen."""
    datei = zw / "zellen.csv"
    if datei.exists():
        z = pd.read_csv(datei, sep=";")
    else:
        g = gpd.GeoSeries([flaeche], crs=4326).to_crs(3035).iloc[0]
        x0, y0, x1, y1 = (np.floor(np.array(g.bounds) / 100) * 100).astype(int)
        X, Y = np.meshgrid(np.arange(x0, x1 + 100, 100), np.arange(y0, y1 + 100, 100))
        X, Y = X.ravel(), Y.ravel()
        shapely.prepare(g)
        drin = shapely.intersects(g, shapely.box(X, Y, X + 100, Y + 100))
        z = pd.DataFrame({"zell_id": [f"CRS3035RES100mN{y}E{x}" for x, y in zip(X[drin], Y[drin])], "x": X[drin] + 50, "y": Y[drin] + 50})
        print(f"  {len(z):,} Zellen im Gebiet, lese Einwohner aus dem Zensus (dauert etwa eine Minute) …".replace(",", "."))
        ids = set(z.zell_id); teile = []
        with zipfile.ZipFile(zensus_datei()) as zf:
            name = next(n for n in zf.namelist() if n.endswith("100m-Gitter.csv"))
            with zf.open(name) as fh:
                for t in pd.read_csv(fh, sep=";", dtype=str, chunksize=500_000, encoding="utf-8", encoding_errors="replace"):
                    teile.append(t[t.GITTER_ID_100m.isin(ids)])
        a = pd.concat(teile).rename(columns={"GITTER_ID_100m": "zell_id", "Insgesamt_Bevoelkerung": "ew"})
        for c in ["ew"] + ALTER: a[c] = pd.to_numeric(a[c], errors="coerce")       # gesperrte Werte („–“) bleiben leer
        z = z.merge(a[["zell_id", "ew"] + ALTER], on="zell_id", how="left")
        z["ew"] = z.ew.fillna(0).astype(int)
        z.to_csv(datei, sep=";", index=False)
    z = z.sort_values(["x", "y"], ascending=[True, False]).reset_index(drop=True)   # Reihenfolge wie das Gitter in QGIS (spaltenweise)
    pkt =gpd.GeoSeries(gpd.points_from_xy(z.x, z.y), crs=3035)
    z["lon"], z["lat"] = pkt.to_crs(4326).x.values, pkt.to_crs(4326).y.values
    utm = pkt.to_crs(25832); z["ux"], z["uy"] = utm.x.values, utm.y.values       # Meter für Luftlinien
    return z


def punkte(df):
    return gpd.GeoDataFrame(df[[]], geometry=gpd.points_from_xy(df.lon, df.lat), crs=4326)


def _flaechen_aus_osm(el):
    """Overpass-Relationen (out geom) zu Polygonen: äußere Wege zusammensetzen, innere abziehen."""
    out = []
    for e in el:
        wege = {r: [shapely.LineString([(p["lon"], p["lat"]) for p in m["geometry"]]) for m in e.get("members", [])
                    if m["type"] == "way" and m.get("role", "outer") == r and len(m.get("geometry", [])) > 1] for r in ("outer", "inner")}
        aussen = unary_union(list(polygonize(unary_union(wege["outer"])))) if wege["outer"] else None
        if aussen is None or aussen.is_empty: continue
        if wege["inner"]: aussen = aussen.difference(unary_union(list(polygonize(unary_union(wege["inner"])))))
        out.append(dict(name=e["tags"].get("name", ""), ebene=int(e["tags"]["admin_level"]), geometry=aussen))
    return gpd.GeoDataFrame(out, crs=4326) if out else None


def osm_stadtteile(flaeche, datei):
    """Feinste Verwaltungsebene unterhalb des Gebiets (admin_level 7 bis 10), die das Gebiet zu mindestens 95 % abdeckt
    und mehr als einen Teil hat. Ergebnis wird als stadtteile.geojson gespeichert; None, wenn es keine gibt."""
    x0, y0, x1, y1 = flaeche.bounds
    el = overpass(f'[out:json][timeout:300];rel["boundary"="administrative"]["admin_level"~"^(7|8|9|10)$"]({y0},{x0},{y1},{x1});out geom;')
    g = _flaechen_aus_osm(el)
    if g is None: return None
    gebiet = gpd.GeoSeries([flaeche], crs=4326).to_crs(25832).iloc[0]
    g = g.to_crs(25832); g["anteil"] = g.intersection(gebiet).area / g.area
    g = g[g.anteil > 0.5]                                                  # Nachbarn am Rand fallen weg
    for ebene in sorted(g.ebene.unique(), reverse=True):
        t = g[g.ebene == ebene]
        if len(t) > 1 and t.union_all().intersection(gebiet).area / gebiet.area >= 0.95:
            t = t[["name", "geometry"]].to_crs(4326); t.to_file(datei, driver="GeoJSON")
            art = {7: "Ämter", 8: "Gemeinden", 9: "Stadtbezirke oder Ortsteile", 10: "Stadtteile oder Ortsteile"}[ebene]
            print(f"  {len(t)} {art} aus OpenStreetMap gespeichert: {datei.name}")
            return t
    return None


def stadtteile(ordner, E, z, flaeche):
    """Stadtteil je Zelle (Zellmitte im Stadtteil). Ohne stadtteile.geojson werden sie aus OpenStreetMap geholt;
    gibt es dort keine, zählt das ganze Gebiet als ein Teil."""
    datei = ordner / "stadtteile.geojson"
    if not datei.exists():
        if osm_stadtteile(flaeche, datei) is None:
            print("  Keine Stadtteile in OpenStreetMap gefunden: Der ganze Ort zählt als ein Teil.")
            return pd.Series(E["name"], index=z.index), None
    st = gpd.read_file(datei).to_crs(4326)
    if E["stadtteile_namensfeld"] not in st and "name" in st: E = dict(E, stadtteile_namensfeld="name")
    st = st.rename(columns={E["stadtteile_namensfeld"]: "stadtteil"})[["stadtteil", "geometry"]]
    j = gpd.sjoin(punkte(z), st, predicate="within", how="left")
    j = j[~j.index.duplicated()]
    return j.stadtteil, st


# ---------------------------------------------------------------- openrouteservice
def dazu(alt, neu):
    """Neue Zeilen an den Zwischenstand hängen (beim ersten Mal ist er leer)."""
    return neu if alt.empty else pd.concat([alt, neu], ignore_index=True)


class ORS:
    """Isochronen und Matrix über openrouteservice, mit Zwischenspeicher. Schlüssel: ors_schluessel.txt oder Umgebungsvariable ORS_API_KEY."""
    def __init__(self):
        f = WURZEL / "ors_schluessel.txt"
        self.key = os.environ.get("ORS_API_KEY") or (f.read_text().strip() if f.exists() else None)
        self.zuletzt = 0

    def post(self, pfad, body):
        if not self.key:
            raise RuntimeError("Kein ORS-Schlüssel. Kostenlos anlegen auf openrouteservice.org und als ors_schluessel.txt "
                               "in den Hauptordner legen (eine Zeile).")
        for versuch in range(5):
            time.sleep(max(0, 3.1 - (time.time() - self.zuletzt)))          # höchstens 20 Anfragen je Minute
            self.zuletzt = time.time()
            try:
                r = requests.post(ORS_URL + pfad, json=body, headers={"Authorization": self.key, **KOPF}, timeout=180)
            except requests.RequestException:
                time.sleep(30); continue
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 502, 503, 504): time.sleep(60); continue
            raise RuntimeError(f"ORS meldet {r.status_code}: {r.text[:300]}")
        raise RuntimeError("ORS antwortet nicht (Tageslimit erreicht?). Morgen weiterrechnen, Fertiges bleibt gespeichert.")

    def isochronen(self, profil, orte, ranges, art, datei):
        """orte: DataFrame mit Spalten id, lon, lat. Liefert GeoDataFrame (id, wert, geometry) für alle Orte.
        Bereits abgefragte Orte (gleiche Koordinaten auf etwa 1 m) kommen aus der Datei."""
        schl = lambda lon, lat: f"{lon:.5f},{lat:.5f}"
        alt = gpd.read_file(datei) if Path(datei).exists() else gpd.GeoDataFrame(columns=["ort", "wert", "geometry"], geometry="geometry", crs=4326)
        orte = orte.assign(ort=[schl(a, b) for a, b in zip(orte.lon, orte.lat)])
        fehlt = orte[~orte.ort.isin(set(alt.ort))].drop_duplicates("ort")
        if len(fehlt):
            print(f"  ORS {profil}: {len(fehlt)} Orte abfragen (etwa {int(np.ceil(len(fehlt)/5)) * int(np.ceil(len(ranges)/10))} Anfragen) …")
        neu = []
        for i in range(0, len(fehlt), 5):
            teil = fehlt.iloc[i:i + 5]
            for k in range(0, len(ranges), 10):
                antwort = self.post(f"/v2/isochrones/{profil}", {"locations": teil[["lon", "lat"]].values.tolist(),
                                                                  "range": ranges[k:k + 10], "range_type": art})
                for f in antwort["features"]:
                    neu.append({"ort": teil.ort.iloc[f["properties"]["group_index"]], "wert": f["properties"]["value"],
                                "geometry": shapely.geometry.shape(f["geometry"])})
            if neu and (i // 5) % 10 == 9:                                     # zwischendurch sichern
                alt = dazu(alt, gpd.GeoDataFrame(neu, crs=4326)); neu = []; alt.to_file(datei, driver="GPKG")
        if neu:
            alt = dazu(alt, gpd.GeoDataFrame(neu, crs=4326))
        alt["wert"] = alt.wert.astype(float)
        if len(fehlt): alt.to_file(datei, driver="GPKG")
        return alt.merge(orte[["id", "ort"]], on="ort")[["id", "wert", "geometry"]]

    def matrix(self, profil, von, nach, datei):
        """Kürzeste Fahrzeit (Sekunden) von irgendeinem Ort in von zu jedem Ort in nach (Spalten id, lon, lat)."""
        alt = pd.read_csv(datei, sep=";", dtype={"id": str}) if Path(datei).exists() else pd.DataFrame(columns=["id", "sekunden"])
        fehlt = nach[~nach.id.astype(str).isin(set(alt.id))]
        if len(fehlt):
            orte = pd.concat([von, fehlt])[["lon", "lat"]].values.tolist()
            a = self.post(f"/v2/matrix/{profil}", {"locations": orte, "sources": list(range(len(von))),
                                                   "destinations": list(range(len(von), len(orte))), "metrics": ["duration"]})
            t = np.array(a["durations"], dtype=float).min(axis=0)
            alt = dazu(alt, pd.DataFrame({"id": fehlt.id.astype(str).values, "sekunden": t}))
            alt.to_csv(datei, sep=";", index=False)
        return alt.set_index("id").sekunden.astype(float)


def ring_je_zelle(z, iso):
    """Kleinster Ring (wert) je Zelle und Ort. Ergebnis: DataFrame (zelle = Index in z, id, wert)."""
    j = gpd.sjoin(punkte(z), iso, predicate="within")
    return j.reset_index().rename(columns={"index": "zelle"}).groupby(["zelle", "id"], as_index=False).wert.min()


def bandmitte(ring, ringe):
    """Ring (obere Grenze) wird zur Mitte des Bands: 300 m bedeutet 250 m. Kein Ring bleibt leer."""
    unten = dict(zip(ringe, [0] + list(ringe[:-1])))
    return ring.map(lambda v: np.nan if pd.isna(v) else (v + unten[v]) / 2)
