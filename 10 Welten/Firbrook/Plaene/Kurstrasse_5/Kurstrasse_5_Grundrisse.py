#!/usr/bin/env python3
"""Grundrisse der Villa Kurstraße 5, Klosterbrunn (Familie O'Halloran), unmöbliert und möbliert. *(Entwurf)*

Maßstab 1 : 50 · 1 m = 30 px (Leitfaden Pläne). 1 Einheit im Quelltext = 1 m, Norden oben, Osten rechts.
Nullpunkt: Innenecke Nordwest des Hauptbaus. Lichtmaß Hauptbau 16,0 x 21,0 m, Risalit Ost 0,5 m vor (z 8,5–14,5).
Außenwände außerhalb des Lichtmaßes: Souterrain 0,70 m, Hochparterre 0,60 m, Obergeschoss 0,50 m,
Mansarde Traufwand 0,50 m (Kniestock 0,60 m). Innenwände 0,25 m, mittig auf den Rasterlinien.
Eckturm Südost: Mitte (16|21), außen r 3,20 m, innen r 2,75 m. Bow-Window West z 15,6–19,4, 1,8 m vor.
Mansarde: Mansarddach mit Knick 1,0 m hinter der Traufe; Räume zwischen x 1–15 und z 1–20,
davor Abseiten (lichte Höhe 0,60 m an der Traufe bis 3,80 m an der Abseitenwand; 2,0 m bei 0,44 m Abstand, gestrichelt).
Böden: Souterrain −1,50 · Hochparterre +1,40 · Obergeschoss +5,80 · Mansarde +9,80 m.
Flächen folgen aus der Geometrie (Raster 5 cm); Wohnfläche ohne Treppen, Abseiten, Speicher, Keller.
Stand und Raumprogramm: 3D-Modell „Villa Kurstraße 5“ und Protokoll 15 (23.12.2026). Kein Zufall, nur Python 3.
Möblierte Fassung (Entwurf 24.12.2026): Möbel nach Hausbuch Kapitel 4 in realen Maßen, geprüft mit --pruefen
(Raum, Schwenkbereiche, Durchgänge vor Türen, Schornsteine und Treppen, hohe Möbel vor Fenstern, Überschneidungen).

Aufruf:
  python3 Kurstrasse_5_Grundrisse.py            beide Blätter (SVG neben dem Skript)
  python3 Kurstrasse_5_Grundrisse.py --liste    alle Räume mit Fläche und Wohnfläche
  python3 Kurstrasse_5_Grundrisse.py --pruefen  Türen, Möbel, Erreichbarkeit
"""
import os, sys, math

HIER = os.path.dirname(os.path.abspath(__file__))
TITEL = "Villa Kurstraße 5 · Grundrisse"
PX = 30                                    # 1 m = 30 px  (Maßstab 1 : 50)
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", schrift3="#7a766a", papier="#f4f1ea",
         stein="#d9cfb8", sockel="#b9ad95", raum="#fbf9f4", neben="#e4ded0", weg="#cbbfa2", rot="#8a1216",
         glas="#9fc3d9", treppe="#c9a77c", kamin="#8a7f70", gruen="#8fa87a", nass="#cfe0e6")

GESCHOSSE = {0: ("Souterrain", -1.50, 0.70), 1: ("Hochparterre", 1.40, 0.60), 2: ("Obergeschoss", 5.80, 0.50), 3: ("Mansarde", 9.80, 0.50)}
LAGE = {0: (8, 8), 1: (44, 8), 2: (8, 43), 3: (44, 43)}   # Versatz der Geschosse auf dem Blatt (m)
TC, TRA, TRI = (16.0, 21.0), 3.20, 2.75                     # Turm
BOW = [(0, 15.6), (-1.8, 16.4), (-1.8, 18.6), (0, 19.4)]   # Bow-Window, Lichtmaß
FLUR = {"Flur", "Halle mit Haupttreppe", "Galerie", "Vestibül", "Kellergang", "Gästeflur", "Vorraum", "Vorraum Büro",
        "Flur mit Treppe", "Dienstbotentreppe"}

# Räume: (Geschoss, Name, x0, z0, x1, z1, Art, Wohnfläche ja/nein, Form)  Art: w=Wohnen, n=Neben, t=Treppe
# Form: "" Rechteck, "+turm" mit Turmrund, "-turm" ohne Turmrund, "turm" nur Turm, "+bow" mit Bow-Window
RAEUME = [
 (0, "Festküche", 0, 0, 9, 7, "n", 0, ""), (0, "Spülküche, Speiseaufzug", 9, 0, 11, 3.5, "n", 0, ""),
 (0, "Dienstbotentreppe", 9, 3.5, 11, 7, "t", 0, ""), (0, "Heizung, Technik", 11, 0, 16, 7, "n", 0, ""),
 (0, "Weinkeller", 0, 7, 5, 14, "n", 0, ""), (0, "Kellergang", 5, 7, 11, 14, "n", 0, ""), (0, "Vorräte", 11, 7, 16, 14, "n", 0, ""),
 (0, "Waschküche", 0, 14, 6.4, 21, "n", 0, ""), (0, "Lager der Firma", 6.4, 14, 16, 21, "n", 0, "+turm"),
 (1, "Speisezimmer", 0, 0, 9, 7, "w", 1, ""), (1, "Speisekammer", 9, 0, 11, 3.5, "w", 1, ""),
 (1, "Dienstbotentreppe", 9, 3.5, 11, 7, "t", 0, ""), (1, "Familienküche", 11, 0, 16, 6, "w", 1, ""),
 (1, "Flur", 11, 6, 12.5, 9, "w", 1, ""), (1, "Gäste-WC", 12.5, 6, 14, 9, "w", 1, ""), (1, "Garderobe", 14, 6, 16, 9, "w", 1, ""),
 (1, "Vestibül", 11, 9, 16.5, 14, "w", 1, ""), (1, "Halle mit Haupttreppe", 5, 7, 11, 14, "w", 1, ""),
 (1, "Bibliothek", 0, 7, 5, 14, "w", 1, ""), (1, "Salon", 0, 14, 9, 21, "w", 1, "+bow"), (1, "Kaminzimmer", 9, 14, 16, 21, "w", 1, "+turm"),
 (2, "Gästezimmer 1", 0, 0, 5.5, 7, "w", 1, ""), (2, "Gästebad 1", 5.5, 0, 9, 3.5, "w", 1, ""), (2, "Gästeflur", 5.5, 3.5, 9, 7, "w", 1, ""),
 (2, "Wäsche", 9, 0, 11, 3.5, "n", 0, ""), (2, "Dienstbotentreppe", 9, 3.5, 11, 7, "t", 0, ""),
 (2, "Gästezimmer 2", 11, 0, 16, 6, "w", 1, ""), (2, "Vorraum", 11, 6, 12.5, 9, "w", 1, ""), (2, "Gästebad 2", 12.5, 6, 16, 9, "w", 1, ""),
 (2, "Ankleide Eltern", 0, 7, 5, 14, "w", 1, ""), (2, "Galerie", 5, 7, 11, 14, "w", 1, ""),
 (2, "Vorraum Büro", 11, 9, 13.2, 14, "w", 1, ""), (2, "Salon Bronagh", 13.2, 9, 16.5, 14, "w", 1, ""),
 (2, "Schlafzimmer Eltern", 0, 14, 8, 21, "w", 1, "+bow"), (2, "Bad Eltern", 8, 14, 12, 21, "w", 1, ""),
 (2, "Büro Mághnus", 12, 14, 16, 21, "w", 1, "+turm"),
 (3, "Speicher West", 1, 1, 9, 7, "n", 0, ""), (3, "Speicher Mitte", 9, 1, 11, 3.5, "n", 0, ""),
 (3, "Dienstbotentreppe", 9, 3.5, 11, 7, "t", 0, ""), (3, "Speicher Ost", 11, 1, 15, 7, "n", 0, ""),
 (3, "Abendkleid-Kammer", 1, 7, 5, 14, "w", 1, ""), (3, "Flur mit Treppe", 5, 7, 11, 14, "w", 1, ""),
 (3, "Yoga- und Ruheraum", 11, 7, 15, 14, "w", 1, ""), (3, "Ankleide Senara", 1, 14, 4.5, 20, "w", 1, ""),
 (3, "Bad Senara", 4.5, 14, 8, 20, "w", 1, ""), (3, "Wohnzimmer Senara", 8, 14, 15, 20, "w", 1, "-turm"),
 (3, "Turmzimmer: Schlafzimmer Senara", 13.25, 18.25, 18.75, 23.75, "w", 1, "turm"),
]
# Türen (Geschoss, x, z, Breite) – aus dem 3D-Modell; Außentüren eigens
TUEREN = [
 (0, 9, 1.8, .9), (0, 10, 3.5, .9), (0, 7, 7, 1.2), (0, 5, 10.5, .9), (0, 11, 10.5, .9), (0, 13.5, 7, .9), (0, 5.5, 14, .9), (0, 10, 14, 1.2),
 (1, 11, 11.5, 1.6), (1, 11.75, 9, 1.2), (1, 11.75, 6, 1.0), (1, 12.5, 7.5, .8), (1, 15, 9, 1.4), (1, 5, 13.2, 1.4), (1, 8.35, 7, 1.0), (1, 6.0, 14, 1.6),
 (1, 10, 14, 1.4), (1, 11, 1.8, .9), (1, 9, 1.8, 1.0), (1, 10, 3.5, .9), (1, 2.5, 7, 1.4), (1, 1.6, 14, 1.2), (1, 9, 17.5, 1.8),
 (2, 5.5, 5, .9), (2, 7, 3.5, .8), (2, 8.5, 7, .8), (2, 10, 3.5, .9), (2, 9, 4.4, .9), (2, 11.75, 6, .9), (2, 11, 8, .9), (2, 12.5, 7.5, .8),
 (2, 11, 13.2, 1.0), (2, 5, 13.2, 1.0), (2, 2.5, 14, .9), (2, 6, 14, 1.1), (2, 8, 17.5, .9), (2, 13.2, 11.5, .9), (2, 12.7, 14, .9),
 (3, 8.5, 7, .9), (3, 10, 3.5, .8), (3, 11, 4.4, .8), (3, 9, 4.4, .8), (3, 5, 13.2, .9), (3, 11, 10.5, .9), (3, 7.0, 14, 1.0), (3, 10, 14, 1.4),
 (3, 8, 17, 1.0), (3, 4.5, 17, .9), (3, 2.75, 14, .9),
]
AUSSENTUEREN = [  # (Geschoss, Wand, Lage, Breite, Ziel)
 (1, "R", 11.5, 1.6, "Portal, Portikus mit Freitreppe zur Zufahrt"), (1, "W", 10.0, 1.4, "Veranda"),
 (1, "S", 4.5, 1.6, "Wintergarten"), (0, "N", 8.45, .9, "Kellertreppe an der Nordseite (Lieferungen)"), (2, "R", 11.5, 1.6, "Balkon über dem Portal"),
]
# Fenster: Achsen der Fassaden (Lage entlang der Wand), Breite je Geschoss
FB = {0: .9, 1: 1.3, 2: 1.2}
FENSTER = {"N": [1.8, 7.2, 10.0, 12.4, 14.6], "O1": [1.8, 4.2, 7.5], "R": [9.6, 13.4], "O2": [16.25],
           "S": [11.0, 7.0, 1.5], "W": [7.5, 10.0, 12.5, 4.2, 1.8]}
GAUBEN = {"N": [1.8, 4.2, 7.75, 12.4, 14.6], "O": [1.8, 4.2, 7.5], "S": [11.0, 7.0, 1.5], "W": [10.0, 12.5, 16.8, 4.2]}
KAMINE = [(4.5, 0, "N"), (3.8, 14, "S"), (11.4, 14, "S", 12.0)]   # Schornstein durch alle Geschosse; Kamin im Hochparterre, Mitte = 4. Wert (sonst wie Schornstein)

