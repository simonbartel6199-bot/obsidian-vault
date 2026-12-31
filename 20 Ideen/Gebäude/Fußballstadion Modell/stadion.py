#!/usr/bin/env python3
"""Fußballstadion zwischen Beaux-Arts-Häusern und Wasser.

Dieses Skript ist die Quelle des Stadions. Es braucht nur Python 3, keine Pakete.
    python3 stadion.py            baut Fussballstadion.glb, die fünf Pläne und Fussballstadion_3D.html
    python3 stadion.py --pruefen  rechnet Plätze, Sichtlinien, Treppen, Blick aus den Türmen und Blick von der Straße nach
Die Räume, Türme innen und Toiletten stehen in innenleben.py.

Einheit Meter. x = längs zum Spielfeld, y = Höhe, z = zur Straße hin; das Wasser liegt bei negativem z.
y = 0 ist der Rasen, die Straße liegt auf STRASSE. Geändert wird nur der Block MASSE.
"""
import base64, json, math, random, struct, sys
from pathlib import Path

import innenleben

HIER = Path(__file__).resolve().parent

# ---------------------------------------------------------------- MASSE
FELD = (105.0, 68.0)
STRASSE = 1.5                 # so tief liegt der Rasen unter der Straße; tiefer nicht, weil daneben Wasser ist
WASSER = -1.0                 # Wasserspiegel, 2,5 m unter der Uferkante
RAND = (7.5, 8.5)             # Seitenlinie und Torlinie bis zur ersten Reihe
REIHE = 0.80                  # Tiefe einer Reihe
SITZ = 0.50
UNTEN = (20, 0.90)            # Unterrang: Reihen, Höhe der ersten Reihe über dem Rasen
OBEN = (20, 10.6, 12.8, 0.57) # Oberrang: Reihen, Höhe der ersten Reihe, Vorderkante hinter der ersten Reihe, Stufe (mehr als 3 × 19 cm sind auf der Treppe nicht erlaubt)
WESTKURVE = (36, 0.90, 0.57, 0.78, (12, 21))   # Stehkurve, ein Rang: Stufenpaare, erste Höhe, Stufe, Tiefe, Zugänge hinter Stufenpaar; steiler als 19 : 26 cm dürfen Treppen nicht sein
C_ZIEL = 0.09                 # Sichtlinie im Unterrang: so weit sieht man über den Vordermann hinweg
GAENGE = {"Straße": 7, "Wasser": 8, "Ost": 5, "West": 6}   # Treppen je Tribüne
GANG, GANG_STEH = 1.20, 2.40      # Breite der Treppen, im Stehplatzbereich doppelt
MUNDLOCH = (4, 5, 1.80)       # Zugang im Oberrang: hinter Reihe 5, fünf Reihen tief, Breite neben der Treppe
ROLLI = 0.95                  # Breite eines Rollstuhlplatzes
HINTEN = 29.8                 # Rückseite der Tribünen, Abstand von der ersten Reihe
HINTEN_WASSER = 36.4          # am Wasser tiefer, weil der Zwischenrang den Oberrang nach oben und hinten schiebt
OBEN_WASSER = (18, 16.1, 21.0, 0.57, (3,))     # Oberrang am Wasser: Reihen, erste Höhe, Vorderkante, Stufe, Zugang hinter Reihe
LOGEN = (22, 2, 14.4, 0.85, 0.60, 5.5)         # Zwischenrang: Zahl der Logen, Sitzreihen davor, Vorderkante, Tiefe und Breite eines Platzes, Tiefe der Räume
LOGEN_DECKE = 15.75
GAST_AB = 1.7                 # Osttribüne: ab hier bis zum Ende zur Straße hin Gästeblock, unten Stehplätze, oben Sitze
GAST_FLUR = -1.2              # auf den Umläufen beginnt der Gästebereich etwas früher, damit er zwei eigene Treppenanlagen hat
PRESSE = (10, 5, 0.65, 15.0)  # Pressetribüne im Oberrang zur Straße: erste Reihe, Zahl der Pultreihen (je zwei Reihen tief), Breite je Platz, bis zu dieser Treppe links und rechts der Mitte
TUNNEL = (2.6, 8, 1.2, 21.4)  # Spielertunnel: halbe Breite, so viele Reihen offen, Breite der Treppen daneben, Länge
ECKRANG = (36, 0.90, 0.57, 0.80, (12, 21), 4)  # runde Ecke neben der Westkurve: Reihen, erste Höhe, Stufe, Tiefe, Zugänge hinter Reihe, Treppen
BANDE = (4.15, 5.15, 1.0, 3.0)                 # Werbebande: Abstand zur Seitenlinie und zur Torlinie, Höhe, Rundung der Ecken
BANK = (6.2, 18, 5, 0.62, 3)  # Ersatzbank: Beginn neben der Mittellinie, Plätze, Zusatzplätze, Breite je Platz, so viele Reihen rückt sie in die Tribüne
TREPPEN = (4, 2, 2.40)        # Treppenanlagen je Tribüne, Läufe je Anlage, Breite
HAUS_TIEFE = 12.0             # Tiefe der Häuser
HALLE = 6.5                   # Eingangshalle: von der Rückseite der Straßentribüne bis zur Fassade; die obersten Reihen liegen schon im Haus
GALERIE = 3.7                 # so weit reichen die Umläufe der Straßentribüne in die Halle; dahinter ist sie bis zum Dach offen
STRASSE_BREITE = 22.0
FLUSS = 340.0                 # bis zum anderen Ufer
WASSERFRONT = 6.5             # Tiefe der Glasfront vor der Wassertribüne
UFERWEG = 9.0                 # Weg zwischen Glasfront und Wasser
GASSE = 12.0                  # Gassen an den Stirnseiten
STOCKWERKE = (5.0, 4.2, 3.8, 3.4, 3.0)   # Häuser: Erdgeschoss bis 4. Obergeschoss
MANSARDE = 5.0
STADIONHAEUSER = (10, 6, 4)   # Häuser des Stadions, davon mit eingebauter Tribüne, Portale je Haus; die äußeren führen mit je einem Tor in die Eckhöfe
UFER_AUS = 16.0               # Breite des Ufers links und rechts vom Stadion, zugleich Ausgang
TURM = (16.0, 11.0, 35.0)     # Turm: Breite, Vorder- und Rückseite, gemessen auf der Diagonalen ab der Ecke der Tribünen
TURM_RADIUS = (1.5, 6.0, 0.4) # Rundung der Ecken vorn, hinten außen und hinten innen, wo die Glasfront anschließt
TURM_STOCK = (7.95, 4.93, 6)  # erstes Obergeschoss (y), Geschosshöhe, Zahl; so liegen die Geschosse auf den Umläufen der Tribünen
TURM_BILD = (2, 2, 14.5, 8.15) # Videowand: ab Obergeschoss (von 0 gezählt), Geschosse dahinter, Breite, Höhe
TURM_DACH = (37.6, 41.0)      # Oberkante vorn und hinten (y)

LX, LZ = FELD[0] / 2, FELD[1] / 2
VX, VZ = LX + RAND[1], LZ + RAND[0]          # erste Reihe
KAI = -(VZ + HINTEN_WASSER + WASSERFRONT + UFERWEG)
FRONT = VZ + HINTEN + HALLE       # Bauflucht der Häuser
TRIB = {"Straße": (-LX, LX), "Wasser": (-VX, VX), "Ost": (-VZ, LZ), "West": (-VZ, LZ)}   # Anfang und Ende; am Wasser reichen die Tribünen bis an die Türme


def hin(s):
    return HINTEN_WASSER if s == "Wasser" else HINTEN


def P(s, u, d):
    """Punkt der Tribüne s: u längs, d Meter hinter der ersten Reihe."""
    return {"Straße": (u, VZ + d), "Wasser": (u, -VZ - d), "Ost": (VX + d, u), "West": (-VX - d, u)}[s]


BLICK = {"Straße": math.pi, "Wasser": 0.0, "Ost": -math.pi / 2, "West": math.pi / 2}


def stufen():
    """Höhen der Reihen. Im Unterrang wächst die Stufe so, dass die Sichtlinie überall gleich gut ist."""
    y = [UNTEN[1]]
    for i in range(UNTEN[0] - 1):
        D, R = RAND[0] + i * REIHE + .3, y[-1] + 1.2
        y.append(y[-1] + math.ceil(((R + C_ZIEL) * (D + REIHE) / D - R) * 200) / 200)
    return y, [OBEN[1] + i * OBEN[3] for i in range(OBEN[0])]


HU, HO = stufen()
UMLAUF = [STRASSE, round(HU[-1], 3), round(HO[MUNDLOCH[0]], 3)]
OBERKANTE = HO[-1]
HOW = [OBEN_WASSER[1] + i * OBEN_WASSER[3] for i in range(OBEN_WASSER[0])]
LOGE_Y = UMLAUF[2]              # Boden der Logen: auf Höhe der Terrasse und des zweiten Turmgeschosses
HL = [LOGE_Y - (LOGEN[1] - i) * .57 for i in range(LOGEN[1])]
OBERKANTE_WASSER = HOW[-1]
HW = [WESTKURVE[1] + i * WESTKURVE[2] for i in range(WESTKURVE[0])]
RAENGE = {s: [dict(H=HU, d=0.0, tief=REIHE, loch=()), dict(H=HO, d=OBEN[2], tief=REIHE, loch=MUNDLOCH[:1])] for s in ("Straße", "Wasser", "Ost")}
RAENGE["Wasser"][1] = dict(H=HOW, d=OBEN_WASSER[2], tief=REIHE, loch=OBEN_WASSER[4])
RAENGE["West"] = [dict(H=HW, d=0.0, tief=WESTKURVE[3], loch=WESTKURVE[4])]
UMLAEUFE = {s: UMLAUF for s in RAENGE} | {"Wasser": UMLAUF + [round(HOW[OBEN_WASSER[4][0]], 3)], "West": [STRASSE] + [round(HW[i], 3) for i in WESTKURVE[4]]}


def gaenge(s):
    (l, r), n = TRIB[s], GAENGE[s]; a = (r - l) / n
    return [l + a * (i + .5) for i in range(n)]


# ---------------------------------------------------------------- Bauteile
FARBEN = {
    "beton": (.66, .66, .65), "beton_dunkel": (.42, .43, .44), "stufe": (.56, .57, .58), "treppe": (.86, .84, .78), "umlauf": (.62, .60, .56), "schwarz": (.05, .055, .065),
    "stahl": (.80, .82, .84), "weiss": (.93, .93, .92), "glas": (.50, .68, .74, .22), "gelaender": (.72, .85, .90, .22), "rasen_a": (.24, .47, .17), "rasen_b": (.28, .53, .20), "rand": (.22, .42, .16), "linie": (.96, .97, .95),
    "stein": (.84, .79, .69), "stein_a": (.80, .74, .63), "stein_b": (.86, .81, .72), "stein_c": (.76, .71, .62), "stein_d": (.83, .76, .67), "schiefer": (.27, .30, .35), "schiefer_b": (.33, .34, .37), "kupfer": (.39, .58, .52), "zink": (.50, .54, .57), "kamin": (.58, .36, .27),
    "eisen": (.09, .10, .11), "fenster_an": (1.0, .83, .55), "fenster_aus": (.17, .22, .27), "laden": (.98, .88, .70), "tor": (.23, .14, .09),
    "platte_a": (.72, .13, .10), "platte_b": (.84, .24, .11), "platte_c": (.90, .43, .14), "platte_d": (.55, .09, .09), "licht": (1.0, .95, .84), "boden": (.70, .62, .52), "bild": (.04, .06, .10), "moebel": (.32, .22, .15),
    "asphalt": (.24, .25, .27), "gehweg": (.67, .65, .61), "pflaster": (.60, .56, .50), "markierung": (.92, .92, .88), "stamm": (.31, .23, .17), "laub": (.27, .43, .19), "laub_b": (.34, .49, .22), "ufer": (.35, .46, .27), "fern": (.63, .67, .69), "fern_b": (.57, .62, .65),
    "kiosk": (.24, .31, .30), "bande": (.12, .22, .35), "netz": (.95, .95, .95, .28), "boot": (.93, .92, .88), "boot_b": (.44, .20, .15), "auto_a": (.16, .20, .28), "auto_b": (.55, .57, .58), "auto_c": (.45, .12, .12), "bank": (.15, .28, .42), "led": (.95, .30, .22), "profil": (.16, .18, .21), "membran": (.94, .94, .91), "dachstahl": (.86, .88, .90), "dachled": (.95, .30, .22), "lamelle": (.96, .92, .84), "lamelle_b": (.77, .68, .54), "schleier": (.92, .85, .72, .66), "dachlicht": (.97, .98, 1.0), "dachlampe": (.20, .22, .25), "dachkasten": (.05, .055, .065), "schirm": (.93, .90, .84), "ware": (.72, .20, .16), "ware_b": (.22, .36, .48),
}
TEILE, MODULE, KNOTEN = {}, {}, []       # feste Teile; wiederholte Bauteile; deren Standorte
MENSCHEN, SITZE, STEHER, ROLLIS, PRESSEPLATZ = [], {}, {}, {}, []


def teil(gruppe, farbe):
    return TEILE.setdefault((gruppe, farbe), ([], []))


def viereck(t, a, b, c, d):
    p, f = t; n = len(p); p += [a, b, c, d]; f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]


def kasten(t, x0, x1, y0, y1, z0, z1, ohne=""):
    """Kasten; ohne nennt weggelassene Seiten: u unten, o oben, h hinten (z0), v vorn (z1), l links, r rechts."""
    x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1))
    e = [(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; p, f = t; n = len(p); p += e
    for s, (a, b, c, d) in dict(u=(0, 1, 2, 3), o=(4, 7, 6, 5), h=(0, 4, 5, 1), r=(1, 5, 6, 2), v=(2, 6, 7, 3), l=(3, 7, 4, 0)).items():
        if s not in ohne: f += [(n + a, n + b, n + c), (n + a, n + c, n + d)]


def quader(t, s, u0, u1, d0, d1, y0, y1, ohne=""):
    (a, b), (c, d) = P(s, u0, d0), P(s, u1, d1); kasten(t, a, c, y0, y1, b, d, ohne)


def platte(t, s, u0, u1, d0, y0, d1, y1):
    q = []
    for u, d, y in ((u0, d0, y0), (u1, d0, y0), (u1, d1, y1), (u0, d1, y1)):
        x, z = P(s, u, d); q.append((x, y, z))
    viereck(t, *q)


def stab(t, a, b, w):
    v = [b[i] - a[i] for i in range(3)]; l = math.hypot(*v) or 1; v = [q / l for q in v]; h = (0, 1, 0) if abs(v[1]) < .9 else (1, 0, 0)
    u = [v[1] * h[2] - v[2] * h[1], v[2] * h[0] - v[0] * h[2], v[0] * h[1] - v[1] * h[0]]; l = math.hypot(*u); u = [q / l for q in u]
    s = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]; p, f = t; n = len(p); k = w / 2
    for e in (a, b):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p.append(tuple(e[q] + (u[q] * i + s[q] * j) * k for q in range(3)))
    for i in range(4):
        j = (i + 1) % 4; f += [(n + i, n + j, n + 4 + j), (n + i, n + 4 + j, n + 4 + i)]


def vieleck(t, p, y):
    """Waagerechte oder schräge Fläche; y ist Zahl oder Funktion."""
    f = y if callable(y) else lambda x, z: y
    m = (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)); P_, F = t; n = len(P_); P_.append((m[0], f(*m), m[1])); P_ += [(x, f(x, z), z) for x, z in p]
    F += [(n, n + 1 + i, n + 1 + (i + 1) % len(p)) for i in range(len(p))]


def boden(t, x0, x1, z0, z1, y, loecher):
    xs = sorted({x0, x1} | {v for l in loecher for v in l[:2] if x0 < v < x1}); zs = sorted({z0, z1} | {v for l in loecher for v in l[2:] if z0 < v < z1})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(l[0] <= (a + b) / 2 <= l[1] and l[2] <= (c + d) / 2 <= l[3] for l in loecher): viereck(t, (a, y, c), (b, y, c), (b, y, d), (a, y, d))


# ---------------------------------------------------------------- Tribünen
def sitzreihe(s, u0, u1, d, y, ziel, breite=SITZ):
    n = int((u1 - u0 + 1e-6) / breite)
    for i in range(n):
        x, z = P(s, (u0 + u1) / 2 + (i - (n - 1) / 2) * breite, d + REIHE * .62); ziel.append((x, y, z, BLICK[s]))
    return n


REIHEN = {}       # größte Zahl Sitze zwischen zwei Treppen und in einer Sackgasse


def steht(s):
    return s == "West"


def gast(s, u):
    return s == "Ost" and u >= GAST_AB - .01


def stehblock(s, r, i, u):
    """Stehplätze: ganze Westkurve und der Gästeblock unten im Osten; dessen oberste Reihe bleibt für Rollstühle."""
    return steht(s) or (r == 0 and gast(s, u) and i < UNTEN[0] - 1)


def oeffnung(s, r, i):
    """Liegt Reihe i im Ausschnitt eines Zugangs? Gibt dessen Reihe zurück, sonst None."""
    return next((m for m in RAENGE[s][r]["loch"] if m < i <= m + MUNDLOCH[1]), None)


def mund(s):
    return GANG_STEH if steht(s) else MUNDLOCH[2]


def halb(s, r, a):
    """Halbe Breite der Treppe bei a."""
    return (GANG_STEH if steht(s) or (r == 0 and gast(s, a)) else GANG) / 2


def treppen(s, r, i):
    """Mitte und halbe Breite der Treppen in Reihe i; über dem Spielertunnel teilt sich die mittlere."""
    o = []
    for a in gaenge(s):
        if s == "Straße" and r == 0 and abs(a) < .1 and i <= TUNNEL[1]: o += [(q * (TUNNEL[0] + TUNNEL[2] / 2), TUNNEL[2] / 2) for q in (-1, 1)]
        else: o.append((a, halb(s, r, a)))
    return o


def ausschnitt(s, r, i):
    """Bereiche ohne Stufen: Spielertunnel und Ersatzbänke."""
    if s != "Straße" or r: return []
    o = [(-TUNNEL[0], TUNNEL[0])] if i < TUNNEL[1] else []
    if i < BANK[4]: e = bank_ende() + .3; k = TUNNEL[0] + TUNNEL[2]; o += [(-e, -k), (k, e)]
    return o


def bank_ende():
    return BANK[0] + (BANK[1] + BANK[2]) * BANK[3] + .5


def abzug(l, r, weg):
    """Strecke l bis r ohne die Abschnitte in weg."""
    o, k = [], l
    for a, b in sorted(weg):
        if a > k: o.append((k, a))
        k = max(k, b)
    return o + ([(k, r)] if k < r - 1e-6 else [])


def freie(s, r, i):
    """Abschnitte einer Reihe ohne Treppen, Zugänge, Tunnel, Bänke und Blockgrenze."""
    weg = [(a - w, a + w + (mund(s) if oeffnung(s, r, i) is not None else 0)) for a, w in treppen(s, r, i)] + ausschnitt(s, r, i)
    if s == "Straße" and r == 0 and i == TUNNEL[1]: weg.append((-TUNNEL[0], TUNNEL[0]))     # Quergang über dem Tunnel
    if s == "Ost": weg.append((GAST_AB - .3, GAST_AB))
    return abzug(*TRIB[s], weg)


def presse(s, r, i, u):
    return s == "Straße" and r == 1 and i >= PRESSE[0] and abs(u) < PRESSE[3]


ANZEIGEN = []     # LED-Anzeigen an den Balustraden: Anfang x, z, Ende x, z (vom Spielfeld aus von links nach rechts), Unterkante, Oberkante


def anzeige(s, d, y0, y1):
    """Durchgehende LED-Fläche vor einer Balustrade; den Inhalt malt die Ansicht im Browser."""
    A, B = TRIB[s]; quader(teil("Tribüne " + s, "bild"), s, A, B, d - .26, d - .18, y0, y1); a, b = P(s, A, d - .275), P(s, B, d - .275)
    if s == "Straße": a, b = b, a
    ANZEIGEN.append([round(v, 3) for v in (*a, *b, y0 + .02, y1 - .02)])


def tribuene(s):
    g = "Tribüne " + s; A, B = TRIB[s]; HI = hin(s); st, hell, bet, dk = teil(g, "stufe"), teil(g, "treppe"), teil(g, "beton"), teil(g, "beton_dunkel"); gl, sta = teil(g, "gelaender"), teil(g, "stahl"); w = halb(s, 1, 0); MB = mund(s); UM = UMLAEUFE[s]
    for r, rang in enumerate(RAENGE[s]):
        H, d0, T = rang["H"], rang["d"], rang["tief"]; sit = SITZE.setdefault((s, r), []); steher = STEHER.setdefault((s, r), []); rolli = ROLLIS.setdefault((s, r), [])
        vor = H[0] - ((.4 if s == "Wasser" else .95) if r else H[0])
        for a, b in abzug(A, B, ausschnitt(s, r, 0)): quader(bet, s, a, b, d0 - .18, d0, vor, H[0] + (.25 if r else .35)); platte(gl, s, a, b, d0 - .09, H[0] + (.25 if r else .35), d0 - .09, H[0] + 1.0); quader(sta, s, a, b, d0 - .12, d0 - .06, H[0] + .98, H[0] + 1.03)
        if r: anzeige(s, d0, vor, H[0] + .25)          # LED-Anzeige über die ganze Balustrade zwischen den Rängen
        for i, y in enumerate(H):
            d = d0 + i * T; ab = H[i - 1] if i else y; loch = oeffnung(s, r, i) is not None; nach = next((m for m in rang["loch"] if i == m + MUNDLOCH[1] + 1), None); stueck, k = [], A
            for a in gaenge(s):
                if loch: stueck.append((k, a + w)); k = a + w + MB
            stueck.append((k, B)); TR = treppen(s, r, i)
            if ausschnitt(s, r, i): stueck = abzug(A, B, ausschnitt(s, r, i))
            for a, b in stueck:
                platte(st, s, a, b, d, y, d + T, y)
                if i: platte(st, s, a, b, d, ab, d, y)
            if nach is not None:                       # Sturz über dem Zugang
                for a in gaenge(s): platte(bet, s, a + w, a + w + MB, d, H[nach] + 2.45, d, y)
            for a, w in TR:                            # Treppen
                m = 0 if not i else round((y - ab) / .19 + .2)
                for q in range(m):                     # Zwischenstufen vor der Kante
                    yy = ab + (y - ab) * (q + 1) / m; dd = d - (m - 1 - q) * T / 3; quader(hell, s, a - w, a + w, dd, dd + T / 3 + .02, ab, yy + .012, "u")
                if not m: quader(hell, s, a - w, a + w, d, d + .3, y, y + .012, "u")
            w = halb(s, 1, 0); alle = freie(s, r, i); ab_ = [q for q in alle if not stehblock(s, r, i, q[0])]
            if len(ab_) < len(alle):
                for a, b in [q for q in alle if stehblock(s, r, i, q[0])]:
                    h = T and (H[i + 1] - y) / 2 if i + 1 < len(H) else 0
                    if h: quader(st, s, a, b, d + T / 2, d + T, y, y + h, "uh"); platte(hell, s, a, b, d + T / 2 - .01, y + h - .05, d + T / 2 - .01, y + h)
                    for hs in (0, 1):
                        n = int((b - a) * 2)
                        for q in range(n): x, z = P(s, a + (b - a) * (q + .5) / n, d + T * (.25 + .5 * hs)); steher.append((x, y + h * hs, z, BLICK[s]))
                    if i and i % 2 == 0:               # Wellenbrecher nach je vier halben Stufen, versetzt
                        L = b - a; v = [(.05, .45), (.60, .95)] if i % 4 == 0 else [(.27, .73)]
                        for p, q in v if L > 8 else [(.1, .9)]:
                            u0, u1 = a + L * p, a + L * q; quader(sta, s, u0, u1, d - .05, d + .03, y + 1.04, y + 1.12)
                            for f in range(4): m = u0 + (u1 - u0) * f / 3; quader(sta, s, m - .03, m + .03, d - .05, d + .03, y, y + 1.05, "uo")
            if steht(s): continue
            if r == 0 and i == len(H) - 1:
                for a, b in ab_: sitzreihe(s, a, b, d, y, rolli, ROLLI)
            else:
                for a, b in ab_:
                    if presse(s, r, i, (a + b) / 2): continue
                    n = sitzreihe(s, a, b, d, y, SITZE.setdefault((s, "gast"), []) if gast(s, a) else sit); c = "zwischen" if all(any(abs(abs(q - p) - v) < .02 or abs(q - p - v - MB) < .02 for p, v in TR) for q in (a, b)) else "Sackgasse"; REIHEN[c] = max(REIHEN.get(c, 0), n)
        for e, o in ((A, -1), (B, 1)):                 # Wangen an den Enden
            for i, y in enumerate(H): quader(bet, s, e, e + o * .22, d0 + i * T, d0 + (i + 1) * T, (0 if r == 0 and i < 14 else y - 1.2), y + 1.0)
        for m in rang["loch"]:
            for a in gaenge(s):                        # Zugänge
                a0, a1 = a + w, a + w + MB; d1 = d0 + (m + 1) * T; d2 = d1 + MUNDLOCH[1] * T; platte(teil(g, "umlauf"), s, a0, a1, d1, H[m], d2 + .6, H[m])
                for q in (a0, a1):
                    for i in range(MUNDLOCH[1]): quader(bet, s, q - .06, q + .06, d1 + i * T, d1 + (i + 1) * T, H[m] - .2, H[m + 1 + i] + .95)
    # Umläufe
    um = teil(g, "umlauf"); loch = treppenloch(s); letzter = RAENGE[s][-1]
    vorn = [(m + 1 + MUNDLOCH[1]) * letzter["tief"] + letzter["d"] for m in letzter["loch"]]
    if len(vorn) == 1: vorn = [UNTEN[0] * REIHE] + vorn
    if s == "Wasser": vorn.insert(1, LOGEN[2] + LOGEN[1] * LOGEN[3])
    for y, d in zip(UM[1:], vorn):
        us = sorted({A, B} | {v for a in loch for v in a})
        for a, b in zip(us, us[1:]):
            tief = any(q[0] <= (a + b) / 2 <= q[1] for q in loch); quader(um, s, a, b, d, HI - (5.2 if tief else 0), y - .30, y)
        h = HI + (GALERIE if s == "Straße" else 0)
        if h > HI: quader(um, s, A, B, HI, h, y - .30, y)
        quader(bet, s, A, B, h - .25, h, y - .55, y + .12); platte(gl, s, A, B, h - .1, y + .12, h - .1, y + 1.1); quader(sta, s, A, B, h - .14, h - .06, y + 1.08, y + 1.14)
    H, ende = letzter["H"], letzter["d"] + len(letzter["H"]) * letzter["tief"]; ok = H[-1]
    [platte(dk, s, a, b, 4.4, STRASSE, 4.4, RAENGE[s][0]["H"][5]) for a, b in abzug(A, B, [(-TUNNEL[0], TUNNEL[0])] if s == "Straße" else [])]; quader(bet, s, A, B, HI - .25, HI, ok - .6, ok + 1.15); platte(st, s, A, B, ende, ok, HI - .2, ok)
    # Rahmen aus Beton; die hinterste Stütze reicht über den Rang hinaus und trägt das Dach
    kopf = {"Straße": DACHKOPF[0] + 1.5, "Wasser": DACHKOPF[1] - .1}.get(s, DACHKOPF[0] - .1)
    n = round((B - A) / 7.5); stuetzen = ((9.0, HU[11] - .3), (17.2, UM[2] - .3), (24.0, HO[13] - .4)) if not steht(s) else ((9.0, HW[11] - .5), (17.2, UM[2] - .3), (24.0, HW[30] - .5))
    if s == "Wasser": stuetzen = ((9.0, HU[11] - .3), (16.35, LOGE_Y - .3), (27.2, HOW[7] - .4))
    for i in range(n + 1):
        u = max(A + .3, min(B - .3, A + (B - A) * i / n))
        uu = [-TUNNEL[0] - .4, TUNNEL[0] + .4] if s == "Straße" and abs(u) < TUNNEL[0] else [u]     # neben dem Tunnel
        for d, y in stuetzen: [quader(bet, s, v - .25, v + .25, d - .3, d + .3, STRASSE - .1, y, "uo") for v in uu if len(uu) == 1 or d < 20 or v > 0]
        STUETZEN.extend([(s, v, d, .25, .3, y) for v in uu for d, y in stuetzen if len(uu) == 1 or d < 20 or v > 0] + [(s, u, HI - .6, .3, .35, kopf)])
        quader(bet, s, u - .3, u + .3, HI - .95, HI - .25, STRASSE - .1, kopf, "u"); quader(sta, s, u - .45, u + .45, HI - 1.1, HI - .1, kopf, kopf + .1); DACHPUNKTE.append(P(s, u, HI - .6))
        for r, rang in enumerate(RAENGE[s]):
            H, a = rang["H"], 0 if r else 5
            for v in uu if not r else [u]: q = [P(s, v, rang["d"] + k * rang["tief"]) for k in (a, len(H))]; stab(bet, (q[0][0], H[a] - .45, q[0][1]), (q[1][0], H[-1] - .15, q[1][1]), .5)
    for a, b in zip(gaenge(s), gaenge(s)[1:]):         # Buden auf Umlauf 2
        m = (a + b) / 2 + .6; y = UM[1]; quader(teil(g, "kiosk"), s, m - 3.2, m + 3.2, *innenleben.KIOSK, y, y + 2.6); quader(teil(g, "licht"), s, m - 3.0, m + 3.0, innenleben.KIOSK[0] - .08, innenleben.KIOSK[0], y + 1.1, y + 2.1)
    treppenhaus(s)


