#!/usr/bin/env python3
"""Grundrisse der beiden Wohnhäuser auf dem MacPherson-Hof, unmöbliert und möbliert.

1 Einheit = 1 m, Norden oben. Außenmaße Wohnhaus 16 x 11 m, Wohnhaus 2 10 x 8 m (wie im Lageplan),
Außenwände aus Feldstein 0,5 m, Innenwände vereinfacht als Linie.
Koordinaten je Haus ab der Innenkante Nordwest (x nach Osten, y nach Süden).

Die Daten stehen Raum für Raum in RAEUME; jeder Raum lässt sich einzeln ausgeben und prüfen,
ohne das ganze Geschoss zu lesen.

Aufruf:
  python3 MacPherson_Hof_Grundrisse.py                      ganzes Blatt, unmöbliert und möbliert (SVG neben dem Skript)
  python3 MacPherson_Hof_Grundrisse.py --liste              alle Räume mit Fläche
  python3 MacPherson_Hof_Grundrisse.py --raum "Küche"       ein Raum: Fläche, Fenster, Türen, Möbel, Prüfung; SVG des Raums
  python3 MacPherson_Hof_Grundrisse.py --raum "Wohnhaus 2/Bad"   bei gleichen Namen mit Haus davor
  python3 MacPherson_Hof_Grundrisse.py --pruefen            alle Räume prüfen (Möbel im Raum, keine Überschneidung, Türen frei)

Stand: unmöblierte und möblierte Fassung bestätigt (15.12.2026).
Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Palette wie im Stadtplan. Nur Python 3, keine weiteren Pakete."""
import os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WAND = 0.5
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", stein="#b9b2a2",
         raum="#fbf9f4", neben="#e4ded0", weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9",
         holz="#c9a77c", alt="#a8845a", modern="#9aa3a8", stoff="#b9a7a0", nass="#cfe0e6", gruen="#8fa87a")

# Häuser: lichte Innenmaße und Lage auf dem Blatt
HAEUSER = {
    "Wohnhaus":   dict(ib=15, ih=10, geschosse={"Erdgeschoss": (0, 0), "Obergeschoss": (18, 0)}),
    "Wohnhaus 2": dict(ib=9,  ih=7,  geschosse={"Erdgeschoss": (0, 16), "Dachkammer": (13, 16)}),
}

# Räume: Haus, Geschoss, Rechteck (x, y, b, h), Nebenfläche?, Fenster, Türen, Möbel.
#   Fenster: (Wand N/S/W/O, von, Länge) in m entlang der Wand ab der Nord- bzw. Westecke des Raums
#   Türen:   (Wand N/S/W/O, von, Ziel) – 0,9 m breit; Ziel ist ein Raumname oder "außen"
#   Möbel:   (Name, x, y, b, h, Art) in Hauskoordinaten; Art: alt, modern, holz, stoff, nass, gruen
def R(haus, geschoss, name, x, y, b, h, neben=False, fenster=(), tueren=(), moebel=()):
    return dict(haus=haus, geschoss=geschoss, name=name, x=x, y=y, b=b, h=h, neben=neben,
                fenster=list(fenster), tueren=list(tueren), moebel=list(moebel))