# ------------------------------------------------------------------------------------------------
def im_turm(x, z, r=TRI): return (x - TC[0]) ** 2 + (z - TC[1]) ** 2 <= r * r
def im_bow(x, z):
    if x > 0 or x < -1.8: return False
    if z < 15.6 or z > 19.4: return False
    return x >= -1.8 * min(1, (z - 15.6) / 0.8, (19.4 - z) / 0.8)

def netto(r):
    g, n, x0, z0, x1, z1 = r[0], r[1], r[2], r[3], r[4], r[5]
    rand = (1, 15, 1, 20) if g == 3 else (0, 16, 0, 21)
    h = 0.125
    a = x0 if x0 <= rand[0] + 1e-6 else x0 + h
    b = x1 if (x1 >= rand[1] - 1e-6 or x1 == 16.5) else x1 - h
    c = z0 if z0 <= rand[2] + 1e-6 else z0 + h
    d = z1 if z1 >= rand[3] - 1e-6 else z1 - h
    return a, c, b, d

def drin(r, x, z):
    form = r[8]
    if form == "turm": return im_turm(x, z)
    a, c, b, d = netto(r)
    inr = a <= x <= b and c <= z <= d
    if form == "+turm": return inr or (im_turm(x, z) and not (x < 16 and z < 21 and not inr))
    if form == "-turm": return inr and not im_turm(x, z, TRA)
    if form == "+bow": return inr or im_bow(x, z)
    return inr

def flaeche(r, s=0.05):
    form = r[8]
    a, c, b, d = netto(r)
    if form in ("turm", "+turm"): a, c, b, d = min(a, TC[0] - TRI), min(c, TC[1] - TRI), max(b, TC[0] + TRI), max(d, TC[1] + TRI)
    if form == "+bow": a = min(a, -1.8)
    n = 0
    xs = [a + s * (i + .5) for i in range(int((b - a) / s))]
    zs = [c + s * (j + .5) for j in range(int((d - c) / s))]
    for x in xs:
        for z in zs:
            if drin(r, x, z): n += 1
    return n * s * s

TREPPE_ABZUG = {1: ("Halle mit Haupttreppe", 2.5 * 5.1), 2: ("Galerie", 2.5 * 5.1), 3: ("Flur mit Treppe", 2.5 * 5.1)}
def wohnflaeche(r):
    if not r[7]: return 0.0
    f = flaeche(r)
    t = TREPPE_ABZUG.get(r[0])
    if t and t[0] == r[1]: f -= t[1]
    return f

# ------------------------------------------------------------------------------------------------
def T(x, y, s, gr=0.42, farbe=None, fett=False, kursiv=False, anker="middle"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Georgia, serif" font-size="{gr:.3f}" fill="{farbe or P["schrift"]}" text-anchor="{anker}"'
            f'{" font-weight=\"bold\"" if fett else ""}{" font-style=\"italic\"" if kursiv else ""}>{s}</text>')

def raeume_um(g, x, z):
    out = []
    for r in RAEUME:
        if r[0] == g and r[8] != "turm" and r[2] - 1e-6 <= x <= r[4] + 1e-6 and r[3] - 1e-6 <= z <= r[5] + 1e-6: out.append(r)
    return out

