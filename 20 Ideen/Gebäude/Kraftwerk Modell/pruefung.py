"""Rechnet den Entwurf nach: Außenform wie auf der Karte, jeder Raum zu Fuß erreichbar, Technik passt zusammen."""
import numpy as np, shapely
from scipy import ndimage
from shapely.ops import unary_union
from bauteile import G, KOERPER, huelle
from innen import OG, WARTE, SAAL, SCHILDER, UG, zahlen
from plaene import schnittflaeche


def pruefen():
    fehler = 0
    def sag(ok, t): nonlocal fehler; fehler += not ok; print("ok    " if ok else "FEHLT ", t)
    A = np.concatenate([p for p, _ in huelle().f]); B = np.concatenate([k["P"] for k in KOERPER if k["g"] in ("Bau", "Dach") and k["f"] not in ("sandstein", "stein") and k["P"][:, 2].max() > .3]); sag(np.abs(A.max(0) - B.max(0)).max() < .35 and np.abs(A.min(0)[:2] - B.min(0)[:2]).max() < .6, f"Ausdehnung wie auf der Karte: {A.min(0).round(1)} bis {A.max(0).round(1)}, Modell {B.min(0).round(1)} bis {B.max(0).round(1)}")
    s, X, Y = .25, np.arange(-98, 98, .25), np.arange(-58, 60, .25); gx, gy = np.meshgrid(X, Y)
    for e, z, start in (("eg", 0, (-37, -50)), ("og", OG, (-56.2, -42)), ("warte", WARTE, (-56.2, -42)), ("saal", SAAL, (-56.2, -42))):
        boden, zu = [], []
        for k in KOERPER:
            if k["g"] in ("Baeume", "Erde", "Ausgefahren", "UG", "Schmuck", "Schmuckdach"): continue
            P = k["P"]
            if P[:, 2].min() > z + 1.9 or P[:, 2].max() < z - .1: continue
            if abs(P[:, 2].max() - z) < .06 and np.ptp(P[:, 2]) < .7: boden.append(unary_union([shapely.Polygon(P[t][:, :2]).buffer(.01) for t in k["T"] if np.ptp(P[t][:, 2]) < .01])); continue
            for h in (.5, 1.2): c = schnittflaeche(P[:, :2], k["T"], P[:, 2] - z - h); zu += [c] if c is not None else []
        frei = shapely.contains_xy(unary_union(boden), gx, gy) & ~shapely.contains_xy(unary_union(zu).buffer(.22), gx, gy); L, _ = ndimage.label(frei); nr = L[int((start[1] - Y[0]) / s), int((start[0] - X[0]) / s)]; n2 = L[int((46.2 - Y[0]) / s), int((-44 - X[0]) / s)] if e == "og" else nr; weit = ndimage.distance_transform_edt((L != nr) & (L != n2)) * s if nr else np.full(L.shape, 99.)
        sag(nr > 0, f"Ebene {e}: Startpunkt liegt frei")
        for q, t, u, v, _ in SCHILDER:
            if q == e: d = weit[int((v - Y[0]) / s), int((u - X[0]) / s)]; sag(d < (8.2 if "speicher" in t or "Holz" in t or "Kessel" in t else 3.6), f"Ebene {e}: {t} zu Fuß erreichbar") if d >= 3.6 or "-v" in __import__("sys").argv else None
    z = zahlen(); sag(z["erzeuger"] + z["speicher_mwh"] / 24 > z["spitze"], f"Wärme: {z['erzeuger']:.0f} MW Erzeuger und Speicher gegen {z['spitze']:.0f} MW Spitze"); sag(z["rechen"] < .1, f"Einlauf: {z['rechen']:.3f} m/s am Rechen, Grenze 0,1 m/s für Fische"); sag(z["kaelter_niedrig"] < 1.5, f"Fluss wird bei Niedrigwasser {z['kaelter_niedrig']:.2f} Grad kühler, Grenze 1,5 Grad"); sag(z["bunker_tage"] > 3, f"Holzvorrat {z['bunker_tage']:.1f} Tage"); print("Fehler:", fehler); return fehler
