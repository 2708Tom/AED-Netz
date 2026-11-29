"""Teil 1: Fahrzeit des Rettungsdienstes je Zelle und Reichweite der Helfenden.

Alle starten gleich: Rettungsdienst, Laie und App-Helfende brechen nach der Disposition auf (dispo), alle brauchen am Ende
denselben Zugang zum Patienten. Beides hebt sich auf. Übrig bleibt: Helfende haben die Fahrzeit des Rettungsdienstes
minus Entnahme zur Verfügung. Reichweite = (Fahrzeit RD − Entnahme) × Tempo.
Der Laie vor Ort läuft sofort los (Vorsprung = dispo) und muss hin und zurück.
"""
import numpy as np, pandas as pd
from grundlagen import ring_je_zelle

MINUTEN = list(range(1, 16))                       # Isochronen um die Wachen: 1 bis 15 min


def fahrzeiten(z, wachen, ors, zw):
    """fahrt_nav = Navigationszeit (min, ohne Sonderrechte): Bandmitte der kleinsten Isochrone einer Wache.
    Bewohnte Zellen ohne Isochrone (Lücken, über 15 min) bekommen die Zeit aus der ORS-Matrix,
    unbewohnte ohne Isochrone (Wasser, Wald) fallen aus dem Modell."""
    iso = ors.isochronen("driving-car", wachen, [m * 60 for m in MINUTEN], "time", zw / "iso_wachen.gpkg")
    r = ring_je_zelle(z, iso).groupby("zelle").wert.min()
    z["fahrt_nav"] = (r / 60 - 0.5).reindex(z.index)
    luecke = z.fahrt_nav.isna() & (z.ew > 0)
    if luecke.any():
        t = ors.matrix("driving-car", wachen, z.loc[luecke, ["zell_id", "lon", "lat"]].rename(columns={"zell_id": "id"}), zw / "matrix_luecken.csv")
        z.loc[luecke, "fahrt_nav"] = z.loc[luecke, "zell_id"].map(t).values / 60
    z["im_modell"] = z.fahrt_nav.notna()
    return int(luecke.sum())


def reichweiten(z, E):
    z["fahrt_rd_s"] = z.fahrt_nav / E["sonderrechtsfaktor"] * 60
    z["t_rd_min"] = E["dispo"] + z.fahrt_nav / E["sonderrechtsfaktor"] + E["zugang"]
    z["r_fuss"] = ((z.fahrt_rd_s - E["entnahme"]) * E["v_fuss"]).clip(lower=0)
    z["r_rad"] = ((z.fahrt_rd_s - E["entnahme"]) * E["v_rad"]).clip(lower=0)
    z["d_laie"] = ((z.fahrt_rd_s + E["dispo"] * 60 - E["entnahme"]) * E["v_fuss"] / 2).clip(lower=0)


def wq(v, w, q):
    """Einwohnergewichtetes Quantil."""
    v, w = np.asarray(v, float), np.asarray(w, float); o = np.argsort(v); cw = np.cumsum(w[o]) / w.sum()
    return float(v[o][np.searchsorted(cw, q)])


de = lambda x, d=0: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
pr = lambda x, d=1: de(100 * x, d) + " %"


def bericht(z, E, luecken, st):
    m = z[z.im_modell & (z.ew > 0)]
    L = ["## Teil 1: Fahrzeit des Rettungsdienstes und Reichweite der Helfenden", "",
         f"Bewohnte Zellen im Modell: {de(len(m))}, Einwohner: {de(m.ew.sum())}. Zellen ohne Isochrone mit Zeit aus der Matrix: {luecken}.", "",
         "| Größe | Median | 10. Perzentil | 90. Perzentil |", "|---|---|---|---|"]
    for f, lab, u in [("t_rd_min", "Eintreffzeit Rettungsdienst beim Patienten", "min"), ("d_laie", "Grenzentfernung Laie (hin und zurück)", "m"),
                      ("r_fuss", "Reichweite App-Helfer zu Fuß", "m"), ("r_rad", "Reichweite App-Helfer Rad", "m")]:
        d = 1 if u == "min" else 0
        L.append(f"| {lab} | " + " | ".join(f"{de(wq(m[f], m.ew, q), d)} {u}" for q in (.5, .1, .9)) + " |")
    hf = m.fahrt_nav / E["sonderrechtsfaktor"] <= E["hilfsfrist_anfahrt"]
    L += ["", f"Anfahrt bis {de(E['hilfsfrist_anfahrt'])} min: {pr(hf.mean())} der bewohnten Zellen, {pr(m.ew[hf].sum() / m.ew.sum())} der Einwohner. "
          "Mit dem Bedarfsplan vergleichen, um den Sonderrechtsfaktor zu prüfen.", "",
          "Anteil der Einwohner, bei denen ein AED in dieser Entfernung noch vor dem Rettungsdienst wäre:", "",
          "| Entfernung | Laie (hin und zurück) | App zu Fuß | App Rad |", "|---|---|---|---|"]
    for s in [50, 100, 150, 200, 300, 500, 1000]:
        L.append(f"| {s} m | " + " | ".join(pr(m.ew[m[f] >= s].sum() / m.ew.sum(), 0) for f in ["d_laie", "r_fuss", "r_rad"]) + " |")
    if st is not None:
        L += ["", "### Je Stadtteil (Median über Einwohner)", "",
              "| Stadtteil | Einwohner | Eintreffzeit RD | Grenzentfernung Laie | Reichweite zu Fuß | Reichweite Rad | RD über Hilfsfrist |", "|---|---|---|---|---|---|---|"]
        zeilen = [(n, g) for n, g in m.dropna(subset=["stadtteil"]).groupby("stadtteil")]
        for n, g in sorted(zeilen, key=lambda t: -wq(t[1].d_laie, t[1].ew, .5)):
            ueber = g.fahrt_nav / E["sonderrechtsfaktor"] > E["hilfsfrist_anfahrt"]
            L.append(f"| {n} | {de(g.ew.sum())} | {de(wq(g.t_rd_min, g.ew, .5), 1)} min | {de(wq(g.d_laie, g.ew, .5))} m | {de(wq(g.r_fuss, g.ew, .5))} m | "
                     f"{de(wq(g.r_rad, g.ew, .5))} m | {pr(g.ew[ueber].sum() / g.ew.sum(), 0)} |")
    return L + [""]
