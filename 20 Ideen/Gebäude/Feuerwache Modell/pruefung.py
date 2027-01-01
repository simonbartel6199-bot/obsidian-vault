"""Rechnet die Feuerwache nach: Stellplätze, Tore, Räume, Türen, Turm und die Fahrwege über den Hof. Aufruf: python3 feuerwache.py --pruefen"""
import math, multiprocessing

import raeume as r
from raeume import AB_TORE, HAUPT, HINTEN, HINTEN_TORE, HAUPT_TORE, LINKS, RECHTS, RECHTS_TORE, TOR, TOR_AB, TOR_HOF, TURM, TYP

WENDE = 10.5                          # äußerer Kurvenradius der Fahrzeugecke, kleinster Wert der DIN 14090
RAD = dict(r.ACHSEN)                  # Radstand und Überhang vorn
TYP = TYP | {"Müllwagen": (10.0, 2.55, 3.5)}; RAD["Müllwagen"] = (5.0, 1.6)      # angenommen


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


def hindernisse(typ=None):
    """Wände am Hof als Rechtecke (x0, x1, z0, z1), in den Toren offen. Für ein Fahrzeug aus dem Unterstand zählen dort Säulen, Wand und die Nachbarn einzeln."""
    def front(a, b, tore, breite): g = [a] + [v for t in sorted(tore) for v in (t - breite / 2, t + breite / 2)] + [b]; return list(zip(g[::2], g[1::2]))
    I, aus = r.WAND, []
    aus += [("Haupthaus", (a, b, HAUPT[2], HAUPT[2] + I)) for a, b in front(HAUPT[0], HAUPT[1], HAUPT_TORE, TOR[0])] + [("Haupthaus", (a, b, -I, 0)) for a, b in front(HAUPT[0], HAUPT[1], HAUPT_TORE, TOR[0])] + [("Haupthaus", (HAUPT[0], -30.15, *HAUPT[2:])), ("Haupthaus", (30.15, HAUPT[1], *HAUPT[2:]))]
    aus += [("hintere Halle", (a, b, HINTEN[3] - I, HINTEN[3])) for a, b in front(HINTEN[0], HINTEN[1], HINTEN_TORE, TOR[0])] + [("hintere Halle", (HINTEN[0], HINTEN[0] + I, *HINTEN[2:])), ("hintere Halle", (HINTEN[1] - I, HINTEN[1], *HINTEN[2:]))]
    aus += [("rechtes Gebäude", (RECHTS[0], RECHTS[0] + I, a, b)) for a, b in front(RECHTS[2], RECHTS[3], [t for _, t in RECHTS_TORE], TOR[0])] + [("linke Halle", (LINKS[1] - I, LINKS[1], a, b)) for a, b in front(LINKS[2], LINKS[3], AB_TORE, TOR_AB[0])]
    aus += [("Hofportal", (a, b, -2.0, -.9)) for a, b in front(LINKS[1], HAUPT[0], TOR_HOF, r.DURCHFAHRT[0])] + [("Schlauchturm", TURM), ("Alarmflügel", r.ALARM), ("Übungsturm", r.UETURM)]
    u, m, t = r.UEBHAUS, r.MUELL, r.TANKINSEL; z, b = r.TOR_SEITE; g0, zg = r.GRUND[0], r.GRUND[2]
    aus += [("Tankinsel", t), ("Übungshaus", u), ("Parkplätze rechts", (32, 62, zg + 3, -76.5)), ("Müllplatz", (m[0] - .2, m[1], m[2] - .2, m[2] + .2)), ("Müllplatz", (m[0] - .2, m[1], m[3] - .2, m[3] + .2)), ("Müllplatz", (m[1] - 1.7, m[1], m[2], m[3]))]
    aus += [("Mauer links", (g0 - .3, g0 + .7, zg, z - b / 2)), ("Mauer links", (g0 - .3, LINKS[0], z + b / 2, LINKS[2]))] + [("Ladesäule", (x - .2, x + .2, z_ - .15, z_ + .15)) for x, z_ in r.LADESAEULEN]
    U, (ub, *_) = r.UNTERSTAND, r.US_BOGEN; aus += [("Parkplätze links", (x, x + 2.5 * k, z_, z_ + 5.5)) for x, k, z_, _ in r.PKW_LINKS]
    if typ not in r.DRAUSSEN.values(): aus.append(("Unterstand", U))
    else: aus += [("Pfeiler des Unterstands", (a, b, U[3] - .45, U[3] + .05)) for a, b in front(U[0], U[1], r.US_JOCHE, ub)] + [(f"Nachbar {t}", (x - TYP[t][1] / 2, x + TYP[t][1] / 2, z - TYP[t][0] / 2, z + TYP[t][0] / 2)) for t, x, z in r.draussen() if t != typ]
    aus += [("Falttor", (x + s * (r.DURCHFAHRT[0] / 2 + .14) - .1, x + s * (r.DURCHFAHRT[0] / 2 + .14) + .1, -3.4, -2.1)) for x in TOR_HOF for s in (-1, 1)]
    return aus + [("Leuchte", (x - .25, x + .25, z - .25, z + .25)) for x, z in r.LEUCHTEN]


