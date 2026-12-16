"""Teil 2: Ist ein zugänglicher AED vor dem Rettungsdienst beim Patienten?

Zu Fuß und Rad: Fuß-Isochronen (Wegstrecke) um jeden öffentlichen AED. Weg = Bandmitte des kleinsten Rings, kein Ring = 3.000 m.
  Spielraum = Reichweite − Weg. Ab 0 ist der AED vor dem Rettungsdienst da. Der App-Helfer steht dabei am AED (obere Grenze).
Auto: Zeit-Isochronen (driving-car, ohne Sonderrechtsfaktor) um jeden öffentlichen AED. Fahrzeit = Bandmitte, kein Ring = zu weit.
  Vorsprung Auto = Fahrzeit RD − Entnahme − Fahrzeit AED zum Patienten. Ab 0 ist der AED vor dem Rettungsdienst da.
  Das Auto startet wie alle anderen nach der Disposition, ohne eigene Rüstzeit. Steht der Helfer h Meter vom AED entfernt,
  fährt er auch dorthin: h × Umweg ÷ v_auto.
Zustände: immer (alle öffentlichen AEDs), Werktag (tagsüber zugänglich), Nacht (um 3 Uhr zugänglich);
dazu dieselben Zustände nur für AEDs im App-Register, wenn aed.csv die Spalte in_app füllt.
"""
import numpy as np, pandas as pd
from grundlagen import ring_je_zelle, bandmitte
from gemeinsam import de, pr, wq, METER, SEKUNDEN, KEIN_RING_M


def zustaende(aed):
    oe = aed.oeffentlich == 1
    S = {"immer": oe, "tag": oe & (aed.werktag == 1), "nacht": oe & (aed.nacht == 1)}
    if (aed.in_app == 1).any():
        S |= {"app_" + k: v & (aed.in_app == 1) for k, v in list(S.items())}
    return {k: set(aed.aed_id[v]) for k, v in S.items()}


def kleinster_ring(R, ids, n):
    """Kleinster Ring je Zelle über die AEDs in ids; Zellen ohne Ring bleiben leer."""
    return R[R.id.isin(ids)].groupby("zelle").wert.min().reindex(range(n))


def rechnen(z, aed, ors, zw, E):
    orte = aed.loc[aed.oeffentlich == 1, ["aed_id", "lon", "lat"]].rename(columns={"aed_id": "id"})
    R_fuss = ring_je_zelle(z, ors.isochronen("foot-walking", orte, METER, "distance", zw / "iso_aed_fuss.gpkg"))
    R_auto = ring_je_zelle(z, ors.isochronen("driving-car", orte, SEKUNDEN, "time", zw / "iso_aed_auto.gpkg"))
    Z = zustaende(aed)
    for s, ids in Z.items():
        z[f"weg_{s}"] = bandmitte(kleinster_ring(R_fuss, ids, len(z)), METER).fillna(KEIN_RING_M).values
        z[f"auto_{s}"] = bandmitte(kleinster_ring(R_auto, ids, len(z)), SEKUNDEN).values          # Sekunden, leer = zu weit
        z[f"spielraum_laie_{s}"] = z.d_laie - z[f"weg_{s}"]
        z[f"spielraum_fuss_{s}"] = z.r_fuss - z[f"weg_{s}"]
        z[f"spielraum_rad_{s}"] = z.r_rad - z[f"weg_{s}"]
        z[f"vorsprung_auto_{s}"] = z.fahrt_rd_s - E["entnahme"] - z[f"auto_{s}"]
    z["aed_naechster"] = R_fuss[R_fuss.id.isin(Z["immer"])].sort_values("wert").drop_duplicates("zelle").set_index("zelle").id.reindex(range(len(z))).values
    return list(Z)


def rechtzeitig(b, helfer, s):
    if helfer == "auto": return b[f"vorsprung_auto_{s}"] >= 0                 # leer (kein AED in 10 min Fahrt) = nein
    feld = {"laie": "d_laie", "fuss": "r_fuss", "rad": "r_rad"}[helfer]
    return (b[f"spielraum_{helfer}_{s}"] >= 0) & (b[feld] > 0)


HELFER = [("laie", "Laie vor Ort"), ("fuss", "App-Helfer zu Fuß"), ("rad", "App-Helfer Rad"), ("auto", "App-Helfer Auto")]


