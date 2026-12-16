"""Risikokennziffer je Stadtteil: RKZ = EW × SH, je Achse 5 Klassen.

EW (Eintrittswahrscheinlichkeit): erwartete Stillstände mit schockbarem Rhythmus je 10.000 Einwohner und Jahr,
    aus der Altersstruktur (Zensus) und den Reanimationen je Altersgruppe (Reanimationsregister).
    Klassengrenzen bei 85 / 95 / 105 / 115 % des Bundesmittels.
SH (Schadenshöhe): Minuten vom Notruf bis zum Eintreffen des ersten Defibrillators am Patienten, durch Rettungsdienst oder, wenn schneller, öffentlichen AED.
    Klassen in 2-min-Schritten um den Wert, bei dem der Rettungsdienst die Hilfsfrist gerade einhält
    (Hilfsfrist + Zugang).
Fahrzeiten: Modellzeiten aus Teil 1, per Quantilabgleich an die reale Zeitverteilung angepasst, wenn fahrzeiten_ist.csv vorliegt.
Dazu die Sterbewahrscheinlichkeit S(t) = S0 × [p_Laien·(1−r_mit)^t + (1−p_Laien)·(1−r_ohne)^t] und die Wirkung von Maßnahmen.
"""
import numpy as np, pandas as pd
from grundlagen import ALTER, lies_csv
from gemeinsam import de

GRP = {"unter60": ALTER[:6], "60": ["a60bis69"], "70": ["a70bis79"], "80": ["a80undaelter"]}
RKZ_STUFEN = [(1, 4, "gering"), (5, 8, "mäßig"), (9, 12, "mittel"), (15, 16, "erhöht"), (20, 25, "hoch")]