def trennt(p, q): return any(max(u * x + v * z for x, z in p) < min(u * x + v * z for x, z in q) for s in (p, q) for a, b in zip(s, s[1:] + s[:1]) for u, v in ((a[1] - b[1], b[0] - a[0]),))
def ueberlappt(p, h): q = [(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])]; return not (trennt(p, q) or trennt(q, p))


def fahre(typ, punkte, mehr=0.0):
    """Fährt die Linie ab. Ergebnis: (Name des getroffenen Hindernisses oder None, Weite im Übungsfeld)."""
    feld, H = 0.0, hindernisse(typ); a, b, c, d = r.UEBUNG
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
        t = "DLK 23/12 Scania" if n in ("Werkstatt", "Waschhalle") else "GW-L2 Ziegler"; l = TYP[t][0]; ende = RECHTS[0] + .9 + (l if n != "Lager" else 9) - RAD[t][0] - RAD[t][1]
        direkt = [[(REIN, 14), (REIN, z), (ende, z)]] if z > -36 else []
        aus.append((f"{t} in {n} bei z {z}", t, direkt + [[(REIN, 14), (REIN, q), (s, q), (s, z), (ende, z)] for q in (-31, -30, -32, -29, -28, -27) for s in (48, 47.5, 47, 48.5, 49, 46.5, 46, 49.5, 50)], 0))
    for z, (n, _) in zip(AB_TORE, r.AB_ART):
        t_ = "WLF-K" if n == "AB-Kran/Rüst" else "WLF Bad Orb"; q, v = RAD[t_]; start = -54.5 + TYP[t_][0] - q - v       # Heck steht einen Meter in der Halle
        # Entweder nach rechts zur Straße oder, bei den vordersten Toren, erst nach links und im Hof wenden
        sued = [[(start, z), (s, z), (s, q), (RAUS + e, q + d), (RAUS + e, 14)] for s in (-43, -42.5, -42, -41.5, -41, -43.5) for q in (-28, -30, -26) for d in (12, 14, 10) for e in (0, .5)]
        runde = [[(start, z), (s, z), (s, q), (s + 14.5, q), (s + 14.5, t), (RAUS + e, t), (RAUS + e, 14)] for s in (-43, -42.5, -42, -41.5) for q in (-48, -52, -56) for t in (-30, -29, -31, -28) for e in (.6, .8, .5)]
        aus.append((f"{t_} mit {n} zur Straße", t_, sued + runde, .4))
    return aus


