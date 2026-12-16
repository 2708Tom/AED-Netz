"""Teil 3: Wo sollten neue, rund um die Uhr zugängliche AED-Säulen stehen?

Frage: Wo bringt eine neue Säule nachts die meisten Einwohner zusätzlich in Reichweite eines App-Helfers zu Fuß?
Bedarf: bewohnte Zellen, in denen nachts kein AED vor dem Rettungsdienst da ist, obwohl es möglich wäre (Reichweite > 0).
Mögliche Standorte: die Mittelpunkte dieser Zellen.
Auswahl (Greedy, Ganter et al. 2025): Runde für Runde die Säule, die die meisten noch unversorgten Einwohner erreicht.
  Erreicht heißt: Die Säule liegt im Prüttingkreis der Zelle, Radius = Reichweite zu Fuß ÷ Umwegfaktor (Prütting 2016).
  Gleichstand: mehr noch unversorgte Einwohner insgesamt, dann die erste Zelle.
Variante A zählt alle Bedarfszellen, Variante B nur die, in denen der Rettungsdienst die Hilfsfrist überschreitet.
Prüfung: Fuß-Isochronen um die gewählten Säulen. Zeitgewinn = Spielraum ÷ Gehgeschwindigkeit.
Mit Auto dasselbe: Bedarf, wo nachts kein Auto-Helfer vor dem Rettungsdienst ist, Prüttingkreis mit Reichweite Auto, Prüfung mit Zeit-Isochronen.
"""
import numpy as np, pandas as pd, shapely
from grundlagen import ring_je_zelle, bandmitte
from gemeinsam import de, pr, wq, METER, SEKUNDEN, KEIN_RING_M


def auswahl(b, offen, anzahl, umweg, reichweite):
    """Prüttingkreise als Puffer mit 5 Segmenten je Viertelkreis, wie der Puffer in QGIS."""
    ew = b.ew.values.astype(float)
    pkt = shapely.points(b.ux.values, b.uy.values)
    kreis = shapely.buffer(pkt, (reichweite / umweg).values, quad_segs=5)
    i, j = shapely.STRtree(pkt).query(kreis, predicate="contains")           # Standort j liegt im Prüttingkreis der Zelle i
    o = np.lexsort((j, i)); i, j = i[o], j[o]
    deckt = np.split(j, np.searchsorted(i, np.arange(1, len(b))))
    alle = np.ones(len(b), bool); runden = []
    for r in range(1, anzahl + 1):
        nutzen, gesamt = np.zeros(len(b)), np.zeros(len(b))
        for i in np.flatnonzero(offen): nutzen[deckt[i]] += ew[i]
        for i in np.flatnonzero(alle): gesamt[deckt[i]] += ew[i]
        if nutzen.max() <= 0: break
        kand = np.flatnonzero(nutzen == nutzen.max()); best = int(kand[np.argmax(gesamt[kand])])
        neu = [i for i in np.flatnonzero(offen) if best in deckt[i]]
        offen[neu] = False; alle[[i for i in np.flatnonzero(alle) if best in deckt[i]]] = False
        runden.append(dict(runde=r, zelle=b.index[best], nutzen_ew=int(nutzen[best]), zellen_neu=len(neu)))
    return pd.DataFrame(runden)


def rechnen(z, ors, zw, E):
    """Teil 3 zu Fuß (erg) und mit Auto (erg["auto"]), je Variante A und B."""
    erg = rechnen_helfer(z, ors, zw, E, "fuss")
    erg["auto"] = rechnen_helfer(z, ors, zw, E, "auto")
    return erg


def rechnen_helfer(z, ors, zw, E, helfer):
    b = z[z.im_modell & (z.ew > 0)]
    auto = helfer == "auto"; r = b.r_auto if auto else b.r_fuss; nach = "_auto" if auto else ""
    hf = b.fahrt_rd_s <= E["hilfsfrist_anfahrt"] * 60 + 1e-6
    heute = (b.vorsprung_auto_nacht >= 0) if auto else (b.spielraum_fuss_nacht >= 0) & (b.r_fuss > 0)
    bedarf = (r > 0) & ~heute
    B = b[bedarf]
    erg = {"hf": hf, "heute": heute, "bedarf": bedarf}
    for v in "AB":
        offen = np.ones(len(B), bool) if v == "A" else ~hf[bedarf].values
        S = auswahl(B, offen, int(E["saeulen"]), E["umweg"], r[bedarf])
        S = S.join(z[["zell_id", "lon", "lat", "ux", "uy", "stadtteil"]], on="zelle")
        S["id"] = S.runde
        if auto:            # Prüfung mit Zeit-Isochronen: Fahrzeit Säule zum Patienten in s
            iso = ors.isochronen("driving-car", S[["id", "lon", "lat"]], SEKUNDEN, "time", zw / f"iso_saeulen_{v}_auto.gpkg")
            R = ring_je_zelle(b.reset_index(drop=True), iso)
            weg = pd.DataFrame({j: bandmitte(R[R.id == j].set_index("zelle").wert.reindex(range(len(b))), SEKUNDEN).values
                                for j in S.id}, index=b.index)
            gewinn = (b.fahrt_rd_s.values[:, None] - E["entnahme"] - weg.fillna(np.inf).values) / 60
        else:
            iso = ors.isochronen("foot-walking", S[["id", "lon", "lat"]], METER, "distance", zw / f"iso_saeulen_{v}.gpkg")
            R = ring_je_zelle(b.reset_index(drop=True), iso)
            weg = pd.DataFrame({j: bandmitte(R[R.id == j].set_index("zelle").wert.reindex(range(len(b))), METER).fillna(KEIN_RING_M).values
                                for j in S.id}, index=b.index)
            gewinn = (b.r_fuss.values[:, None] - weg.values) / E["v_fuss"] / 60
        gewinn = np.where(r.values[:, None] > 0, gewinn, -99)
        beste = gewinn.max(1); neu = bedarf.values & (beste >= 0)
        # Schätzung mit Prüttingkreis (Luftlinie × Umweg), zum Vergleich
        d = np.hypot(b.ux.values[:, None] - S.ux.values[None], b.uy.values[:, None] - S.uy.values[None])
        neu_pr = bedarf.values & ((r.values[:, None] - E["umweg"] * d).max(1) >= 0) & (r.values > 0)
        erg[v] = dict(S=S, neu=pd.Series(neu, b.index), gewinn=pd.Series(np.where(neu, beste, np.nan), b.index),
                      saeule=pd.Series(np.where(neu, S.runde.values[gewinn.argmax(1)], 0), b.index), neu_pr=pd.Series(neu_pr, b.index),
                      weg=weg.min(1))
        z[f"saeule_{v.lower()}{nach}"] = erg[v]["saeule"].reindex(z.index).replace(0, np.nan)
        z[f"zeitgewinn_{v.lower()}{nach}"] = erg[v]["gewinn"].reindex(z.index)
    return erg


