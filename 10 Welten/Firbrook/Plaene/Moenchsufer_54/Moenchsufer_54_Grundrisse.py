#!/usr/bin/env python3
"""Grundrisse des Cottages Mönchsufer 54 in Klosterbrunn (Simon Bartel), unmöbliert und möbliert.
Eingerichtet wird Raum für Raum gemeinsam mit Simon; Räume ohne bestätigte Einrichtung stehen leer (nur Treppen).

1 Einheit = 1 m, Norden oben. Außenmaße 10 x 7,5 m wie im Stadtplan, traufständig zum Uferweg im Süden,
Außenwände aus Kalkbruchstein 0,5 m, Innenwände vereinfacht als Linie. Lichte Innenmaße 9 x 6,5 m.
Koordinaten ab der Innenkante Nordwest (x nach Osten, y nach Süden).
Geschosse: Erdgeschoss, Obergeschoss, Dachgeschoss mit Dachzimmer und Dachboden (Kniestock 1,0 m, Dachneigung 45°, Abseiten 0,6 m tief);
dazu der steinerne Schuppen im Garten (außen 5 x 4 m, Wände 0,4 m) mit dem Proberaum.

Die Daten stehen Raum für Raum in RAEUME; jeder Raum lässt sich einzeln ausgeben und prüfen.

Aufruf:
  python3 Moenchsufer_54_Grundrisse.py                  ganzes Blatt, unmöbliert und möbliert (SVG neben dem Skript)
  python3 Moenchsufer_54_Grundrisse.py --liste          alle Räume mit Fläche und Wohnfläche
  python3 Moenchsufer_54_Grundrisse.py --raum "Küche"   ein Raum: Fläche, Fenster, Türen, Möbel, Prüfung; SVG des Raums
  python3 Moenchsufer_54_Grundrisse.py --pruefen        alle Räume prüfen (Möbel im Raum, keine Überschneidung, Türen frei)

Möbel, deren Name mit „Decke:“ beginnt, hängen an der Decke und werden bei Überschneidungen nicht geprüft.
Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Palette wie im Stadtplan. Nur Python 3, keine weiteren Pakete."""
import os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WAND = 0.5
TITEL = "Mönchsufer 54 · Grundrisse"
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", stein="#d9c48f",
         raum="#fbf9f4", neben="#e4ded0", weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9",
         holz="#c9a77c", alt="#a8845a", modern="#9aa3a8", stoff="#b9a7a0", nass="#cfe0e6", gruen="#8fa87a")

# Häuser: lichte Innenmaße, Wanddicke und Lage der Geschosse auf dem Blatt
HAEUSER = {
    "Cottage":  dict(ib=9, ih=6.5, wand=0.5, geschosse={"Erdgeschoss": (0, 0), "Obergeschoss": (11.5, 0), "Dachgeschoss": (23, 0)}),
    "Schuppen": dict(ib=4.2, ih=3.2, wand=0.4, geschosse={"Proberaum": (0, 11)}),
    "Anbau":    dict(ib=4.0, ih=4.5, wand=0.5, geschosse={"Esszimmer": (5.0, -5.0)}),  # nördlich an der Küche, Südwand = Nordwand des Hauses
}

def R(haus, geschoss, name, x, y, b, h, neben=False, fenster=(), tueren=(), moebel=(), wf=1.0):
    """wf: Anteil an der Wohnfläche (1 voll, 0,5 unter 2 m lichter Höhe, 0 nicht Wohnfläche)."""
    return dict(haus=haus, geschoss=geschoss, name=name, x=x, y=y, b=b, h=h, neben=neben, wf=wf,
                fenster=list(fenster), tueren=list(tueren), moebel=list(moebel))

