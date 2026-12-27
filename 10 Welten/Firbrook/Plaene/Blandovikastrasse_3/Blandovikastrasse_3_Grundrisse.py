#!/usr/bin/env python3
"""Grundrisse des Blockhauses Blandovikastraße 3 in Glenhaven (Tristan Gallant), unmöbliert und möbliert.
Eingerichtet wird Raum für Raum gemeinsam mit Simon; Räume ohne bestätigte Einrichtung stehen leer (nur Treppe, Kamin, Holzofen, Speicher).

1 Einheit = 1 m, Norden oben (Garten im Norden, Straße und Veranda im Süden). Außen 10 x 7,5 m, Wände aus Rundstämmen 0,3 m,
licht 9,4 x 6,9 m; Veranda 10 x 2,5 m vor der Südseite (zusammen 10 x 10 m wie im Stadtplan). Erdgeschoss 2,7 m hoch.
Dachgeschoss: Kniestock 1,0 m, 45°; lichte Höhe 1 m an der Wand, 2 m bei 1,0 m hinter dem Kniestock (Nord- und Südseite).
Wohnfläche: unter 1 m nicht, 1–2 m zur Hälfte, ab 2 m voll; Gauben (2,0 m breit) zählen voll; Treppe und Treppenloch nicht.
Die Diele geht als Flur von der Haustür (Süd) zur Hintertür (Nord) durch das Haus; die steile Treppe steigt in ihr nach Norden.

Aufruf:
  python3 Blandovikastrasse_3_Grundrisse.py            ganzes Blatt, unmöbliert und möbliert (SVG neben dem Skript)
  python3 Blandovikastrasse_3_Grundrisse.py --liste    alle Räume mit Fläche und Wohnfläche
  python3 Blandovikastrasse_3_Grundrisse.py --raum "Küche"
  python3 Blandovikastrasse_3_Grundrisse.py --pruefen

Möbel, deren Name mit „Decke:“ beginnt, hängen an der Decke und werden bei Überschneidungen nicht geprüft.
Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Nur Python 3."""
import os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
TITEL = "Blandovikastraße 3 · Grundrisse"
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", stein="#b98d5f",
         raum="#fbf9f4", neben="#e4ded0", weg="#cbbfa2", rot="#d98aa0", glas="#9fc3d9",
         holz="#c9a77c", alt="#a8845a", modern="#9aa3a8", stoff="#b9a7a0", nass="#cfe0e6", gruen="#8fa87a")

HAEUSER = {"Haus": dict(ib=9.4, ih=6.9, wand=0.3, geschosse={"Erdgeschoss": (0, 0), "Dachgeschoss": (11.0, 0)})}
IH = 6.9
KNIE = 1.0                                     # Abstand von der Wand, ab dem die lichte Höhe 2 m erreicht
GAUBEN = {"N": (0.8, 2.8), "S": (6.6, 8.6)}   # Gaube zum Garten über dem Schlafzimmer, zur Straße über dem Arbeitszimmer

def R(haus, geschoss, name, x, y, b, h, neben=False, fenster=(), tueren=(), moebel=(), wf=1.0, abzug=0.0):
    return dict(haus=haus, geschoss=geschoss, name=name, x=x, y=y, b=b, h=h, neben=neben, wf=wf, abzug=abzug,
                fenster=list(fenster), tueren=list(tueren), moebel=list(moebel))

