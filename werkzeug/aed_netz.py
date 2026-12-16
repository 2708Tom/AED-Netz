"""AED-Netz: Ist ein öffentlicher AED vor dem Rettungsdienst beim Patienten, und wo fehlen Säulen?

Neue Region Schritt für Schritt:   python werkzeug/start.py
Vorhandene Region neu rechnen:     python werkzeug/aed_netz.py regionen/duesseldorf

Eingaben im Ordner der Region (start.py legt sie an):
  einstellungen.csv   alle Werte mit Quelle (Pflicht)
  wachen.csv          Standorte des Rettungsdienstes: name;lon;lat (sonst aus OpenStreetMap)
  gebiet.geojson      Grenze (sonst aus OpenStreetMap über den Gemeindeschlüssel)
  aed.csv             eigene AED-Liste (sonst aus OpenStreetMap)
  stadtteile.geojson  für Auswertungen je Stadtteil
  fahrzeiten_ist.csv  reale Verteilung der Anfahrtszeiten (sekunden;anteil) für die Kennziffer
Ausgaben: ergebnisse/kennzahlen.md, zellen.gpkg, aed.gpkg, saeulen.gpkg, stadtteile.csv (und .gpkg)
"""
import sys, time, warnings
from pathlib import Path
import pandas as pd, geopandas as gpd, shapely

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gemeinsam import de, pr, wq
import grundlagen as G, aed, teil1, teil2, teil3, kennziffer, qgis_projekt

warnings.filterwarnings("ignore", category=RuntimeWarning)


def main(ordner):
    ordner = Path(ordner).resolve(); zw = ordner / "zwischenstand"; aus = ordner / "ergebnisse"
    zw.mkdir(exist_ok=True); aus.mkdir(exist_ok=True)
    E = G.einstellungen(ordner); ors = G.ORS(); t0 = time.time()
    print(f"AED-Netz {E['name']}")
    print("1/6 Gebiet und Zellen"); flaeche = G.gebiet(ordner, E); z = G.zellen(flaeche, zw)
    z["stadtteil"], st = G.stadtteile(ordner, E, z, flaeche)
    w = G.wachen(ordner, flaeche)
    print(f"2/6 Fahrzeiten des Rettungsdienstes ({len(w)} Standorte)"); luecken = teil1.fahrzeiten(z, w, ors, zw); teil1.reichweiten(z, E)
    print("3/6 AEDs"); a = aed.aed_liste(ordner, E, flaeche, zw)
    print(f"4/6 Teil 2 ({int((a.oeffentlich == 1).sum())} öffentliche AEDs)"); Z = teil2.rechnen(z, a, ors, zw, E)
    print("5/6 Teil 3"); erg3 = teil3.rechnen(z, ors, zw, E)
    print("6/6 Kennziffer"); R = kennziffer.rechnen(z, E, erg3, ordner); RA = kennziffer.rechnen(z, E, erg3, ordner, "auto")

    L = [f"# AED-Netz {E['name']}: Kennzahlen", "", "Automatisch erzeugt von werkzeug/aed_netz.py. Werte und Quellen: einstellungen.csv.", ""]
    L += teil1.bericht(z, E, luecken, st) + teil2.bericht(z, E, Z) + teil3.bericht(z, E, erg3) + kennziffer.bericht(R, E) + kennziffer.bericht(RA, E)
    (aus / "kennzahlen.md").write_text("\n".join(L), encoding="utf-8")

    # Zellen als 100-m-Quadrate (EPSG:3035) für QGIS und Webkarte
    felder = [c for c in z.columns if c not in ("x", "y", "lon", "lat", "ux", "uy") + tuple(G.ALTER)]
    geo = shapely.box(z.x - 50, z.y - 50, z.x + 50, z.y + 50)
    gpd.GeoDataFrame(z.loc[z.im_modell, felder], geometry=geo[z.im_modell.values], crs=3035).to_file(aus / "zellen.gpkg", driver="GPKG")
    S = pd.concat([erg3[v]["S"].assign(variante=v) for v in "AB"] + [erg3["auto"][v]["S"].assign(variante=v + " Auto") for v in "AB"])[["variante", "runde", "stadtteil", "nutzen_ew", "zellen_neu", "zell_id", "lon", "lat"]]
    gpd.GeoDataFrame(S, geometry=gpd.points_from_xy(S.lon, S.lat), crs=4326).to_file(aus / "saeulen.gpkg", driver="GPKG")
    s = R["s"].join(RA["s"].add_suffix("_auto")).round(4); s.to_csv(aus / "stadtteile.csv", sep=";", decimal=",", encoding="utf-8-sig")
    if st is None: st = gpd.GeoDataFrame({"stadtteil": [E["name"]]}, geometry=[flaeche], crs=4326)     # ohne Stadtteile: der ganze Ort
    st.merge(s, left_on="stadtteil", right_index=True, how="left").to_file(aus / "stadtteile.gpkg", driver="GPKG")
    gpd.GeoDataFrame(w.rename(columns={"id": "name"}), geometry=gpd.points_from_xy(w.lon, w.lat), crs=4326).to_file(aus / "wachen.gpkg", driver="GPKG")
    gpd.GeoDataFrame({"name": [E["name"]]}, geometry=[flaeche], crs=4326).to_file(aus / "gebiet.gpkg", driver="GPKG")
    projekt = qgis_projekt.schreiben(ordner, E["name"], flaeche)
    zusammenfassung(z, E, w, a, erg3, R, RA, ordner, projekt)
    print(f"Fertig in {time.time() - t0:.0f} s.")


