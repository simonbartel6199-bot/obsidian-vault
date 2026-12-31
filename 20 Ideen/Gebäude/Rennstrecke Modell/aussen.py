"""Baut alles außerhalb des Ovals: Eingänge, Einlass, Parkplätze, Zufahrten, Bäume und den Umgebungsplan.

Wird von umfeld.py benutzt. Geändert wird nur der Block MASSE. x = Ost, y = Nord, Meter.
"""
import math, random

# ---------------------------------------------------------------- MASSE
EINGAENGE = (-3, -1.5, 0, 1.5, 3)       # Lage an der Haupttribüne in Abständen der Treppentürme
EINGANG = dict(breite=44.0, e0=66.0, e1=88.0, hoch=21.0)     # Eingangsbau; e = Abstand von der Mauer
EINLASS = (103.0, 110.0, 36.0)          # Kontrolle: Abstand von, bis, Breite
RING = (124.0, 12.0)                    # Ringstraße hinter dem Vorplatz: Mitte, Breite
STELLPLATZ, GASSE = (2.7, 5.2), 7.5     # je Auto; Fahrgasse
SUED_X = ((-619, -429), (-417, -227), (-215, -25), (25, 215), (227, 417), (429, 619))
SUED_Y = ((-657, -495), (-831, -669), (-1005, -843))
NORD_X, NORD_Y = ((-428, -223), (-211, -6), (6, 211), (223, 428)), (350, 490)
SPUREN = ((-221, 4), (221, 3))          # Einfahrten von der Landstraße: x, Spuren
SPUR = 3.6
LANDSTRASSE_Y, WEST_X = -1090.0, -760.0
NAH = (("Busse", -300, -172, -462, -402), ("Behindertenplätze West", -152, -44, -462, -408), ("Behindertenplätze Ost", 44, 152, -462, -408),
       ("Taxi und Mitfahrer", 172, 300, -462, -402), ("Motorräder", -352, -312, -462, -400), ("Besucher", 592, 652, -462, -402))
PERSONEN_JE_AUTO = 2.5
VERWALTUNG = (455, 507, -431, -407, 4, 4.0)   # x von, bis, y von, bis, Geschosse, Geschosshöhe; unten der Fanshop
RUNDBAU = (521, -419, 14.5, 13.5)       # Eingang: Mitte x, y, Radius, Höhe
MUSEUM = (534, 582, -438, -400, 9.0)    # x von, bis, y von, bis, Höhe
FANSHOP_BREITE = 24.0                   # Osthälfte des Erdgeschosses
# ----------------------------------------------------------------------
ASPHALT, SCHOTTER, GRAS, PFLASTER = (.36, .37, .39), (.60, .57, .51), (.42, .55, .29), (.66, .64, .60)
STAHL, ROT, BLAU = (.62, .65, .68), (.78, .20, .17), (.16, .27, .47)
ART = {"Asphalt": ASPHALT, "Schotter": SCHOTTER, "Gras": GRAS}