TUER_UNTER_TREPPE = {("Wohnhaus", "Erdgeschoss", "Duschbad")}   # Tür unter dem hohen Ende des Laufs, knapp 2 m hoch (Simon, 27.12.2026)
RAEUME = [
    # ---- Wohnhaus, Erdgeschoss ----
    R("Wohnhaus", "Erdgeschoss", "Diele mit Treppe", 6.5, 0, 3, 10,
      fenster=[("N", 1.0, 1.0)], tueren=[("S", 0.95, "außen")],
      moebel=[("Treppe ins Obergeschoss, Eiche", 6.6, 0.1, 1.0, 4.2, "alt"),
              ("Standuhr", 9.0, 4.6, 0.45, 0.4, "alt"),
              ("Garderobe mit Hutablage", 6.55, 8.4, 0.4, 1.4, "alt"),
              ("Truhe mit Sitzkissen", 8.95, 8.4, 0.5, 1.2, "alt")]),
    R("Wohnhaus", "Erdgeschoss", "Stube", 0, 4, 6.5, 6,
      fenster=[("S", 1.0, 1.4), ("S", 3.8, 1.4), ("W", 2.3, 1.2)], tueren=[("O", 3.0, "Diele mit Treppe"), ("N", 1.3, "Büro des Hofs")],
      moebel=[("Kamin mit Steinsims", 0.0, 4.7, 0.6, 1.6, "alt"),
              ("Ohrensessel", 0.9, 5.0, 0.8, 0.8, "stoff"), ("Ohrensessel", 0.9, 6.3, 0.8, 0.8, "stoff"),
              ("Sofa, Leder, alt", 2.6, 7.7, 2.2, 0.9, "stoff"),
              ("Couchtisch, Eiche", 2.9, 6.0, 1.2, 0.7, "alt"),
              ("Lowboard mit Fernseher", 3.3, 4.05, 1.8, 0.45, "modern"),
              ("Eichenschrank mit Vitrine", 0.05, 7.6, 0.5, 2.0, "alt"),
              ("Platz für den Christbaum", 5.4, 8.9, 1.0, 1.0, "gruen")]),
    R("Wohnhaus", "Erdgeschoss", "Büro des Hofs", 0, 0, 3.5, 4,
      fenster=[("N", 1.0, 1.0)], tueren=[("S", 1.3, "Stube")],
      moebel=[("Schreibtisch, höhenverstellbar, zwei Bildschirme", 0.6, 0.05, 1.8, 0.8, "modern"),
              ("Bürostuhl", 1.2, 1.0, 0.6, 0.6, "modern"),
              ("Aktenschrank", 2.95, 0.3, 0.5, 1.2, "modern"),
              ("Regal mit Ordnern und Herdbüchern", 0.05, 1.3, 0.4, 2.0, "alt"),
              ("Drucker auf Rollwagen", 2.9, 2.6, 0.5, 0.5, "modern")]),
    R("Wohnhaus", "Erdgeschoss", "Duschbad", 3.5, 0, 3, 4,
      fenster=[("N", 1.0, 0.8)], tueren=[("O", 0.1, "Diele mit Treppe")],
      moebel=[("Dusche", 3.55, 0.05, 1.0, 1.0, "nass"), ("WC", 5.9, 3.2, 0.55, 0.7, "nass"),
              ("Waschtisch", 3.55, 3.4, 0.9, 0.55, "nass")]),
    R("Wohnhaus", "Erdgeschoss", "Speisekammer", 9.5, 0, 2.5, 4,
      fenster=[("N", 0.8, 0.8)], tueren=[("W", 1.5, "Diele mit Treppe")],
      moebel=[("Regal", 9.55, 0.05, 0.4, 1.2, "holz"), ("Regal", 11.55, 0.05, 0.4, 3.9, "holz"),
              ("Gefriertruhe", 9.55, 2.6, 0.7, 1.3, "modern")]),
    R("Wohnhaus", "Erdgeschoss", "Stiefelraum", 12, 0, 3, 4,
      tueren=[("O", 1.5, "außen"), ("S", 0.8, "Küche")],
      moebel=[("Bank mit Stiefelfach", 12.05, 0.05, 1.6, 0.5, "holz"), ("Hakenleiste mit Jacken", 13.8, 0.05, 1.15, 0.3, "holz"),
              ("Ausgussbecken", 12.05, 1.9, 0.5, 0.7, "nass"), ("Hundebett und Napf von Bran", 14.15, 2.95, 0.8, 0.8, "stoff")]),
    R("Wohnhaus", "Erdgeschoss", "Küche", 9.5, 4, 5.5, 6,
      fenster=[("S", 0.9, 1.4), ("S", 3.5, 1.4), ("O", 2.5, 1.2)], tueren=[("W", 3.0, "Diele mit Treppe"), ("N", 3.3, "Stiefelraum")],
      moebel=[("Gasherd, alt, sechs Flammen, zwei Backöfen", 11.0, 4.05, 1.2, 0.7, "alt"),
              ("Arbeitsplatte mit Unterschränken", 9.55, 4.05, 1.4, 0.65, "holz"),
              ("Steinspüle unter dem Fenster", 14.3, 6.4, 0.65, 1.3, "alt"),
              ("Kühlschrank mit Gefrierfach", 14.25, 8.3, 0.7, 0.75, "modern"),
              ("Spülmaschine", 14.3, 5.6, 0.65, 0.6, "modern"),
              ("Küchenbuffet", 9.55, 5.3, 0.5, 1.4, "alt"),
              ("Esstisch für sechs, Eiche", 11.2, 6.6, 2.2, 1.0, "alt"),
              ("Stühle", 11.2, 6.0, 2.2, 0.5, "holz"), ("Stühle", 11.2, 7.65, 2.2, 0.5, "holz"),
              ("Fernseher an der Wand", 9.55, 8.5, 0.1, 1.0, "modern")]),
    # ---- Wohnhaus, Obergeschoss ----
    R("Wohnhaus", "Obergeschoss", "Flur mit Treppe", 6.5, 0, 3, 10,
      fenster=[("N", 1.1, 0.8)],
      moebel=[("Treppe vom Erdgeschoss", 6.6, 0.1, 1.0, 4.2, "alt"), ("Bodentreppe zum Dachboden", 8.3, 5.0, 0.8, 1.2, "holz"),
              ("Wäschetruhe", 8.95, 8.0, 0.5, 1.2, "alt")]),
    R("Wohnhaus", "Obergeschoss", "Bad", 0, 0, 4, 5,
      fenster=[("N", 1.5, 0.8)], tueren=[("O", 4.05, "Gang zum Bad")],
      moebel=[("Freistehende Badewanne", 0.3, 0.4, 0.8, 1.8, "nass"), ("Dusche", 2.95, 0.05, 1.0, 1.0, "nass"),
              ("Doppelwaschtisch", 0.05, 3.2, 0.55, 1.6, "nass"), ("WC", 3.3, 3.25, 0.65, 0.7, "nass")]),
    R("Wohnhaus", "Obergeschoss", "Wäsche", 4, 0, 2.5, 4,
      fenster=[("N", 0.8, 0.8)], tueren=[("S", 1.3, "Gang zum Bad")],
      moebel=[("Waschmaschine und Trockner", 4.05, 0.05, 0.65, 1.3, "modern"), ("Regal", 6.05, 0.05, 0.4, 2.0, "holz"),
              ("Bügelbrett", 4.05, 2.4, 0.4, 1.3, "holz"), ("Wäschekörbe", 4.85, 0.05, 0.7, 0.6, "holz")]),
    R("Wohnhaus", "Obergeschoss", "Gang zum Bad", 4, 4, 2.5, 1,
      tueren=[("O", 0.1, "Flur mit Treppe"), ("W", 0.05, "Bad"), ("N", 1.3, "Wäsche")]),
    R("Wohnhaus", "Obergeschoss", "Zimmer Rhiannon", 9.5, 0, 5.5, 5.5,
      fenster=[("N", 2.0, 1.2), ("O", 1.0, 1.2), ("O", 3.2, 1.0)], tueren=[("W", 2.0, "Flur mit Treppe")],
      moebel=[("Bett, Eisenrahmen, 1,4 m", 9.55, 3.95, 2.0, 1.5, "alt"),
              ("Decke von Bran vor dem Bett", 11.65, 4.5, 0.9, 0.9, "stoff"),
              ("Schreibtisch mit Laptop, Audio-Interface und Studienunterlagen", 13.15, 2.3, 0.8, 1.6, "holz"),
              ("Röhrenverstärker mit Box", 14.25, 0.1, 0.7, 0.55, "modern"),
              ("Gitarrenständer mit der Explorer", 13.6, 0.15, 0.45, 0.45, "alt"),
              ("Kleiderschrank, Bauernschrank", 9.55, 0.05, 1.3, 0.6, "alt"),
              ("Sessel", 11.0, 0.1, 0.8, 0.8, "stoff")]),
    R("Wohnhaus", "Obergeschoss", "Zimmer Cilian", 0, 5, 6.5, 5,
      fenster=[("S", 1.2, 1.2), ("S", 4.0, 1.2), ("W", 2.0, 1.2)], tueren=[("O", 2.5, "Flur mit Treppe")],
      moebel=[("Bett, Eiche, 1,4 m", 0.05, 5.05, 2.0, 1.5, "alt"),
              ("Bass-Combo mit 15-Zoll-Lautsprecher", 5.7, 5.1, 0.7, 0.55, "modern"),
              ("Bassständer mit dem Jackson", 5.0, 5.15, 0.45, 0.45, "alt"),
              ("Plattenspieler auf alter Kommode", 3.6, 5.05, 1.2, 0.5, "alt"),
              ("Regal mit Schachteln und Ersatzteilen", 0.05, 8.25, 0.4, 1.7, "holz"),
              ("Kleiderschrank", 5.85, 8.55, 0.6, 1.4, "alt"),
              ("Lesesessel", 2.5, 8.9, 0.8, 0.8, "stoff")]),
    R("Wohnhaus", "Obergeschoss", "Eltern", 9.5, 5.5, 5.5, 4.5,
      fenster=[("S", 1.5, 1.2), ("S", 3.8, 1.2)], tueren=[("W", 2.0, "Flur mit Treppe")],
      moebel=[("Doppelbett, Eiche", 12.9, 6.4, 2.05, 1.8, "alt"),
              ("Bauernschrank, bemalt", 9.55, 5.55, 0.6, 1.8, "alt"),
              ("Kommode", 11.3, 5.55, 1.2, 0.5, "alt"),
              ("Nachttische", 12.4, 6.4, 0.45, 1.8, "alt")]),
    # ---- Wohnhaus 2, Erdgeschoss ----
    R("Wohnhaus 2", "Erdgeschoss", "Wohnküche", 0, 0, 4.5, 7,
      fenster=[("N", 1.0, 1.2), ("W", 2.5, 1.2), ("S", 1.5, 1.2)], tueren=[("O", 5.2, "Diele mit Treppe"), ("O", 0.8, "Schlafzimmer")],
      moebel=[("Kochherd, Gas, alt", 0.05, 0.05, 1.0, 0.65, "alt"), ("Arbeitsplatte und Spüle", 1.1, 0.05, 1.5, 0.65, "holz"),
              ("Kühlschrank", 2.7, 0.05, 0.6, 0.65, "modern"),
              ("Kamin", 0.0, 4.0, 0.5, 1.4, "alt"),
              ("Tisch mit vier Stühlen, Eiche", 1.5, 2.2, 1.4, 1.0, "alt"),
              ("Ohrensessel von Peadar", 0.7, 5.9, 0.8, 0.8, "stoff"), ("Ohrensessel von Nuala", 1.7, 5.9, 0.8, 0.8, "stoff"),
              ("Kommode mit Fernseher", 3.95, 2.9, 0.5, 1.2, "modern")]),
    R("Wohnhaus 2", "Erdgeschoss", "Schlafzimmer", 4.5, 0, 4.5, 2.5,
      fenster=[("N", 1.0, 1.2), ("O", 0.6, 1.0)], tueren=[("W", 0.8, "Wohnküche"), ("S", 3.0, "Bad")],
      moebel=[("Doppelbett, 1,6 m, Eiche", 5.4, 0.05, 2.0, 1.6, "alt"), ("Nachttisch", 7.45, 0.05, 0.45, 0.45, "alt"),
              ("Kleiderschrank, alt", 4.55, 0.05, 0.55, 0.7, "alt")]),
    R("Wohnhaus 2", "Erdgeschoss", "Bad", 4.5, 2.5, 4.5, 2,
      fenster=[("O", 0.3, 0.8)], tueren=[("S", 1.5, "Diele mit Treppe"), ("N", 3.0, "Schlafzimmer")],
      moebel=[("Bodengleiche Dusche mit Haltegriff", 4.55, 2.55, 1.2, 1.2, "nass"), ("WC mit Stützgriffen", 6.0, 2.55, 0.55, 0.7, "nass"),
              ("Waschtisch, unterfahrbar", 8.35, 3.4, 0.6, 0.9, "nass")]),
    R("Wohnhaus 2", "Erdgeschoss", "Diele mit Treppe", 4.5, 4.5, 4.5, 2.5,
      tueren=[("S", 1.7, "außen")],
      moebel=[("Treppe in die Dachkammer", 7.85, 4.6, 1.0, 2.3, "alt"), ("Garderobe und Bank", 4.6, 6.4, 1.4, 0.5, "alt")]),
    # ---- Wohnhaus 2, Dachkammer ----
    R("Wohnhaus 2", "Dachkammer", "Spinnstube", 0, 1.2, 9, 4.6,
      fenster=[("W", 1.4, 1.0), ("O", 1.4, 1.0)],
      moebel=[("Spinnrad", 0.6, 2.2, 0.8, 0.6, "alt"), ("Stuhl am Spinnrad", 1.5, 2.3, 0.5, 0.5, "holz"),
              ("Körbe mit Wolle", 0.1, 4.6, 2.2, 0.6, "stoff"), ("Haspel", 3.0, 1.4, 0.6, 0.6, "alt"),
              ("Tisch für das Stricken", 3.6, 3.2, 1.4, 0.8, "alt"), ("Sessel", 5.4, 3.2, 0.8, 0.8, "stoff"),
              ("Treppenluke", 7.85, 3.4, 1.0, 2.3, "holz")]),
    R("Wohnhaus 2", "Dachkammer", "Abseite Nord", 0, 0, 9, 1.2, neben=True, tueren=[("S", 5.6, "Spinnstube")]),
    R("Wohnhaus 2", "Dachkammer", "Abseite Süd", 0, 5.8, 9, 1.2, neben=True, tueren=[("N", 5.6, "Spinnstube")]),
]