def rechnen(z, E, erg3, ordner, helfer="fuss"):
    """helfer = "fuss" (App-Helfer zu Fuß) oder "auto" (App-Helfer mit Auto, fährt auch zum AED). Spalten mit Auto enden auf _auto."""
    P = E; auto = helfer == "auto"; nach = "_auto" if auto else ""
    x = z[z.im_modell & (z.ew > 0)].copy()
    inz = {k: P["reanimationen"] / 1e5 * P[f"anteil_{k}"] / (P[f"bund_{k}"] / P["bund_gesamt"]) for k in GRP}
    # Quantilabgleich der Fahrzeiten (einwohnergewichtet)
    x["a_plan"] = x.fahrt_nav / P["sonderrechtsfaktor"]
    ist = ordner / "fahrzeiten_ist.csv"
    if ist.exists():
        r = lies_csv(ist); rt = np.r_[0, r.sekunden.values / 60]; rp = np.r_[0, r.anteil.values]
        o = np.argsort(x.a_plan.values, kind="stable"); cw = np.cumsum(x.ew.values[o]); u = (cw - x.ew.values[o] / 2) / cw[-1]
        a = np.empty(len(x)); a[o] = np.interp(u, rp, rt); x["a_ist"] = a
    else:
        x["a_ist"] = x.a_plan
    # Eintrittswahrscheinlichkeit
    summe = x[ALTER].sum(axis=1)
    f = sum(x[GRP[k]].sum(axis=1) * inz[k] for k in GRP)
    f = (f * x.ew / summe).where(summe > 0)
    st_mittel = f.groupby(x.stadtteil).sum() / x.ew.where(f.notna()).groupby(x.stadtteil).sum()
    x["faelle"] = f.fillna(x.stadtteil.map(st_mittel) * x.ew).fillna(f.sum() / x.ew.where(f.notna()).sum() * x.ew) * P["schockbar"]
    # Zeit bis zur Defibrillation
    S = lambda t: P["s0"] * (P["laien"] * (1 - P["r_mit"]) ** t + (1 - P["laien"]) * (1 - P["r_ohne"]) ** t)
    fest = P["dispo"] + P["zugang"]
    if auto:            # w = Fahrzeit AED bis Patient in s, leer = kein AED in 10 min Fahrt
        ta = lambda w: fest + P["entnahme"] / 60 + P["abstand_helfer"] * P["umweg"] / (P["v_auto"] * 60) + w / 60
        wt, wn = x.auto_tag.fillna(np.inf).values, x.auto_nacht.fillna(np.inf).values
        e3 = erg3["auto"]
        wA, wB = (e3[v]["weg"].reindex(x.index).fillna(np.inf).values for v in "AB")
    else:
        ta = lambda w: fest + P["entnahme"] / 60 + (P["abstand_helfer"] * P["umweg"] + w) / (P["v_fuss"] * 60)
        wt, wn = x.weg_tag.values, x.weg_nacht.values
        wA, wB = erg3["A"]["weg"].reindex(x.index).values, erg3["B"]["weg"].reindex(x.index).values
    o2 = np.argsort(x.a_ist.values); c2 = np.cumsum(x.ew.values[o2])
    faktor_ziel = P["hilfsfrist_anfahrt"] / x.a_ist.values[o2][np.searchsorted(c2, P["ziel_anteil"] * c2[-1])]
    w = P["anteil_werktag"]
    def t_eff(anf, w_tag, w_nacht):
        tr = fest + anf
        return w * np.minimum(tr, ta(w_tag)) + (1 - w) * np.minimum(tr, ta(w_nacht))
    def schaden(anf, w_tag, w_nacht):
        tr = fest + anf
        return w * (1 - S(np.minimum(tr, ta(w_tag)))) + (1 - w) * (1 - S(np.minimum(tr, ta(w_nacht))))
    a = x.a_ist.values
    x["risiko"] = x.faelle * schaden(a, wt, wn)
    x["risiko_plan"] = x.faelle * schaden(x.a_plan.values, wt, wn)
    x["risiko_ohne_aed"] = x.faelle * (1 - S(fest + a))
    x["risiko_saeulen_a"] = x.faelle * schaden(a, np.minimum(wt, wA), np.minimum(wn, wA))
    x["risiko_saeulen_b"] = x.faelle * schaden(a, np.minimum(wt, wB), np.minimum(wn, wB))
    x["risiko_rd_ziel"] = x.faelle * schaden(a * faktor_ziel, wt, wn)
    x["aed_zuerst"] = w * (ta(wt) < fest + a) + (1 - w) * (ta(wn) < fest + a)
    TV = {"ohne_aed": fest + a, "heute": t_eff(a, wt, wn), "saeulen_a": t_eff(a, np.minimum(wt, wA), np.minimum(wn, wA)),
          "saeulen_b": t_eff(a, np.minimum(wt, wB), np.minimum(wn, wB)), "rd_ziel": t_eff(a * faktor_ziel, wt, wn)}
    # Klassen
    e_bund = P["reanimationen"] / 1e5 * P["schockbar"] * 1e4
    grenz_e = [round(e_bund * k, 2) for k in (0.85, 0.95, 1.05, 1.15)]
    t_hf = P["dispo"] + P["hilfsfrist_anfahrt"] + P["zugang"]
    grenz_s = [round(t_hf + d, 1) for d in (-2, 0, 2, 4)]
    stufe = lambda v, G: int(np.digitize(v, G) + 1)
    x["aed_zuerst_ew"] = x.aed_zuerst * x.ew
    s = x.groupby("stadtteil").agg(ew=("ew", "sum"), faelle=("faelle", "sum"), risiko=("risiko", "sum"), risiko_plan=("risiko_plan", "sum"),
                                   risiko_ohne_aed=("risiko_ohne_aed", "sum"), risiko_saeulen_a=("risiko_saeulen_a", "sum"),
                                   risiko_saeulen_b=("risiko_saeulen_b", "sum"), risiko_rd_ziel=("risiko_rd_ziel", "sum"), aed_zuerst_ew=("aed_zuerst_ew", "sum"))
    mF, mR = s.faelle.sum() / s.ew.sum(), s.risiko.sum() / s.ew.sum()
    s["risiko_rel"] = (s.risiko / s.ew) / mR
    s["risiko_rel_plan"] = (s.risiko_plan / s.ew) / (s.risiko_plan.sum() / s.ew.sum())
    s["faktor_alter"] = (s.faelle / s.ew) / mF
    s["faktor_zeit"] = (s.risiko / s.faelle) / (s.risiko.sum() / s.faelle.sum())
    s["aed_zuerst_pct"] = s.aed_zuerst_ew / s.ew * 100
    s["aed_wirkung"] = s.risiko_ohne_aed - s.risiko
    for k in ["ohne_aed", "saeulen_a", "saeulen_b", "rd_ziel"]: s["rel_" + k] = (s["risiko_" + k] / s.ew) / mR
    s["e_rate"] = s.faelle / s.ew * 1e4; s["e_klasse"] = s.e_rate.map(lambda v: stufe(v, grenz_e))
    x["e_klasse"] = x.stadtteil.map(s.e_klasse).fillna(stufe(mF * 1e4, grenz_e)).astype(int)
    for k, tv in TV.items():
        x["t_" + k] = tv; x["s_" + k] = np.digitize(tv, grenz_s) + 1; x["rkz_" + k] = x.e_klasse * x["s_" + k]
        tm = (x["t_" + k] * x.ew).groupby(x.stadtteil).sum() / x.ew.groupby(x.stadtteil).sum()
        s["t_" + k] = tm; s["s_" + k] = tm.map(lambda v: stufe(v, grenz_s)); s["rkz_" + k] = s.e_klasse * s["s_" + k]
    rkz_stufe = lambda v: next((t for lo, hi, t in RKZ_STUFEN if lo <= v <= hi), "")
    s["rkz_stufe"] = s.rkz_heute.map(rkz_stufe); x["rkz_stufe"] = x.rkz_heute.map(rkz_stufe)
    VS = {"heutiges AED-Netz (gegenüber nur Rettungsdienst)": ("ohne_aed", "heute"), "Säulen A": ("heute", "saeulen_a"),
          "Säulen B": ("heute", "saeulen_b"), f"Rettungsdienst-Ziel {de(100 * P['ziel_anteil'])} %": ("heute", "rd_ziel")}
    verschieb = {k: int(x.ew[x["s_" + b2] < x["s_" + a2]].sum()) for k, (a2, b2) in VS.items()}
    for c in ["a_ist", "faelle", "risiko", "t_heute", "s_heute", "e_klasse", "rkz_heute", "rkz_stufe", "aed_zuerst"]: z[c + nach] = x[c].reindex(z.index)
    return dict(helfer=helfer, s=s.drop(columns="aed_zuerst_ew"), x=x, mR=mR, inz=inz, e_bund=e_bund, grenz_e=grenz_e, t_hf=t_hf, grenz_s=grenz_s,
                verschieb=verschieb, ist=ist.exists())


