#!/usr/bin/env python3
"""Sonne über den Graten: wann die Sonne an festen Orten im Tal über die Berge kommt und dahinter verschwindet.

Aufrufe im Ordner Werkzeuge:
  python3 sonne.py horizonte     rechnet die Horizonte der Orte einmal aus dem Höhenmodell des Kartenskripts
                                 (../Plaene/Stadtplan_Skript.py, Stufe a) und schreibt horizonte.json; braucht numpy, scipy,
                                 matplotlib. Das Gelände steht fest; neu rechnen nur, wenn ein Ort dazukommt.
  python3 sonne.py tag 2026-12-21    druckt die Zeiten aller Orte an diesem Tag

Gerechnet wie im Kartenskript (Abschnitt „Sonne“), daraus stammen die Werte im Natur- und Klimaband: Lage ca. 47,4° N,
11° O, Augenhöhe 2 m über dem Gelände, Horizont je Grad Himmelsrichtung bis 20 km. Zeiten in MEZ, im Sommer MESZ."""
import os, sys, json, math, datetime as dt

HIER = os.path.dirname(os.path.abspath(__file__))
BREITE, LAENGE = 47.4, 11.0
# Orte: Name → (x, y) auf dem Stadtplan in Metern
ORTE = {"Hauptplatz": (11970, 10715), "Mönchsufer 54": (10243, 10320), "Zunftgasse 14": (11827, 10845),
        "Groppenstraße 14": (10993, 11509), "Hauptwache": (13309, 11874), "Blandovikastraße 3 und 4": (16894, 10054),
        "Fahrerlager": (14996, 12928), "MacPherson-Hof": (7973, 13760)}
DATEI = os.path.join(HIER, "horizonte.json")


def horizonte():
    import numpy as np
    skript = os.path.join(HIER, "..", "Plaene", "Stadtplan_Skript.py")
    zeilen = open(skript, encoding="utf-8").read().split("\n")
    ende = next(i for i, l in enumerate(zeilen) if l.startswith("hs = ndimage.gaussian_filter(h, 1.2)"))
    g = {}; exec("\n".join(zeilen[:ende + 1]), g)
    hs, G = g["hs"], g["G"]
    out = {}
    for name, (px, py) in ORTE.items():
        h0 = float(hs[int(round(py / G)), int(round(px / G))]) + 2.0; hor = []
        for a in range(360):
            ar = math.radians(a); best = -90.0
            for r in np.arange(100, 20000, 50.0):
                x, y = px + r * math.sin(ar), py - r * math.cos(ar)
                if not (0 <= x <= 24000 and 0 <= y <= 24000): break
                best = max(best, math.degrees(math.atan2(float(hs[int(round(y / G)), int(round(x / G))]) - h0, r)))
            hor.append(round(best, 2))
        out[name] = dict(x=px, y=py, hoehe=round(h0 - 2), horizont=hor)
    json.dump(out, open(DATEI, "w", encoding="utf-8"), ensure_ascii=False)
    print("geschrieben:", os.path.basename(DATEI), len(out), "Orte")


def sommerzeit(tag):
    def letzter_so(j, m):
        d = dt.date(j, m, 31)
        return d - dt.timedelta(days=(d.weekday() + 1) % 7)
    return letzter_so(tag.year, 3) <= tag < letzter_so(tag.year, 10)


_H = None
def zeiten(ort, tag):
    """(über den Graten, hinter den Graten) als 'H:MM' oder None, wenn die Sonne den Ort nicht erreicht."""
    global _H
    if _H is None: _H = json.load(open(DATEI, encoding="utf-8"))
    hor = _H[ort]["horizont"]
    g = 2 * math.pi / 365 * (tag.timetuple().tm_yday - 1)
    dek = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    zgl = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    phi = math.radians(BREITE); erst = letzt = None
    for m in range(0, 1440, 2):
        ha = math.radians((m - 720) / 4)
        alt = math.degrees(math.asin(math.sin(phi) * math.sin(dek) + math.cos(phi) * math.cos(dek) * math.cos(ha)))
        if alt <= -0.833: continue
        az = (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(phi) - math.tan(dek) * math.cos(phi))) + 180) % 360
        if alt > hor[int(round(az)) % 360]:
            mez = m - zgl + (15 - LAENGE) * 4 + (60 if sommerzeit(tag) else 0)
            erst = mez if erst is None else erst; letzt = mez
    f = lambda t: None if t is None else f"{int(t // 60)}:{int(t % 60):02d}"
    return f(erst), f(letzt)


def tagesgang(tag):
    """Astronomisch: Beginn der Dämmerung, Aufgang, Untergang, Ende der Dämmerung (bürgerlich), MEZ/MESZ."""
    g = 2 * math.pi / 365 * (tag.timetuple().tm_yday - 1)
    dek = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    zgl = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    phi = math.radians(BREITE); out = {}
    for name, h in (("daemmerung", -6.0), ("aufgang", -0.833)):
        x = (math.sin(math.radians(h)) - math.sin(phi) * math.sin(dek)) / (math.cos(phi) * math.cos(dek))
        ha = math.degrees(math.acos(max(-1, min(1, x)))) * 4
        mittag = 720 - zgl + (15 - LAENGE) * 4 + (60 if sommerzeit(tag) else 0)
        out[name + "_von"] = mittag - ha; out[name + "_bis"] = mittag + ha
    f = lambda t: f"{int(round(t)) // 60}:{int(round(t)) % 60:02d}"
    return dict(daemmerung=f(out["daemmerung_von"]), aufgang=f(out["aufgang_von"]), untergang=f(out["aufgang_bis"]),
                daemmerung_ende=f(out["daemmerung_bis"]), _min=out)


def zeile(tag):
    teile = []
    for ort in ORTE:
        a, b = zeiten(ort, tag)
        teile.append(f"{ort} {a}–{b}" if a else f"{ort} keine Sonne")
    return " · ".join(teile)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "horizonte": horizonte()
    elif len(a) >= 2 and a[0] == "tag": print(zeile(dt.date.fromisoformat(a[1])))
    else: print(__doc__)