DACHPUNKTE, STUETZEN = [], []       # Fußpunkte des Dachs; Stützen: Tribüne, u, d, halbe Breiten, Oberkante
DACHKOPF = (STRASSE + sum(STOCKWERKE) + MANSARDE - 1.4, OBERKANTE_WASSER + 2)     # Oberkante der hintersten Stützen; am Wasser höher


def treppenloch(s):
    (l, r), n = TRIB[s], TREPPEN[0]; return [(l + (r - l) * (i + .5) / n - 6.6, l + (r - l) * (i + .5) / n + 6.6) for i in range(n)]


def treppenhaus(s):
    """Je zwei Läufe nebeneinander, vom obersten Umlauf bis zur Straße, unter dem Oberrang."""
    g = "Tribüne " + s; t = teil(g, "treppe"); gl = teil(g, "gelaender"); UM = UMLAEUFE[s]
    for a, b in treppenloch(s):
        for k in range(TREPPEN[1]):
            d = hin(s) - 5.2 + k * (TREPPEN[2] + .1) + .1
            for j, (y0, y1) in enumerate(zip(UM, UM[1:])):
                n = math.ceil((y1 - y0) / .18); u0, u1 = (a, b) if (j + k) % 2 == 0 else (b, a); lauf = (b - a) - 1.4; r = 1 if u1 > u0 else -1
                for i in range(n):
                    y = y0 + (y1 - y0) * (i + 1) / n; p = u0 + r * lauf * i / n; quader(t, s, p, p + r * lauf / n, d, d + TREPPEN[2], y - (y1 - y0) / n - .12, y)
                quader(t, s, u0 + r * lauf, u1, d, d + TREPPEN[2], y1 - .3, y1)
                for e in (d, d + TREPPEN[2]):
                    q = [P(s, u0, e), P(s, u0 + r * lauf, e)]; viereck(gl, (q[0][0], y0, q[0][1]), (q[1][0], y1, q[1][1]), (q[1][0], y1 + 1, q[1][1]), (q[0][0], y0 + 1, q[0][1]))


# ---------------------------------------------------------------- Spielfeld
def spielfeld():
    a, b = teil("Feld", "rasen_a"), teil("Feld", "rasen_b"); n = 20
    for i in range(n):
        x = -LX + FELD[0] * i / n; viereck(a if i % 2 else b, (x, .01, -LZ), (x + FELD[0] / n, .01, -LZ), (x + FELD[0] / n, .01, LZ), (x, .01, LZ))
    boden(teil("Feld", "rand"), -LX - 5, LX + 5, -LZ - 4, LZ + 4, 0.0, [(-LX, LX, -LZ, LZ)]); boden(teil("Feld", "pflaster"), -VX, VX, -VZ, VZ, -.02, [(-LX - 5, LX + 5, -LZ - 4, LZ + 4)])
    t = teil("Feld", "linie"); w = .06; y0, y1 = .012, .03
    def linie(x0, x1, z0, z1): viereck(t, (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1))
    def rahmen(x0, x1, z0, z1):
        linie(x0 - w, x1 + w, z0 - w, z0 + w); linie(x0 - w, x1 + w, z1 - w, z1 + w); linie(x0 - w, x0 + w, z0, z1); linie(x1 - w, x1 + w, z0, z1)
    def bogen(cx, cz, r, a0, a1, m):
        for i in range(m):
            p = [math.radians(a0 + (a1 - a0) * k / m) for k in (i, i + 1)]; viereck(t, *[(cx + R * math.cos(q), y1, cz + R * math.sin(q)) for q, R in ((p[0], r - w), (p[1], r - w), (p[1], r + w), (p[0], r + w))])
    rahmen(-LX, LX, -LZ, LZ); linie(-w, w, -LZ, LZ); bogen(0, 0, 9.15, 0, 360, 48); bogen(0, 0, .12, 0, 360, 8)
    for s in (-1, 1):
        rahmen(*sorted((s * LX, s * (LX - 16.5))), -20.16, 20.16); rahmen(*sorted((s * LX, s * (LX - 5.5))), -9.16, 9.16); bogen(s * (LX - 11), 0, .12, 0, 360, 8)
        g = math.degrees(math.acos(5.5 / 9.15)); m = 180 if s > 0 else 0; bogen(s * (LX - 11), 0, 9.15, m - g, m + g, 16)
        for z in (-LZ, LZ):
            k = {(1, 1): 180, (1, -1): 90, (-1, 1): 270, (-1, -1): 0}[(s, 1 if z > 0 else -1)]; bogen(s * LX, z, 1, k, k + 90, 6); stab(teil("Feld", "weiss"), (s * LX, 0, z), (s * LX, 1.5, z), .05)
        p = teil("Feld", "weiss"); x = s * LX; h, b_ = 2.44, 3.66
        for z in (-b_, b_): stab(p, (x, 0, z), (x, h, z), .12)
        stab(p, (x, h, -b_ - .06), (x, h, b_ + .06), .12); nz = teil("Feld", "netz"); e = x + s * 2.0
        viereck(nz, (e, 0, -b_), (e, 0, b_), (x + s * .9, h, b_), (x + s * .9, h, -b_)); viereck(nz, (x, h, -b_), (x, h, b_), (x + s * .9, h, b_), (x + s * .9, h, -b_))
        for z in (-b_, b_): viereck(nz, (x, 0, z), (e, 0, z), (x + s * .9, h, z), (x, h, z))
    # Banden; vor den Ersatzbänken frei
    t = teil("Feld", "bande")
    r = [(x * 1.0, z * 1.0) for x, z in BANDENWEG]; n = [(x * (1 + .12 / 58), z * (1 + .12 / 38)) for x, z in r]
    wand(t, n, 0, BANDE[2]); wand(t, r, 0, .08)
    for (a, b), (c, d), (e, f), (g, h) in zip(r, r[1:], n[1:], n): viereck(t, (a, BANDE[2], b), (c, BANDE[2], d), (e, BANDE[2], f), (g, BANDE[2], h))


def bandenweg():
    """Verlauf der Werbebande von einer Ersatzbank rund ums Feld bis zur anderen; dazwischen bleibt sie für Tunnel und Technische Zonen offen."""
    x, z, _, r = (LX + BANDE[1], LZ + BANDE[0], 0, BANDE[3]); e = bank_ende() + 1.5; o = [(e, z)]
    for cx, cz, a in ((x - r, z - r, 90), (x - r, r - z, 0), (r - x, r - z, -90), (r - x, z - r, -180)): o += [(cx + r * math.cos(math.radians(a - 90 * i / 6)), cz + r * math.sin(math.radians(a - 90 * i / 6))) for i in range(7)]
    return o + [(-e, z)]


BANDENWEG = bandenweg()


# ---------------------------------------------------------------- Runde Ecke
EM = (-LX, LZ)                    # Mitte der Rundung


def eckpunkt(w, d):
    """Punkt im Eckrang: w = 0 an der Straßentribüne, pi / 2 an der Westkurve; d Meter hinter der ersten Reihe."""
    return EM[0] - (RAND[1] + d) * math.sin(w), EM[1] + (RAND[0] + d) * math.cos(w)


def eckrang():
    """Ein durchgehender Rang mit Sitzplätzen, der Straßentribüne und Westkurve im Bogen verbindet."""
    g = "Eckrang"; T = lambda f: teil(g, f); n, y0, st, tiefe, zug, tr = ECKRANG; H = [y0 + i * st for i in range(n)]; Q = math.pi / 2; sit = SITZE.setdefault(("Ecke", 0), []); R = lambda d: (RAND[0] + RAND[1]) / 2 + d
    mitten = [Q * (k + .5) / tr for k in range(tr)]; MB = MUNDLOCH[2]; hw = GANG / 2
    def ring(t, a, b, d0, h0, d1, h1):
        m = max(1, math.ceil((b - a) / math.radians(4)))
        for i in range(m):
            u, v = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; viereck(t, *[(p[0], h, p[1]) for p, h in ((eckpunkt(u, d0), h0), (eckpunkt(v, d0), h0), (eckpunkt(v, d1), h1), (eckpunkt(u, d1), h1))])
    ring(T("beton"), 0, Q, -.18, 0, -.18, H[0] + .35); ring(T("beton"), 0, Q, -.18, H[0] + .35, 0, H[0] + .35); ring(T("gelaender"), 0, Q, -.09, H[0] + .35, -.09, H[0] + 1.0); ring(T("stahl"), 0, Q, -.09, H[0] + .98, -.09, H[0] + 1.04)
    for i, y in enumerate(H):
        d = i * tiefe; ab = H[i - 1] if i else y; rr = R(d); m = next((q for q in zug if q < i <= q + MUNDLOCH[1]), None); nach = next((q for q in zug if i == q + MUNDLOCH[1] + 1), None); weg = [(a + hw / rr, a + (hw + MB) / rr) for a in mitten]
        for a, b in abzug(0, Q, weg if m is not None else []): ring(T("stufe"), a, b, d, y, d + tiefe, y); i and ring(T("stufe"), a, b, d, ab, d, y)
        if nach is not None: [ring(T("beton"), a, b, d, H[nach] + 2.45, d, y) for a, b in weg]
        for a in mitten:
            for q in range(3 if i else 0): yy, dd = ab + st * (q + 1) / 3, d - (2 - q) * tiefe / 3; ring(T("treppe"), a - hw / rr, a + hw / rr, dd, yy + .012, dd + tiefe / 3, yy + .012); ring(T("treppe"), a - hw / rr, a + hw / rr, dd, yy - st / 3, dd, yy + .012)
        rs = R(d + .5); frei = abzug(.35 / rs, Q - .35 / rs, [(a - hw / rs, a + (hw + (MB if m is not None else 0)) / rs) for a in mitten]); 
        for k, (a, b) in enumerate(frei):
            z = int((b - a) * rs / SITZ + 1e-6); c = "Sackgasse" if a < .1 or b > Q - .1 or m is not None else "zwischen"; REIHEN[c] = max(REIHEN.get(c, 0), z)
            for q in range(z): w = (a + b) / 2 + (q - (z - 1) / 2) * SITZ / rs; x, zz = eckpunkt(w, d + tiefe * .62); sit.append((x, y, zz, math.pi - w))
        for w in (0, Q):                               # Wangen zu den Nachbartribünen
            for h0, h1, f in ((y - 1.0, y + .9, "beton"),): p, q = eckpunkt(w, d), eckpunkt(w, d + tiefe); viereck(T(f), (p[0], h0, p[1]), (q[0], h0, q[1]), (q[0], h1, q[1]), (p[0], h1, p[1]))
    for z in zug:                                      # Zugänge und Umläufe
        y = H[z]; d1 = (z + 1) * tiefe; d2 = d1 + MUNDLOCH[1] * tiefe
        for a in mitten:
            for i in range(MUNDLOCH[1]):
                d = d1 + i * tiefe
                for q in (hw, hw + MB): p, u = eckpunkt(a + q / R(d), d), eckpunkt(a + q / R(d + tiefe), d + tiefe); viereck(T("beton"), (p[0], y - .2, p[1]), (u[0], y - .2, u[1]), (u[0], H[z + 1 + i] + .95, u[1]), (p[0], H[z + 1 + i] + .95, p[1]))
                ring(T("umlauf"), a + hw / R(d), a + (hw + MB) / R(d), d, y, d + tiefe, y)
        for dy in (0, -.3): ring(T("umlauf"), 0, Q, d2, y + dy, HINTEN, y + dy)
        ring(T("beton"), 0, Q, HINTEN, y - .55, HINTEN, y + .12); ring(T("gelaender"), 0, Q, HINTEN - .1, y + .12, HINTEN - .1, y + 1.1); ring(T("stahl"), 0, Q, HINTEN - .1, y + 1.08, HINTEN - .1, y + 1.14)
    ok = H[-1]; ring(T("stufe"), 0, Q, n * tiefe, ok, HINTEN, ok); ring(T("beton"), 0, Q, HINTEN, ok - .6, HINTEN, ok + 1.15); ring(T("beton"), 0, Q, HINTEN - .2, ok, HINTEN - .2, ok + 1.15); ring(T("beton"), 0, Q, HINTEN - .2, ok + 1.15, HINTEN, ok + 1.15); ring(T("beton_dunkel"), 0, Q, 4.4, STRASSE, 4.4, H[5])
    kopf = STRASSE + sum(STOCKWERKE) + MANSARDE - 1.4
    for k in range(7):
        w = Q * (k + .5) / 7; p, q = eckpunkt(w, 5 * tiefe), eckpunkt(w, n * tiefe); stab(T("beton"), (p[0], H[5] - .5, p[1]), (q[0], H[-1] - .2, q[1]), .5)
        for d, y in ((9, H[11] - .4), (17.2, H[21] - .4), (24, H[29] - .4), (HINTEN - .6, kopf)): x, z = eckpunkt(w, d); stab(T("beton"), (x, STRASSE - .1, z), (x, y, z), .5)
        DACHPUNKTE.append(eckpunkt(w, HINTEN - .6))


def fassade(g, punkte, stein, zuf, portale=(), gauben=True):
    """Beaux-Arts-Fassade entlang eines Linienzugs, je Abschnitt eine Fensterachse; außen liegt links in Laufrichtung."""
    S = STRASSE; e, h = STOCKWERKE[0], sum(STOCKWERKE)
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(punkte, punkte[1:])):
        l = math.dist((x0, z0), (x1, z1)); nx, nz = -(z1 - z0) / l, (x1 - x0) / l; nx, nz = -nx, -nz; w = math.atan2(nx, nz); mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; M = lambda m, y, d=0.0, f=l / 3.0 * 1.012: setze(m, mx + nx * d, S + y, mz + nz * d, w, f); offen = i in portale
        for d in (0, -.45): a, b = (x0 + nx * d, z0 + nz * d), (x1 + nx * d, z1 + nz * d); viereck(stein, (a[0], S + (e if offen else 0), a[1]), (b[0], S + (e if offen else 0), b[1]), (b[0], S + h, b[1]), (a[0], S + h, a[1]))
        M("EG Tor" if offen else "EG Laden", 0); M("Gurt", e); y = e
        for k in range(1, 5):
            an = "an" if zuf.random() < .4 else "aus"; M(f"Fenster {k}", y); M(f"Scheibe {k} {an}", y); setze(f"Scheibe {k} {an}", mx - nx * .45, S + y, mz - nz * .45, w + math.pi, l / 3); (k == 1 or (k == 3 and i % 6 in (2, 3))) and M("Balkon", y); y += STOCKWERKE[k]
        M("Gurt", e + STOCKWERKE[1] + STOCKWERKE[2]); M("Gesims", h); M("Balustrade", h); setze("Pilaster", x0, S + e, z0, w, 1)
        if gauben: M("Gaube " + ("an" if zuf.random() < .35 else "aus"), h + .2, -.35)


def rundbau():
    """Runde Ecke der Häuserzeile: Die Fassade läuft im Bogen von der Straße in die Gasse und umschließt den Eckrang."""
    g = "Häuser des Stadions"; zuf = random.Random(23); S = STRASSE; X = VX + HINTEN + .2; xs = -X + 2 * X / STADIONHAEUSER[0] * (STADIONHAEUSER[0] - STADIONHAEUSER[1]) / 2; a, b = X + xs, FRONT - LZ
    F = lambda w: (xs - a * math.sin(w), LZ + b * math.cos(w)); fein = [F(math.pi / 2 * i / 400) for i in range(401)]; s = [0]
    for p, q in zip(fein, fein[1:]): s.append(s[-1] + math.dist(p, q))
    n = round(s[-1] / 3); P_ = [fein[min(range(401), key=lambda i: abs(s[i] - s[-1] * k / n))] for k in range(n + 1)]
    fassade(g, P_, teil(g, "stein_b"), zuf, ECKPORTALE)
    # Dach: gleicher Querschnitt wie bei den Nachbarn, zur Westkurve hin schmaler
    h = S + sum(STOCKWERKE); y1 = h + MANSARDE - 1; N = []
    for k in range(n + 1): (x0, z0), (x1, z1) = P_[max(0, k - 1)], P_[min(n, k + 1)]; l = math.dist((x0, z0), (x1, z1)); N.append((-(z1 - z0) / l * -1, (x1 - x0) / l * -1))
    N[0], N[-1] = (0, 1), (-1, 0)
    def linie(d, eng=True): return [(x + nx * d * (1 - (.45 * (k / n) ** 2 if eng and d < -3 else 0)), z + nz * d * (1 - (.45 * (k / n) ** 2 if eng and d < -3 else 0))) for k, ((x, z), (nx, nz)) in enumerate(zip(P_, N))]
    def band(t, d0, h0, d1, h1):
        A, B = linie(d0), linie(d1)
        for p, q, u, v in zip(A, A[1:], B[1:], B): viereck(t, (p[0], h0, p[1]), (q[0], h0, q[1]), (u[0], h1, u[1]), (v[0], h1, v[1]))
    dach = teil(g, "schiefer"); pr = [(.3, h + .2), (-1.9, y1), (-HAUS_TIEFE / 2, y1 + 1), (-HAUS_TIEFE - .6, y1)]
    for (d0, h0), (d1, h1) in zip(pr, pr[1:]): band(dach, d0, h0, d1, h1)
    w = teil(g, "weiss"); band(w, -.44, h, -2.2, y1 - .36); band(w, -1.9, y1 - .35, -HAUS_TIEFE - .6, y1 - .35); band(w, -HAUS_TIEFE - .6, y1 - .35, -HAUS_TIEFE - .6, y1); band(teil(g, "licht"), -2.0, h + 3.55, -2.2, h + 3.55)
    e = [(linie(d)[-1], y) for d, y in pr] + [(linie(-HAUS_TIEFE - .6)[-1], y1 - .35), (linie(-2.2)[-1], y1 - .35), (linie(-.45)[-1], h - 2)]; t = teil(g, "stein_b"); o = len(t[0]); t[0].extend((p[0], y, p[1] - .02) for p, y in e); t[1].extend((o, o + i, o + i + 1) for i in range(1, len(e) - 1))
    for k in (5, 11, 17): (x, z), (nx, nz) = P_[k], N[k]; kasten(teil(g, "kamin"), x - nx * 5 - .9, x - nx * 5 + .9, h + 3.4, h + MANSARDE + 1.3, z - nz * 5 - .9, z - nz * 5 + .9)
    for k in range(1, n, 2): x, z = linie(-3.0, False)[k]; x2, z2 = P_[k]; k < n * .6 and stab(teil("Eingangshalle", "licht"), ((x + x2) / 2 - .5, 9.5, (z + z2) / 2), ((x + x2) / 2 + .5, 9.5, (z + z2) / 2), .22)
    return P_


ECKPORTALE = (2, 3, 4, 5, 14, 15, 16, 17)


# ---------------------------------------------------------------- Park in der offenen Ecke
LEINWAND = (54.0, 53.5, 11.0, 6.2, 2.6)      # x, Mitte z, Breite, Höhe, Unterkante über dem Boden


def park():
    """Kleiner Park neben der Straßentribüne: Eintritt durch die Häuser, Wiese mit Sitzstufen vor der Videoleinwand, Bar und Buden."""
    g = "Park"; T = lambda f: teil(g, f); S = STRASSE; zuf = random.Random(31); lx, lz, b, h, u = LEINWAND; x0, x1, z0, z1 = 52.7, 90.6, 41.6, FRONT - HAUS_TIEFE
    kasten(T("rasen_b"), x0, x1, S - .05, S + .03, z0, z1, "u")
    def weg(pt, br):                                   # Kiesweg als Band mit runden Gelenken
        for (a, c), (d, e) in zip(pt, pt[1:]):
            l = math.dist((a, c), (d, e)); nx, nz = -(e - c) / l * br / 2, (d - a) / l * br / 2; viereck(T("stein_a"), (a + nx, S + .05, c + nz), (d + nx, S + .05, e + nz), (d - nx, S + .05, e - nz), (a - nx, S + .05, c - nz))
        for a, c in pt: vieleck(T("stein_a"), [(a + br / 2 * math.cos(i * math.pi / 6), c + br / 2 * math.sin(i * math.pi / 6)) for i in range(12)], S + .052)
    weg([(83.3, z1), (83.3, 61.5), (84.2, 53), (82.5, 45.8), (74, 43.6), (62, 43.6), (56.5, 45)], 2.4); weg([(65.1, z1), (65.1, 63.6), (74, 63.4), (83.3, 61.5)], 2.2); weg([(65.1, 63.6), (57, 62.5)], 2.0)
    # Videoleinwand
    kasten(T("schwarz"), lx - .5, lx, S + u - .25, S + u + h + .25, lz - b / 2 - .25, lz + b / 2 + .25)
    for z in (lz - b / 2 + 1, lz + b / 2 - 1): kasten(T("profil"), lx - .75, lx - .4, S, S + u + h, z - .2, z + .2)
    kasten(T("led"), lx - .02, lx + .04, S + u - .32, S + u - .25, lz - b / 2, lz + b / 2); kasten(T("moebel"), lx - .8, lx + 2.6, S, S + .55, lz - b / 2, lz + b / 2)     # kleine Bühne davor
    # Sitzstufen aus Holz im Bogen, zur Leinwand gerichtet
    for k, r in enumerate((13.5, 16.5, 19.5, 22.5)):
        w = math.radians(24 - k * 1.5); m = 12; hh = .45 + k * .16
        for i in range(m):
            if i in (5, 6): continue                   # Mittelgang
            p = [(lx + q * math.cos(v), lz + q * math.sin(v)) for v, q in ((-w + 2 * w * i / m, r), (-w + 2 * w * (i + 1) / m, r), (-w + 2 * w * (i + 1) / m, r + .75), (-w + 2 * w * i / m, r + .75))]
            vieleck(T("moebel"), p, S + hh); wand(T("stein_c"), p + p[:1], S, S + hh - .06)
            if zuf.random() < .62: v = -w + 2 * w * (i + zuf.random()) / m; PARKGAESTE.append((lx + (r + .3) * math.cos(v), S + hh - .42, lz + (r + .3) * math.sin(v), -math.pi / 2 - v))
    # Bar: runder Pavillon mit begrüntem Dach
    bx, bz = 87.0, 49.5; kreis = lambda r, m=20: [(bx + r * math.cos(2 * math.pi * i / m), bz + r * math.sin(2 * math.pi * i / m)) for i in range(m + 1)]
    wand(T("moebel"), kreis(2.1), S, S + 1.08); wand(T("schirm"), kreis(2.3), S + 1.08, S + 1.14); vieleck(T("schirm"), kreis(2.3)[:-1], S + 1.14); wand(T("stein_b"), kreis(.7), S, S + 2.9); wand(T("laden"), kreis(.74), S + 1.4, S + 2.5)
    wand(T("weiss"), kreis(3.3), S + 2.9, S + 3.15); vieleck(T("weiss"), kreis(3.3)[:-1], S + 2.9); vieleck(T("laub_b"), kreis(3.2)[:-1], lambda x, z: S + 3.45 - .035 * ((x - bx) ** 2 + (z - bz) ** 2)); wand(T("led"), kreis(3.33), S + 2.95, S + 3.03)
    for i in range(6): a = i * math.pi / 3 + .3; stab(T("stahl"), (bx + 2.9 * math.cos(a), S, bz + 2.9 * math.sin(a)), (bx + 2.9 * math.cos(a), S + 2.9, bz + 2.9 * math.sin(a)), .1)
    for i in range(9): a = 2 + i * .42; x, z = bx + 2.75 * math.cos(a), bz + 2.75 * math.sin(a); kasten(T("moebel"), x - .17, x + .17, S + .7, S + .76, z - .17, z + .17); kasten(T("stahl"), x - .03, x + .03, S, S + .7, z - .03, z + .03, "uo"); i % 2 and MENSCHEN.append((bx + 3.0 * math.cos(a), S, bz + 3.0 * math.sin(a), -math.pi / 2 - a))
    SCHILDER.append(("Parkbar", bx - 3.36, S + 3.5, bz, 2.6, .55, math.pi / 2))
    # Imbissbuden an der Ostseite
    for z, name, f in ((55.6, "Grill", "ware"), (60.0, "Waffeln", "ware_b"), (64.0, "Pommes", "kiosk")):
        x = 88.2; kasten(T(f), x - 1.2, x + 1.4, S, S + 1.05, z - 1.6, z + 1.6); kasten(T("weiss"), x + .9, x + 1.4, S + 1.05, S + 2.5, z - 1.6, z + 1.6); kasten(T("weiss"), x - 1.3, x + 1.5, S + 2.5, S + 2.66, z - 1.75, z + 1.75); kasten(T("laden"), x + .8, x + .9, S + 1.15, S + 2.3, z - 1.4, z + 1.4)
        for q in range(8): c = z - 1.6 + q * .4; viereck(T("weiss" if q % 2 else f), (x - 1.3, S + 2.5, c), (x - 1.3, S + 2.5, c + .4), (x - 2.3, S + 2.15, c + .4), (x - 2.3, S + 2.15, c))
        for c in (z - 1.5, z + 1.5): kasten(T(f), x - 1.2, x - 1.1, S + 1.05, S + 2.5, c - .05, c + .05, "uo")
        MENSCHEN.append((x + .2, S, z, -math.pi / 2)); SCHILDER.append((name, x - 1.33, S + 2.95, z, 2.4, .5, math.pi / 2)); [MENSCHEN.append((x - 2.2 - q * .9, S, z + zuf.uniform(-.5, .5), math.pi / 2)) for q in range(2)]
    # Tische, Bänke, Blumen, Bäume, Laternen
    for x, z in ((80.4, 57.6), (80.9, 50.6), (77.6, 61.0), (73.6, 46.0)): setze("Tisch", x, S + .03, z); setze("Schirm", x, S + .03, z)
    for x, z, w in ((60, 42.4, 0), (66, 42.4, 0), (72, 42.4, 0), (69.5, 64.7, math.pi), (76, 64.7, math.pi), (59.5, 62.9, math.pi)): setze("Parkbank", x, S + .03, z, w)
    for x, z, r in ((61, 47.0, 1.0), (62, 60.8, 1.1), (77.4, 47.2, 1.3), (86, 44.6, 1.2), (72, 60.9, .9)):
        vieleck(T("laub"), [(x + 1.6 * r * math.cos(i * .785), z + r * math.sin(i * .785)) for i in range(8)], lambda a, c: S + .5 - .3 * abs(a - x))
        for i in range(9): a, q = zuf.uniform(0, 6.28), zuf.uniform(.1, .75); c, d = x + 1.4 * r * q * math.cos(a), z + .9 * r * q * math.sin(a); kasten(T(zuf.choice(("ware", "schirm", "platte_c", "fenster_an"))), c - .1, c + .1, S + .3, S + .72, d - .1, d + .1)
    for x, z in ((73, 65.2), (79.5, 65.0), (57.5, 42.6), (69, 41.9), (79.5, 42.6), (88.8, 43.0), (89.8, 52.9), (78.5, 46.0)): setze("Baum", x, S, z, zuf.uniform(0, 1.5), 1)
    masten = [(59.5, 45.6), (70.5, 45.6), (81, 47.6), (81.9, 60), (70.5, 61.8), (59.5, 61.0)]
    for x, z in masten: stab(T("eisen"), (x, S, z), (x, S + 4.6, z), .09)
    for (a, c), (d, e) in [(masten[i], masten[(i + 1) % 6]) for i in range(5)]:      # Lichterketten
        for i in range(1, 12): q = i / 12; x, z, y = a + (d - a) * q, c + (e - c) * q, S + 4.6 - 1.1 * 4 * q * (1 - q); kasten(T("licht"), x - .05, x + .05, y - .12, y, z - .05, z + .05)
        for i in range(6): p = [(a + (d - a) * q, S + 4.6 - 4.4 * q * (1 - q), c + (e - c) * q) for q in (i / 6, (i + 1) / 6)]; stab(T("eisen"), *p, .025)
    # Hecke und Zaun ringsum; unten bleibt die Rettungszufahrt frei
    for a, b_, c, d in ((x0, 90.7, 40.7, 41.4), (90.1, 90.8, 41.4, z1)): kasten(T("laub"), a, b_, S, S + 1.25, c, d)
    for i in range(20): x = x0 + 38 * i / 19; kasten(T("eisen"), x - .04, x + .04, S, S + 1.9, 40.56, 40.64)
    for i in range(13): z = 40.6 + (z1 - 40.6) * i / 12; kasten(T("eisen"), 90.86, 90.94, S, S + 1.9, z - .04, z + .04)
    for y in (1.0, 1.85): kasten(T("eisen"), x0, 90.9, S + y, S + y + .05, 40.58, 40.62); kasten(T("eisen"), 90.88, 90.92, S + y, S + y + .05, 40.6, z1)
    for i in range(24):                                # Tor der Rettungszufahrt zur Gasse
        z = 34.7 + i * .25; kasten(T("eisen"), 90.86, 90.92, S, S + 2.2, z - .03, z + .03)
    for y in (.3, 2.1): kasten(T("eisen"), 90.86, 90.92, S + y, S + y + .06, 34.6, 40.6)
    # Eintritt: Drehkreuze und Kasse hinter dem Tor der Häuser
    for x in (82.2, 83.3, 84.4): kasten(T("stahl"), x - .12, x + .12, S, S + 1.05, z1 - 1.9, z1 - .8); kasten(T("led"), x - .1, x + .1, S + 1.05, S + 1.09, z1 - 1.8, z1 - .9)
    for x in (82.75, 83.85): kasten(T("gelaender"), x - .43, x + .43, S + .3, S + 1.0, z1 - 1.4, z1 - 1.35)
    kasten(T("kiosk"), 85.2, 87.4, S, S + 2.6, z1 - 2.2, z1 - .2); kasten(T("laden"), 85.14, 85.2, S + 1.0, S + 2.1, z1 - 1.9, z1 - .6); SCHILDER.append(("Eintritt", 85.1, S + 2.35, z1 - 1.25, 1.5, .36, math.pi / 2))
    SCHILDER.append(("Stadionpark", 83.35, S + 4.75, FRONT + .95, 3.0, .5, math.pi))
    for _ in range(22): MENSCHEN.append((zuf.uniform(58, 86), S + .03, zuf.choice((43.6, 62.9)) + zuf.uniform(-.7, .7), zuf.uniform(-3, 3)))


