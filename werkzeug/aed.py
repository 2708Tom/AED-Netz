"""AED-Standorte und ihre Zugänglichkeit.

Quelle: die eigene Liste aed.csv. Nur wenn es keine gibt, kommen die AEDs aus OpenStreetMap.
Wo werktag oder nacht nicht angegeben sind, wird die Zugänglichkeit aus OpenStreetMap geschätzt, in dieser Reihenfolge:
  1. Angaben am AED (access, opening_hours, indoor)
  2. Öffnungszeiten der Einrichtung, in oder an der der AED hängt (Umkreis 40 m)
  3. Typ der Einrichtung (Bahnhof, Klinik, Hotel: rund um die Uhr; Schule, Büro, Laden: nur tagsüber)
  4. Gebäudetyp (Umkreis 20 m)
  sonst bleibt es leer (unklar) und der AED zählt in „Werktag“ und „Nacht“ nicht.
Bezugszeiten: Werktag = Mittwoch, irgendwann zwischen 8 und 18 Uhr geöffnet; Nacht = Mittwoch 3 Uhr; Saisonzeiten wie im Oktober.
"""
import re
import numpy as np, pandas as pd, geopandas as gpd, shapely
from grundlagen import lies_csv, overpass

TAGE = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
REF_MONAT, REF_TAG = 10, 2
SCHLUESSEL = ["amenity", "shop", "office", "healthcare", "tourism", "leisure", "public_transport", "railway", "aeroway", "club", "historic"]


# ---------------------------------------------------------------- Öffnungszeiten (einfache Lesart von opening_hours)
def _tage(s):
    out = set()
    for teil in s.split(","):
        teil = teil.strip()
        if teil in ("PH", "SH", ""): continue
        m = re.fullmatch(r"(Mo|Tu|We|Th|Fr|Sa|Su)\s*-\s*(Mo|Tu|We|Th|Fr|Sa|Su)", teil)
        if m:
            i, b = TAGE.index(m[1]), TAGE.index(m[2])
            while True:
                out.add(i)
                if i == b: break
                i = (i + 1) % 7
        elif teil in TAGE: out.add(TAGE.index(teil))
        else: return None
    return out


def _regeln(oh):
    regeln = []
    for teil in oh.split(";"):
        teil = teil.strip()
        if not teil: continue
        m = re.match(r"([A-Z][a-z]{2})\s*(\d{1,2})\s*-\s*([A-Z][a-z]{2})\s*(\d{1,2})\s*:\s*(.*)", teil)      # Saison
        if m:
            a, b = MON[m[1]], MON[m[3]]
            if not (a <= REF_MONAT <= b if a <= b else (REF_MONAT >= a or REF_MONAT <= b)): continue
            teil = m[5]
        for st in re.split(r"(?<=\d|f),\s*(?=(?:Mo|Tu|We|Th|Fr|Sa|Su|PH)\b)", teil):
            st = st.strip()
            m = re.match(r"((?:(?:Mo|Tu|We|Th|Fr|Sa|Su|PH)(?:\s*-\s*(?:Mo|Tu|We|Th|Fr|Sa|Su))?\s*,?\s*)+)(.*)", st)
            t, rest = (_tage(m[1].strip().rstrip(",")), m[2].strip()) if m and m[1].strip() else (set(range(7)), st)
            if t is None: return None
            if not t: continue
            if rest in ("off", "closed"): regeln.append((t, "off")); continue
            iv = re.findall(r"(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})", rest)
            if not iv: return None
            regeln.append((t, [(int(a) * 60 + int(b), int(c) * 60 + int(d)) for a, b, c, d in iv]))
    return regeln


def offen(oh, tag, minute):
    """1 = geöffnet, 0 = geschlossen, None = nicht lesbar."""
    if not isinstance(oh, str) or not oh.strip(): return None
    if oh.strip() == "24/7": return 1
    r = _regeln(oh.strip())
    if r is None: return None
    plan = {}
    for t, iv in r:
        for d in t: plan[d] = iv
    def auf(d, mi):
        iv = plan.get(d)
        return bool(iv) and iv != "off" and any((s <= mi < e) if e > s else (mi >= s) for s, e in iv)
    vortag = plan.get((tag - 1) % 7)
    ueber_nacht = vortag not in (None, "off") and any(e < s and minute < e for s, e in vortag)
    return 1 if auf(tag, minute) or ueber_nacht else 0