def tuer_svg(g, x, z, w):
    """Tür in einer Innenwand: Lücke, Türblatt und Schwenkbogen in den Raum (nicht in Flur oder Halle)."""
    nb = raeume_um(g, x, z)
    senk = any(abs(r[2] - x) < 1e-6 or abs(r[4] - x) < 1e-6 for r in nb if r[3] + 1e-6 < z < r[5] - 1e-6)
    if senk:
        links = [r for r in nb if abs(r[4] - x) < 1e-6]; rechts = [r for r in nb if abs(r[2] - x) < 1e-6]
    else:
        links = [r for r in nb if abs(r[5] - z) < 1e-6]; rechts = [r for r in nb if abs(r[3] - z) < 1e-6]
    ln = links[0][1] if links else "?"; rn = rechts[0][1] if rechts else "?"
    seite = 1 if (ln in FLUR and rn not in FLUR) else (-1 if (rn in FLUR and ln not in FLUR) else 1)
    o = []
    if senk:
        o.append(f'<rect x="{x - .14}" y="{z - w / 2}" width=".28" height="{w}" fill="{P["raum"]}"/><!-- Tür {w} m zwischen {ln} und {rn} -->')
    else:
        o.append(f'<rect x="{x - w / 2}" y="{z - .14}" width="{w}" height=".28" fill="{P["raum"]}"/><!-- Tür {w} m zwischen {ln} und {rn} -->')
    fluegel = [(-w / 2, w)] if w < 1.35 else [(-w / 2, w / 2), (w / 2, -w / 2)]
    for anf, L in fluegel:
        Lb = abs(L); dirn = 1 if L > 0 else -1
        if senk:
            hx, hz = x, z + anf; ex, ez = x + seite * Lb, z + anf
            bx_, bz = x, z + anf + dirn * Lb
        else:
            hx, hz = x + anf, z; ex, ez = x + anf, z + seite * Lb
            bx_, bz = x + anf + dirn * Lb, z
        sweep = 1 if (seite * dirn > 0) ^ senk else 0
        o.append(f'<line x1="{hx}" y1="{hz}" x2="{ex}" y2="{ez}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(f'<path d="M{ex},{ez} A{Lb},{Lb} 0 0 {sweep} {bx_},{bz}" fill="none" stroke="{P["kontur"]}" stroke-width="0.025" stroke-dasharray="0.08 0.06"/>')
    return o

def fassade(name, u):
    """Punkt und Richtung (nach außen) auf der Fassade."""
    return {"N": ((u, 0), (0, -1)), "O1": ((16, u), (1, 0)), "R": ((16.5, u), (1, 0)), "O2": ((16, u), (1, 0)),
            "S": ((u, 21), (0, 1)), "W": ((0, u), (-1, 0))}[name]

def fenster_svg(fas, u, b, W, art="fenster", text=None):
    (x, z), (nx, nz) = fassade(fas, u)
    if nx == 0:
        y0 = z if nz > 0 else z - W
        f = P["glas"] if art == "fenster" else P["weg"]
        return f'<rect x="{x - b / 2}" y="{y0}" width="{b}" height="{W}" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- {text or "Fenster"} {b} m nach {fas} -->'
    x0 = x if nx > 0 else x - W
    f = P["glas"] if art == "fenster" else P["weg"]
    return f'<rect x="{x0}" y="{z - b / 2}" width="{W}" height="{b}" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- {text or "Fenster"} {b} m nach {fas} -->'

def turm_bogen(r):
    """270° außen liegender Turmbogen von Nord (16|21-r) über Ost und Süd bis West (16-r|21). Berichtigt 24.12.2026."""
    return f'M{TC[0]},{TC[1] - r} A{r},{r} 0 1 1 {TC[0] - r},{TC[1]}'

def geschoss_svg(g, moebliert):
    gname, boden, W = GESCHOSSE[g]
    o = [f'<!-- ===== {gname}, Fußboden {boden:+.2f} m, Außenwand {W} m ===== -->']
    # Außenhülle
    if g == 3:
        o.append(f'<rect x="{-W}" y="{-W}" width="{16 + 2 * W}" height="{21 + 2 * W}" fill="{P["stein"]}"/><!-- Traufwand, Kniestock 0,60 m -->')
        o.append(f'<rect x="0" y="0" width="16" height="21" fill="{P["neben"]}"/><!-- Abseiten -->')
        o.append(f'<rect x="0.44" y="0.44" width="15.12" height="20.12" fill="none" stroke="{P["kontur"]}" stroke-width="0.04" stroke-dasharray="0.25 0.15"/><!-- Dachschräge: lichte Höhe 2,0 m -->')
        o.append(f'<rect x="1" y="1" width="14" height="19" fill="{P["raum"]}" stroke="{P["kontur"]}" stroke-width="0.15"/><!-- Abseitenwand am Knick, 3,80 m hoch -->')
        o.append(T(0.5, 10.5, "Abseite", 0.32, P["schrift3"], kursiv=True))
    else:
        o.append(f'<path d="M{-W},{-W} H{16 + W} V8.5 H{16.5 + W} V14.5 H{16 + W} V{21 + W} H{-W} Z" fill="{P["sockel"] if g == 0 else P["stein"]}"/><!-- Außenwand {W} m mit Risalit -->')
        o.append(f'<path d="M0,0 H16 V8.5 H16.5 V14.5 H16 V21 H0 Z" fill="{P["raum"]}"/>')
        if g in (1, 2):
            pts = " ".join(f"{x - (W if i in (1, 2) else 0)},{z}" for i, (x, z) in enumerate(BOW))
            o.append(f'<polygon points="{-W},15.2 {-1.8 - W},16.1 {-1.8 - W},18.9 {-W},19.8" fill="{P["stein"]}"/><!-- Bow-Window, Mauerwerk -->')
            o.append(f'<polygon points="0,15.6 -1.8,16.4 -1.8,18.6 0,19.4" fill="{P["raum"]}" stroke="none"/><!-- Bow-Window, Raum -->')
            for (ax, az), (bx_, bz) in ((BOW[0], BOW[1]), (BOW[1], BOW[2]), (BOW[2], BOW[3])):
                mx, mz = (ax + bx_) / 2, (az + bz) / 2
                o.append(f'<circle cx="{mx - .25}" cy="{mz}" r="0.0"/>')
            o.append(f'<line x1="-1.8" y1="16.6" x2="-1.8" y2="18.4" stroke="{P["glas"]}" stroke-width="{W * .8}"/><!-- Bow-Window, Fenster nach Westen -->')
    # Turm
    o.append(f'<path d="{turm_bogen(TRA - (TRA - TRI) / 2)}" fill="none" stroke="{P["sockel"] if g == 0 else P["stein"]}" stroke-width="{TRA - TRI}"/><!-- Turm, Mauer 0,45 m -->')
    o.append(f'<path d="{turm_bogen(TRI)} L{TC[0]},{TC[1]} Z" fill="{P["raum"]}"/><!-- Turm innen -->')
    if g == 3:
        o.append(f'<circle cx="{TC[0]}" cy="{TC[1]}" r="{TRI}" fill="{P["raum"]}" stroke="{P["kontur"]}" stroke-width="0.12"/><!-- Turmzimmer, eigene Wand innen -->')
    for k in range(5):
        ph = -math.pi / 4 + k * math.pi / 4
        aw = (0.8 if g == 0 else 1.1 if g == 1 else 1.0 if g == 2 else .95) / TRA / 2
        p1 = (TC[0] + TRA * math.cos(ph - aw), TC[1] + TRA * math.sin(ph - aw)); p2 = (TC[0] + TRA * math.cos(ph + aw), TC[1] + TRA * math.sin(ph + aw))
        o.append(f'<path d="M{p1[0]:.3f},{p1[1]:.3f} A{TRA},{TRA} 0 0 1 {p2[0]:.3f},{p2[1]:.3f}" fill="none" stroke="{P["glas"]}" stroke-width="{TRA - TRI}"/><!-- Turmfenster -->')
    # Risalitvorsprung 0,5 m: gehört zum anliegenden Raum (Vestibül, Garderobe, Vorräte, Salon Bronagh, Kaminzimmer, Lager)
    if g < 3: o.append(f'<rect x="15.9" y="8.5" width="0.6" height="6" fill="{P["neben"] if g == 0 else P["raum"]}"/><!-- Risalitvorsprung -->')
    if g == 0: o.append(f'<path d="{turm_bogen(TRI)} L{TC[0]},{TC[1]} Z" fill="{P["neben"]}"/><!-- Turmkeller, Teil des Lagers -->')
    # Räume
    for r in RAEUME:
        if r[0] != g: continue
        a, c, b, d = netto(r)
        fl = P["neben"] if r[6] in "nt" else P["raum"]
        if r[8] == "turm": continue
        o.append(f'<rect x="{a}" y="{c}" width="{b - a}" height="{d - c}" fill="{fl}"/><!-- {r[1]}, {flaeche(r):.1f} m² -->')
    # Innenwände: Kanten der Räume, die nicht am Rand liegen
    rand = (1, 15, 1, 20) if g == 3 else (0, 16, 0, 21)
    segs = set()
    for r in RAEUME:
        if r[0] != g or r[8] == "turm": continue
        for x in (r[2], r[4]):
            if rand[0] + 1e-6 < x < rand[1] - 1e-6: segs.add(("v", x, r[3], r[5]))
        for z in (r[3], r[5]):
            if rand[2] + 1e-6 < z < rand[3] - 1e-6: segs.add(("h", z, r[2], r[4]))
    for k, v, p, q in sorted(segs):
        if g == 3 and k == "v" and v == 15: continue
        if k == "v": o.append(f'<rect x="{v - .125}" y="{p - .125}" width=".25" height="{q - p + .25}" fill="{P["stein"]}"/>')
        else: o.append(f'<rect x="{p - .125}" y="{v - .125}" width="{q - p + .25}" height=".25" fill="{P["stein"]}"/>')
    if g in (2, 3):   # Treppenauge offen: Geländer statt Wand
        o.append(f'<rect x="5.12" y="7.12" width="2.75" height="5.36" fill="{P["raum"]}"/><!-- Treppenauge, offen zur Galerie / zum Flur -->')
        o.append(f'<path d="M7.8,7.25 V12.4 H5.25" fill="none" stroke="{P["kontur"]}" stroke-width="0.06"/><!-- Geländer am Treppenauge -->')
    if g == 3:   # Turmrund schneidet das Wohnzimmer
        o.append(f'<circle cx="{TC[0]}" cy="{TC[1]}" r="{TRA}" fill="{P["stein"]}"/>')
        o.append(f'<circle cx="{TC[0]}" cy="{TC[1]}" r="{TRI}" fill="{P["raum"]}"/><!-- Turmzimmer -->')
        o.append(f'<path d="M{TC[0] + TRA * math.cos(math.radians(220)):.3f},{TC[1] + TRA * math.sin(math.radians(220)):.3f} L{TC[0] + TRI * math.cos(math.radians(220)):.3f},{TC[1] + TRI * math.sin(math.radians(220)):.3f}" stroke="{P["raum"]}" stroke-width="1.1"/><!-- Durchgang 1,1 m Wohnzimmer – Turmzimmer -->')
        o.append(f'<rect x="15" y="17.5" width="1.2" height="1.2" fill="{P["neben"]}"/>')
    # Fenster und Gauben
    if g in (0, 1, 2):
        for fas, us in FENSTER.items():
            for u in us:
                if fas == "W" and g in (1, 2) and 15.6 <= u <= 19.4: continue
                if fas == "W" and g == 1 and u == 10.0: continue
                if fas == "S" and g == 1 and 4 <= u <= 5: continue
                o.append(fenster_svg(fas, u, FB[g], W))
        if g == 0: o.append(fenster_svg("R", 11.5, .9, W))
    else:
        for fas, us in GAUBEN.items():
            for u in us:
                if fas == "N": o.append(f'<rect x="{u - .7}" y="-0.5" width="1.4" height="1.5" fill="{P["neben"]}" stroke="{P["kontur"]}" stroke-width="0.04"/>' + fenster_svg("N", u, 1.0, W, text="Gaube"))
                if fas == "S": o.append(f'<rect x="{u - .7}" y="20" width="1.4" height="1.5" fill="{P["neben"]}" stroke="{P["kontur"]}" stroke-width="0.04"/>' + fenster_svg("S", u, 1.0, W, text="Gaube"))
                if fas == "W": o.append(f'<rect x="-0.5" y="{u - .7}" width="1.5" height="1.4" fill="{P["raum"] if u == 16.8 else P["neben"]}" stroke="{P["kontur"]}" stroke-width="0.04"/>' + fenster_svg("W", u, 1.0, W, art="tuer" if u == 16.8 else "fenster", text="Gaube, Tür von der Ankleide zum Balkon" if u == 16.8 else "Gaube"))
                if fas == "O": o.append(f'<rect x="15" y="{u - .7}" width="1.5" height="1.4" fill="{P["neben"]}" stroke="{P["kontur"]}" stroke-width="0.04"/>' + fenster_svg("O1", u, 1.0, W, text="Gaube"))
        o.append(f'<rect x="15" y="10.8" width="1.5" height="1.4" fill="{P["raum"]}" stroke="{P["kontur"]}" stroke-width="0.04"/>' + fenster_svg("R", 11.5, 1.2, W, text="Fenster im geschweiften Giebel des Risalits"))
        # Gauben durch die Abseite zu den Räumen öffnen
    # Außentüren
    for gg, fas, u, b, ziel in AUSSENTUEREN:
        if gg == g: o.append(fenster_svg(fas, u, b, W, art="tuer", text=f"Außentür nach {ziel}"))
    # Innentüren
    for gg, x, z, w in TUEREN:
        if gg == g: o += tuer_svg(g, x, z, w)
    # Feste Einbauten: Treppen, Schornsteine, Kamine, Speiseaufzug
    o += einbauten(g)
    # Anbauten
    o += anbauten(g, W)
    if moebliert: o += moebel_svg(g)
    # Beschriftung der Räume
    for r in RAEUME:
        if r[0] != g: continue
        a, c, b, d = netto(r)
        cx, cy = (a + b) / 2, (c + d) / 2
        if r[8] == "turm": cx, cy = TC[0] + .9, TC[1] + .9
        if r[1] == "Halle mit Haupttreppe" or r[1] in ("Galerie", "Flur mit Treppe"): cx, cy, b, a = 9.5, 10.5, 10.9, 8.1
        if r[1] == "Dienstbotentreppe": cy = c + .55
        name = r[1].replace("Turmzimmer: ", "")
        bb = (b - a) if r[8] != "turm" else 4.0
        gr = min(0.42, 0.85 * bb / (0.56 * len(name)))
        if moebliert and r[1] not in ("Halle mit Haupttreppe", "Dienstbotentreppe"):
            for f_, hh in ((1.0, 1.05), (0.85, .9), (0.72, .8), (0.62, .8), (0.52, .8), (0.45, .75), (0.4, .7), (0.36, .62), (0.33, .45)):
                pl = freier_platz(g, r, max(0.62 * gr * f_ * len(name), 0.6), hh)
                if pl: cx, cy = pl[0], pl[1] - .1; gr *= f_; break
        o.append(T(cx, cy - .05, name, gr, fett=True))
        o.append(T(cx, cy + (.5 if (gr >= .4 or not moebliert) else max(.28, 1.15 * gr)), f"{flaeche(r):.1f} m²".replace(".", ","), 0.32 if not moebliert else min(0.32, max(0.8 * gr, 0.16)), P["schrift2"]))
    if moebliert: o += moebel_text(g)
    o.append(T(8, -3.2, f"{gname} · {boden:+.2f} m".replace(".", ",").replace("+", "+").replace("-", "−"), 0.75, fett=True))
    return o

def treppe(x0, z0, b, n, auftritt, richtung, steigt_text):
    """Lauf mit n Stufen ab (x0|z0), Breite b quer, richtung +1 = nach Süden, -1 = nach Norden; Pfeil in Steigrichtung."""
    o = []
    L = n * auftritt
    za, ze = (z0, z0 + L) if richtung > 0 else (z0 - L, z0)
    o.append(f'<rect x="{x0}" y="{za}" width="{b}" height="{L}" fill="{P["treppe"]}" fill-opacity="0.55" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Treppenlauf {n} Stufen, {steigt_text} -->')
    for i in range(1, n):
        zz = za + i * auftritt
        o.append(f'<line x1="{x0}" y1="{zz:.3f}" x2="{x0 + b}" y2="{zz:.3f}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    s, e = (z0 + .15 * richtung, z0 + (L - .3) * richtung)
    o.append(f'<line x1="{x0 + b / 2}" y1="{s}" x2="{x0 + b / 2}" y2="{e}" stroke="{P["rot"]}" stroke-width="0.04"/>')
    o.append(f'<path d="M{x0 + b / 2 - .15},{e - .25 * richtung} L{x0 + b / 2},{e} L{x0 + b / 2 + .15},{e - .25 * richtung}" fill="none" stroke="{P["rot"]}" stroke-width="0.04"/>')
    return o

def einbauten(g):
    o = []
    # Haupttreppe (Hochparterre bis Mansarde), zweiläufig mit Podest im Norden
    if g in (1, 2):
        o += treppe(5.25, 12.35, 1.2, 12, .30, -1, "Lauf A nach Norden, aufwärts")
        o.append(f'<rect x="5.25" y="7.25" width="2.5" height="1.5" fill="{P["treppe"]}" fill-opacity="0.55" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Podest -->')
        o += treppe(6.55, 8.75, 1.2, 12 if g == 1 else 11, .30, 1, "Lauf B nach Süden, aufwärts")
    if g == 3:
        o.append(T(6.6, 10.4, "Treppenauge", 0.3, P["schrift3"], kursiv=True))
    # Dienstbotentreppe: Wendeltreppe um eine Spindel (Entwurf 24.12.2026), Mitte (10,0|6,0), Ø 1,70 m,
    # 16 Stufen je Umlauf; Souterrain–Hochparterre 15, Hochparterre–Obergeschoss 22, Obergeschoss–Mansarde 20 Steigungen;
    # Austritt in jedem Geschoss im Norden (z 3,6–5,15)
    import math
    cx, cz, r = 10.0, 6.0, 0.85
    oben = g < 3
    o.append(f'<circle cx="{cx}" cy="{cz}" r="{r}" fill="{P["treppe"]}" fill-opacity="{0.55 if oben else 0.3}" stroke="{P["kontur"]}" stroke-width="0.04"{"" if oben else ' stroke-dasharray="0.15 0.1"'}/><!-- Dienstbotentreppe, Wendeltreppe Ø 1,70 m -->')
    for i in range(16):
        a = math.radians(-90 + i * 22.5)
        o.append(f'<line x1="{cx + .08 * math.cos(a):.3f}" y1="{cz + .08 * math.sin(a):.3f}" x2="{cx + r * math.cos(a):.3f}" y2="{cz + r * math.sin(a):.3f}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    o.append(f'<circle cx="{cx}" cy="{cz}" r="0.08" fill="{P["kontur"]}"/><!-- Spindel -->')
    if oben:
        # Pfeil aufwärts im Uhrzeigersinn auf der Gehlinie, vom Austritt im Norden aus
        rg = 0.55
        pts = [(cx + rg * math.cos(math.radians(-90 + t)), cz + rg * math.sin(math.radians(-90 + t))) for t in range(10, 300, 10)]
        d = "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        o.append(f'<path d="{d}" fill="none" stroke="{P["rot"]}" stroke-width="0.04"/>')
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        o.append(f'<circle cx="{x2:.3f}" cy="{y2:.3f}" r="0.07" fill="{P["rot"]}"/><!-- Pfeil aufwärts -->')
    # Speiseaufzug Souterrain – Hochparterre
    if g in (0, 1):
        o.append(f'<rect x="9.3" y="0.3" width="0.7" height="0.7" fill="{P["kamin"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Speiseaufzug 0,7 x 0,7 m -->')
        o.append(f'<path d="M9.3,0.3 L10,1 M10,0.3 L9.3,1" stroke="{P["papier"]}" stroke-width="0.03"/>')
    # Schornsteine in allen Geschossen, Kamine im Hochparterre
    for k in KAMINE:
        x, z, s = k[:3]; kx = k[3] if len(k) > 3 else x
        zz = z + .13 if s == "S" else z
        o.append(f'<rect x="{x - .45}" y="{(zz if s == "S" else z):.2f}" width="0.9" height="0.6" fill="{P["kamin"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Schornstein -->')
        if g == 1:
            o.append(f'<rect x="{kx - 1.0}" y="{zz:.2f}" width="2.0" height="0.6" fill="{P["stein"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Kamin, Marmor -->')
            o.append(f'<rect x="{kx - .55}" y="{zz + .25:.2f}" width="1.1" height="0.35" fill="{P["kontur"]}"/><!-- Feuerraum -->')
    # Kleiner Kamin im Gästezimmer 1 (Obergeschoss), am Schornstein Nord, 1,40 m breit (Entwurf 24.12.2026)
    if g == 2:
        o.append(f'<rect x="3.8" y="0" width="1.4" height="0.55" fill="{P["stein"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Kamin Gästezimmer 1, weißer Marmor -->')
        o.append(f'<rect x="4.15" y="0.25" width="0.7" height="0.3" fill="{P["kontur"]}"/><!-- Feuerraum -->')
        # Kamin im Schlafzimmer der Eltern, am Schornstein Süd bei x 3,8, 1,40 m breit (Entwurf 24.12.2026)
        o.append(f'<rect x="3.1" y="14.13" width="1.4" height="0.55" fill="{P["stein"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Kamin Schlafzimmer Eltern, weißer Marmor -->')
        o.append(f'<rect x="3.45" y="14.38" width="0.7" height="0.3" fill="{P["kontur"]}"/><!-- Feuerraum -->')
    return o

def anbauten(g, W):
    o = []
    if g == 0:   # Kellertreppe an der Nordseite: 9 Steigungen à 16,7 cm, Auftritt 30 cm, Lauf 1,20 m, abwärts nach Osten
        o.append(f'<rect x="5.0" y="{-W - 1.2}" width="4.0" height="1.2" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Kellertreppe mit Podest vor der Tür, Brüstung mit Gitter -->')
        for i in range(1, 9): o.append(f'<line x1="{5.0 + i * .3:.2f}" y1="{-W - 1.2}" x2="{5.0 + i * .3:.2f}" y2="{-W}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
        o.append(f'<path d="M5.2,{-W - .6} H7.4 M7.15,{-W - .75} L7.4,{-W - .6} L7.15,{-W - .45}" fill="none" stroke="{P["rot"]}" stroke-width="0.04"/><!-- Pfeil abwärts zur Tür -->')
        o.append(T(7.0, -W - 1.5, "Kellertreppe", 0.32, P["schrift2"], kursiv=True))
    if g == 1:
        o.append(f'<rect x="{16.5 + W}" y="9.3" width="{18.6 - 16.5 - W}" height="4.4" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Portikus, Podest +1,40 m, Marquise darüber -->')
        for i in range(8):
            x = 18.6 + i * .32
            o.append(f'<rect x="{x:.2f}" y="9.6" width="0.32" height="3.8" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
        o.append(T(19.9, 8.9, "Freitreppe", 0.32, P["schrift2"], kursiv=True))
        for z in (9.55, 13.45): o.append(f'<circle cx="18.35" cy="{z}" r="0.22" fill="{P["stein"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Säule Portikus -->')
        o.append(f'<rect x="{-4.2}" y="6" width="{4.2 - W}" height="8" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Veranda +1,40 m, Gusseisen, Kupferdach -->')
        for i in range(8):
            x = -4.2 - (i + 1) * .32
            o.append(f'<rect x="{x:.2f}" y="8.6" width="0.32" height="2.8" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
        o.append(T(-2.4, 10.2, "Veranda", 0.4, fett=True))
        o.append(f'<rect x="1" y="{21 + W}" width="7" height="{26.5 - 21 - W}" fill="{P["glas"]}" fill-opacity="0.35" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- Wintergarten 7 x 5,5 m, Gusseisen und Glas -->')
        o.append(T(4.5, 24.6, "Wintergarten", 0.42, fett=True))
        o.append(T(4.5, 25.15, f"{7 * (26.5 - 21 - W):.1f} m²".replace(".", ","), 0.32, P["schrift2"]))
    if g == 2:
        o.append(f'<rect x="{16.5 + W}" y="9.6" width="1.6" height="3.8" fill="{P["neben"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Balkon über dem Portal, Balustrade -->')
        o.append(T(18.2, 9.2, "Balkon", 0.32, P["schrift2"], kursiv=True))
        o.append(f'<rect x="1" y="{21 + W}" width="7" height="{26.5 - 21 - W}" fill="none" stroke="{P["kontur"]}" stroke-width="0.04" stroke-dasharray="0.2 0.15"/><!-- Glasdach des Wintergartens darunter -->')
    if g == 3:
        o.append(f'<polygon points="0,15.2 -2.2,16.2 -2.2,18.8 0,19.8" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Balkon Senara auf dem Bow-Window, Balustrade -->')
        o.append(T(-1.1, 14.8, "Balkon", 0.32, P["schrift2"], kursiv=True))
    return o

# ------------------------------------------------------------------------------------------------
# Möblierung (Entwurf 24.12.2026) nach Hausbuch Kapitel 4 und 5, reale Maße:
# Produkte aus Protokoll 16 (LG OLED77C6, Smeg FAB28 601 × 728, Lowboard Enjoy 240 × 46, Shimla 220 × 80, Tina 240 × 86,
# Feincord 112 × 85, Chenille 101 × 69, Novel Ø 73,5, Wanne Monreale 180 × 61, Schreibtisch Eiche 140 × 78), Flügel wie
# Steinway B-211 (211 × 148), sonst Richtmaße (layoutr.app: Sofa 3-Sitzer 175–220 × 85–95, Bett mit Rahmen + 5–20 cm,
# Durchgang mindestens 75 cm). R = Rechteck (x0, z0, x1, z1), K = rund (Mitte, Durchmesser), Q = gedreht (Mitte, b, t, Winkel).
# hoch = 1: über Brüstungshöhe (Schrank, Regal, Gerät) – darf nicht vor einem Fenster stehen.
M = []
def R(g, raum, name, x0, z0, x1, z1, hoch=0, art="m"): M.append(dict(g=g, raum=raum, name=name, f="r", p=(x0, z0, x1, z1), hoch=hoch, art=art))
def K(g, raum, name, cx, cz, d, hoch=0, art="m"): M.append(dict(g=g, raum=raum, name=name, f="k", p=(cx, cz, d), hoch=hoch, art=art))
def Q(g, raum, name, cx, cz, b, t, w, hoch=0, art="m"): M.append(dict(g=g, raum=raum, name=name, f="q", p=(cx, cz, b, t, w), hoch=hoch, art=art))
def stuehle(g, raum, x0, x1, z, seite, n, b=0.48, t=0.5):
    """n Stühle gleichmäßig an einer Tischkante von x0 bis x1, seite -1 = nördlich der Kante z, +1 = südlich."""
    p = (x1 - x0) / n
    for i in range(n):
        cx = x0 + p * (i + .5)
        R(g, raum, "Stuhl", cx - b / 2, z if seite > 0 else z - t, cx + b / 2, z + t if seite > 0 else z, art="s")
def stuehle_z(g, raum, z0, z1, x, seite, n, b=0.48, t=0.5):
    p = (z1 - z0) / n
    for i in range(n):
        cz = z0 + p * (i + .5)
        R(g, raum, "Stuhl", x if seite > 0 else x - t, cz - b / 2, x + t if seite > 0 else x, cz + b / 2, art="s")

# ---- Souterrain ----
S = 0
R(S, "Festküche", "Kohleherd 1908", 3.45, 0.6, 5.55, 1.5)
R(S, "Festküche", "Herdblock", 3.2, 2.8, 5.8, 4.0)
R(S, "Festküche", "Arbeitstisch", 0, 0.3, 0.7, 2.9); R(S, "Festküche", "Arbeitstisch", 0, 3.0, 0.7, 5.6)
R(S, "Festküche", "Kombidämpfer", 8.075, 2.55, 8.875, 3.45, 1); R(S, "Festküche", "Kombidämpfer", 8.075, 3.5, 8.875, 4.4, 1)
R(S, "Festküche", "Kühlschrank", 8.075, 4.45, 8.875, 5.15, 1); R(S, "Festküche", "Tiefkühlschrank", 8.075, 5.2, 8.875, 5.6, 1)
R(S, "Festküche", "Regal Gastronorm", 0.8, 6.375, 5.8, 6.875, 1)
R(S, "Spülküche, Speiseaufzug", "Haubenspüler", 10.15, 1.0, 10.875, 1.75, 1); R(S, "Spülküche, Speiseaufzug", "Spülbecken", 10.275, 1.8, 10.875, 2.4)
R(S, "Heizung, Technik", "Übergabestation Fernwärme", 11.125, 0.3, 11.625, 1.5, 1)
R(S, "Heizung, Technik", "Wärmepumpe", 11.125, 1.8, 11.825, 2.45, 1)
K(S, "Heizung, Technik", "Puffer", 11.65, 3.35, 0.8, 1); K(S, "Heizung, Technik", "Warmwasser", 11.6, 4.45, 0.7, 1)
R(S, "Heizung, Technik", "Verteiler", 11.125, 5.0, 11.375, 6.4, 1)
R(S, "Heizung, Technik", "Hausanschluss", 15.75, 2.45, 16.0, 3.55, 1); R(S, "Heizung, Technik", "Schaltschränke", 15.6, 4.9, 16.0, 6.7, 1)
for z0, z1 in ((7.95, 9.55), (10.45, 12.05)): R(S, "Weinkeller", "Regal", 0, z0, 0.4, z1, 1)
R(S, "Weinkeller", "Regal", 0.8, 7.125, 4.875, 7.525, 1)
R(S, "Weinkeller", "Regal", 4.475, 7.525, 4.875, 9.9, 1); R(S, "Weinkeller", "Regal", 4.475, 11.1, 4.875, 13.275, 1)
R(S, "Weinkeller", "Champagner", 0.4, 13.275, 4.475, 13.875, 1)
R(S, "Weinkeller", "Probiertisch", 1.6, 10.05, 3.2, 10.95)
for cx, cz in ((1.95, 9.75), (2.85, 9.75), (1.95, 11.25), (2.85, 11.25)): K(S, "Weinkeller", "Hocker", cx, cz, 0.38, art="s")
R(S, "Kellergang", "Bankettische", 5.125, 7.6, 5.425, 9.8, 1); R(S, "Kellergang", "Bankettische", 5.125, 11.2, 5.425, 12.8, 1)
for z0 in (7.6, 8.6, 11.2): R(S, "Kellergang", "Rollwagen", 10.275, z0, 10.875, z0 + 0.9)
R(S, "Vorräte", "Regal", 11.125, 7.125, 12.9, 7.525, 1); R(S, "Vorräte", "Regal", 14.1, 7.125, 15.2, 7.525, 1)
R(S, "Vorräte", "Regal", 11.125, 7.525, 11.525, 9.9, 1); R(S, "Vorräte", "Regal", 11.125, 11.1, 11.525, 13.875, 1)
R(S, "Vorräte", "Regal", 11.525, 13.475, 15.6, 13.875, 1)
R(S, "Vorräte", "Horden", 13.0, 9.6, 13.8, 11.2, 1); R(S, "Vorräte", "Horden", 14.0, 9.6, 14.8, 11.2, 1)
R(S, "Waschküche", "Waschkessel", 3.25, 14.73, 4.35, 15.73)
for i, n in enumerate(("Waschmaschine", "Waschmaschine", "Trockner", "Trockner")): R(S, "Waschküche", n, 5.475, 15.4 + i * .78, 6.275, 16.15 + i * .78, 1)
R(S, "Waschküche", "Bügelmangel", 0.7, 19.9, 2.3, 20.5)
R(S, "Lager der Firma", "Regal", 6.525, 14.125, 9.2, 14.725, 1); R(S, "Lager der Firma", "Regal", 12.0, 14.125, 15.6, 14.725, 1)
R(S, "Lager der Firma", "Regal", 7.2, 16.0, 14.6, 16.6, 1); R(S, "Lager der Firma", "Regal", 7.2, 17.8, 13.9, 18.4, 1)
R(S, "Lager der Firma", "Regal", 7.6, 20.4, 10.4, 21.0, 1); R(S, "Lager der Firma", "Regal", 11.6, 20.4, 13.1, 21.0, 1)
R(S, "Lager der Firma", "Schalen Champagnertürme", 15.4, 14.9, 16.0, 15.7, 1)
R(S, "Lager der Firma", "Weihnachtsschmuck", 16.3, 21.3, 17.7, 22.1, 1); R(S, "Lager der Firma", "Weihnachtsschmuck", 14.6, 22.2, 16.0, 23.0, 1)

# ---- Hochparterre ----
H = 1
R(H, "Vestibül", "Konsole", 13.0, 13.425, 14.4, 13.875); R(H, "Vestibül", "Stuhl", 12.35, 13.325, 12.85, 13.875, art="s"); R(H, "Vestibül", "Stuhl", 14.55, 13.325, 15.05, 13.875, art="s")
R(H, "Vestibül", "Läufer", 11.2, 11.0, 16.4, 12.0, art="t")
R(H, "Garderobe", "Garderobenschrank 1908", 14.125, 6.125, 16.0, 6.725, 1)
K(H, "Garderobe", "Schirm", 14.35, 7.05, 0.3); R(H, "Garderobe", "Bank", 15.6, 6.9, 16.0, 8.1)
R(H, "Gäste-WC", "Waschtisch", 13.425, 7.2, 13.875, 7.8, art="n"); R(H, "Gäste-WC", "WC", 12.95, 6.125, 13.35, 6.775, art="n")
R(H, "Halle mit Haupttreppe", "Truhe", 10.325, 8.2, 10.875, 9.6); R(H, "Halle mit Haupttreppe", "Standuhr", 8.0, 13.525, 8.55, 13.875, 1)
R(H, "Speisezimmer", "Teppich", 0.9, 1.6, 7.9, 5.3, art="t")
R(H, "Speisezimmer", "Tafel 5,40 × 1,30", 1.64, 2.79, 7.04, 4.09)
stuehle(H, "Speisezimmer", 1.64, 7.04, 2.79, -1, 8); stuehle(H, "Speisezimmer", 1.64, 7.04, 4.09, 1, 8)
R(H, "Speisezimmer", "Stuhl", 1.14, 3.2, 1.64, 3.68, art="s"); R(H, "Speisezimmer", "Stuhl", 7.04, 3.2, 7.54, 3.68, art="s")
R(H, "Speisezimmer", "Büffet 4 m", 3.4, 6.275, 7.4, 6.875, 1); R(H, "Speisezimmer", "Anrichte", 8.325, 2.6, 8.875, 4.2)
R(H, "Speisekammer", "Regal", 9.125, 2.35, 9.525, 3.375, 1); R(H, "Speisekammer", "Regal", 10.475, 2.3, 10.875, 3.375, 1)
R(H, "Familienküche", "Küchenzeile 4,9 m", 11.125, 0, 16.0, 0.65)
R(H, "Familienküche", "Hochschränke", 11.125, 2.35, 11.725, 4.75, 1)
R(H, "Familienküche", "Sitzbank", 15.55, 0.9, 16.0, 5.0); R(H, "Familienküche", "Tisch 2,20 × 1,00", 14.5, 1.5, 15.5, 3.7)
stuehle_z(H, "Familienküche", 1.5, 3.7, 14.5, -1, 3); R(H, "Familienküche", "Stuhl", 14.76, 3.7, 15.24, 4.2, art="s")
R(H, "Familienküche", "Büffet", 13.0, 5.275, 15.2, 5.875, 1)
R(H, "Bibliothek", "Teppich", 1.0, 8.6, 4.0, 12.4, art="t")
R(H, "Bibliothek", "Bücherschränke 5,4 m", 4.475, 7.125, 4.875, 12.5, 1)
R(H, "Bibliothek", "Schrank", 3.2, 7.125, 4.475, 7.525, 1); R(H, "Bibliothek", "Schrank", 2.2, 13.475, 4.1, 13.875, 1)
R(H, "Bibliothek", "Lesetisch", 1.6, 10.0, 3.4, 10.9); R(H, "Bibliothek", "Stuhl", 2.26, 9.5, 2.74, 10.0, art="s"); R(H, "Bibliothek", "Stuhl", 2.26, 10.9, 2.74, 11.4, art="s")
R(H, "Bibliothek", "Ledersessel", 0.15, 7.15, 1.0, 8.0); R(H, "Bibliothek", "Ledersessel", 0.15, 8.3, 1.0, 9.15); K(H, "Bibliothek", "Tisch", 1.45, 8.15, 0.5)
K(H, "Bibliothek", "Globus", 0.65, 12.5, 0.7)
R(H, "Salon", "Aubusson", 1.2, 15.2, 6.6, 18.4, art="t")
R(H, "Salon", "Sofa Louis-quinze", 2.75, 17.0, 4.85, 17.85); R(H, "Salon", "Tisch", 3.2, 15.9, 4.4, 16.6)
R(H, "Salon", "Fauteuil", 1.7, 15.4, 2.4, 16.15); R(H, "Salon", "Fauteuil", 1.7, 16.35, 2.4, 17.1)
R(H, "Salon", "Fauteuil", 5.2, 15.4, 5.9, 16.15); R(H, "Salon", "Fauteuil", 5.2, 16.35, 5.9, 17.1)
Q(H, "Salon", "Flügel", -0.55, 17.5, 2.11, 1.48, 0); R(H, "Salon", "Noten", 0, 14.7, 0.45, 15.4, 1)
R(H, "Salon", "Vitrine", 8.325, 15.3, 8.875, 16.4, 1)
R(H, "Kaminzimmer", "Perser", 10.2, 15.1, 14.6, 19.0, art="t")
R(H, "Kaminzimmer", "Chesterfield", 10.9, 17.6, 13.1, 18.45); R(H, "Kaminzimmer", "Tisch", 11.4, 16.4, 12.6, 17.0)
R(H, "Kaminzimmer", "Clubsessel", 10.1, 15.0, 11.0, 15.9); R(H, "Kaminzimmer", "Clubsessel", 13.1, 15.0, 14.0, 15.9); K(H, "Kaminzimmer", "Lampe", 13.45, 18.0, 0.4)
R(H, "Kaminzimmer", "Barschrank", 15.5, 14.4, 16.0, 15.6, 1); R(H, "Kaminzimmer", "Sekretär", 9.25, 20.45, 10.15, 21.0, 1)
K(H, "Kaminzimmer", "Spieltisch", 17.0, 22.0, 0.9)
for cx, cz in ((17.0, 21.25), (17.0, 22.75), (16.25, 22.0), (17.75, 22.0)): K(H, "Kaminzimmer", "Stuhl", cx, cz, 0.45, art="s")
# Veranda und Wintergarten (außen)
R(H, "Veranda", "Korbsofa", -3.3, 13.0, -1.5, 13.8); K(H, "Veranda", "Tisch", -2.4, 12.1, 0.8)
for cx, cz in ((-3.35, 11.6), (-1.45, 11.6), (-3.35, 12.6), (-1.45, 12.6)): K(H, "Veranda", "Sessel", cx, cz, 0.7)
for cx, cz in ((-3.85, 6.35), (-0.95, 6.35), (-3.85, 13.65), (-0.95, 13.65)): K(H, "Veranda", "Lorbeer", cx, cz, 0.55, art="p")
K(H, "Wintergarten", "Tisch", 6.15, 23.0, 1.0)
for cx, cz in ((6.15, 22.15), (6.15, 23.85), (5.3, 23.0), (7.0, 23.0)): K(H, "Wintergarten", "Stuhl", cx, cz, 0.5, art="s")
for cz in (22.4, 23.6, 24.8, 26.0): K(H, "Wintergarten", "Palme", 1.45, cz, 0.6, art="p"); K(H, "Wintergarten", "Zitrus", 7.62, cz, 0.6, art="p")
for cx in (2.8, 4.1): K(H, "Wintergarten", "Palme", cx, 26.05, 0.6, art="p")

# ---- Obergeschoss ----
O = 2
R(O, "Galerie", "Läufer", 8.2, 7.6, 10.4, 13.4, art="t")
R(O, "Galerie", "Kommode", 10.375, 9.9, 10.875, 11.3)
R(O, "Gästeflur", "Konsole", 8.575, 5.2, 8.875, 6.2)
R(O, "Wäsche", "Wäscheschrank", 9.125, 1.0, 9.575, 2.4, 1); R(O, "Wäsche", "Wäscheschrank", 10.425, 1.0, 10.875, 2.4, 1); R(O, "Wäsche", "Bügeltisch", 9.4, 0.1, 10.6, 0.48)
R(O, "Gästezimmer 1", "Bett 1,80 × 2,00", 3.275, 1.6, 5.375, 3.5)
R(O, "Gästezimmer 1", "Nachttisch", 4.925, 1.1, 5.375, 1.55); R(O, "Gästezimmer 1", "Nachttisch", 4.925, 3.55, 5.375, 4.0)
R(O, "Gästezimmer 1", "Bergère", 0.15, 3.45, 0.9, 4.25); R(O, "Gästezimmer 1", "Bergère", 0.15, 4.95, 0.9, 5.75); K(O, "Gästezimmer 1", "Tisch", 0.6, 4.6, 0.5)
R(O, "Gästezimmer 1", "Frisiertisch", 1.25, 0, 2.35, 0.5); R(O, "Gästezimmer 1", "Hocker", 1.575, 0.6, 2.025, 1.05, art="s")
R(O, "Gästezimmer 1", "Kleiderschrank", 1.0, 6.275, 2.8, 6.875, 1); R(O, "Gästezimmer 1", "Kofferbock", 3.0, 6.4, 3.7, 6.85)
R(O, "Gästebad 1", "Dusche", 5.625, 0, 6.525, 0.9, art="n"); R(O, "Gästebad 1", "Wanne", 5.625, 0.95, 6.425, 2.65, art="n")
R(O, "Gästebad 1", "Waschtisch", 8.375, 0.5, 8.875, 1.3, art="n"); R(O, "Gästebad 1", "WC", 8.225, 1.6, 8.875, 2.0, art="n"); R(O, "Gästebad 1", "Wärmer", 8.775, 2.2, 8.875, 2.7, art="n")
R(O, "Vorraum", "Wandtischchen", 11.4, 8.525, 12.2, 8.875)
R(O, "Gästezimmer 2", "Bett 1,60 × 2,00", 11.125, 1.5, 13.225, 3.2)
R(O, "Gästezimmer 2", "Nachttisch", 11.125, 1.05, 11.525, 1.45); R(O, "Gästezimmer 2", "Nachttisch", 11.125, 3.25, 11.525, 3.65)
R(O, "Gästezimmer 2", "Sekretär", 15.5, 3.75, 16.0, 4.65); R(O, "Gästezimmer 2", "Stuhl", 15.0, 3.96, 15.5, 4.44, art="s")
R(O, "Gästezimmer 2", "Sessel", 14.2, 0.2, 14.95, 1.0); R(O, "Gästezimmer 2", "Hocker", 14.35, 1.1, 14.8, 1.55, art="s")
R(O, "Gästezimmer 2", "Kleiderschrank", 12.6, 5.275, 13.8, 5.875, 1)
R(O, "Gästebad 2", "Wanne", 13.6, 8.125, 15.3, 8.875, art="n"); R(O, "Gästebad 2", "Waschtisch", 13.6, 6.125, 14.2, 6.625, art="n")
R(O, "Gästebad 2", "WC", 15.2, 6.125, 15.6, 6.775, art="n"); R(O, "Gästebad 2", "Wärmer", 12.625, 6.3, 12.725, 6.8, art="n")
R(O, "Ankleide Eltern", "Schränke", 0.75, 7.125, 4.875, 7.725, 1); R(O, "Ankleide Eltern", "Schränke", 4.275, 7.725, 4.875, 12.6, 1)
R(O, "Ankleide Eltern", "Kommode", 1.9, 10.0, 3.3, 10.6)
R(O, "Ankleide Eltern", "Frisiertisch", 0, 9.4, 0.5, 10.6); R(O, "Ankleide Eltern", "Hocker", 0.6, 9.775, 1.05, 10.225, art="s")
R(O, "Ankleide Eltern", "Bank", 0, 7.85, 0.45, 8.85); R(O, "Ankleide Eltern", "Bank", 0, 12.0, 0.45, 13.0)
R(O, "Ankleide Eltern", "Standspiegel", 3.0, 13.375, 3.7, 13.875, 1)
R(O, "Schlafzimmer Eltern", "Aubusson", 1.0, 15.6, 7.0, 19.6, art="t")
R(O, "Schlafzimmer Eltern", "Bett 2,00 × 2,00", 2.75, 18.8, 4.85, 21.0)
R(O, "Schlafzimmer Eltern", "Nachttisch", 2.15, 20.55, 2.7, 21.0); R(O, "Schlafzimmer Eltern", "Nachttisch", 4.9, 20.55, 5.45, 21.0)
R(O, "Schlafzimmer Eltern", "Bank", 3.1, 18.25, 4.5, 18.7)
R(O, "Schlafzimmer Eltern", "Fauteuil", -1.5, 16.3, -0.8, 17.05); R(O, "Schlafzimmer Eltern", "Fauteuil", -1.5, 17.95, -0.8, 18.7); K(O, "Schlafzimmer Eltern", "Teetisch", -1.15, 17.5, 0.55)
R(O, "Schlafzimmer Eltern", "Kommode", 0.3, 14.125, 1.7, 14.675)
R(O, "Schlafzimmer Eltern", "Lehnstuhl", 7.075, 15.6, 7.875, 16.4); K(O, "Schlafzimmer Eltern", "Lampe", 7.6, 16.75, 0.35)
R(O, "Bad Eltern", "Dusche", 8.125, 14.125, 9.325, 15.125, art="n")
R(O, "Bad Eltern", "Halbhohe Wand", 8.125, 19.3, 9.3, 19.42, art="w")
R(O, "Bad Eltern", "WC", 8.125, 20.45, 8.775, 20.85, art="n"); R(O, "Bad Eltern", "Bidet", 8.125, 19.75, 8.725, 20.15, art="n")
R(O, "Bad Eltern", "Doppelwaschtisch", 11.275, 15.0, 11.875, 16.6, art="n")
R(O, "Bad Eltern", "Wanne 1,80 × 0,80", 10.6, 17.9, 11.4, 19.7, art="n"); R(O, "Bad Eltern", "Wärmer", 11.775, 18.0, 11.875, 18.8, art="n")
R(O, "Vorraum Büro", "Bank", 11.125, 10.0, 11.575, 11.6); R(O, "Vorraum Büro", "Vitrine", 11.6, 9.125, 12.8, 9.525, 1)
R(O, "Salon Bronagh", "Damenschreibtisch", 14.0, 9.125, 15.1, 9.675); R(O, "Salon Bronagh", "Stuhl", 14.31, 9.75, 14.79, 10.2, art="s")
R(O, "Salon Bronagh", "Chaiselongue", 13.5, 13.125, 15.3, 13.875); R(O, "Salon Bronagh", "Bergère", 15.45, 12.45, 16.2, 13.2); K(O, "Salon Bronagh", "Tisch", 16.2, 13.55, 0.45)
R(O, "Büro Mághnus", "Bücher- und Aktenschränke", 12.125, 15.15, 12.575, 21.0, 1)
R(O, "Büro Mághnus", "Tisch 2,20 × 1,00", 13.0, 16.6, 15.2, 17.6)
stuehle(O, "Büro Mághnus", 13.0, 15.2, 16.6, -1, 3); stuehle(O, "Büro Mághnus", 13.0, 15.2, 17.6, 1, 3)
R(O, "Büro Mághnus", "Schreibtisch", 16.2, 21.9, 17.8, 22.7); R(O, "Büro Mághnus", "Stuhl", 16.76, 21.35, 17.24, 21.85, art="s")
R(O, "Büro Mághnus", "Ledersessel", 17.3, 19.7, 18.1, 20.5); R(O, "Büro Mághnus", "Ledersessel", 17.3, 20.6, 18.1, 21.4); K(O, "Büro Mághnus", "Tisch", 18.4, 20.55, 0.45)

# ---- Mansarde ----
D = 3
R(D, "Flur mit Treppe", "Konsole", 10.425, 8.6, 10.875, 9.8); K(D, "Flur mit Treppe", "Garderobe", 10.6, 8.15, 0.45)
R(D, "Flur mit Treppe", "Läufer", 8.3, 7.6, 10.2, 13.4, art="t")
R(D, "Abendkleid-Kammer", "Schränke", 1.0, 7.125, 4.875, 7.725, 1); R(D, "Abendkleid-Kammer", "Schränke", 4.275, 7.725, 4.875, 12.6, 1)
R(D, "Abendkleid-Kammer", "Schränke", 1.0, 7.725, 1.6, 9.2, 1)
R(D, "Abendkleid-Kammer", "Dreiteiliger Spiegel", 1.0, 10.75, 1.4, 11.75, 1); K(D, "Abendkleid-Kammer", "Podest", 2.0, 11.25, 0.9)
K(D, "Abendkleid-Kammer", "Büste", 2.9, 10.1, 0.45); K(D, "Abendkleid-Kammer", "Glätter", 3.5, 10.1, 0.35)
R(D, "Abendkleid-Kammer", "Tischchen", 1.6, 12.3, 2.1, 12.7)
R(D, "Yoga- und Ruheraum", "Yogamatte", 12.6, 8.4, 14.4, 9.0, art="t"); K(D, "Yoga- und Ruheraum", "Korb", 14.65, 9.6, 0.45)
R(D, "Yoga- und Ruheraum", "Spiegel", 11.125, 7.7, 11.225, 9.7)
for cx, cz in ((11.5, 7.5), (11.5, 13.5), (14.62, 13.5)): K(D, "Yoga- und Ruheraum", "Pflanze", cx, cz, 0.5, art="p")
R(D, "Yoga- und Ruheraum", "Shimla 2-Sitzer", 12.1, 13.075, 13.7, 13.875); K(D, "Yoga- und Ruheraum", "Tisch", 14.0, 13.45, 0.45)
R(D, "Yoga- und Ruheraum", "Schreibtisch 1,40 × 0,78", 14.22, 10.8, 15.0, 12.2); R(D, "Yoga- und Ruheraum", "Stuhl", 13.65, 11.26, 14.15, 11.74, art="s")
R(D, "Ankleide Senara", "Schränke", 3.775, 14.8, 4.375, 16.4, 1); R(D, "Ankleide Senara", "Schränke", 3.775, 17.6, 4.375, 20.0, 1)
R(D, "Ankleide Senara", "Bandshirts", 1.0, 17.6, 1.4, 18.8, 1); R(D, "Ankleide Senara", "Kommode", 1.0, 14.6, 1.5, 15.9)
R(D, "Ankleide Senara", "Schuhregal", 1.0, 14.125, 2.2, 14.475)
R(D, "Ankleide Senara", "Frisiertisch", 1.0, 19.55, 2.0, 20.0); R(D, "Ankleide Senara", "Hocker", 1.3, 19.0, 1.7, 19.4, art="s")
R(D, "Ankleide Senara", "Polsterbank", 2.3, 15.35, 2.8, 16.75)
R(D, "Balkon", "Stuhl", -2.05, 17.6, -1.6, 18.05, art="s"); R(D, "Balkon", "Stuhl", -2.05, 18.3, -1.6, 18.75, art="s"); K(D, "Balkon", "Tisch", -1.2, 18.15, 0.5)
R(D, "Bad Senara", "Wanne Monreale", 5.6, 19.3, 7.4, 19.91, art="n"); R(D, "Bad Senara", "Hocker", 4.95, 19.4, 5.35, 19.8, art="s")
K(D, "Bad Senara", "Säule", 7.62, 19.6, 0.3); K(D, "Bad Senara", "Armatur", 6.5, 19.12, 0.18, art="n")
R(D, "Bad Senara", "Waschtisch", 4.8, 14.125, 6.2, 14.675, art="n")
R(D, "Bad Senara", "Dusche", 6.975, 15.15, 7.875, 16.45, art="n")
R(D, "Bad Senara", "WC", 4.625, 17.8, 5.275, 18.2, art="n"); R(D, "Bad Senara", "Wärmer", 7.775, 17.7, 7.875, 18.4, art="n")
R(D, "Wohnzimmer Senara", "Küchenzeile 3,60 m", 14.4, 14.125, 15.0, 17.725, 1)
R(D, "Wohnzimmer Senara", "Kühlschrank Porsche × Smeg", 11.95, 14.125, 12.551, 14.853, 1)
R(D, "Wohnzimmer Senara", "Roborock", 12.6, 14.125, 13.05, 14.6); R(D, "Wohnzimmer Senara", "Weinregal", 13.4, 14.125, 13.9, 14.475, 1)
R(D, "Wohnzimmer Senara", "Lowboard Enjoy 2,40", 8.125, 17.6, 8.585, 20.0)
R(D, "Wohnzimmer Senara", "Sub", 8.65, 19.6, 8.95, 19.95); R(D, "Wohnzimmer Senara", "Sub", 8.65, 17.6, 8.95, 17.95)
R(D, "Wohnzimmer Senara", "Teppich", 9.3, 16.2, 12.6, 19.6, art="t")
R(D, "Wohnzimmer Senara", "Chesterfield Tina 2,40", 11.0, 16.7, 11.86, 19.1)
K(D, "Wohnzimmer Senara", "Novel", 10.1, 17.9, 0.735)
K(D, "Wohnzimmer Senara", "Ständer", 12.25, 16.9, 0.3); K(D, "Wohnzimmer Senara", "Ständer", 12.25, 18.9, 0.3)
Q(D, "Wohnzimmer Senara", "Drehsessel", 10.15, 19.3, 0.8, 0.8, 0)
# Turmzimmer: Himmelbett 180 × 200 (Rahmen 190 × 210) mit dem Kopfende nach Norden
R(D, "Turmzimmer: Schlafzimmer Senara", "Himmelbett 1,80 × 2,00", 15.05, 18.65, 16.95, 20.75)
R(D, "Turmzimmer: Schlafzimmer Senara", "Nachttisch", 14.55, 18.85, 15.0, 19.25); R(D, "Turmzimmer: Schlafzimmer Senara", "Nachttisch", 17.0, 18.85, 17.45, 19.25)
import math as _m
def _polar(r, a): return (TC[0] + r * _m.cos(_m.radians(a)), TC[1] + r * _m.sin(_m.radians(a)))
Q(D, "Turmzimmer: Schlafzimmer Senara", "Shimla 2,20", *_polar(2.12, 176), 2.2, 0.8, 266)
Q(D, "Turmzimmer: Schlafzimmer Senara", "Feincord", *_polar(2.26, 0), 1.12, 0.85, 90)
Q(D, "Turmzimmer: Schlafzimmer Senara", "Chenille", *_polar(2.36, 90), 1.01, 0.69, 0)
K(D, "Turmzimmer: Schlafzimmer Senara", "Bücher", 16.75, 23.05, 0.3)

# ---- Geometrie und Prüfung der Möbel ----
def m_poly(m):
    if m["f"] == "r":
        x0, z0, x1, z1 = m["p"]; return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    if m["f"] == "k":
        cx, cz, d = m["p"]; return [(cx + d / 2 * _m.cos(_m.radians(a)), cz + d / 2 * _m.sin(_m.radians(a))) for a in range(0, 360, 15)]
    cx, cz, b, t, w = m["p"]; c, s = _m.cos(_m.radians(w)), _m.sin(_m.radians(w))
    return [(cx + u * c - v * s, cz + u * s + v * c) for u, v in ((-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2))]

def in_poly(x, z, pts):
    n, ins = len(pts), False
    for i in range(n):
        (x1, z1), (x2, z2) = pts[i], pts[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < x1 + (z - z1) * (x2 - x1) / (z2 - z1): ins = not ins
    return ins

def m_punkte(m, s=0.05, rand=0.02):
    pts = m_poly(m); xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    out = []
    x = min(xs) + rand
    while x <= max(xs) - rand + 1e-9:
        z = min(zs) + rand
        while z <= max(zs) - rand + 1e-9:
            if in_poly(x, z, pts): out.append((x, z))
            z += s
        x += s
    return out

def tuer_sektoren(g):
    """Schwenkbereiche der Innentüren als (Angel, Radius, Richtung offen, Richtung zu) – wie tuer_svg."""
    out = []
    for gg, x, z, w in TUEREN:
        if gg != g: continue
        nb = raeume_um(g, x, z)
        senk = any(abs(r[2] - x) < 1e-6 or abs(r[4] - x) < 1e-6 for r in nb if r[3] + 1e-6 < z < r[5] - 1e-6)
        if senk: links = [r for r in nb if abs(r[4] - x) < 1e-6]; rechts = [r for r in nb if abs(r[2] - x) < 1e-6]
        else: links = [r for r in nb if abs(r[5] - z) < 1e-6]; rechts = [r for r in nb if abs(r[3] - z) < 1e-6]
        ln = links[0][1] if links else "?"; rn = rechts[0][1] if rechts else "?"
        seite = 1 if (ln in FLUR and rn not in FLUR) else (-1 if (rn in FLUR and ln not in FLUR) else 1)
        fl = [(-w / 2, w)] if w < 1.35 else [(-w / 2, w / 2), (w / 2, -w / 2)]
        for anf, L in fl:
            Lb = abs(L); dirn = 1 if L > 0 else -1
            if senk: h = (x, z + anf); e = (x + seite * Lb, z + anf); b = (x, z + anf + dirn * Lb)
            else: h = (x + anf, z); e = (x + anf, z + seite * Lb); b = (x + anf + dirn * Lb, z)
            out.append((h, Lb, e, b, (x, z, w, senk, seite, ln, rn)))
    return out

def im_sektor(px, pz, sek):
    (hx, hz), L, (ex, ez), (bx, bz), _ = sek
    dx, dz = px - hx, pz - hz
    if dx * dx + dz * dz > L * L: return False
    return dx * (ex - hx) + dz * (ez - hz) >= -1e-9 and dx * (bx - hx) + dz * (bz - hz) >= -1e-9

def vor_tuer(g):
    """Freie Fläche vor jeder Tür auf beiden Seiten, 0,6 m tief, so breit wie die Tür (Durchgang)."""
    out = []
    for gg, x, z, w in TUEREN:
        if gg != g: continue
        nb = raeume_um(g, x, z)
        senk = any(abs(r[2] - x) < 1e-6 or abs(r[4] - x) < 1e-6 for r in nb if r[3] + 1e-6 < z < r[5] - 1e-6)
        out.append((x - .7, z - w / 2, x + .7, z + w / 2) if senk else (x - w / 2, z - .7, x + w / 2, z + .7))
    for gg, fas, u, b, ziel in AUSSENTUEREN:
        if gg != g: continue
        if fas == "N": out.append((u - b / 2, 0, u + b / 2, .7))
        if fas == "S": out.append((u - b / 2, 20.3, u + b / 2, 21))
        if fas == "W": out.append((0, u - b / 2, .7, u + b / 2))
        if fas == "R": out.append((15.8, u - b / 2, 16.5, u + b / 2))
    if g == 3: out.append((0.15, 16.35, 1.15, 17.25))   # Gaube als Tür auf den Balkon
    return out

def hindernisse(g):
    """Feste Einbauten: Schornsteine, Kamine, Treppen, Speiseaufzug, Treppenauge."""
    o = []
    for k in KAMINE:
        x, z, s = k[:3]; kx = k[3] if len(k) > 3 else x
        zz = z + .13 if s == "S" else z
        o.append(("Schornstein", (x - .45, zz, x + .45, zz + .6)))
        if g == 1: o.append(("Kamin", (kx - 1.0, zz, kx + 1.0, zz + .6)))
    if g == 2: o += [("Kamin", (3.8, 0, 5.2, .55)), ("Kamin", (3.1, 14.13, 4.5, 14.68))]
    if g in (1, 2): o += [("Treppe", (5.25, 7.25, 7.75, 12.35))]
    if g in (2, 3): o += [("Treppenauge", (5.12, 7.12, 7.87, 12.48))]
    if g in (0, 1): o += [("Speiseaufzug", (9.3, .3, 10.0, 1.0))]
    return o

def fenster_strecken(g):
    """Fenster als Strecken an der Innenkante der Wand: (Achse, fest, von, bis)."""
    fs = []
    if g in (0, 1, 2):
        for fas, us in FENSTER.items():
            for u in us:
                if fas == "W" and g in (1, 2) and 15.6 <= u <= 19.4: continue
                if fas == "W" and g == 1 and u == 10.0: continue
                b = FB[g] / 2
                if fas == "N": fs.append(("z", 0, u - b, u + b))
                if fas == "S": fs.append(("z", 21, u - b, u + b))
                if fas == "W": fs.append(("x", 0, u - b, u + b))
                if fas in ("O1", "O2"): fs.append(("x", 16, u - b, u + b))
                if fas == "R": fs.append(("x", 16.5, u - b, u + b))
        if g == 0: fs.append(("x", 16.5, 11.05, 11.95))
        if g in (1, 2): fs.append(("x", 0, 15.6, 19.4))
    else:
        for fas, us in GAUBEN.items():
            for u in us:
                if fas == "N": fs.append(("z", 1, u - .5, u + .5))
                if fas == "S": fs.append(("z", 20, u - .5, u + .5))
                if fas == "W" and u != 16.8: fs.append(("x", 1, u - .5, u + .5))
                if fas == "O": fs.append(("x", 15, u - .5, u + .5))
        fs.append(("x", 15, 10.9, 12.1))
    return fs

def raum_von(m):
    for r in RAEUME:
        if r[0] == m["g"] and r[1] == m["raum"]: return r
    return None

AUSSEN = {(1, "Veranda"): (-4.2, 6, -0.6, 14), (1, "Wintergarten"): (1, 21.6, 8, 26.5), (3, "Balkon"): None}
def pruefe_moebel():
    meld = []
    for g in GESCHOSSE:
        ms = [m for m in M if m["g"] == g]
        seks = tuer_sektoren(g); frei = vor_tuer(g); hin = hindernisse(g); fen = fenster_strecken(g)
        pk = {id(m): m_punkte(m) for m in ms}
        for m in ms:
            r = raum_von(m); P_ = pk[id(m)]
            if not P_: meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} ohne Fläche"); continue
            if r:
                aus = [p for p in P_ if not drin(r, *p)]
                if r[8] in ("+turm", "turm") and aus: aus = [p for p in aus if not (r[8] == "+turm" and im_turm(*p))]
                if len(aus) > 0: meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} ragt aus dem Raum ({len(aus)} Punkte, z. B. {aus[0][0]:.2f}|{aus[0][1]:.2f})")
            elif (g, m["raum"]) in AUSSEN and AUSSEN[(g, m["raum"])]:
                a, c, b, d = AUSSEN[(g, m["raum"])]
                if any(not (a <= x <= b and c <= z <= d) for x, z in P_): meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} ragt hinaus")
            elif m["raum"] == "Balkon":
                bal = [(0, 15.2), (-2.2, 16.2), (-2.2, 18.8), (0, 19.8)]
                if any(not in_poly(x, z, bal) for x, z in P_): meld.append(f"Mansarde · Balkon: {m['name']} ragt hinaus")
            if m["art"] == "t": continue        # Teppiche liegen unter den Möbeln
            for sek in seks:
                if any(im_sektor(x, z, sek) for x, z in P_):
                    meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} im Schwenkbereich der Tür {sek[4][2]} m bei {sek[4][0]}|{sek[4][1]} ({sek[4][5]} – {sek[4][6]})")
            for a, c, b, d in frei:
                if any(a < x < b and c < z < d for x, z in P_): meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} versperrt den Durchgang einer Tür bei {(a + b) / 2:.2f}|{(c + d) / 2:.2f}")
            for n, (a, c, b, d) in hin:
                if any(a < x < b and c < z < d for x, z in P_): meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} steht in {n}")
            if g in (0, 1, 2, 3) and any(_m.hypot(x - 10, z - 6) < .85 for x, z in P_): meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} in der Dienstbotentreppe")
            if m["hoch"]:
                for ax, f, u0, u1 in fen:
                    if ax == "z" and any(u0 < x < u1 and abs(z - f) < .7 for x, z in P_): meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} (hoch) vor einem Fenster bei x {(u0 + u1) / 2:.2f}")
                    if ax == "x" and any(u0 < z < u1 and abs(x - f) < .7 for x, z in P_): meld.append(f"{GESCHOSSE[g][0]} · {m['raum']}: {m['name']} (hoch) vor einem Fenster bei z {(u0 + u1) / 2:.2f}")
        # Möbel untereinander
        mm = [m for m in ms if m["art"] != "t"]
        for i, a in enumerate(mm):
            pa = m_poly(a)
            for b in mm[i + 1:]:
                if b["raum"] != a["raum"]: continue
                if any(in_poly(x, z, pa) for x, z in pk[id(b)]): meld.append(f"{GESCHOSSE[g][0]} · {a['raum']}: {a['name']} und {b['name']} überschneiden sich")
    return meld