def bericht(z, E, Z):
    m = z[z.im_modell]; b = m[m.ew > 0]
    L = ["## Teil 2: AED vor dem Rettungsdienst?", "",
         f"Anteil der Einwohner, bei denen ein zugänglicher AED vor dem Rettungsdienst beim Patienten wäre. App-Helfer stehen am AED (obere Grenze). "
         f"Laie: läuft sofort los, hin und zurück. Auto: ohne Sonderrechte, Start wie alle nach der Disposition. "
         f"Einwohner im Modell: {de(b.ew.sum())}.", ""]
    gruppen = [("Alle bekannten AEDs", "")] + ([("Nur AEDs im App-Register", "app_")] if "app_immer" in Z else [])
    for titel, p in gruppen:
        L += [f"### {titel}", "", "| Helfer | rund um die Uhr | Werktag | Nacht 3 Uhr |", "|---|---|---|---|"]
        for h, lab in HELFER:
            L.append(f"| {lab} | " + " | ".join(pr(b.ew[rechtzeitig(b, h, p + s)].sum() / b.ew.sum()) for s in ["immer", "tag", "nacht"]) + " |")
        L.append("")
    L += [f"### Fläche statt Einwohner", "", f"Alle {de(len(m))} Zellen im Modell, davon {de((m.ew == 0).sum())} unbewohnt (Parks, Arbeitsorte, Innenstadt). "
          "Viele Stillstände passieren an öffentlichen Orten, wo niemand wohnt.", "",
          "| Helfer | rund um die Uhr | Werktag | Nacht 3 Uhr |", "|---|---|---|---|"]
    for h, lab in HELFER:
        L.append(f"| {lab} | " + " | ".join(pr(rechtzeitig(m, h, s).mean()) for s in ["immer", "tag", "nacht"]) + " |")
    L += ["", "Weg zum nächsten AED (Median über Einwohner): " + ", ".join(f"{t} {de(wq(b[f'weg_{s}'], b.ew, .5))} m"
          for s, t in [("immer", "rund um die Uhr"), ("tag", "Werktag"), ("nacht", "Nacht")]),
          "Fahrzeit Auto zum nächsten AED (Median über Einwohner mit AED in 10 min): " + ", ".join(
              f"{t} {de(wq(b[f'auto_{s}'].dropna(), b.ew[b[f'auto_{s}'].notna()], .5))} s" for s, t in [("immer", "rund um die Uhr"), ("tag", "Werktag"), ("nacht", "Nacht")]), ""]
    # Regel für die Leitstelle
    k = lambda v: 60 * v / E["umweg"]
    L += ["## Regel für die Leitstelle", "",
          "Helfer zum AED schicken, wenn: Luftlinie Helfer bis AED + Luftlinie AED bis Patient ≤ k × (Restzeit Rettungsdienst in min − Entnahme in min)", "",
          f"- zu Fuß: k = 60 × {de(E['v_fuss'], 2)} ÷ {de(E['umweg'], 1)} = {de(k(E['v_fuss']))} m je Minute",
          f"- Rad: k = 60 × {de(E['v_rad'], 2)} ÷ {de(E['umweg'], 1)} = {de(k(E['v_rad']))} m je Minute",
          f"- Auto: k = 60 × {de(E['v_auto'], 2)} ÷ {de(E['umweg'], 1)} = {de(k(E['v_auto']))} m je Minute", "",
          "| Restzeit Rettungsdienst | max. Luftlinie zu Fuß | max. Luftlinie Rad | max. Luftlinie Auto |", "|---|---|---|---|"]
    for t in [1, 2, 3, 4, 5, 6, 8, 10]:
        L.append(f"| {t} min | {de((t * 60 - E['entnahme']) * E['v_fuss'] / E['umweg'])} m | {de((t * 60 - E['entnahme']) * E['v_rad'] / E['umweg'])} m | {de((t * 60 - E['entnahme']) * E['v_auto'] / E['umweg'])} m |")
    L += ["", f"Wie oft geht die Regel heute auf? Helfer steht h Meter Luftlinie vom AED entfernt (Weg = h × {de(E['umweg'], 1)}).", "",
          "| Helfer | Abstand Helfer bis AED | Werktag | Nacht 3 Uhr | rund um die Uhr |", "|---|---|---|---|---|"]
    for name, fld, sp in [("zu Fuß", "r_fuss", "fuss"), ("Rad", "r_rad", "rad")]:
        for h in [0, 100, 200, 300]:
            L.append(f"| {name} | {h} m | " + " | ".join(pr(b.ew[(b[f"spielraum_{sp}_{s}"] >= h * E["umweg"]) & (b[fld] > 0)].sum() / b.ew.sum())
                                                   for s in ["tag", "nacht", "immer"]) + " |")
    for h in [0, 100, 200, 300]:                    # Auto: fährt auch zum AED, h × Umweg ÷ v_auto
        L.append(f"| Auto | {h} m | " + " | ".join(pr(b.ew[b[f"vorsprung_auto_{s}"] >= h * E["umweg"] / E["v_auto"]].sum() / b.ew.sum())
                                                 for s in ["tag", "nacht", "immer"]) + " |")
    L += ["", f"Anfahrt des Rettungsdienstes (Median über Einwohner): {de(wq(b.fahrt_rd_s / 60, b.ew, .5), 1)} min", ""]
    return L