# ---------------------------------------------------------------------------------------------
def flaeche(r): return r["b"] * r["h"]
def finde(name):
    treffer = [r for r in RAEUME if f'{r["haus"]}/{r["name"]}' == name or r["name"] == name]
    if not treffer: sys.exit(f"Kein Raum „{name}“. --liste zeigt alle.")
    if len(treffer) > 1: sys.exit("Mehrdeutig, bitte mit Haus: " + ", ".join(f'„{r["haus"]}/{r["name"]}“' for r in treffer))
    return treffer[0]

def tuer_rechteck(r, wand, von):
    """Freihaltefläche 0,9 x 0,9 m innen vor der Tür."""
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    return {"N": (x + von, y, 0.9, 0.9), "S": (x + von, y + h - 0.9, 0.9, 0.9),
            "W": (x, y + von, 0.9, 0.9), "O": (x + b - 0.9, y + von, 0.9, 0.9)}[wand]

def schneidet(a, b, tol=0.02):
    return a[0] < b[0] + b[2] - tol and b[0] < a[0] + a[2] - tol and a[1] < b[1] + b[3] - tol and b[1] < a[1] + a[3] - tol

def pruefe(r):
    """Möbel liegen im Raum, überschneiden sich nicht und lassen die Türen frei; Fenster und Türen liegen in der Wand."""
    meld = []
    m = [(n, (x, y, b, h)) for n, x, y, b, h, _ in r["moebel"]]
    for n, q in m:
        if q[0] < r["x"] - 0.01 or q[1] < r["y"] - 0.01 or q[0] + q[2] > r["x"] + r["b"] + 0.01 or q[1] + q[3] > r["y"] + r["h"] + 0.01:
            meld.append(f"ragt aus dem Raum: {n}")
    for i in range(len(m)):
        for j in range(i + 1, len(m)):
            if schneidet(m[i][1], m[j][1]): meld.append(f"überschneidet sich: {m[i][0]} / {m[j][0]}")
    for wand, von, ziel in r["tueren"]:
        t = tuer_rechteck(r, wand, von)
        for n, q in m:
            if schneidet(q, t) and not n.startswith("Treppe"): meld.append(f"steht vor der Tür nach {ziel}: {n}")
        lang = r["b"] if wand in "NS" else r["h"]
        if von < 0 or von + 0.9 > lang + 0.01: meld.append(f"Tür nach {ziel} liegt nicht in der Wand")
    for wand, von, l in r["fenster"]:
        lang = r["b"] if wand in "NS" else r["h"]
        if von < 0 or von + l > lang + 0.01: meld.append(f"Fenster nach {wand} ab {von} m liegt nicht in der Wand")
    return meld