def bericht(R, E):
    s, x = R["s"], R["x"]
    auto = R["helfer"] == "auto"
    L = ["## Risikokennziffer" + (" mit Auto" if auto else ""), "",
         (f"App-Helfer mit Auto statt zu Fuß: fährt {de(E['abstand_helfer'])} m × Umweg zum AED und dann zum Patienten (Zeit-Isochronen). "
          "Säulen A und B: die Auto-Varianten aus Teil 3." if auto else
          f"App-Helfer zu Fuß, {de(E['abstand_helfer'])} m vom AED entfernt."), "",
         "Risiko = Eintrittswahrscheinlichkeit (erwartete Stillstände mit schockbarem Rhythmus pro Jahr) × Sterbewahrscheinlichkeit.",
         ("Fahrzeiten per Quantilabgleich an die reale Verteilung (fahrzeiten_ist.csv) angepasst." if R["ist"] else
          "Keine fahrzeiten_ist.csv: gerechnet mit den Modellzeiten aus Teil 1, die eher zu kurz sind."), "",
         "Reanimationen je 100.000 Einwohner und Jahr nach Alter: " + ", ".join(f"{k}: {de(v * 1e5, 1)}" for k, v in R["inz"].items()), "",
         f"- Einwohner: {de(x.ew.sum())}; erwartete Stillstände mit schockbarem Rhythmus: {de(x.faelle.sum(), 1)} pro Jahr",
         f"- erwartete Todesfälle (heutiges AED-Netz): {de(x.risiko.sum(), 1)} pro Jahr; mit Modellzeiten: {de(x.risiko_plan.sum(), 1)}",
         f"- Mittel: {de(R['mR'] * 1e5, 1)} Todesfälle je 100.000 Einwohner und Jahr",
         f"- vermiedene Todesfälle pro Jahr gegenüber „nur Rettungsdienst“: heutiges AED-Netz {de(s.aed_wirkung.sum(), 2)}; zusätzlich Säulen A "
         f"{de(s.risiko.sum() - s.risiko_saeulen_a.sum(), 2)}, Säulen B {de(s.risiko.sum() - s.risiko_saeulen_b.sum(), 2)}, "
         f"Rettungsdienst-Ziel {de(s.risiko.sum() - s.risiko_rd_ziel.sum(), 2)}", "",
         f"EW-Klassen, Stillstände je 10.000 Einwohner und Jahr (Bundesmittel {de(R['e_bund'], 2)}): " + " · ".join(f"{i + 1} bis {de(g, 2)}" for i, g in enumerate(R["grenz_e"])) + " · 5 darüber",
         f"SH-Klassen, Minuten bis zur ersten Defibrillation (Hilfsfrist gerade eingehalten = {de(R['t_hf'], 1)} min): " + " · ".join(f"{i + 1} bis {de(g, 1)}" for i, g in enumerate(R["grenz_s"])) + " · 5 darüber",
         "Stufen: 1–4 gering · 5–8 mäßig · 9–12 mittel · 15–16 erhöht · 20–25 hoch", "",
         "Einwohner, deren SH-Klasse durch die Maßnahme um mindestens eine Stufe sinkt: " + "; ".join(f"{k}: {de(v)}" for k, v in R["verschieb"].items()), "",
         "| Stadtteil | Einwohner | EW je 10.000 | EW-Klasse | Zeit bis Defi | SH-Klasse | RKZ | Stufe | AED zuerst | ohne AED | Säulen A | Säulen B | RD-Ziel |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in s[s.ew >= 300].sort_values(["rkz_heute", "risiko_rel"], ascending=False).iterrows():
        L.append(f"| {n} | {de(r.ew)} | {de(r.e_rate, 2)} | {int(r.e_klasse)} | {de(r.t_heute, 1)} min | {int(r.s_heute)} | {int(r.rkz_heute)} | {r.rkz_stufe} | "
                 f"{de(r.aed_zuerst_pct, 1)} % | {int(r.rkz_ohne_aed)} | {int(r.rkz_saeulen_a)} | {int(r.rkz_saeulen_b)} | {int(r.rkz_rd_ziel)} |")
    return L + [""]