RAEUME = [
    # ---- Erdgeschoss ----
    R("Cottage", "Erdgeschoss", "Wohnzimmer", 0, 0, 4.6, 6.5,
      fenster=[("S", 0.8, 1.2), ("S", 2.8, 1.2), ("N", 1.6, 1.0)], tueren=[("O", 5.3, "Diele mit Treppe")],
      moebel=[("Leinwand, 115 Zoll, an der Westwand", 0.0, 1.98, 0.04, 2.54, "modern"),
              ("Fernsehtisch mit Arc Ultra, darunter Sub 4", 0.06, 2.55, 0.45, 1.4, "holz"),
              ("Filmregal rechts neben der Leinwand", 0.06, 0.15, 0.4, 1.7, "holz"),
              ("Decke: Beamer über der Couchlehne, rund 3,05 m vor der Leinwand", 3.05, 3.1, 0.3, 0.25, "modern"),
              ("Wohnlandschaft Cord, Längsseite mit Blick zur Leinwand", 2.15, 1.3, 0.85, 3.7, "stoff"),
              ("Wohnlandschaft Cord, Recamiere zur Leinwand", 1.15, 1.3, 1.0, 0.85, "stoff"),
              ("Kaminofen auf Steinplatte, mittig an der Wand zur Diele", 3.8, 2.85, 0.8, 0.8, "modern"),
              ("Era 300 hinter dem Nordende der Couch", 3.05, 1.3, 0.26, 0.16, "modern"),
              ("Era 300 hinter dem Südende der Couch", 3.05, 4.84, 0.26, 0.16, "modern"),
              ("Schaukelstuhl nördlich vom Ofen, versetzt zum Feuer", 3.4, 1.0, 0.9, 1.15, "stoff"),
              ("Schaukelstuhl südlich vom Ofen, versetzt zum Feuer", 3.4, 4.1, 0.9, 1.15, "stoff"),
              ("Platz für den Christbaum", 0.1, 5.3, 1.1, 1.1, "gruen"),
              ("Buchregal an der Nordwand, Ostecke", 2.8, 0.05, 1.75, 0.35, "holz"),
              ("Sideboard mit der Kamera, Nordwand Westecke", 0.5, 0.05, 1.05, 0.45, "holz")]),
    R("Cottage", "Erdgeschoss", "Diele mit Treppe", 4.6, 0, 2.0, 6.5,
      tueren=[("S", 0.55, "außen"), ("O", 4.2, "Küche")],
      moebel=[("Treppe ins Obergeschoss, Eiche, gerade", 4.65, 0.1, 1.0, 3.6, "alt"),
              ("Garderobe mit Hakenleiste", 6.15, 0.15, 0.4, 1.6, "holz"),
              ("Schuhbank", 6.15, 1.9, 0.4, 1.0, "holz")]),
    R("Cottage", "Erdgeschoss", "Küche", 6.6, 0, 2.4, 6.5,
      fenster=[("O", 1.0, 1.0), ("O", 4.6, 1.0), ("S", 0.7, 1.0)], tueren=[("W", 4.2, "Diele mit Treppe"), ("N", 0.2, "Esszimmer")],
      moebel=[("Küchenzeile Nord neben der Hintertür, mit Kaffeevollautomat und Era 100", 7.7, 0.0, 1.3, 0.6, "holz"),
              ("Küchenzeile Ost mit Spüle unter dem Fenster und Geschirrspüler", 8.4, 0.6, 0.6, 2.2, "holz"),
              ("Range Cooker Gurari, 90 cm, mittig an der Ostwand, Haube darüber", 8.385, 2.8, 0.615, 0.9, "alt"),
              ("Küchenzeile Ost, freie Arbeitsfläche", 8.4, 3.7, 0.6, 2.2, "holz"),
              ("Küchenzeile Süd unter dem Fenster, freie Arbeitsfläche und Küchenmaschine", 6.6, 5.9, 2.4, 0.6, "holz"),
              ("Kühlschrank, raumhoch", 6.6, 1.0, 0.65, 0.6, "modern"),
              ("Gefrierschrank, raumhoch", 6.6, 1.6, 0.65, 0.6, "modern"),
              ("Sideboards mit Ablage an der Westwand", 6.6, 2.3, 0.45, 1.8, "holz"),
              ("Decke: Hängeschränke Ost, Nordende", 8.65, 0.0, 0.35, 1.0, "holz"),
              ("Decke: Hängeschränke Ost, zwischen Fenster und Haube", 8.65, 2.0, 0.35, 0.8, "holz"),
              ("Decke: Hängeschränke Ost, zwischen Haube und Fenster", 8.65, 3.7, 0.35, 0.9, "holz"),
              ("Decke: Hängeschränke Ost, Südende", 8.65, 5.6, 0.35, 0.9, "holz")]),
    # ---- Obergeschoss ----
    R("Cottage", "Obergeschoss", "Flur mit Treppen", 4.6, 0, 2.0, 6.5,
      fenster=[],
      moebel=[("Treppe vom Erdgeschoss", 4.65, 0.1, 1.0, 3.6, "alt"),
              ("Treppe in das Dachgeschoss, steiler, Eiche", 5.75, 0.6, 0.8, 2.5, "alt")]),
    R("Cottage", "Obergeschoss", "Schlafzimmer", 0, 0, 4.6, 4.7,
      fenster=[("N", 1.6, 1.0), ("W", 1.5, 1.0)], tueren=[("O", 3.8, "Flur mit Treppen")],
      moebel=[("Schornstein in der Ostwand", 4.2, 2.85, 0.4, 0.8, "alt"),
              ("Doppelbett 1,8 m, Kopfende an der Südwand", 1.3, 2.6, 1.8, 2.1, "stoff"),
              ("Nachttisch rechts mit Wecker und Ladestation", 3.15, 4.25, 0.5, 0.45, "holz"),
              ("Nachttisch links mit Era 100", 0.75, 4.25, 0.5, 0.45, "holz"),
              ("Kommode für Bettwäsche und Schlafanzüge, mit Pokal", 4.1, 0.3, 0.5, 1.3, "holz")]),
    R("Cottage", "Obergeschoss", "Ankleide", 0, 4.7, 4.6, 1.8,
      fenster=[("S", 1.8, 1.0)], tueren=[("O", 0.7, "Flur mit Treppen")],
      moebel=[("Spiegelschrank raumhoch, Nordwand", 0.0, 4.7, 4.6, 0.5, "holz"),
              ("Spiegelschrank raumhoch, Südwand links vom Fenster", 0.0, 6.0, 1.8, 0.5, "holz"),
              ("Spiegelschrank raumhoch, Südwand rechts vom Fenster", 2.8, 6.0, 0.9, 0.5, "holz")]),
    R("Cottage", "Obergeschoss", "Bad", 6.6, 0, 2.4, 4.7,
      fenster=[("O", 1.6, 0.8)], tueren=[("W", 3.8, "Flur mit Treppen")],
      moebel=[("Freistehende Duobadewanne, 1,8 x 0,8 m", 6.9, 0.3, 1.8, 0.8, "nass"),
              ("Waschtischschrank mit zwei Waschbecken, Westwand", 6.6, 1.4, 0.5, 1.4, "nass"),
              ("WC, wandhängend", 8.4, 2.6, 0.6, 0.4, "nass"),
              ("Handtuchheizkörper", 6.6, 2.95, 0.1, 0.75, "modern"),
              ("Bodentiefe Dusche mit Glaswand, Südostecke", 7.8, 3.5, 1.2, 1.2, "nass")]),
    R("Cottage", "Obergeschoss", "Hauswirtschaft", 6.6, 4.7, 2.4, 1.8,
      fenster=[("S", 0.8, 0.8)], tueren=[("W", 0.7, "Flur mit Treppen")],
      moebel=[("Wärmepumpe, Innenteil mit Speicher", 8.4, 4.75, 0.6, 0.7, "modern"),
              ("Waschmaschine", 8.4, 5.85, 0.6, 0.6, "modern"),
              ("Regal mit Waschmittel und Putzzeug, Nordwand", 6.6, 4.7, 1.7, 0.4, "holz"),
              ("Wäscheständer, zusammengeklappt an der Südwand", 7.5, 6.35, 0.8, 0.15, "modern")]),
    # ---- Dachgeschoss: Dachzimmer (West, mit Gaube) und Dachboden (Ost, Lager) ----
    R("Cottage", "Dachgeschoss", "Dachzimmer", 0, 0.6, 5.6, 5.3,
      fenster=[("S", 3.6, 1.6), ("W", 1.9, 0.9)], tueren=[("O", 2.6, "Dachboden")],
      moebel=[("Schornstein", 4.2, 2.85, 0.4, 0.8, "alt"),
              ("Schreibtisch 2,0 × 0,8 m, 57-Zoll-Monitor, Lenkrad, PC", 3.4, 5.1, 2.0, 0.8, "holz"),
              ("Schreibtischstuhl", 4.1, 4.3, 0.6, 0.6, "modern"),
              ("Regal Giebelwand: Videospiele, Pokale, Seitenspiegel", 0.0, 3.45, 0.4, 1.9, "holz"),
              ("Kniestockregal Nordwand: Modellautos 1:18", 2.2, 0.6, 3.4, 0.35, "holz"),
              ("Sitzsack", 0.1, 0.7, 0.9, 0.9, "stoff"),
              ("Sitzsack", 1.1, 0.7, 0.9, 0.9, "stoff")]),
    R("Cottage", "Dachgeschoss", "Dachboden", 5.6, 0.6, 3.4, 5.3, wf=0,
      fenster=[("O", 1.9, 0.9)], tueren=[("W", 2.6, "Dachzimmer")],
      moebel=[("Treppe vom Obergeschoss", 5.75, 0.6, 0.8, 2.5, "alt"),
              ("Regal mit Deko-Kisten, Ostwand, nördlich vom Fenster", 8.5, 0.6, 0.5, 1.85, "holz"),
              ("Regal mit Deko-Kisten, Ostwand, südlich vom Fenster", 8.5, 3.45, 0.5, 2.45, "holz"),
              ("Regale mit Kisten, Südseite", 6.6, 5.4, 1.85, 0.5, "holz")]),
    R("Cottage", "Dachgeschoss", "Abseite Nord", 0, 0, 9, 0.6, neben=True, wf=0),
    R("Cottage", "Dachgeschoss", "Abseite Süd", 0, 5.9, 9, 0.6, neben=True, wf=0),
    # ---- Anbau ----
    R("Anbau", "Esszimmer", "Esszimmer", 0, 0, 4.0, 4.5,
      fenster=[("N", 1.0, 1.5), ("O", 1.5, 1.5)], tueren=[("S", 1.8, "Küche"), ("W", 2.0, "außen")],
      moebel=[("Runder Eichentisch, Ø 1,5 m, mit acht gepolsterten Stühlen ringsum", 0.9, 1.0, 2.5, 2.5, "holz"),
              ("Regal für Geschirr und Gläser, Ostwand Nord", 3.6, 0.05, 0.4, 1.4, "holz"),
              ("Regal für Geschirr, Gläser und Tischwäsche, Ostwand Süd", 3.6, 3.05, 0.4, 1.4, "holz"),
              ("Regal mit Ablage, Westwand Nord", 0.0, 0.05, 0.45, 1.9, "holz"),
              ("Regal mit Ablage, Westwand Süd", 0.0, 3.0, 0.45, 1.45, "holz")]),
    # ---- Schuppen ----
    R("Schuppen", "Proberaum", "Proberaum", 0, 0, 4.2, 3.2, wf=0,
      fenster=[("W", 1.1, 0.8)], tueren=[("S", 1.6, "außen")],
      moebel=[("Schlagzeug Tama, schräg in der Nordostecke, auf Teppich", 2.0, 0.0, 2.2, 2.0, "modern"),
              ("Gitarrenverstärker", 0.3, 0.05, 0.75, 0.4, "modern"),
              ("Bassverstärker", 1.15, 0.05, 0.65, 0.45, "modern"),
              ("Sofa unter dem Westfenster", 0.0, 0.8, 0.85, 1.8, "stoff"),
              ("Kühlschrank für Getränke", 0.05, 2.65, 0.5, 0.5, "modern"),
              ("Tisch Aufnahme-Ecke: Interface, Laptop, Mischpult", 2.7, 2.6, 1.5, 0.6, "holz")]),
]

