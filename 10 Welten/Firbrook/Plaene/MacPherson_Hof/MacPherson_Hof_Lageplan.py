#!/usr/bin/env python3
"""Lageplan der Hofstelle des MacPherson-Hofs (bestätigt 15.12.2026).
1 Einheit = 1 m. Hofstelle 110 x 94 m, Norden oben; Nullpunkt oben links an der Nordwestecke des alten Hofs, der Streifen
mit der Gerätehalle reicht bis y = -14.
Aufruf: python3 MacPherson_Hof_Lageplan.py  ->  schreibt MacPherson_Hof_Lageplan.svg, MacPherson_Hof_Garten.svg
und MacPherson_Hof_Weiden.svg (Hofstelle mit den Weiden am Hof, Entwurf)
(möblierte Gartenzeichnung des Westteils: Obstgarten, Bauerngarten, Sitzplatz, Einfahrt, Wiese mit Linde) neben das Skript.
Keine Eingabedateien, kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Palette wie im Stadtplan (Plaene/Stadtplan_Skript.py)."""
import os, math

P = dict(gruen="#5f8a4a", hgruen="#8fa87a", wasser="#2f6b9e", kontur="#2a2622", schrift="#1a1a1a",
         schrift2="#5a584f", papier="#f4f1ea", weg="#cbbfa2", bau="#5c5442", acker="#d6cc9c",
         stein="#e8e4da", schiefer="#55595c", holz="#a8845a", rot="#8a1216")
RAND = 14                      # Rand um die Hofstelle in m
BW, BH = 110, 80               # Hofstelle in m ab y = 0
NORD = 14                      # Streifen im Norden mit der Gerätehalle
out = []
def w(s): out.append(s)
def rect(x, y, b, h, fill, kommentar, sw=0.4, extra=""):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {kommentar} -->')
def kreis(cx, cy, r, fill, kommentar):
    w(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- {kommentar} -->')
def txt(x, y, s, gr=2.2, farbe=None, kursiv=False, fett=False):
    w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="middle"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{s}</text>')

w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-RAND} {-RAND - NORD} {BW + 2 * RAND} {BH + 2 * RAND + 10 + NORD}" width="{(BW + 2 * RAND) * 10}" height="{(BH + 2 * RAND + 10 + NORD) * 10}">')
w(f'<rect x="{-RAND}" y="{-RAND - NORD}" width="{BW + 2 * RAND}" height="{BH + 2 * RAND + 10 + NORD}" fill="{P["hgruen"]}"/><!-- Weide und Wiese rund um die Hofstelle -->')
# Feldweg von Nordwesten (MacPherson-Hofweg, 4 m)
w(f'<path d="M-10 {-RAND - NORD} L-6 30 L0 39" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round"/><!-- MacPherson-Hofweg, Feldweg 4 m, rund 1,8 km nach Nordwesten -->')
# Hofstelle
rect(0, -NORD, BW, BH + NORD, P["papier"], "Hofstelle 110 x 94 m, rund 1,0 ha", sw=0.6, extra='stroke-dasharray="2 1"')
w(f'<path d="M-8 -18 L{BW + 2} -18" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round"/><!-- Feldweg an der Nordseite, 4 m, vom Hofweg zur Gerätehalle und auf die Weiden -->')
rect(48, -14, 56, 9, P["holz"], "Gerätehalle 56 x 9 m, Holz auf Feldsteinsockel, nach Süden offen zum Fahrweg vor der Halle, für Anhänger und Geräte")
w(f'<rect x="48" y="-5" width="56" height="8" fill="{P["weg"]}"/><!-- Fahrweg vor der Gerätehalle, 8 m, gepflastert, bis zur Durchfahrt -->')
w(f'<path d="M48 -5 L104 -5" stroke="{P["papier"]}" stroke-width="0.6" stroke-dasharray="3 1"/><!-- offene Südseite der Gerätehalle -->')
rect(0, -NORD, 45, NORD, P["gruen"], "Wiese im Nordstreifen", sw=0.1, extra='fill-opacity="0.25"')
# Westteil an der Einfahrt: Wohnen, Laden, Obstgarten
rect(0, 0, 45, 33, P["gruen"], "Obstgarten mit Bauerngarten 45 x 33 m, hinter den beiden Wohnhäusern", sw=0.2, extra='fill-opacity="0.55"')
w(f'<path d="M0 36 L47 36 L47 42 L0 42 Z" fill="{P["weg"]}"/><!-- Hofeinfahrt von Westen, 6 m breit, gepflastert, mit Hoftor an der Grenze -->')
rect(25, 21, 16, 11, P["stein"], "Wohnhaus 16 x 11 m, Feldstein, weiß gekalkt, Schieferdach; Alison, Dónal, Cilian, Rhiannon", sw=0.6)
rect(5, 23, 10, 8, P["stein"], "Wohnhaus 2, 10 x 8 m, Feldstein, eingeschossig mit Dachkammer; Peadar und Nuala", sw=0.6)
w(f'<path d="M33 32 L33 36 M10 31 L10 36" stroke="{P["weg"]}" stroke-width="1.5"/><!-- Wege von der Einfahrt zu den Haustüren -->')
w(f'<rect x="17" y="24" width="2.5" height="1.25" fill="none" stroke="{P["kontur"]}" stroke-width="0.3" stroke-dasharray="0.6 0.4"/><!-- Flüssiggasbehälter, erdgedeckt, 1,2 t, 2,5 x 1,25 m, für die Gasherde beider Wohnhäuser -->')
kreis(18.25, 24.6, 0.45, P["bau"], "Domschacht des Flüssiggasbehälters")
rect(26, 45, 15, 11, P["stein"], "Hofladen mit Käserei und Reifekeller 15 x 11 m, Ladentür zum Parkplatz")
rect(3, 45, 20, 11, P["weg"], "Parkplatz für Besucher 20 x 11 m, sechs Stellplätze, Schotterrasen", sw=0.2)
for k in range(1, 6): w(f'<path d="M{3 + k * 20 / 6:.1f} 45 L{3 + k * 20 / 6:.1f} 51" stroke="{P["papier"]}" stroke-width="0.3"/>')
rect(0, 66, 45, 14, P["gruen"], "Wiese mit Linde und Bank vor dem Laden, Kräuter am Weg", sw=0.2, extra='fill-opacity="0.35"')
rect(3, 58.5, 12, 6, P["holz"], "Carport aus Holz 12 x 6 m, vier Stellplätze für die Autos des Hofs und der Familie")
rect(3, 56, 12, 2.5, P["weg"], "Zufahrt zum Carport vom Parkplatz", sw=0.05)
rect(41.5, 45, 4, 10, P["holz"], "Unterstand für das Marktmobil 4 x 10 m beim Hofladen, mit Stromanschluss für die Kühlung")
# Ostteil: Wirtschaft um den Hofplatz
rect(47, 25, 40, 30, P["weg"], "Hofplatz 40 x 30 m, Natursteinpflaster, Wendefläche für Lkw und Marktmobil", sw=0.2)
for x, y, b, h, k in ((47, 19, 63, 5, "Fahrweg vor Scheune und Maschinenhalle, 5 m, an die Tore und zur Durchfahrt"),
                      (87, 25, 9, 33, "Fahrweg an der Ostseite, 9 m, zum Schaf- und Ziegenstall, zum BHKW und zur Mistplatte"),
                      (47, 55, 50, 3, "Vorplatz am Laufstall, 3 m, an die Tore des Futtertischs"),
                      (96, 55, 3, 7, "Zufahrt zu Fermenter und Mistplatte")):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{P["weg"]}"/><!-- {k}, Natursteinpflaster -->')
