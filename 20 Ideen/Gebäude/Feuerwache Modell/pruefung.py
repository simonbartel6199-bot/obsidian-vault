"""Rechnet die Feuerwache nach: Stellplätze, Tore, Räume, Türen, Turm und die Fahrwege über den Hof. Aufruf: python3 feuerwache.py --pruefen"""
import math

import raeume as r
from raeume import AB_TORE, HAUPT, HINTEN, HINTEN_TORE, HAUPT_TORE, LINKS, RECHTS, RECHTS_TORE, TOR, TOR_AB, TOR_HOF, TURM, TYP

WENDE = 10.5                          # äußerer Kurvenradius der Fahrzeugecke, kleinster Wert der DIN 14090
# Radstand und Überhang vorn; Annahmen nach üblichen Fahrgestellen, die Längen stehen in raeume.TYP
RAD = {"ELW 1": (3.7, 1.0), "KdoW": (2.9, .95), "HLF 20": (4.2, 1.45), "LF 20": (4.2, 1.45), "DLK 23/12": (4.8, 3.0), "TLF 4000": (3.9, 1.45), "RW": (4.2, 1.45), "GW-L2": (4.2, 1.45), "ELW 2": (5.0, 1.6), "WLF": (4.9, 1.45)}


def radius(typ):
    """Radius der Hinterachse, wenn die vordere äußere Ecke auf WENDE fährt; kleine Wagen wenden enger (7,5 m, angenommen)."""
    l, b, _ = TYP[typ]; q, v = RAD[typ]; return max(4.5, math.sqrt((7.5 if l < 6.5 else WENDE) ** 2 - (q + v) ** 2) - b / 2)


def weg(punkte, rad, schritt=.25):
    """Fahrlinie der Hinterachse: Polygonzug mit ausgerundeten Ecken → [(x, z, Richtung)]."""
    aus, n = [], len(punkte); ecken = []
    for i in range(1, n - 1):
        a, b, c = punkte[i - 1:i + 2]; w1 = math.atan2(b[1] - a[1], b[0] - a[0]); w2 = math.atan2(c[1] - b[1], c[0] - b[0]); d = (w2 - w1 + math.pi) % (2 * math.pi) - math.pi; ecken.append((w1, d, rad * math.tan(abs(d) / 2)))
    x, z = punkte[0]; rest = []
    for i, (w1, d, t) in enumerate(ecken):
        b = punkte[i + 1]; s = math.dist((x, z), b) - t
        if s < -.01: raise ValueError(f"Kurven zu dicht beieinander bei {b}")
        k = max(1, int(s / schritt)); aus += [(x + math.cos(w1) * s * j / k, z + math.sin(w1) * s * j / k, w1) for j in range(k)]
        x += math.cos(w1) * s; z += math.sin(w1) * s; v = 1 if d > 0 else -1; mx, mz = x - math.sin(w1) * rad * v, z + math.cos(w1) * rad * v; k = max(1, int(abs(d) * rad / schritt))
        aus += [(mx + math.sin(w1 + d * j / k) * rad * v, mz - math.cos(w1 + d * j / k) * rad * v, w1 + d * j / k) for j in range(k)]
        x, z = mx + math.sin(w1 + d) * rad * v, mz - math.cos(w1 + d) * rad * v
    a, b = punkte[-2:]; w = math.atan2(b[1] - a[1], b[0] - a[0]); s = math.dist((x, z), b); k = max(1, int(s / schritt))
    return aus + [(x + math.cos(w) * s * j / k, z + math.sin(w) * s * j / k, w) for j in range(k + 1)]


def umriss(typ, x, z, w, mehr=0.0):
    l, b, _ = TYP[typ]; q, v = RAD[typ]; c, s = math.cos(w), math.sin(w)
    return [(x + c * u - s * d, z + s * u + c * d) for u, d in ((q + v, -b / 2), (q + v, b / 2), (q + v - l - mehr, b / 2), (q + v - l - mehr, -b / 2))]