def pruefe_wege(frei_r=0.3):
    """Durchgänge: von jeder Tür eines Raums zu jeder anderen muss ein Weg von 2 × frei_r Breite frei bleiben."""
    meld = []
    for r in RAEUME:
        g = r[0]
        if r[1] in ("Dienstbotentreppe",): continue
        a, c, b, d = netto(r)
        if r[8] in ("+turm", "turm"): a, c, b, d = min(a, TC[0] - TRI), min(c, TC[1] - TRI), max(b, TC[0] + TRI), max(d, TC[1] + TRI)
        if r[8] == "+bow": a = -1.8
        s = 0.05
        nx, nz = int((b - a) / s) + 1, int((d - c) / s) + 1
        hin = [m_poly(m) for m in M if m["g"] == g and m["art"] != "t" and m["raum"] == r[1]]
        fest = [q for _, q in hindernisse(g)]
        frei = {}
        for i in range(nx):
            for j in range(nz):
                x, z = a + i * s, c + j * s
                ok = drin(r, x, z)
                if ok and r[8] == "+turm" and not (a <= x <= b and c <= z <= d): ok = True
                if ok and any(q[0] - frei_r < x < q[2] + frei_r and q[1] - frei_r < z < q[3] + frei_r for q in fest): ok = False
                if ok:
                    # Abstand zur Raumgrenze und zu Möbeln mindestens frei_r
                    for k in range(8):
                        w = k * _m.pi / 4
                        if not drin(r, x + frei_r * _m.cos(w), z + frei_r * _m.sin(w)): ok = False; break
                if ok:
                    for h in hin:
                        xs = [p[0] for p in h]; zs = [p[1] for p in h]
                        if min(xs) - frei_r < x < max(xs) + frei_r and min(zs) - frei_r < z < max(zs) + frei_r:
                            if in_poly(x, z, h) or any(in_poly(x + frei_r * _m.cos(k * _m.pi / 4), z + frei_r * _m.sin(k * _m.pi / 4), h) for k in range(8)): ok = False; break
                frei[(i, j)] = ok
        # Startpunkte: Türmitte, 0,45 m in den Raum
        starts = []
        for gg, x, z, w in TUEREN:
            if gg != g or not (r[2] - 1e-6 <= x <= r[4] + 1e-6 and r[3] - 1e-6 <= z <= r[5] + 1e-6) or r[8] == "turm": continue
            for dx, dz in ((.45, 0), (-.45, 0), (0, .45), (0, -.45)):
                px, pz = x + dx, z + dz
                if drin(r, px, pz) and abs(px - x) + abs(pz - z) > .4:
                    starts.append((f"Tür {x}|{z}", px, pz))
        for gg, fas, u, bt, ziel in AUSSENTUEREN:
            if gg != g: continue
            pt = {"N": (u, .45), "S": (u, 20.55), "W": (.45, u), "R": (16.05, u)}[fas]
            if drin(r, *pt) and r[8] != "turm": starts.append((f"Außentür {ziel.split(',')[0]}", pt[0], pt[1]))
        if g == 3 and r[1] == "Ankleide Senara": starts.append(("Balkontür", 1.45, 16.8))
        if g == 3 and r[1] in ("Wohnzimmer Senara", "Turmzimmer: Schlafzimmer Senara"):
            pt = TC[0] + (TRA + .5 if r[1] == "Wohnzimmer Senara" else TRI - .5) * _m.cos(_m.radians(220)), TC[1] + (TRA + .5 if r[1] == "Wohnzimmer Senara" else TRI - .5) * _m.sin(_m.radians(220))
            starts.append(("Durchgang Turm", pt[0], pt[1]))
            if r[1].startswith("Turmzimmer"): starts += [("Mitte vor dem Bett", 16.0, 21.6), ("Bett links", 14.75, 19.9), ("Bett rechts", 17.25, 19.9)]
        if len(starts) < 2: continue
        def nah(px, pz):
            i0, j0 = round((px - a) / s), round((pz - c) / s)
            best = None
            for di in range(-6, 7):
                for dj in range(-6, 7):
                    if frei.get((i0 + di, j0 + dj)):
                        dd = di * di + dj * dj
                        if best is None or dd < best[0]: best = (dd, (i0 + di, j0 + dj))
            return best[1] if best else None
        knoten = [(n, nah(px, pz)) for n, px, pz in starts]
        for n, k in knoten:
            if k is None: meld.append(f"{GESCHOSSE[g][0]} · {r[1]}: an der {n} ist kein Platz von {2 * frei_r:.2f} m frei")
        ks = [(n, k) for n, k in knoten if k]
        if not ks: continue
        seen = {ks[0][1]}; todo = [ks[0][1]]
        while todo:
            i, j = todo.pop()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (i + di, j + dj)
                if frei.get(q) and q not in seen: seen.add(q); todo.append(q)
        for n, k in ks[1:]:
            if k not in seen: meld.append(f"{GESCHOSSE[g][0]} · {r[1]}: kein freier Weg von {2 * frei_r:.2f} m zwischen {ks[0][0]} und {n}")
    return meld