# ---------------------------------------------------------------------------------------------
def svg_text(x, y, s, gr=0.42, farbe=None, fett=False, kursiv=False, anker="middle"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Georgia, serif" font-size="{gr:.3f}" fill="{farbe or P["schrift"]}" text-anchor="{anker}"'
            f'{" font-weight=\"bold\"" if fett else ""}{" font-style=\"italic\"" if kursiv else ""}>{s}</text>')

def raum_svg(r, moebliert, beschriften=True):
    o = []
    farbe = P["neben"] if r["neben"] else P["raum"]
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    o.append(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{farbe}" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- {r["name"]}, {flaeche(r):.1f} m² -->')
    for wand, von, l in r["fenster"]:
        q = {"N": (x + von, y - WAND, l, WAND), "S": (x + von, y + h, l, WAND), "W": (x - WAND, y + von, WAND, l), "O": (x + b, y + von, WAND, l)}[wand]
        o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["glas"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Fenster {l} m nach {wand} -->')
    for wand, von, ziel in r["tueren"]:
        if ziel == "außen":
            q = {"N": (x + von, y - WAND, 0.9, WAND), "S": (x + von, y + h, 0.9, WAND), "W": (x - WAND, y + von, WAND, 0.9), "O": (x + b, y + von, WAND, 0.9)}[wand]
            o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["weg"]}" stroke="{P["rot"]}" stroke-width="0.06"/><!-- Haustür / Hintertür -->')
        else:
            q = {"N": (x + von, y - 0.12, 0.9, 0.24), "S": (x + von, y + h - 0.12, 0.9, 0.24), "W": (x - 0.12, y + von, 0.24, 0.9), "O": (x + b - 0.12, y + von, 0.24, 0.9)}[wand]
            o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["raum"]}"/><!-- Tür nach {ziel} -->')
    if moebliert:
        for n, mx, my, mb, mh, art in r["moebel"]:
            o.append(f'<rect x="{mx}" y="{my}" width="{mb}" height="{mh}" fill="{P.get(art, P["holz"])}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.03"/><!-- {n} -->')
    if beschriften:
        gr = min(0.42, 0.9 * b / (0.5 * len(r["name"])))
        o.append(svg_text(x + b / 2, y + h / 2 - 0.1, r["name"], gr, fett=moebliert))
        o.append(svg_text(x + b / 2, y + h / 2 + 0.45, f"{flaeche(r):.1f} m²".replace(".", ","), 0.34, P["schrift2"]))
    return o