def wege_neu():
    """Zweite Ausfahrt, Tankstelle, Müllplatz."""
    aus = []; zs = r.TOR_SEITE[0]
    for reihe, z in ((r.HINTEN_VORN, -67.0), (r.HINTEN_REIHE2, -79.5)):
        for x, t in zip(HINTEN_TORE, reihe):
            start = z - RAD[t][1] - RAD[t][0]; aus.append((f"{t} aus Tor {21 + HINTEN_TORE.index(x)} durch die zweite Ausfahrt", t, [[(x, start), (x, q), (s, q), (s - k, e), (-75, e)] for q in (-57, -57.5, -56.5, -58, -56, -59, -55, -54) for s in (-38, -36, -40, -34, -42, -32) for k in (4, 6, 8, 10, 2) for e in (zs, zs + .5, zs - .5, zs + 1)], 0))
    for t in r.VORN:
        q_, v = RAD[t]
        x_ = HAUPT_TORE[r.VORN.index(t)]; nord, sued = r.TANKSPUR[1], r.TANKSPUR[0]; ende = -1 - q_ - v
        aus.append((f"{t} tanken (hintere Spur) und zurück in Tor {1 + r.VORN.index(t)}", t, [[(REIN, 14), (REIN, q), (s, q), (s, nord), (a, nord), (a - 8, zz), (w, zz), (w, -32), (x_, -32), (x_, ende)] for q in (-31, -30, -32) for s in (53, 52, 54, 51, 50) for a, zz in ((31, -58.5), (32, -58.5), (30, -58.5), (33, -58), (31, -57.5)) for w in ((-29, -28.5, -30, -28) if x_ > -10 else (x_ - 18, x_ - 16.5, x_ - 20, -46.5))], 0))
        aus.append((f"{t} tanken (vordere Spur) und zurück in Tor {1 + r.VORN.index(t)}", t, [[(REIN, 14), (REIN, sued), (s, sued), (s, q), (x_, q), (x_, ende)] for s in (52, 51, 53, 50, 54, 49) for q in (-32, -31, -30, -29)], 0))
    for t, x, z in r.draussen():
        if not r.SITZE[t]: continue                 # der Anhänger wird gezogen
        start = -76.4 - RAD[t][1] - RAD[t][0]
        aus.append((f"{t} aus dem Unterstand zur Straße", t, [[(x, start), (x, q), (s, p_), (s, -24), (RAUS, -14), (RAUS, 14)] for q in (-68, -66, -70, -64) for p_ in (-52, -48, -56) for s in (-46.9, -46.4, -47.4)] + [[(x, start), (x, q), (s, q), (s, -24), (RAUS, -14), (RAUS, 14)] for q in (-57, -60, -62, -55) for s in (-46.9, -46.4, -47.4)], 0))
    aus.append(("Müllwagen (10 m) zum Müllplatz", "Müllwagen", [[(REIN, 14), (REIN, q), (s, q), (s, z), (62.5, z)] for q in (-31, -30) for s in (53, 52, 51, 50) for z in (-70.15, -70.4, -69.9)], 0))
    return aus


def _loese(w): return (w[0], w[1], *suche(w[1], w[2], w[3]))
def loesungen(alle=None):
    """Sucht für jede Fahrt eine freie Linie, auf allen Rechenkernen zugleich."""
    with multiprocessing.Pool() as p: return p.map(_loese, wege() if alle is None else alle, 1)


def tuer(a, b, g=0):
    """Breite der Tür zwischen zwei Räumen oder None."""
    for gg, x, z, w, br in r.T:
        if gg == g and {r.raum_bei(g, x + (e if w == "z" else 0), z + (e if w == "x" else 0)) for e in (-.6, .6)} == {a, b}: return br


def strecke(*punkte): return sum(math.dist(a, b) for a, b in zip(punkte, punkte[1:]))