PARKGAESTE = []


def gaestezaun():
    """Glaswand um den Gästeblock: auf beiden Rängen, auf den Umläufen und unten am Zugang."""
    g = "Gästeblock"; T = lambda f: teil(g, f); s = "Ost"; u = GAST_AB - .15
    def zaun(u0, d0, u1, d1, y, h=2.2):
        (a, b), (c, d) = P(s, u0, d0), P(s, u1, d1); viereck(T("gelaender"), (a, y, b), (c, y, d), (c, y + h, d), (a, y + h, b)); stab(T("stahl"), (a, y + h, b), (c, y + h, d), .07); stab(T("stahl"), (a, y, b), (a, y + h, b), .07)
    for rang in RAENGE[s]:
        for i, y in enumerate(rang["H"]): d = rang["d"] + i * REIHE; zaun(u, d, u, d + REIHE, y); quader(T("stufe"), s, GAST_AB - .3, GAST_AB, d, d + REIHE, y - .1, y + .03)
    for y, d in zip(UMLAEUFE[s][1:], (16.0, OBEN[2] + 8)): zaun(u, d, GAST_FLUR, d, y); zaun(GAST_FLUR, d, GAST_FLUR, HINTEN - 5.2, y); zaun(GAST_FLUR, HINTEN - 5.2, GAST_FLUR, HINTEN, y, 2.6)
    zaun(GAST_FLUR, 4.5, GAST_FLUR, HINTEN, STRASSE, 2.6)
    x, z = P(s, 26, HINTEN + .25); SCHILDER.append(("Gäste", x, STRASSE + 4.75, z, 6.0, 1.1, -math.pi / 2))


def pressetribuene():
    """Pulte im Oberrang der Straßentribüne: jede Pultreihe nimmt zwei Reihen ein."""
    g = "Presse"; T = lambda f: teil(g, f); s = "Straße"; i0, n, br, bis = PRESSE; w = GANG / 2
    for k in range(n):
        i = i0 + 2 * k; y0, y = HO[i], HO[i + 1]; d = OBEN[2] + i * REIHE
        for a, b in ((-bis + w, -w), (w, bis - w)):
            m = int((b - a) / br); a0 = (a + b - m * br) / 2; quader(T("stahl"), s, a, b, d + .22, d + .82, y + .70, y + .74); quader(T("bild"), s, a, b, d + .22, d + .26, y0, y + .70)
            for q in range(m):
                u = a0 + br * (q + .5); x, z = P(s, u, d + 1.22); PRESSEPLATZ.append((x, y, z, BLICK[s]))
                if q % 2 == 0: quader(T("schwarz"), s, u - .2, u + .2, d + .34, d + .38, y + .76, y + 1.0)
                elif q % 3 == 0: quader(T("licht"), s, u - .15, u + .15, d + .5, d + .72, y + .75, y + .77)
    for u in (-3.2, 0, 3.2):                           # Führungskameras hinter der letzten Reihe
        y = HO[-1]; d = HINTEN - .62; quader(T("schwarz"), s, u - .17, u + .17, d - .35, d + .3, y + 1.35, y + 1.7); x, z = P(s, u, d)
        for q in range(3): stab(T("eisen"), (x, y + 1.35, z), (x + .35 * math.cos(q * 2.1), y, z + .3 * math.sin(q * 2.1)), .05)


def tunnel():
    """Spielertunnel unter dem Unterrang, dazu die Ersatzbänke in den ersten Reihen."""
    g = "Tunnel"; T = lambda f: teil(g, f); s = "Straße"; w, n, tb, lang = TUNNEL; S = STRASSE; dn = n * REIHE; hoch = 2.75; e = bank_ende()
    platte(T("umlauf"), s, -w, w, -.3, .012, 4.0, .012); platte(T("umlauf"), s, -w, w, 4.0, .012, lang, S + .02)
    for q in (-1, 1):
        for i in range(n): quader(T("beton"), s, q * w, q * (w + .16), i * REIHE, (i + 1) * REIHE, 0, HU[i] + 1.0)      # Wangen neben den Treppen
        for i in range(n): quader(T("platte_a"), s, q * (w - .06), q * w, i * REIHE, (i + 1) * REIHE, 0, min(HU[i] + 1.0, hoch))
        quader(T("platte_a"), s, q * (w - .06), q * w, dn, lang, 0, S + hoch); platte(T("pflaster"), s, q * w, q * (e + .5), -.1, -.015, BANK[4] * REIHE, -.015); quader(T("led"), s, q * (w - .1), q * (w - .06), .1, lang, hoch - .35, hoch - .27)
        quader(T("gelaender"), s, q * (w + tb - .03), q * (w + tb + .03), 0, BANK[4] * REIHE, HU[0], HU[2] + 1.0)
    quader(T("schwarz"), s, -w, w, 3.2, dn + .1, hoch, hoch + .1); platte(T("schwarz"), s, -w, w, dn, hoch, lang, S + hoch); quader(T("beton"), s, -w, w, dn - .15, dn, hoch, HU[n] + .35); quader(T("gelaender"), s, -w, w, dn - .1, dn - .05, HU[n] + .35, HU[n] + 1.05)
    for d in range(5, int(lang), 4): quader(T("licht"), s, -1.2, 1.2, d, d + .25, hoch - .06 + max(0, d - dn) * S / (lang - dn), hoch - .01 + max(0, d - dn) * S / (lang - dn))
    quader(T("weiss"), s, -w, w, lang - .06, lang, S + 2.2, S + hoch)          # Sturz zum Spielergang
    # Vordach aus Glas, das die Spieler bis an den Rasen schützt
    for d in (-2.6, -.2):
        for q in (-1, 1): quader(T("stahl"), s, q * (w - .1), q * w, d, d + .1, 0, 2.7)
    quader(T("glas"), s, -w, w, -2.6, 3.2, 2.7, 2.76); quader(T("led"), s, -w, w, -2.66, -2.6, 2.6, 2.76)
    # Bänke
    b0, sitz, extra, br, tief = BANK; e = bank_ende(); hinten = tief * REIHE
    for q in (-1, 1):
        k = w + tb; quader(T("beton"), s, q * k, q * (e + .3), hinten - .2, hinten, 0, HU[tief] + .35); quader(T("gelaender"), s, q * k, q * (e + .3), hinten - .12, hinten - .07, HU[tief] + .35, HU[tief] + 1.0); quader(T("beton"), s, q * (e + .3), q * (e + .5), 0, hinten, 0, HU[tief - 1] + .9)
        for i in range(sitz + extra):
            u = b0 + (i + .5) * br + (.5 if i >= sitz else 0); f = "platte_a" if q < 0 else "bank"
            quader(T(f), s, q * (u - .27), q * (u + .27), 1.0, 1.55, .32, .46); quader(T(f), s, q * (u - .27), q * (u + .27), 1.5, 1.62, .46, 1.15); quader(T("stahl"), s, q * (u - .04), q * (u + .04), 1.2, 1.3, 0, .32)
        for u0, u1 in ((b0 - .15, b0 + sitz * br + .15), (b0 + sitz * br + .35, e + .1)):
            r = [(2.0, .1), (2.0, 1.55), (1.6, 1.98), (.4, 2.06), (-.1, 1.96)]
            for (d0, y0), (d1, y1) in zip(r, r[1:]): platte(T("glas"), s, q * u0, q * u1, d0, y0, d1, y1)
            for u in (u0, u1):
                for (d0, y0), (d1, y1) in zip(r, r[1:]): (x0, z0), (x1, z1) = P(s, q * u, d0), P(s, q * u, d1); stab(T("stahl"), (x0, y0, z0), (x1, y1, z1), .06)
        # Technische Zone: 1 m über die Sitze hinaus, bis 1,5 m an die Seitenlinie
        u0, u1, z0, z1 = b0 - 1, b0 + sitz * br + 1, LZ + 1.5, VZ + .3
        for i in range(int((u1 - u0) / .8)): kasten(T("linie"), q * (u0 + i * .8), q * (u0 + i * .8 + .45), .012, .03, z0 - .04, z0 + .04, "u")
        for i in range(int((z1 - z0) / .8)): [kasten(T("linie"), q * u - .04, q * u + .04, .012, .03, z0 + i * .8, z0 + i * .8 + .45, "u") for u in (u0, u1)]
    kasten(T("weiss"), -4.6, -3.2, .72, .76, VZ - 1.3, VZ - .7); [kasten(T("stahl"), x, x + .05, 0, .72, VZ - 1.05, VZ - .95) for x in (-4.5, -3.35)]     # Tisch der vierten Offiziellen


# ---------------------------------------------------------------- Türme
def ecke(w, n, sx=1):
    """Punkt am Turm: w quer, n Meter auf der Diagonalen hinter der Ecke, an der sich zwei Tribünen treffen."""
    k = math.sqrt(.5); return sx * (VX + (n + w) * k), -VZ + (w - n) * k


def turm_dach(n):
    return TURM_DACH[0] + (TURM_DACH[1] - TURM_DACH[0]) * (n - TURM[1]) / (TURM[2] - TURM[1])


def turm_form(rand=0.0):
    """Umriss des Turms in (w, n), Ecken gerundet; rand schiebt ihn nach außen."""
    b, n0, n1 = TURM[0] / 2 + rand, TURM[1] - rand, TURM[2] + rand; r0, r1, r2 = (v + rand for v in TURM_RADIUS); o = []
    for cw, cn, r, a in ((b - r0, n0 + r0, r0, -90), (b - r1, n1 - r1, r1, 0), (r2 - b, n1 - r2, r2, 90), (r0 - b, n0 + r0, r0, 180)):
        m = 3 if r < 3 else 7
        for i in range(m + 1): k = math.radians(a + 90 * i / m); o.append((cw + r * math.cos(k), cn + r * math.sin(k)))
    return o


TURM_BODEN = [round(TURM_STOCK[0] + i * TURM_STOCK[1], 2) for i in range(TURM_STOCK[2])]
BILD_Y = [(TURM_BODEN[TURM_BILD[0]] + TURM_BODEN[sum(TURM_BILD[:2])]) / 2 + q * TURM_BILD[3] / 2 for q in (-1, 1)]


def wand(t, p, y0, y1):
    """Senkrechte Wand über dem Linienzug p; y0 und y1 sind Zahlen oder Listen."""
    f = lambda y, i: y[i] if isinstance(y, list) else y
    for i in range(len(p) - 1): (a, b), (c, d) = p[i], p[i + 1]; viereck(t, (a, f(y0, i), b), (c, f(y0, i + 1), d), (c, f(y1, i + 1), d), (a, f(y1, i), b))


UEBERGANG = (1.3, 1.15, 1.3, 2.2)      # Dach der Übergänge: Höhe über der Linie der Stufen, über der obersten Reihe, Maß der Ausrundungen, Anstieg zum Turm hin


def uebergang(s):
    """Rand des Übergangs zwischen Tribüne s und Turm als (Tiefe d, Abstand vom Ende der Tribüne), von vorn nach hinten."""
    b = TURM[0] / 2; E = lambda w, n: ecke(w, n); Q = 12
    if s == "Wasser":
        zi = HINTEN_WASSER; x, z = E(-b, TURM[2]); u, d = x - VX, -VZ - z; c = u - (zi - d)
        return [(-VZ - z, x - VX) for x, z in (E(-b, TURM[1]), E(-b, TURM[2]))] + [((1 - q) ** 2 * d + 2 * q * (1 - q) * zi + q * q * zi, (1 - q) ** 2 * u + 2 * q * (1 - q) * c) for q in (i / Q for i in range(1, Q + 1))]
    r = TURM_RADIUS[1]; a0 = [E(b - r + r * math.cos(math.radians(45) * i / 4), TURM[2] - r + r * math.sin(math.radians(45) * i / 4)) for i in range(5)]; p0, p3 = a0[-1], (VX + HINTEN, -VZ)
    a = [((1 - q) ** 3 * p0[0] + 3 * q * (1 - q) ** 2 * p0[0] + 3 * q * q * (1 - q) * p3[0] + q ** 3 * p3[0], (1 - q) * p0[1] + q * p3[1]) for q in (i / Q for i in range(1, Q + 1))]
    return [(x - VX, -VZ - z) for x, z in [E(b, TURM[1]), *a0, *a]]


def uebergang_dach(s, d, u):
    """Höhe des Daches: parallel zur Neigung der Tribüne, oben und unten ausgerundet, zum Turm hin sanft ansteigend."""
    q = RAENGE[s][-1]; st = q["H"][1] - q["H"][0]; h = q["H"][0] + (d - q["d"]) * st / q["tief"] + UEBERGANG[0]; weich = lambda a, b, r: (a + b + math.sqrt((a - b) ** 2 + r * r)) / 2
    h = weich(h, LOGEN_DECKE + .3 if s == "Wasser" else UMLAUF[1] + 3.4, UEBERGANG[2]); h = -weich(-h, -(q["H"][-1] + UEBERGANG[1] + .2), UEBERGANG[2])
    b = zwischen(UEBERGANG_RAND[s], d); k = min(1, u / b) if b > 1e-6 else 0
    return h + min(UEBERGANG[3], .2 * b) * k * k * (3 - 2 * k)


def turm_anschluss(w, n, sx):
    """Höhe, in der das Dach des Übergangs an die Seite des Turms stößt."""
    s = "Wasser" if w < 0 else "Ost" if sx > 0 else "West"; k = math.sqrt(.5)
    return uebergang_dach(s, (n + TURM[0] / 2) * k, 99)


def turm(sx):
    """Schlanker Glasturm mit gerundeten Ecken; die Videowand sitzt auf halber Höhe in der Seite zum Spielfeld."""
    g = "Turm " + ("rechts" if sx > 0 else "links"); zuf = random.Random(5); S = STRASSE; ring = lambda r=0.0: [ecke(w, n, sx) for w, n in turm_form(r) + turm_form(r)[:1]]; form = turm_form(); T = ring(); dach = [turm_dach(n) for _, n in form + form[:1]]
    gl, ws, pr, led = teil(g, "glas"), teil(g, "weiss"), teil(g, "profil"), teil(g, "led")
    for i in range(len(T) - 1):                         # an den Seiten schließen unten die Verbindungen zu den Tribünen an
        seite = abs(form[i][0] - (form + form[:1])[i + 1][0]) < .01; m = 14 if seite else 1
        for k in range(m):
            (w0, n0), (w1, n1) = (tuple(a + (b - a) * q / m for a, b in zip(form[i], (form + form[:1])[i + 1])) for q in (k, k + 1)); wand(gl, [ecke(w0, n0, sx), ecke(w1, n1, sx)], [turm_anschluss(w, n, sx) - .1 for w, n in ((w0, n0), (w1, n1))] if seite else S, [turm_dach(n0), turm_dach(n1)])
    for i in range(len(T) - 1):                         # schlanke Profile, auf den langen Seiten zusätzlich alle 1,6 m
        l = math.dist(T[i], T[i + 1]); m = max(1, round(l / 1.6))
        for k in range(m):
            if l < 1.2 and i % 2: continue
            x, z, y = (a + (b - a) * k / m for a, b in ((T[i][0], T[i + 1][0]), (T[i][1], T[i + 1][1]), (dach[i], dach[i + 1]))); (w0, n0), (w1, n1) = form[i], (form + form[:1])[i + 1]; stab(pr, (x, turm_anschluss(w0, n0 + (n1 - n0) * k / m, sx) if l > 12 else S, z), (x, y, z), .11)
    A, B, C = ring(.32), ring(.34), ring(-.25)
    for y in TURM_BODEN:                                # Deckenkanten als weiße Bänder mit LED-Leiste
        wand(ws, A, y - .42, y + .05); wand(led, B, y - .24, y - .10); vieleck(ws, A[:-1], y - .42); vieleck(teil(g, "boden"), A[:-1], y + .05); wand(teil(g, "stahl"), C, y + 1.02, y + 1.07)
    wand(ws, A, [v - .5 for v in dach], [v + .25 for v in dach]); wand(led, B, [v - .28 for v in dach], [v - .10 for v in dach]); nn = {ecke(w, n, sx): turm_dach(n) for w, n in turm_form(.32)}
    t = teil(g, "zink"); m = ecke(0, (TURM[1] + TURM[2]) / 2, sx); o = len(t[0]); t[0].append((m[0], sum(TURM_DACH) / 2, m[1])); t[0].extend((x, nn[(x, z)], z) for x, z in A[:-1]); k = len(A) - 1; t[1].extend((o, o + 1 + i, o + 1 + (i + 1) % k) for i in range(k))
    kern = [ecke(w, n, sx) for w, n in ((-3.2, 20), (3.2, 20), (3.2, 28), (-3.2, 28), (-3.2, 20))]; wand(teil(g, "stein_b"), kern, S, TURM_DACH[0] - .3)
    # Videowand, dahinter die Technik; die beiden Geschosse sehen nur zum Wasser
    b, n = TURM_BILD[2] / 2, TURM[1] - .75; r = [ecke(w, k, sx) for w, k in ((-b - .25, n), (b + .25, n), (b + .25, n + 1.6), (-b - .25, n + 1.6), (-b - .25, n))]; wand(teil(g, "schwarz"), r, BILD_Y[0] - .25, BILD_Y[1] + .25)
    for y in (BILD_Y[0] - .25, BILD_Y[1] + .25): vieleck(teil(g, "schwarz"), r[:-1], y)
    # Räume: Licht, Tische und Menschen vorn und hinten
    for j, y in enumerate(TURM_BODEN):
        zu = TURM_BILD[0] <= j < sum(TURM_BILD[:2])
        for n, vorn in ((TURM[1] + 1.2, True), (TURM[2] - 1.6, False)):
            if vorn and zu: continue
            for w in (-5, 0, 5) if vorn else (-3, 0, 3):
                q = n + (2.4 if vorn else -2.4); x, z = ecke(w, q, sx); stab(teil(g, "licht"), (x - 1, y + 3.3, z), (x + 1, y + 3.3, z), .14)


SCHILDER = []     # Text, x, y, z, Breite, Höhe; alle zum Wasser
RAUM = (("Fanshop", "shop"), ("Bar", "bar"), ("Restaurant", "tische"), ("Café", "tische"), ("Shop", "shop"))
BUDEN = ("Grill", "Pommes", "Fisch", "Eis")


def uferbogen(sx, rand=0.0, n=14):
    """Bogen, in dem die Glasfront an ihrem Ende in die Stirnseite des Turms übergeht; liefert auch sein gerades Stück XG."""
    k = math.sqrt(.5); ziel = TURM[2] - (HINTEN_WASSER + WASSERFRONT) / k; xc = VX + (TURM[2] + ziel) * k; l = -TURM[0] / 2 - ziel; R = l / math.tan(math.pi / 8); xg = xc - l; z0 = -(VZ + HINTEN_WASSER + WASSERFRONT)
    return [(sx * (xg + (R + rand) * math.sin(w)), z0 + R - (R + rand) * math.cos(w)) for w in (math.pi / 4 * i / n for i in range(n + 1))]


XG = uferbogen(1)[0][0]


def zwischen(p, x):
    """z auf dem Linienzug p (nach x geordnet) an der Stelle x."""
    for (a, b), (c, d) in zip(p, p[1:]):
        if a - 1e-9 <= x <= c + 1e-9: return b + (d - b) * (x - a) / max(1e-9, c - a)
    return p[-1][1] if x > p[-1][0] else p[0][1]


def eckdeck(t, sx, y, vorn, innen, x0, x1, loecher=()):
    """Boden zwischen zwei Linienzügen, gebaut aus schmalen Streifen; rechts gerechnet, mit sx gespiegelt."""
    xs = sorted({x0, x1, VX} | {x0 + (x1 - x0) * i / 24 for i in range(25)} | {v for l in loecher for v in l[:2]})
    for a, b in zip(xs, xs[1:]):
        if a < x0 or b > x1 or b - a < 1e-6: continue
        e = 1e-6; (z0, z1), (w0, w1) = ((zwischen(p, a + e), zwischen(p, b - e)) for p in (vorn, innen)); loch = next((l for l in loecher if l[0] <= (a + b) / 2 <= l[1]), None)
        for (p, q), (u, v) in ([((z0, z1), (loch[2],) * 2), ((loch[3],) * 2, (w0, w1))] if loch else [((z0, z1), (w0, w1))]): viereck(t, (sx * a, y, p), (sx * b, y, q), (sx * b, y, v), (sx * a, y, u))


UEBERGANG_RAND = {s: uebergang(s) for s in ("Wasser", "Ost", "West")}