# Wohnfläche Dachzimmer: lichte Höhe 2 m erst 1,0 m hinter dem Kniestock; die Streifen dazwischen zählen zur Hälfte
DACH_HALB = 0.4  # m je Seite im Raum zwischen 1 und 2 m lichter Höhe (bei 0,6 m Abseite, 45°, Kniestock 1,0 m)

# ---------------------------------------------------------------------------------------------
def flaeche(r): return r["b"] * r["h"]
def wohnflaeche(r):
    if r["wf"] == 0: return 0.0
    if r["geschoss"] == "Dachgeschoss" and not r["neben"]:
        return flaeche(r) - 2 * DACH_HALB * r["b"] * 0.5
    return flaeche(r) * r["wf"]
def finde(name):
    treffer = [r for r in RAEUME if f'{r["haus"]}/{r["name"]}' == name or r["name"] == name]
    if not treffer: sys.exit(f"Kein Raum „{name}“. --liste zeigt alle.")
    if len(treffer) > 1: sys.exit("Mehrdeutig, bitte mit Haus: " + ", ".join(f'„{r["haus"]}/{r["name"]}“' for r in treffer))
    return treffer[0]

def tuer_rechteck(r, wand, von):
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    return {"N": (x + von, y, 0.9, 0.9), "S": (x + von, y + h - 0.9, 0.9, 0.9),
            "W": (x, y + von, 0.9, 0.9), "O": (x + b - 0.9, y + von, 0.9, 0.9)}[wand]

