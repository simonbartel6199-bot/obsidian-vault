#!/usr/bin/env python3
"""Lageplan der Villa Kurstraße 5, Klosterbrunn, mit Garten.

Maßstab 1 : 200 · 1 m = 10 px (Leitfaden Pläne). 1 Einheit im Quelltext = 1 m, Norden oben, Osten rechts.
Nullpunkt wie in den Grundrissen: Innenecke Nordwest des Hauptbaus.
Lage im Stadtplan: Plan (x|z) = Stadtplan (x + 9632 | z + 9380,5). Die Kurstraße (8 m) endet im Stadtplan bei x 9680,
y 9392, das ist hier x 48, z 11,5 – direkt vor dem Tor. Grundstück 100 x 82 m (ca. 0,82 ha, bestätigt 23.12.2026),
im Stadtplan x 9578–9678, y 9358,5–9440,5; westlich davon Wiese im Landschaftsschutzgebiet, Talschotter.
Garten im gemischten Stil (regelmäßig am Haus, landschaftlich nach Westen), wie im 3D-Modell.

Palette (Leitfaden Pläne, Standardpalette und Projektfarben):
  Grün, Bäume #5f8a4a · helles Grün, Rasen #8fa87a · Wasser #2f6b9e · Kontur #2a2622 · Schrift #1a1a1a / #5a584f / #7a766a
  Papier #f4f1ea · Weg, Kies #cbbfa2 · Bau, Erde #5c5442 · Akzent Rot #8a1216
  Projekt: Gartenmöbel #e4ded0 (wie Nebenflächen der Grundrisse) · Kalkstein #d9cfb8 · Schiefer #5a6070 · Kupfer #5fa08a · Rosen #b8506a · Nadelbaum #2f5a3a · Blutbuche #5a2a35 · Glas #9fc3d9
Kein Zufall, nur Python 3.  Aufruf: python3 Kurstrasse_5_Lageplan.py  (zwei SVG neben dem Skript: Lageplan unmöbliert,
Garten möbliert = möblierte Gartenzeichnung nach Leitfaden Hausbuch 8; Möbel in realen Maßen, 24.12.2026)
"""
import os, math
HIER = os.path.dirname(os.path.abspath(__file__))
PX = 10
P = dict(gruen="#5f8a4a", rasen="#8fa87a", wasser="#2f6b9e", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         schrift3="#7a766a", papier="#f4f1ea", weg="#cbbfa2", erde="#5c5442", rot="#8a1216", kalk="#d9cfb8",
         schiefer="#5a6070", kupfer="#5fa08a", rose="#b8506a", nadel="#2f5a3a", blutbuche="#5a2a35", glas="#9fc3d9",
         wiese="#c9d6b0", strasse="#e8e4da")
o = []
def w(s): o.append(s)
def rect(x, y, b, h, f, k, sw=0.08, extra=""):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
def kreis(x, y, r, f, k, sw=0.08, extra=""):
    w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
def poly(pts, f, k, sw=0.08):
    w(f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}"/><!-- {k} -->')
def linie(pts, f, b, k):
    w(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in pts)}" fill="none" stroke="{f}" stroke-width="{b}" stroke-linecap="round" stroke-linejoin="round"/><!-- {k} -->')
def T(x, y, t, g=1.4, f=None, kursiv=False, fett=False, anker="middle"):
    w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{g}" text-anchor="{anker}" fill="{f or P["schrift"]}"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{t}</text>')

def catmull(pts, n=12):
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1]); return out