def tagsueber(oh):
    w = [offen(oh, REF_TAG, m) for m in range(480, 1081, 30)]
    return None if None in w else int(any(w))


# ---------------------------------------------------------------- Regeln nach Typ
RUND = r"^(public_transport=station|railway=station|tourism=hotel|amenity=(hospital|police)|aeroway=(terminal|aerodrome)|railway=monorail)$"
TAG = (r"^(office=.*|amenity=(townhall|school|college|university|kindergarten|library|community_centre|social_facility|doctors|clinic|dentist|pharmacy|"
       r"bank|conference_centre|place_of_worship|courthouse)|healthcare=.*|shop=.*|club=.*|leisure=(sports_centre|fitness_centre|golf_course)|tourism=museum|historic=castle)$")
GEB_TAG = r"^(public|government|civic|office|commercial|retail|university|school|college|kindergarten|church|industrial)$"
GEB_RUND = r"^(train_station|hotel|hospital)$"


def nach_typ(host, geb):
    if host and re.match(RUND, host): return 1, 1, "Typ der Einrichtung"
    if host and re.match(r"^(aeroway=hangar|amenity=fire_station)$", host): return 1, None, "Typ der Einrichtung"
    if host and re.match(TAG, host): return 1, 0, "Typ der Einrichtung"
    if geb and re.match(GEB_RUND, geb): return 1, 1, "Gebäudetyp"
    if geb and re.match(GEB_TAG, geb): return 1, 0, "Gebäudetyp"
    if geb == "transportation": return 1, None, "Gebäudetyp"
    return None, None, "unklar"


# ---------------------------------------------------------------- Daten holen
def osm_aeds(flaeche):
    x0, y0, x1, y1 = flaeche.bounds
    el = overpass(f'[out:json][timeout:180];nwr["emergency"="defibrillator"]({y0},{x0},{y1},{x1});out center tags;')
    rows = []
    for e in el:
        lon, lat = (e["lon"], e["lat"]) if e["type"] == "node" else (e["center"]["lon"], e["center"]["lat"])
        if flaeche.contains(shapely.Point(lon, lat)):
            rows.append(dict(osm_id=f'{e["type"]}/{e["id"]}', lon=lon, lat=lat, tags=e.get("tags", {})))
    return rows


def umfeld(orte):
    """Einrichtungen (40 m) und Gebäude (20 m) um jeden Ort, eine Overpass-Abfrage für alle."""
    if not len(orte): return {}
    k = "|".join(SCHLUESSEL)
    teile = "".join(f'nwr(around:40,{b},{a})[~"^({k})$"~"."];way(around:20,{b},{a})["building"];' for a, b in zip(orte.lon, orte.lat))
    el = overpass(f"[out:json][timeout:600];({teile});out geom tags;")
    obj = []
    for e in el:
        t = e.get("tags", {})
        if e["type"] == "node": g = shapely.Point(e["lon"], e["lat"])
        elif "geometry" in e and len(e["geometry"]) >= 4 and e["geometry"][0] == e["geometry"][-1]:
            g = shapely.Polygon([(p["lon"], p["lat"]) for p in e["geometry"]])
        elif "bounds" in e:
            b = e["bounds"]; g = shapely.box(b["minlon"], b["minlat"], b["maxlon"], b["maxlat"])
        else: continue
        obj.append(dict(tags=t, geometry=g))
    if not obj: return {}
    O = gpd.GeoDataFrame(obj, crs=4326).to_crs(25832)
    P = gpd.GeoSeries(gpd.points_from_xy(orte.lon, orte.lat), crs=4326).to_crs(25832)
    out = {}
    for i, p in zip(orte.index, P):
        d = O.distance(p)
        geb = O[O.tags.map(lambda t: "building" in t) & (d <= 20)]
        dg = d[geb.index]
        host = O[O.tags.map(lambda t: any(s in t for s in SCHLUESSEL)) & (d <= 40)]
        r = dict(im_geb=bool(len(geb) and (dg == 0).any()), d_geb=float(dg.min()) if len(geb) else None,
                 geb_typ=geb.tags.loc[dg.idxmin()].get("building") if len(geb) else None, host=None, host_name=None, host_oh=None)
        if len(host):
            t = host.tags.loc[d[host.index].idxmin()]
            s = next(s for s in SCHLUESSEL if s in t)
            r.update(host=f"{s}={t[s]}", host_name=t.get("name"), host_oh=t.get("opening_hours"))
        out[i] = r
    return out