def verbindungen(sx):
    """Verglaste Gebäudeteile, die jeden Turm links und rechts mit den Tribünen verbinden, mit Böden auf Höhe der Umläufe."""
    g = "Turm " + ("rechts" if sx > 0 else "links"); T = lambda f: teil(g, f); S, y1, y2 = STRASSE, UMLAUF[1], UMLAUF[2]; y3 = UMLAEUFE["Wasser"][3]; E = lambda w, n: ecke(w, n); zi = -(VZ + HINTEN_WASSER); b = TURM[0] / 2; r = TURM_RADIUS[1]; zuf = random.Random(12)
    # zum Wasser: hinter der Glasfront, die Rückwand läuft im Bogen in die Stirnseite des Turms
    ziel = E(-b, TURM[2]); c = (ziel[0] - (ziel[1] - zi), zi); rueck = [((1 - q) ** 2 * VX + 2 * q * (1 - q) * c[0] + q * q * ziel[0], (1 - q) ** 2 * zi + 2 * q * (1 - q) * c[1] + q * q * ziel[1]) for q in (i / 10 for i in range(11))]
    vorn = uferbogen(1); innen = [(XG, zi), (VX - 1e-4, zi), (VX, E(-b, TURM[1])[1]), E(-b, TURM[1]), ziel]; treppe = (VX + 1.5, VX + 13.0, zi + 1.6, zi + 4.0)
    for y in (y1, y2):
        eckdeck(T("boden"), sx, y, vorn, innen, XG, ziel[0], [treppe] if y == y1 else ()); eckdeck(T("weiss"), sx, y - .38, vorn, innen, XG, ziel[0], [treppe] if y == y1 else ())
    m = lambda p: [(sx * x, z) for x, z in p]
    H = lambda s, p: uebergang_dach(s, -VZ - p[1] if s == "Wasser" else p[0] - VX, p[0] - VX if s == "Wasser" else -VZ - p[1])
    oben = [H("Wasser", p) for p in rueck]; wand(T("glas"), m(rueck), y2, oben)
    for (x, z), h in list(zip(m(rueck), oben))[::2]: stab(T("profil"), (x, y2, z), (x, h, z), .12)
    p = [(VX, E(-b, TURM[1])[1]), E(-b, TURM[1])]; wand(T("glas"), m(p), 0, [H("Wasser", q) for q in p])
    q = 32                                             # Treppe vom Ufer ins Obergeschoss, ohne Karte offen
    for i in range(math.ceil((y1 - S) / .18)):
        n = math.ceil((y1 - S) / .18); h = S + (y1 - S) * (i + 1) / n; u0, u1 = (treppe[0] + (treppe[1] - treppe[0]) * v / n for v in (i, i + 1)); kasten(T("treppe"), sx * u0, sx * u1, h - .3, h, treppe[2], treppe[3])
    for z in treppe[2:]: viereck(T("gelaender"), (sx * treppe[0], S, z), (sx * treppe[1], y1, z), (sx * treppe[1], y1 + 1, z), (sx * treppe[0], S + 1, z)); viereck(T("gelaender"), (sx * treppe[0], y1, z), (sx * treppe[1], y1, z), (sx * treppe[1], y1 + 1.1, z), (sx * treppe[0], y1 + 1.1, z))
    # zur Ost- oder Westtribüne: Außenwand vom gerundeten Turm in die Rückseite der Tribüne
    f = math.radians(45); a0 = [E(b - r + r * math.cos(f * i / 4), TURM[2] - r + r * math.sin(f * i / 4)) for i in range(5)]; p0, p3 = a0[-1], (VX + HINTEN, -VZ); aussen = [((1 - q) ** 3 * p0[0] + 3 * q * (1 - q) ** 2 * p0[0] + 3 * q * q * (1 - q) * p3[0] + q ** 3 * p3[0], (1 - q) * p0[1] + q * p3[1]) for q in (i / 8 for i in range(9))]
    form = [E(b, TURM[1] + 1), *a0, *aussen[1:], (VX + 13.4, -VZ)]; ty = UMLAEUFE["Ost" if sx > 0 else "West"]
    seite = "Ost" if sx > 0 else "West"; oben2 = [H(seite, p) for p in aussen]
    for f_, d in (("boden", 0), ("weiss", -.38)): vieleck(T(f_), m(form), lambda x, z: (ty[1] if z > -VZ - .01 else y1) + d)
    wand(T("glas"), m(aussen), S + 3.2, oben2); p = [(VX + 13.4, -VZ), E(b, TURM[1])]; wand(T("glas"), m(p), 0, [H(seite, q) for q in p])
    for (x, z), h in list(zip(m(aussen), oben2))[::2]: stab(T("profil"), (x, S, z), (x, h, z), .12)
    # Dächer aus Glas, parallel zur Neigung der Tribünen; die Böden darunter enden, wo die Kopfhöhe nicht mehr reicht
    for s in ("Wasser", seite):
        rand = UEBERGANG_RAND[s]; d0, d1 = rand[0][0], rand[-1][0]; ds = [d0 + (d1 - d0) * i / 30 for i in range(30)] + [d1 - .25, d1 - .08, d1]; nu = 10; G = lambda d, k: (d, k * zwischen(rand, d))
        def O(q, dy=0.0): d, u = q; x, z = (VX + u, -VZ - d) if s == "Wasser" else (VX + d, -VZ - u); return sx * x, uebergang_dach(s, d, u) + dy, z
        for a, c in zip(ds, ds[1:]):
            for i in range(nu): viereck(T("glas"), *[O(G(d, k)) for d, k in ((a, i / nu), (c, i / nu), (c, (i + 1) / nu), (a, (i + 1) / nu))])
            for k in (0, 1): p, q = O(G(a, k)), O(G(c, k)); viereck(T("weiss"), (p[0], p[1] - .5, p[2]), (q[0], q[1] - .5, q[2]), (q[0], q[1] + .1, q[2]), (p[0], p[1] + .1, p[2])); stab(T("weiss"), (p[0], p[1] + .1, p[2]), (q[0], q[1] + .1, q[2]), .22); stab(T("led"), (p[0], p[1] + .24, p[2]), (q[0], q[1] + .24, q[2]), .09)
            for k in (.25, .5, .75): stab(T("weiss"), O(G(a, k), -.06), O(G(c, k), -.06), .13)
            p, q = O(G(a, 0), -.5), O(G(c, 0), -.5); viereck(T("glas"), p, q, (q[0], q[1] - 1.5, q[2]), (p[0], p[1] - 1.5, p[2]))      # Glas bis hinunter auf die Wange der Tribüne
        for d in ds[0:30:3]:
            for i in range(nu): stab(T("weiss"), O(G(d, i / nu), -.08), O(G(d, (i + 1) / nu), -.08), .16)
        y = y3 if s == "Wasser" else y2; yt = y3 if s == "Wasser" else ty[2]; f0 = next(d0 + i * .1 for i in range(400) if uebergang_dach(s, d0 + i * .1, 0) >= y + 2.35); fs = [f0 + (d1 - f0) * i / 24 for i in range(25)]
        def B_(d, k, h): x, _, z = O(G(d, k)); return x, h + (yt - y) * (1 - k), z
        for a, c in zip(fs, fs[1:]):
            for f_, dy in (("boden", 0), ("weiss", -.38)): viereck(T(f_), B_(a, 0, y + dy), B_(c, 0, y + dy), B_(c, 1, y + dy), B_(a, 1, y + dy))
        viereck(T("gelaender"), B_(f0, 0, y), B_(f0, 1, y), B_(f0, 1, y + 1.1), B_(f0, 0, y + 1.1)); viereck(T("weiss"), B_(f0, 0, y - .38), B_(f0, 1, y - .38), B_(f0, 1, y), B_(f0, 0, y)); stab(T("stahl"), B_(f0, 0, y + 1.1), B_(f0, 1, y + 1.1), .06)
    B = [(x + .3, z) for x, z in aussen]; B2 = [(x + .33, z) for x, z in aussen]; R = [(x + .2, z - .25) for x, z in rueck]; R2 = [(x + .22, z - .28) for x, z in rueck]
    for y in (y1, y2, y3): wand(T("weiss"), m(B), y - .42, y + .05); wand(T("led"), m(B2), y - .24, y - .10)
    for y in (y3,): wand(T("weiss"), m(R), y - .42, y + .05); wand(T("led"), m(R2), y - .24, y - .10)
    for y in (y1, y2, y3):
        for _ in range(5): MENSCHEN.append((sx * zuf.uniform(VX + 5, VX + 13), y, zuf.uniform(zi + 5.5, zi + 9), zuf.uniform(-3, 3)))
        if y < y3:
            for _ in range(4): MENSCHEN.append((sx * zuf.uniform(VX + 19, VX + 25), y, -VZ - zuf.uniform(1, 7), zuf.uniform(-3, 3)))


def turmfuss(sx):
    """Übergang zum Spielfeld hin: Ein Glasdach schließt die Ecke vor dem Turm und fällt mit den Unterrängen bis zur ersten Reihe ab; Balustraden und LED-Leisten laufen im Bogen in den Turm."""
    g = "Turm " + ("rechts" if sx > 0 else "links"); T = lambda f: teil(g, f); k = math.sqrt(.5); b = TURM[0] / 2; n0 = TURM[1]; D = (n0 + b) * k; seite = "Ost" if sx > 0 else "West"; glatt = lambda v: v * v * (3 - 2 * v)
    pos = lambda s, d, u, y: (sx * (VX + u), y, -VZ - d) if s == "Wasser" else (sx * (VX + d), y, -VZ - u)
    def linie(s, d):                                   # Höhe über der Linie der Stufen
        q = RAENGE[s][0]; v = d / q["tief"]; i = min(int(v), len(q["H"]) - 2); return q["H"][i] + (q["H"][i + 1] - q["H"][i]) * (v - i) + UEBERGANG[1]
    def rand(f):                                       # Abstand der Turmfront von der Ecke der Tribünen, f = 0 an der Stirnseite
        c, s = math.cos(f), math.sin(f); return min(2 * n0 * k / (c + s), D / max(c, s))
    def O(v, f, dy=0.0):
        r = D * v * (1 - v) + rand(f) * v * v; q = glatt(f / (math.pi / 2)); return pos("Ost", r * math.cos(f), r * math.sin(f), linie(seite, D * v) * (1 - q) + linie("Wasser", D * v) * q + dy)
    nv, nf = 16, 24; F = [math.pi / 2 * i / nf for i in range(nf + 1)]; V = [i / nv for i in range(nv + 1)]
    for v0, v1 in zip(V, V[1:]):
        for f0, f1 in zip(F, F[1:]): viereck(T("glas"), O(v0, f0), O(v1, f0), O(v1, f1), O(v0, f1))
        for i in (0, nf):
            p, q = O(v0, F[i]), O(v1, F[i]); viereck(T("weiss"), (p[0], p[1] - .6, p[2]), (q[0], q[1] - .6, q[2]), (q[0], q[1] + .1, q[2]), (p[0], p[1] + .1, p[2])); stab(T("weiss"), (p[0], p[1] + .1, p[2]), (q[0], q[1] + .1, q[2]), .22); stab(T("led"), (p[0], p[1] + .24, p[2]), (q[0], q[1] + .24, q[2]), .09)
        for i in range(4, nf, 4): v0 >= .12 and stab(T("weiss"), O(v0, F[i], -.06), O(v1, F[i], -.06), .13)
    for v in V[2:-1:2]: [stab(T("weiss"), O(v, a, -.08), O(v, c, -.08), .14) for a, c in zip(F, F[1:])]
    for a, c in zip(F, F[1:]): stab(T("weiss"), O(1, a), O(1, c), .3); stab(T("led"), O(1, a, .19), O(1, c, .19), .09)
    p = O(0, 0); stab(T("weiss"), (p[0], 0, p[2]), p, .3)
    # Bänder: von den Balustraden der Tribünen im Bogen auf die Geschossdecken in der Front des Turms
    def band(s, d0, y0, y1):
        n1 = n0 - .55; m = 18; E = lambda w: ((n1 + w) * k, (n1 - w) * k); a, e, c2 = (d0 - .12, -.3), E(.6), E(5.2); c1 = (d0 - .12, max(.8, 2 * n1 * k - d0) * .8); P_ = []
        for i in range(m + 1): q = i / m; d, u = (sum(w * z[j] for w, z in zip(((1 - q) ** 3, 3 * q * (1 - q) ** 2, 3 * q * q * (1 - q), q ** 3), (a, c1, c2, e))) for j in (0, 1)); P_.append((d, u, y0 + (y1 - .17 - y0) * glatt(q)))
        for p, q in zip(P_, P_[1:]):
            A, B = pos(s, *p), pos(s, *q); stab(T("weiss"), A, B, .42); l = math.hypot(q[0] - p[0], q[1] - p[1]); nd, nu = -(q[1] - p[1]) / l * .2, (q[0] - p[0]) / l * .2; stab(T("led"), pos(s, p[0] + nd, p[1] + nu, p[2]), pos(s, q[0] + nd, q[1] + nu, q[2]), .12)
        return [pos(s, *p) for p in P_]
    y1, y2, y3 = UMLAUF[1], UMLAUF[2], TURM_BODEN[2]; dg = LOGEN[2] + LOGEN[1] * LOGEN[3]
    paare = [(band("Wasser", dg - .9, LOGEN_DECKE - .13, y3), band("Wasser", LOGEN[2] - .2, HL[0] - .07, y2)), (None, band("Wasser", LOGEN[2] - .2, HL[0] - .45, y1))]
    if seite == "Ost": paare.append((band("Ost", OBEN[2] - .2, HO[0] + .13, y2), band("Ost", OBEN[2] - .2, HO[0] - .84, y1)))
    for o, u in paare:
        if o: [viereck(T("glas"), a, c, d, e) for a, c, d, e in zip(u, u[1:], o[1:], o)]


def logen():
    """Zwischenrang der Wassertribüne: Balkon mit Sesseln, dahinter die VIP-Logen, dahinter das Foyer."""
    g = "Logen"; T = lambda f: teil(g, f); s = "Wasser"; n, reihen, d0, tr, br, tief = LOGEN; A, B = TRIB[s]; l = (B - A) / n; dg = d0 + reihen * tr; y = LOGE_Y; o = LOGEN_DECKE; ziel = SITZE.setdefault((s, "vip"), []); zuf = random.Random(6)
    quader(T("beton"), s, A, B, d0 - .18, d0, HL[0] - .5, HL[0] + .3); anzeige(s, d0, HL[0] - .5, HL[0] + .3); platte(T("gelaender"), s, A, B, d0 - .09, HL[0] + .3, d0 - .09, HL[0] + 1.0); quader(T("stahl"), s, A, B, d0 - .12, d0 - .06, HL[0] + .98, HL[0] + 1.03)
    for i, h in enumerate(HL): quader(T("stufe"), s, A, B, d0 + i * tr, d0 + (i + 1) * tr, HL[0] - .4, h)
    quader(T("boden"), s, A, B, dg, dg + tief, y - .3, y); quader(T("weiss"), s, A, B, dg - .9, dg + tief, o - .25, o); quader(T("led"), s, A, B, dg - .95, dg - .9, o - .2, o - .06); quader(T("weiss"), s, A, B, dg - .12, dg, y - .57, y)
    for k in range(n + 1):
        u = A + l * k; quader(T("stein_b"), s, u - .08, u + .08, dg, dg + tief, y, o - .25)
        for i, h in enumerate(HL): platte_u = [P(s, u, d0 + (i + q) * tr) for q in (0, 1)]; viereck(T("gelaender"), *[(p[0], v, p[1]) for p, v in zip((platte_u[0], platte_u[1], platte_u[1], platte_u[0]), (h, h, h + 1.1, h + 1.1))])
    for k in range(n):
        u = A + l * k; m = u + l / 2; platte(T("glas"), s, u, u + l - 1.2, dg, y, dg, o - .25); quader(T("profil"), s, u + l - 1.25, u + l - 1.17, dg - .04, dg + .04, y, o - .25); quader(T("profil"), s, u, u + l, dg - .05, dg + .05, y + 2.25, y + 2.31)
        for i, h in enumerate(HL):                     # Sessel; auf der Seite der Tür bleiben die Stufen frei
            p = int((l - 1.2 - .15) / br)
            for q in range(p): x, z = P(s, u + .15 + br * (q + .5), d0 + (i + .62) * tr); ziel.append((x, h, z, BLICK[s]))
            for q in range(3): quader(T("treppe"), s, u + l - 1.1, u + l - .15, d0 + (i + 1) * tr - (3 - q) * .28, d0 + (i + 1) * tr, h, h + .19 * (q + 1))
        platte(T("stein_b"), s, u, m - .55, dg + tief, y, dg + tief, o); platte(T("stein_b"), s, m + .55, u + l, dg + tief, y, dg + tief, o); platte(T("stein_b"), s, m - .55, m + .55, dg + tief, y + 2.2, dg + tief, o)
        quader(T("moebel"), s, u + .5, u + 2.6, dg + 4.5, dg + 5.1, y, y + 1.05); quader(T("licht"), s, u + .7, u + l - .7, dg + 2.6, dg + 2.72, o - .33, o - .25); quader(T("bank"), s, u + .3, u + .95, dg + 1.6, dg + 3.8, y, y + .45); quader(T("bank"), s, u + .3, u + .5, dg + 1.6, dg + 3.8, y + .45, y + .85); quader(T("schirm"), s, u + 1.4, u + 2.1, dg + 2.2, dg + 3.2, y + .38, y + .44)
        quader(T("bild"), s, u + l - .16, u + l - .1, dg + 2.0, dg + 3.4, y + 1.2, y + 2.0)
        for _ in range(3):
            if zuf.random() < .8: x, z = P(s, u + zuf.uniform(1.2, l - 1), dg + zuf.uniform(.8, 4)); MENSCHEN.append((x, y, z, zuf.uniform(-.6, .6)))
    f0, f1 = dg + tief, HINTEN_WASSER - 5.4                # Foyer mit Bars, auf einer Ebene mit Terrasse und Türmen
    quader(T("boden"), s, A, B, f0, f1, y, y + .02)
    for u in (-30.5, 0, 30.5): quader(T("moebel"), s, u - 5, u + 5, f0 + 2.6, f0 + 3.3, y, y + 1.1); quader(T("schirm"), s, u - 5.1, u + 5.1, f0 + 2.5, f0 + 3.4, y + 1.1, y + 1.16); quader(T("laden"), s, u - 5, u + 5, f0 + .1, f0 + .2, y + 1.2, y + 2.5)
    quader(T("licht"), s, A + 1, B - 1, f0 + 5, f0 + 5.15, UMLAEUFE[s][3] - .42, UMLAEUFE[s][3] - .32)
    for _ in range(26): x, z = P(s, zuf.uniform(A + 2, B - 2), zuf.uniform(f0 + 3.8, f1)); MENSCHEN.append((x, y, z, zuf.uniform(-3, 3)))


def wasserfront():
    """Glasfront in gleicher Höhe von Turm zu Turm: unten Buden, Bars und Shops, oben Restaurant, darauf eine Terrasse. Liegt vor der Kontrolle und ist immer offen."""
    g = "Wasserfront"; S, y1, y2 = STRASSE, UMLAUF[1], UMLAUF[2]; X = XG; zi = -(VZ + HINTEN_WASSER); za = zi - WASSERFRONT; zuf = random.Random(8); T = lambda f: teil(g, f)
    loch = treppenloch("Wasser"); auf = [q for a, b in loch for q in ((a, a + 4.2), (b - 4.2, b))]
    for y, f in ((y1, "boden"), (y2, "umlauf")): kasten(T("weiss"), -X, X, y - .38, y - .02, za, zi); viereck(T(f), (-X, y, za), (X, y, za), (X, y, zi), (-X, y, zi))
    # Deckenkanten und LED laufen in einem Zug von Turm zu Turm, auf Höhe der Turmgeschosse
    linie = lambda q: uferbogen(-1, q)[::-1] + uferbogen(1, q)
    for y in (y1, y2): wand(T("weiss"), linie(.32), y - .42, y + .05); wand(T("led"), linie(.34), y - .24, y - .10); vieleck(T("weiss"), [(-X, za - .32), (X, za - .32), (X, za), (-X, za)], y + .05)
    wand(T("gelaender"), linie(-.05), y2, y2 + 1.1); wand(T("stahl"), linie(-.05), y2 + 1.08, y2 + 1.14)
    for sx in (-1, 1):                                  # gebogene Enden: gleiches Glas, gleiche Teilung
        p = uferbogen(sx); wand(T("glas"), p[:-3], S, y2 - .4); wand(T("glas"), p[-4:-1], S + 3.2, y1 - .4); wand(T("glas"), p[-4:-1], y1, y2 - .4); wand(T("glas"), p[-2:], S, y2 - .4)
        for i, (x, z) in enumerate(p[1:]): stab(T("profil"), (x, S + (3.2 if i in (10, 11) and i == 11 else 0), z), (x, y2 - .4, z), .12)
        for x, z in uferbogen(sx, .12)[3::4]: stab(T("led"), (x, S + .1, z), (x, y2 - .4, z), .1)
    # Glas: unten vor den Durchgängen offen
    offen = sorted(auf); k = -X
    for a, b in offen: viereck(T("glas"), (k, S, za), (a, S, za), (a, y1 - .4, za), (k, y1 - .4, za)); viereck(T("glas"), (a, S + 3.2, za), (b, S + 3.2, za), (b, y1 - .4, za), (a, y1 - .4, za)); kasten(T("profil"), a, b, S + 3.1, S + 3.25, za - .08, za + .08); k = b
    viereck(T("glas"), (k, S, za), (X, S, za), (X, y1 - .4, za), (k, y1 - .4, za)); viereck(T("glas"), (-X, y1, za), (X, y1, za), (X, y2 - .4, za), (-X, y2 - .4, za))
    n = round(2 * X / 2.6)
    for i in range(n + 1):
        x = -X + 2 * X * i / n
        if any(a + .2 < x < b - .2 for a, b in offen): kasten(T("profil"), x - .05, x + .05, S + 3.2, y2 - .4, za - .1, za + .1, "uo"); continue
        kasten(T("profil"), x - .05, x + .05, S, y2 - .4, za - .1, za + .1, "uo")
        if i % 4 == 0: kasten(T("led"), x - .06, x + .06, S + .1, y2 - .4, za - .17, za - .1, "uo")
    # Darüber Glas vor der Rückseite der Tribüne bis zur Oberkante
    o = OBERKANTE_WASSER + 1.15; viereck(T("glas"), (-VX, y2, zi - .1), (VX, y2, zi - .1), (VX, o, zi - .1), (-VX, o, zi - .1)); n = round(2 * VX / 2.6)
    for i in range(n + 1): x = -VX + 2 * VX * i / n; kasten(T("profil"), x - .05, x + .05, y2, o, zi - .2, zi - .05, "uo")
    kasten(T("led"), -VX, VX, o - .02, o + .18, zi - .24, zi - .08); kasten(T("led"), -VX, VX, UMLAEUFE["Wasser"][3] - .24, UMLAEUFE["Wasser"][3] - .10, zi - .24, zi - .14)
    # Räume im Erdgeschoss: zwischen den Treppenanlagen reichen sie tief unter die Tribüne
    ks = [-VX] + [v for a in loch for v in a] + [VX]; tief = -(VZ + 18.6); raeume = [(ks[2 * i], ks[2 * i + 1]) for i in range(len(loch) + 1)]
    def einrichten(art, a, b, z0, z1):
        if z1 == tief and abs(a) == VX: a += 2.65         # Flur zum Aufzug
        if z1 == tief and abs(b) == VX: b -= 2.65
        kasten(T("licht"), a + .6, b - .6, S + 4.3, S + 4.4, (z0 + z1) / 2 - .1, (z0 + z1) / 2 + .1); kasten(T("licht"), a + .6, b - .6, S + 4.3, S + 4.4, z0 + 2, z0 + 2.2)
        if art == "shop":
            for x in range(int(a) + 2, int(b) - 1, 3):
                for z in range(int(z0) + 2, int(z1) - 1, 3): kasten(T("schirm"), x - .9, x + .9, S, S + .5, z - .4, z + .4); kasten(T(zuf.choice(("ware", "ware_b", "schirm"))), x - .8, x + .8, S + .5, S + 1.3, z - .3, z + .3)
            for i in range(int(b - a - 1)): kasten(T(zuf.choice(("ware", "ware_b", "weiss"))), a + .6 + i, a + 1.4 + i, S + 1.4, S + 2.5, z1 - .5, z1 - .3)
        else:
            kasten(T("moebel"), a + 1.5, b - 1.5, S, S + 1.15, z1 - 3.0, z1 - 2.3); kasten(T("schirm"), a + 1.4, b - 1.4, S + 1.15, S + 1.22, z1 - 3.1, z1 - 2.2); kasten(T("laden"), a + 1.5, b - 1.5, S + 1.2, S + 2.6, z1 - .5, z1 - .4)
            for x in range(int(a) + 2, int(b) - 1, 3):
                for z in range(int(z0) + 2, int(z1) - 4, 3): setze("Tisch", x, S, z)
        for _ in range(int((b - a) * (z1 - z0) / 22)): MENSCHEN.append((zuf.uniform(a + 1, b - 1), S, zuf.uniform(z0 + .8, z1 - 3.6), zuf.uniform(-3, 3)))
    for (a, b), (name, art) in zip(raeume, RAUM):
        for x in (a, b): kasten(T("stein_b"), x - .1, x + .1, S, y1 - .4, za + .3, tief)
        ta, tb = a + (2.65 if a == -VX else 0), b - (2.65 if b == VX else 0); viereck(T("stein_b"), (ta, S, tief), (tb, S, tief), (tb, y1 - .4, tief), (ta, y1 - .4, tief)); viereck(T("boden"), (a, S + .02, za), (b, S + .02, za), (b, S + .02, tief), (a, S + .02, tief)); viereck(T("weiss"), (a, y1 - .42, za), (b, y1 - .42, za), (b, y1 - .42, tief), (a, y1 - .42, tief))
        einrichten(art, a, b, za + (.8 if max(abs(a), abs(b)) > X else 0), tief); SCHILDER.append((name, (a + b) / 2, S + 4.35, za - .16, min(7.0, b - a - 1), 1.1))
    for sx, name in ((-1, "Weinbar"), (1, "Eisdiele")):  # am Bogen, vor den Türmen
        a, b = sorted((sx * 62.5, sx * 73)); einrichten("bar", a, b, za + 6.5, zi + 9.0); p, q = uferbogen(sx, .45)[4:6]; SCHILDER.append((name, (p[0] + q[0]) / 2, S + 4.35, (p[1] + q[1]) / 2, 4.6, 1.1, -sx * math.pi / 4 * 4.5 / 14)); p, q = uferbogen(sx, .45)[11:13]; SCHILDER.append(("Zum Turm", (p[0] + q[0]) / 2, S + 4.35, (p[1] + q[1]) / 2, 4.4, .9, -sx * math.pi / 4 * 11.5 / 14))
    for (a, b), name in zip(loch, BUDEN):               # je eine Bude vor den Treppenanlagen, links und rechts davon Durchgänge
        m = (a + b) / 2; kasten(T("kiosk"), m - 2.3, m + 2.3, S, S + 3.0, za + 1.0, zi - .8); kasten(T("laden"), m - 2.0, m + 2.0, S + 1.1, S + 2.4, za + .92, za + 1.0); kasten(T("moebel"), m - 2.2, m + 2.2, S + 1.0, S + 1.1, za + .5, za + 1.0); SCHILDER.append((name, m, S + 4.35, za - .16, 4.0, 1.1))
        for q in range(3): MENSCHEN.append((m - 1.4 + q * 1.3, S, za - .9 - .4 * (q % 2), 0.0))
        for x0, x1 in ((a, a + .9), (b - .9, b)):       # Tore ins Stadion, bei Spielen offen
            for i in range(7): x = x0 + (x1 - x0) * i / 6; kasten(T("eisen"), x - .025, x + .025, S, S + 2.6, zi - .03, zi + .03, "uo")
    # Obergeschoss: Restaurant und Bar, davor das ganze Glas; darüber die Terrasse
    for x in [v * 3.2 for v in range(-18, 19)]:
        if abs(x) > 60 or abs(abs(x) - 30) < 5: continue
        setze("Tisch", x, y1, za + 1.6); (x / 3.2) % 2 == 0 and setze("Tisch", x, y1, za + 4.4)
        if zuf.random() < .8: MENSCHEN.append((x + .9, y1, za + 1.5, zuf.uniform(-3, 3)))
    for sx in (-1, 1): kasten(T("moebel"), sx * 26, sx * 34, y1, y1 + 1.15, zi - 1.6, zi - 1.0); kasten(T("laden"), sx * 26, sx * 34, y1 + 1.3, y1 + 2.7, zi - .3, zi - .2)
    kasten(T("licht"), -X + 1, X - 1, y2 - .5, y2 - .4, za + 2.2, za + 2.4)
    for name, x in (("Restaurant am Wasser", 0), ("Bar", -45), ("Bar", 45)): SCHILDER.append((name, x, y1 + 3.7, za - .16, 13 if x == 0 else 5, 1.3))
    viereck(T("glas"), (-VX, y1, zi - .06), (VX, y1, zi - .06), (VX, y2 - .4, zi - .06), (-VX, y2 - .4, zi - .06))   # Trennung zum Umlauf
    for i in range(-13, 14):
        x = i * 4.2
        if i % 5: setze("Tisch", x, y2, za + 1.8); i % 2 and setze("Schirm", x, y2, za + 1.8)
        if zuf.random() < .6: MENSCHEN.append((x + 1.6, y2, za + zuf.uniform(.4, 4), zuf.uniform(-3, 3)))
    for (a, b), (_, art) in zip(raeume, RAUM):          # Tische am Uferweg
        if art != "shop":
            for x in range(int(a) + 2, int(b), 4): setze("Tisch", x, S, za - 2.0); setze("Schirm", x, S, za - 2.0)