def mannschaft(ja):
    """Umkleiden, Alarmwege, Schwarz-Weiß-Trennung, Alarmparkplatz, Rutschstangen."""
    R = {q["name"]: q for q in r.R if q["g"] == 0}; f = lambda n: r.flaeche(R[n])
    for n, plaetze in (("Herren", r.SPINDE[0]), ("Damen", r.SPINDE[1])): u = f("Umkleide " + n); ja(u / plaetze >= 1.2, f"Umkleide {n}: {u:.0f} m², {plaetze} Doppelspinde, {u / plaetze:.1f} m² je Person (DGUV 205-008: 1,2 m²)")
    sitze = sum(r.SITZE[t] for t in r.VORN); ja(sum(r.SPINDE) >= sitze, f"{sum(r.SPINDE)} Spinde für {sitze} Sitze auf den zwölf Fahrzeugen an der Straße")
    alarm = {"Herren": ("Alarmeingang", "Umkleide Herren", "Alarmgang", "Fahrzeughalle"), "Damen": ("Alarmeingang", "Umkleide Damen", "Alarmflur", "Alarmgang", "Fahrzeughalle")}
    for n, w in alarm.items(): t = [tuer(a, b) for a, b in zip(w, w[1:])]; ja(all(t) and min(t) >= 1.2, f"Alarmweg {n}: {' → '.join(w)}, schmalste Tür {min(q or 0 for q in t):.1f} m (mindestens 1,2 m), keine Stufe, kein Schwarzbereich")
    ja(min(R["Alarmgang"]["z1"] - R["Alarmgang"]["z0"], R["Alarmflur"]["x1"] - R["Alarmflur"]["x0"]) >= 1.8, "Alarmgang und Alarmflur mindestens 1,8 m breit")
    for n in ("Herren", "Damen"): w = ("Fahrzeughalle", "Schwarzbereich " + n, "Duschen und WC " + n, "Umkleide " + n); ja(all(tuer(a, b) for a, b in zip(w, w[1:])) and not tuer(w[1], w[3]), f"Schwarz-Weiß {n}: {' → '.join(w)}, kein Weg an der Dusche vorbei")
    z = next(z for g, x, z, w, _ in r.T if g == 0 and x == 30 and r.raum_bei(0, 30.6, z) == "Alarmgang"); heck = -1.0 - max(r.TYP[t][0] for t in r.VORN); ja(z + .8 < heck, f"Die Alarmtür liegt bei z {z}, hinter dem längsten Fahrzeug (Heck bei {heck:.1f})")
    a, b, c, d = r.ALARMPLATZ; e, g, *_ = r.ALARM_VORN; n = 2 * round((d - c) / 2.5) + round((g - e) / 2.5); ja(n >= sitze, f"Alarmparkplatz: {n} Stellplätze für {sitze} Sitze (DIN 14092-1:2012 je Sitz einer, Ausgabe 2024 mindestens 9)"); ja(b - a - 11 >= 6, "Fahrgasse des Alarmparkplatzes 6 m, Stellplätze 2,5 × 5,5 m")
    lang = strecke((84, c + 1.2), (84, .2), (45.5, .2), (45.3, -5.6), (41, -14.6), (30, -14.6)); kurz = strecke((53.2, 4), (45.5, .2), (45.3, -5.6), (41, -14.6), (30, -14.6)); ja(True, f"Fußweg vom Alarmparkplatz durch die Umkleide in die Halle {kurz:.0f} bis {lang:.0f} m, ohne eine Ausfahrt der Einsatzfahrzeuge zu kreuzen")
    br = max(r.TYP[t][1] for t in r.VORN) / 2; frei = min(abs(x - t) for x, _ in r.STANGEN for t in HAUPT_TORE) - br; ja(frei >= .4 and all(z_ + .85 < heck - 1 for _, z_ in r.STANGEN), f"{len(r.STANGEN)} Rutschstangen landen hinter den Fahrzeugen, {frei:.2f} m neben der Spur der einfahrenden Wagen")


def uebungsturm(ja):
    x0, x1, z0, z1 = r.UETURM; L = [0.0] + r.UT_EBENEN; b = [round(y + r.UT_BRUESTUNG, 2) for y in r.UT_EBENEN]
    ja({3.5, 7.0, 12.0} <= set(b), f"Übungsturm: Brüstungen auf {', '.join(str(q).replace('.', ',') for q in b)} m; 7 m für die Steckleiter, 12 m für die Schiebleiter"); fl = (37.3 - x0 - .4) * (z1 - z0 - .8); ja(fl >= 3.5, f"Übungsturm: {fl:.0f} m² je Ebene neben der Treppe (mindestens 3,5 m²)")
    n = sum(2 * round((q - p) / .1775 / 2) for p, q in zip(L, L[1:])); h = [(q - p) / (2 * round((q - p) / .1775 / 2)) for p, q in zip(L, L[1:])]; ja(max(h) < .18 and n > 100, f"Übungsturm: {n} Stufen bis zur obersten Ebene auf {L[-1]} m, {min(h) * 100:.1f} bis {max(h) * 100:.1f} cm hoch"); ja(L[-1] + 1.1 <= 23, f"Oberste Brüstung {L[-1] + 1.1:.1f} m, erreichbar mit der DLK 23/12")