def schaetzen(tags, u):
    """(oeffentlich, werktag, nacht, grundlage, innen_aussen) aus OSM-Angaben am AED und seinem Umfeld."""
    tags = tags or {}
    zugang, innen, oh = tags.get("access"), tags.get("indoor"), tags.get("opening_hours")
    io = "außen" if innen == "no" else "innen" if innen == "yes" or u.get("im_geb") or (u.get("d_geb") is not None and u["d_geb"] <= 15) else "unklar"
    if zugang in ("private", "no"): return 0, 0, 0, "Angaben am AED (nicht öffentlich)", io
    if oh and offen(oh, REF_TAG, 600) is not None: w, n, g = tagsueber(oh), offen(oh, REF_TAG, 180), "Angaben am AED"
    elif innen == "no" and zugang in (None, "yes", "permissive"): w, n, g = 1, 1, "Angaben am AED"
    elif u.get("host_oh") and offen(u["host_oh"], REF_TAG, 600) is not None:
        w, n, g = tagsueber(u["host_oh"]), offen(u["host_oh"], REF_TAG, 180), "Öffnungszeiten der Einrichtung"
    else: w, n, g = nach_typ(u.get("host"), u.get("geb_typ"))
    if zugang in ("customers", "permit"): n = 0 if n is None else min(n, 0)
    return 1, w, n, g, io


def aed_liste(ordner, E, flaeche, zw):
    """Alle AEDs im Gebiet mit oeffentlich, werktag, nacht (1/0/leer), in_app. Ergebnis wird als aed.gpkg gespeichert."""
    datei = ordner / "aed.csv"
    if datei.exists():
        a = lies_csv(datei); a["tags"] = None
        quelle = "eigene Liste"
    else:
        a = pd.DataFrame(osm_aeds(flaeche))
        if a.empty: raise RuntimeError("Keine AEDs in OpenStreetMap gefunden. Bitte eine eigene AED-Liste angeben.")
        a["name"] = a.tags.map(lambda t: t.get("name") or t.get("defibrillator:location"))
        quelle = "OSM"
        print(f"  {len(a)} AEDs aus OpenStreetMap")
    for c, v in [("quelle", quelle), ("oeffentlich", 1), ("werktag", np.nan), ("nacht", np.nan), ("in_app", np.nan), ("grundlage", None)]:
        if c not in a: a[c] = v
    hat = a.werktag.notna() | a.nacht.notna()                            # mit Angabe: so übernehmen; ohne Angabe und ohne Grundlage: schätzen
    a["grundlage"] = a.grundlage.where(a.grundlage.notna(), np.where(hat, quelle, None))
    a["oeffentlich"] = a.oeffentlich.fillna(1)
    a = a.reset_index(drop=True)
    if "aed_id" not in a or a.aed_id.isna().any(): a["aed_id"] = np.arange(1, len(a) + 1)
    a["aed_id"] = a.aed_id.astype(int)
    offen_ = a[a.grundlage.isna() & (a.oeffentlich == 1)]
    if len(offen_):
        print(f"  Zugänglichkeit für {len(offen_)} AEDs aus OpenStreetMap schätzen …")
        U = umfeld(offen_)
        for i in offen_.index:
            o, w, n, g, io = schaetzen(a.at[i, "tags"], U.get(i, {}))
            a.loc[i, ["oeffentlich", "werktag", "nacht", "grundlage", "innen_aussen"]] = [o, w, n, g, io]
    a["grundlage"] = a.grundlage.fillna("unklar")
    a = a.drop(columns="tags")
    gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a.lon, a.lat), crs=4326).to_file(zw.parent / "ergebnisse" / "aed.gpkg", driver="GPKG")
    return a