def blatt(moebliert):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -3 52 33" width="2080" height="1320">',
         f'<rect x="-2" y="-3" width="52" height="33" fill="{P["papier"]}"/>']
    for haus, d in HAEUSER.items():
        for gs, (ox, oy) in d["geschosse"].items():
            o.append(f'<g transform="translate({ox},{oy})"><!-- {haus} · {gs} -->')
            o.append(f'<rect x="{-WAND}" y="{-WAND}" width="{d["ib"] + 2 * WAND}" height="{d["ih"] + 2 * WAND}" fill="{P["stein"]}"/><!-- Außenwand Feldstein {WAND} m -->')
            for r in RAEUME:
                if r["haus"] == haus and r["geschoss"] == gs: o += raum_svg(r, moebliert)
            o.append(svg_text(d["ib"] / 2, -1.3, f"{haus} · {gs}", 0.6, fett=True))
            o.append('</g>')
    leg = [(P["stein"], "Außenwand Feldstein 0,5 m"), (P["glas"], "Fenster"), (P["weg"], "Haustür / Hintertür"), (P["neben"], "Nebenfläche")]
    if moebliert:
        leg += [(P["alt"], "altes Möbel"), (P["holz"], "Holz, schlicht"), (P["modern"], "Technik, modern"), (P["stoff"], "Polster, Textil"), (P["nass"], "Sanitär")]
    o.append(svg_text(37, 15.5, "Legende", 0.5, fett=True))
    for k, (f, s) in enumerate(leg):
        o.append(f'<rect x="33" y="{16.4 + k * 1.0}" width="0.9" height="0.7" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(svg_text(34.3, 17.0 + k * 1.0, s, 0.42, anker="start"))
    o.append(f'<rect x="40" y="27" width="5" height="0.25" fill="{P["kontur"]}"/><!-- Maßstab 5 m -->')
    o.append(svg_text(42.5, 26.7, "5 m", 0.4))
    o.append(f'<path d="M47 -1.5 l-0.6 1.5 l1.2 0 z" fill="{P["kontur"]}"/>')
    o.append(svg_text(47, 0.7, "N", 0.5))
    o.append(svg_text(24, 29.5, f'MacPherson-Hof · Grundrisse der beiden Wohnhäuser ({"möbliert" if moebliert else "unmöbliert"})', 0.8, fett=True))
    o.append('</svg>')
    return "\n".join(o)

def einzelraum(r):
    m = 1.2
    x0, y0, bb, hh = r["x"] - m, r["y"] - m - 0.6, r["b"] + 2 * m, r["h"] + 2 * m + 0.6
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {bb} {hh}" width="{bb * 120:.0f}" height="{hh * 120:.0f}">',
         f'<rect x="{x0}" y="{y0}" width="{bb}" height="{hh}" fill="{P["papier"]}"/>',
         f'<rect x="{r["x"] - WAND}" y="{r["y"] - WAND}" width="{r["b"] + 2 * WAND}" height="{r["h"] + 2 * WAND}" fill="{P["stein"]}"/>']
    o += raum_svg(r, True, beschriften=False)
    for n, x, y, b, h, _ in r["moebel"]:
        kurz = n.split(",")[0]
        o.append(svg_text(x + b / 2, y + h / 2 + 0.07, kurz, min(0.2, 0.95 * max(b, 0.7) / (0.5 * max(1, len(kurz))))))
    o.append(svg_text(r["x"] + r["b"] / 2, y0 + 0.5, f'{r["haus"]} · {r["geschoss"]} · {r["name"]} · {flaeche(r):.1f} m²'.replace(".", ","), 0.32, fett=True))
    o.append('</svg>')
    return "\n".join(o)