def bericht(z, E, erg):
    return bericht_helfer(z, E, erg, "fuss") + bericht_helfer(z, E, erg["auto"], "auto")


def bericht_helfer(z, E, erg, helfer):
    auto = helfer == "auto"
    b = z[z.im_modell & (z.ew > 0)]; ew = b.ew; EW = ew.sum(); hf, heute = erg["hf"], erg["heute"]
    zeile = lambda lab, m: f"| {lab} | {de(ew[m].sum())} | {pr(ew[m].sum() / EW)} |"
    med = lambda g, m: wq(g[m], ew[m], .5) if ew[m].sum() else float("nan")
    mit = lambda g, m: (g[m] * ew[m]).sum() / ew[m].sum() if ew[m].sum() else float("nan")
    gh = (b.vorsprung_auto_nacht / 60) if auto else (b.spielraum_fuss_nacht / E["v_fuss"] / 60)
    if auto:
        L = ["## Teil 3 mit Auto: Neue AED-Säulen rund um die Uhr", "",
             f"Nachts, App-Helfer mit Auto, steht am AED, nur rund um die Uhr zugängliche AEDs. Hilfsfrist im Modell: Anfahrt bis {de(E['hilfsfrist_anfahrt'])} min. "
             f"Auswahl mit Prüttingkreis, Radius = Reichweite Auto ÷ Umwegfaktor; Prüfung mit Zeit-Isochronen (driving-car). "
             f"Zeitgewinn = Anfahrt Rettungsdienst − (Entnahme + Fahrzeit Säule bis Patient).", ""]
    else:
        L = ["## Teil 3: Neue AED-Säulen rund um die Uhr", "",
             f"Nachts, App-Helfer zu Fuß, nur rund um die Uhr zugängliche AEDs. Hilfsfrist im Modell: Anfahrt bis {de(E['hilfsfrist_anfahrt'])} min. "
             f"Zeitgewinn = Anfahrt Rettungsdienst − (Entnahme + Weg ÷ Gehgeschwindigkeit).", ""]
    L += ["### Ausgangslage nachts", "", "| Gruppe | Einwohner | Anteil |", "|---|---|---|",
         zeile("Rettungsdienst in der Hilfsfrist", hf), zeile("davon AED trotzdem schneller", hf & heute), zeile("Hilfsfrist überschritten", ~hf),
         zeile("davon AED schneller", ~hf & heute), zeile("davon Lücke (kein AED schneller)", ~hf & ~heute), zeile("AED schneller als Rettungsdienst", heute), "",
         f"Zeitgewinn heute, wo der AED schneller ist: Median {de(med(gh, heute), 1)} min, Mittel {de(mit(gh, heute), 1)} min.", ""]
    for v, ziel in [("A", "größter Nutzen, alle Einwohner zählen"), ("B", "Lücken der Hilfsfrist, nur Einwohner mit Anfahrt über der Hilfsfrist")]:
        o = erg[v]; n, g, s = o["neu"], o["gewinn"], o["saeule"]
        L += [f"### Variante {v}{' mit Auto' if auto else ''}: {ziel}", "", "| Säule | Stadtteil | Auswahl: Einwohner neu (Prüttingkreis) | Einwohner neu (Isochrone) | Zeitgewinn Median | Zeitgewinn Mittel | davon außerhalb Hilfsfrist |",
              "|---|---|---|---|---|---|---|"]
        for r in o["S"].itertuples():
            m = n & (s == r.runde)
            L.append(f"| {r.runde} | {r.stadtteil} | {de(r.nutzen_ew)} | {de(ew[m].sum())} | {de(med(g, m), 1)} min | {de(mit(g, m), 1)} min | {de(ew[m & ~hf].sum())} |")
        L += ["", f"- Neu versorgt: {de(ew[n].sum())} Einwohner (Schätzung mit Prüttingkreisen: {de(ew[o['neu_pr']].sum())})",
              f"- AED nachts schneller als Rettungsdienst: {pr(ew[heute].sum() / EW)} auf {pr((ew[heute].sum() + ew[n].sum()) / EW)}",
              f"- Lücke der Hilfsfrist: {de(ew[~hf & ~heute].sum())} auf {de(ew[~hf & ~heute & ~n].sum())} Einwohner",
              f"- Zeitgewinn der neu Versorgten: Median {de(med(g, n), 1)} min, Mittel {de(mit(g, n), 1)} min; davon außerhalb der Hilfsfrist {de(ew[n & ~hf].sum())} Einwohner, Median {de(med(g, n & ~hf), 1)} min", ""]
    return L
