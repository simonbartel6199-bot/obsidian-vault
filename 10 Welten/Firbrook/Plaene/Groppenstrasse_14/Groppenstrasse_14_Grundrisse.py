#!/usr/bin/env python3
"""Grundrisse des Hauses Groppenstraße 14 in der Bunten Reihe, Fischerwiek (Maëlle Thibodeau), unmöbliert und möbliert.
Eingerichtet wird Raum für Raum gemeinsam mit Simon; Räume ohne bestätigte Einrichtung stehen leer (nur Treppe).

1 Einheit = 1 m, Norden oben (Garten und Glasveranda im Norden, Straße im Süden). Außen 14 x 8 m, Wände 0,4 m,
licht 13,2 x 7,2 m; Glasveranda 5 x 3 m vor der Nordseite der Stube. Erdgeschoss 2,8 m hoch.
Dachgeschoss: Kniestock 0,8 m, 45°; lichte Höhe rund 1 m an der Wand, 2 m bei 1,0 m davor (Nord- und Südseite).
Wohnfläche: unter 1 m nicht, 1–2 m zur Hälfte, ab 2 m voll; das Zwerchhaus (4 m breit) zählt voll; Treppe und Treppenloch nicht.
Die steile alte Treppe steigt am Ostgiebel in der Diele nach Norden.

Aufruf:
  python3 Groppenstrasse_14_Grundrisse.py            ganzes Blatt, unmöbliert und möbliert (SVG neben dem Skript)
  python3 Groppenstrasse_14_Grundrisse.py --liste    alle Räume mit Fläche und Wohnfläche
  python3 Groppenstrasse_14_Grundrisse.py --raum "Küche"
  python3 Groppenstrasse_14_Grundrisse.py --pruefen

Möbel, deren Name mit „Decke:“ beginnt, hängen an der Decke und werden bei Überschneidungen nicht geprüft.
Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Nur Python 3."""
import os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
TITEL = "Groppenstraße 14 · Grundrisse"
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", stein="#e8b4b8",
         raum="#fbf9f4", neben="#e4ded0", weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9",
         holz="#c9a77c", alt="#a8845a", modern="#9aa3a8", stoff="#b9a7a0", nass="#cfe0e6", gruen="#8fa87a",
         schwarz="#2a2a2a", gold="#c8a24a", creme="#efe6d2")

HAEUSER = {"Haus": dict(ib=13.2, ih=7.2, wand=0.4, geschosse={"Erdgeschoss": (0, 0), "Dachgeschoss": (14.6, 0)})}
IH = 7.2
KNIE = 1.0                                     # Abstand von der Wand, ab dem die lichte Höhe 2 m erreicht
GAUBEN = {"N": (5.2, 9.2), "S": (0.0, 0.0)}   # Zwerchhaus zum Garten über dem Schlafzimmer

def R(haus, geschoss, name, x, y, b, h, neben=False, fenster=(), tueren=(), moebel=(), wf=1.0, abzug=0.0):
    return dict(haus=haus, geschoss=geschoss, name=name, x=x, y=y, b=b, h=h, neben=neben, wf=wf, abzug=abzug,
                fenster=list(fenster), tueren=list(tueren), moebel=list(moebel))