# ---------------------------------------------------------------- Häuser im Beaux-Arts-Stil
def mteil(name, farbe):
    return MODULE.setdefault(name, {}).setdefault(farbe, ([], []))


def bogenfeld(t, w, y, r, z0, z1, n=8, breite=.28, f=1.0):
    """Steinbogen aus n Stücken; f staucht die Höhe."""
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; q = [(R * math.cos(k), y + R * math.sin(k) * f) for k, R in ((a, r), (b, r), (b, r + breite), (a, r + breite))]
        viereck(t, *[(x, h, z1) for x, h in q]); viereck(t, (q[0][0], q[0][1], z0), (q[1][0], q[1][1], z0), (q[1][0], q[1][1], z1), (q[0][0], q[0][1], z1)); viereck(t, (q[3][0], q[3][1], z0), (q[2][0], q[2][1], z0), (q[2][0], q[2][1], z1), (q[3][0], q[3][1], z1))


def bauteile():
    """Wiederholte Teile, eine Fensterachse von 3 m breit, Wand bei z = 0."""
    A = 1.5; s = lambda n: mteil(n, "stein"); K = lambda n, *a: kasten(s(n), *a, "h")
    e = STOCKWERKE[0]
    for n, inh in (("EG Laden", "laden"), ("EG Tor", None)):       # gebänderter Quaderstein mit Rundbogen
        r = 1.05 if inh else 1.3; k = 3.0 if inh else 3.1
        for i in range(8):
            y = .35 + i * .56
            for q in (-1, 1): kasten(s(n), q * A, q * (r + (.28 if y + .5 > k else 0)), y, y + .50, 0, .16, "h")
        for q in (-1, 1): kasten(s(n), q * A, q * r, 0, .33, 0, .22, "h")
        bogenfeld(s(n), 0, k, r, 0, .2); kasten(s(n), -.2, .2, k + r - .05, k + r + .55, 0, .34, "h")
        if inh:
            t = mteil(n, inh); viereck(t, (-r, .6, .03), (r, .6, .03), (r, k, .03), (-r, k, .03))
            for i in range(6): a, b = math.pi * i / 6, math.pi * (i + 1) / 6; viereck(t, (0, k, .03), (r * math.cos(a), k + r * math.sin(a), .03), (r * math.cos(b), k + r * math.sin(b), .03), (0, k, .03))
            t = mteil(n, "eisen"); kasten(t, -r, r, k - .06, k + .06, .03, .1, "h"); kasten(t, -r, r, 0, .6, 0, .08, "h")
            for x in (-.35, .35): kasten(t, x - .03, x + .03, .6, k, .03, .09, "h")
        else:                                  # durchbrochener Bogen: Zwickel schließen, damit der Durchgang rund ist
            for i in range(8):
                a, b = math.pi * i / 8, math.pi * (i + 1) / 8; viereck(s(n), (r * math.cos(a), k + r * math.sin(a), .02), (r * math.cos(b), k + r * math.sin(b), .02), (r * math.cos(b), e, .02), (r * math.cos(a), e, .02))
    K("Gurt", -A, A, -.18, .12, 0, .32); K("Gurt", -A, A, -.34, -.18, 0, .2)
    # Fenster: 1. OG mit Giebel und Balkon, 2. OG mit Segmentbogen, 3. OG gerade, 4. OG klein
    def rahmen(n, w, y0, y1, b=.16):
        for q in (-1, 1): kasten(s(n), q * w, q * (w + b), y0, y1, 0, .14, "hu")
    rahmen("Fenster 1", .72, .15, 3.05); K("Fenster 1", -1.0, 1.0, 3.05, 3.22, 0, .30); t = s("Fenster 1")
    viereck(t, (-1.05, 3.22, .3), (1.05, 3.22, .3), (0, 3.72, .3), (0, 3.72, .3))
    for q in (-1, 1): viereck(t, (q * 1.05, 3.22, 0), (q * 1.05, 3.22, .34), (0, 3.76, .34), (0, 3.76, 0))
    K("Balkon", -A, A, -.02, .14, 0, .85)
    for x in (-1.0, 1.0): K("Balkon", x - .13, x + .13, -.42, -.02, 0, .6)
    t = mteil("Balkon", "eisen"); kasten(t, -A, A, 1.02, 1.09, .76, .82); kasten(t, -A, A, .22, .27, .77, .81)
    for i in range(12): x = -A + .125 + i * .25; kasten(t, x - .018, x + .018, .14, 1.02, .775, .81, "uoh")
    rahmen("Fenster 2", .66, .35, 2.75); bogenfeld(s("Fenster 2"), 0, 2.75, .70, 0, .2, 6, .17, .45); K("Fenster 2", -.17, .17, 2.98, 3.38, 0, .3); K("Fenster 2", -.92, .92, .18, .35, 0, .26)
    rahmen("Fenster 3", .62, .45, 2.6); K("Fenster 3", -.9, .9, 2.6, 2.8, 0, .24); K("Fenster 3", -.86, .86, .3, .45, 0, .2)
    rahmen("Fenster 4", .55, .5, 2.15); K("Fenster 4", -.72, .72, 2.15, 2.28, 0, .15); K("Fenster 4", -.72, .72, .38, .5, 0, .16)
    for i, (w, y0, y1) in enumerate(((.72, .15, 3.05), (.66, .35, 2.85), (.62, .45, 2.6), (.55, .5, 2.15)), 1):
        for z, mat in (("an", "fenster_an"), ("aus", "fenster_aus")):
            n = f"Scheibe {i} {z}"; viereck(mteil(n, mat), (-w, y0, .02), (w, y0, .02), (w, y1, .02), (-w, y1, .02)); t = mteil(n, "weiss"); kasten(t, -.04, .04, y0, y1, .02, .06, "huo"); y = y0 + (y1 - y0) * .72; kasten(t, -w, w, y - .035, y + .035, .02, .06, "hlr")
    # Pilaster über zwei Geschosse, Kranzgesims mit Konsolen, Balustrade
    h = STOCKWERKE[1] + STOCKWERKE[2]; K("Pilaster", -.24, .24, .5, h - .55, 0, .16); K("Pilaster", -.32, .32, .1, .5, 0, .22); K("Pilaster", -.34, .34, h - .55, h - .32, 0, .26); K("Pilaster", -.28, .28, h - .32, h - .1, 0, .2)
    K("Gesims", -A, A, -.65, -.42, 0, .25); K("Gesims", -A, A, -.12, .10, 0, .95); K("Gesims", -A, A, .10, .24, 0, 1.08)
    for i in range(5): x = -A + .3 + i * .6; K("Gesims", x - .12, x + .12, -.42, -.12, 0, .78)
    K("Balustrade", -A, A, .24, .38, .55, .85); K("Balustrade", -A, A, .98, 1.1, .55, .85); K("Balustrade", A - .16, A + .16, .24, 1.2, .5, .9)
    for i in range(7): x = -A + .35 + i * .38; kasten(s("Balustrade"), x - .07, x + .07, .38, .98, .63, .77, "uo")
    # Gaube mit rundem Kopf
    for z, mat in (("an", "fenster_an"), ("aus", "fenster_aus")):
        n = "Gaube " + z; t = s(n)
        for q in (-1, 1): kasten(t, q * .55, q * .82, .9, 2.55, -1.6, .12, "uh")
        K(n, -.95, .95, .72, .9, -.5, .2); bogenfeld(t, 0, 2.55, .55, -1.6, .12, 6, .27, .8); viereck(mteil(n, mat), (-.55, .9, 0), (.55, .9, 0), (.55, 2.55, 0), (-.55, 2.55, 0))
        for i in range(6): a, b = math.pi * i / 6, math.pi * (i + 1) / 6; viereck(mteil(n, mat), (0, 2.55, 0), (.55 * math.cos(a), 2.55 + .44 * math.sin(a), 0), (.55 * math.cos(b), 2.55 + .44 * math.sin(b), 0), (0, 2.55, 0))
        kasten(mteil(n, "weiss"), -.035, .035, .9, 2.95, 0, .05, "huo")
    # Straße: Baum, Laterne, Auto
    for i, (dy, r) in enumerate(((2.8, 1.5), (3.9, 2.0), (5.3, 1.45))):
        for w, f in ((0, "laub"), (.78, "laub_b")):
            c, q = math.cos(w), math.sin(w); t = mteil("Baum", f); p, d = t; k = len(p); rr = r * (.92 if w else 1)
            p += [(x * c - z * q, y, x * q + z * c) for y, s_ in ((dy, .7), (dy + .75, 1), (dy + 1.6, .62)) for x, z in ((-rr * s_, -rr * s_), (rr * s_, -rr * s_), (rr * s_, rr * s_), (-rr * s_, rr * s_))]
            for ring in (0, 4):
                for j in range(4): a, b = k + ring + j, k + ring + (j + 1) % 4; d += [(a, b, b + 4), (a, b + 4, a + 4)]
            d += [(k + 8, k + 9, k + 10), (k + 8, k + 10, k + 11), (k, k + 1, k + 2), (k, k + 2, k + 3)]
    t = mteil("Tisch", "moebel"); kasten(t, -.45, .45, .70, .76, -.45, .45); kasten(t, -.05, .05, 0, .7, -.05, .05, "uo")
    for x, z in ((-.8, 0), (.8, 0)): kasten(t, x - .2, x + .2, .40, .46, z - .2, z + .2); kasten(t, x * 1.22 - .03, x * 1.22 + .03, .46, .88, z - .2, z + .2)
    t = mteil("Schirm", "schirm"); [viereck(t, (0, 2.95, 0), (0, 2.95, 0), (a, 2.4, b), (c, 2.4, d)) for a, b, c, d in ((-1.5, -1.5, 1.5, -1.5), (1.5, -1.5, 1.5, 1.5), (1.5, 1.5, -1.5, 1.5), (-1.5, 1.5, -1.5, -1.5))]; kasten(mteil("Schirm", "stahl"), -.03, .03, 0, 2.9, -.03, .03, "uo")
    t = mteil("Parkbank", "moebel"); [kasten(t, -.9, .9, .42, .47, z, z + .13) for z in (-.22, -.05, .12)]; [kasten(t, -.9, .9, y, y + .12, -.3, -.26) for y in (.58, .76)]; [kasten(mteil("Parkbank", "eisen"), x - .03, x + .03, 0, .88, -.28, .22) for x in (-.7, .7)]
    kasten(mteil("Baum", "stamm"), -.16, .16, 0, 3.4, -.16, .16, "uo")
    t = mteil("Laterne", "eisen"); kasten(t, -.16, .16, 0, .7, -.16, .16, "u"); kasten(t, -.05, .05, .7, 4.2, -.05, .05, "uo"); kasten(t, -.7, .7, 3.75, 3.83, -.04, .04)
    for x in (-.65, .65): kasten(mteil("Laterne", "licht"), x - .16, x + .16, 3.85, 4.25, -.16, .16); kasten(t, x - .2, x + .2, 4.25, 4.33, -.2, .2)
    for f in "abc": t = mteil("Auto " + f, "auto_" + f); kasten(t, -2.1, 2.1, .3, .85, -.88, .88); kasten(mteil("Auto " + f, "fenster_aus"), -1.1, 1.2, .85, 1.42, -.76, .76); kasten(t, -.95, 1.05, 1.42, 1.47, -.72, .72); [kasten(mteil("Auto " + f, "schwarz"), x - .32, x + .32, 0, .62, -.9, .9) for x in (-1.35, 1.35)]


def setze(modul, x, y, z, w=0.0, sx=1.0):
    KNOTEN.append((modul, x, y, z, w, sx))


HAEUSER = []