E, D = ("Haus", "Erdgeschoss"), ("Haus", "Dachgeschoss")
RAEUME = [
    # ---- Erdgeschoss ----
    R(*E, "Küche", 0, 0, 3.6, 4.2, fenster=[("W", 0.6, 1.0), ("W", 2.6, 1.0), ("N", 1.2, 1.0)],
      tueren=[("O", 1.5, "Diele")],
      moebel=[("Holzofen der Großmutter mit Rauchrohr", 2.7, 0.0, 0.9, 0.65, "alt"),
              ("Eckbank, Westwand", 0.0, 0.5, 0.5, 2.3, "alt"),
              ("Eckbank, Nordwand", 0.0, 0.0, 1.15, 0.5, "alt"),
              ("Tisch der Großmutter", 0.6, 0.6, 0.8, 1.8, "alt"),
              ("Stuhl", 1.5, 0.85, 0.45, 0.45, "alt"),
              ("Stuhl", 1.5, 1.75, 0.45, 0.45, "alt"),
              ("Zeile mit Keramikspüle und Spülmaschine", 1.3, 3.6, 2.3, 0.6, "alt"),
              ("Kühlschrank in Retro-Form", 2.95, 2.55, 0.65, 0.65, "modern"),
              ("Holzkorb neben dem Ofen", 3.15, 0.8, 0.45, 0.5, "holz")]),
    R(*E, "Hauswirtschaft", 0, 4.2, 1.6, 2.7, fenster=[("S", 0.5, 0.6)], tueren=[("N", 0.35, "Küche")],
      moebel=[("Warmwasserspeicher 300 l mit Heizstab", 0.85, 6.15, 0.7, 0.7, "modern"),
              ("Waschmaschine, darauf der Trockner", 0.05, 6.25, 0.6, 0.6, "modern"),
              ("Regal mit Eingemachtem und Putzzeug", 0.0, 5.15, 0.4, 1.0, "holz")]),
    R(*E, "WC", 1.6, 4.2, 2.0, 2.7, fenster=[("S", 0.7, 0.6)], tueren=[("O", 0.8, "Diele")],
      moebel=[("Hundedusche, bodengleich, mit Handbrause", 1.6, 6.0, 1.2, 0.9, "nass"),
              ("WC", 2.0, 4.2, 0.4, 0.6, "nass"),
              ("Waschbecken", 2.8, 4.2, 0.6, 0.45, "nass"),
              ("Hakenleiste mit Hundehandtüchern", 1.6, 5.0, 0.08, 0.8, "holz")]),
    R(*E, "Diele", 3.6, 0, 2.2, 6.9, abzug=3.2,
      tueren=[("S", 0.65, "außen"), ("N", 0.2, "außen"), ("W", 1.5, "Küche"), ("W", 5.0, "WC"), ("O", 5.6, "Stube")],
      moebel=[("Treppe, steil, Geländer aus Rundholz", 4.85, 2.0, 0.95, 3.4, "alt"),
              ("Wandgarderobe aus Eiche mit schwarzen Haken und Hutablage", 3.6, 5.95, 0.3, 0.9, "holz"),
              ("Schuhbank mit Stiefeln darunter", 3.6, 2.6, 0.35, 1.2, "holz"),
              ("Nukas Platz: Napf, Leinen am Haken, Handtuch", 4.7, 0.05, 0.8, 0.6, "stoff"),
              ("Fallrohr vom Bad, mit Holz verkleidet", 5.55, 0.0, 0.25, 0.25, "holz")]),
    R(*E, "Stube", 5.8, 0, 3.6, 6.9, fenster=[("S", 0.4, 1.1), ("S", 2.1, 1.1), ("O", 1.2, 0.8), ("O", 4.9, 0.8), ("N", 1.3, 1.0)],
      tueren=[("W", 5.6, "Diele")],
      moebel=[("Offener Kamin aus Feldstein, darüber Fernseher und Center", 8.8, 2.75, 0.6, 1.4, "neben"),
              ("Standlautsprecher Teufel UL 40, links", 8.95, 2.15, 0.3, 0.45, "modern"),
              ("Standlautsprecher Teufel UL 40, rechts", 8.95, 4.25, 0.3, 0.45, "modern"),
              ("AV-Regal mit Denon-Receiver und PS5", 8.95, 0.05, 0.45, 1.05, "holz"),
              ("Subwoofer Teufel T 10", 8.45, 0.05, 0.4, 0.4, "modern"),
              ("Clubsessel, Leder Cognac", 6.2, 2.3, 0.9, 0.9, "stoff"),
              ("Beistelltisch", 6.4, 3.25, 0.5, 0.4, "holz"),
              ("Lesesessel, Leder Cognac", 6.2, 3.7, 0.9, 0.9, "stoff"),
              ("Rücklautsprecher Teufel UL 20 an der Wand, links", 5.8, 1.9, 0.25, 0.25, "modern"),
              ("Rücklautsprecher Teufel UL 20 an der Wand, rechts", 5.8, 4.75, 0.25, 0.25, "modern"),
              ("Regal mit Vinyl und Plattenspieler", 5.85, 0.05, 1.15, 0.4, "holz"),
              ("Platz für den Christbaum vor dem Fenster zur Straße", 8.3, 5.85, 1.05, 1.0, "gruen")]),
    # ---- Dachgeschoss ----
    R(*D, "Schlafzimmer", 0, 0, 3.6, 4.2, fenster=[("N", 0.8, 2.0), ("W", 1.6, 0.8)], tueren=[("O", 1.6, "Flur")],
      moebel=[("Rauchrohr des Holzofens aus der Küche", 3.0, 0.2, 0.25, 0.25, "alt"),
              ("Boxspringbett 1,8 m, schwarz, Kopfteil an der Südwand", 0.75, 2.2, 1.8, 2.0, "stoff"),
              ("Nachttisch West", 0.3, 3.75, 0.45, 0.45, "holz"),
              ("Nachttisch Ost", 2.55, 3.75, 0.45, 0.45, "holz"),
              ("Kleiderschrank mit Schiebetüren an der Wand zum Flur", 3.0, 2.6, 0.6, 1.6, "holz"),
              ("Lesesessel in der Gaube", 1.0, 0.1, 0.8, 0.8, "stoff"),
              ("Stehlampe", 1.9, 0.15, 0.3, 0.3, "modern")]),
    R(*D, "Kammer", 0, 4.2, 3.6, 2.7, neben=True, wf=0, fenster=[("W", 0.9, 0.6)], tueren=[("O", 0.4, "Flur")],
      moebel=[("Schwerlastregal mit Weihnachtskisten und Campingsachen", 0.3, 4.2, 2.3, 0.5, "holz"),
              ("Ethels Truhen unter der Schräge", 0.4, 6.2, 2.6, 0.6, "alt")]),
    R(*D, "Flur", 3.6, 0, 2.2, 6.9, abzug=2.9,
      tueren=[("W", 1.6, "Schlafzimmer"), ("W", 4.6, "Kammer"), ("O", 1.05, "Bad"), ("O", 5.0, "Arbeitszimmer")],
      moebel=[("Treppenloch über dem oberen Lauf, Geländer aus Rundholz", 4.85, 2.0, 0.95, 3.0, "neben"),
              ("Nukas Decke neben der Schlafzimmertür", 3.65, 2.6, 0.8, 0.7, "stoff"),
              ("Niedriges Bücherregal", 3.6, 3.45, 0.3, 1.05, "holz")]),
    R(*D, "Bad", 5.8, 0, 3.6, 3.45, fenster=[("O", 1.3, 0.8)], tueren=[("W", 1.05, "Flur")],
      moebel=[("Begehbare Dusche mit Regenbrause", 8.2, 2.15, 1.2, 1.3, "nass"),
              ("Waschtisch aus Holz mit Spiegel", 7.1, 2.95, 0.9, 0.5, "holz"),
              ("Infrarotkabine für eine Person", 5.9, 2.5, 0.9, 0.9, "holz"),
              ("WC unter der Schräge", 7.5, 0.3, 0.4, 0.6, "nass"),
              ("Handtuchheizkörper, elektrisch", 9.3, 0.9, 0.1, 0.4, "modern")]),
    R(*D, "Arbeitszimmer", 5.8, 3.45, 3.6, 3.45, fenster=[("S", 0.8, 2.0), ("O", 0.2, 0.8)], tueren=[("W", 1.55, "Flur")],
      moebel=[("L-Schreibtisch, Teil in der Gaube: Laptop mit zwei Bildschirmen", 6.6, 6.1, 2.8, 0.8, "holz"),
              ("L-Schreibtisch, Teil an der Ostwand: Curved Monitor 49 Zoll, PC darunter", 8.6, 4.5, 0.8, 1.6, "holz"),
              ("Schreibtischstuhl", 7.9, 5.4, 0.6, 0.6, "stoff"),
              ("Wandhalter mit Gitarre und Bass, Nordwand", 6.0, 3.45, 1.1, 0.1, "holz"),
              ("Übungsverstärker", 6.1, 3.6, 0.45, 0.3, "modern"),
              ("Hocker", 6.7, 3.65, 0.4, 0.4, "holz")]),
]

