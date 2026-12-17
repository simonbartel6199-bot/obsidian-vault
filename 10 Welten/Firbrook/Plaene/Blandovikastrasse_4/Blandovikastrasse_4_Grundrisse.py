#!/usr/bin/env python3
"""Grundrisse des Holzcottages Blandovikastraße 4 in Glenhaven (Justine Charbonneau), unmöbliert und möbliert. (Entwurf)
Eingerichtet wird Raum für Raum gemeinsam mit Simon; Räume ohne bestätigte Einrichtung stehen leer (nur Treppe).

1 Einheit = 1 m, Norden oben (Straße und Veranda im Norden, Garten im Süden). Außen 9 x 7,5 m, Holzwände 0,25 m,
licht 8,5 x 7,0 m; Veranda 9 x 2,5 m vor der Nordseite (zusammen 9 x 10 m wie im Gebäudeführer). Erdgeschoss 2,8 m hoch.
Dachgeschoss: Kniestock 0,9 m, 45°; lichte Höhe 1 m bei 0,1 m, 2 m bei 1,1 m hinter dem Kniestock (Nord- und Südseite).
Wohnfläche: unter 1 m nicht, 1–2 m zur Hälfte, ab 2 m voll; Gauben (2,0 m breit) zählen voll; Treppe und Treppenloch nicht.

Aufruf:
  python3 Blandovikastrasse_4_Grundrisse.py            ganzes Blatt, unmöbliert und möbliert (SVG neben dem Skript)
  python3 Blandovikastrasse_4_Grundrisse.py --liste    alle Räume mit Fläche und Wohnfläche
  python3 Blandovikastrasse_4_Grundrisse.py --raum "Küche"
  python3 Blandovikastrasse_4_Grundrisse.py --pruefen

Möbel, deren Name mit „Decke:“ beginnt, hängen an der Decke und werden bei Überschneidungen nicht geprüft.
Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Nur Python 3."""
import os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
TITEL = "Blandovikastraße 4 · Grundrisse"
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", stein="#b98d5f",
         raum="#fbf9f4", neben="#e4ded0", weg="#cbbfa2", rot="#d98aa0", glas="#9fc3d9",
         holz="#c9a77c", alt="#a8845a", modern="#9aa3a8", stoff="#b9a7a0", nass="#cfe0e6", gruen="#8fa87a")

HAEUSER = {"Haus": dict(ib=8.5, ih=7.0, wand=0.25, geschosse={"Erdgeschoss": (0, 0), "Dachgeschoss": (10.5, 0)})}
IH = 7.0
GAUBEN = {"N": (3.0, 5.0), "S": (3.0, 5.0)}   # x-Bereiche der Gauben im Dachgeschoss, über den Enden des Flurs

def R(haus, geschoss, name, x, y, b, h, neben=False, fenster=(), tueren=(), moebel=(), wf=1.0, abzug=0.0):
    return dict(haus=haus, geschoss=geschoss, name=name, x=x, y=y, b=b, h=h, neben=neben, wf=wf, abzug=abzug,
                fenster=list(fenster), tueren=list(tueren), moebel=list(moebel))