FARBE_M = {"m": "neben", "s": "neben", "n": "nass", "p": "gruen", "w": "stein"}
def moebel_svg(g):
    o = [f'<!-- Möblierung {GESCHOSSE[g][0]} (Entwurf 24.12.2026) -->']
    for m in M:
        if m["g"] != g: continue
        pts = " ".join(f"{x:.3f},{z:.3f}" for x, z in m_poly(m))
        if m["art"] == "t":
            o.append(f'<polygon points="{pts}" fill="none" stroke="{P["schrift3"]}" stroke-width="0.03" stroke-dasharray="0.12 0.08"/><!-- {m["raum"]}: {m["name"]} -->')
            continue
        o.append(f'<polygon points="{pts}" fill="{P[FARBE_M[m["art"]]]}" stroke="{P["kontur"]}" stroke-width="0.03"/><!-- {m["raum"]}: {m["name"]} -->')
    return o

def moebel_text(g):
    """Beschriftung der größeren Möbel, nur wenn sie hineinpasst (Leitfaden Pläne 4)."""
    o = []
    for m in M:
        if m["g"] != g or m["art"] in "tsp" or m["f"] == "k": continue
        pts = m_poly(m); xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        b, t = max(xs) - min(xs), max(zs) - min(zs)
        cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
        name = m["name"]; lang, kurz = max(b, t), min(b, t)
        gr = min(0.22, 0.9 * lang / (0.55 * len(name)), kurz * 0.7)
        if gr < 0.11: continue
        if t > b * 1.3:
            o.append(f'<text x="{cx:.2f}" y="{cz:.2f}" font-family="Georgia, serif" font-size="{gr:.3f}" fill="{P["schrift2"]}" text-anchor="middle" dominant-baseline="central" transform="rotate(-90 {cx:.2f} {cz:.2f})">{name}</text>')
        else:
            o.append(f'<text x="{cx:.2f}" y="{cz:.2f}" font-family="Georgia, serif" font-size="{gr:.3f}" fill="{P["schrift2"]}" text-anchor="middle" dominant-baseline="central">{name}</text>')
    return o