rect(48, 3, 30, 18, P["stein"], "Scheune 30 x 18 m, Feldstein, Heuboden und Werkstattecke")
rect(80, 4, 24, 15, P["holz"], "Maschinenhalle 24 x 15 m, Holz auf Steinsockel, drei Tore zum Hof")
w(f'<rect x="104" y="-14" width="6" height="34" fill="{P["weg"]}"/><!-- Durchfahrt an der Ostseite, 6 m, gepflastert, von der Gerätehalle zum Fahrweg vor den Hallen und auf den Hofplatz -->')
w(f'<path d="M104 -14 L110 -14" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Tor im Norden zum Feldweg -->')
rect(97, 24, 11, 22, P["holz"], "Stall für Schafe und Ziegen 11 x 22 m, mit Auslauf nach Osten")
rect(108, 24, 5.5, 22, P["holz"], "Überdachter Auslauf 5,5 x 22 m (121 m²) an der Ostwand, offen zur Weide, Pultdach, Tor auf die Schaf- und Ziegenweide; Stall und Auslauf zusammen 363 m² (Entwurf)", extra='fill-opacity="0.55" stroke-dasharray="1 0.5"')
rect(47, 58, 40, 20, P["holz"], "Laufstall für die Rinder 40 x 20 m, Futtertisch in der Mitte, nach Süden offen zur Winterweide; Liege- und Futterplatz im Winter, zum Kalben, bei Unwetter und für kranke Tiere (Entwurf)")
rect(89, 62, 10, 15, P["bau"], "Mistplatte 10 x 15 m mit Mauer", extra='fill-opacity="0.55"')
kreis(104.5, 58, 5, P["acker"], "Fermenter der Biogasanlage, Ø 10 m")
kreis(104.5, 71.5, 5, P["acker"], "Gärrestlager, Ø 10 m, abgedeckt")
rect(89, 50, 8, 5, P["stein"], "BHKW-Häuschen der Biogasanlage 8 x 5 m, Nahwärme zu Käserei und beiden Wohnhäusern")
# Beschriftung
for x, y, s in ((63, 12.5, "Scheune"), (92, 12, "Maschinenhalle"), (33, 27, "Wohnhaus"), 
                (33.5, 50, "Hofladen"), (33.5, 53, "Käserei"), (13, 54, "Parkplatz"), (67, 68.5, "Laufstall Rinder"),
                (102.5, 34, "Schafe"), (102.5, 37, "Ziegen"), (94, 70, "Mist"), (67, 41, "Hofplatz"),
                (22, 10, "Obstgarten"), (18.25, 27.3, "Gas"), (22, 73, "Wiese mit Linde"), (9, 62, "Carport"), (76, -9, "Gerätehalle"), (93, 53.3, "BHKW"), (20, 39.8, "Einfahrt")):
    txt(x, y, s)