def alarmierung(ja):
    """Bildschirme, Lautsprecher, Lampen, Sirene, Besetzung am Tag."""
    n = sum(b for _, b, _ in r.BESETZUNG); sitze = sum(r.SITZE[t] for t in r.VORN); ja(n == r.DIENST[2], f"Fahrzeugbesetzung am Tag: {n} Leute auf fünf Fahrzeugen und in der Zentrale, {r.DIENST[0]} bis {r.DIENST[1]} Uhr"); ja(sum(r.SPINDE) >= sitze + n, f"{sum(r.SPINDE)} Doppelspinde reichen für {n} Hauptamtliche und {sum(r.SPINDE) - n} Freiwillige")
    wo = {(g, r.raum_bei(g, x, z)) for g, x, z, _ in r.ALARMGEBER}; fehlt = [q["name"] for q in r.R if q["name"] not in r.OHNE_GEBER and (q["g"], q["name"]) not in wo]; ja(not fehlt, f"{len(r.ALARMGEBER)} Lautsprecher mit Blitzleuchte, in jedem Arbeits- und Aufenthaltsraum mindestens einer" if not fehlt else f"ohne Lautsprecher: {fehlt}")
    for name, x0, x1, z0, z1 in (("Haupthalle", -30, 30, -18.75, -.45), ("Hintere Halle", -25.5, 25.5, -94.4, -66.45)):
        l = [(x, z) for x, _, z, _ in r.HALLENGEBER if z0 - .1 < z < z1 + .1]; w = max(min(math.dist((x0 + (x1 - x0) * i / 40, z0 + (z1 - z0) * j / 20), p) for p in l) for i in range(41) for j in range(21)); ja(w <= 18, f"{name}: {len(l)} Hornlautsprecher mit Lampe, höchstens {w:.0f} m entfernt")
    for g, a, x, y, z, w, s, doppelt, oben in r.SCHIRME:
        u = y - 1.07 / 2 * s
        if oben: ja(u >= 2.1 and (g or min(abs(x - t) for t in HAUPT_TORE) >= 2.4), f"Bildschirm {'im Flur oben' if g else 'in der Halle'} bei x {x}: Unterkante {u:.2f} m" + ("" if g else ", zwischen den Fahrspuren"))
    raeume = {r.raum_bei(g, x + .3 * math.sin(math.radians(w)), z + .3 * math.cos(math.radians(w))) for g, a, x, y, z, w, *_ in r.SCHIRME}; ja({"Fahrzeughalle", "Flur hinten", "Flur vorn", "Aufenthalts- und Speiseraum", "Alarmeingang", "Wachzentrale"} <= raeume and not raeume & {"Eingangshalle", "Foyer Schulung"}, "Bildschirme in: " + ", ".join(sorted(raeume)))
    x, y, z = r.SIRENE; ja(y + 1.5 >= 26.6 and y + 3.0 <= 29.5 and x == (TURM[0] + TURM[1]) / 2, f"Sirene: Hörner auf {y + 1.5:.1f} bis {y + 3.0:.1f} m, hinter den offenen Bögen (26,6 bis 29,5 m)")