def freier_platz(g, r, breite, hoehe=0.85):
    """Nächster freier Platz zur Raummitte für die Raumbeschriftung in der möblierten Fassung:
    frei von Möbeln (auch Teppichkanten), Schwenkbereichen, Türdurchgängen und Einbauten."""
    a, c, b, d = netto(r)
    if r[8] == "turm": a, c, b, d = TC[0] - 2.4, TC[1] - 2.4, TC[0] + 2.4, TC[1] + 2.4
    cx, cz = (a + b) / 2, (c + d) / 2
    hin = [m_poly(m) for m in M if m["g"] == g and m["art"] != "t"]
    tep = [m_poly(m) for m in M if m["g"] == g and m["art"] == "t"]
    seks = tuer_sektoren(g); fest = [q for _, q in hindernisse(g)] + vor_tuer(g)
    kandidaten = []
    x = a + breite / 2 + .05
    while x <= b - breite / 2 - .05:
        z = c + hoehe / 2 + .05
        while z <= d - hoehe / 2 - .05:
            kandidaten.append((_m.hypot(x - cx, z - cz), x, z)); z += .1
        x += .1
    for _, x, z in sorted(kandidaten):
        pts = [(x - breite / 2 + i * breite / 8, z - hoehe / 2 + j * hoehe / 4) for i in range(9) for j in range(5)]
        if not all(drin(r, *p) for p in pts): continue
        if any(in_poly(px, pz, h) for h in hin for px, pz in pts): continue
        if any(len({in_poly(px, pz, t) for px, pz in pts}) > 1 for t in tep): continue
        rect = [(x - breite / 2, z - hoehe / 2), (x + breite / 2, z - hoehe / 2), (x + breite / 2, z + hoehe / 2), (x - breite / 2, z + hoehe / 2)]
        if any(in_poly(hx, hz, rect) for h in hin for hx, hz in h): continue
        if any(im_sektor(px, pz, sk) for sk in seks for px, pz in pts): continue
        if any(q[0] < px < q[2] and q[1] < pz < q[3] for q in fest for px, pz in pts): continue
        return x, z
    return None

