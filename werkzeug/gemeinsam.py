"""Was mehrere Teile brauchen: Zahlenformat, gewichtetes Quantil und die Ringstufen der Isochronen."""
import numpy as np

METER = [50, 100, 200, 300, 400, 500, 750, 1000, 1500, 2500]            # Fuß-Isochronen um AEDs und Säulen
SEKUNDEN = [30, 60, 90, 120, 180, 240, 300, 360, 480, 600]              # Auto-Isochronen um AEDs und Säulen
KEIN_RING_M = 3000                                                       # Zelle ohne Fuß-Ring: Weg = 3.000 m


def wq(v, w, q):
    """Einwohnergewichtetes Quantil."""
    v, w = np.asarray(v, float), np.asarray(w, float); o = np.argsort(v); cw = np.cumsum(w[o]) / w.sum()
    return float(v[o][np.searchsorted(cw, q)])


de = lambda x, d=0: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
pr = lambda x, d=1: de(100 * x, d) + " %"
