#!/usr/bin/env python3
"""Lageplan und Garten des Cottages Mönchsufer 54 in Klosterbrunn (Simon Bartel). (Entwurf)

1 Einheit = 1 m, Norden oben. Nullpunkt an der Nordwestecke des Grundstücks; im Stadtplan liegt er bei x 10226, y 10293
(Plaene/Stadtplan.svg). Der Stadtplan zeigt die Häuserzeile um rund 6° gedreht; hier ist sie gerade gezeichnet.
Grundstück 34,5 x 54 m (rund 1.863 m²) bis an den Mühlkanal; der Uferweg (y 38–43) quert es und bleibt öffentlich,
der Garten endet an der Mauer am Weg, südlich davon das Ufer mit Apfelbaum und Bank. Cottage außen 10 x 7,5 m, traufständig zum Uferweg; Schuppen 5 x 4 m dahinter.
Zufahrt über ein Wegerecht vom Fenchelweg zwischen Nr. 13 und Nr. 11, das Mönchsufer ist nur für Fuß- und Radverkehr.

Aufruf: python3 Moenchsufer_54_Lageplan.py  ->  schreibt Moenchsufer_54_Lageplan.svg (Grundstück mit Nachbarn, Uferweg
und Kanal) und Moenchsufer_54_Garten.svg (eingerichteter Garten) neben das Skript.
Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Palette wie im Stadtplan. Nur Python 3."""
import os

HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", wasser="#2f6b9e", kontur="#2a2622", schrift="#1a1a1a",
         schrift2="#5a584f", papier="#f4f1ea", weg="#cbbfa2", kies="#ddd3bd", bau="#5c5442", stein="#d9c48f",
         holz="#a8845a", modern="#9aa3a8", rot="#8a1216", rose="#c98a8f", bank="#7a5a3a")
GB, GH = 34.5, 38                        # Garten bis zur Mauer am Uferweg
GT = 54                                  # Grundstück bis an den Kanal
HAUS = (12, 23.5, 10, 7.5)               # Cottage außen
ANBAU = (17, 18, 5, 5.5)                 # Esszimmer, alter einstöckiger Anbau an der Küche (Entwurf)
SCHUPPEN = (15, 5, 5, 4)                 # Proberaum
HAUSTUER_X = 12 + 0.5 + 4.95             # Haustür in der Diele, 0,9 m breit