X0, Z0, X1, Z1 = -54, -22, 46, 60
VB = (-62, -34, 126, 113)
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}" width="{VB[2] * PX}" height="{VB[3] * PX}">')
w(f'<!-- Maßstab 1 : 200, 1 m = {PX} px. Villa Kurstraße 5, Lageplan mit Garten -->')
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="{P["papier"]}"/>')
rect(VB[0], -26, VB[2], 89, P["wiese"], "Wiese im Landschaftsschutzgebiet rund um das Grundstück", sw=0)
# Kurstraße bis zum Tor
w(f'<path d="M{VB[0] + VB[2]},7.5 H52 A4,4 0 0 0 52,15.5 H{VB[0] + VB[2]}" fill="{P["strasse"]}" stroke="{P["kontur"]}" stroke-width="0.12"/><!-- Kurstraße 8 m, Ende vor dem Tor (Stadtplan x 9680, y 9392) -->')
T(57, 12.0, "Kurstraße", 1.6, P["schrift2"], kursiv=True)
# Grundstück und Einfriedung
rect(X0, Z0, X1 - X0, Z1 - Z0, P["rasen"], "Grundstück 100 x 82 m, ca. 0,82 ha", sw=0)
for (ax, az), (bx_, bz) in (((X0, Z0), (X1, Z0)), ((X1, Z0), (X1, 9.5)), ((X1, 13.5), (X1, Z1)), ((X1, Z1), (X0, Z1)), ((X0, Z1), (X0, Z0))):
    w(f'<line x1="{ax}" y1="{az}" x2="{bx_}" y2="{bz}" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- Einfriedung: Kalksteinsockel 0,6 m, Eisengitter bis 1,9 m, Pfeiler alle 3 m -->')
for z in (9.1, 13.9): rect(X1 - .5, z - .4, 1.0, 0.8, P["kalk"], "Torpfeiler mit Vase")
T(X1 + 1.2, 6.6, "Tor", 1.1, P["schrift2"], kursiv=True, anker="start")
# Zufahrt und Vorplatz der Remise
rect(21.3, 9.5, X1 - 21.3, 4.0, P["weg"], "Zufahrt, Kies, 4 m, vom Tor zum Portikus", sw=0.05)
rect(27, 5.5, 13.5, 4.0, P["weg"], "Vorplatz der Remise, gepflastert", sw=0.05)
rect(18.5, 13.5, 2.0, 19.5, P["weg"], "Kiesweg vom Portikus zum Parterre", sw=0.04)
# Remise
rect(27, -2, 13.5, 7.5, P["schiefer"], "Remise von 1908, heute Garage für vier Autos, 13,5 x 7,5 m, Mansarddach aus Schiefer, oben Kutscherwohnung", sw=0.15)
for i in range(4): rect(27 + 3.375 * i + .4, 5.1, 2.6, 0.4, P["erde"], "Bogentor 2,6 m")
T(33.75, 2.4, "Remise", 1.4, P["papier"], fett=True)
T(33.75, 4.0, "Garage für 4 Autos", 0.9, P["papier"])
# Haus: Umriss mit Außenwänden (Hochparterre 0,6 m)
poly([(-0.6, -0.6), (16.6, -0.6), (16.6, 8.5), (17.1, 8.5), (17.1, 14.5), (16.6, 14.5), (16.6, 21.6), (-0.6, 21.6)], P["schiefer"], "Villa, Hauptbau 17,2 x 22,2 m außen, Mansarddach aus Schiefer", sw=0.15)
poly([(-0.6, 15.2), (-2.4, 16.1), (-2.4, 18.9), (-0.6, 19.8)], P["kalk"], "Bow-Window, oben Balkon")
kreis(16, 21, 3.2, P["kupfer"], "Eckturm Ø 6,4 m, Kupferkuppel bis +22,4 m", sw=0.15)
rect(-4.2, 6, 3.6, 8, P["kupfer"], "Veranda, Kupferdach auf Gusseisen")
for i in range(8): rect(-4.2 - (i + 1) * .32, 8.6, .32, 2.8, P["kalk"], "Stufe", sw=0.02)
rect(17.1, 9.3, 1.5, 4.4, P["glas"], "Portikus mit Marquise aus Glas")
for i in range(8): rect(18.6 + i * .32, 9.6, .32, 3.8, P["kalk"], "Stufe der Freitreppe", sw=0.02)
for z in (9.4, 13.6): kreis(21.8, z, .35, P["erde"], "Kandelaber an der Freitreppe", sw=0.04)
rect(1, 21.6, 7, 4.9, P["glas"], "Wintergarten 7 x 5,5 m, Glasdach")
for x, z in ((4.5, 0), (3.8, 14), (12.5, 14)): rect(x - .45, z - .35, .9, .7, P["kalk"], "Schornstein", sw=0.04)
T(7.8, 8.2, "Villa", 2.2, P["papier"], fett=True)
T(7.8, 10.6, "Kurstraße 5", 1.2, P["papier"])
# Terrasse vor Wintergarten und Salon (+1,0 m), Balustrade, Freitreppe in der Salonachse (x 4,5)
poly([(-4, 21.6), (1, 21.6), (1, 26.5), (8, 26.5), (8, 21.6), (12.4, 21.6), (12.4, 26.5), (13, 26.5), (13, 31), (-4, 31)], P["kalk"], "Terrasse +1,0 m, Kalksteinplatten, Balustrade mit Vasen")
for i in range(5): rect(2 - i * .15, 31 + i * .4, 5 + i * .3, .4, P["kalk"], "Stufe der Terrassentreppe", sw=0.02)
T(-1.6, 29.4, "Terrasse", 1.0, P["schrift2"], kursiv=True)
# Rasenparterre mit vier Rosenbeeten und Brunnen
rect(-7.5, 34, 24, 23, P["rasen"], "Rasenparterre 24 x 23 m", sw=0.05)
rect(3.5, 33.0, 2.0, 24.0, P["weg"], "Kiesweg in der Salonachse", sw=0.03)
rect(-7.5, 44.9, 24, 2.2, P["weg"], "Kiesweg quer", sw=0.03)
for x, z in ((-6.5, 35), (6.5, 35), (-6.5, 48), (6.5, 48)):
    rect(x, z, 8.5, 8.5, P["gruen"], "niedrige Hecke um das Rosenbeet", sw=0.04)
    rect(x + .4, z + .4, 7.7, 7.7, P["rose"], "Rosenbeet, winterharte Sorten", sw=0.03)