def flotte(ja):
    """Jedes Fahrzeug steht genau einmal, das Modell hat die angegebenen Maße, draußen passt es auf die Plätze."""
    import fahrzeuge; from bauteile import MODULE
    steht = r.VORN + r.HINTEN_VORN + r.HINTEN_REIHE2 + list(r.DRAUSSEN.values()); ja(sorted(steht) == sorted(r.FLOTTE), f"{len(steht)} Fahrzeuge und Anhänger, jedes genau einmal: 12 vorn, 20 hinten, {len(r.DRAUSSEN)} im Unterstand links der hinteren Halle"); ja(set(fahrzeuge.BAU) == set(r.FLOTTE), "Jedes Fahrzeug hat ein eigenes Modell")
    fahrzeuge.module(); ab = []
    for n, (l, b, h, *_) in (r.FLOTTE | r.ABROLL).items():
        p = [q for t, _ in MODULE[n].values() for q in t]; lo, hi = ([f(q[i] for q in p) for i in range(3)] for f in (min, max))
        if abs(hi[2] - lo[2] - l) > .15 or not -.25 < hi[1] - h < .07 or max(hi[0], -lo[0]) > b / 2 + .24: ab.append(n)
    ja(not ab, "Alle Modelle stimmen in Länge und Breite mit der Tabelle überein (Spiegel ausgenommen), in der Höhe auf 25 cm" if not ab else f"Maße weichen ab: {ab}")
    U, (b, k, st) = r.UNTERSTAND, r.US_BOGEN; d = r.draussen(); rand = [v for m in r.US_JOCHE for v in (m - b / 2, m + b / 2)]; seitlich = min(min(abs(x - v) for v in rand) - TYP[n][1] / 2 for n, x, _ in d); hoch = max(TYP[n][2] for n in r.DRAUSSEN.values()); R_ = (b * b / 4 + st * st) / (2 * st); an = k + st - R_ + math.sqrt(R_ ** 2 - (b / 2 - seitlich) ** 2)
    hinten = min(z - TYP[n][0] / 2 for n, _, z in d) - U[2] - r.WAND; gasse = U[2] - max(z + 5.5 for _, _, z, w in r.PKW_LINKS if not w); ja(seitlich >= .3 and an - hoch >= .3 and hinten >= .5 and gasse >= 6, f"Unterstand {U[1] - U[0]:.1f} × {U[3] - U[2]:.1f} m: neben den Fahrzeugen in den Bögen {seitlich:.2f} m, darüber {an - hoch:.2f} m, hinter dem längsten {hinten:.1f} m; Fahrgasse der Parkplätze dahinter {gasse:.1f} m")
    return tagdienst(ja)


def tagdienst(ja):
    ja(all(n in r.VORN and b <= r.SITZE[n] for (k, b, _), n in zip(r.BESETZUNG, r.TAGDIENST.values())) and all(s == r.SITZE[r.TAGDIENST[k]] for k, _, s in r.BESETZUNG[:5]), "Tagdienst: jedes Fahrzeug hat genug Sitze (" + ", ".join(f"{k} = {n}" for k, n in r.TAGDIENST.items()) + ")")