class Aussen:
    def __init__(self, U):
        self.U, self.R = U, U.R; self.zufall = random.Random(9); self.schilder, self.baeume = [], []
        self.felder = []
        for k, (y0, y1) in enumerate(SUED_Y):
            for i, (x0, x1) in enumerate(SUED_X): self.felder.append((f"P{k * 6 + i + 1}", x0, x1, y0, y1, ("Asphalt", "Schotter", "Gras")[k]))
        for i, (x0, x1) in enumerate(NORD_X): self.felder.append((f"N{i + 1}", x0, x1, *NORD_Y, "Schotter"))
        self.bahn = [(-221, -480), (-221, -837), (221, -837), (221, -480)]

    @staticmethod
    def zahl(f):
        """Autos auf einem Feld: Doppelreihen mit Gasse, eine Querfahrt in der Mitte (8 m)."""
        _, x0, x1, y0, y1, _ = f; b, t = STELLPLATZ
        return int((x1 - x0 - 8) / 2 / b) * 2 * int((y1 - y0) / (2 * t + GASSE)) * 2

    def eingang_s(self): a = self.U.s_haupt; return [k * (2 * a - 70) / 7 for k in EINGAENGE]

    def schild(self, x, y, z, grad, b, h, text, farbe): self.schilder.append([round(x, 2), round(y, 2), round(z, 2), round(grad, 1), b, h, text, farbe])

    def nach_aussen(self, s):
        w = self.R.oval(s)[2]; return math.degrees(math.atan2(math.sin(w), -math.cos(w)))

    def platte(self, name, farbe, x0, x1, y0, y1, z): self.R.sammle(name, farbe, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2), (0, 2, 3)])

    def eingaenge(self):
        U, R = self.U, self.R; m = EINGANG; b = m["breite"] / 2; e0, e1, h = m["e0"], m["e1"], m["hoch"]; W, G = R.WEISS, R.GLAS
        for n, s in enumerate(self.eingang_s(), 1):
            U.bogen("Eingang", W, s - b, s + b, e0, e1, -.3, h, 11); U.bogen("Eingang Glas", G, s - b + 2, s + b - 2, e1 - .1, e1 + .15, 5.6, h - 3.4, 10)
            U.bogen("Eingang Band", ROT, s - b - .1, s + b + .1, e0 - .1, e1 + .3, h - 2.6, h + .3, 11)
            U.bogen("Eingang Tueren", R.DUNKEL, s - b + 4, s + b - 4, e1 - .1, e1 + .12, 0, 4.2, 9)
            for i in range(9): u = s - b + 2 + i * (2 * b - 4) / 8; U.bogen("Eingang", W, u - .18, u + .18, e1 + .1, e1 + .5, 0, h - 2.6, 1)
            for z in (9.6, 13.6): U.bogen("Eingang", W, s - b + 2, s + b - 2, e1 + .1, e1 + .4, z, z + .45, 10)
            U.bogen("Eingang", W, s - b + 2, s + b - 2, e1, e1 + 7, 4.8, 5.4, 10)              # Vordach
            for u in (-b + 4, -b / 3, b / 3, b - 4): U.bogen("Eingang", STAHL, s + u - .2, s + u + .2, e1 + 6, e1 + 6.4, -.1, 4.8, 1)
            for v in (-1, 1):                                                                    # Rolltreppen in Röhren an beiden Seiten
                for lauf in (0, 1):
                    a, c, z0, z1 = (s + v * (b + 24), s + v * b, 0, 9.6) if not lauf else (s + v * b, s + v * (b + 18), 9.6, 16.4); e = e0 + 9.5 + 7 * lauf
                    q = [U.p(t, k, z + o) for t, z in ((a, z0), (c, z1)) for k, o in ((e, 0), (e + 3.6, 0), (e + 3.6, 3.1), (e, 3.1))]
                    R.sammle("Rolltreppen", G if not lauf else (.80, .82, .84), q, [t for i in range(4) for j in [(i + 1) % 4] for t in ((i, j, i + 4), (j, j + 4, i + 4))] + [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)])
            x, y, _ = U.p(s, e1 + .55, 0); self.schild(x, y, h - 1.3, self.nach_aussen(s), 22, 2.2, f"EINGANG {n}", "#c8372d")
            # Einlass mit Drehkreuzen
            f0, f1, l = EINLASS
            U.bogen("Einlass Dach", W, s - l / 2, s + l / 2, f0, f1, 4.0, 4.4, 9)
            for i in range(9):
                u = s - l / 2 + 1 + i * (l - 2) / 8; U.bogen("Einlass", STAHL, u - .12, u + .12, f0 + 3, f0 + 3.3, -.1, 4, 1); U.bogen("Einlass", STAHL if i % 2 else ROT, u + 1.0, u + 1.7, f0 + 2.4, f0 + 4.6, -.1, 1.15, 1)
            x, y, _ = U.p(s, f1 + .1, 0); self.schild(x, y, 5.0, self.nach_aussen(s), 7, 1.2, f"TOR {n}", "#294a78")
            for i in range(4): x, y, _ = U.p(s - 24 + i * 16, f1 + 1.5, 0); U.leuchte(x, y, 6, 2, -.1)
            for _ in range(26): U.mensch(*U.p(s + self.zufall.gauss(0, 11), self.zufall.uniform(92, 122), 0)[:2], -.12)
        # Zaun zwischen den Toren
        g = [-U.s_haupt - 25] + [x for s in self.eingang_s() for x in (s - EINLASS[2] / 2, s + EINLASS[2] / 2)] + [U.s_haupt + 25]
        for a, c in zip(g[::2], g[1::2]):
            S = R.linie(a, c, 6)
            for z in (.1, 1.1, 2.1): U.streifen("Einlass Zaun", STAHL, S, (111, z), (111, z + .07))
            for s in S: U.bogen("Einlass Zaun", STAHL, s - .05, s + .05, 110.95, 111.05, -.1, 2.2, 1)
        # kleiner Eingang an der Gegengeraden
        m = R.OVAL_LAENGE / 2
        U.bogen("Eingang", W, m - 12, m + 12, 40, 52, -.3, 9, 12); U.bogen("Eingang Glas", G, m - 10, m + 10, 51.9, 52.15, 4.4, 7, 10); U.bogen("Eingang Tueren", R.DUNKEL, m - 9, m + 9, 51.9, 52.12, 0, 3.6, 9); U.bogen("Eingang Band", ROT, m - 12.1, m + 12.1, 39.9, 52.3, 7.4, 9.3, 12)
        x, y, _ = U.p(m, 52.5, 0); self.schild(x, y, 8.2, self.nach_aussen(m), 12, 1.3, "EINGANG NORD", "#c8372d")
        for _ in range(24): U.mensch(*U.p(m + self.zufall.gauss(0, 14), self.zufall.uniform(54, 66), 0)[:2], -.12)

    def strassen(self):
        U = self.U; w = lambda p, b, z=-.24, f=ASPHALT: U.weg(p, b, f, z)
        S = self.R.linie(-U.s_haupt - 45, U.s_haupt + 45, 10); e, b = RING; U.streifen("Wege", ASPHALT, S, (e - b / 2, -.23), (e + b / 2, -.23)); U.streifen("Strassenlinien", (.95, .95, .95), S, (e - .1, -.20), (e + .1, -.20))
        U.streifen("Vorplatz", (.58, .58, .57), S, (111, -.21), (118, -.21))
        # Ringstraße an die Südallee anschließen
        for v, i in ((-1, 0), (1, -1)): x, y, _ = U.p(S[i], e, 0); w(U.weich([(x, y), (x + v * 22, y - 22), (v * 423, -440), (v * 423, -480)]), b)
        w([(WEST_X, -480), (660, -480)], 14)
        for y in (-663, -837): w([(-632, y), (632, y)], 12)
        for x in (-626, -423, -221, 221, 423, 626): w([(x, -480), (x, -1013)], 12)
        w([(-640, -1013), (640, -1013)], 14); w([(-2400, LANDSTRASSE_Y), (2400, LANDSTRASSE_Y)], 15); w([(WEST_X, 338), (WEST_X, LANDSTRASSE_Y)], 9); w([(WEST_X, 338), (460, 338)], 10)
        for x in (-217, 0, 217): w([(x, 338), (x, 490)], 11 if x else 11)
        for x in range(-2380, 2380, 14): self.platte("Strassenlinien", (.95, .95, .95), x, x + 6, LANDSTRASSE_Y - .1, LANDSTRASSE_Y + .1, -.20)
        for x in range(-740, 650, 14): self.platte("Strassenlinien", (.95, .95, .95), x, x + 6, -480.08, -479.92, -.20)
        # Einfahrten mit Dach und Spuren
        for x, n in SPUREN:
            b = n * SPUR + 4; w([(x, LANDSTRASSE_Y), (x, -1013)], b)
            for i in range(n + 1): u = x + (i - n / 2) * SPUR; self.platte("Strassenlinien", (.95, .95, .95), u - .08, u + .08, -1080, -1022, -.20)
            q = self.R.quader; q("Einfahrt", self.R.WEISS, x - b / 2 - 2, x + b / 2 + 2, -1052, -1043, 5.2, 5.8); q("Einfahrt Band", ROT, x - b / 2 - 2.1, x + b / 2 + 2.1, -1052.1, -1051.8, 5.0, 6.6)
            for v in (-1, 1): q("Einfahrt", STAHL, x + v * (b / 2 + 1) - .25, x + v * (b / 2 + 1) + .25, -1048, -1047.5, -.3, 5.2)
            self.schild(x, -1052.4, 5.8, 180, b + 3, 1.4, "EINFAHRT WEST" if x < 0 else "EINFAHRT OST", "#c8372d")
            for i in range(n): u = x + (i + .5 - n / 2) * SPUR; self.R.quader("Einfahrt", ROT, u - 1.55, u - 1.35, -1046, -1045, -.3, .8)
        # Tunnelzufahrt an die Weststraße anschließen, Kontrolle für Camper, Teams und Lieferungen
        t = U.tunnel_masse(); L = t["aussen"] - t["lang"]; P = lambda a, c=0: (t["x"] + t["u"][0] * a - t["u"][1] * c, t["y"] + t["u"][1] * a + t["u"][0] * c)
        w([P(L - 255), P(L - 318)], 9)
        a, w0 = L - 150, t["w"]; k = U.kasten; x, y = P(a)
        self.kontrolle = (x, y)
        k("Kontrolle Platz", ASPHALT, x, y, w0, -40, 40, -14, 14, -.3, -.23); k("Kontrolle", self.R.WEISS, x, y, w0, -5, 5, -12, 12, 5, 5.6); k("Kontrolle Band", ROT, x, y, w0, -5.1, 5.1, -12.1, 12.1, 5.5, 6.3)
        for v in (-11, -3.6, 3.6, 11): k("Kontrolle", STAHL, x, y, w0, -.2, .2, v - .2, v + .2, -.3, 5); k("Kontrolle", self.R.WEISS, x, y, w0, -1.6, 1.6, v - .8, v + .8, -.3, 2.6)
        g = math.degrees(math.atan2(-t["u"][0], -t["u"][1])); X, Y = P(a - 5.3); self.schild(X, Y, 5.9, g, 18, 1.3, "CAMPER · TEAMS · LIEFERUNG", "#294a78")

    def parken(self):
        U, q = self.U, self.R.quader
        for f in self.felder:
            n, x0, x1, y0, y1, art = f; self.platte("Parkplatz " + art, ART[art], x0, x1, y0, y1, -.24)
            c = {"Asphalt": "#294a78", "Schotter": "#c8372d", "Gras": "#2f7a48"}[art]; mx = (x0 + x1) / 2; my = y1 - 3 if y0 < 0 else y0 + 3
            q("Parkschild", STAHL, mx - .15, mx + .15, my - .15, my + .15, -.3, 6.2)
            for g in (0, 180): self.schild(mx, my + (.12 if g == 0 else -.12) * 2, 7.6, g, 5, 3.2, n, c)
            for x in (x0 + 34, mx, x1 - 34):
                for y in (y0 + 38, y1 - 38): U.leuchte(x, y, 10, 2, -.2)
        # Mittelweg für Fußgänger von den Parkplätzen zum Tor 3
        self.platte("Mittelweg", PFLASTER, -10, 10, -1005, -487, -.2); self.platte("Mittelweg", PFLASTER, -10, 10, -473, -390, -.2)
        for y in range(-990, -400, 30):
            for x in (-12, 12): U.leuchte(x, y, 5, 2, -.2)
        for y in range(-1000, -400, 16):
            if abs(y + 480) > 14 and abs(y + 663) > 12 and abs(y + 837) > 12: self.baum(-18, y); self.baum(18, y)
        for _ in range(120): U.mensch(self.zufall.uniform(-8, 8), self.zufall.uniform(-1000, -395), -.2)
        for y in (-480, -663, -837):          # Zebrastreifen
            for x in range(-9, 10, 2): self.platte("Strassenlinien", (.95, .95, .95), x - .4, x + .4, y - 5, y + 5, -.19)
        # Plätze nahe an den Toren
        for n, x0, x1, y0, y1 in NAH:
            self.platte("Nahplatz", ASPHALT if n != "Motorräder" else (.46, .47, .49), x0, x1, y0, y1, -.23); q("Nahplatz Schild", STAHL, (x0 + x1) / 2 - .1, (x0 + x1) / 2 + .1, y0 - .6, y0 - .4, -.3, 3); k = (x0 + x1) / 2
            self.schild(k, y0 - .75, 3.6, 180, 9, 1.3, n.split(" ")[0].upper().replace("BEHINDERTENPLÄTZE", "ROLLSTUHL"), "#294a78"); self.schild(k, y0 - .25, 3.6, 0, 9, 1.3, n.split(" ")[0].upper().replace("BEHINDERTENPLÄTZE", "ROLLSTUHL"), "#294a78")
            for x in (x0 + 12, x1 - 12): U.leuchte(x, y1 + 1, 8, 2, -.2)
            w([(k, y0 + 2), (k, -478)], 7) if (w := lambda p, b: U.weg(p, b, ASPHALT, -.24)) and n != "Motorräder" else None
        n, x0, x1, y0, y1 = NAH[0]              # Busse schräg nebeneinander
        for i in range(22):
            x = x0 + 5 + i * 5.7
            if i % 7 == 6: continue
            f = ((.93, .93, .91), ROT, BLAU, (1, .74, .15), (.93, .93, .91))[i % 5]
            for y in (y0 + 12, y1 - 12): q("Busse", f, x - 1.25, x + 1.25, y - 6, y + 6, .1, 3.4); q("Busse Fenster", (.13, .14, .16), x - 1.28, x + 1.28, y - 5.6, y + 6.02, 1.7, 2.8)
        for v in (-1, 1):                       # Kassen
            q("Kassen", self.R.WEISS, v * 28 - 8, v * 28 + 8, -432, -424, -.3, 3.6); q("Kassen Band", ROT, v * 28 - 8.6, v * 28 + 8.6, -433, -423.4, 3.6, 4.5); q("Kassen Fenster", self.R.DUNKEL, v * 28 - 7, v * 28 + 7, -432.1, -431.9, 1, 2.3); self.schild(v * 28, -433.2, 4.05, 180, 8, .8, "TICKETS", "#c8372d")
            for _ in range(14): U.mensch(v * 28 + self.zufall.uniform(-7, 7), -434 - abs(self.zufall.gauss(0, 4)), -.2)
        q("Ausweise", self.R.WEISS, 318, 348, -452, -436, -.3, 5); q("Kassen Band", ROT, 317.5, 348.5, -452.4, -435.6, 4.2, 5.2); q("Kassen Fenster", self.R.DUNKEL, 321, 345, -452.1, -451.9, 1, 3); self.schild(333, -452.6, 4.7, 180, 14, .9, "AKKREDITIERUNG", "#294a78")
        # Haltestellen der Traktorbahn
        for x, y in ((-206, -487), (206, -487), (-206, -845), (206, -845)): q("Haltestelle", self.R.WEISS, x - 5, x + 5, y - 2.4, y, 2.7, 2.9); q("Haltestelle", BLAU, x - 5, x + 5, y - 2.4, y - 2.3, -.3, 2.7)

    def verwaltung(self):
        """Verwaltung mit Fanshop, runder Eingang und Museum östlich der Akkreditierung, an der Südallee."""
        U, R, q = self.U, self.R, self.R.quader; W, G = R.WEISS, R.GLAS; x0, x1, y0, y1, n, h = VERWALTUNG; r = self.zufall
        self.platte("Museumsplatz", PFLASTER, 448, 588, -466, -396, -.22)
        q("Verwaltung", W, x0, x1, y0, y1, -.3, n * h + 1.0); q("Verwaltung Band", ROT, x0 - .1, x1 + .1, y0 - .1, y1 + .1, n * h + .2, n * h + 1.1); q("Verwaltung Dach", R.BLECH, x0 + .3, x1 - .3, y0 + .3, y1 - .3, n * h + 1.0, n * h + 1.2); q("Verwaltung Dach", (.55, .58, .60), x0 + 12, x0 + 22, y0 + 7, y1 - 7, n * h + 1.2, n * h + 3)
        for i in range(1, n): q("Verwaltung Glas", G, x0 - .06, x1 + .06, y0 + 1, y1 - 1, i * h + .9, i * h + 3.1); q("Verwaltung Glas", G, x0 + 1, x1 - 1, y0 - .06, y1 + .06, i * h + .9, i * h + 3.1)
        for i in range(14): u = x0 + 1 + i * (x1 - x0 - 2.4) / 13; q("Verwaltung", W, u, u + .4, y0 - .3, y1 + .3, 0, n * h)
        f = x1 - FANSHOP_BREITE; q("Fanshop Glas", G, f, x1 - .5, y0 - .1, y1 + .1, .2, 3.3); q("Fanshop", ROT, f - .5, x1, y0 - 2.6, y0, 3.4, 3.8); q("Verwaltung Glas", G, x0 + 1, f - 2, y0 - .07, y1 + .07, .9, 3.1)
        self.schild((f + x1) / 2, y0 - 2.75, 4.5, 180, 16, 1.4, "FANSHOP", "#c8372d"); self.schild((x0 + f) / 2, y0 - .25, n * h + .65, 180, 20, .9, "VERWALTUNG", "#c8372d")
        cx, cy, rad, hoch = RUNDBAU; N = 28
        def ring(name, farbe, ra, za, zb, deckel=False):
            p = [(cx + ra * math.cos(2 * math.pi * i / N), cy + ra * math.sin(2 * math.pi * i / N), z) for z in (za, zb) for i in range(N)] + [(cx, cy, zb)]
            R.sammle(name, farbe, p, [t for i in range(N) for k in [(i + 1) % N] for t in ((i, k, N + k), (i, N + k, N + i))] + ([(N + i, N + (i + 1) % N, 2 * N) for i in range(N)] if deckel else []))
        ring("Museum Glas", G, rad, 0, hoch - 1.5); ring("Museum Band", ROT, rad + .5, hoch - 1.6, hoch, True); ring("Museum Dach", R.BLECH, rad - .2, hoch, hoch + .2, True); ring("Museum", W, rad + .25, -.3, .35); ring("Museum", W, rad + .12, 4.2, 4.6)
        for i in range(N): a = 2 * math.pi * (i + .5) / N; U.kasten("Museum", W, cx + (rad + .1) * math.cos(a), cy + (rad + .1) * math.sin(a), a, -.15, .15, -.12, .12, 0, hoch - 1.5)
        U.kasten("Museum Tueren", R.DUNKEL, cx, cy - rad - .1, 0, -4, 4, -.2, .4, 0, 3.2); q("Museum", W, cx - 6, cx + 6, cy - rad - 4.5, cy - rad + .5, 3.8, 4.2)
        for u in (-5.6, 5.4): q("Museum", STAHL, cx + u, cx + u + .2, cy - rad - 4.3, cy - rad - 4.1, -.2, 3.8)
        a, b, c, d, m = MUSEUM; q("Museum", W, a, b, c, d, -.3, m); q("Museum Band", ROT, a - .1, b + .1, c - .1, d + .1, m - 1.2, m + .2); q("Museum Dach", R.BLECH, a + .3, b - .3, c + .3, d - .3, m, m + .3)
        for i in range(5): u = a + 6.5 + i * 8.2; q("Museum Glas", G, u, u + 6.4, c - .08, c + .2, .4, 6.2)
        q("Museum Glas", G, b - .2, b + .08, c + 4, d - 4, .4, 6.2)
        for i in range(3): q("Museum", W, a + 6 + i * 14, a + 14 + i * 14, c + 8, d - 8, m, m + 1.4); q("Museum Glas", G, a + 6.3 + i * 14, a + 13.7 + i * 14, c + 8.3, d - 8.3, m + 1.4, m + 1.5)
        self.schild((a + b) / 2, c - .25, m - .5, 180, 22, 1.1, "MUSEUM", "#c8372d")
        for u in (0, 1, 2): q("Museum Sockel", (.30, .31, .33), 558 - 3.4 + u * .5, 558 + 3.4 - u * .5, -456 - 3.4 + u * .5, -456 + 3.4 - u * .5, -.25 + u * .45, .2 + u * .45)
        self.denkmal = [558, -456, 1.55, 62]
        for i in range(7): U.fahnen.append([500 + i * 7, -462, -.2, 9, i % 6])
        for x in range(456, 586, 18): U.leuchte(x, -464, 5, 2, -.2)
        for x in (452, 586): U.leuchte(x, -400, 6, 2, -.2)
        for _ in range(46): U.mensch(r.uniform(486, 550), r.uniform(-463, -441), -.2)
        for x, y in ((462, -444), (474, -444), (486, -444), (590, -396), (452, -398), (548, -394), (566, -394)): self.baum(x, y)
        U.weg([(454, -466), (454, -478)], 8, ASPHALT, -.215)

    def baum(self, x, y): self.baeume.append([round(x + self.zufall.uniform(-1, 1), 1), round(y + self.zufall.uniform(-1, 1), 1), round(self.zufall.uniform(5.5, 9.5), 1)])

    def gruen(self):
        r = self.zufall
        for x in range(-740, 660, 24):
            if min(abs(x - k) for k in (-626, -423, -236, -108, 98, 108, 236, 0, -221, 221, 423, 626)) > 11: self.baum(x, -469.5)
        for y in range(-1000, 330, 26):
            if abs(y + 480) > 16 and abs(y + 330) > 30: self.baum(WEST_X - 10, y); self.baum(645, y) if y < -500 else None
        for _ in range(26):                     # Baumgruppen im Umland
            w, d = r.uniform(0, 6.28), r.uniform(1250, 1900); cx, cy = math.cos(w) * d, math.sin(w) * d - 300
            if abs(cy - LANDSTRASSE_Y) < 90: continue
            for _ in range(r.randrange(7, 16)): self.baum(cx + r.gauss(0, 34), cy + r.gauss(0, 34))

    def baue(self): self.eingaenge(); self.strassen(); self.parken(); self.gruen(); self.verwaltung()

    def daten(self):
        return dict(felder=[[x0, x1, y0, y1, n, a] for n, x0, x1, y0, y1, a in self.felder], schilder=self.schilder, baeume=self.baeume, bahn=self.bahn,
                    denkmal=self.denkmal, nah=[[x0, x1, y0, y1, n] for n, x0, x1, y0, y1 in NAH[1:]], platz=[*STELLPLATZ, GASSE])

    def messen(self, t, sitze):
        """Misst am fertigen Modell; die Autos zählen aus der Größe der gemessenen Felder."""
        flaeche = sum((x1 - x0) * (y1 - y0) for _, x0, x1, y0, y1, _ in self.felder); autos = sum(self.zahl(f) for f in self.felder)
        g = [p for a in ART for p in t["Parkplatz " + a]]; bau = t["Eingang"][::4]
        gemessen = sum(abs((q[1][0] - q[0][0]) * (q[2][1] - q[1][1])) for a in ART for q in zip(*[iter(t["Parkplatz " + a])] * 4))
        mauer = t["Mauer aussen"][::4]; stand = [p[:2] for p in t["Vorplatz Staende"][::4]]
        self.zahlen = dict(autos=autos, ha=gemessen / 1e4)
        return {"Parkfläche (ha)": gemessen / 1e4, "Parkfläche nach Plan (ha)": flaeche / 1e4, "Stellplätze außen": autos, "Bedarf bei vollem Haus": sitze / PERSONEN_JE_AUTO,
                "Einfahrt, Stunden bis alle da sind": sitze / PERSONEN_JE_AUTO / (900 * sum(n for _, n in SPUREN)),
                "Abstand Parkplätze zur Mauer (m)": min(math.dist(p[:2], q[:2]) for p in g for q in mauer),
                "Abstand Eingänge zu den Ständen (m)": min(math.dist(p[:2], q) for p in bau for q in stand)}

    # ---- Umgebungsplan
    def svg(self):
        R, U = self.R, self.U; f = lambda p: " ".join(f"{x:.1f},{-y:.1f}" for x, y, *_ in p); S = R.linie(0, R.OVAL_LAENGE, 6)
        o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-820 -740 1700 1960" font-family="Helvetica,Arial,sans-serif">', '<title>Umgebungsplan, 1 Einheit = 1 m</title><rect x="-820" y="-740" width="1700" height="1960" fill="#e9f0e2"/>']
        z = lambda p, b, c="#8b8e94": o.append(f'<polyline points="{f(p)}" fill="none" stroke="{c}" stroke-width="{b}"/>')
        E = R.linie(-U.s_haupt - 45, U.s_haupt + 45, 10); V = R.linie(-U.s_haupt - 25, U.s_haupt + 25, 10)
        o.append(f'<polygon points="{f([U.p(s, 9, 0) for s in V] + [U.p(s, 112, 0) for s in reversed(V)])}" fill="#dcd8cd"/>'); z([U.p(s, RING[0], 0) for s in E], RING[1])
        for v, i in ((-1, 0), (1, -1)): x, y, _ = U.p(E[i], RING[0], 0); z(U.weich([(x, y), (x + v * 22, y - 22), (v * 423, -440), (v * 423, -480)]), 12)
        for p, b in (([(WEST_X, -480), (660, -480)], 14), ([(-632, -663), (632, -663)], 12), ([(-632, -837), (632, -837)], 12), ([(-640, -1013), (640, -1013)], 14), ([(-820, LANDSTRASSE_Y), (820, LANDSTRASSE_Y)], 15), ([(WEST_X, 338), (WEST_X, LANDSTRASSE_Y)], 9), ([(WEST_X, 338), (460, 338)], 10)): z(p, b)
        for x in (-626, -423, -221, 221, 423, 626): z([(x, -480), (x, -1013)], 12)
        for x, n in SPUREN: z([(x, LANDSTRASSE_Y), (x, -1013)], n * SPUR + 4)
        a = U.tunnel_achse; t = U.tunnel_masse(); L = t["aussen"] - t["lang"] - 318; z([(t["x"] + t["u"][0] * L, t["y"] + t["u"][1] * L), a[0]], 9); z([a[0], a[3]], 12, "#1d2126"); o.append(f'<circle cx="{self.kontrolle[0]:.0f}" cy="{-self.kontrolle[1]:.0f}" r="13" fill="#c8372d"/>')
        o.append(f'<rect x="-10" y="390" width="20" height="615" fill="#dcd8cd"/>')
        T = lambda x, y, s, g=22, c="#1d2126", b=700: o.append(f'<text x="{x:.0f}" y="{-y:.0f}" font-size="{g}" fill="{c}" text-anchor="middle" font-weight="{b}">{s}</text>')
        for q in self.felder:
            n, x0, x1, y0, y1, art = q; o.append(f'<rect x="{x0}" y="{-y1}" width="{x1 - x0}" height="{y1 - y0}" fill="{dict(Asphalt="#6d7178", Schotter="#c9bda3", Gras="#a9c68c")[art]}"/>'); c = "#fff" if art == "Asphalt" else "#1d2126"
            T((x0 + x1) / 2, (y0 + y1) / 2 + 2, n, 34, c); T((x0 + x1) / 2, (y0 + y1) / 2 - 26, f"{self.zahl(q)} Autos", 18, c, 400)
        for i, (n, x0, x1, y0, y1) in enumerate(NAH): o.append(f'<rect x="{x0}" y="{-y1}" width="{x1 - x0}" height="{y1 - y0}" fill="#3c5a78"/>'); T((x0 + x1) / 2, (y0 + y1) / 2 - 7, "ABBCDF"[i], 24, "#fff")
        o.append('<rect x="318" y="436" width="30" height="16" fill="#c8372d"/>'); T(333, -474, "E", 22); o.append(f'<rect x="{VERWALTUNG[0]}" y="{-VERWALTUNG[3]}" width="{VERWALTUNG[1] - VERWALTUNG[0]}" height="{VERWALTUNG[3] - VERWALTUNG[2]}" fill="#c8372d"/><circle cx="{RUNDBAU[0]}" cy="{-RUNDBAU[1]}" r="{RUNDBAU[2]}" fill="#c8372d"/><rect x="{MUSEUM[0]}" y="{-MUSEUM[3]}" width="{MUSEUM[1] - MUSEUM[0]}" height="{MUSEUM[3] - MUSEUM[2]}" fill="#c8372d"/>'); T(503, -466, "Verwaltung, Fanshop, Museum", 18)
        o += [f'<polygon points="{f([R.quer(s, -R.innen(s)) for s in S])}" fill="#55585e"/><polygon points="{f([R.quer(s, R.innen(s)) for s in S])}" fill="#cfe0bf"/>', f'<polyline points="{f(R.INF)}" fill="none" stroke="#c8372d" stroke-width="12"/>'] + U.svg(f)[:4]
        U.versorgung.ziel = o; U.versorgung.svg_umgebung(T, f); U.ergaenzung.svg_umgebung(T, o)
        for n, s in enumerate(self.eingang_s(), 1):
            b = EINGANG["breite"] / 2; o.append(f'<polygon points="{f([U.p(s - b, 66, 0), U.p(s + b, 66, 0), U.p(s + b, 92, 0), U.p(s - b, 92, 0)])}" fill="#c8372d"/>'); x, y, _ = U.p(s, 79, 0); T(x, y - 8, str(n), 24, "#fff")
        T(-20, 10, "Oval und Infield", 30); T(0, 306, "Eingang Nord", 18); T(-420, -1080 + 26, "Einfahrt West, 4 Spuren", 20); T(420, -1080 + 26, "Einfahrt Ost, 3 Spuren", 20); T(-560, -1096, "Landstraße", 18, "#fff"); x, y = self.kontrolle; T(x + 6, y + 62, "Kontrolle Camper,", 18); T(x + 6, y + 40, "Teams, Lieferung", 18)
        T(0, -1140, "1 bis 5: Eingänge. A Busse, B Rollstuhlplätze, C Taxi und Mitfahrer, D Motorräder, E Akkreditierung, F Besucher.", 22, b=400); T(0, -1172, "G Übertragungshof, H Sicherheitszentrale, I Umspannwerk, Notstrom und Wasserturm, K Regenrückhaltebecken, L Müllhof. Norden ist oben.", 22, b=400)
        o.append('<path d="M-800 1190v10h200v-10" fill="none" stroke="#1d2126" stroke-width="3"/>'); T(-560, -1206, "200 m", 20, b=400)
        return "\n".join(o + ["</svg>\n"])