def haus(mx, mz, w, breite, zuf, gruppe="Häuser", tiefe=HAUS_TIEFE, tor=False, voll=True, hinten=False, stadion=False, bus=()):
    """Haus mit Fassade durch (mx, mz); w: 0 = zur Straße (+z), 180 = −z, 90 = +x, -90 = −x."""
    c, s = round(math.cos(math.radians(w))), round(math.sin(math.radians(w))); W = lambda x, z: (mx + x * c + z * s, mz - x * s + z * c); S = STRASSE; ry = math.radians(w)
    n = round(breite / 3.0); a = breite / n; h = sum(STOCKWERKE); wand = teil(gruppe, zuf.choice(("stein_a", "stein_b", "stein_c", "stein_d"))); mitte = n // 2
    def K(t, x0, x1, y0, y1, z0, z1, ohne=""): (p, q), (r, u) = W(x0, z0), W(x1, z1); kasten(t, p, r, S + y0, S + y1, q, u, ohne)
    def M(m, x, y, z=0.0, f=a / 3.0): p, q = W(x, z); setze(m, p, S + y, q, ry, f)
    b = breite / 2; e = STOCKWERKE[0]
    portale = range((n - STADIONHAEUSER[2]) // 2, (n + STADIONHAEUSER[2]) // 2) if stadion else ()
    if stadion:                   # nur die Fassade, dahinter die offene Eingangshalle
        r = 1.3 * a / 3; k = -b
        for i in portale: m = -b + (i + .5) * a; K(wand, k, m - r, 0, e, -.45, 0, "ou"); k = m + r
        K(wand, k, b, 0, e, -.45, 0, "ou"); K(wand, -b, b, e, h, -.45, 0)
        for i in portale:
            m = -b + (i + .5) * a
            for q in (-1, 1): K(teil(gruppe, "tor"), m + q * (r - .05), m + q * r, 0, 3.0, -1.4, -.45)
    elif tor:                       # Durchgang ins Stadion durch das ganze Haus
        k = -b + (mitte + .5) * a; r = 1.3 * a / 3
        if bus: u0, u1 = -b + bus[0] * a, -b + (bus[-1] + 1) * a; K(wand, -b, u0, 0, e, -.45, 0, "ou"); K(wand, -b, -b + .1, 0, e, -tiefe, 0, "ou"); K(wand, u1, k - r, 0, e, -tiefe, 0, "ou"); K(wand, u0, u1, 4.35, e, -.45, .1); K(wand, u0 - .25, u0, 0, e, -.3, .12); K(wand, u1, u1 + .25, 0, e, -.3, .12)      # Einfahrt für den Bus
        else: K(wand, -b, k - r, 0, e, -tiefe, 0, "ou")
        K(wand, k + r, b, 0, e, -tiefe, 0, "ou"); K(wand, -b, b, e, h, -tiefe, 0); K(teil(gruppe, "licht"), k - .3, k + .3, e - .08, e - .03, -tiefe + 1, -1); K(teil(gruppe, "tor"), k - r - .02, k - r + .08, 0, 3.0, -1.6, -.2); K(teil(gruppe, "tor"), k + r - .08, k + r + .02, 0, 3.0, -1.6, -.2)
    else: K(wand, -b, b, 0, h, -tiefe, 0, "u")
    # Mansarddach
    dach = teil(gruppe, zuf.choice(("schiefer", "schiefer", "schiefer_b", "zink", "kupfer"))); y0, y1 = S + h + .2, S + h + MANSARDE - 1.0; y2 = S + h + MANSARDE; I = 1.9
    if stadion:                   # nach hinten offen: Das Dach reicht flach über die obersten Reihen
        q = [W(x, z) for z in (.3, -I, -tiefe / 2, -tiefe - .6) for x in (-b, b)]; Y = (y0, y1, y2, y1); V = lambda i, y: (q[i][0], y, q[i][1])
        for i in range(3): viereck(dach, V(2 * i, Y[i]), V(2 * i + 1, Y[i]), V(2 * i + 3, Y[i + 1]), V(2 * i + 2, Y[i + 1]))
        t = teil(gruppe, "weiss"); u = [W(x, z) for z in (-.44, -I - .3) for x in (-b, b)]; viereck(t, (u[0][0], S + h, u[0][1]), (u[1][0], S + h, u[1][1]), (u[3][0], y1 - .36, u[3][1]), (u[2][0], y1 - .36, u[2][1])); viereck(t, V(2, y1 - .35), V(3, y1 - .35), V(7, y1 - .35), V(6, y1 - .35)); viereck(t, V(6, y1 - .35), V(7, y1 - .35), V(7, y1), V(6, y1))
        for x in (-b + .25, 0, b - .25): K(teil(gruppe, "stahl"), x - .12, x + .12, h + MANSARDE - 1.75, h + MANSARDE - 1.35, -tiefe - .4, -.45)
        K(teil(gruppe, "licht"), -b + .5, b - .5, h + MANSARDE - 1.42, h + MANSARDE - 1.36, -2.0, -1.8)
        for i in range(n):        # Fenster auch von innen
            y = e
            for g in range(1, 5): p, u = W(-b + (i + .5) * a, -.45); setze(f"Scheibe {g} {'an' if zuf.random() < .3 else 'aus'}", p, S + y, u, ry + math.pi, a / 3); y += STOCKWERKE[g]
    else: q = [W(-b, .3), W(b, .3), W(b, -I), W(-b, -I), W(-b, -tiefe + I), W(b, -tiefe + I), W(b, -tiefe - .2), W(-b, -tiefe - .2), W(-b, -tiefe / 2), W(b, -tiefe / 2)]
    V = lambda i, y: (q[i][0], y, q[i][1])
    if not stadion:
        viereck(dach, V(0, y0), V(1, y0), V(2, y1), V(3, y1)); viereck(dach, V(7, y0), V(6, y0), V(5, y1), V(4, y1)); viereck(dach, V(3, y1), V(2, y1), V(9, y2), V(8, y2)); viereck(dach, V(4, y1), V(5, y1), V(9, y2), V(8, y2))
        for i, j, k, l, m in ((0, 3, 8, 4, 7), (1, 2, 9, 5, 6)):
            p, f = wand; o = len(p); p += [V(i, y0), V(j, y1), V(k, y2), V(l, y1), V(m, y0)]; f += [(o, o + 1, o + 2), (o, o + 2, o + 4), (o + 2, o + 3, o + 4)]
    for x in (-b + .1, b - 1.0): K(teil(gruppe, "kamin"), x, x + .9, h + 2.5, h + MANSARDE + 1.3, -tiefe / 2 - .9, -tiefe / 2 + .9)
    HAEUSER.append(S + h + MANSARDE)
    if not voll:                  # ferne Häuser: nur Fenster und Gesims
        for i in range(n):
            x = -b + (i + .5) * a; y = e; M("EG Laden", x, 0)
            for g in range(1, 5): M(f"Scheibe {g} {'an' if zuf.random() < .35 else 'aus'}", x, y); y += STOCKWERKE[g]
            M("Gesims", x, h); M("Gaube " + ("an" if zuf.random() < .35 else "aus"), x, h + .2, -.35)
        return
    risalit = n >= 5
    for i in range(n):
        x = -b + (i + .5) * a; y = e; i in bus or M("EG Tor" if (tor and i == mitte) or i in portale else "EG Laden", x, 0); M("Gurt", x, e)
        for g in range(1, 5):
            M(f"Fenster {g}", x, y); M(f"Scheibe {g} {'an' if zuf.random() < .4 else 'aus'}", x, y)
            if g == 1 or (g == 3 and risalit and abs(i - (n - 1) / 2) < 1.1): M("Balkon", x, y)
            y += STOCKWERKE[g]
        M("Gurt", x, e + STOCKWERKE[1] + STOCKWERKE[2]); M("Gesims", x, h); M("Balustrade", x, h); M("Gaube " + ("an" if zuf.random() < .35 else "aus"), x, h + .2, -.35)
    for i in range(n + 1):
        if zuf.random() < 2 or i in (0, n): M("Pilaster", max(-b + .3, min(b - .3, -b + i * a)), e, 0, 1)
    if hinten:                    # Rückseite zum Stadion: schlicht
        for i in range(n):
            y = e
            for g in range(1, 5): p, q = W(-b + (i + .5) * a, -tiefe); setze(f"Scheibe {g} {'an' if zuf.random() < .3 else 'aus'}", p, S + y, q, ry + math.pi, a / 3); y += STOCKWERKE[g]


def zeile(von, bis, zuf):
    """Teilt eine Strecke in Häuser von 15 bis 21 m."""
    o = []
    while bis - von > 1:
        r = bis - von; b = r if r <= 21 else zuf.choice([q for q in (15, 18, 18, 21) if r - q >= 15 or r - q == 0] or [r / 2]); o.append((von, von + b)); von += b
    return o


def halle(b):
    """Eingangshalle hinter der Fassade: Drehkreuze, Kassen, Licht. Die Umläufe schauen als Galerien hinein."""
    g = "Eingangshalle"; S = STRASSE; z0, z1 = VZ + HINTEN, FRONT - .45; T = lambda f: teil(g, f); viereck(T("boden"), (-b, S + .02, VZ + 24), (b, S + .02, VZ + 24), (b, S + .02, FRONT), (-b, S + .02, FRONT))
    n = STADIONHAEUSER[1] * 2; loch = treppenloch("Straße")
    for i in range(n + 1): x = -b + 2 * b * i / n; x = max(-b + .3, min(b - .3, x)); kasten(T("stein_b"), x - .3, x + .3, S, STRASSE + sum(STOCKWERKE) + MANSARDE - 1.7, z0 + GALERIE - .5, z0 + GALERIE - .1)
    for i in range(int(2 * b / 1.5)):                  # Drehkreuze
        x = -b + 1 + i * 1.5
        if x < b - .5: kasten(T("stahl"), x - .12, x + .12, S, S + 1.05, z0 + 1.0, z0 + 2.3); kasten(T("led"), x - .1, x + .1, S + 1.05, S + 1.09, z0 + 1.1, z0 + 2.2); kasten(T("gelaender"), x + .12, x + .7, S + .3, S + 1.0, z0 + 1.6, z0 + 1.65)
    for (_, a), (c, _) in zip(loch, loch[1:]): kasten(T("moebel"), a + 1, c - 1, S, S + 1.1, z0 - 1.6, z0 - 1.0); kasten(T("laden"), a + 1, c - 1, S + 1.4, S + 2.9, z0 - 4.6, z0 - 4.5); kasten(T("stein_b"), a + .6, c - .6, S, UMLAUF[1] - .4, z0 - 4.9, z0 - 4.6)
    for i in range(12): x = -b + 2 * b * (i + .5) / 12; kasten(T("licht"), x - .7, x + .7, 9.4, 9.65, FRONT - 1.9, FRONT - 1.5); kasten(T("eisen"), x - .02, x + .02, 9.65, 23.1, FRONT - 1.72, FRONT - 1.68, "uo")
    zuf = random.Random(4)
    for _ in range(46): MENSCHEN.append((zuf.uniform(-b + 2, b - 2), S, zuf.uniform(z0 + 2.6, FRONT - 1), zuf.uniform(-.5, .5) + math.pi))
    for y in UMLAUF[1:]:
        for _ in range(16): MENSCHEN.append((zuf.uniform(-50, 50), y, z0 + GALERIE - .6, zuf.uniform(-.6, .6)))


def stadt():
    zuf = random.Random(19); S = STRASSE; X = VX + HINTEN + .2
    # Häuserzeile des Stadions: innen mit eingebauter Tribüne, außen mit Tor zum Eckhof
    n, innen, _ = STADIONHAEUSER; b = 2 * X / n
    rundbau()
    for i in range((n - innen) // 2, n): drin = abs(i - (n - 1) / 2) < innen / 2; haus(-X + (i + .5) * b, FRONT, 0, b, zuf, "Häuser des Stadions", tor=not drin, hinten=not drin, stadion=drin, bus=(1, 2) if i == (n + innen) // 2 else ())
    halle(b * innen / 2)
    for sx in (-1, 1):
        for a, c in zeile(X if sx > 0 else X + GASSE + HAUS_TIEFE, X + 90, zuf):         # Nachbarn: rechts ohne Lücke mit Tor zur Gasse, links macht die runde Ecke die Gasse frei
            haus(sx * (a + c) / 2, FRONT, 0, c - a, zuf, tor=a == X)
        for a, c in zeile(-60, FRONT - (HAUS_TIEFE + .3 if sx > 0 else 0), zuf): haus(sx * (X + GASSE), (a + c) / 2, -90 * sx, c - a, zuf, "Häuser seitlich", voll=False)
        for a, c in zeile(X + GASSE + HAUS_TIEFE + 4, X + 90, zuf): haus(sx * (a + c) / 2, KAI + UFER_AUS, 180, c - a, zuf, "Häuser seitlich", voll=False)
    for a, c in zeile(-X - 90, X + 90, zuf): haus((a + c) / 2, FRONT + STRASSE_BREITE, 180, c - a, zuf, "Gegenüber", voll=abs(a + c) < 150)
    e = X + GASSE; fassade("Häuser seitlich", [(-e - HAUS_TIEFE * i / 4, FRONT + .05) for i in range(5)], teil("Häuser seitlich", "stein_a"), zuf, gauben=False)      # Giebel an der offenen Gasse
    # Boden
    W = X + 190; h0, h1 = VX + 2.4, VZ + 2.4; rampe = (VX, VX + 16, 35.6, 39.8); boden(teil("Stadt", "pflaster"), -X - GASSE, X + GASSE, KAI, FRONT, S, [(-h0, h0, -h1, h1), rampe, (-TUNNEL[0], TUNNEL[0], h1, VZ + TUNNEL[3])])
    for sx in (-1, 1): boden(teil("Stadt", "pflaster"), *sorted((sx * VX, sx * h0)), -h1, -VZ, S, [])
    for a, c, d, e in ((LX, h0, VZ, h1), (VX, h0, LZ, VZ)):
        for sx in (1,):
            for sz in (1,):
                q = (*sorted((sx * a, sx * c)), *sorted((sz * d, sz * e))); boden(teil("Stadt", "pflaster"), *q, S, [rampe])
    t = teil("Stadt", "beton")
    for sx in (1,):
        for sz in (1,):
            kasten(t, sx * LX, sx * VX, 0, S + 1.0, sz * VZ, sz * (VZ + .2))
            if (sx, sz) == (1, 1): kasten(t, VX, VX + .2, 0, S + 1, LZ, rampe[2]); kasten(t, VX, VX + .2, 0, S + 1, rampe[3], VZ)
            else: kasten(t, sx * VX, sx * (VX + .2), 0, S + 1.0, sz * LZ, sz * VZ)
    x0, x1, z0, z1 = rampe; viereck(teil("Stadt", "asphalt"), (x0, 0, z0), (x1, S, z0), (x1, S, z1), (x0, 0, z1))
    for z in (z0, z1): kasten(t, x0, x1, 0, S + .9, z - .1, z + .1)
    g = teil("Stadt", "gehweg"); boden(g, -W, W, KAI, FRONT, S - .01, [(-X - GASSE, X + GASSE, KAI, FRONT)]); st = teil("Stadt", "asphalt"); f0, f1 = FRONT + 5, FRONT + STRASSE_BREITE - 5
    boden(g, -W, W, FRONT, f0, S + .12, []); boden(st, -W, W, f0, f1, S, []); boden(g, -W, W, f1, FRONT + STRASSE_BREITE + 40, S + .12, [])
    for z in (f0, f1): kasten(teil("Stadt", "beton"), -W, W, S - .1, S + .13, z - .12, z + .12)
    for x in range(int(-W), int(W), 7): viereck(teil("Stadt", "markierung"), (x, S + .02, (f0 + f1) / 2 - .07), (x + 3, S + .02, (f0 + f1) / 2 - .07), (x + 3, S + .02, (f0 + f1) / 2 + .07), (x, S + .02, (f0 + f1) / 2 + .07))
    for i in range(-14, 15):
        x = i * 13.0
        for z in (f0 - 1.2, f1 + 1.2):
            if i % 3: setze("Baum", x, S + .1, z, zuf.uniform(0, 1.5), 1)
            else: setze("Laterne", x, S + .1, z)
        if zuf.random() < .7: setze("Auto " + zuf.choice("abc"), x + 5, S, zuf.choice((f0 + 1.2, f1 - 1.2)))
    park()
    # Bogengang im Stil der Häuser an den Gassen
    for s in ("Ost", "West"):
        l, r = TRIB[s]; n = round((r - l) / 3); a = (r - l) / n; w = {"Ost": math.pi / 2, "West": -math.pi / 2}[s]
        for i in range(n):
            x, z = P(s, l + (i + .5) * a, HINTEN); setze("EG Tor", x, S, z, w, a / 3); setze("Gurt", x, S + STOCKWERKE[0], z, w, a / 3)
        quader(teil("Tribüne " + s, "stein_b"), s, l, r, HINTEN - .4, HINTEN, S + STOCKWERKE[0], S + STOCKWERKE[0] + .15)
    # Ufer
    t = teil("Stadt", "stein_c"); kasten(t, -W, W, WASSER - 2, S + .02, KAI - .5, KAI); kasten(t, -W, W, S, S + .2, KAI - .55, KAI + .1); e = teil("Stadt", "eisen")
    for y in (.65, 1.1): kasten(e, -W, W, S + y - .025, S + y + .025, KAI - .2, KAI - .15)
    for i in range(int(2 * W / 3)): x = -W + i * 3; kasten(e, x - .04, x + .04, S + .2, S + 1.1, KAI - .22, KAI - .14, "uo")
    for i in range(-4, 5): setze("Laterne", i * 12.0, S, KAI + 1.3)
    for sx in (-1, 1):
        for i in range(9): setze("Baum", sx * (X + 10 + i * 11), S, KAI + 4, i)
    # Steg, Boote, gegenüberliegendes Ufer
    t = teil("Stadt", "moebel"); kasten(t, -16, 16, WASSER + .3, WASSER + .5, KAI - 8, KAI - 5)
    for i in range(14): kasten(t, -16 - i * .3, -15.7 - i * .3, S - i * .15 - .1, S - i * .15, KAI - 6.6, KAI - 5)
    kasten(t, -20.2, -17, S - .15, S, KAI - 6.6, KAI)
    for x, z, l in ((-6, -12, 16), (40, -42, 26), (-70, -60, 22), (108, -20, 12)):
        z += KAI; p = [(x - l / 2, z - 2), (x + l / 2 - 3, z - 2), (x + l / 2, z), (x + l / 2 - 3, z + 2), (x - l / 2, z + 2)]; t = teil("Boote", "boot_b" if l > 20 else "boot")
        for i in range(5): a, b_ = p[i], p[(i + 1) % 5]; viereck(t, (a[0], WASSER - .3, a[1]), (b_[0], WASSER - .3, b_[1]), (b_[0], WASSER + 1.3, b_[1]), (a[0], WASSER + 1.3, a[1]))
        vieleck(teil("Boote", "boden"), p, WASSER + 1.2); kasten(teil("Boote", "boot"), x - l * .35, x + l * .18, WASSER + 1.2, WASSER + 3.6, z - 1.4, z + 1.4); kasten(teil("Boote", "fenster_an"), x - l * .33, x + l * .16, WASSER + 2.1, WASSER + 3.0, z - 1.43, z + 1.43)
    u = KAI - FLUSS; kasten(teil("Fern", "ufer"), -560, 560, WASSER - 1, S, u - 60, u)
    for x in range(-540, 540, 17):
        h = zuf.uniform(9, 24); kasten(teil("Fern", zuf.choice(("fern", "fern_b"))), x, x + zuf.uniform(11, 17), S, S + h, u - 40, u - 22, "uh")
        if zuf.random() < .8: kasten(teil("Fern", "laub"), x, x + zuf.uniform(6, 15), S, S + zuf.uniform(4, 7), u - 12, u - 6, "uh")
    # Menschen auf Straße, Uferweg und in den Höfen
    for _ in range(170):
        r = zuf.random(); x = zuf.uniform(-88, 88); z = zuf.uniform(FRONT + .8, f0 - 2) if r < .5 else zuf.uniform(KAI + 1, KAI + 6)
        if r > .85: x, z = -zuf.uniform(93, 101), zuf.uniform(-20, 74)
        MENSCHEN.append((x, S + (.12 if r < .5 else 0), z, zuf.uniform(-3, 3)))
    for s in TRIB:
        for y in UMLAEUFE[s][1:]:
            for _ in range(8): x, z = P(s, zuf.uniform(TRIB[s][0] + 3, TRIB[s][1] - 3), hin(s) - .6 if zuf.random() < .6 else hin(s) - 6.2); MENSCHEN.append((x, y, z, BLICK[s] + math.pi))


# ---------------------------------------------------------------- Ausgabe
# ---------------------------------------------------------------- Dach
# Wellen in Längsrichtung der Tribünen: vier Linien hintereinander, jede schwingt gegen ihre Nachbarn (Hochpunkt neben Tiefpunkt).
DACH = dict(linien=3, rand=.4, hinten=(29.7, 1.6), vorn=(31.4, 2.1), wasser=2.9, binder=(.6, 2.6), auflager=23.0)   # Felder zwischen den Linien; Überstand vorn; Mittelhöhe und Ausschlag; Aufschlag am Wasser; Binderhöhe vorn und hinten; vordere Strebe
DACHENDE = dict(y=TURM_BODEN[-1] + .02, welle=.9, rund=2.5, hinten=5.0, binder=1.8)     # Übergang in den Türmen: Höhe am Turm (LED-Band des obersten Bodens), Länge des Auslaufs in Wellen, Rundung der Ecke, Abstand der Turmkante von der Hinterkante, letzter Binder vor dem Ende
DACHNETZ = (12, 24)           # Punkte je Welle und in der Tiefe
DACHTEILE = []                # je Dachteil: Funktion (Welle, Tiefe) -> x, z; Wellen; Tiefe; Stelle im Bogen


def dachteile():
    B = math.pi / 2; q = -DACH["rand"]
    def lang(t):          # Straße, runde Ecke und Westkurve in einem Zug; t zählt Wellen
        if t <= 6: return lambda d: P("Straße", LX - t * 2 * LX / 6, d)
        if t <= 8: return lambda d: eckpunkt((t - 6) / 2 * B, d)
        return lambda d: P("West", LZ - (t - 8) * (LZ + VZ) / 4, d)
    DACHTEILE[:] = [("Straße, runde Ecke und Westkurve", lambda t, d: lang(t)(d), 12, q, HINTEN, 0, lambda t: math.sin((t - 6) * B) ** 2 if 6 < t < 8 else 0),
                    ("Ost", lambda t, d: P("Ost", -VZ + t * (LZ + VZ) / 4, d), 4, q, HINTEN, 0, lambda t: 0),
                    ("Wasser", lambda t, d: P("Wasser", -VX + t * 2 * VX / 7, d), 7, q, HINTEN_WASSER, DACH["wasser"], lambda t: 0)]


def dachenden(T): return {"Wasser": (0, T[2]), "Ost": (0,)}.get(T[0], (T[2],))      # hier folgt ein Turm


def dachwelle(T, ende): a, b = T[1](ende, 0), T[1](ende + (-1 if ende else 1), 0); return math.hypot(a[0] - b[0], a[1] - b[1])


SCHENKEL = TURM[0] * math.sqrt(.5)     # um so viel liegt die Turmseite in Tiefenrichtung hinter dem Dachende


def dachrand(T, q):
    """Vorder- und Hinterkante des Dachs neben einem Turm; q Meter über das Tribünenende hinaus, negativ davor. Sonst None."""
    d0, d1, r = T[3], T[4], DACHENDE["rund"]
    if q <= 0: c = min(r, -q); return d0 + r - math.sqrt(r * r - (r - c) ** 2), d1
    vorn = (TURM[1] + TURM_RADIUS[0] + TURM[0] / 2) * math.sqrt(.5); q0 = vorn - SCHENKEL; db = min(d1 - DACHENDE["hinten"], (TURM[2] - TURM_RADIUS[2] + TURM[0] / 2) * math.sqrt(.5)); qb = db - SCHENKEL
    if q > qb + 1e-6: return None
    a = d0 + r; f = a + (vorn - a) * math.sqrt(max(0, 1 - (1 - q / q0) ** 2)) if q < q0 else q + SCHENKEL
    return f, db + (d1 - db) * math.sqrt(max(0, 1 - (q / qb) ** 2))


def dachspalten(T):
    """Stützpunkte längs: (Welle, Vorderkante, Hinterkante); an den Türmen läuft das Dach über das Tribünenende hinaus."""
    N = DACHNETZ[0]; r = DACHENDE["rund"]; o = {i / N: (T[3], T[4]) for i in range(T[2] * N + 1)}
    for e in dachenden(T):
        k = dachwelle(T, e); s = 1 if e else -1; o = {t: v for t, v in o.items() if (e - t) * s * k > r}; db = min(T[4] - DACHENDE["hinten"], (TURM[2] - TURM_RADIUS[2] + TURM[0] / 2) * math.sqrt(.5)); qb = db - SCHENKEL; q0 = TURM_RADIUS[0] * math.sqrt(.5) + TURM[1] * math.sqrt(.5) - SCHENKEL / 2
        for q in [-r * (1 - math.sin(math.pi / 2 * i / 6)) for i in range(7)] + [q0 * (1 - math.cos(math.pi / 2 * i / 6)) for i in range(1, 7)] + [qb * math.sin(math.pi / 2 * i / 16) for i in range(1, 17) if qb * math.sin(math.pi / 2 * i / 16) > q0 + .1]: o[e + s * q / k] = dachrand(T, q)
    return [(t, *o[t]) for t in sorted(o)]


def auslauf(T, t, d):
    """0 in der Fläche, 1 an der Turmseite: So stark ist die Welle schon in die Höhe des Turmbands übergegangen."""
    for e in dachenden(T):
        if abs(t - e) < DACHENDE["welle"] or (t - e) * (1 if e else -1) > 0:
            w = DACHENDE["welle"]; b = d - SCHENKEL; b = (b + math.sqrt(b * b + 4)) / 2; x = (w + (t - e) * (1 if e else -1)) / (w + b / dachwelle(T, e)); x = min(1, max(0, x)); return x * x * (3 - 2 * x)
    return 0


def dachmitte(teil_, t, d):
    """Mittlere Höhe und Ausschlag; im Bogen wird der Ausschlag vorn kleiner, weil die Wellen dort enger liegen."""
    _, _, _, d0, d1, auf, bogen = teil_; v = (d - d0) / (d1 - d0); (h, hs), (y, ys) = DACH["hinten"], DACH["vorn"]
    e = auslauf(teil_, t, d); return (y + (h - y) * v + auf) * (1 - e) + DACHENDE["y"] * e, (ys + (hs - ys) * v) * (1 - .6 * bogen(t) * (1 - v) ** 2) * (1 - e)


def dachhoehe(teil_, t, d):
    m, a = dachmitte(teil_, t, d); v = (d - teil_[3]) / (teil_[4] - teil_[3]); return m + a * math.cos(2 * math.pi * t) * math.cos(math.pi * DACH["linien"] * v)


def untergurt(teil_, t, d):
    m, a = dachmitte(teil_, t, d); v = (d - teil_[3]) / (teil_[4] - teil_[3]); b, c = DACH["binder"]; return m - a - (b + (c - b) * min(1, v * 1.35))


def binderstelle(T, k):
    """Welle des k-ten Binders; der letzte vor einem Turm steht ein Stück vor der gerundeten Ecke."""
    t = k / 2
    for e in (0, T[2]):
        if t == e: return e + (-1 if e else 1) * (DACHENDE["binder"] / dachwelle(T, e) if e in dachenden(T) else .012)
    return t


def dach():
    dachteile(); haut, st, led = teil("Dach", "membran"), teil("Dach", "dachstahl"), teil("Dach", "dachled"); N, M = DACHNETZ
    for T in DACHTEILE:
        _, ort, w, d0, d1, _, _ = T; tief = lambda v: d0 + (d1 - d0) * v
        def p(t, d, y=0): x, z = ort(t, d); return x, dachhoehe(T, t, d) + y, z
        def g(t, d): x, z = ort(t, d); return x, untergurt(T, t, d), z
        sp = dachspalten(T); K = len(sp); q = lambda i, j, y=0: p(sp[i][0], sp[i][1] + (sp[i][2] - sp[i][1]) * j / M, y); turmende = [i for i, (t, a, b) in enumerate(sp) if a > SCHENKEL + .8]
        o, f = haut; n = len(o); o += [q(i, j) for i in range(K) for j in range(M + 1)]
        f += [c for i in range(K - 1) for j in range(M) for a in (n + i * (M + 1) + j,) for c in ((a, a + M + 2, a + 1), (a, a + M + 1, a + M + 2))]
        for j in (0, M): [stab(st, q(i, j, -.12), q(i + 1, j, -.12), .34) for i in range(K - 1)]
        [stab(led, p(sp[i][0], sp[i][1] - .16, -.1), p(sp[i + 1][0], sp[i + 1][1] - .16, -.1), .16) for i in range(K - 1) if not (i in turmende and i + 1 in turmende)]
        for k in range(1, DACH["linien"]): d = tief(k / DACH["linien"]); [stab(st, p(a[0], d, -.16), p(b[0], d, -.16), .2) for a, b in zip(sp, sp[1:]) if all(c[1] <= d <= c[2] for c in (a, b))]
        for k in range(2 * w + 1):       # Binder an jedem Hoch- und Tiefpunkt
            t = binderstelle(T, k); q = [tief(j / 12) for j in range(13)]
            for a, b in zip(q, q[1:]): stab(st, p(t, a, -.36), p(t, b, -.36), .26)
            u = [q[0]] + q[2::2]; s = [p(t, q[0], -.4)] + [g(t, d) for d in u[1:]]
            for a, b in zip(s, s[1:]): stab(st, a, b, .3)
            for i, d in enumerate(u[1:]):
                stab(st, s[i + 1], p(t, d, -.2), .13)
                if i + 2 < len(s): stab(st, p(t, q[2 * i + 3], -.2), s[i + 1], .13); stab(st, p(t, q[2 * i + 3], -.2), s[i + 2], .13)
            x, z = ort(t, d1 - .6); fuss = (x, DACHKOPF[0] if T[0] != "Wasser" else DACHKOPF[1], z)
            stab(st, fuss, g(t, d1 - .6), .5); stab(st, fuss, g(t, DACH["auflager"] + d1 - HINTEN), .42)
        [stab(st, *((x, DACHKOPF[0] if T[0] != "Wasser" else DACHKOPF[1], z) for x, z in (ort(i / N, d1 - .6), ort((i + 1) / N, d1 - .6))), .42) for i in range(w * N)]


def dach_bei(x, z):
    """Dachhöhe und Untergurt über einem Punkt, sonst None."""
    def s(T, t, d): return (dachhoehe(T, t, d), untergurt(T, t, d)) if T[3] <= d <= T[4] else None
    A, O, W = DACHTEILE
    if abs(x) > VX and z < -VZ:          # neben den Türmen über das Tribünenende hinaus
        for T, q, d in ((W, abs(x) - VX, -z - VZ), (O if x > 0 else A, -z - VZ, abs(x) - VX)):
            k = dachrand(T, q)
            if k and k[0] <= d <= k[1]: e = 0 if T is O or (T is W and x < 0) else T[2]; return s(T, e + (1 if e else -1) * q / dachwelle(T, e), d)
        return None
    if -VX <= x <= VX and z <= -VZ + DACH["rand"]: return s(W, (x + VX) / (2 * VX) * 7, -z - VZ)
    if -LX <= x <= LX and z > 0: return s(A, (LX - x) / (2 * LX) * 6, z - VZ)
    if x < -LX and z > LZ:
        w = math.atan2(-(x - EM[0]), z - EM[1]); d = math.hypot(x - EM[0], z - EM[1]) - (RAND[0] + (RAND[1] - RAND[0]) * w * 2 / math.pi); return s(A, 6 + 2 * w / (math.pi / 2), d)
    if x < 0 and -VZ <= z <= LZ and x <= -VX + 1: return s(A, 8 + (LZ - z) / (LZ + VZ) * 4, -x - VX)
    if x > 0 and -VZ <= z <= LZ and x >= VX - 1: return s(O, (z + VZ) / (LZ + VZ) * 4, x - VX)


# ---------------------------------------------------------------- Verkleidung der Ost- und Westtribüne
KLEID = dict(abstand=.7, unten=6.75, tief=(.30, .85), linien=(10.4, 16.6, 22.8), welle=1.5, auslauf=9.0, stirn=11.6)     # Abstand der Lamellen; Unterkante über dem Bogengang; Tiefe schmal und zusätzlich an den Lichtlinien; mittlere Höhe der Lichtlinien; Ausschlag; Länge, auf der sie aus den Bändern der Türme kommen; bis zu dieser Tiefe reicht die Stirnseite am Park


def verkleidung(s):
    """Senkrechte Lamellen vor der Rückseite: Ihre Außenkante schwingt wie das Dach, drei Lichtlinien laufen aus den LED-Bändern der Türme heraus. Im Osten läuft das Kleid um die Ecke zum Park."""
    g = "Verkleidung " + s; lam, led, sch = teil(g, "lamelle"), teil(g, "led"), teil(g, "schleier"); K = KLEID; HI = hin(s); A, B = TRIB[s]; T = next(t for t in DACHTEILE if t[0] == ("Ost" if s == "Ost" else "Straße, runde Ecke und Westkurve"))
    welle = lambda u: (u - A) / (B - A) * 4; dach = lambda u: dachhoehe(T, welle(u) if s == "Ost" else 12 - welle(u), HINTEN) - .4; weich = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
    def rang_y(d):
        q = [r["H"][min(len(r["H"]) - 1, int((d - r["d"]) / r["tief"]))] for r in RAENGE[s] if d >= r["d"]]; return q[-1] + 1.05
    weg = []                                           # u, d, Richtung nach außen (du, dd), Weglänge, Oberkante der Lamelle und des Gewebes, Tiefe
    n = round((B - A - .7) / K["abstand"])
    for i in range(n + 1): u = A + .5 + (B - A - .7) * i / n; weg.append((u, HI + .2, 0, 1, u - A, dach(u), RAENGE[s][-1]["H"][-1] + 1.15, (.25 + .75 * weich((u - A) / 5)) * (.25 + .75 * weich((B - u) / 4) if s == "West" else 1)))
    if s == "Ost":
        oben = RAENGE[s][-1]["H"][-1] + 1.15
        for i in range(1, 6): w = math.pi / 2 * i / 6; weg.append((B + .2 + .25 * math.sin(w), HI - .05 + .25 * math.cos(w), math.sin(w), math.cos(w), B - A + .5 * i / 6, dach(B), oben, 1))
        m = round((HI - K["stirn"]) / K["abstand"])
        for i in range(m + 1): d = HI - .1 - (HI - .1 - K["stirn"]) * i / m; y = rang_y(d); k = 1 - weich((HI - d) / 6); weg.append((B + .45, d, 1, 0, B - A + .5 + HI - d, y + (dach(B) - y) * k, y, .35 + .65 * weich((d - K["stirn"]) / 5)))
    baender = [UMLAUF[1] - .17, UMLAUF[2] - .17, UMLAEUFE["Wasser"][3] - .17]
    def linie(k, l): f = weich(l / K["auslauf"]); return baender[k] * (1 - f) + (K["linien"][k] + K["welle"] * (-1) ** k * math.cos(2 * math.pi * l / (B - A) * 4)) * f
    def tiefe(y, l, oben, f):
        q = [(K["unten"], -.5)] + [(linie(k, l), k) for k in range(3)] + [(max(oben, linie(2, l) + 2), 2.5)]; c = 2.5
        for (a, i), (b, j) in zip(q, q[1:]):
            if y <= b: c = i + (j - i) * (y - a) / (b - a); break
        return f * (K["tief"][0] + K["tief"][1] * (.5 + .5 * math.cos(2 * math.pi * c)))
    ort = lambda q, a, y, quer=0: (lambda p: (p[0], y, p[1]))(P(s, q[0] + q[2] * a - q[3] * quer, q[1] + q[3] * a + q[2] * quer))
    for q in weg:
        M = max(3, round((q[5] - K["unten"]) / 1.5)); ys = [K["unten"] + (q[5] - K["unten"]) * i / M for i in range(M + 1)]; ts = [tiefe(y, q[4], q[5], q[7]) for y in ys]
        for (y0, t0), (y1, t1) in zip(zip(ys, ts), zip(ys[1:], ts[1:])):
            for e in (-.05, .05): viereck(teil(g, "lamelle_b"), ort(q, 0, y0, e), ort(q, t0, y0, e), ort(q, t1, y1, e), ort(q, 0, y1, e))
            viereck(lam, ort(q, t0, y0, -.05), ort(q, t0, y0, .05), ort(q, t1, y1, .05), ort(q, t1, y1, -.05))
    for k in range(3): (x, z), a = P(s, A, HI + .33), weg[0]; stab(led, (x, baender[k], z), ort(a, tiefe(linie(k, a[4]), a[4], a[5], a[7]) + .03, linie(k, a[4])), .13)      # Anschluss an die Bänder des Turms
    for a, b in zip(weg, weg[1:]):
        viereck(sch, ort(a, .02, K["unten"]), ort(b, .02, K["unten"]), ort(b, .02, b[6]), ort(a, .02, a[6]))
        for k in range(3):
            ya, yb = linie(k, a[4]), linie(k, b[4])
            if ya < a[5] - .2 and yb < b[5] - .2: stab(led, ort(a, tiefe(ya, a[4], a[5], a[7]) + .03, ya), ort(b, tiefe(yb, b[4], b[5], b[7]) + .03, yb), .13)
        stab(teil(g, "weiss"), ort(a, .1, K["unten"]), ort(b, .1, K["unten"]), .28); stab(teil(g, "weiss"), ort(a, .06, a[5]), ort(b, .06, b[5]), .16)
    if s == "Ost":                                     # Bogengang auch an der Stirnseite zum Park
        d0 = 8.8; n = 7; a = (HI - d0) / n
        for i in range(n): x, z = P(s, B + .25, d0 + (i + .5) * a); setze("EG Tor", x, STRASSE, z, 0, a / 3); setze("Gurt", x, STRASSE + STOCKWERKE[0], z, 0, a / 3)
        quader(teil(g, "stein_b"), s, B - .15, B + .25, d0, HI, STRASSE + STOCKWERKE[0], STRASSE + STOCKWERKE[0] + .15)


# ---------------------------------------------------------------- Flutlicht und Videowand am Dach
FLUTLICHT = dict(felder=4, seite=(7.5, 27.6), wasser=(7.5, 30.5), ende=(1.4, 29.0), lumen=189600, erhalt=.9, buendel=14, kipp=60, zone=15)   # LED-Felder je Lampe; Abstand hinter der ersten Reihe und Höhe (Längsseite, Wasser, hinter dem Tor und Ecke); Lichtstrom je Feld; Wartungsfaktor; halber Öffnungswinkel; größte Neigung gegen die Senkrechte; Winkel neben der Torlinie, aus dem niemand in den Strafraum strahlt
LICHTZIEL = (2000, 1600)      # Lux waagerecht und zur Führungskamera
KAMERA = (0, 20.6, VZ + 23.5)
LAMPEN = []                   # (Ort, Richtung längs, Ziele der Felder)
DACHWAND = (14.5, 8.15, 24.0, 1.4)      # Videowand über dem Spielertunnel: Breite, Höhe, Unterkante, Abstand vor der ersten Reihe


def messpunkte():
    return [(-LX + FELD[0] * i / 11, -LZ + FELD[1] * j / 7) for i in range(12) for j in range(8)]


def beitrag(ort, ziel, mp):
    """Lux eines LED-Felds je Messpunkt: waagerecht am Boden und senkrecht zur Kamera, 1,5 m hoch."""
    s = math.radians(FLUTLICHT["buendel"]); I = FLUTLICHT["lumen"] * FLUTLICHT["erhalt"] / (math.pi * s * s); a = [ziel[0] - ort[0], -ort[1], ziel[1] - ort[2]]; l = math.hypot(*a); a = [q / l for q in a]; o = []
    for x, z in mp:
        v = (x - ort[0], 1.0 - ort[1], z - ort[2]); r = math.hypot(*v); c = min(1, (v[0] * a[0] + v[1] * a[1] + v[2] * a[2]) / r)
        if c < .7: o.append((0, 0)); continue
        E = I * math.exp(-(math.acos(c) / s) ** 2) / r ** 2; kx, kz = KAMERA[0] - x, KAMERA[2] - z; k = math.hypot(kx, kz); o.append((E * -v[1] / r, E * max(0, -(v[0] * kx + v[2] * kz) / k / r)))
    return o


def lampen():
    """Eine Lampe an jedem Stahlbinder. Die LED-Felder bekommen ihre Ziele nacheinander dort, wo noch am meisten Licht fehlt."""
    LAMPEN.clear(); mp = messpunkte(); E = [[0, 0] for _ in mp]; F = FLUTLICHT; orte = []
    for T in DACHTEILE:
        for k in range(2 * T[2] + 1):
            t = binderstelle(T, k); d, y = F["wasser"] if T[0] == "Wasser" else F["seite"] if T[0] != "Ost" and t <= 6 else F["ende"]
            (x, z), a, b = T[1](t, d), T[1](max(0, t - .01), d), T[1](min(T[2], t + .01), d); l = math.hypot(b[0] - a[0], b[1] - a[1]); orte.append(((x, y, z), ((b[0] - a[0]) / l, (b[1] - a[1]) / l), T, t))
    ziele = [(-LX + FELD[0] * (i + .5) / 10, -LZ + FELD[1] * (j + .5) / 6) for i in range(10) for j in range(6)]; plan = []
    for o, r, T, t in orte:
        ecke_ = abs(math.degrees(math.atan2(abs(o[0]) - LX, max(.1, abs(o[2]) - LZ)))) < F["zone"]
        ok = [q for q in ziele if math.hypot(q[0] - o[0], q[1] - o[2]) <= o[1] * math.tan(math.radians(F["kipp"])) and not (ecke_ and abs(q[0]) > LX - 16.5 - 4 and abs(q[1]) < 24.2)]
        plan.append((o, [(q, beitrag(o, q, mp)) for q in ok]))
    wahl = [[] for _ in orte]
    for runde in range(F["felder"]):
        for n in range(len(orte)):
            n = n * 17 % len(orte); g = [[max(0, 1.12 - e / z) ** 2 / z for e, z in zip(p, LICHTZIEL)] for p in E]
            q, b = max(plan[n][1], key=lambda c: sum(u * a + w * v for (u, w), (a, v) in zip(c[1], g))); wahl[n].append(q)
            for p, c in zip(E, b): p[0] += c[0]; p[1] += c[1]
    LAMPEN.extend((o, r, w, T, t) for (o, r, T, t), w in zip(orte, wahl)); return E


def tafelstueck(o, r, ziel, b, h, tief):
    """Gehäuse mit Leuchtfläche, auf ein Ziel am Boden gerichtet."""
    f = [ziel[0] - o[0], -o[1], ziel[1] - o[2]]; l = math.hypot(*f); f = [q / l for q in f]; s = [-f[2], 0, f[0]]; l = math.hypot(*s); s = [q / l for q in s]; u = [s[1] * f[2] - s[2] * f[1], s[2] * f[0] - s[0] * f[2], s[0] * f[1] - s[1] * f[0]]
    e = lambda i, j, k: tuple(o[q] + s[q] * i * b / 2 + u[q] * j * h / 2 + f[q] * k for q in range(3)); g = teil("Flutlicht", "dachlampe"); R_ = ((-1, -1), (1, -1), (1, 1), (-1, 1)); viereck(g, *[e(i, j, -tief) for i, j in R_])
    for (a, c), (i, j) in zip(R_, R_[1:] + R_[:1]): viereck(g, e(a, c, 0), e(i, j, 0), e(i, j, -tief), e(a, c, -tief))
    viereck(teil("Flutlicht", "dachlicht"), *[e(i * .9, j * .88, .005) for i, j in R_])


def flutlicht():
    lampen(); n = FLUTLICHT["felder"]; st = teil("Flutlicht", "dachstahl")
    for o, r, ziele, T, t in LAMPEN:
        p = [(o[0] + r[0] * v, o[1] + .5, o[2] + r[1] * v) for v in (-1.95, 1.95)]; stab(st, *p, .14)
        d = FLUTLICHT["wasser" if T[0] == "Wasser" else "seite" if T[0] != "Ost" and t <= 6 else "ende"][0]; oben = max(untergurt(T, t, d), o[1] + .5) if d > 3 else dachhoehe(T, t, d) - .4
        for v in (-.35, .35): stab(st, (o[0] + r[0] * v, o[1] + .5, o[2] + r[1] * v), (o[0], oben, o[2]), .1)
        r_ = sorted(ziele, key=lambda q: q[0] * r[0] + q[1] * r[1])
        for i, q in enumerate(r_): v = (i - (n - 1) / 2) * 1.0; tafelstueck((o[0] + r[0] * v, o[1], o[2] + r[1] * v), r, q, .86, .62, .26)


def dachwand():
    """Videowand über dem Spielertunnel, an drei Bindern der Straßentribüne aufgehängt."""
    b, h, y, vor = DACHWAND; T = DACHTEILE[0]; z = VZ - vor; k = b / 2 + .25; st = teil("Dachwand", "dachstahl"); kasten(teil("Dachwand", "dachkasten"), -k, k, y - .25, y + h + .25, z + .03, z + .6)
    o = {u: dachhoehe(T, 3 - u / (2 * LX / 6), 0) for u in (-LX / 6, 0, LX / 6)}
    for q in (y + 1.2, o[LX / 6] - .55): stab(st, (-LX / 6, q, VZ - .45), (LX / 6, q, VZ - .45), .3)
    for u, v in o.items():
        stab(st, (u, y + 1.2, VZ - .45), (u, v - .4, VZ - .3), .26)
        if u: stab(st, (u, y + 1.2, VZ - .45), (0, o[LX / 6] - .55, VZ - .45), .16)
    for u in (-5, 0, 5):
        for q in (y + 1.2, o[LX / 6] - .55): stab(st, (u, q, VZ - .45), (u, q, z + .6), .2)


def videowaende():
    """Die drei Videowände: zwei untere Ecken, Unter- und Oberkante, Blickrichtung."""
    q = [(ecke(-TURM_BILD[2] / 2, TURM[1] - .8, s), ecke(TURM_BILD[2] / 2, TURM[1] - .8, s), BILD_Y, (-s * .5 ** .5, .5 ** .5)) for s in (1, -1)]
    return q + [((-DACHWAND[0] / 2, VZ - DACHWAND[3]), (DACHWAND[0] / 2, VZ - DACHWAND[3]), (DACHWAND[2], DACHWAND[2] + DACHWAND[1]), (0, -1))]


def videoblick(grenze=60):
    """Zählt für jeden Platz, ob er eine Videowand ganz und höchstens 60 Grad von der Seite sieht. Hindernisse: der Rang darüber und die Wand am Dach."""
    kante = {"Straße": [(OBEN[2], HO[0] - .9)], "Ost": [(OBEN[2], HO[0] - .9)], "Wasser": [(LOGEN[2], HL[0] - .5), (OBEN_WASSER[2], HOW[0] - .9)]}; W = videowaende(); o = {}
    tief = lambda s, x, z: {"Straße": z - VZ, "Wasser": -z - VZ, "Ost": x - VX, "West": -x - VX}.get(s, 0)
    def frei(s, e, w):
        a, b, Y, N = w; x, z = e[0] - (a[0] + b[0]) / 2, e[2] - (a[1] + b[1]) / 2
        if (x * N[0] + z * N[1]) / math.hypot(x, z) < math.cos(math.radians(grenze)): return False
        for p in (a, b):
            for y in Y:
                de, dp = tief(s, e[0], e[2]), tief(s, *p)
                for k, h in kante.get(s, ()):
                    if de > k > dp and e[1] < h + 1:
                        t = (de - k) / (de - dp); u = e[0] + (p[0] - e[0]) * t if s in ("Straße", "Wasser") else e[2] + (p[1] - e[2]) * t
                        if TRIB[s][0] <= u <= TRIB[s][1] and e[1] + (y - e[1]) * t > h: return False
                t = (e[2] - VZ + DACHWAND[3]) / (e[2] - p[1])
                if w is not W[2] and 0 < t < 1 and abs(e[0] + (p[0] - e[0]) * t) < DACHWAND[0] / 2 + .25 and e[1] + (y - e[1]) * t > DACHWAND[2] - .25: return False
        return True
    for quelle, auge in ((SITZE, 1.2), (STEHER, 1.65), (ROLLIS, 1.2)):
        for k, v in quelle.items():
            q = o.setdefault(k[0], [0, 0, 0])
            for e in v: g = [frei(k[0], (e[0], e[1] + auge, e[2]), w) for w in W]; q[0] += 1; q[1] += g[0] or g[1]; q[2] += any(g)
    return o


def lichtpruefung():
    E = lampen(); o = []
    for n, i in (("waagerecht", 0), ("zur Führungskamera", 1)): v = [e[i] for e in E]; o.append(f"{n} im Mittel {sum(v) / len(v):.0f} lx, kleinster Wert {min(v):.0f}, Gleichmäßigkeit Min/Max {min(v) / max(v):.2f}, Min/Mittel {min(v) * len(v) / sum(v):.2f}")
    w = {n: round(min(math.degrees(math.atan2(q[0][1], f(*q[0]))) for q in LAMPEN if g(*q[0])), 1) for n, f, g in (("Längsseiten", lambda x, y, z: abs(z), lambda x, y, z: abs(z) > LZ and (z < 0 or x >= -LX - .1)), ("hinter den Toren", lambda x, y, z: abs(x), lambda x, y, z: abs(z) <= VZ and abs(x) > VX), ("runde Ecke", lambda x, y, z: math.hypot(x, z), lambda x, y, z: x < -LX - .1 and z > LZ + .1))}; m = max(math.degrees(math.atan2(math.hypot(z[0] - q[0][0], z[1] - q[0][2]), q[0][1])) for q in LAMPEN for z in q[2])
    s = [q[0] for q in LAMPEN if abs(q[0][0]) <= LX and abs(q[0][2]) > LZ]; tor = [q[0] for q in LAMPEN if abs(q[0][2]) <= LZ]
    return f"{len(LAMPEN)} Lampen mit {len(LAMPEN) * FLUTLICHT['felder']} LED-Feldern; " + "; ".join(o) + f"; kleinster Winkel über der Feldmitte {w} Grad (25 bis 45); steilste Neigung {m:.0f} Grad (60); seitlich zur Seitenlinie {min(math.degrees(math.atan2(abs(q[2]) - LZ, q[1])) for q in s):.0f} Grad (mind. 20); über der Torlinie {min(math.degrees(math.atan2(q[1], abs(q[0]) - LX)) for q in tor):.0f} Grad (mind. 60)"


def glb():
    bin_, views, accs, meshes, nodes, mats, nr = bytearray(), [], [], [], [], [], {}
    def prim(farbe, p, d):
        if farbe not in nr:
            nr[farbe] = len(mats); f = FARBEN[farbe]; mats.append(dict(name=farbe, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round(c ** 2.2, 4) for c in f[:3]] + [f[3] if len(f) > 3 else 1], metallicFactor=0, roughnessFactor=.9), **(dict(alphaMode="BLEND") if len(f) > 3 else {})))
        gross = len(p) > 65535; o = len(bin_); bin_.extend(b"".join(struct.pack("<3f", *q) for q in p)); views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34962)); r = [struct.unpack("<3f", struct.pack("<3f", *q)) for q in p]
        accs.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(p), type="VEC3", min=[min(q[k] for q in r) for k in range(3)], max=[max(q[k] for q in r) for k in range(3)]))
        o = len(bin_); bin_.extend(b"".join(struct.pack("<3I" if gross else "<3H", *t) for t in d)); bin_.extend(b"\0" * (-len(bin_) % 4)); views.append(dict(buffer=0, byteOffset=o, byteLength=3 * len(d) * (4 if gross else 2), target=34963)); accs.append(dict(bufferView=len(views) - 1, componentType=5125 if gross else 5123, count=3 * len(d), type="SCALAR"))
        return dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1, material=nr[farbe])
    for (g, farbe), (p, d) in TEILE.items():
        if d: meshes.append(dict(name=g, primitives=[prim(farbe, p, d)])); nodes.append(dict(name=f"{g}|{farbe}", mesh=len(meshes) - 1))
    nummer = {}
    for n, teile in MODULE.items():
        nummer[n] = len(meshes); meshes.append(dict(name=n, primitives=[prim(f, p, d) for f, (p, d) in teile.items() if d]))
    for m, x, y, z, w, s in KNOTEN:
        q = dict(mesh=nummer[m], translation=[round(x, 3), round(y, 3), round(z, 3)])
        if w: q["rotation"] = [0, round(math.sin(w / 2), 5), 0, round(math.cos(w / 2), 5)]
        if abs(s - 1) > 1e-4: q["scale"] = [round(s, 4), 1, 1]
        nodes.append(q)
    j = json.dumps(dict(asset=dict(version="2.0", generator="stadion.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))]), separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)


def pack(l):
    return base64.b64encode(b"".join(struct.pack("<4h", *(round(v * 250) for v in s[:3]), round(s[3] * 1000)) for s in l)).decode()


def daten():
    return dict(innen=innenleben.blicke(), raeume=innenleben.beschriftung(), breite=FLUSS, strasse=STRASSE, wasser=WASSER, kai=KAI, front=FRONT, umlauf=UMLAUF, stock=TURM_BODEN, sitze=[pack(v) for k, v in SITZE.items() if k[1] in (0, 1)], gast=pack(SITZE[("Ost", "gast")]), vip=pack(SITZE[("Wasser", "vip")]), presse=pack(PRESSEPLATZ), park=pack(PARKGAESTE), bande=[[round(v, 3) for v in p] for p in BANDENWEG], bandenhoehe=BANDE[2], leinwand=LEINWAND, lampen=[[round(v, 2) for v in q[0]] for q in LAMPEN], dachwand=[*DACHWAND[:3], VZ - DACHWAND[3]], dachnetz=[[[round(v, 4) for v in (t, (a - T[3]) / (T[4] - T[3]), (b - T[3]) / (T[4] - T[3]))] for t, a, b in dachspalten(T)] for T in DACHTEILE], dachtiefe=[DACHNETZ[1] + 1] + [round(T[4] - T[3], 2) for T in DACHTEILE], anzeigen=ANZEIGEN, steher=[pack(v) for v in STEHER.values() if v], rolli=[pack(v) for v in ROLLIS.values() if v], menschen=pack(MENSCHEN), bild=dict(a=ecke(-TURM_BILD[2] / 2, TURM[1] - .8), b=ecke(TURM_BILD[2] / 2, TURM[1] - .8), y=BILD_Y), schilder=SCHILDER, blick=[ecke(.8, TURM[1] + 1.0), ecke(3, TURM[2] - 1.2)], steh=UMLAEUFE["West"])


def zahlen():
    n = lambda *k: len(SITZE.get(k, [])); z = dict(tribuenen={s: dict(sitz=[n(s, r) for r in range(len(RAENGE[s]))], steh=len(STEHER[(s, 0)]), rolli=len(ROLLIS[(s, 0)]), vip=n(s, "vip"), gast=n(s, "gast")) for s in TRIB}); v = z["tribuenen"].values()
    z["ecke"] = len(SITZE[("Ecke", 0)]); z["sitz"] = z["ecke"] + sum(sum(q["sitz"]) + q["vip"] + q["gast"] for q in v); z["steh"] = sum(q["steh"] for q in v); z["rolli"] = sum(q["rolli"] for q in v); z["summe"] = z["sitz"] + z["steh"] + z["rolli"]; z["presse"] = len(PRESSEPLATZ)
    z["gastrolli"] = sum(1 for _, _, u, _ in ROLLIS[("Ost", 0)] if gast("Ost", u)); z["gaeste"] = len(STEHER[("Ost", 0)]) + n("Ost", "gast") + z["gastrolli"]
    return z


# ---------------------------------------------------------------- Prüfung
def sicht():
    o = {}
    for art, r0 in (("Längsseiten", RAND[0]), ("Stirnseiten", RAND[1])):
        for n, H, d0 in (("unten", HU, 0), ("oben", HO, OBEN[2])):
            c = []
            for i in range(len(H) - 1): D = r0 + d0 + i * REIHE + .3; R = H[i] + 1.2; N = H[i + 1] - H[i]; c.append(1000 * (D * (N + R) / (D + REIHE) - R))
            o[f"{art} {n}"] = (round(min(c)), round(max(c)))
    c = [RAND[0] + LOGEN[2] + .3, HL[0] + 1.2]; o["Logenbalkon"] = round(1000 * (c[0] * (c[1] + .57) / (c[0] + LOGEN[3]) - c[1]))
    c = [1000 * ((D := RAND[0] + OBEN_WASSER[2] + i * REIHE + .3) * (HOW[i + 1] + 1.2) / (D + REIHE) - HOW[i] - 1.2) for i in range(len(HOW) - 1)]; o["Oberrang am Wasser"] = (round(min(c)), round(max(c)))
    c = [1000 * ((D := RAND[1] + i * REIHE / 2 + .1) * (v := HU[i // 2] + (HU[i // 2 + 1] - HU[i // 2]) / 2 * (i % 2 + 1) + 1.65) / (D + REIHE / 2) - (v - (HU[i // 2 + 1] - HU[i // 2]) / 2)) for i in range(2 * len(HU) - 3)]; o["Gäste, stehend, je halbe Stufe"] = (round(min(c)), round(max(c)))
    c = []; T = WESTKURVE[3] / 2; N = WESTKURVE[2] / 2
    for i in range(2 * len(HW) - 2): D = RAND[1] + i * T + .2; R = HW[0] + i * N + 1.65; c.append(1000 * (D * (N + R) / (D + T) - R))
    o["Westkurve, stehend, je halbe Stufe"] = (round(min(c)), round(max(c)))
    return o


def turmblick():
    """Anteil des Spielfelds, den man aus jedem Turmgeschoss am Glas sieht (Tribünen mit stehenden Zuschauern als Hindernis)."""
    def hoehe(x, z):
        for s in TRIB:
            u, d = {"Straße": (x, z - VZ), "Wasser": (x, -z - VZ), "Ost": (z, x - VX), "West": (z, -x - VX)}[s]
            if TRIB[s][0] <= u <= TRIB[s][1] and 0 <= d < hin(s): r = [q for q in RAENGE[s] if d >= q["d"]][-1]; return r["H"][min(int((d - r["d"]) / r["tief"]), len(r["H"]) - 1)] + 1.8
        return 0
    o = []
    for y in TURM_BODEN:
        best = []
        for x, z in (ecke(w, TURM[1] + .5) for w in (-6, 0, 6)):
            n = k = 0
            for i in range(22):
                for j in range(15):
                    fx, fz = -LX + FELD[0] * i / 21, -LZ + FELD[1] * j / 14; n += 1
                    k += all(y + 1.6 - (y + 1.6) * t / 60 >= hoehe(x + (fx - x) * t / 60, z + (fz - z) * t / 60) - 1e-9 for t in range(1, 60))
            best.append(round(100 * k / n))
        o.append(best)
    return o


def dachpruefung():
    """Kopfhöhe unter den Bindern, Blick zu den Videowänden aus den letzten Reihen, Blick aus den Türmen am Dach vorbei, Sicht von der Straße."""
    o = {"Höhen": {T[0]: tuple(round(f(dachhoehe(T, i / 24, T[3] + (T[4] - T[3]) * j / 48) for i in range(24 * T[2] + 1) for j in range(49)), 1) for f in (min, max)) for T in DACHTEILE}}
    reihen = {s: [(P(s, TRIB[s][0] + (TRIB[s][1] - TRIB[s][0]) * (k + .5) / 80, q["d"] + i * q["tief"]), h) for q in RAENGE[s] for i, h in enumerate(q["H"]) for k in range(80)] for s in TRIB}
    reihen["Ecke"] = [(eckpunkt(w / 20, i * ECKRANG[3]), ECKRANG[1] + i * ECKRANG[2]) for w in range(1, 31) for i in range(ECKRANG[0])]
    o["Untergurt über der Stufe, mindestens"] = {s: round(min(dach_bei(*p)[1] - h for p, h in v), 2) for s, v in reihen.items()}
    def frei(a, b, i):      # i = 1: unter dem Untergurt bleiben; i = 0: die Dachhaut nicht durchstoßen
        alt = None
        for t in range(1, 160):
            x, y, z = (a[k] + (b[k] - a[k]) * t / 160 for k in range(3)); q = dach_bei(x, z); neu = q and y > q[i]
            if i and neu or alt is not None and q and neu != alt: return False
            alt = neu
        return True
    wand = [(*ecke(0, TURM[1] - .8, sx), y) for sx in (1, -1) for y in BILD_Y]
    o["letzte Reihe, beide Videowände ganz frei"] = {s: f"{sum(all(frei((x, h + 1.2, z), (a, y, b), 1) for a, b, y in wand) for (x, z), h in v[-(30 if s == 'Ecke' else 80):])} von {30 if s == 'Ecke' else 80}" for s, v in reihen.items() if s != "Ecke"}
    o["Feld aus den Türmen, ohne vom Dach verdeckt zu sein, in %"] = {y: [round(100 * sum(frei((x, y + 1.6, z), (-LX + FELD[0] * i / 21, 0, -LZ + FELD[1] * j / 14), 0) for i in range(22) for j in range(15)) / 330) for x, z in (ecke(w, TURM[1] + .5) for w in (-6, 0, 6))] for y in TURM_BODEN}
    T = DACHTEILE[0]; o["Wellenberge an der Straße über der Sichtgrenze, höchstens m"] = round(max(dachhoehe(T, i / 24, d) for i in range(145) for d in (HINTEN,)) - strassenblick(), 1); return o


def strassenblick():
    """Höchster Punkt (y), der über der Hinterkante der Straßentribüne liegen darf, ohne von der anderen Straßenseite sichtbar zu sein."""
    ay, az = STRASSE + 1.7, FRONT + STRASSE_BREITE - .5; fy, fz = STRASSE + sum(STOCKWERKE) + MANSARDE - 1, FRONT - 1.9; f2 = (STRASSE + sum(STOCKWERKE) + MANSARDE, FRONT - HAUS_TIEFE / 2)
    m = max((fy - ay) / (az - fz), (f2[0] - ay) / (az - f2[1])); return round(ay + m * (az - VZ - HINTEN), 1)


def pruefen():
    z = zahlen(); print(json.dumps(z, ensure_ascii=False)); print("Unterrang: Stufen", [round(b - a, 3) for a, b in zip(HU, HU[1:])], "Umläufe", UMLAUF, "Oberkante", round(OBERKANTE, 2)); print("Sichtlinie C in mm (min, max):", sicht()); print("Neigung in Grad: unten bis", round(math.degrees(math.atan((HU[-1] - HU[-2]) / REIHE)), 1), "oben", round(math.degrees(math.atan(OBEN[3] / REIHE)), 1)); print("Sitze je Reihe höchstens:", REIHEN)
    for s, v in z["tribuenen"].items():
        n = GAENGE[s]; u, o = v["sitz"][0] + v["steh"] + v["rolli"], sum(v["sitz"][1:]) + v["gast"] + v["vip"]; w = GANG_STEH if steht(s) else GANG
        print(f"{s}: unten {u}, oben {o}; je Treppe unten rund {u / n:.0f} (fasst {w / 1.2 * 600:.0f}), oben {o / n:.0f} (fasst {GANG / 1.2 * 600:.0f}); Treppenläufe nötig {(u + o) / 600 * 1.2:.1f} m, vorhanden {TREPPEN[0] * TREPPEN[1] * TREPPEN[2]:.1f} m")
    n = ECKRANG[0]; c = [1000 * ((D := RAND[0] + i * REIHE + .3) * (ECKRANG[1] + (i + 1) * ECKRANG[2] + 1.2) / (D + REIHE) - ECKRANG[1] - i * ECKRANG[2] - 1.2) for i in range(n - 1)]
    print(f"Eckrang: {z['ecke']} Sitze, je Treppe zu jedem Zugang rund {z['ecke'] / ECKRANG[5] / 2:.0f} (fasst 600), Treppenläufe nötig {z['ecke'] / 500:.1f} m; Reserve Straße und West {38.4 - sum((sum(q['sitz']) + q['steh'] + q['rolli']) / 500 for q in (z['tribuenen']['Straße'], z['tribuenen']['West'])):.1f} m; C {min(c):.0f} bis {max(c):.0f} mm; Bande {sum(math.dist(p, q) for p, q in zip(BANDENWEG, BANDENWEG[1:])):.0f} m")
    a = z["summe"] / 600 * 1.2; n, innen, je = STADIONHAEUSER; b = 2 * (VX + HINTEN + .2) / n; w = 2.6 * b / round(b / 3) / 3; print(f"Ausgänge nötig {a:.1f} m, vorhanden {innen * je + len(ECKPORTALE)} Portale mit {(innen * je + len(ECKPORTALE)) * w:.1f} m und {2 * UFER_AUS:.0f} m am Ufer")
    m = sum(1 for a in gaenge("Ost") if gast("Ost", a)); print(f"Gäste: {z['gaeste']} Plätze = {100 * z['gaeste'] / z['summe']:.1f} %, davon {len(STEHER[('Ost', 0)])} Stehplätze = {100 * len(STEHER[('Ost', 0)]) / z['steh']:.1f} % aller Stehplätze; je Treppe unten {len(STEHER[('Ost', 0)]) / m:.0f} (fasst 1200), oben {len(SITZE[('Ost', 'gast')]) / m:.0f} (fasst 600); Treppenläufe nötig {z['gaeste'] / 500:.1f} m, vorhanden {2 * TREPPEN[1] * TREPPEN[2]:.1f} m. Heimteil Ost je Treppe unten {z['tribuenen']['Ost']['sitz'][0] / (GAENGE['Ost'] - m):.0f}")
    print(f"Presse {z['presse']} Plätze (Bundesliga: 125 fest, bis zu 58 zusätzlich), Logen {LOGEN[0]} mit {z['tribuenen']['Wasser']['vip']} Plätzen; Ersatzbänke {2 * BANK[0]:.1f} m auseinander, Sitze {VZ + 1.0 - LZ:.1f} m von der Seitenlinie; erste Reihe hinter der Bank sieht über das Dach (2,06 m) hinweg ab {(HU[BANK[4]] + 1.2 - 2.06) and RAND[0] + 2.7 - (HU[BANK[4]] + 1.2) * (2.7 - .4) / (HU[BANK[4]] + 1.2 - 2.06):.1f} m vor der Seitenlinie; Tunnelrampe {100 * STRASSE / (TUNNEL[3] - 4):.1f} %")
    m = WESTKURVE[4]; k = (m[0] + MUNDLOCH[1] + m[1]) // 2 - 1; print("Westkurve, Personen je Treppe zum unteren und oberen Zugang:", round(z["steh"] / GAENGE["West"] * k / len(HW)), round(z["steh"] / GAENGE["West"] * (1 - k / len(HW))), "(fasst 1200)")
    print("Westkurve: Neigung", round(math.degrees(math.atan(WESTKURVE[2] / WESTKURVE[3])), 1), "Grad, je Block zwischen zwei Treppen höchstens", max(sum(2 * int((b - a) * 2) for a, b in [freie("West", 0, i)[k]]) for i in (0,) for k in range(GAENGE["West"] + 1)) * len(HW), "Personen"); print("Videowand", TURM_BILD[2], "x", round(BILD_Y[1] - BILD_Y[0], 1), "m, Mitte bei y =", round(sum(BILD_Y) / 2, 1), "| Turm", TURM[0], "x", TURM[2] - TURM[1], "m, Oberkante über der Straße", [round(v - STRASSE, 1) for v in TURM_DACH]); print("Blick aus dem Turm, % des Feldes je Geschoss (drei Standorte):", turmblick()); print("Von der Straße unsichtbar bis y =", strassenblick(), "| Tribüne", round(OBERKANTE + 2, 1), "| Hausfirst", STRASSE + sum(STOCKWERKE) + MANSARDE)
    print("Maße gesamt:", 2 * (VX + HINTEN), "x", FRONT - KAI, "Dachpunkte", len(DACHPUNKTE))
    for k, v in dachpruefung().items(): print("Dach,", k + ":", v)
    print("Flutlicht:", lichtpruefung())
    for s, (n, a, b) in videoblick().items(): print(f"Videowand, {s}: {n} Plätze, Türme allein {a} ({100 * a / n:.1f} %), mit der Wand am Dach {b} ({100 * b / n:.1f} %)")
    print("\nInnenleben"); innenleben.pruefen()


# ---------------------------------------------------------------- Pläne
def dachschnitt(L, T, t, ort):
    """Dachhaut am Binder t, dazu gestrichelt der nächste Binder, an dem jede Linie andersherum steht."""
    q = [T[3] + (T[4] - T[3]) * j / 24 for j in range(25)]; k = T[4] - .6; y = DACHKOPF[T[0] == "Wasser"]; u = [q[0]] + q[4::4]
    L([(ort(d), dachhoehe(T, t + .5, d)) for d in q], c="#e0402c", w=.18, x='stroke-dasharray=".8 .5"')
    L([(ort(q[0]), dachhoehe(T, t, q[0]) - .4)] + [(ort(d), untergurt(T, t, d)) for d in u[1:]], c="#777", w=.25)
    for a, d in zip(u, u[1:]): L([(ort((a + d) / 2), dachhoehe(T, t, (a + d) / 2)), (ort(d), untergurt(T, t, d)), (ort(d), dachhoehe(T, t, d))], c="#777", w=.12)
    for d in (k, k - 6.2): L([(ort(k), y), (ort(d), untergurt(T, t, d))], c="#555", w=.4)
    L([(ort(d), dachhoehe(T, t, d)) for d in q], c="#e0402c", w=.45)


def svg_schnitt():
    z0, z1 = KAI - 22, FRONT + STRASSE_BREITE + 12; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{z0} -46 {z1 - z0} 56" font-family="Helvetica,Arial,sans-serif">', f'<title>Querschnitt durch das Stadion, 1 Einheit = 1 m</title><rect x="{z0}" y="-46" width="{z1 - z0}" height="56" fill="#eef3f6"/>']
    L = lambda p, f="none", c="#222", w=.15, x="": o.append(f'<polyline points="{" ".join(f"{a:.2f},{-b:.2f}" for a, b in p)}" fill="{f}" stroke="{c}" stroke-width="{w}" {x}/>')
    T = lambda x, y, t, a="middle", g=2, c="#222": o.append(f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{g}" text-anchor="{a}" fill="{c}">{t}</text>')
    L([(z0, WASSER), (KAI - .5, WASSER), (KAI - .5, -10), (z0, -10)], "#8fbdd0", "none"); S = STRASSE
    L([(KAI - .5, -10), (KAI - .5, S), (-VZ - 2.4, S), (-VZ - 2.4, 0), (VZ + 2.4, 0), (VZ + 2.4, S), (z1, S), (z1, -10)], "#cdbd9f", "#7d6d50"); L([(-LZ, 0), (LZ, 0)], c="#3f8a2c", w=.7)
    q = [(ecke(w, n)[1], turm_dach(n)) for w, n in turm_form()]; a, b = min(q), max(q); L([(b[0], S), b, a, (a[0], S), (b[0], S)], "#4f8fa3", "#17475a", .2, 'fill-opacity=".22" stroke-dasharray="1 .7"')
    for D_, t, s in ((DACHTEILE[0], 3, 1), (DACHTEILE[2], 3.5, -1)): dachschnitt(L, D_, t, lambda d: s * (VZ + d))
    for x, y in ((VZ + FLUTLICHT["seite"][0], FLUTLICHT["seite"][1]), (-VZ - FLUTLICHT["wasser"][0], FLUTLICHT["wasser"][1])): L([(x - .5, y + .3), (x + .5, y - .1)], c="#c98a00", w=.6); T(x, y - 2.2, "Lampe", g=1.4, c="#8a5f00")
    vw = VZ - DACHWAND[3]; L([(vw, DACHWAND[2]), (vw, DACHWAND[2] + DACHWAND[1])], c="#111", w=.7); T(vw - 1.2, DACHWAND[2] + 1.6, "Videowand", "end", 1.6)
    for y in TURM_BODEN: L([(a[0], y), (b[0], y)], c="#17475a", w=.1, x='stroke-dasharray="1 .7"')
    v = [ecke(w, TURM[1])[1] for w in (-7.25, 7.25)]; L([(v[0], BILD_Y[0]), (v[1], BILD_Y[0]), (v[1], BILD_Y[1]), (v[0], BILD_Y[1]), (v[0], BILD_Y[0])], "#222", "#222", .1, 'fill-opacity=".55"')
    for s in (-1, 1):
        am = s < 0; hh = HINTEN_WASSER if am else HINTEN; um = UMLAEUFE["Wasser" if am else "Straße"]
        for H, d0 in ((HU, 0), (HOW, OBEN_WASSER[2]) if am else (HO, OBEN[2])):
            p = [(s * (VZ + d0), H[0] - .9)]
            for i, y in enumerate(H): p += [(s * (VZ + d0 + i * REIHE), y), (s * (VZ + d0 + (i + 1) * REIHE), y)]
            p += [(s * (VZ + d0 + len(H) * REIHE), H[-1] - .7), (s * (VZ + d0 + 1.5), H[0] - .9)]; L(p, "#8d9298", "#333")
            for i, y in enumerate(H): o.append(f'<circle cx="{s * (VZ + d0 + i * REIHE + .45):.2f}" cy="{-(y + 1.1):.2f}" r=".2" fill="#8d2a26"/>')
        for y, d in zip(um[1:], (16, LOGEN[2] + 1.7, OBEN_WASSER[2] + 7.2) if am else (16, OBEN[2] + 8)): L([(s * (VZ + d), y - .15), (s * (VZ + hh), y - .15)], c="#555", w=.35)
        for d, y in ((9, HU[11]), (16.35, LOGE_Y), (27.2, HOW[7])) if am else ((9, HU[11]), (17.2, UMLAUF[2]), (24, HO[13])): L([(s * (VZ + d), S), (s * (VZ + d), y - .4)], c="#777", w=.4)
        k = OBERKANTE_WASSER + 2 if am else S + sum(STOCKWERKE) + MANSARDE; L([(s * (VZ + hh - .5), S), (s * (VZ + hh - .5), k)], c="#555", w=.6)
        o.append(f'<circle cx="{s * (VZ + hh - .5)}" cy="{-(k + .4)}" r=".55" fill="none" stroke="#222" stroke-width=".2"/>')
    h = S + sum(STOCKWERKE); d = LOGEN[2]; g = d + LOGEN[1] * LOGEN[3]
    L([(-VZ - d, HL[0] - .5), (-VZ - d, HL[0]), (-VZ - d - .85, HL[0]), (-VZ - d - .85, HL[1]), (-VZ - g, HL[1]), (-VZ - g, LOGE_Y), (-VZ - g, LOGE_Y - .5), (-VZ - d, HL[0] - .5)], "#8d9298", "#333")
    L([(-VZ - g, LOGE_Y), (-VZ - g, LOGEN_DECKE), (-VZ - g - LOGEN[5], LOGEN_DECKE), (-VZ - g - LOGEN[5], LOGE_Y), (-VZ - g, LOGE_Y)], "#f3dfa8", "#6b4c10", .2)
    for i, y in enumerate(HL): o.append(f'<circle cx="{-VZ - d - i * .85 - .5:.2f}" cy="{-(y + 1.1):.2f}" r=".2" fill="#222"/>')
    for k in range(PRESSE[1]): i = PRESSE[0] + 2 * k; a = VZ + OBEN[2] + i * REIHE + .22; L([(a, HO[i + 1] + .7), (a + .6, HO[i + 1] + .7)], c="#1c5f86", w=.25)
    a = VZ + TUNNEL[1] * REIHE; b = VZ + TUNNEL[3]; L([(VZ - 2.6, 2.7), (a, 2.75), (b, S + 2.75), (b, S), (VZ + 4, 0), (VZ - 2.6, 0)], "#a3271d", "#5b120c", .15, 'fill-opacity=".55"')
    za = -(VZ + HINTEN_WASSER + WASSERFRONT)
    for a, b in ((S, UMLAUF[1]), (UMLAUF[1], UMLAUF[2])): L([(za, a), (za + WASSERFRONT, a), (za + WASSERFRONT, b), (za, b), (za, a)], "#bfe3ee", "#17475a", .18)
    L([(za + WASSERFRONT, S), (-VZ - 18.6, S), (-VZ - 18.6, UMLAUF[1] - .4), (za + WASSERFRONT, UMLAUF[1] - .4)], "#bfe3ee", "#17475a", .18, 'fill-opacity=".6"'); L([(-VZ - HINTEN_WASSER - .1, UMLAUF[2]), (-VZ - HINTEN_WASSER - .1, OBERKANTE_WASSER + 1.1)], c="#17475a", w=.3)
    for y in (UMLAUF[1], UMLAUF[2]): L([(za - .3, y - .2), (za + .3, y - .2)], c="#e0402c", w=.5)
    a, y1 = FRONT, h + MANSARDE - 1; L([(a, S), (a, h), (a + .9, h), (a + .3, h + .2), (a - 1.9, y1), (a - HAUS_TIEFE / 2, y1 + 1), (a - HAUS_TIEFE - .6, y1), (a - HAUS_TIEFE - .6, y1 - .4), (a - 2.2, y1 - .4), (a - .5, h), (a - .5, S), (a, S)], "#dccbaa", "#6b5a3a")
    for y in UMLAUF[1:]: L([(VZ + HINTEN, y - .15), (VZ + HINTEN + GALERIE, y - .15)], c="#555", w=.35)
    a = FRONT + STRASSE_BREITE; b = a + HAUS_TIEFE; L([(a, S), (a, h), (a - .9, h), (a - .3, h + .2), (a + 1.9, y1), ((a + b) / 2, y1 + 1), (b - 1.9, y1), (b, h + .2), (b, S)], "#dccbaa", "#6b5a3a"); y = S
    for g in STOCKWERKE: y += g; L([(a, y), (b, y)], c="#6b5a3a", w=.12)
    y = strassenblick(); az = FRONT + STRASSE_BREITE - .5; L([(az, S + 1.7), (VZ + HINTEN, y)], c="#b3261e", w=.14, x='stroke-dasharray=".8 .6"'); o.append(f'<circle cx="{az}" cy="{-(S + 1.7)}" r=".35" fill="#b3261e"/>'); T(VZ + HINTEN + 3, y + 3.4, "Blick von der Straße: Nur die", "start", 1.6, "#b3261e"); T(VZ + HINTEN + 3, y + 1.4, "Wellenberge ragen darüber", "start", 1.6, "#b3261e"); T(0, 33, "Dach: durchgezogen am Binder, gestrichelt am nächsten", c="#e0402c", g=1.7)
    T(0, 1.2, "Spielfeld, 1,5 m unter der Straße"); T(FRONT - 3.2, 4, "Halle", g=1.6); T(FRONT + STRASSE_BREITE / 2, 3, "Straße"); T(z0 + 10, -4.5, "Wasser", c="#17475a"); T(-38, 42.4, "Turm mit Videowand (dahinter)", c="#17475a"); T(KAI + 4.5, 3.4, "Ufer", g=1.6); T(-VZ - 27, 3.6, "Bar, Shop", g=1.4, c="#17475a"); T(za + 3.2, 9.6, "Restau-", g=1.3, c="#17475a"); T(za + 3.2, 8.3, "rant", g=1.3, c="#17475a"); T(-VZ - HINTEN_WASSER - 1, 14.2, "Terrasse", "end", 1.4, "#17475a"); T(-38, 13.4, "VIP-Logen", "start", c="#6b4c10"); L([(-38.4, 14), (-VZ - g - 1, 14.2)], c="#6b4c10", w=.12); T(-38, 9, "Wassertribüne", "start"); T(38, 9, "Straßentribüne", "end"); T(VZ + 13, 21.2, "Presse", "end", c="#1c5f86"); T(VZ - 3.5, 3.4, "Spielertunnel", "end", 1.7, "#a3271d")
    L([(z0 + 3, -8.4), (z0 + 23, -8.4)], w=.3); T(z0 + 13, -7.6, "20 m", g=1.6); return "\n".join(o + ["</svg>"])


def svg_grundriss():
    X = VX + HINTEN; x0, x1, z0, z1 = -X - 26, X + 26, KAI - 20, FRONT + STRASSE_BREITE + 10
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {z0:.1f} {x1 - x0:.1f} {z1 - z0:.1f}" font-family="Helvetica,Arial,sans-serif">', f'<title>Grundriss des Stadions, 1 Einheit = 1 m</title><rect x="{x0:.1f}" y="{z0:.1f}" width="{x1 - x0:.1f}" height="{z1 - z0:.1f}" fill="#e6e0d5"/>']
    R = lambda a, b, c, d, f, s="none", w=.2: o.append(f'<rect x="{min(a, b):.2f}" y="{min(c, d):.2f}" width="{abs(b - a):.2f}" height="{abs(d - c):.2f}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')
    T = lambda x, z, t, g=3, c="#222", w=0: o.append(f'<text x="{x:.1f}" y="{z:.1f}" font-size="{g}" text-anchor="middle" fill="{c}"' + (f' transform="rotate({w} {x} {z})"' if w else "") + f'>{t}</text>')
    R(x0, x1, z0, KAI, "#8fbdd0"); T(0, KAI - 9, "Wasser", 4, "#17475a"); R(x0, x1, FRONT + 5, FRONT + STRASSE_BREITE - 5, "#5a5d62"); T(0, FRONT + 12, "Straße", 3.4, "#fff")
    for sx in (-1, 1): R(sx * (X + GASSE), sx * (X + 26), -60, 66, "#cbb98f", "#8a7850")
    b = 2 * (X + .2) / STADIONHAEUSER[0]; haeuser = len(o)
    for i in range(-2, STADIONHAEUSER[0] + 2):
        a = -X - .2 + i * b; R(a, a + b, FRONT - HAUS_TIEFE, FRONT, "#dcc48c" if 0 <= i < STADIONHAEUSER[0] else "#cbb98f", "#8a7850"); n = round(b / 3); drin = abs(i - (STADIONHAEUSER[0] - 1) / 2) < STADIONHAEUSER[1] / 2
        if 0 <= i < STADIONHAEUSER[0] and not drin: m = a + (n // 2 + .5) * b / n; R(m - 1.3, m + 1.3, FRONT - HAUS_TIEFE, FRONT, "#fff")
        if drin:
            R(a, a + b, FRONT - HALLE, FRONT, "#f3e6c6", "#8a7850")
            for k in range((n - STADIONHAEUSER[2]) // 2, (n + STADIONHAEUSER[2]) // 2): m = a + (k + .5) * b / n; R(m - 1.3, m + 1.3, FRONT - .7, FRONT + .3, "#fff")
        R(a, a + b, FRONT + STRASSE_BREITE, z1, "#cbb98f", "#8a7850")
    rund = rundbau(); xs = rund[0][0]      # runde Ecke
    P2 = lambda q, f, s="none", w=.2: o.append(f'<polygon points="{" ".join(f"{x:.2f},{z:.2f}" for x, z in q)}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')
    P2([(x0, FRONT + 5), (xs, FRONT + 5), (xs, FRONT - HAUS_TIEFE - .2), (x0, FRONT - HAUS_TIEFE - .2)], "#e6e0d5"); R(-X - GASSE, x0, 60, FRONT, "#cbb98f", "#8a7850"); bogen = lambda d: [eckpunkt(math.pi / 2 * i / 24, d) for i in range(25)]
    P2(rund + bogen(HINTEN)[::-1], "#dcc48c", "#8a7850"); P2(bogen(0) + bogen(ECKRANG[0] * ECKRANG[3])[::-1], "#b9696a"); P2(bogen(ECKRANG[0] * ECKRANG[3]) + bogen(HINTEN)[::-1], "#9a9a98")
    for k in range(ECKRANG[5]): (a, b_), (c, d) = (eckpunkt(math.pi / 2 * (k + .5) / ECKRANG[5], q) for q in (0, ECKRANG[0] * ECKRANG[3])); o.append(f'<line x1="{a:.2f}" y1="{b_:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#f4ead2" stroke-width="1.2"/>')
    T(-71, 52, "Eckrang", 3.2, "#fff", 45)
    R(52.7, 90.6, 41.6, FRONT - HAUS_TIEFE, "#a9c58b", "#5c7d3c"); lx, lz, lb = LEINWAND[:3]; R(lx - .5, lx + .3, lz - lb / 2, lz + lb / 2, "#111"); o.append('<circle cx="87" cy="49.5" r="3.3" fill="#f3e6c6" stroke="#8a7850" stroke-width=".2"/>'); [R(87, 89.6, z - 1.6, z + 1.6, "#b8332a") for z in (55.6, 60, 64)]
    for k in (13.5, 16.5, 19.5, 22.5): o.append(f'<path d="M{lx + k * math.cos(.4):.2f} {lz - k * math.sin(.4):.2f}A{k} {k} 0 0 1 {lx + k * math.cos(.4):.2f} {lz + k * math.sin(.4):.2f}" fill="none" stroke="#6b4c10" stroke-width=".7"/>')
    T(72, 45.2, "Stadionpark", 2.8); T(59, 54.3, "Leinwand", 1.7, "#222", 90); T(87, 50.2, "Bar", 1.9); T(83.3, FRONT + 4, "Eingang Park", 2)
    T(0, FRONT - 2.4, "Eingangshalle in den Häusern", 2.6)
    zi = -VZ - HINTEN_WASSER; p = uferbogen(-1)[::-1] + uferbogen(1); b = TURM[0] / 2; q = [ecke(-b, TURM[1]), (VX, ecke(-b, TURM[1])[1]), (VX, zi)]; q += [(-x, z) for x, z in q[::-1]]
    o.append(f'<polygon points="{" ".join(f"{x:.2f},{z:.2f}" for x, z in p + q)}" fill="#a9d8e6" stroke="#17475a" stroke-width=".4"/>')
    for sx in (-1, 1): o.append(f'<polygon points="{" ".join(f"{sx * x:.2f},{z:.2f}" for x, z in ((VX + 13.4, -VZ), (X, -VZ), (ecke(6.24, 33.24)), ecke(b, TURM[2] - 6), ecke(b, TURM[1])))}" fill="#a9d8e6" stroke="#17475a" stroke-width=".4"/>')
    for s in TRIB:
        l, r = TRIB[s]; letzter = RAENGE[s][-1]; e1 = letzter["d"] + len(letzter["H"]) * letzter["tief"]; w = GANG_STEH if steht(s) else GANG
        v = letzter["d"] if not steht(s) else 12.8
        for d0, d1, f in ((0, v, "#b9696a"), (v, e1, "#8f3b3d"), (e1, hin(s), "#9a9a98")): (a, c), (e, g) = P(s, l, d0), P(s, r, d1); R(a, e, c, g, "#d79a3c" if steht(s) and d1 < HINTEN else f)
        if s == "Ost": R(VX, VX + OBEN[2], GAST_AB, r, "#d79a3c"); R(VX + OBEN[2], VX + e1, GAST_AB, r, "#5c6f86")
        if s == "Wasser": R(l, r, -VZ - 16, -VZ - LOGEN[2], "#222"); R(l, r, -VZ - v, -VZ - 16, "#f3dfa8", "#6b4c10")
        for u in gaenge(s):
            (a, c), (e, g) = P(s, u - w / 2, 0), P(s, u + w / 2, e1); R(a, e, c, g, "#f4ead2")
            for m in letzter["loch"]: d0 = letzter["d"] + (m + 1) * letzter["tief"]; (a, c), (e, g) = P(s, u + w / 2, d0), P(s, u + w / 2 + mund(s), d0 + MUNDLOCH[1] * letzter["tief"]); R(a, e, c, g, "#2c2c2e")
    a = VZ + OBEN[2]; [R(q * .6, q * 14.4, a + PRESSE[0] * REIHE, a + UNTEN[0] * REIHE, "#1c5f86") for q in (-1, 1)]; R(-TUNNEL[0], TUNNEL[0], VZ - 2.6, VZ + 6.4, "#a3271d", "#fff"); R(VX, VX + HINTEN, GAST_AB - .3, GAST_AB + .3, "#fff")
    for sx in (-1, 1): o.append(f'<polygon points="{" ".join(f"{x:.2f},{z:.2f}" for x, z in ((sx * VX, -VZ), (sx * (VX + 13.4), -VZ), ecke(8, 11, sx), ecke(-8, 11, sx), (sx * VX, -VZ - 13.4)))}" fill="#a9d8e6" stroke="#17475a" stroke-width=".3"/>')      # Glasdach vor dem Turm
    for q in (-1, 1): R(q * BANK[0], q * bank_ende(), VZ, VZ + 2.4, "#fff", "#222")
    for sx in (-1, 1):
        o.append(f'<polygon points="{" ".join("%.2f,%.2f" % ecke(w, n, sx) for w, n in turm_form())}" fill="#5fa3b8" stroke="#17475a" stroke-width=".5"/>'); (a, b), (c, d) = ecke(-TURM_BILD[2] / 2, TURM[1] - .5, sx), ecke(TURM_BILD[2] / 2, TURM[1] - .5, sx); o.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#111" stroke-width="1.4"/>'); T(*ecke(0, 24, sx), "Turm", 3.4, "#fff")
    R(-LX, LX, -LZ, LZ, "#4f9a3a", "#fff", .4); o.append('<path d="M0 -34V34M-52.5 -20.16h16.5v40.32h-16.5M52.5 -20.16h-16.5v40.32h16.5" fill="none" stroke="#fff" stroke-width=".4"/><circle r="9.15" fill="none" stroke="#fff" stroke-width=".4"/>')
    o.append(f'<polyline points="{" ".join(f"{x:.2f},{z:.2f}" for x, z in BANDENWEG)}" fill="none" stroke="#1c5f86" stroke-width=".6"/>')
    m = VZ + 20.6; T(-33, m, "Straßentribüne", 3.2, "#fff"); T(7.5, m + 5.4, "Presse", 2.6, "#fff"); T(0, -VZ - 32, "Wassertribüne", 3.2, "#fff"); T(0, -VZ - 17.6, "VIP-Logen", 2.4); T(0, VZ - 4, "Bänke und Tunnel", 2); T(VX + 21, -19, "Osttribüne", 3.2, "#fff", 90); T(VX + 20, 19, "Gäste: Sitze", 2.8, "#fff", 90); T(VX + 6, 19, "Gäste: Stehplätze", 2.6, "#222", 90); T(-VX - 20, -4, "Westkurve, nur Stehplätze", 3.2, "#222", -90); T(0, KAI + 5.6, "Uferweg", 2.6); T(0, -VZ - HINTEN_WASSER - 2.4, "Glasfront: Buden, Bars, Shops, Restaurant", 2.6, "#17475a")
    o.append(f'<line x1="{x0 + 4}" y1="{z0 + 6}" x2="{x0 + 24}" y2="{z0 + 6}" stroke="#222" stroke-width=".5"/>'); T(x0 + 14, z0 + 4.8, "20 m", 2.6); return "\n".join(o + ["</svg>"])


def svg_kurve():
    x0, x1 = -VX - HINTEN - 6, -LX + 14; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} -36 {x1 - x0} 41" font-family="Helvetica,Arial,sans-serif"><title>Schnitt durch die Westkurve, 1 Einheit = 1 m</title><rect x="{x0}" y="-36" width="{x1 - x0}" height="41" fill="#eef3f6"/>']; S = STRASSE; UM = UMLAEUFE["West"]
    L = lambda p, f="none", c="#222", w=.12: o.append(f'<polyline points="{" ".join(f"{a:.2f},{-b:.2f}" for a, b in p)}" fill="{f}" stroke="{c}" stroke-width="{w}"/>')
    T = lambda x, y, t, g=1.3, a="middle": o.append(f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{g}" text-anchor="{a}">{t}</text>')
    L([(x0, -5), (x0, S), (-VX - 2.4, S), (-VX - 2.4, 0), (x1, 0), (x1, -5)], "#cdbd9f", "#7d6d50"); L([(-LX, 0), (x1, 0)], c="#3f8a2c", w=.5); p = [(-VX, 0)]
    for i, y in enumerate(HW):
        a = -VX - i * WESTKURVE[3]; b = a - WESTKURVE[3] / 2; h = y + WESTKURVE[2] / 2; p += [(a, y), (b, y), (b, h), (b - WESTKURVE[3] / 2, h)]
        o += [f'<circle cx="{c - .18:.2f}" cy="{-(q + 1.62):.2f}" r=".12" fill="#8d2a26"/><line x1="{c - .18:.2f}" y1="{-q:.2f}" x2="{c - .18:.2f}" y2="{-(q + 1.45):.2f}" stroke="#8d2a26" stroke-width=".16"/>' for c, q in ((a, y), (b, h))]
        if i and i % 2 == 0: L([(a, y), (a, y + 1.1)], c="#333", w=.1)
    e = -VX - len(HW) * WESTKURVE[3]; L(p + [(-VX - HINTEN, HW[-1]), (-VX - HINTEN, HW[-1] - .7), (e, HW[-1] - .9), (-VX - 1.5, 0)], "#d79a3c", "#5a3d10")
    for y, m in zip(UM[1:], WESTKURVE[4]): L([(-VX - (m + 1) * WESTKURVE[3], y - .15), (-VX - HINTEN, y - .15)], c="#555", w=.3)
    L([(-VX - HINTEN + .5, S), (-VX - HINTEN + .6, DACHKOPF[0])], c="#555", w=.6); [L([(-VX - d, S), (-VX - d, y)], c="#777", w=.4) for d, y in ((9, HW[11] - .9), (17.2, UM[2] - .3), (24, HW[30] - .9))]
    dachschnitt(lambda p, f="none", c="#222", w=.12, x="": o.append(f'<polyline points="{" ".join(f"{a:.2f},{-b:.2f}" for a, b in p)}" fill="{f}" stroke="{c}" stroke-width="{w}" {x}/>'), DACHTEILE[0], 10, lambda d: -VX - d)
    L([(-VX - FLUTLICHT["ende"][0] - .4, FLUTLICHT["ende"][1] + .2), (-VX - FLUTLICHT["ende"][0] + .4, FLUTLICHT["ende"][1] - .2)], c="#c98a00", w=.5); T(-VX + 1, FLUTLICHT["ende"][1] - 1.6, "Lampe", a="start")
    T(-VX + 3, 15, "Westkurve: ein Rang,", a="start"); T(-VX + 3, 13.2, f"{WESTKURVE[0] * 2} Stehstufen, {math.degrees(math.atan(WESTKURVE[2] / WESTKURVE[3])):.0f}° steil".replace(".", ","), a="start"); T(-LX + 6, .5, "Spielfeld", 1.1); L([(x1 - 13, -3.4), (x1 - 3, -3.4)], w=.25); T(x1 - 8, -3, "10 m", 1); return "\n".join(o + ["</svg>"])


if __name__ == "__main__":
    for s in TRIB: tribuene(s)
    eckrang(); logen(); gaestezaun(); pressetribuene(); tunnel(); spielfeld(); verbindungen(1); verbindungen(-1); turm(1); turm(-1); turmfuss(1); turmfuss(-1); bauteile(); stadt(); wasserfront(); dach(); verkleidung("Ost"); verkleidung("West"); flutlicht(); dachwand(); innenleben.bauen(sys.modules[__name__])
    if "--pruefen" in sys.argv: pruefen(); sys.exit()
    g = glb(); (HIER / "Fussballstadion.glb").write_bytes(g); (HIER / "Fussballstadion Schnitt.svg").write_text(svg_schnitt(), encoding="utf-8"); (HIER / "Fussballstadion Grundriss.svg").write_text(svg_grundriss(), encoding="utf-8"); (HIER / "Fussballstadion Westkurve.svg").write_text(svg_kurve(), encoding="utf-8")
    for name, blatt in innenleben.plaene().items(): (HIER / name).write_text(blatt, encoding="utf-8")
    v = HIER / "ansicht_vorlage.html"
    if v.exists(): (HIER / "Fussballstadion_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()).replace("@@DATEN@@", json.dumps(daten(), separators=(",", ":"))).replace("@@ZAHLEN@@", json.dumps(zahlen())), encoding="utf-8")
    je = {n: sum(len(d) for _, d in t.values()) for n, t in MODULE.items()}; print("Dreiecke fest:", sum(len(d) for _, d in TEILE.values()), "wiederholt:", sum(je[k[0]] for k in KNOTEN), "Standorte:", len(KNOTEN), f"{len(g) / 1e6:.1f} MB", "Plätze:", zahlen()["summe"])