def zeichnung(garten):
    o = []
    def w(s): o.append(s)
    def rect(x, y, b, h, fill, k, sw=0.15, extra=""):
        w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
    def kreis(cx, cy, r, fill, k, sw=0.12):
        w(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}"/><!-- {k} -->')
    def txt(x, y, s, gr=1.0, farbe=None, kursiv=False, fett=False, anker="middle"):
        w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="{anker}"'
          f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{s}</text>')

    if garten:
        x0, y0, bb, hh = -2, -3, GB + 7, GT + 16
    else:
        x0, y0, bb, hh = -26, -24, GB + 52, GH + 52
    f = 30 if garten else 16
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {bb} {hh}" width="{bb * f:.0f}" height="{hh * f:.0f}">')
    w(f'<rect x="{x0}" y="{y0}" width="{bb}" height="{hh}" fill="{P["hgruen"]}"/><!-- Gärten der Nachbarn -->')

    rect(0, 0, GB, GT, P["hgruen"], "Grundstück Mönchsufer 54, 34,5 x 54 m, rund 1.863 m², bis an den Kanal (Entwurf)", sw=0.25, extra='stroke-dasharray="1 0.5"')
    if True:
        # Uferweg, Ufer und Kanal
        rect(x0, 38, bb, 5, P["kies"], "Mönchsufer, Uferweg 5 m, Kies, nur Fuß- und Radverkehr", sw=0.2)
        rect(x0, 43, bb, 10.5, P["gruen"], "Grasstreifen mit Weiden zwischen Weg und Wasser", sw=0.05, extra='fill-opacity="0.5"')
        for wx in (-18, 50): kreis(wx, 48, 2.6, P["gruen"], "Weide am Mühlkanal")
        w(f'<rect x="0" y="43" width="{GB}" height="10.7" fill="none" stroke="{P["kontur"]}" stroke-width="0.15" stroke-dasharray="1 0.5"/><!-- Ufer von Mönchsufer 54, 34,5 x 10,7 m, Gras, zum Grundstück gehörig (Entwurf) -->')
        w(f'<path d="M{x0} 53.7 L{x0 + bb} 53.7" stroke="{P["bau"]}" stroke-width="0.5"/><!-- niedrige Mauer von 1927 am Wasser -->')
        rect(x0, 54, bb, 8, P["wasser"], "Mühlkanal, Westarm, rund 8 m breit", sw=0.1)
        txt(GB / 2, 41.4, "Mönchsufer", 1.4, kursiv=True)
        txt(GB / 2, 59, "Mühlkanal (Westarm)", 1.6, P["papier"], kursiv=True)
    if not garten:
        rect(x0, -24, bb, 6, P["papier"], "Fenchelweg", sw=0.2)
        txt(-6, -20.4, "Fenchelweg", 1.4, kursiv=True)
        rect(11, -18, 11, 8, P["stein"], "Fenchelweg 13, Wohnhaus")
        rect(17, -7, 5, 4, P["bau"], "Fenchelweg 13, Schuppen")
        rect(49, -18, 10, 8, P["stein"], "Fenchelweg 11, Wohnhaus")
        txt(16.5, -13.2, "Fenchelweg 13", 0.9); txt(54, -13.2, "Fenchelweg 11", 0.9)
        rect(-22, 23, 11, 8, P["stein"], "Mönchsufer 56"); txt(-16.5, 27.6, "56", 1.4)
        rect(48, 24.5, 10, 8, P["stein"], "Mönchsufer 52"); txt(53, 29.1, "52", 1.4)
        w(f'<rect x="27.5" y="-18" width="3" height="18" fill="{P["kies"]}" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- Zufahrt über Wegerecht vom Fenchelweg zwischen Nr. 13 und Nr. 11, Kies, 3 m breit, rund 18 m (Entwurf) -->')
        txt(29, -9, "Wegerecht", 0.8, kursiv=True)

    w(f'<rect x="0" y="0" width="{GB}" height="{GH}" fill="{P["hgruen"]}" stroke="{P["kontur"]}" stroke-width="0.25"/><!-- Garten hinter der Mauer, 34,5 x 38 m, rund 1.310 m² -->')
    # Kiesplatz und Zufahrt
    rect(23, 0, 11.5, 10, P["kies"], "Kiesplatz 11,5 x 10 m für Volvo und Reisemobil (Entwurf)")
    rect(30.5, 0.5, 3.5, 8.5, "none", "Stellplatz Reisemobil 3,5 x 8,5 m, Dethleffs Globebus T46 4x4, 6,85 x 2,20 m", sw=0.1, extra='stroke-dasharray="0.4 0.3"')
    rect(26.5, 3.5, 3.0, 5.5, "none", "Stellplatz Volvo EX30, 3,0 x 5,5 m", sw=0.1, extra='stroke-dasharray="0.4 0.3"')
    rect(24.0, 3.8, 0.4, 0.4, P["modern"], "Wallbox am Pfosten für den Volvo (Entwurf)", sw=0.06)
    # Gebäude
    rect(*ANBAU, P["stein"], "Anbau mit dem Esszimmer, 5 x 5,5 m, Kalkbruchstein, Steinplattendach, so alt wie das Haus (Entwurf)", sw=0.3)
    rect(*HAUS, P["stein"], "Cottage Mönchsufer 54, 10 x 7,5 m, honigfarbener Kalkbruchstein, Steinplattendach, erbaut 1850", sw=0.3)
    rect(22.1, 26.0, 1.0, 0.45, P["modern"], "Außeneinheit der Wärmepumpe am Ostgiebel (Entwurf)", sw=0.06)
    rect(*SCHUPPEN, P["bau"], "Steinerner Schuppen 5 x 4 m, gedämmt, Proberaum", sw=0.25)
    rect(30.5, 10.4, 3.0, 2.5, P["holz"], "Gartenschuppen aus Lärche, naturbelassen, 3 x 2,5 m, direkt hinter dem Kiesplatz, für Gartengeräte und den Feuerkorb Verona (Entwurf)", sw=0.15)
    txt(17, 27.6, "Cottage", 1.1 if garten else 1.3, P["schrift"], fett=True)
    txt(17.5, 7.4, "Proberaum", 0.8, P["papier"])
    # Wege
    w(f'<rect x="{HAUSTUER_X - 0.1}" y="31" width="1.1" height="7" fill="{P["weg"]}"/><!-- Plattenweg von der Haustür zum Gartentor, Kalkstein -->')
    w(f'<path d="M17 17 L25.5 11 L25.5 10" fill="none" stroke="{P["weg"]}" stroke-width="1.1"/><!-- Plattenweg von der Terrasse zum Kiesplatz -->')
    w(f'<path d="M17.5 9 L17.5 12 L15 17" fill="none" stroke="{P["weg"]}" stroke-width="0.9"/><!-- Trittplatten zum Proberaum -->')
    rect(HAUSTUER_X - 0.1, 37.7, 1.1, 0.3, P["holz"], "Gartentor zum Uferweg", sw=0.05)
    w(f'<path d="M0 38 L{HAUSTUER_X - 0.1} 38 M{HAUSTUER_X + 1.0} 38 L{GB} 38" stroke="{P["bau"]}" stroke-width="0.5"/><!-- Trockenmauer zum Uferweg, 0,8 m hoch -->')

    if garten:
        # Vorgarten
        rect(0.3, 33, 16.3, 4.5, P["hgruen"], "Rasen im Vorgarten, westlich vom Plattenweg (Entwurf)", sw=0.0)
        rect(19.2, 33, 15.0, 4.5, P["hgruen"], "Rasen im Vorgarten, östlich vom Plattenweg (Entwurf)", sw=0.0)
        rect(16.6, 32.6, 0.6, 5.0, "#8f7fb0", "Lavendel und Kräuter am Plattenweg, Westseite (Entwurf)", sw=0.03)
        rect(18.6, 32.6, 0.6, 5.0, "#8f7fb0", "Lavendel und Kräuter am Plattenweg, Ostseite (Entwurf)", sw=0.03)
        rect(19.2, 31.05, 1.7, 0.5, P["bank"], "Holzbank an der Hauswand, östlich der Haustür (Entwurf)", sw=0.04)
        for x in range(1, 12, 2):
            kreis(x + 0.6, 32, 0.6, P["rose"], "Rosen im Vorgarten")
        for x in (22.6, 24.6, 26.6, 28.6, 30.6, 32.6):
            kreis(x, 32, 0.6, P["rose"], "Rosen im Vorgarten")
        for x in (12.4, 13.4, 14.4, 15.4, 16.4, 21.4):
            kreis(x, 31.6, 0.35, P["rot"], "Stockrosen an der Hauswand")
        kreis(5, 35, 2.6, P["gruen"], "Magnolie im Vorgarten, an derselben Stelle wie der Apfelbaum am Ufer (Entwurf)")
        kreis(5, 48, 2.8, P["gruen"], "Apfelbaum am Wasser, auf dem Ufer jenseits des Weges")
        rect(0.3, 52.6, 33.9, 0.9, "#c9a8c9", "Wildblumenstreifen an der Ufermauer, ungemäht (Entwurf)", sw=0.0, extra='fill-opacity="0.7"')
        rect(24, 51.2, 2.2, 0.6, P["bank"], "Holzbank am Wasser, Blick auf den Mühlkanal")
        kreis(27.4, 51.5, 0.7, P["stein"], "Feuerplatz an der Bank: Steinkreis aus Kalkstein, Ø 1,4 m, für den Feuerkorb (Entwurf)", sw=0.12)
        rect(17.3, 53.4, 1.2, 2.4, P["holz"], "Kleiner Holzsteg über die Ufermauer ins Wasser, 1,2 x 2,4 m, mit zwei Stufen über die Mauer (Entwurf)", sw=0.06)
        # hinter dem Haus
        rect(9.5, 17, 7.5, 6.5, P["holz"], "Terrasse hinter dem Haus, neben dem Esszimmer, Holzdeck, 7,5 x 6,5 m (Entwurf)", sw=0.1, extra='fill-opacity="0.55"')
        rect(14.1, 18.9, 1.0, 2.4, P["holz"], "Esstisch, Eiche, 2,4 x 1,0 m, unter der Markise (Entwurf)", sw=0.05)
        for yy in (19.0, 19.9, 20.8):
            rect(13.55, yy, 0.45, 0.45, P["bank"], "Stuhl am Esstisch", sw=0.03)
            rect(15.2, yy, 0.45, 0.45, P["bank"], "Stuhl am Esstisch", sw=0.03)
        rect(14.375, 18.4, 0.45, 0.45, P["bank"], "Stuhl am Kopfende Nord", sw=0.03)
        rect(14.375, 21.35, 0.45, 0.45, P["bank"], "Stuhl am Kopfende Süd", sw=0.03)
        w(f'<rect x="14.0" y="18.5" width="3.0" height="4.5" fill="none" stroke="{P["kontur"]}" stroke-width="0.06" stroke-dasharray="0.3 0.2"/><!-- Markise an der Westwand des Anbaus, 4,5 m breit, 3,0 m Ausfall (Entwurf) -->')
        rect(9.7, 20.6, 2.3, 0.9, P["bank"], "Lounge-Ecke: Gartensofa, Längsseite (Entwurf)", sw=0.04)
        rect(9.7, 21.5, 0.9, 1.8, P["bank"], "Lounge-Ecke: Gartensofa, Eckteil an der Hauswand (Entwurf)", sw=0.04)
        rect(11.0, 22.0, 1.0, 0.7, P["holz"], "Lounge-Tisch (Entwurf)", sw=0.04)
        rect(9.7, 17.3, 1.9, 0.7, P["bank"], "Liegestuhl (Entwurf)", sw=0.04)
        rect(9.7, 18.3, 1.9, 0.7, P["bank"], "Liegestuhl (Entwurf)", sw=0.04)
        rect(12.4, 22.9, 1.47, 0.6, P["stein"], "Gemauerter Holzkohlegrill aus Backstein mit Schornstein, 1,47 x 0,6 m, 2,38 m hoch, Grillfläche 63 x 53 cm, von Simon selbst gemauert (Entwurf)", sw=0.06)
        rect(9.6, 17.1, 0.3, 0.3, P["modern"], "Sonos-Außenlautsprecher links an einem Pfosten", sw=0.04)
        rect(16.6, 22.6, 0.3, 0.3, P["modern"], "Sonos-Außenlautsprecher rechts an der Wand des Esszimmers", sw=0.04)
        kreis(6, 12, 2.0, P["kies"], "Feuerplatz, Kies, Ø 4 m (Entwurf)", sw=0.08)
        kreis(6, 12, 0.4, P["bau"], "Feuerschale HARRI 80, rustikal, mit Schwenkgrill VILLE 80 darüber (Entwurf)", sw=0.05)
        import math
        for i in range(6):
            wk = math.radians(30 + 60 * i)
            kreis(6 + 1.45 * math.cos(wk), 12 + 1.45 * math.sin(wk), 0.25, P["bank"], "Baumstammhocker am Feuer, sechs Stück", sw=0.04)
        rect(0.3, 0.2, 22.4, 1.0, P["gruen"], "Hecke an der Nordgrenze, Hainbuche, Sichtschutz zu den Gärten am Fenchelweg (Entwurf)", sw=0.05)
        kreis(4, 5, 2.4, P["gruen"], "Walnussbaum im hinteren Garten (Entwurf)")
        w(f'<line x1="4.6" y1="5.4" x2="8.2" y2="5.4" stroke="{P["kontur"]}" stroke-width="0.12"/><!-- Hängematte zwischen Walnuss und Pfosten, 3,6 m (Entwurf) -->')
        kreis(8.3, 5.4, 0.12, P["holz"], "Holzpfosten für die Hängematte (Entwurf)", sw=0.04)
        rect(33.55, 10.6, 0.85, 1.0, P["holz"], "Komposter aus Holz, unauffällig hinter dem Gartenschuppen (Entwurf)", sw=0.04)
        rect(0.5, 18, 9, 4, P["gruen"], "Staudenbeet mit Lavendel und Rittersporn (Entwurf)", sw=0.05, extra='fill-opacity="0.6"')
        txt(13.2, 15.9, "Terrasse", 0.7, kursiv=True); txt(19.5, 21, "Esszimmer", 0.7)
        txt(6, 15.2, "Feuerplatz", 0.7, kursiv=True)
        txt(28.7, 11.2, "Kiesplatz", 0.7, kursiv=True)
        txt(GB / 2, GT + 10.5, "Mönchsufer 54 · Garten und Ufer (Entwurf)", 1.4, fett=True)
        txt(GB / 2, GT + 12.3, "der Uferweg bleibt öffentlich", 0.8, P["schrift2"], kursiv=True)
        w(f'<rect x="{GB - 6}" y="{GT + 14}" width="5" height="0.25" fill="{P["kontur"]}"/>'); txt(GB - 3.5, GT + 13.6, "5 m", 0.7)
    else:
        txt(GB / 2, GH + 25, "Mönchsufer 54 · Lageplan (Entwurf)", 2.2, fett=True)
        w(f'<rect x="{GB + 10}" y="{GH + 22}" width="10" height="0.4" fill="{P["kontur"]}"/>'); txt(GB + 15, GH + 21.4, "10 m", 1.1)
    w(f'<path d="M{x0 + bb - 2.5} {y0 + 1} l-0.8 2 l1.6 0 z" fill="{P["kontur"]}"/>'); txt(x0 + bb - 2.5, y0 + 4.2, "N", 0.9)
    w('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    for garten, datei in ((False, "Moenchsufer_54_Lageplan.svg"), (True, "Moenchsufer_54_Garten.svg")):
        open(os.path.join(HIER, datei), "w", encoding="utf-8").write(zeichnung(garten)); print(os.path.join(HIER, datei))