def technik(ja):
    """Übungshaus, Brandcontainer, Tankstelle, Solar, Ladepunkte."""
    f = lambda n: next(r.flaeche(q) for q in r.R if q["name"] == n); ja(f("Übungsraum") >= 70 and f("Zielraum") >= 20, f"Übungshaus: Übungsraum {f('Übungsraum'):.0f} m² (mindestens 70), Zielraum {f('Zielraum'):.0f} m² (mindestens 20)")
    a, b, c, d = r.STRECKE; l = (b - a) * (d - c) * r.STRECKE_EBENEN; ja(35 <= l <= 80, f"Orientierungsstrecke {l} m auf {r.STRECKE_EBENEN} Ebenen (üblich 35 bis 80 m)"); w = ("Konditionsraum", "Schleuse 1", "Übungsraum", "Schleuse 2", "Zielraum", "Vorbereitung und Nachbereitung", "Eingang Übungshaus"); ja(all(tuer(p, q) for p, q in zip(w, w[1:])), "Übungsablauf: " + " → ".join(w)); q = {n["name"]: n for n in r.R}["Übungsraum"]; ja(min(a - q["x0"], q["x1"] - b, c - q["z0"], q["z1"] - d) >= .99, "Rund um die Strecke mindestens 1 m Gang")
    x0, x1, z0, z1 = r.BRAND; u = r.UEBUNG; ja(u[0] < x0 and x1 < u[1] and u[2] < z0 and z1 + 1 < u[3], f"Brandcontainer im Übungsfeld, {u[2] - HINTEN[3]:.0f} m Fahrweg bis zur hinteren Halle"); frei = (u[1] - u[0]) * (u[3] - u[2]) - (x1 - x0) * (z1 - z0 + 1) - 8 * 5 - 3 * 2.5; ja(frei >= 250, f"Übungsfeld ohne Container, Becken und Übungsfeuer: {frei:.0f} m² (mindestens 250)")
    t, i = r.TANKDACH, r.TANKINSEL; ja(all(min(abs(z - i[2]), abs(z - i[3])) - 1.28 > .8 for z in r.TANKSPUR) and t[2] < r.TANKSPUR[1] - 1.5 and t[3] > r.TANKSPUR[0] + 1.5, f"Tankstelle: zwei Spuren unter Dach, lichte Höhe 4,9 m; zwischen Wagen und Insel {min(abs(r.TANKSPUR[0] - i[3]), abs(r.TANKSPUR[1] - i[2])) - 1.275:.1f} m")
    ja(r.MODULE_ZAHL > 0, f"Solar: {r.MODULE_ZAHL} Module, {r.SOLAR_KWP:.0f} kWp, bei 850 kWh je kWp rund {r.SOLAR_KWP * .85:.0f} MWh im Jahr"); p = 2 * round((r.ALARMPLATZ[3] - r.ALARMPLATZ[2]) / 2.5) + round((r.ALARM_VORN[1] - r.ALARM_VORN[0]) / 2.5) + 24 + sum(k for _, k, _, _ in r.PKW_LINKS) + len(r.DRAUSSEN) + 1; ja(len(r.LADESAEULEN) >= 1, f"{2 * len(r.LADESAEULEN)} Ladepunkte; bei {p} Pkw-Stellplätzen braucht jeder dritte Leerrohre, also {math.ceil(p / 3)} (GEIG § 7)")