kreis(4.5, 46, 3.1, P["kalk"], "Brunnen Ø 6 m, Kalkstein, Schale mit Fontäne; im Winter leer")
kreis(4.5, 46, 2.75, P["wasser"], "Wasserfläche", sw=0)
kreis(4.5, 46, .9, P["kalk"], "Schale", sw=0.04)
T(21.0, 50.5, "Rasenparterre", 1.0, P["schrift2"], kursiv=True, anker="start")
# Umgang um das Parterre
rect(-9.5, 33, 2, 25, P["weg"], "Kiesweg West", sw=0.03); rect(16.5, 33, 2, 25, P["weg"], "Kiesweg Ost", sw=0.03); rect(-9.5, 57, 28, 2, P["weg"], "Kiesweg Süd", sw=0.03)
# Landschaftsteil: zwei geschwungene Wege
linie(catmull([(-9.5, 45), (-18, 40), (-26, 30), (-32, 22), (-40, 18), (-46, 18)]), P["weg"], 2.0, "geschwungener Weg vom Parterre zum Pavillon, 2 m")
linie(catmull([(-4, 21), (-8, 12), (-16, 4), (-26, -2), (-38, 0), (-46, 14)]), P["weg"], 1.8, "geschwungener Weg von der Terrasse durch den Landschaftsteil zum Pavillon, 1,8 m")
# Pavillon auf dem Hügel
kreis(-46, 16, 9, "#a7bb8e", "kleiner Hügel, ca. 1,2 m hoch", sw=0.05)
poly([(-46 + 3.4 * math.cos(math.pi / 8 + k * math.pi / 4), 16 + 3.4 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], P["kupfer"], "Pavillon Ø 6,8 m, acht Säulen, Kupferdach")
T(-46, 27.2, "Pavillon", 1.1, P["schrift2"], kursiv=True)
# Teich mit Schilf, Birken und Bank
w(f'<ellipse cx="-22" cy="51" rx="5.3" ry="3.3" fill="{P["kalk"]}" stroke="{P["kontur"]}" stroke-width="0.06"/><!-- Steinrand des Teichs -->')
w(f'<ellipse cx="-22" cy="51" rx="5.15" ry="3.15" fill="{P["wasser"]}"/><!-- Teich ca. 10 x 6 m -->')
for k in range(14):
    a = 2.3 + k * .12; kreis(-22 + math.cos(a) * 4.9, 51 + math.sin(a) * 2.9, .2, "#7f8f45", "Schilf", sw=0)
rect(-23.2, 55.2, 2.4, .6, P["erde"], "Bank am Teich", sw=0.03)
T(-22, 51.5, "Teich", 1.0, P["papier"], kursiv=True)
# Küchengarten nördlich des Hauses, ummauert
rect(2, -20, 22, 15, "#d9ccb0", "Küchengarten 22 x 15 m, Kalksteinmauer 1,6 m, Tor zur Küche")
for i in range(3):
    for j in range(2): rect(3.2 + i * 7, -18.0 + j * 5.8, 5.2, 4.6, P["erde"], "Gemüsebeet", sw=0.03)
rect(3, -19.2, 20, 0.8, P["glas"], "Frühbeete an der Südseite der Nordmauer", sw=0.03)
rect(3.2, -7.0, 7.3, 1.4, "#7a8f4a", "Kräuterbeet West, beiderseits des Tors", sw=0.03); rect(14.5, -7.0, 7.9, 1.4, "#7a8f4a", "Kräuterbeet Ost, beiderseits des Tors", sw=0.03)
rect(5.0, -1.8, 4.0, 1.2, P["kalk"], "Kellertreppe 9 Stufen abwärts nach Osten zur Festküche im Souterrain, Gitterbrüstung", sw=0.05)
rect(5.0, -4.0, 22.0, 2.0, P["weg"], "Lieferweg 2 m vom Vorplatz der Remise an der Nordseite entlang zur Kellertreppe", sw=0.03)
rect(25.0, -4.0, 2.0, 13.5, P["weg"], "Lieferweg an der Westseite der Remise, von der Zufahrt nach Norden", sw=0.03)
# Außentreppe zur Gästewohnung an der Westgiebelseite (Hausbuch Kapitel 1, 26.12.2026): Kalkstein mit Eisengeländer, 1,0 m breit,
# 18 Steigungen zu rund 17,8 cm auf rund 3,2 m, 17 Auftritte zu 28 cm = 4,76 m, von Süden nach Norden steigend; oben Podest 1,0 x 1,2 m
# vor der Tür im Westgiebel. Der Lieferweg bleibt daneben 1,0 m breit.
for i in range(17): rect(26.0, 3.96 - (i + 1) * 0.28, 1.0, 0.28, P["kalk"], "Stufe der Außentreppe zur Gästewohnung", sw=0.02)
rect(26.0, -2.0, 1.0, 1.2, P["kalk"], "Podest der Außentreppe vor der Tür im Westgiebel, 1,0 x 1,2 m", sw=0.04)
w('<line x1="26.5" y1="3.7" x2="26.5" y2="-0.9" stroke="#8a1216" stroke-width="0.08"/><!-- Laufrichtung der Außentreppe -->')
poly([(26.3, -0.9), (26.7, -0.9), (26.5, -1.4)], "#8a1216", "Pfeil aufwärts nach Norden", sw=0)
w(f'<line x1="11" y1="-5" x2="14" y2="-5" stroke="{P["rasen"]}" stroke-width="0.4"/><!-- Tor des Küchengartens, 3 m -->')
T(24.8, -12.5, "Küchengarten", 1.1, P["schrift2"], kursiv=True, anker="start")
# ---- Garten, feste Anlagen (24.12.2026, Hausbuch Kapitel 5) ----
# Rundweg aus Kies 1,5 m am Rand: Küchengarten, Gürtel aus Nadelbäumen, Pavillon, Linden, Teich, Kiesweg am Parterre
RUNDWEG = [(-8.0, 22.0), (-8.0, -4.0), (0.6, -4.0), (0.6, -20.4), (-52.4, -20.4), (-52.4, 10.5), (-50.6, 13.0), (-50.6, 19.0),
           (-52.4, 21.5), (-52.4, 58.3), (-30.0, 58.6), (-22.0, 57.6), (-14.0, 58.3), (-9.5, 58.0), (-8.5, 57.0), (-8.5, 33.5), (-8.0, 31.0), (-8.0, 22.0)]
RUNDWEG_LAENGE = sum(math.hypot(RUNDWEG[i + 1][0] - RUNDWEG[i][0], RUNDWEG[i + 1][1] - RUNDWEG[i][1]) for i in range(len(RUNDWEG) - 1))
linie(RUNDWEG, P["weg"], 1.5, f"Rundweg aus Kies 1,5 m, rund {RUNDWEG_LAENGE:.0f} m, am Rand des Grundstücks")
# Laubengang aus Gusseisen über dem Kiesweg Ost, 25 m, Bögen alle 2,5 m, Blauregen und Kletterrosen
rect(16.3, 33.0, 2.4, 25.0, "none", "Laubengang aus Gusseisen 2,4 x 25 m über dem Kiesweg Ost, Blauregen und Kletterrosen", sw=0.12)
for i in range(11): w(f'<line x1="16.3" y1="{33 + i * 2.5}" x2="18.7" y2="{33 + i * 2.5}" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- Bogen des Laubengangs -->')
# Geschnittene Hainbuchenhecke östlich des Laubengangs mit drei Nischen für Bänke
NISCHEN = (38.5, 45.5, 52.5)
z = 33.5
for zn in NISCHEN + (58.0,):
    if zn < 58: rect(19.0, z, 0.8, zn - 1.1 - z, P["gruen"], "Hainbuchenhecke, geschnitten, 1,6 m hoch", sw=0.04); rect(19.8, zn - 1.1, 0.8, 2.2, P["gruen"], "Hecke hinter der Nische", sw=0.04); z = zn + 1.1
    else: rect(19.0, z, 0.8, 58.0 - z, P["gruen"], "Hainbuchenhecke, geschnitten", sw=0.04)
# Grillplatz östlich des Parterres an der Zufahrt: Kalksteinpflaster 8 x 6,5 m, gemauerter Grill
rect(22.0, 15.5, 8.0, 6.5, P["kalk"], "Grillplatz, Kalksteinpflaster 8 x 6,5 m", sw=0.05)
rect(27.4, 16.0, 2.4, 0.8, P["erde"], "gemauerter Grill aus Kalkstein und Ziegel mit Arbeitsplatte, 2,4 x 0,8 m", sw=0.05)
rect(20.5, 18.2, 1.5, 1.2, P["weg"], "Kiesweg vom Weg zum Portikus zum Grillplatz", sw=0.03)
for x, zz in ((22.2, 15.7), (29.8, 15.7), (22.2, 21.8), (29.8, 21.8)): kreis(x, zz, 0.12, P["kontur"], "Mast für die Lichterketten", sw=0)
T(26.0, 23.3, "Grillplatz", 0.9, P["schrift2"], kursiv=True)
T(28.5, 37.0, "Gartenwiese", 1.1, P["schrift2"], kursiv=True)
T(21.0, 52.0, "Laubengang", 0.8, P["schrift2"], kursiv=True, anker="start")
# Geräteschuppen östlich der Remise, 4 x 6 m, Kalkstein, Satteldach aus Schiefer, Zugang vom Vorplatz
rect(40.5, 4.5, 4.5, 5.0, P["weg"], "Vorplatz vor dem Geräteschuppen, gepflastert", sw=0.04)
rect(41.0, -1.5, 4.0, 6.0, P["schiefer"], "Geräteschuppen 4 x 6 m, Kalkstein, Satteldach aus Schiefer", sw=0.12)
w(f'<line x1="43" y1="-1.5" x2="43" y2="4.5" stroke="{P["papier"]}" stroke-width="0.06"/><!-- First des Satteldachs -->')
rect(42.3, 4.35, 1.4, 0.3, P["erde"], "Tor des Schuppens 1,4 m", sw=0.03)
T(43.0, -2.4, "Schuppen", 0.8, P["schrift2"], kursiv=True)
# Bäume (Kronen maßstäblich)
def baum(x, z, r, f, k): kreis(x, z, r, f, k, sw=0.05, extra='fill-opacity="0.85"')
baum(-24, 32, 8, P["blutbuche"], "Blutbuche, Solitär, um 1908 gepflanzt")
for x, z in ((-44, 44), (-37, 51), (-47, 53), (-40, 38)): baum(x, z, 5.5, P["gruen"], "Linde (Lindengruppe)")
for x, z in ((41, 26), (41, 40), (36, 54)): baum(x, z, 4.5, "#4d7a3e", "Rosskastanie an der Ostgrenze")
for x, z in ((-50, -16), (-34, -16), (-12, 56)): baum(x, z, 4.5, "#8f9a3a", "Zucker-Ahorn")
for x, z in ((-20, -14), (-6, 58), (42, -16)): baum(x, z, 3.5, P["gruen"], "Laubbaum")
for i, (x, z) in enumerate(((-46, -16), (-28, -17), (-4, -17), (-51, -2), (-51, 8), (-51, 30), (-51, 40))):
    baum(x, z, 3.6 if i % 2 else 3.0, P["nadel"], "Douglasie" if i % 2 else "Weiß-Fichte")
for i, (x, z) in enumerate(((-14, 26), (-33, 8), (-18, -6), (-38, 30), (-30, 58), (-14, 46), (26, 57), (44, 48), (30, -17))):
    baum(x, z, 3 + i % 3 * .6, "#6f9a44", "Laubbaum im Landschaftsteil")
for x, z in ((-17, 54), (-27, 55.5), (-25, 46)): baum(x, z, 2.2, "#a9c46a", "Birke am Teich")
T(-24, 41.8, "Blutbuche", 1.0, P["schrift2"], kursiv=True)
T(-33.0, 45.0, "Linden", 1.0, P["schrift2"], kursiv=True, anker="start")
# ---- Möblierte Gartenzeichnung (24.12.2026): Möbel in realen Maßen, nur in der möblierten Fassung ----
MOEBEL_AB = len(o)
M_FARBE = "#e4ded0"
def mr(x0, z0, x1, z1, k, f=M_FARBE): rect(x0, z0, x1 - x0, z1 - z0, f, k, sw=0.04)
def mk(x, z, d, k, f=M_FARBE): kreis(x, z, d / 2, f, k, sw=0.04)
# Terrasse: Teaktafel für zwölf 3,0 x 1,0 m östlich der Freitreppe, Gusseisenstühle mit Kissen in Türkis, zwei Sonnenschirme Ø 3 m
mr(8.8, 28.3, 11.8, 29.3, "Tafel aus Teak 3,0 x 1,0 m für zwölf")
for i in range(5):
    mr(8.9 + i * .6, 27.75, 9.4 + i * .6, 28.25, "Stuhl, Gusseisen, Kissen Türkis"); mr(8.9 + i * .6, 29.35, 9.4 + i * .6, 29.85, "Stuhl, Gusseisen, Kissen Türkis")
mr(8.25, 28.55, 8.75, 29.05, "Stuhl an der Stirn"); mr(11.85, 28.55, 12.35, 29.05, "Stuhl an der Stirn")
for x in (9.55, 11.05): w(f'<circle cx="{x}" cy="28.8" r="1.5" fill="none" stroke="{P["schrift3"]}" stroke-width="0.05" stroke-dasharray="0.3 0.2"/><!-- Sonnenschirm Ø 3 m, Creme, an heißen Tagen -->')
# Korbsitzgruppe im Westteil der Terrasse: zwei Sofas 1,8 x 0,8 m, niedriger Tisch
mr(-3.3, 23.2, -1.5, 24.0, "Korbsofa 1,8 x 0,8 m"); mr(-2.9, 24.5, -1.9, 25.1, "niedriger Tisch"); mr(-3.3, 25.6, -1.5, 26.4, "Korbsofa 1,8 x 0,8 m")
# Zitronen- und Orangenbäumchen in Kübeln an der Balustrade (Sommer)
for x, zz in ((-3.4, 30.4), (-1.4, 30.4), (0.6, 30.4), (7.9, 30.4), (12.5, 30.4), (12.5, 27.0)): mk(x, zz, 0.7, "Kübel mit Zitrusbäumchen", P["gruen"])
# Morgentisch am Nordende des Laubengangs
mk(15.3, 33.3, 0.7, "runder Tisch in der Morgensonne"); mk(14.6, 33.3, 0.45, "Stuhl"); mk(16.0, 33.3, 0.45, "Stuhl")
# Bänke in den Nischen der Hecke, Blick über die Rosenbeete zum Brunnen
for zn in NISCHEN: mr(19.15, zn - 0.8, 19.7, zn + 0.8, "Bank in der Nische der Hainbuchenhecke, 1,6 m")
# Zwei Bänke am Kiesweg Süd mit Blick zurück aufs Haus
mr(-4.9, 59.1, -3.1, 59.65, "Bank am Kiesweg Süd, 1,8 m"); mr(12.1, 59.1, 13.9, 59.65, "Bank am Kiesweg Süd, 1,8 m")
# Baumbank um die Blutbuche, weiß gestrichen
w(f'<circle cx="-24" cy="32" r="1.25" fill="none" stroke="{P["papier"]}" stroke-width="0.5"/><!-- Baumbank um den Stamm der Blutbuche, Ø außen 3,0 m -->')
w(f'<circle cx="-24" cy="32" r="1.25" fill="none" stroke="{P["kontur"]}" stroke-width="0.04"/>')
# Liegestühle aus Teak unter der Blutbuche (Sommer)
for x in (-20.0, -19.0, -18.0): mr(x - .3, 34.2, x + .3, 35.9, "Liegestuhl aus Teak, Auflage Creme")
# Hängematte im Gestell aus Holz zwischen den Linden, Tischchen
mr(-44.0, 46.0, -40.0, 47.2, "Hängematte im Holzgestell 4,0 x 1,2 m"); mk(-39.4, 47.8, 0.5, "Tischchen")
# Zwei Liegen am Schilf, Westufer des Teichs
mr(-30.2, 49.9, -29.5, 51.9, "Liege am Teich"); mr(-31.2, 49.9, -30.5, 51.9, "Liege am Teich")
# Pavillon: runde Bank an der Brüstung, Tisch
w(f'<circle cx="-46" cy="16" r="2.75" fill="none" stroke="{P["papier"]}" stroke-width="0.45"/><!-- runde Bank an der Brüstung des Pavillons -->')
mk(-46, 16, 1.0, "Tisch im Pavillon")
# Grillplatz: Eichentafel für zehn mit zwei Bänken, Feuerschale mit Sitzsteinen
mr(23.0, 18.3, 26.0, 19.2, "Tafel aus Eiche 3,0 x 0,9 m für zehn"); mr(23.0, 17.7, 26.0, 18.1, "Bank"); mr(23.0, 19.4, 26.0, 19.8, "Bank")
mk(28.5, 20.0, 1.0, "Feuerschale aus Eisen Ø 1,0 m", P["erde"])
for a in (0, 90, 180, 270): mk(28.5 + 1.3 * math.cos(math.radians(a)), 20.0 + 1.3 * math.sin(math.radians(a)), 0.5, "Sitzstein", P["kalk"])
# Festzelt bei den Gartenfesten, 10 x 20 m, davor der Tanzboden aus Holz (nur bei Festen)
w(f'<rect x="23.5" y="28.5" width="10" height="20" fill="none" stroke="{P["schrift3"]}" stroke-width="0.12" stroke-dasharray="0.6 0.4"/><!-- Festzelt 10 x 20 m bei den Gartenfesten, bis 120 Gäste an Tischen -->')
w(f'<rect x="24.5" y="24.5" width="8" height="3.5" fill="none" stroke="{P["schrift3"]}" stroke-width="0.08" stroke-dasharray="0.4 0.3"/><!-- Tanzboden aus Holz vor dem Zelt, bei Festen -->')
T(28.5, 41.0, "Zelt bei Festen", 0.8, P["schrift3"], kursiv=True); T(28.5, 26.7, "Tanzboden", 0.7, P["schrift3"], kursiv=True)
rect(23, 74.4, 1.6, 1.1, M_FARBE, "Legende", sw=0.04); T(25.2, 75.35, "Gartenmöbel; gestrichelt: Schirme, Zelt bei Festen", 1.0, anker="start")
MOEBEL_BIS = len(o)
# Legende, Maßstab, Norden, Titel
leg = [(P["schiefer"], "Dach Schiefer"), (P["kupfer"], "Kupfer: Turm, Veranda, Pavillon"), (P["kalk"], "Kalkstein: Terrasse, Stufen, Brunnen"),
       (P["glas"], "Glas: Wintergarten, Marquise, Frühbeete"), (P["weg"], "Kies, Pflaster"), (P["rasen"], "Rasen"),
       (P["rose"], "Rosen"), (P["gruen"], "Laubbäume, Hecken"), (P["nadel"], "Nadelbäume"), (P["wasser"], "Wasser"), ("#d9ccb0", "Küchengarten")]
for k, (f, s) in enumerate(leg):
    x, y = -58 + (k % 4) * 27, 70.0 + (k // 4) * 2.2
    rect(x, y, 1.6, 1.1, f, "Legende", sw=0.04); T(x + 2.2, y + 0.95, s, 1.0, anker="start")
w(f'<rect x="-58" y="66" width="20" height="0.5" fill="{P["kontur"]}"/><!-- Maßstabsleiste 20 m -->')
for i in range(0, 20, 10): w(f'<rect x="{-58 + i}" y="66" width="5" height="0.5" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.08"/>')
T(-58, 65.5, "0", 1.0); T(-38, 65.5, "20 m", 1.0); T(-30, 66.6, "Maßstab 1 : 200", 1.0, P["schrift2"], anker="start")
w(f'<path d="M58 -31 l-1.5 4 l3 0 z" fill="{P["kontur"]}"/>'); T(58, -24.6, "N", 1.6, fett=True)
TITEL_AT = len(o)
T(0, -28.5, "Villa Kurstraße 5 · Lageplan und Garten", 2.6, fett=True)
w("</svg>")
ziel = os.path.join(HIER, "Kurstrasse_5_Lageplan.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(o[:MOEBEL_AB] + o[MOEBEL_BIS:])); print(ziel)
o[TITEL_AT] = o[TITEL_AT].replace("Lageplan und Garten", "Garten möbliert")
ziel = os.path.join(HIER, "Kurstrasse_5_Garten_moebliert.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(o)); print(ziel, f"Rundweg {RUNDWEG_LAENGE:.0f} m")