E, D = ("Haus", "Erdgeschoss"), ("Haus", "Dachgeschoss")
RAEUME = [
    # ---- Erdgeschoss ----
    R(*E, "Küche", 0, 0, 4.0, 4.0, fenster=[("N", 1.4, 1.2), ("W", 1.4, 1.0)], tueren=[("S", 1.5, "Esszimmer")],
      moebel=[("Spülenschrank unter dem Gartenfenster, Wasserkocher", 1.35, 0.0, 1.3, 0.6, "creme"),
              ("Eckschrank, darauf die Küchenmaschine", 2.65, 0.0, 1.35, 0.6, "creme"),
              ("Smeg-Standherd Victoria, Creme, 90 cm", 3.4, 0.6, 0.6, 0.9, "creme"),
              ("Kommode mit Siebträger, darüber Hängeschrank", 3.4, 1.5, 0.6, 1.0, "creme"),
              ("Smeg FAB28 Creme", 3.27, 2.6, 0.73, 0.6, "creme"),
              ("Unterschrank links der Spüle", 0.0, 0.0, 1.35, 0.6, "creme"),
              ("Alter Buffetschrank, weiß lackiert, Glastüren", 0.0, 2.55, 0.5, 1.2, "creme")]),
    R(*E, "Stube", 4.0, 0, 6.4, 4.0, fenster=[("N", 0.9, 1.2), ("N", 4.3, 1.2)],
      tueren=[("N", 2.75, "außen"), ("S", 0.4, "Esszimmer"), ("S", 3.5, "Diele")],
      moebel=[("Schwedenofen, schwarzes Gusseisen, rund", 4.05, 1.4, 0.6, 0.6, "schwarz"),
              ("Lesesessel am Ofen", 4.9, 0.95, 0.8, 0.8, "stoff"),
              ("Fußhocker", 5.0, 1.95, 0.5, 0.4, "stoff"),
              ("Bücherregal: Modebände, Rennsport-Biografien", 4.0, 2.4, 0.35, 1.5, "holz"),
              ("Samtsofa Hellblau, Messingfüße", 7.7, 1.0, 0.9, 2.0, "stoff"),
              ("Couchtisch", 8.85, 1.5, 0.6, 1.0, "holz"),
              ("Fernseher an der Wand, Lowboard darunter", 10.0, 1.2, 0.4, 1.6, "modern")]),
    R(*E, "Hauswirtschaft", 10.4, 0, 2.8, 4.0, fenster=[("N", 1.0, 0.8), ("O", 1.6, 0.8)], tueren=[("S", 0.3, "Diele")],
      moebel=[("Wärmepumpe Inneneinheit mit Warmwasserspeicher", 12.6, 0.0, 0.6, 0.7, "modern"),
              ("Waschmaschine, darauf der Trockner", 12.55, 2.6, 0.65, 0.65, "modern"),
              ("Kleiderstange mit Dampfglätter", 10.4, 0.3, 0.4, 1.5, "schwarz"),
              ("Regal mit Vorräten und Putzzeug", 10.4, 1.95, 0.4, 1.05, "holz")]),
    R(*E, "Esszimmer", 0, 4.0, 5.6, 3.2, fenster=[("S", 0.9, 1.1), ("S", 3.2, 1.1), ("W", 1.1, 1.0)],
      tueren=[("N", 1.5, "Küche"), ("N", 4.4, "Stube"), ("O", 1.2, "Diele")],
      moebel=[("Ovaler Bistrotisch, schwarzer Gussfuß, Marmorplatte", 2.4, 5.1, 1.8, 1.0, "schwarz"),
              ("Samtstuhl Schokobraun", 2.65, 4.6, 0.5, 0.5, "stoff"),
              ("Samtstuhl Schokobraun", 3.45, 4.6, 0.5, 0.5, "stoff"),
              ("Samtstuhl Schokobraun", 2.65, 6.1, 0.5, 0.5, "stoff"),
              ("Samtstuhl Schokobraun", 3.45, 6.1, 0.5, 0.5, "stoff"),
              ("Samtstuhl Schokobraun", 1.9, 5.35, 0.5, 0.5, "stoff"),
              ("Samtstuhl Schokobraun", 4.2, 5.35, 0.5, 0.5, "stoff"),
              ("Vitrine schwarz mit Glastüren", 0.0, 4.0, 1.4, 0.45, "schwarz"),
              ("Sideboard Nussbaum, Plattenspieler, Pokal", 0.0, 4.6, 0.45, 1.8, "holz"),
              ("Decke: kleiner Kronleuchter, Messing und Glas", 3.05, 5.35, 0.5, 0.5, "gold")]),
    R(*E, "Diele", 5.6, 4.0, 7.6, 3.2, abzug=1.8, fenster=[("S", 3.0, 1.1), ("S", 5.2, 1.1)],
      tueren=[("S", 0.55, "außen"), ("N", 1.9, "Stube"), ("N", 5.1, "Hauswirtschaft"), ("W", 1.2, "Esszimmer")],
      moebel=[("Treppe, steil, alt, Holz, steigt nach Norden", 12.4, 5.0, 0.8, 2.2, "alt"),
              ("Einbauschrank cremeweiß, Tür mit Spiegel", 5.6, 4.0, 1.8, 0.6, "creme"),
              ("Konsole mit Marmorplatte, Schlüsselschale", 9.0, 4.0, 1.2, 0.35, "creme"),
              ("Bodenlanger Spiegel im Goldrahmen, zwischen den Fenstern", 9.85, 7.1, 0.8, 0.1, "gold"),
              ("Fallrohr vom Bad, verkleidet, cremeweiß", 7.1, 6.95, 0.25, 0.25, "creme"),
              ("Lederbank, darunter die Stiefel", 5.6, 6.2, 0.4, 1.0, "stoff"),
              ("Hutschachteln, gestreift Creme und Schwarz", 5.6, 4.65, 0.45, 0.45, "creme"),
              ("Rundenzeiten, gerahmt, die Treppe hinauf", 13.1, 4.1, 0.1, 0.8, "schwarz"),
              ("Decke: Pendelleuchte über der Diele", 8.6, 5.3, 0.5, 0.5, "gold")]),
    # ---- Dachgeschoss ----
    R(*D, "Ankleidezimmer", 0, 0, 4.0, 7.2, fenster=[("W", 2.9, 1.2)], tueren=[("O", 4.05, "Flur")],
      moebel=[("Taschenregal, offen, unter der Nordschräge", 0.3, 0.3, 3.4, 0.4, "schwarz"),
              ("Stange Nord, schwarzes Stahlrohr: Laden und Abend", 0.3, 1.0, 3.4, 0.6, "schwarz"),
              ("Stange Süd, schwarzes Stahlrohr: Rennwochenende und Sport", 0.3, 5.6, 3.4, 0.6, "schwarz"),
              ("Stiefel in einer Reihe unter der Südschräge", 0.3, 6.3, 3.4, 0.4, "stoff"),
              ("Brett mit dem Schmuck am Fenster", 0.0, 2.9, 0.25, 1.2, "gold"),
              ("Dreiteiliger Spiegel, bodenlang", 3.75, 1.8, 0.25, 1.4, "gold"),
              ("Samtpouf Schokobraun", 1.7, 3.0, 0.6, 0.6, "stoff"),
              ("Ringlicht auf Stativ", 2.7, 2.0, 0.4, 0.4, "modern"),
              ("Decke: kleiner Kristallkronleuchter", 1.75, 3.35, 0.5, 0.5, "gold")]),
    R(*D, "Schlafzimmer", 4.0, 0, 6.4, 4.0, fenster=[("N", 1.6, 1.0), ("N", 3.8, 1.0)], tueren=[("S", 1.0, "Flur")],
      moebel=[("Pariser Messingbett 1,6 m, Kopfteil an der Südwand", 6.45, 1.9, 1.6, 2.1, "gold"),
              ("Nachttisch West, Marmor und Messing, Lampe", 5.95, 3.5, 0.45, 0.45, "creme"),
              ("Nachttisch Ost, Marmor und Messing, Lampe", 8.1, 3.5, 0.45, 0.45, "creme"),
              ("Sessel im Zwerchhaus zwischen den Fenstern", 6.7, 0.1, 0.8, 0.8, "stoff"),
              ("Schminktisch mit Lichterspiegel", 9.85, 1.2, 0.55, 1.0, "creme"),
              ("Samthocker", 9.3, 1.5, 0.45, 0.45, "stoff"),
              ("Kommode, darauf die getrockneten Rosen", 4.0, 1.2, 0.5, 1.2, "creme")]),
    R(*D, "Atelier", 10.4, 0, 2.8, 4.0, fenster=[("O", 1.6, 0.8)], tueren=[("S", 0.5, "Flur")],
      moebel=[("Zeichentisch, alter Architektentisch, am Ostfenster", 12.4, 1.4, 0.8, 1.2, "holz"),
              ("Hocker", 11.9, 1.8, 0.4, 0.4, "holz"),
              ("Nähmaschine auf schmalem Tisch", 10.4, 1.2, 0.5, 1.2, "holz"),
              ("Stoffregal unter der Nordschräge, nach Farben", 10.5, 0.1, 2.5, 0.4, "creme")]),
    R(*D, "Flur", 4.0, 4.0, 9.2, 1.0, tueren=[("W", 0.05, "Ankleidezimmer")]),
    R(*D, "Abstellraum", 4.0, 5.0, 2.4, 2.2, neben=True, wf=0, tueren=[("N", 0.7, "Flur")]),
    R(*D, "Bad", 6.4, 5.0, 6.0, 2.2, fenster=[("S", 2.5, 1.0)], tueren=[("N", 0.4, "Flur")],
      moebel=[("Freistehende Wanne unter dem Dachfenster", 8.55, 6.1, 1.7, 0.75, "nass"),
              ("Dusche, Glas, goldene Armaturen", 11.3, 5.0, 1.1, 1.0, "nass"),
              ("Waschtisch Marmor, Spiegel in Gold", 8.0, 5.0, 1.2, 0.5, "nass"),
              ("WC unter der Schräge", 6.45, 6.4, 0.4, 0.6, "nass"),
              ("Handtuchheizkörper", 10.6, 5.0, 0.5, 0.1, "gold")]),
    R(*D, "Treppenloch", 12.4, 5.0, 0.8, 2.2, neben=True, wf=0),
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
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1.5 -5.6 31 17.6" width="2480" height="1408">',
         f'<rect x="-1.5" y="-5.6" width="31" height="17.6" fill="{P["papier"]}"/>']
    for haus, d in HAEUSER.items():
        W = d["wand"]
        for gs, (ox, oy) in d["geschosse"].items():
            o.append(f'<g transform="translate({ox},{oy})"><!-- {haus} · {gs} -->')
            o.append(f'<rect x="{-W}" y="{-W}" width="{d["ib"] + 2 * W}" height="{d["ih"] + 2 * W}" fill="{P["stein"]}"/><!-- Außenwand {W} m -->')
            for r in RAEUME:
                if r["haus"] == haus and r["geschoss"] == gs: o += raum_svg(r, moebliert)
            o.append(svg_text(d["ib"] / 2, -4.6, gs, 0.6, fett=True))
            if gs == "Erdgeschoss":
                o.append(f'<rect x="4.7" y="{-W - 3.0}" width="5.0" height="3.0" fill="{P["glas"]}" fill-opacity="0.45" stroke="{P["kontur"]}" stroke-width="0.06"/><!-- Glasveranda 5 x 3 m vor der Stube -->')
                o.append(svg_text(7.2, -W - 1.4, "Glasveranda", 0.42, P["schrift2"], kursiv=True))
            else:
                o.append(f'<rect x="5.2" y="{-W - 0.25}" width="4.0" height="0.25" fill="none" stroke="{P["kontur"]}" stroke-width="0.05" stroke-dasharray="0.15 0.1"/><!-- Zwerchhaus 4 m in der Flucht der Rückwand -->')
            o.append('</g>')
    leg = [(P["stein"], "Außenwand, verputzt, rosa"), (P["glas"], "Fenster, Glasveranda"), (P["weg"], "Haustür, Verandatür"), (P["neben"], "Abstellraum, Treppenloch")]
    if moebliert:
        leg += [(P["alt"], "altes Möbel, Treppe"), (P["holz"], "Holz, schlicht"), (P["modern"], "Technik"), (P["stoff"], "Polster, Textil"), (P["nass"], "Sanitär")]
    o.append(svg_text(0, 8.9, "Legende", 0.45, fett=True, anker="start"))
    for k, (f, s) in enumerate(leg):
        o.append(f'<rect x="{(k % 3) * 6.2}" y="{9.4 + (k // 3) * 0.75}" width="0.7" height="0.5" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(svg_text((k % 3) * 6.2 + 1.0, 9.8 + (k // 3) * 0.75, s, 0.36, anker="start"))
    o.append(f'<rect x="23" y="8.9" width="5" height="0.15" fill="{P["kontur"]}"/><!-- Maßstab 5 m -->')
    o.append(svg_text(25.5, 8.7, "5 m", 0.36))
    o.append(f'<path d="M28.5 -5.3 l-0.4 1.0 l0.8 0 z" fill="{P["kontur"]}"/>')
    o.append(svg_text(28.5, -3.8, "N", 0.4))
    o.append(svg_text(14.0, 11.6, f'{TITEL} · {"möbliert" if moebliert else "unmöbliert"}', 0.7, fett=True))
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
        for moebliert, datei in ((False, "Groppenstrasse_14_Grundrisse.svg"), (True, "Groppenstrasse_14_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(moebliert)); print(os.path.join(HIER, datei))