E, D = ("Haus", "Erdgeschoss"), ("Haus", "Dachgeschoss")
RAEUME = [
    # ---- Erdgeschoss ----
    R(*E, "Wohnzimmer", 0, 0, 5.0, 7.0, abzug=4.4,
      fenster=[("N", 0.8, 1.2), ("N", 2.6, 1.0), ("W", 0.8, 0.9), ("W", 5.3, 0.9), ("S", 1.2, 1.2)],
      tueren=[("O", 0.6, "Diele")],
      moebel=[("Treppe ins Dachgeschoss, Holz, offen, steigt nach Norden", 4.0, 1.6, 1.0, 4.4, "alt"),
              ("Kamin aus Feldstein mit Holzsims", 0.0, 2.9, 0.6, 1.2, "neben"),
              ("Samtsofa in Rosa, zum Kamin gedreht", 2.4, 2.3, 0.95, 2.4, "stoff"),
              ("Couchtisch, weiß, verspielte Beine", 1.4, 3.0, 0.6, 1.0, "holz"),
              ("Ohrensessel in Salbei mit Fußhocker", 0.6, 4.4, 0.8, 0.8, "stoff"),
              ("Fußhocker", 1.5, 4.7, 0.5, 0.5, "stoff"),
              ("Platz für den Christbaum neben dem Kamin", 0.1, 5.6, 1.1, 1.2, "gruen"),
              ("Fensterbank zum Lesen, gepolstert", 0.8, 0.0, 1.2, 0.5, "stoff"),
              ("Pouf und Bodenkissen", 1.2, 1.4, 0.5, 0.5, "stoff"),
              ("Vitrine mit Porzellan mit Goldrand", 0.0, 1.8, 0.45, 1.0, "alt"),
              ("Kommode mit Plattenspieler", 1.3, 6.55, 1.0, 0.45, "alt"),
              ("Bücherregal, nach Farben sortiert", 2.5, 6.65, 1.4, 0.35, "holz")]),
    R(*E, "Diele", 5.0, 0, 2.0, 2.2, tueren=[("N", 0.55, "außen"), ("W", 0.6, "Wohnzimmer"), ("O", 0.6, "Hauswirtschaft"), ("S", 0.55, "Küche")],
      moebel=[("Spiegel mit Goldrahmen, Westwand neben der Tür", 5.0, 0.0, 0.06, 0.55, "alt"),
              ("Hakenleiste für Jacken mit Schlüsselhaken, rechts neben der Haustür", 6.5, 0.0, 0.5, 0.08, "holz"),
              ("Katzenkorb für Crème Brûlée", 5.0, 1.65, 0.5, 0.5, "stoff"),
              ("Schuhbank mit Fach für Stiefel", 6.5, 1.5, 0.5, 0.7, "holz")]),
    R(*E, "Hauswirtschaft", 7.0, 0, 1.5, 2.2, fenster=[("N", 0.4, 0.7)], tueren=[("W", 0.6, "Diele")],
      moebel=[("Waschmaschine und Trockner übereinander", 7.9, 0.05, 0.6, 0.6, "modern"),
              ("Katzenklo von Crème Brûlée", 7.95, 1.6, 0.55, 0.55, "modern"),
              ("Regal mit Vorräten fürs Backen", 7.0, 1.8, 0.85, 0.4, "holz")]),
    R(*E, "Küche", 5.0, 2.2, 3.5, 4.8, fenster=[("O", 0.8, 1.2), ("O", 3.0, 1.0), ("S", 0.4, 1.0)],
      tueren=[("N", 0.55, "Diele"), ("S", 2.4, "außen")],
      moebel=[("Küchenzeile West, cremeweiß, Elektroherd, Marmorplatte", 5.0, 3.2, 0.6, 3.2, "holz"),
              ("Küchenzeile Süd mit Spüle unter dem Fenster", 5.0, 6.4, 2.3, 0.6, "holz"),
              ("Alter Holzofen mit Rauchrohr", 7.6, 2.2, 0.8, 0.6, "alt"),
              ("Runder Holztisch, 1,2 m", 7.0, 4.0, 1.2, 1.2, "holz"),
              ("Stuhl Nord", 7.375, 3.55, 0.45, 0.45, "holz"),
              ("Stuhl Süd", 7.375, 5.2, 0.45, 0.45, "holz"),
              ("Stuhl West", 6.55, 4.375, 0.45, 0.45, "holz"),
              ("Stuhl Ost", 8.2, 4.375, 0.3, 0.45, "holz")]),
    # ---- Dachgeschoss ----
    R(*D, "Ankleide", 0, 0, 3.0, 2.2, fenster=[("W", 0.8, 0.6)], tueren=[("S", 1.0, "Schlafzimmer")],
      moebel=[("Bemalter Bauernschrank, Ostwand", 2.4, 1.1, 0.6, 1.1, "alt"),
              ("Bemalter Bauernschrank, Westwand", 0.0, 1.45, 0.6, 0.75, "alt"),
              ("Bemalte Truhe unter der Schräge", 0.7, 0.3, 1.5, 0.5, "alt")]),
    R(*D, "Schlafzimmer", 0, 2.2, 3.0, 4.8, fenster=[("W", 1.6, 0.9), ("S", 0.8, 0.8)], tueren=[("N", 1.0, "Ankleide"), ("O", 0.9, "Flur")],
      moebel=[("Bett 1,6 m mit Tüllhimmel, Kopfende am Westgiebel", 0.0, 4.4, 2.0, 1.6, "stoff"),
              ("Nachttisch Nord", 0.0, 3.9, 0.45, 0.45, "alt"),
              ("Nachttisch Süd", 0.0, 6.05, 0.45, 0.45, "alt"),
              ("Frisierkommode", 2.55, 4.3, 0.45, 1.2, "alt"),
              ("Decke: Mobile aus getrockneten Hortensien über dem Bett", 0.6, 4.9, 0.8, 0.6, "gruen")]),
    R(*D, "Flur", 3.0, 0, 2.0, 7.0, abzug=3.0, fenster=[("N", 0.0, 2.0), ("S", 0.0, 2.0)],
      tueren=[("W", 3.1, "Schlafzimmer"), ("O", 1.1, "Gästezimmer"), ("O", 4.8, "Bad")],
      moebel=[("Treppenloch über dem oberen Lauf", 4.0, 1.6, 1.0, 3.0, "neben")]),
    R(*D, "Gästezimmer", 5.0, 0, 3.5, 3.5, fenster=[("O", 1.4, 0.8)], tueren=[("W", 1.1, "Flur")],
      moebel=[("Schreibtisch am Fenster mit Ringlicht", 7.8, 1.1, 0.7, 1.4, "holz"),
              ("Nähtisch mit Nähmaschine", 6.0, 3.0, 1.2, 0.5, "holz"),
              ("Schlafsofa unter der Schräge", 5.9, 0.1, 1.9, 0.9, "stoff"),
              ("Regal mit Ordnern, Stoffen und Requisiten", 5.0, 2.1, 0.4, 1.4, "holz")]),
    R(*D, "Bad", 5.0, 3.5, 3.5, 3.5, fenster=[("O", 1.2, 0.8)], tueren=[("W", 1.3, "Flur")],
      moebel=[("Wanne auf Löwenfüßen unter der Schräge", 6.3, 5.95, 1.7, 0.8, "nass"),
              ("Waschtisch, rosa, mit Messing", 6.0, 3.5, 1.0, 0.5, "nass"),
              ("WC", 7.9, 3.9, 0.6, 0.4, "nass")]),
]