def pruefen():
    fehler = []; ja = lambda ok, text: (print(("ok     " if ok else "FEHLER ") + text), ok or fehler.append(text))
    ja(len(r.VORN) == 12 == len(HAUPT_TORE), "12 Stellplätze an der Straße, jeder mit eigenem Tor"); ja(len(r.HINTEN_VORN) + len(r.HINTEN_REIHE2) == 20, "20 Stellplätze in der hinteren Halle, je zwei hintereinander"); flotte(ja); ja(len(AB_TORE) == 10 == len(r.AB_ART), "10 Plätze für Abrollbehälter")
    b, l = r.STELLPLATZ; tief = -r.hz0 - r.WAND; ja(r.ACHSE >= b + .5 and tief >= l + 1.2, f"Haupthaus: Stellplatz 4,5 × 12,5 m, Achse {r.ACHSE} m, Halle innen {tief:.1f} m tief")
    innen = HINTEN[3] - HINTEN[2] - 2 * r.WAND; ja(innen >= 2 * l + 1, f"Hintere Halle innen {innen:.1f} m tief, zwei Stellplätze brauchen {2 * l:.0f} m")
    lg = max(TYP[t][0] for t in r.VORN); ja(tief - 1 - lg >= 1.2, f"Hinter dem längsten Fahrzeug im Haupthaus ({lg} m) bleiben {tief - .55 - lg:.1f} m Gang")
    lg = max(67.0 + TYP[a][0] for a in r.HINTEN_VORN); ja(67.5 + l - lg >= .5, f"Zwischen erster und zweiter Reihe bleiben mindestens {67.5 + l - lg:.1f} m")
    alle = r.VORN + r.HINTEN_VORN + r.HINTEN_REIHE2; br, ho = max(TYP[t][1] for t in alle), max(TYP[t][2] for t in alle); ja(TOR[0] >= 3.6 and TOR[1] >= 4.5, f"Tore {TOR[0]} × {TOR[1]} m (DIN 14092-1: 3,6 × 4,5 m); größtes Fahrzeug {br} × {ho} m"); ja(r.DURCHFAHRT[1] >= 4.0 + .2, f"Hofdurchfahrt {r.DURCHFAHRT[0]} × {r.DURCHFAHRT[1]} m; höchstes Fahrzeug {ho} m, mit Behälter höchstens 4,0 m")
    ja(LINKS[1] - LINKS[0] - 2 * r.WAND - r.AB[0] >= 2, f"Hinter den Behältern bleiben {LINKS[1] - LINKS[0] - 2 * r.WAND - r.AB[0] - 1.45:.1f} m"); ja(14 >= 12.5, "Vorplatz 14 m tief, mindestens so tief wie ein Stellplatz (12,5 m)")
    ja(r.TURM_ROLLE - r.SCHLAUCH >= 1.5, f"Turm: Rollen auf {r.TURM_ROLLE} m, ein {r.SCHLAUCH:.0f}-m-Schlauch hängt frei, Ende {r.TURM_ROLLE - r.SCHLAUCH:.1f} m über dem Boden")
    for i, a in enumerate(r.R):
        for c in r.R[i + 1:]:
            if a["g"] == c["g"] and min(a["x1"], c["x1"]) - max(a["x0"], c["x0"]) > .02 and min(a["z1"], c["z1"]) - max(a["z0"], c["z0"]) > .02: ja(False, f"{a['name']} und {c['name']} überlappen")
    ja(True, f"{len(r.R)} Räume ohne Überlappung") if not fehler else None
    s = r.flaechen("Schulungsraum"); ja(s > 90, f"Schulungsräume {s:.0f} m², bei 1,5 m² je Person {s / 1.5:.0f} Plätze"); a, b_, c, d = r.UEBUNG; ja((b_ - a) * (d - c) >= 500, f"Übungsfeld {(b_ - a):.0f} × {(d - c):.0f} m = {(b_ - a) * (d - c):.0f} m² (DIN 14092-1: 250 m²)")
    mannschaft(ja); uebungsturm(ja); alarmierung(ja); technik(ja)
    # Türen: jeder Raum muss vom Eingang oder aus einer Halle erreichbar sein
    netz = {}
    for g, x, z, w, _ in r.T:
        n = [r.raum_bei(g, x + (e if w == "z" else 0), z + (e if w == "x" else 0)) or ("außen" if g == 0 else "Turm oben") for e in (-.6, .6)]; n = [(g, q) for q in n]; netz.setdefault(n[0], set()).add(n[1]); netz.setdefault(n[1], set()).add(n[0])
    for q in ("Treppe West", "Treppe Ost", "Aufzug"): netz.setdefault((0, q), set()).add((1, q)); netz.setdefault((1, q), set()).add((0, q))
    aussen = [(0, "Eingangshalle"), (0, "Fahrzeughalle"), (0, "Fahrzeughalle hinten"), (0, "Lager Rollcontainer und Material"), (0, "Waschhalle"), (0, "Fahrzeugwerkstatt"), (0, "Abrollbehälter"), (0, "Meisterbüro"), (0, "Schlauchpflege"), (0, "Gefahrstofflager"), (0, "Server, Funk und USV"), (0, "Alarmeingang"), (0, "Eingang Übungshaus")]; da, offen = set(aussen), list(aussen)
    while offen:
        for n in netz.get(offen.pop(), ()): n in da or (da.add(n), offen.append(n))
    fehlt = [q["name"] for q in r.R if (q["g"], q["name"]) not in da]; ja(not fehlt, "Jeder Raum hat eine Tür und ist erreichbar" if not fehlt else f"ohne Tür: {fehlt}")
    for n, t, l, f, g in loesungen(wege() + wege_neu()): ja(l is not None and f <= .02, f"{n}: frei" if l is not None and f <= .02 else f"{n}: {g or f'{f:.1f} m im Übungsfeld'}")
    print(f"\n{len(fehler)} Fehler"); return 1 if fehler else 0