def blatt(moebliert):
    B, H = 70, 77
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" width="{B * PX}" height="{H * PX}">',
         f'<!-- Maßstab 1 : 50, 1 m = {PX} px. Villa Kurstraße 5, Grundrisse {"möbliert" if moebliert else "unmöbliert"} (Entwurf) -->',
         f'<rect width="{B}" height="{H}" fill="{P["papier"]}"/>']
    for g, (ox, oy) in LAGE.items():
        o.append(f'<g transform="translate({ox},{oy})">')
        o += geschoss_svg(g, moebliert)
        o.append('</g>')
    # Nordpfeil, Maßstab, Legende, Titel
    o.append(f'<path d="M66 1.2 l-0.6 1.6 l1.2 0 z" fill="{P["kontur"]}"/>' + T(66, 3.6, "N", 0.6, fett=True))
    o.append(f'<rect x="4" y="71.0" width="5" height="0.2" fill="{P["kontur"]}"/><rect x="4" y="71.0" width="1" height="0.2" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.03"/><rect x="6" y="71.0" width="1" height="0.2" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.03"/><!-- Maßstabsleiste 5 m -->')
    o.append(T(4, 70.6, "0", 0.35) + T(9, 70.6, "5 m", 0.35) + T(6.5, 72.0, "Maßstab 1 : 50", 0.35, P["schrift2"]))
    leg = [(P["stein"], "Mauerwerk, Kalkstein"), (P["sockel"], "Souterrain, Granitsockel"), (P["raum"], "Wohnräume"), (P["neben"], "Neben- und Abstellflächen, Abseiten"),
           (P["glas"], "Fenster, Wintergarten"), (P["weg"], "Außentür, Portikus, Veranda, Balkon"), (P["treppe"], "Treppe, roter Pfeil aufwärts"), (P["kamin"], "Schornstein, Speiseaufzug")]
    for k, (f, s) in enumerate(leg):
        x, y = 14 + (k % 2) * 17, 70.4 + (k // 2) * 0.8
        o.append(f'<rect x="{x}" y="{y}" width="0.8" height="0.5" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>' + T(x + 1.1, y + .42, s, 0.38, anker="start"))
    o.append(T(49, 71.0, "gestrichelt: Dachschräge 2,0 m (Mansarde), Schwenkbereich der Türen", 0.34, P["schrift2"], anker="start"))
    o.append(T(35, 2.6, f'{TITEL} · {"möbliert" if moebliert else "unmöbliert"} · Entwurf', 1.0, fett=True))
    o.append('</svg>')
    return "\n".join(o)

def pruefe():
    meld = []
    for gg, x, z, w in TUEREN:
        nb = raeume_um(gg, x, z)
        if len(nb) < 2: meld.append(f"Geschoss {gg}: Tür bei {x}|{z} hat nur {len(nb)} Raum")
    # Erreichbarkeit über Türen je Geschoss
    for g in GESCHOSSE:
        rs = [r[1] for r in RAEUME if r[0] == g]
        kanten = {n: set() for n in rs}
        for gg, x, z, w in TUEREN:
            if gg != g: continue
            nb = [r[1] for r in raeume_um(g, x, z)]
            for a in nb:
                for b in nb:
                    if a != b: kanten[a].add(b)
        start = {0: "Dienstbotentreppe", 1: "Vestibül", 2: "Galerie", 3: "Flur mit Treppe"}[g]
        if g == 3: kanten.setdefault("Wohnzimmer Senara", set()).add("Turmzimmer: Schlafzimmer Senara")
        seen, todo = {start}, [start]
        while todo:
            a = todo.pop()
            for b in kanten.get(a, ()):
                if b not in seen: seen.add(b); todo.append(b)
        for n in rs:
            if n not in seen: meld.append(f"{GESCHOSSE[g][0]}: {n} nicht erreichbar")
    if not any(t[0] == 0 for t in AUSSENTUEREN): meld.append("Souterrain: kein Zugang von außen (Lieferungen Festküche, Lager der Firma)")
    return meld

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--liste" in a:
        # Zeilen für die Weltdatenbank (Leitfaden Pläne, 11a): „Geschoss  Raum  15.1 m²  Wohnfläche  15.1 m²“, Raumnamen wie im Hausbuch
        BUCHNAME = {"Spülküche, Speiseaufzug": "Spülküche mit Speiseaufzug", "Heizung, Technik": "Heizung und Technik",
                    "Lager der Firma": "Lager der Firma mit Turmkeller", "Kaminzimmer": "Kaminzimmer mit Turm",
                    "Ankleide Eltern": "Ankleide der Eltern", "Schlafzimmer Eltern": "Schlafzimmer der Eltern",
                    "Bad Eltern": "Bad der Eltern", "Büro Mághnus": "Büro Mághnus mit Turm"}
        for g in GESCHOSSE:
            for r in RAEUME:
                if r[0] != g: continue
                f, wf = flaeche(r), wohnflaeche(r)
                print(f"{GESCHOSSE[g][0]:<14}{BUCHNAME.get(r[1], r[1]):<34}{f:7.1f} m²   Wohnfläche {wf:6.1f} m²" + ("  (Nebenfläche)" if wf == 0 else ""))
    elif "--pruefen" in a:
        m = pruefe() + pruefe_moebel() + pruefe_wege(0.3) + [w + ' (unter 0,75 m)' for w in pruefe_wege(0.375) if w not in pruefe_wege(0.3)]; print("\n".join(m)); print(f"{len(m)} Befunde")
    else:
        for moebliert, datei in ((False, "Kurstrasse_5_Grundrisse.svg"), (True, "Kurstrasse_5_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(moebliert)); print(os.path.join(HIER, datei))