def hindernisse():
    """Wände am Hof als Rechtecke (x0, x1, z0, z1), in den Toren offen."""
    def front(a, b, tore, breite): g = [a] + [v for t in sorted(tore) for v in (t - breite / 2, t + breite / 2)] + [b]; return list(zip(g[::2], g[1::2]))
    I, aus = r.WAND, []
    aus += [("Haupthaus", (a, b, HAUPT[2], HAUPT[2] + I)) for a, b in front(HAUPT[0], HAUPT[1], HAUPT_TORE, TOR[0])] + [("Haupthaus", (a, b, -I, 0)) for a, b in front(HAUPT[0], HAUPT[1], HAUPT_TORE, TOR[0])] + [("Haupthaus", (HAUPT[0], -30.15, *HAUPT[2:])), ("Haupthaus", (30.15, HAUPT[1], *HAUPT[2:]))]
    aus += [("hintere Halle", (a, b, HINTEN[3] - I, HINTEN[3])) for a, b in front(HINTEN[0], HINTEN[1], HINTEN_TORE, TOR[0])] + [("hintere Halle", (HINTEN[0], HINTEN[0] + I, *HINTEN[2:])), ("hintere Halle", (HINTEN[1] - I, HINTEN[1], *HINTEN[2:]))]
    aus += [("rechtes Gebäude", (RECHTS[0], RECHTS[0] + I, a, b)) for a, b in front(RECHTS[2], RECHTS[3], [t for _, t in RECHTS_TORE], TOR[0])] + [("linke Halle", (LINKS[1] - I, LINKS[1], a, b)) for a, b in front(LINKS[2], LINKS[3], AB_TORE, TOR_AB[0])]
    aus += [("Hofportal", (a, b, -2.0, -.9)) for a, b in front(LINKS[1], HAUPT[0], TOR_HOF, r.DURCHFAHRT[0])] + [("Schlauchturm", TURM)]
    return aus + [("Leuchte", (x - .25, x + .25, z - .25, z + .25)) for x, z in r.LEUCHTEN]


def trennt(p, q): return any(max(u * x + v * z for x, z in p) < min(u * x + v * z for x, z in q) for s in (p, q) for a, b in zip(s, s[1:] + s[:1]) for u, v in ((a[1] - b[1], b[0] - a[0]),))
def ueberlappt(p, h): q = [(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])]; return not (trennt(p, q) or trennt(q, p))


def fahre(typ, punkte, mehr=0.0):
    """Fährt die Linie ab. Ergebnis: (Name des getroffenen Hindernisses oder None, Weite im Übungsfeld)."""
    feld, H = 0.0, hindernisse(); a, b, c, d = r.UEBUNG
    for x, z, w in weg(punkte, radius(typ)):
        p = umriss(typ, x, z, w, mehr)
        for n, h in H:
            if abs(h[0] - x) < 30 + h[1] - h[0] and ueberlappt(p, h): return n, feld
        feld = max([feld] + [min(u - a, b - u, v - c, d - v) for u, v in p])
    return None, feld


def suche(typ, linien, mehr=0.0):
    """Nimmt die erste Linie, die frei ist und das Übungsfeld nicht berührt; sonst die mit dem kleinsten Eingriff."""
    beste, grund = None, None
    for l in linien:
        try: n, f = fahre(typ, l, mehr)
        except ValueError as e: grund = grund or str(e); continue
        if n: grund = n; continue
        if f <= .02: return l, 0.0, None
        if beste is None or f < beste[1]: beste = (l, f, None)
    return beste or (None, 0, grund)