def _faktor(y):
    if y < 0.1 or y > IH - 0.1: return 0.0
    if y < 1.1 or y > IH - 1.1: return 0.5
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
        seite = "N" if y < 1.1 else ("S" if y > IH - 1.1 else None)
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
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1.5 -4.5 21 17" width="1680" height="1360">',
         f'<rect x="-1.5" y="-4.5" width="21" height="17" fill="{P["papier"]}"/>']
    for haus, d in HAEUSER.items():
        W = d["wand"]
        for gs, (ox, oy) in d["geschosse"].items():
            o.append(f'<g transform="translate({ox},{oy})"><!-- {haus} · {gs} -->')
            o.append(f'<rect x="{-W}" y="{-W}" width="{d["ib"] + 2 * W}" height="{d["ih"] + 2 * W}" fill="{P["stein"]}"/><!-- Außenwand Holz {W} m -->')
            for r in RAEUME:
                if r["haus"] == haus and r["geschoss"] == gs: o += raum_svg(r, moebliert)
            o.append(svg_text(d["ib"] / 2, -3.6, gs, 0.6, fett=True))
            if gs == "Erdgeschoss":
                o.append(f'<rect x="{-W}" y="{-W - 2.5}" width="{d["ib"] + 2 * W}" height="2.5" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Veranda über die ganze Front, 9 x 2,5 m -->')
                o.append(svg_text(d["ib"] / 2, -1.2, "Veranda", 0.42, P["schrift2"], kursiv=True))
            o.append('</g>')
    leg = [(P["stein"], "Holzwand, Naturholz"), (P["glas"], "Fenster, im Dach Gauben"), (P["weg"], "Veranda"), (P["neben"], "Abstellraum, Treppenloch")]
    if moebliert:
        leg += [(P["alt"], "altes Möbel, Eiche"), (P["holz"], "Holz, schlicht"), (P["modern"], "Technik"), (P["stoff"], "Polster, Textil"), (P["nass"], "Sanitär")]
    o.append(svg_text(0, 8.7, "Legende", 0.45, fett=True, anker="start"))
    for k, (f, s) in enumerate(leg):
        o.append(f'<rect x="{(k % 3) * 6.2}" y="{9.2 + (k // 3) * 0.75}" width="0.7" height="0.5" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(svg_text((k % 3) * 6.2 + 1.0, 9.6 + (k // 3) * 0.75, s, 0.36, anker="start"))
    o.append(f'<rect x="13.5" y="8.4" width="5" height="0.15" fill="{P["kontur"]}"/><!-- Maßstab 5 m -->')
    o.append(svg_text(16.0, 8.2, "5 m", 0.36))
    o.append(f'<path d="M18.6 -4.2 l-0.4 1.0 l0.8 0 z" fill="{P["kontur"]}"/>')
    o.append(svg_text(18.6, -2.7, "N", 0.4))
    o.append(svg_text(9.5, 12.0, f'{TITEL} · {"möbliert" if moebliert else "unmöbliert"}', 0.7, fett=True))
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
        for moebliert, datei in ((False, "Blandovikastrasse_4_Grundrisse.svg"), (True, "Blandovikastrasse_4_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(moebliert)); print(os.path.join(HIER, datei))