for x, y, s in ((104.5, 58.6, "Fermenter"), (104.5, 72.1, "Gärrest"), (10, 27.6, "Wohnhaus 2")):
    txt(x, y, s, 1.7)
txt(-9, 24, "Hofweg", 2.2, P["schrift2"], kursiv=True)
# Nordpfeil und Maßstab
w(f'<path d="M{BW + 8} {-10} l-2 5 l4 0 z" fill="{P["kontur"]}"/><!-- Nordpfeil -->'); txt(BW + 8, -2, "N", 2.4)
w(f'<rect x="0" y="{BH + RAND - 4}" width="20" height="1" fill="{P["kontur"]}"/><!-- Maßstab 20 m -->'); txt(10, BH + RAND - 5, "20 m", 2)
txt(BW / 2, BH + RAND + 4, "MacPherson-Hof · Lageplan der Hofstelle", 3, fett=True)
w('</svg>')
ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MacPherson_Hof_Lageplan.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(out))
print(ziel)

# ---- Gartenzeichnung (bestätigt 15.12.2026): Westteil der Hofstelle, x 0–47 m, möbliert ---------------------------
G = []
def g(s_): G.append(s_)
def gt(x, y, s_, gr=1.1, farbe=None, kursiv=False, fett=False):
    g(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="middle"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{s_}</text>')
def gr_(x, y, b, h, fill, k, sw=0.15, extra=""):
    g(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
def baum(x, y, r, k, fill=None):
    g(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill or P["gruen"]}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.12"/><!-- {k} -->')
    g(f'<circle cx="{x}" cy="{y}" r="0.25" fill="{P["bau"]}"/>')
g('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 60 96" width="1200" height="1920">')
g(f'<rect x="-6" y="-6" width="60" height="96" fill="{P["hgruen"]}"/>')
gr_(0, 0, 47, 80, P["papier"], "Westteil der Hofstelle 47 x 80 m", sw=0.25, extra='stroke-dasharray="1 0.5"')
gr_(0, 0, 45, 33, P["gruen"], "Obstgarten mit Bauerngarten 45 x 33 m, Wiese unter den Bäumen", sw=0.1, extra='fill-opacity="0.35"')
# Obstbäume, Hochstämme, Kronen Ø 8 m
for x, y, k in ((5, 5, "Apfel, Kaiser Wilhelm"), (14, 5, "Apfel, Jakob Fischer"), (23, 5, "Apfel, Gravensteiner"),
                (5, 14, "Birne"), (14, 14, "Apfel, Rheinischer Bohnapfel"), (23, 14, "Zwetschge")):
    baum(x, y, 4, f"Hochstamm {k}, Krone Ø 8 m")
gt(14, 9.7, "Obstgarten", 1.3, kursiv=True)
# Bauerngarten mit Wegkreuz
gr_(29, 2, 15, 14, P["acker"], "Bauerngarten 15 x 14 m, vier Beete um ein Wegkreuz, Staketenzaun", sw=0.2)
g(f'<path d="M36.5 2 L36.5 16 M29 9 L44 9" stroke="{P["weg"]}" stroke-width="1.2"/><!-- Wegkreuz aus Kies -->')
gt(32.75, 5.8, "Gemüse", 0.9); gt(40.25, 5.8, "Kräuter", 0.9); gt(32.75, 13, "Beeren", 0.9); gt(40.25, 13, "Blumen", 0.9)
baum(36.5, 9, 0.8, "Rosenbogen über dem Wegkreuz", P["rot"])
# Sitzplatz hinter dem Wohnhaus
gr_(27, 16.5, 12, 4, P["weg"], "Sitzplatz hinter dem Wohnhaus 12 x 4 m, Natursteinpflaster", sw=0.1)
gr_(29, 17.4, 6, 1.0, P["bau"], "langer Tisch für zehn, Eiche", sw=0.08); gr_(29, 16.7, 6, 0.4, P["bau"], "Bank"); gr_(29, 18.7, 6, 0.4, P["bau"], "Bank")
gr_(36.5, 17.2, 1.2, 1.2, P["schrift2"], "Feuerschale")
gt(33, 20.4, "Sitzplatz", 0.8)
# Häuser und Gas
gr_(25, 21, 16, 11, P["stein"], "Wohnhaus", sw=0.4); gt(33, 27, "Wohnhaus", 1.2)
gr_(5, 23, 10, 8, P["stein"], "Wohnhaus 2", sw=0.4); gt(10, 27.5, "Wohnhaus 2", 1.0)
gr_(5.5, 31.3, 2.2, 0.5, P["bau"], "Bank in der Sonne vor Wohnhaus 2")
gr_(28, 32.2, 2.2, 0.5, P["bau"], "Bank neben der Haustür")
g(f'<rect x="17" y="24" width="2.5" height="1.25" fill="none" stroke="{P["kontur"]}" stroke-width="0.15" stroke-dasharray="0.4 0.3"/><!-- Flüssiggasbehälter, erdgedeckt -->')
g(f'<circle cx="18.25" cy="24.6" r="0.45" fill="{P["gruen"]}" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- Domschacht, grüner Deckel -->')
# Einfahrt, Parkplatz, Laden
gr_(0, 36, 47, 6, P["weg"], "Einfahrt 6 m, Natursteinpflaster", sw=0.1)
gr_(-0.6, 35.4, 0.6, 1.2, P["stein"], "Torpfeiler Feldstein"); gr_(-0.6, 41.4, 0.6, 1.2, P["stein"], "Torpfeiler Feldstein")
gt(23, 39.4, "Einfahrt", 1.1)
for x, y in ((10, 32.5), (32.5, 32.5)): g(f'<rect x="{x - 0.75}" y="{y}" width="1.5" height="3.5" fill="{P["weg"]}"/><!-- Weg zur Haustür -->')
gr_(3, 45, 20, 11, P["weg"], "Parkplatz für Besucher, Schotterrasen, sechs Stellplätze", sw=0.1)
for k in range(1, 6): g(f'<path d="M{3 + k * 20 / 6:.2f} 45 L{3 + k * 20 / 6:.2f} 51" stroke="{P["papier"]}" stroke-width="0.15"/>')
gt(13, 54, "Parkplatz", 1.0)
gr_(26, 45, 15, 11, P["stein"], "Hofladen mit Käserei", sw=0.4); gt(33.5, 50.5, "Hofladen", 1.1)
gr_(24, 42.5, 1.5, 13.5, P["acker"], "Kräuterstreifen am Weg zum Laden", sw=0.08); gt(24.75, 57.2, "Kräuter", 0.7)
gr_(30, 42.6, 2.5, 1.0, P["bau"], "Milchkannen mit Blumen neben der Ladentür")
# Wiese mit Linde
gr_(0, 66, 45, 14, P["gruen"], "Wiese 45 x 14 m", sw=0.1, extra='fill-opacity="0.25"')
gr_(3, 58.5, 12, 6, P["holz"], "Carport aus Holz, vier Stellplätze", sw=0.2); gt(9, 61.9, "Carport", 0.9)
gr_(41.5, 45, 4, 10, P["holz"], "Unterstand für das Marktmobil", sw=0.2); gt(43.5, 50.3, "Markt-", 0.6); gt(43.5, 51.1, "mobil", 0.6)
baum(26, 73, 6.5, "Linde, Krone Ø 13 m")
g(f'<circle cx="26" cy="73" r="1.6" fill="none" stroke="{P["bau"]}" stroke-width="0.5"/><!-- Rundbank um den Stamm der Linde -->')
gt(9, 78.5, "Wiese mit Linde", 1.1, kursiv=True)
gt(47 + 1.3, 30, "Hofplatz →", 0.9, P["schrift2"], kursiv=True)
g(f'<rect x="0" y="82" width="10" height="0.4" fill="{P["kontur"]}"/>'); gt(5, 81.5, "10 m", 0.9)
g(f'<path d="M50 -4.5 l-0.8 2 l1.6 0 z" fill="{P["kontur"]}"/>'); gt(50, -1.2, "N", 1.0)
gt(23.5, 86.5, "MacPherson-Hof · Garten im Westteil", 1.5, fett=True)
g('</svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "MacPherson_Hof_Garten.svg"), "w", encoding="utf-8").write("\n".join(G))


# ---- Weiden am Hof (Entwurf 15.12.2026): Hofstelle mit der Schaf- und Ziegenweide und der Winterweide der Rinder ----
U = []
def u(s_): U.append(s_)
def ut(x, y, s_, gr=4, farbe=None, kursiv=False, fett=False):
    u(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="middle"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{s_}</text>')
def ur(x, y, b, h, fill, k, sw=0.6, extra=""):
    u(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
X0, Y0, UB, UH = -80, -45, 320, 400
u(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0} {Y0} {UB} {UH}" width="{UB * 4}" height="{UH * 4}">')
ur(X0, Y0, UB, UH, P["hgruen"], "Weiden und Wiesen des Hofs", sw=0)
u(f'<path d="M-30 {Y0} L-6 30 L0 39" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round"/><!-- MacPherson-Hofweg -->')
u(f'<path d="M-8 -18 L112 -18" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round"/><!-- Feldweg an der Nordseite -->')
# Weiden
ur(110, -16, 104, 96, P["gruen"], "Schaf- und Ziegenweide 104 x 96 m, rund 1,0 ha, Knotengitterzaun, direkt am Stall (Entwurf)", sw=0.8, extra='fill-opacity="0.45" stroke-dasharray="4 2"')
ur(-60, 80, 200, 250, P["gruen"], "Winterweide der Rinder 200 x 250 m, 5,0 ha, Elektrozaun, am offenen Laufstall; Hecke an der Westseite als Windschutz (Entwurf, Größe offen)", sw=0.8, extra='fill-opacity="0.3" stroke-dasharray="4 2"')
u(f'<path d="M-60 82 L-60 328" fill="none" stroke="{P["gruen"]}" stroke-width="5" stroke-linecap="round"/><!-- Hecke als Windschutz an der Westseite der Winterweide (Entwurf) -->')
# Hofstelle vereinfacht
ur(0, -14, 110, 94, P["papier"], "Hofstelle 110 x 94 m (Einzelheiten im Lageplan)", sw=0.6, extra='stroke-dasharray="2 1"')
for x, y, b, h, k in ((48, -14, 56, 9, "Gerätehalle"), (48, 3, 30, 18, "Scheune"), (80, 4, 24, 15, "Maschinenhalle"),
                      (25, 21, 16, 11, "Wohnhaus"), (5, 23, 10, 8, "Wohnhaus 2"), (26, 45, 15, 11, "Hofladen"),
                      (97, 24, 11, 22, "Stall für Schafe und Ziegen"), (47, 58, 40, 20, "Laufstall")):
    ur(x, y, b, h, P["holz"] if k not in ("Wohnhaus", "Wohnhaus 2", "Hofladen", "Scheune") else P["stein"], k, sw=0.4)
ur(108, 24, 5.5, 22, P["holz"], "überdachter Auslauf", sw=0.3, extra='fill-opacity="0.55"')
u(f'<path d="M47 78 L87 78" stroke="{P["papier"]}" stroke-width="1.2"/><!-- offene Südseite des Laufstalls zur Winterweide -->')
# Beschriftung
ut(162, 30, "Schaf- und Ziegenweide", 5); ut(162, 37, "rund 1 ha", 4, P["schrift2"])
ut(40, 200, "Winterweide der Rinder", 6); ut(40, 208, "rund 5 ha (offen)", 4.5, P["schrift2"])
ut(-70, 210, "Hecke", 4, P["schrift2"], kursiv=True)
ut(55, 35, "Hofstelle", 5)
u(f'<rect x="150" y="{Y0 + UH - 30}" width="50" height="2" fill="{P["kontur"]}"/><!-- Maßstab 50 m -->'); ut(175, Y0 + UH - 33, "50 m", 4)
u(f'<path d="M225 -35 l-3 8 l6 0 z" fill="{P["kontur"]}"/>'); ut(225, -22, "N", 4.5)
ut(80, Y0 + UH - 10, "MacPherson-Hof · Weiden am Hof", 7, fett=True)
u('</svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "MacPherson_Hof_Weiden.svg"), "w", encoding="utf-8").write("\n".join(U))