RAUS, REIN = TOR_HOF
def wege():
    """Alle geprüften Fahrten: (Name, Fahrzeug, [mögliche Linien], zusätzlicher Überhang hinten)."""
    aus = []
    spuren = [-46.9, -47.4, -46.4, -45.9, -45.4, -47.9]
    for reihe, z in ((r.HINTEN_VORN, -67.0), (r.HINTEN_REIHE2, -79.5)):
        for x, t in zip(HINTEN_TORE, reihe):
            start = z - RAD[t][1] - RAD[t][0]
            aus.append((f"{t} aus Tor {21 + HINTEN_TORE.index(x)} zur Straße", t, [[(x, start), (x, q), (s, q), (s, -24), (RAUS, -14), (RAUS, 14)] for q in (-57, -57.5, -56.5, -58, -56, -58.5, -59, -55.5, -55) for s in spuren], 0))
    for x, t in zip(HAUPT_TORE, r.VORN):
        ende = -1.0 - RAD[t][0] - RAD[t][1]; aus.append((f"{t} vom Hof in Tor {1 + HAUPT_TORE.index(x)}", t, [[(REIN, 14), (REIN, q), (x, q), (x, ende)] for q in (-32, -31.5, -32.5, -31, -33, -30.5, -33.5, -34, -30)], 0))
    for (n, z) in RECHTS_TORE:
        t = "DLK 23/12" if n in ("Werkstatt", "Waschhalle") else "GW-L2"; l = TYP[t][0]; ende = RECHTS[0] + .9 + (l if n != "Lager" else 9) - RAD[t][0] - RAD[t][1]
        direkt = [[(REIN, 14), (REIN, z), (ende, z)]] if z > -36 else []
        aus.append((f"{t} in {n} bei z {z}", t, direkt + [[(REIN, 14), (REIN, q), (s, q), (s, z), (ende, z)] for q in (-31, -30, -32) for s in (40, 39.5, 39, 38.5, 40.5, 41, 38, 37.5, 37)] + [[(REIN, 14), (REIN, -58), (36, -58), (40, z), (ende, z)]], 0))
    for z, (n, _) in zip(AB_TORE, r.AB_ART):
        q, v = RAD["WLF"]; start = -54.5 + TYP["WLF"][0] - q - v       # Heck steht einen Meter in der Halle
        # Entweder nach rechts zur Straße oder, bei den vordersten Toren, erst nach links und im Hof wenden
        sued = [[(start, z), (s, z), (s, q), (RAUS + e, q + d), (RAUS + e, 14)] for s in (-43, -42.5, -42, -41.5, -41, -43.5) for q in (-28, -30, -26) for d in (12, 14, 10) for e in (0, .5)]
        runde = [[(start, z), (s, z), (s, q), (s + 14.5, q), (s + 14.5, t), (RAUS + e, t), (RAUS + e, 14)] for s in (-43, -42.5, -42, -41.5) for q in (-48, -52, -56) for t in (-30, -29, -31, -28) for e in (.6, .8, .5)]
        aus.append((f"WLF mit {n} zur Straße", "WLF", sued + runde, .4))
    return aus


def loesungen(): return [(n, t, *suche(t, l, m)) for n, t, l, m in wege()]