def schneidet(a, b, tol=0.02):
    return a[0] < b[0] + b[2] - tol and b[0] < a[0] + a[2] - tol and a[1] < b[1] + b[3] - tol and b[1] < a[1] + a[3] - tol

def pruefe(r):
    meld = []
    m = [(n, (x, y, b, h)) for n, x, y, b, h, _ in r["moebel"]]
    boden = [(n, q) for n, q in m if not n.startswith("Decke:")]
    for n, q in m:
        if q[0] < r["x"] - 0.01 or q[1] < r["y"] - 0.01 or q[0] + q[2] > r["x"] + r["b"] + 0.01 or q[1] + q[3] > r["y"] + r["h"] + 0.01:
            meld.append(f"ragt aus dem Raum: {n}")
    for i in range(len(boden)):
        for j in range(i + 1, len(boden)):
            if schneidet(boden[i][1], boden[j][1]): meld.append(f"überschneidet sich: {boden[i][0]} / {boden[j][0]}")
    for wand, von, ziel in r["tueren"]:
        t = tuer_rechteck(r, wand, von)
        for n, q in boden:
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
    W = HAEUSER[r["haus"]]["wand"]
    farbe = P["neben"] if r["neben"] else P["raum"]
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    o.append(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{farbe}" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- {r["name"]}, {flaeche(r):.1f} m² -->')
    for wand, von, l in r["fenster"]:
        q = {"N": (x + von, y - W, l, W), "S": (x + von, y + h, l, W), "W": (x - W, y + von, W, l), "O": (x + b, y + von, W, l)}[wand]
        if r["geschoss"] == "Dachgeschoss" and wand == "S": q = (x + von, y + h, l, 0.6 + W)  # Gaube bis in die Traufe
        o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["glas"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Fenster {l} m nach {wand} -->')
    for wand, von, ziel in r["tueren"]:
        if ziel == "außen":
            q = {"N": (x + von, y - W, 0.9, W), "S": (x + von, y + h, 0.9, W), "W": (x - W, y + von, W, 0.9), "O": (x + b, y + von, W, 0.9)}[wand]
            o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["weg"]}" stroke="{P["rot"]}" stroke-width="0.06"/><!-- Haustür / Hintertür -->')
        else:
            q = {"N": (x + von, y - 0.12, 0.9, 0.24), "S": (x + von, y + h - 0.12, 0.9, 0.24), "W": (x - 0.12, y + von, 0.24, 0.9), "O": (x + b - 0.12, y + von, 0.24, 0.9)}[wand]
            o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["raum"]}"/><!-- Tür nach {ziel} -->')
    if moebliert:
        for n, mx, my, mb, mh, art in r["moebel"]:
            extra = ' stroke-dasharray="0.08 0.06"' if n.startswith("Decke:") else ""
            o.append(f'<rect x="{mx}" y="{my}" width="{mb}" height="{mh}" fill="{P.get(art, P["holz"])}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.03"{extra}/><!-- {n} -->')
    if beschriften:
        gr = min(0.42, 0.9 * b / (0.5 * len(r["name"])))
        o.append(svg_text(x + b / 2, y + h / 2 - 0.1, r["name"], gr, fett=moebliert))
        o.append(svg_text(x + b / 2, y + h / 2 + 0.45, f"{flaeche(r):.1f} m²".replace(".", ","), 0.34, P["schrift2"]))
    return o