# ---------------------------------------------------------------------------------------------
if __name__ == "__main__":
    a = sys.argv[1:]
    if "--liste" in a:
        for r in RAEUME:
            print(f'{r["haus"]:<11} {r["geschoss"]:<13} {r["name"]:<20} {flaeche(r):6.1f} m²{"  (Nebenfläche)" if r["neben"] else ""}')
    elif "--pruefen" in a:
        n = 0
        for r in RAEUME:
            for z in pruefe(r):
                print(f'{r["haus"]}/{r["name"]}: {z}'); n += 1
        print(f"{n} Befunde")
    elif "--raum" in a:
        r = finde(a[a.index("--raum") + 1])
        print(f'{r["haus"]} · {r["geschoss"]} · {r["name"]}: {flaeche(r):.1f} m², {r["b"]} x {r["h"]} m')
        for w, v, l in r["fenster"]: print(f"  Fenster nach {w}, {l} m, ab {v} m")
        for w, v, z in r["tueren"]: print(f"  Tür in der Wand {w} ab {v} m nach {z}")
        for n, x, y, b, h, art in r["moebel"]: print(f"  {n}: {b} x {h} m bei {x}/{y} ({art})")
        for z in pruefe(r): print("  Prüfung:", z)
        ziel = os.path.join(HIER, f'Raum_{r["haus"]}_{r["name"]}.svg'.replace(" ", "_"))
        open(ziel, "w", encoding="utf-8").write(einzelraum(r)); print(ziel)
    else:
        for moebliert, datei in ((False, "MacPherson_Hof_Grundrisse.svg"), (True, "MacPherson_Hof_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(moebliert)); print(os.path.join(HIER, datei))