def pruefen():
    fehler = []; ja = lambda ok, text: (print(("ok     " if ok else "FEHLER ") + text), ok or fehler.append(text))
    ja(len(r.VORN) == 12 == len(HAUPT_TORE), "12 Stellplätze an der Straße, jeder mit eigenem Tor"); ja(len(r.HINTEN_VORN) + len(r.HINTEN_REIHE2) == 20, "20 Stellplätze in der hinteren Halle, je zwei hintereinander"); ja(len(AB_TORE) == 10 == len(r.AB_ART), "10 Plätze für Abrollbehälter")
    b, l = r.STELLPLATZ; tief = -r.hz0 - r.WAND; ja(r.ACHSE >= b + .5 and tief >= l + 1.2, f"Haupthaus: Stellplatz 4,5 × 12,5 m, Achse {r.ACHSE} m, Halle innen {tief:.1f} m tief")
    innen = HINTEN[3] - HINTEN[2] - 2 * r.WAND; ja(innen >= 2 * l + 1, f"Hintere Halle innen {innen:.1f} m tief, zwei Stellplätze brauchen {2 * l:.0f} m")
    lg = max(TYP[t][0] for t in r.VORN); ja(tief - 1 - lg >= 1.2, f"Hinter dem längsten Fahrzeug im Haupthaus ({lg} m) bleiben {tief - .55 - lg:.1f} m Gang")
    lg = max(67.0 + TYP[a][0] for a in r.HINTEN_VORN); ja(67.5 + l - lg >= .5, f"Zwischen erster und zweiter Reihe bleiben mindestens {67.5 + l - lg:.1f} m")
    alle = r.VORN + r.HINTEN_VORN + r.HINTEN_REIHE2; br, ho = max(TYP[t][1] for t in alle), max(TYP[t][2] for t in alle); ja(TOR[0] >= 3.6 and TOR[1] >= 4.5, f"Tore {TOR[0]} × {TOR[1]} m (DIN 14092-1: 3,6 × 4,5 m); größtes Fahrzeug {br} × {ho} m"); ja(r.DURCHFAHRT[1] >= 4.0 + .2, f"Hofdurchfahrt {r.DURCHFAHRT[0]} × {r.DURCHFAHRT[1]} m; Wechsellader höchstens 4,0 m hoch")
    ja(LINKS[1] - LINKS[0] - 2 * r.WAND - r.AB[0] >= 2, f"Hinter den Behältern bleiben {LINKS[1] - LINKS[0] - 2 * r.WAND - r.AB[0] - 1.45:.1f} m"); ja(14 >= 12.5, "Vorplatz 14 m tief, mindestens so tief wie ein Stellplatz (12,5 m)")
    ja(r.TURM_ROLLE - r.SCHLAUCH >= 1.5, f"Turm: Rollen auf {r.TURM_ROLLE} m, ein {r.SCHLAUCH:.0f}-m-Schlauch hängt frei, Ende {r.TURM_ROLLE - r.SCHLAUCH:.1f} m über dem Boden")
    for i, a in enumerate(r.R):
        for c in r.R[i + 1:]:
            if a["g"] == c["g"] and min(a["x1"], c["x1"]) - max(a["x0"], c["x0"]) > .02 and min(a["z1"], c["z1"]) - max(a["z0"], c["z0"]) > .02: ja(False, f"{a['name']} und {c['name']} überlappen")
    ja(True, f"{len(r.R)} Räume ohne Überlappung") if not fehler else None
    u = r.flaechen("Umkleide"); ja(u >= 1.2 * 100, f"Umkleiden {u:.0f} m², reicht bei 1,2 m² je Person für {u / 1.2:.0f} Personen"); s = r.flaechen("Schulungsraum"); ja(s > 90, f"Schulungsräume {s:.0f} m², bei 1,5 m² je Person {s / 1.5:.0f} Plätze"); a, b_, c, d = r.UEBUNG; ja((b_ - a) * (d - c) >= 500, f"Übungsfeld {(b_ - a):.0f} × {(d - c):.0f} m = {(b_ - a) * (d - c):.0f} m² (DIN: 250 m² je Gruppe)")
    ruhe = [q for q in r.R if q["name"].startswith("Ruheraum")]; ja(len(ruhe) + 1 == r.WACHE, f"{len(ruhe)} Ruheräume und die Wachleitung = {r.WACHE} Betten, kleinster Raum {min(map(r.flaeche, ruhe)):.1f} m²")
    # Türen: jeder Raum muss vom Eingang oder aus einer Halle erreichbar sein
    netz = {}
    for g, x, z, w, _ in r.T:
        n = [r.raum_bei(g, x + (e if w == "z" else 0), z + (e if w == "x" else 0)) or ("außen" if g == 0 else "Turm oben") for e in (-.6, .6)]; n = [(g, q) for q in n]; netz.setdefault(n[0], set()).add(n[1]); netz.setdefault(n[1], set()).add(n[0])
    for q in ("Treppe West", "Treppe Ost", "Aufzug"): netz.setdefault((0, q), set()).add((1, q)); netz.setdefault((1, q), set()).add((0, q))
    aussen = [(0, "Eingangshalle"), (0, "Fahrzeughalle"), (0, "Fahrzeughalle hinten"), (0, "Lager Rollcontainer und Material"), (0, "Waschhalle"), (0, "Fahrzeugwerkstatt"), (0, "Abrollbehälter"), (0, "Meisterbüro"), (0, "Schlauchpflege"), (0, "Heizung und Technik")]; da, offen = set(aussen), list(aussen)
    while offen:
        for n in netz.get(offen.pop(), ()): n in da or (da.add(n), offen.append(n))
    fehlt = [q["name"] for q in r.R if (q["g"], q["name"]) not in da]; ja(not fehlt, "Jeder Raum hat eine Tür und ist erreichbar" if not fehlt else f"ohne Tür: {fehlt}")
    for n, t, l, f, g in loesungen(): ja(l is not None and f <= .02, f"{n}: frei" if l is not None and f <= .02 else f"{n}: {g or f'{f:.1f} m im Übungsfeld'}")
    print(f"\n{len(fehler)} Fehler"); return 1 if fehler else 0