def blatt(moebliert):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -8 37 26" width="1850" height="1300">',
         f'<rect x="-2" y="-8" width="37" height="26" fill="{P["papier"]}"/>']
    for haus, d in HAEUSER.items():
        W = d["wand"]
        for gs, (ox, oy) in d["geschosse"].items():
            o.append(f'<g transform="translate({ox},{oy})"><!-- {haus} · {gs} -->')
            o.append(f'<rect x="{-W}" y="{-W}" width="{d["ib"] + 2 * W}" height="{d["ih"] + 2 * W}" fill="{P["stein"]}"/><!-- Außenwand Kalkbruchstein {W} m -->')
            for r in RAEUME:
                if r["haus"] == haus and r["geschoss"] == gs: o += raum_svg(r, moebliert)
            o.append(svg_text(2.3 if gs == "Erdgeschoss" else d["ib"] / 2, -1.2 if haus != "Anbau" else -1.0, gs if haus == "Cottage" else f"{haus} · {gs}", 0.6 if haus != "Anbau" else 0.45, fett=True))
            o.append('</g>')
    leg = [(P["stein"], "Außenwand Kalkbruchstein"), (P["glas"], "Fenster, im Dach Gaube"), (P["weg"], "Haustür / Hintertür"), (P["neben"], "Abseite unter 1 m")]
    if moebliert:
        leg += [(P["alt"], "altes Möbel, Eiche"), (P["holz"], "Holz, schlicht"), (P["modern"], "Technik"), (P["stoff"], "Polster, Textil"), (P["nass"], "Sanitär")]
    o.append(svg_text(10, 11.3, "Legende", 0.5, fett=True, anker="start"))
    for k, (f, s) in enumerate(leg):
        sp, ze = divmod(k, 5)
        o.append(f'<rect x="{10 + sp * 9}" y="{11.9 + ze * 0.9}" width="0.8" height="0.6" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(svg_text(11.1 + sp * 9, 12.4 + ze * 0.9, s, 0.4, anker="start"))
    o.append(f'<rect x="27" y="15.5" width="5" height="0.2" fill="{P["kontur"]}"/><!-- Maßstab 5 m -->')
    o.append(svg_text(29.5, 15.2, "5 m", 0.4))
    o.append(f'<path d="M33.5 -7.5 l-0.5 1.3 l1 0 z" fill="{P["kontur"]}"/>')
    o.append(svg_text(33.5, -5.6, "N", 0.45))
    o.append(svg_text(16.5, 17.3, f'{TITEL} · {"möbliert" if moebliert else "unmöbliert"}', 0.7, fett=True))
    o.append('</svg>')
    return "\n".join(o)

def einzelraum(r):
    """Ein Raum möbliert, Möbel nummeriert, Liste rechts daneben (lesbar auch auf dem Handy)."""
    W = HAEUSER[r["haus"]]["wand"]; m = 1.0
    liste_b = 8.5
    x0, y0 = r["x"] - m, r["y"] - m - 0.8
    bb, hh = r["b"] + 2 * m + liste_b, max(r["h"] + 2 * m + 0.8, 1.6 + 0.5 * len(r["moebel"]))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {bb} {hh}" width="{bb * 110:.0f}" height="{hh * 110:.0f}">',
         f'<rect x="{x0}" y="{y0}" width="{bb}" height="{hh}" fill="{P["papier"]}"/>',
         f'<rect x="{r["x"] - W}" y="{r["y"] - W}" width="{r["b"] + 2 * W}" height="{r["h"] + 2 * W}" fill="{P["stein"]}"/>']
    o += raum_svg(r, True, beschriften=False)
    lx = r["x"] + r["b"] + m + 0.2
    for k, (n, x, y, b, h, _) in enumerate(r["moebel"], 1):
        o.append(f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="0.2" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.03"/>')
        o.append(svg_text(x + b / 2, y + h / 2 + 0.09, str(k), 0.24, fett=True))
        o.append(svg_text(lx, y0 + 1.4 + 0.5 * (k - 1), f"{k}  {n}", 0.27, anker="start"))
    o.append(svg_text(x0 + bb / 2, y0 + 0.55, f'{r["geschoss"]} · {r["name"]} · {flaeche(r):.1f} m²'.replace(".", ","), 0.4, fett=True))
    o.append('</svg>')
    return "\n".join(o)

# ---------------------------------------------------------------------------------------------
if __name__ == "__main__":
    a = sys.argv[1:]
    if "--liste" in a:
        summe = 0
        for r in RAEUME:
            summe += wohnflaeche(r)
            print(f'{r["geschoss"]:<12} {r["name"]:<18} {flaeche(r):6.1f} m²   Wohnfläche {wohnflaeche(r):5.1f} m²')
        print(f"Wohnfläche Cottage gesamt: {summe:.1f} m²")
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
        ziel = os.path.join(HIER, f'Raum_{r["name"]}.svg'.replace(" ", "_"))
        open(ziel, "w", encoding="utf-8").write(einzelraum(r)); print(ziel)
    else:
        for moebliert, datei in ((False, "Moenchsufer_54_Grundrisse.svg"), (True, "Moenchsufer_54_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(moebliert)); print(os.path.join(HIER, datei))