def zusammenfassung(z, E, w, a, erg3, R, RA, ordner, projekt):
    b = z[z.im_modell & (z.ew > 0)]; EW = b.ew.sum()
    anteil = lambda h, s: pr(b.ew[teil2.rechtzeitig(b, h, s)].sum() / EW)
    osm_w = "quelle" in w and (w.quelle == "OpenStreetMap").all(); osm_a = (a.quelle == "OSM").all()
    oe = a[a.oeffentlich == 1]
    hf = b.fahrt_rd_s <= E["hilfsfrist_anfahrt"] * 60 + 1e-6
    heute, A, B = erg3["heute"], erg3["A"]["neu"], erg3["B"]["neu"]
    erhoeht = R["s"][R["s"].rkz_stufe.isin(["erhöht", "hoch"])].sort_values("rkz_heute", ascending=False).index.tolist()
    erhoehtA = RA["s"][RA["s"].rkz_stufe.isin(["erhöht", "hoch"])].sort_values("rkz_heute", ascending=False).index.tolist()
    hA = erg3["auto"]["heute"]
    L = ["", f"Ergebnis für {E['name']}", "",
         f"  Einwohner: {de(EW)}",
         f"  Rettungswachen: {len(w)}" + (" (aus OpenStreetMap)" if osm_w else ""),
         f"  AEDs: {len(a)}, davon öffentlich {len(oe)}, werktags zugänglich {int((oe.werktag == 1).sum())}, nachts {int((oe.nacht == 1).sum())}, "
         f"unklar {int((oe.werktag.isna() & oe.nacht.isna()).sum())}" + (" (aus OpenStreetMap)" if osm_a else ""),
         f"  Rettungsdienst: Eintreffzeit im Median {de(wq(b.t_rd_min, b.ew, .5), 1)} min, Anfahrt in der Hilfsfrist für {pr(b.ew[hf].sum() / EW)} der Einwohner", "",
         "  AED vor dem Rettungsdienst beim Patienten (Anteil der Einwohner, Helfer steht am AED):",
         "                 Werktag     Nacht"]
    for h, lab in [("fuss", "zu Fuß"), ("rad", "Rad"), ("auto", "Auto")]:
        L.append(f"    {lab:<10}{anteil(h, 'tag'):>10}{anteil(h, 'nacht'):>10}")
    L += ["", f"  {int(E['saeulen'])} neue Säulen, nachts zu Fuß: Variante A {pr(b.ew[heute].sum() / EW)} auf {pr((b.ew[heute].sum() + b.ew[A].sum()) / EW)} der Einwohner, "
          f"Variante B Lücke der Hilfsfrist {de(b.ew[~hf & ~heute].sum())} auf {de(b.ew[~hf & ~heute & ~B].sum())} Einwohner",
          f"  {int(E['saeulen'])} neue Säulen, nachts mit Auto: Variante A {pr(b.ew[hA].sum() / EW)} auf {pr((b.ew[hA].sum() + b.ew[erg3['auto']['A']['neu']].sum()) / EW)} der Einwohner, "
          f"Variante B Lücke der Hilfsfrist {de(b.ew[~hf & ~hA].sum())} auf {de(b.ew[~hf & ~hA & ~erg3['auto']['B']['neu']].sum())} Einwohner",
          "  Kennziffer erhöht oder hoch: " + (", ".join(erhoeht) if erhoeht else "nirgends"),
          "  Kennziffer mit Auto erhöht oder hoch: " + (", ".join(erhoehtA) if erhoehtA else "nirgends"), ""]
    if osm_w or osm_a:
        L += ["  Hinweis: Daten aus OpenStreetMap sind oft unvollständig. Mit eigenen Listen neu rechnen: Programm starten, Ort wählen, „n“.", ""]
    L += ([f"  Öffnen: {projekt.relative_to(G.WURZEL)} (QGIS)"] if projekt else []) + \
         [f"  Alle Zahlen: {(ordner / 'ergebnisse' / 'kennzahlen.md').relative_to(G.WURZEL)}", ""]
    print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