def _faktor(y):
    if y < 0 or y > IH: return 0.0
    if y < KNIE or y > IH - KNIE: return 0.5
    return 1.0

# ---------------------------------------------------------------------------------------------
def flaeche(r): return r["b"] * r["h"]
def wohnflaeche(r):
    """Erdgeschoss voll; Dachgeschoss in Streifen von 1 cm nach lichter Höhe, in den Gauben voll; Treppe abgezogen."""
    if r["wf"] == 0: return 0.0
    if r["geschoss"] != "Dachgeschoss": return flaeche(r) - r["abzug"]
    s, n = 0.0, 100
    for i in range(int(round(r["h"] * n))):
        y = r["y"] + (i + 0.5) / n
        f = _faktor(y)
        voll = 0.0
        seite = "N" if y < KNIE else ("S" if y > IH - KNIE else None)
        if seite:
            g = GAUBEN[seite]; voll = max(0.0, min(g[1], r["x"] + r["b"]) - max(g[0], r["x"]))
        s += ((r["b"] - voll) * f + voll) / n
    return s - r["abzug"]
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
        if r["geschoss"] == "Dachgeschoss" and wand in "NS" and l > 1.5: q = (x + von, y + h if wand == "S" else y - 0.4 - W, l, 0.4 + W)  # Gaube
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
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1.5 -4.5 22.5 19.5" width="1800" height="1560">',
         f'<rect x="-1.5" y="-4.5" width="22.5" height="19.5" fill="{P["papier"]}"/>']
    for haus, d in HAEUSER.items():
        W = d["wand"]
        for gs, (ox, oy) in d["geschosse"].items():
            o.append(f'<g transform="translate({ox},{oy})"><!-- {haus} · {gs} -->')
            o.append(f'<rect x="{-W}" y="{-W}" width="{d["ib"] + 2 * W}" height="{d["ih"] + 2 * W}" fill="{P["stein"]}"/><!-- Außenwand Holz {W} m -->')
            for r in RAEUME:
                if r["haus"] == haus and r["geschoss"] == gs: o += raum_svg(r, moebliert)
            o.append(svg_text(d["ib"] / 2, -3.6, gs, 0.6, fett=True))
            if gs == "Erdgeschoss":
                o.append(f'<rect x="{-W}" y="{d["ih"] + W}" width="{d["ib"] + 2 * W}" height="2.5" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Veranda über die ganze Front, 10 x 2,5 m -->')
                o.append(svg_text(d["ib"] / 2, d["ih"] + W + 1.5, "Veranda", 0.42, P["schrift2"], kursiv=True))
            o.append('</g>')
    leg = [(P["stein"], "Wand aus Rundstämmen"), (P["glas"], "Fenster, im Dach Gauben"), (P["weg"], "Veranda"), (P["neben"], "Kammer, Treppenloch")]
    if moebliert:
        leg += [(P["alt"], "altes Möbel, Eiche"), (P["holz"], "Holz, schlicht"), (P["modern"], "Technik"), (P["stoff"], "Polster, Textil"), (P["nass"], "Sanitär")]
    o.append(svg_text(0, 11.2, "Legende", 0.45, fett=True, anker="start"))
    for k, (f, s) in enumerate(leg):
        o.append(f'<rect x="{(k % 3) * 6.2}" y="{11.7 + (k // 3) * 0.75}" width="0.7" height="0.5" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(svg_text((k % 3) * 6.2 + 1.0, 12.1 + (k // 3) * 0.75, s, 0.36, anker="start"))
    o.append(f'<rect x="15" y="10.9" width="5" height="0.15" fill="{P["kontur"]}"/><!-- Maßstab 5 m -->')
    o.append(svg_text(17.5, 10.7, "5 m", 0.36))
    o.append(f'<path d="M20.0 -4.2 l-0.4 1.0 l0.8 0 z" fill="{P["kontur"]}"/>')
    o.append(svg_text(20.0, -2.7, "N", 0.4))
    o.append(svg_text(10.0, 14.6, f'{TITEL} · {"möbliert" if moebliert else "unmöbliert"}', 0.7, fett=True))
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
        print(f"Wohnfläche gesamt: {summe:.1f} m²")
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
        for moebliert, datei in ((False, "Blandovikastrasse_3_Grundrisse.svg"), (True, "Blandovikastrasse_3_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(moebliert)); print(os.path.join(HIER, datei))
