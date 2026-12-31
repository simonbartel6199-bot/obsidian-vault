"""Baut Fernsehen, Versorgung und Technik: Übertragungshof, Kameratürme und Kräne, Toiletten und Erste Hilfe,
Sicherheitszentrale, Umspannwerk, Notstrom, Wasserturm, Regenrückhaltebecken und das Camping vor den Toren.

Wird von umfeld.py angelegt und läuft als Letztes, damit jeder Bau gegen alles Vorhandene geprüft werden kann.
Geändert wird nur der Block MASSE. x = Ost, y = Nord, Meter; s = Weg ab Start/Ziel, e = Abstand nach außen ab der Mauer.
"""
import math, random

# ---------------------------------------------------------------- MASSE
TV_HOF = (448, 604, -380, -304)         # x von, bis, y von, bis
TV_WAGEN, TV_SCHUESSELN = 18, 4         # Sattelauflieger; Wagen mit Satellitenschüssel
TURM_OVAL = (356, 520, 700, 880, 1060, 1355, 1530, 1700, 1870, 2058)   # Kameratürme außen am Oval, s
TURM_E, TURM_HOCH = 8.0, 15.0           # Abstand von der Mauer; Höhe der Kamera über der Bahnmitte
DACH_KAMERAS = (-150, 150)              # Kameras auf dem Dach der Haupttribüne, s
TURM_INFIELD, INFIELD_HOCH = 118.0, 6.0 # Abstand der Türme am Infield-Kurs; Höhe der Kamera
WC_HAUS = dict(lang=44.0, e0=101.5, e1=109.0)      # sechs Häuser an der Haupttribüne
WC_NORD = dict(lang=20.0, e0=43.5, e1=51.0)        # zwei an der Gegengerade
HILFE_LANG = 10.0
WC_REGEL = dict(damen=33, herren=7, urinale=26)    # je 1.000 Zuschauer, CEN/TR 13200-2
HILFE_REGEL = 10000                     # höchstens so viele Zuschauer je Erste-Hilfe-Station, CEN/TR 13200-2
SICHER_HOF = (-560, -446, -466, -396)
SICHER_HAUS = (-540, -492, -428, -406, 3, 3.8)     # x, x, y, y, Geschosse, Höhe
TECHNIK_HOF = (-746, -668, -44, 116)
WASSER = dict(x=-700, y=-14, a=10.5, b=4.6, hoch=42.0)     # Tank: halbe Breite, halbe Höhe; Oberkante
BECKEN = dict(x=766, y=-820, a=70.0, b=108.0, tief=1.7, stau=1.35)   # Halbachsen; Wasserspiegel unter Gelände; Stauhöhe darüber
REGEN = .050                            # m, einmaliger Starkregen, den das Becken fassen soll
CAMP_X = ((-428, -223), (-211, -6), (6, 211), (223, 428))
CAMP_Y0, CAMP_REIHEN, CAMP_PLATZ, CAMP_WEG = 508.0, 6, (6.1, 12.2), 8.0     # 20 x 40 Fuß
ZELTE_AB = 4                            # ab dieser Doppelreihe stehen im Ostblock Zelte
# ----------------------------------------------------------------------
ASPHALT, SCHOTTER, KIES = (.36, .37, .39), (.60, .57, .51), (.56, .55, .52)
STAHL, ROT, BLAU, GRUEN = (.62, .65, .68), (.78, .20, .17), (.16, .27, .47), (.10, .45, .28)
FLACH = ("Gelaende", "Vorplatz", "Wege", "Strassenlinien", "Boeschung", "Mauerfuss")
VERSIEGELT = ("Parkplatz Asphalt", "Wege", "Oval", "Apron", "Vorplatz", "Boxengasse", "Nahplatz", "Infield-Kurs", "Crew-Streifen", "Museumsplatz", "Mittelweg", "Kontrolle Platz", "Haupttribuene", "Gegentribuene", "Haupttribuene Bau", "Eingang")


class Versorgung:
    def __init__(self, U):
        self.U, self.R = U, U.R; self.zufall = random.Random(21); self.kameras, self.camper, self.zahlen, self.stoss, self.tuerme = [], [], {}, [], []
        b = BECKEN; self.ufer = [(b["x"] + b["a"] * math.cos(w) * (1 + .07 * math.cos(3 * w)), b["y"] + b["b"] * math.sin(w)) for w in (2 * math.pi * i / 40 for i in range(40))]

    # ---- Gelände: Loch für das Becken
    def ohne_becken(self, stueck):
        """Zieht das Becken von einem konvexen Geländestück ab und gibt die übrigen konvexen Stücke zurück."""
        from functools import reduce
        def halb(P, a, b, innen):
            o = []; d = lambda p: ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) * (1 if innen else -1)
            for p, q in zip(P, P[1:] + P[:1]):
                u, v = d(p), d(q)
                if u >= 0: o.append(p)
                if (u > 0 > v) or (u < 0 < v): t = u / (u - v); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            return o
        huelle = self.huelle; aus = []
        for a, b in zip(huelle, huelle[1:] + huelle[:1]):
            if len(stueck) < 3: break
            r = halb(stueck, a, b, False)
            if len(r) > 2: aus.append(r)
            stueck = halb(stueck, a, b, True)
        return aus

    @property
    def huelle(self):
        """Konvexe Hülle des Ufers; zwischen Hülle und Ufer füllt becken() auf."""
        P = sorted(self.ufer); kreuz = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        def zug(Q):
            h = []
            for p in Q:
                while len(h) > 1 and kreuz(h[-2], h[-1], p) <= 0: h.pop()
                h.append(p)
            return h[:-1]
        return zug(P) + zug(P[::-1])

    # ---- Belegte Flächen: 1-m-Raster aller schon gebauten Teile
    def raster(self, ohne=()):
        self.fest, self.flaeche, self.grund = {}, set(), 0
        for name, _, p, d in self.R.TEILE:
            if name == "Gelaende" or "Netz" in name or "Publikum" in name or name in ohne: continue
            versiegelt = name in VERSIEGELT
            for i, j, k in d:
                a, b, c = p[i], p[j], p[k]; hoch = max(a[2], b[2], c[2]) > .35; flach = name in FLACH and not hoch
                x0, x1, y0, y1 = (int(math.floor(f(a[n], b[n], c[n]))) for n in (0, 1) for f in (min, max))
                if x1 < -800 or x0 > 840 or y1 < -1100 or y0 > 760: continue
                D = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); z = []
                if x1 - x0 < 2 and y1 - y0 < 2: z = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
                else:
                    if abs(D) > 1e-9:
                        for x in range(max(x0, -800), min(x1, 840) + 1):
                            for y in range(max(y0, -1100), min(y1, 760) + 1):
                                u = ((x + .5 - a[0]) * (c[1] - a[1]) - (y + .5 - a[1]) * (c[0] - a[0])) / D; v = ((b[0] - a[0]) * (y + .5 - a[1]) - (b[1] - a[1]) * (x + .5 - a[0])) / D
                                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: z.append((x, y))
                    if not versiegelt or hoch:
                        for q, r in ((a, b), (b, c), (c, a)):
                            n = int(math.dist(q[:2], r[:2])) + 1; z += [(math.floor(q[0] + (r[0] - q[0]) * t / n), math.floor(q[1] + (r[1] - q[1]) * t / n)) for t in range(n + 1)]
                if versiegelt: self.flaeche.update(z)
                for q in z: self.fest.setdefault(q, name) if not flach else None
                if flach and name != "Vorplatz": self.strassen.update(z)

    def treffer(self, P, rand=0, strasse=True):
        """Was in einem Vieleck (oder näher als rand) schon steht."""
        x0, x1, y0, y1 = min(p[0] for p in P) - rand, max(p[0] for p in P) + rand, min(p[1] for p in P) - rand, max(p[1] for p in P) + rand; o = set()
        def nah(x, y):
            innen = False; ab = 1e9
            for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
                if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: innen = not innen
                l = (c - a) ** 2 + (d - b) ** 2; t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)) if l else 0; ab = min(ab, math.hypot(x - a - t * (c - a), y - b - t * (d - b)))
            return innen or ab <= rand
        for x in range(math.floor(x0), math.ceil(x1) + 1):
            for y in range(math.floor(y0), math.ceil(y1) + 1):
                n = self.fest.get((x, y)) or ("Wege" if strasse and (x, y) in self.strassen else None)
                if n and n not in o and nah(x + .5, y + .5): o.add(n)
        for x, y, _ in self.U.aussen.baeume:
            if x0 <= x <= x1 and y0 <= y <= y1 and nah(x, y): o.add("Baum")
        return o

    def pruefe(self, was, P, rand=0, strasse=True, erlaubt=()):
        t = self.treffer(P, rand, strasse) - set(erlaubt)
        if t: self.stoss.append(f"{was}: {', '.join(sorted(t))}")

    # ---- Kleinteile
    def netz(self, name, farbe, p, d): self.R.sammle(name, farbe, p, d)

    def rohr(self, name, farbe, a, b, r, n=6):
        """Rundstab von a nach b."""
        v = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(k * k for k in v)) or 1; v = [k / l for k in v]
        h = (0, 0, 1) if abs(v[2]) < .9 else (1, 0, 0); u = [v[1] * h[2] - v[2] * h[1], v[2] * h[0] - v[0] * h[2], v[0] * h[1] - v[1] * h[0]]; m = math.sqrt(sum(k * k for k in u)); u = [k / m for k in u]
        w = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]
        q = [tuple(e[k] + r * (math.cos(t) * u[k] + math.sin(t) * w[k]) for k in range(3)) for e in (a, b) for t in (2 * math.pi * i / n for i in range(n))]
        self.netz(name, farbe, q, [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + j), (i, n + j, n + i))])

    def zaun(self, name, P, tor=(), h=2.2):
        """Zaun um ein Vieleck; tor = Abschnitte (x, y, halbe Breite), die offen bleiben."""
        for a, b in zip(P, P[1:] + P[:1]):
            n = max(1, round(math.dist(a, b) / 3)); w = math.atan2(b[1] - a[1], b[0] - a[0]); f = math.dist(a, b) / n
            for i in range(n):
                x, y = (a[k] + (b[k] - a[k]) * (i + .5) / n for k in (0, 1))
                if any(math.hypot(x - u, y - v) < r for u, v, r in tor): continue
                k = self.U.kasten; k(name, STAHL, x, y, w, -f / 2 - .03, -f / 2 + .03, -.03, .03, -.3, h); k(name, STAHL, x, y, w, -f / 2, f / 2, -.02, .02, h - .06, h)
                l, r = ((x + v * f / 2 * math.cos(w), y + v * f / 2 * math.sin(w)) for v in (-1, 1)); self.netz(name + " Netz", (.55, .58, .60, .20), [(*l, -.2), (*r, -.2), (*r, h - .1), (*l, h - .1)], [(0, 1, 2), (0, 2, 3)])

    def schuessel(self, x, y, z, r, el=38):
        """Satellitenschüssel nach Süden, el = Neigung über den Horizont."""
        a = math.radians(el); v = (0, -math.cos(a), math.sin(a)); h = (0, math.sin(a), math.cos(a)); N = 18; p = [(x, y, z)]
        for k in (.5, 1):
            for i in range(N): t = 2 * math.pi * i / N; c, s, m = r * k * math.cos(t), r * k * math.sin(t), r * .34 * k * k; p.append((x + c, y + s * h[1] + m * v[1], z + s * h[2] + m * v[2]))
        d = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [t for i in range(N) for j in [(i + 1) % N] for t in ((1 + i, 1 + N + i, 1 + N + j), (1 + i, 1 + N + j, 1 + j))]
        self.netz("Satellitenschuesseln", (.93, .93, .91), p, d); f = (x, y + v[1] * r * .85, z + v[2] * r * .85)
        for i in (1, 7, 13): self.rohr("TV Stahl", STAHL, p[N + i], f, .04, 4)
        self.U.kasten("TV Stahl", self.R.DUNKEL, f[0], f[1], 0, -.15, .15, -.15, .15, f[2] - .15, f[2] + .15); self.rohr("TV Stahl", STAHL, (x, y + .3, z - r - .2), (x, y + .1, z), .14)

    def auflieger(self, x, y, f, i, zug=True):
        """Sattelauflieger in Nord-Süd-Richtung, Zugmaschine im Norden."""
        k = lambda n, c, *a: self.U.kasten(n, c, x, y, 0, *a)
        k("TV Wagen", f, -1.3, 1.3, -8.1, 6.1, .9, 4.1); k("TV Wagen", self.R.DUNKEL, -1.2, 1.2, -7.6, -4.4, 0, .9); k("TV Wagen", (.30, .32, .35), -1.31, 1.31, -8.11, 6.11, 1.2, 1.42)
        if zug: k("TV Wagen", (ROT, (.93, .93, .91), BLAU)[i % 3], -1.25, 1.25, 6.5, 9.4, .5, 3.4); k("TV Fenster", self.R.DUNKEL, -1.1, 1.1, 9.38, 9.46, 2.0, 3.0); k("TV Wagen", self.R.DUNKEL, -1.2, 1.2, 4.0, 9.0, 0, .6)
        if i % 3 != 2: k("TV Wagen", f, 1.3, 2.5, -6.5, 3.2, 1.0, 3.8)                    # ausgefahrener Erker
        k("TV Fenster", self.R.DUNKEL, -1.36, -1.3, 1.6, 2.6, 1.1, 3.1); k("TV Stahl", STAHL, -2.6, -1.36, 1.4, 2.8, .75, .95)
        for j in range(3): k("TV Stahl", STAHL, -2.9 - j * .3, -2.6 - j * .3, 1.4, 2.8, -.2, .75 - j * .24)
        for j in (-5.5, -1.5): k("TV Stahl", (.80, .82, .84), -.8, .8, j - .7, j + .7, 4.1, 4.5)     # Klimageräte

    # ---- 1 Fernsehen
    def tv_hof(self):
        U, R, q = self.U, self.R, self.R.quader; x0, x1, y0, y1 = TV_HOF; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; r = self.zufall
        self.pruefe("Übertragungshof", P, 4)
        U.aussen.platte("TV Platz", SCHOTTER, x0, x1, y0, y1, -.23); self.zaun("TV Zaun", P, ((x0, -350, 6),))
        U.weg(U.weich([(423, -456), (426, -428), (438, -404), (440, -376), (x0 - 2, -350), (x0 + 5, -350)]), 7, ASPHALT, -.225)
        farben = ((.93, .93, .91), BLAU, (.93, .93, .91), (.20, .22, .25), (.75, .78, .80)); n = TV_WAGEN // 2
        for i in range(TV_WAGEN): self.auflieger(x0 + 16 + (i % n) * 9.6, y0 + 14 if i < n else y1 - 17, farben[i % 5], i, i % 4 != 1)
        for i in range(TV_SCHUESSELN):                       # Wagen mit Satellitenschüssel
            x = x0 + 106 + i * 12.5; y = y1 - 13; k = lambda n, c, *a: U.kasten(n, c, x, y, 0, *a)
            k("TV Wagen", (.93, .93, .91), -1.25, 1.25, -5, 3, .8, 3.3); k("TV Wagen", BLAU, -1.26, 1.26, -5.01, 3.01, 1.2, 1.6); k("TV Wagen", (.93, .93, .91), -1.2, 1.2, 3, 5.2, .6, 2.7); k("TV Fenster", R.DUNKEL, -1.05, 1.05, 5.1, 5.24, 1.7, 2.5); k("TV Wagen", R.DUNKEL, -1.1, 1.1, -4, 4.6, 0, .8)
            self.schuessel(x, y - 2.2, 6.1 if i % 2 else 5.4, 2.4 if i % 2 else 1.8)
        for i in range(2): x = x0 + 108 + i * 14; q("TV Generatoren", (1, .74, .15), x - 1.3, x + 1.3, -350, -340, .3, 3.2); q("TV Generatoren", R.DUNKEL, x - 1.2, x + 1.2, -349, -341, -.2, .3); q("TV Generatoren", STAHL, x - .15, x + .15, -342, -341.7, 3.2, 4.6)
        for i in range(4): x = x0 + 104 + i * 7; q("TV Buero", (.93, .93, .91), x, x + 6.2, y0 + 5, y0 + 17, 0, 2.9); q("TV Fenster", R.DUNKEL, x + .8, x + 5.4, y0 + 16.98, y0 + 17.05, 1, 2.1)
        for i in range(2): R.zelt("TV Kantine", (.93, .93, .91), x0 + 134 + i * 10, x0 + 143.6 + i * 10, y0 + 5, y0 + 23, 3, 1.6)
        q("TV Pforte", R.WEISS, x0 + 3, x0 + 7, -341, -337, -.2, 2.9); q("TV Pforte", ROT, x0 + 2.6, x0 + 7.4, -341.4, -336.6, 2.9, 3.3)
        for v in (-1, 1): q("TV Pforte", STAHL, x0 - .2, x0 + .2, -350 + v * 6.5 - .2, -350 + v * 6.5 + .2, -.3, 6.2)
        q("TV Pforte", ROT, x0 - .3, x0 + .3, -357, -343, 5, 6.2); U.aussen.schild(x0 - .35, -350, 5.6, 270, 12.5, 1.0, "ÜBERTRAGUNGSHOF", "#c8372d")
        # Kabelbrücke zur Haupttribüne, über die Ringstraße hinweg
        a = (x0 + 1, -322); b = U.p(U.s_haupt + 20, 60, 0); n = 7; w = math.atan2(b[1] - a[1], b[0] - a[0])
        for i in range(n + 1):
            x, y = (a[k] + (b[k] - a[k]) * i / n for k in (0, 1))
            for v in (-.7, .7): U.kasten("Kabelbruecke", STAHL, x, y, w, -.12, .12, v - .1, v + .1, -.3, 6.1)
            if self.treffer([(x - 1, y - 1), (x + 1, y - 1), (x + 1, y + 1), (x - 1, y + 1)]): self.stoss.append(f"Kabelbrücke Stütze {i}")
        l = math.dist(a, b[:2]); U.kasten("Kabelbruecke", STAHL, a[0], a[1], w, 0, l, -.8, .8, 5.6, 5.7)
        for v in (-.5, -.2, .1, .4): U.kasten("Kabelbruecke", R.DUNKEL, a[0], a[1], w, 0, l, v, v + .14, 5.7, 5.84)
        for i in range(8): U.leuchte(x0 + 10 + i * 19.5, -345 if i > 4 else -343, 7, 2, -.2)
        for _ in range(46): U.mensch(r.uniform(x0 + 8, x1 - 8), r.uniform(-351, -345), -.2)
        for _ in range(16): U.mensch(r.uniform(x0 + 134, x0 + 152), r.uniform(y0 + 24, y0 + 29), -.2)

    def kamera(self, x, y, z, w):
        """Kamera auf Stativ mit Kameramann; w = Blickrichtung. Die Linse liegt bei x, y, z."""
        k = lambda c, *a: self.U.kasten("TV Kameras", c, x, y, w, *a)
        k(self.R.DUNKEL, -1.25, -.45, -.16, .16, z - .75, z - .42); k((.30, .32, .35), -.45, -.15, -.13, .13, z - .72, z - .45); k(STAHL, -.95, -.85, -.05, .05, z - 1.7, z - .75)
        self.U.menschen.append([round(x - 1.75 * math.cos(w), 1), round(y - 1.75 * math.sin(w), 1), round(z - 1.72, 2), round(w, 1), 6])

    def turm(self, x, y, w, z0, z, breit=2.6):
        """Gerüstturm; w = Blickrichtung zur Strecke, z = Höhe der Kamera. Die Kamera steht an der Vorderkante."""
        k = lambda c, *a, n="Kameratuerme": self.U.kasten(n, c, x, y, w, *a); b = breit / 2; t = z - 1.72
        for u in (-breit, -.05):
            for v in (-b, b): k(STAHL, u - .06, u + .06, v - .06, v + .06, z0, t)
        hoch = max(1, round((t - z0) / 2.4))
        for i in range(hoch):
            h = z0 + (t - z0) * i / hoch; h2 = z0 + (t - z0) * (i + 1) / hoch; c, s = math.cos(w), math.sin(w); ecke = [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-breit, -b), (-.05, -b), (-.05, b), (-breit, b))]
            for j in range(4): p, q = ecke[j], ecke[(j + 1) % 4]; p, q = (p, q) if (i + j) % 2 else (q, p); self.rohr("Kameratuerme", STAHL, (*p, h), (*q, h2), .035, 4); self.rohr("Kameratuerme", STAHL, (*p, h2), (*q, h2), .035, 4)
        k((.45, .47, .50), -breit - .1, .05, -b - .1, b + .1, t - .12, t)
        k(ROT, -breit - .12, -breit - .06, -b - .1, b + .1, t, t + 1.05); k(ROT, -breit - .1, .05, -b - .12, -b - .06, t, t + 1.05); k(ROT, -breit - .1, .05, b + .06, b + .12, t, t + 1.05); k(STAHL, .02, .06, -b, b, t + .5, t + .55)
        for v in (-b, b): k(STAHL, -breit - .04, -breit + .04, v - .04, v + .04, t, t + 2.5); k(STAHL, -.09, -.01, v - .04, v + .04, t, t + 2.5)
        k((.93, .93, .91), -breit - .3, .25, -b - .25, b + .25, t + 2.5, t + 2.58); x += .5 * math.cos(w); y += .5 * math.sin(w); self.kamera(x, y, z, w)        # die Linse schaut vor den Pfosten heraus
        self.tuerme.append((x, y)); return round(x, 2), round(y, 2), round(z, 2)

    def kameratuerme(self):
        U, R = self.U, self.R
        for s in TURM_OVAL:
            x, y, _ = U.p(s, TURM_E, 0); w = R.oval(s)[2] + math.pi / 2; z = R.quer(s, 0, R.aussen_hoehe(s) / 2)[2] + TURM_HOCH; c, d = math.cos(w), math.sin(w)
            self.pruefe(f"Kameraturm Oval {s}", [(x + u * c - v * d, y + u * d + v * c) for u, v in ((-3.2, -1.7), (.4, -1.7), (.4, 1.7), (-3.2, 1.7))], .6, erlaubt=("Boeschung", "Rasen"))
            self.kameras.append(["o", *self.turm(x, y, w, -.3, z)])
        e, z = 14 + 48 * .84, U.dach + .5
        for s in DACH_KAMERAS:                               # auf dem Dach der Haupttribüne
            x, y, _ = U.p(s, e - 3.2, 0); w = R.oval(s)[2] + math.pi / 2; U.kasten("Kameratuerme", (.45, .47, .50), x, y, w, -3, 0, -1.6, 1.6, z, z + .1); self.kamera(x, y, z + 1.82, w)
            for v in (-1.6, 1.6): U.kasten("Kameratuerme", ROT, x, y, w, -3, 0, v - .04, v + .04, z + .1, z + 1.1)
            self.kameras.append(["o", round(x, 2), round(y, 2), round(z + 1.82, 2)])
        x, y, _ = R.quer(8, -52, 0); w = R.oval(8)[2] + math.pi / 2     # Podest auf den Rängen
        U.kasten("Kameratuerme", (.45, .47, .50), x, y, w, -2.4, .1, -1.6, 1.6, 20.1, 20.28); self.kamera(x, y, 22, w); self.kameras.append(["t", round(x, 2), round(y, 2), 22])
        for u in (-2.3, 0):
            for v in (-1.5, 1.5): U.kasten("Kameratuerme", STAHL, x, y, w, u - .05, u + .05, v - .05, v + .05, 15, 20.1)
        # am Infield-Kurs: gleichmäßig verteilt, je auf der Außenseite der Kurve, wo Platz ist
        I = R.INF; kum = [0.0]
        for a, b in zip(I, I[1:]): kum.append(kum[-1] + math.dist(a[:2], b[:2]))
        n = round(kum[-1] / TURM_INFIELD); fehlt = 0; Q = [p[1][:2] for p in sorted(U.sicherheit.posten.items(), key=lambda q: q[1][2])]
        def sicht(x, y):                                     # Abstand zur nächsten Sichtlinie zwischen zwei Marshallposten
            o = []
            for (a, b), (c, d) in zip(Q, Q[1:] + Q[:1]): l = (c - a) ** 2 + (d - b) ** 2; t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / l)); o.append(math.hypot(x - a - t * (c - a), y - b - t * (d - b)))
            return min(o)
        for j in range(n):
            best = None
            for ds in (0, 8, -8, 16, -16, 26, -26, 38, -38):
                m = (j + .5) * kum[-1] / n + ds; i = min(range(len(I)), key=lambda i: abs(kum[i] - m)); a, b, c = I[max(0, i - 4)], I[i], I[min(len(I) - 1, i + 4)]
                w = math.atan2(c[1] - a[1], c[0] - a[0]); dreh = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]); seite = -1 if dreh > 0 else 1
                for ab in (12.5, 14, 16, 18, 21, 24, 28):
                    for v in (seite, -seite):
                        x, y = b[0] - math.sin(w) * v * ab, b[1] + math.cos(w) * v * ab; blick = math.atan2(b[1] - y, b[0] - x); k, d = math.cos(blick), math.sin(blick)
                        P = [(x + u * k - t * d, y + u * d + t * k) for u, t in ((-2.8, -1.5), (.3, -1.5), (.3, 1.5), (-2.8, 1.5))]
                        if min(math.dist((x, y), q[:2]) for q in I) < ab - 1 or self.treffer(P, .8) or not U.drin(x, y) or sicht(x, y) < 4: continue
                        g = ab + abs(ds) * .35 + (0 if v == seite else 3)
                        if best is None or g < best[0]: best = (g, x, y, blick)
            if not best: fehlt += 1; continue
            _, x, y, w = best; self.kameras.append(["i", *self.turm(x, y, w, -.3, INFIELD_HOCH, 2.2)])
        if fehlt: self.stoss.append(f"{fehlt} Kameratürme am Infield-Kurs ohne Platz")

    def kran(self, was, x, y, w, kopf, lang=13.0, fuss=1.5):
        """Kamerakran: fahrbarer Fuß, Ausleger in Richtung w, Kamera in der Höhe kopf."""
        k = lambda c, *a: self.U.kasten("Kamerakraene", c, x, y, w, *a); c, s = math.cos(w), math.sin(w); D = self.R.DUNKEL
        self.pruefe("Kamerakran " + was, [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-fuss, -fuss), (fuss, -fuss), (fuss, fuss), (-fuss, fuss))], .5, erlaubt=("Hof", "Fanplatz", "Strassenlinien"))
        k(D, -fuss, fuss, -.9, .9, .25, .7)
        for u in (-1.1, 1.1):
            for v in (-1.0, 1.0): k((.1, .1, .11), u - .3, u + .3, v - .14, v + .14, -.02, .6)
        m = 3.2; k(STAHL, -.18, .18, -.18, .18, .7, m); h = kopf + .6; lw = math.sqrt(max(1, lang ** 2 - (h - m) ** 2)); at = lambda t, z=0: (x + c * lw * t, y + s * lw * t, m + (h - m) * t + z)
        for v in (-.16, .16): a, b = at(-.32), at(1); self.rohr("Kamerakraene", D, (a[0] - s * v, a[1] + c * v, a[2]), (b[0] - s * v, b[1] + c * v, b[2]), .05, 4)
        self.rohr("Kamerakraene", D, at(-.32, .55), at(1, .15), .04, 4)
        for i in range(12): t = -.32 + 1.32 * i / 12; self.rohr("Kamerakraene", D, at(t), at(t + .11, .52 * (1 - max(0, t + .11))), .025, 4)
        a = at(-.34); self.U.kasten("Kamerakraene", (.45, .10, .09), a[0], a[1], w, -.45, .35, -.5, .5, a[2] - .55, a[2] + .35)
        b = at(1); self.U.kasten("TV Kameras", D, b[0], b[1], w, -.25, .5, -.18, .18, b[2] - .75, b[2] - .35); self.U.kasten("TV Kameras", STAHL, b[0], b[1], w, -.05, .05, -.05, .05, b[2] - .35, b[2] + .05)
        if was == "Boxengasse": self.kameras.append(["b", round(b[0], 2), round(b[1], 2), round(b[2] - .55, 2)])
        for v in (-1, 1): self.U.mensch(x - c * 2.6 - s * v, y - s * 2.6 + c * v, .02)

    def kraene(self):
        U, R = self.U, self.R; w = lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0])
        plaetze = []
        for was, ziel, hoehe, lang in (("Boxengasse", R.quer(150, 45)[:2], 10, 13), ("Schikane", (-140, 226), 7, 13), ("Fanbereich", (18, 151), 7, 13), ("Start/Ziel", R.quer(-60, 41)[:2], 7, 12)):
            best = None                                      # nächster freier Standplatz, Ausleger zum Ziel
            for d in range(9, 34, 2):
                for i in range(24):
                    a = 2 * math.pi * i / 24; x, y = ziel[0] + d * math.cos(a), ziel[1] + d * math.sin(a)
                    if not U.drin(x, y) or min(math.dist((x, y), q[:2]) for q in R.INF[::2]) < 13: continue
                    t = self.treffer([(x - 2.6, y - 2.6), (x + 2.6, y - 2.6), (x + 2.6, y + 2.6), (x - 2.6, y + 2.6)], .6) - {"Fanplatz", "Hof"}
                    if not t: best = (x, y); break
                if best: break
            if not best: self.stoss.append("Kamerakran ohne Platz: " + was); continue
            self.kran(was, *best, w(best, ziel), hoehe, lang); plaetze.append((was, *best))
        self.kran_orte = plaetze

    # ---- 2 Toiletten und Erste Hilfe
    def wc_haus(self, s, m, seite, hoch=3.4):
        """Haus parallel zur Tribüne; Damen- und Herrenhälfte, Türen zur Tribüne. Gibt die Zahl der Becken zurück."""
        U, R = self.U, self.R; k = (R.BOGENRADIUS_ZIEL + R.B2 + m["e0"]) / R.BOGENRADIUS_ZIEL if m is WC_HAUS else 1; l = m["lang"] / 2 / k; e0, e1 = m["e0"], m["e1"]; h = HILFE_LANG / k; W = R.WEISS
        U.bogen("Toiletten", W, s - l, s + l, e0, e1, -.3, hoch, 6); U.bogen("Toiletten Dach", R.BLECH, s - l - .5, s + l + .5, e0 - 1.4, e1 + .4, hoch, hoch + .3, 6)
        U.bogen("Toiletten Glas", R.GLAS, s - l + 1, s + l - 1, e0 - .05, e1 + .05, hoch - .8, hoch - .35, 6)
        grad = U.aussen.nach_aussen(s)
        for v, t, f in ((-1, "WC DAMEN", "#a8231f"), (1, "WC HERREN", "#294a78")):
            c = s + v * l / 2
            for o in (-.55, .55): d = c + o * l * .62; U.bogen("Toiletten Tueren", R.DUNKEL, d - 1.1, d + 1.1, e0 - .08, e0, -.1, 2.3, 2)
            x, y, _ = U.p(c, e0 - 1.5, 0); U.aussen.schild(x, y, hoch - .05, grad + 180, 7, .9, t, f); x, y, _ = U.p(c, e1 + .5, 0); U.aussen.schild(x, y, hoch - .45, grad, 7, .9, t, f)
            for _ in range(9): U.mensch(*U.p(c + self.zufall.uniform(-l / 2, l / 2), e0 - self.zufall.uniform(1.2, 3.6), 0)[:2], -.12)
        # Erste Hilfe daneben
        a = s + seite * (l + 5 / k + h / 2); U.bogen("Erste Hilfe", W, a - h / 2, a + h / 2, e0, e1, -.3, hoch, 5); U.bogen("Erste Hilfe Band", GRUEN, a - h / 2 - .1, a + h / 2 + .1, e0 - .1, e1 + .1, hoch - .2, hoch + .5, 5); U.bogen("Erste Hilfe Glas", R.GLAS, a - 1.4, a + 1.4, e0 - .08, e0, -.1, 2.4, 2)
        for v in (-1, 1): U.bogen("Erste Hilfe Kreuz", GRUEN, a + v * 3.3 - .9, a + v * 3.3 + .9, e0 - .06, e0, 1.0, 2.8, 2); U.bogen("Erste Hilfe Kreuz", W, a + v * 3.3 - .6, a + v * 3.3 + .6, e0 - .09, e0, 1.7, 2.1, 2); U.bogen("Erste Hilfe Kreuz", W, a + v * 3.3 - .2, a + v * 3.3 + .2, e0 - .09, e0, 1.3, 2.5, 2)
        x, y, _ = U.p(a, e0 - .2, 0); U.aussen.schild(x, y, hoch + .15, grad + 180, 8, .65, "ERSTE HILFE", "#1a7a45"); x, y, _ = U.p(a, e1 + .2, 0); U.aussen.schild(x, y, hoch + .15, grad, 8, .65, "ERSTE HILFE", "#1a7a45")
        for _ in range(2): U.mensch(*U.p(a + self.zufall.uniform(-2, 2), e0 - 1.4, 0)[:2], -.12)
        self.pruefe("Toilettenhaus s %.0f" % s, [U.p(t, e, 0)[:2] for t, e in ((s - l - .5, e0 - 1), (s + l + .5, e0 - 1), (s + l + .5, e1), (s - l - .5, e1))], .6, False); self.pruefe("Erste Hilfe s %.0f" % a, [U.p(t, e, 0)[:2] for t, e in ((a - h / 2, e0), (a + h / 2, e0), (a + h / 2, e1), (a - h / 2, e1))], .6, False)
        halb = m["lang"] / 2 - 3; damen = 2 * int(halb / .95); herren = int(halb / .95); return damen, herren, int(halb / .70)

    def toiletten(self):
        U, R = self.U, self.R; E = U.aussen.eingang_s(); m = R.OVAL_LAENGE / 2; b = [0, 0, 0]; l = WC_HAUS["lang"]
        k = (R.BOGENRADIUS_ZIEL + R.B2 + WC_HAUS["e0"]) / R.BOGENRADIUS_ZIEL; rueck = (HILFE_LANG + 5) / 2 / k
        mitten = [(p + q) / 2 for p, q in zip(E, E[1:])] + [E[0] - 57, E[-1] + 57]
        for i, s in enumerate(mitten): v = 1 if s < 0 else -1; b = [x + y for x, y in zip(b, self.wc_haus(s - v * rueck, WC_HAUS, v))]
        for v in (-1, 1): b = [x + y for x, y in zip(b, self.wc_haus(m + v * 56.5, WC_NORD, -v))]
        # Türen zu den Toilettenräumen unter den Rängen
        u = (2 * U.s_haupt - 70) / 7; e = 14 + 48 * .84 + 11
        for i in (-2, -1, 1, 2):
            for v in (-1, 1):
                s = i * u + v * 7; U.bogen("Toiletten Tueren", R.DUNKEL, s - 2.2, s + 2.2, e, e + .2, -.1, 2.6, 3); x, y, _ = U.p(s, e + .3, 0); U.aussen.schild(x, y, 3.3, U.aussen.nach_aussen(s), 6, .9, "WC DAMEN" if v < 0 else "WC HERREN", "#a8231f" if v < 0 else "#294a78")
        halb = U.sitze() / 2000; soll = [math.ceil(halb * WC_REGEL[n]) for n in ("damen", "herren", "urinale")]
        self.wc = dict(haus=b, soll=soll, rang=[max(0, a - c) for a, c in zip(soll, b)]); self.hilfe = 8

    # ---- 3 Sicherheitszentrale
    def streife(self, x, y, w, art=0):
        k = lambda n, c, *a: self.U.kasten(n, c, x, y, w, *a); W = self.R.WEISS
        if art == 2:                                         # Rettungswagen
            k("Einsatzwagen", W, -1.1, 1.1, -3.2, 1.6, .5, 2.9); k("Einsatzwagen", W, -1.05, 1.05, 1.6, 3.2, .5, 1.5); k("Einsatzwagen Fenster", self.R.DUNKEL, -1.0, 1.0, 1.6, 2.4, 1.5, 2.3); k("Einsatzwagen", ROT, -1.12, 1.12, -3.22, 1.5, 1.2, 1.55); k("Blaulicht", (.10, .30, .85), -.9, .9, 1.2, 1.5, 2.9, 3.1)
        else:
            f = (.10, .11, .13) if art == 0 else W; k("Einsatzwagen", f, -.95, .95, -2.5, 2.5, .35, 1.0); k("Einsatzwagen", W, -.97, .97, -.9, .9, .45, .98); k("Einsatzwagen Fenster", self.R.DUNKEL, -.82, .82, -1.6, 1.0, 1.0, 1.5); k("Einsatzwagen", W, -.75, .75, -1.2, .5, 1.5, 1.56); k("Blaulicht", (.10, .30, .85), -.6, .6, -.45, -.15, 1.56, 1.7)
        for u in (-.9, .9):
            for v in (-1.6, 1.6): k("Einsatzwagen Raeder", (.05, .05, .055), u - .12, u + .12, v - .33, v + .33, -.2, .45)

    def sicherheitszentrale(self):
        U, R, q = self.U, self.R, self.R.quader; x0, x1, y0, y1 = SICHER_HOF; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; W, G = R.WEISS, R.GLAS; r = self.zufall
        self.pruefe("Sicherheitszentrale", P, 2); U.aussen.platte("Sicherheitshof", ASPHALT, x0, x1, y0, y1, -.225); self.zaun("Sicherheitshof Zaun", [(x0, y1), (x0, y0), (x1, y0), (x1, y1)], ((-500, y0, 9), (-460, y0, 9)), 1.8)
        for x in (-500, -460): U.weg([(x, y0 + 1), (x, -478)], 8, ASPHALT, -.215)
        a, b, c, d, n, h = SICHER_HAUS; o = n * h + .6
        q("Sicherheitszentrale", W, a, b, c, d, -.3, o); q("Sicherheitszentrale Band", BLAU, a - .1, b + .1, c - .1, d + .1, o - .9, o + .1); q("Sicherheitszentrale Dach", R.BLECH, a + .3, b - .3, c + .3, d - .3, o, o + .2)
        for i in range(n): q("Sicherheitszentrale Glas", G, a + 1, b - 1, c - .07, d + .07, i * h + 1.0, i * h + 2.9); q("Sicherheitszentrale Glas", G, a - .07, b + .07, c + 1, d - 1, i * h + 1.0, i * h + 2.9)
        for i in range(17): u = a + .8 + i * (b - a - 2) / 16; q("Sicherheitszentrale", W, u, u + .4, c - .25, d + .25, 0, o - 1)
        # Leitstelle auf dem Dach mit Rundumblick
        q("Sicherheitszentrale", W, a + 10, b - 10, c + 4, d - 4, o, o + .9); q("Leitstelle Glas", G, a + 10.2, b - 10.2, c + 4.2, d - 4.2, o + .9, o + 3.4); q("Sicherheitszentrale Band", BLAU, a + 9.2, b - 9.2, c + 3.2, d - 3.2, o + 3.4, o + 4.0)
        q("Sicherheitszentrale Tueren", R.DUNKEL, -519, -513, c - .12, c, -.1, 2.8); q("Sicherheitszentrale", W, -522, -510, c - 4, c, 3.4, 3.8)
        for u in (-521.6, -510.8): q("Sicherheitszentrale", STAHL, u, u + .3, c - 3.8, c - 3.5, -.2, 3.4)
        U.aussen.schild(-516, c - .3, o - .4, 180, 30, .85, "SICHERHEITSZENTRALE", "#294a78"); U.aussen.schild(-516, c - 4.1, 4.3, 180, 11, .9, "POLIZEI · ORDNER", "#294a78"); U.aussen.schild(-516, d + .3, o - .4, 0, 30, .85, "SICHERHEITSZENTRALE", "#294a78")
        # Funkmast mit Schüsseln
        mx, my = -551, -415; fuss = [(mx + 1.6 * math.cos(t), my + 1.6 * math.sin(t)) for t in (.5, 2.6, 4.7)]; H = 40; an = lambda j, z: tuple(mx * z / H * .75 + fuss[j][0] * (1 - z / H * .75) if k == 0 else my * z / H * .75 + fuss[j][1] * (1 - z / H * .75) for k in (0, 1)) + (z,)
        for j in range(3):
            self.rohr("Funkmast", STAHL, an(j, -.3), an(j, H), .08, 5)
            for i in range(16): z = i * H / 16; self.rohr("Funkmast", ROT if i // 4 % 2 == 0 else W, an(j, z), an((j + 1) % 3, z + H / 16), .035, 4)
        for z, t in ((26, .4), (31, 2.2), (34, 5)): U.kasten("Funkmast", W, mx + .9 * math.cos(t), my + .9 * math.sin(t), t, 0, .35, -.6, .6, z, z + 1.2)
        self.rohr("Funkmast", W, (mx, my, H - 1), (mx, my, H + 5), .05, 4)
        # Einsatzwagen, Halle für Gerät, Ordner beim Appell
        for i in range(9): self.streife(-552 + i * 3.4, -459, 0, 0 if i % 3 else 1)
        for i in range(5): self.streife(-484 + i * 4.2, -404, math.pi, 2)
        q("Geraetehalle", W, -468, -450, -432, -410, -.3, 4.6); q("Geraetehalle Band", BLAU, -468.1, -449.9, -432.1, -409.9, 4.0, 4.7)
        for i in range(3): q("Geraetehalle Tore", R.DUNKEL, -467 + i * 5.7, -462.4 + i * 5.7, -432.08, -432, -.1, 3.4)
        for i in range(8):
            for j in range(4): U.menschen.append([round(-489 + i * 1.6, 1), round(-452 + j * 1.8, 1), -.2, round(r.uniform(-.2, .2), 1), 3])
        U.menschen.append([-483, -443.5, -.2, 3.1, 1])
        for _ in range(16): U.mensch(r.uniform(-530, -500), r.uniform(-440, -434), -.2)
        for x in (-555, -530, -500, -475, -450): U.leuchte(x, -436 if x != -500 else -434, 7, 2, -.2)

    # ---- 4 Strom und Wasser
    def technik(self):
        U, R, q = self.U, self.R, self.R.quader; x0, x1, y0, y1 = TECHNIK_HOF; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; W = R.WEISS; T = "Umspannwerk"; grau = (.56, .60, .58); braun = (.45, .24, .15)
        self.pruefe("Technikhof", P, 3); U.aussen.platte("Technikhof", KIES, x0, x1, y0, y1, -.225); self.zaun("Technikhof Zaun", P, ((x0, 38, 5),), 2.4)
        U.weg([(-760, 38), (-680, 38)], 6, ASPHALT, -.215); U.weg([(-680, 41), (-680, -30)], 5, ASPHALT, -.212)
        # Schaltfeld: Portale, Sammelschienen, zwei Umspanner mit Brandwand dazwischen
        def isolator(x, y, z, l=1.3): self.rohr(T, braun, (x, y, z), (x, y, z + l), .14, 6)
        for y in (106, 84):
            for x in (-740, -725, -710): self.rohr(T, STAHL, (x, y, -.3), (x, y, 11), .16)
            self.rohr(T, STAHL, (-740, y, 10.8), (-710, y, 10.8), .16)
        for x in (-737, -734, -731, -719, -716, -713):
            self.rohr(T, STAHL, (x, 106, 9.4), (x, 84, 9.4), .035, 4)
            for y in (106, 84): self.rohr(T, braun, (x, y, 9.4), (x, y, 10.7), .1, 5)
            for y in (99, 91): self.rohr(T, STAHL, (x, y, -.3), (x, y, 2.6), .1, 5); isolator(x, y, 2.6)
            self.rohr(T, STAHL, (x, 99, 4), (x, 91, 4), .05, 5); self.rohr(T, STAHL, (x, 91, 4), (x, 91, 9.4), .03, 4); self.rohr(T, STAHL, (x, 84, 9.4), (x, 75, 6.4), .03, 4)
        for x in (-734, -716):
            q(T, R.BETON, x - 5, x + 5, 67, 80, -.3, .1); q("Transformator", grau, x - 3, x + 3, 71, 76.5, .3, 4.0); q("Transformator", grau, x - 2.2, x + 2.2, 72.6, 75, 4.0, 4.3); self.rohr("Transformator", grau, (x - 2.6, 70, 5.0), (x + 2.6, 70, 5.0), .55, 8)
            for i in range(9): q("Transformator", (.50, .54, .52), x - 2.8 + i * .7, x - 2.5 + i * .7, 68.2, 70.9, .6, 3.6)
            for v in (-3, 0, 3): isolator(x + v * .75, 75, 4.3, 2.1)
            for v in (-1.4, 0, 1.4): isolator(x + v, 72, 4.3, .8)
        q(T, R.BETON, -725.3, -724.7, 66, 81, -.3, 6)
        q("Schalthaus", W, -742, -712, 50, 59, -.3, 4); q("Schalthaus", R.BLECH, -742.4, -711.6, 49.6, 59.4, 4, 4.4); q("Schalthaus Tueren", BLAU, -740, -738, 49.9, 50, -.1, 2.4); q("Schalthaus Tueren", BLAU, -718, -714, 49.9, 50, -.1, 3); U.aussen.schild(-727, 49.7, 3.3, 180, 9, .8, "UMSPANNWERK", "#294a78")
        self.zaun("Umspannwerk Zaun", [(-744, 64), (-706, 64), (-706, 110), (-744, 110)])
        # Freileitung von Westen
        maste = [(-790, 96), (-1000, 110), (-1230, 125), (-1480, 141), (-1750, 158), (-2040, 177)]; vor = [(x, 106, 9.4) for x in (-737, -734, -731)]
        for x, y in maste:
            H = 31; e = lambda j, z: (x + (1, 1, -1, -1)[j] * 2.4 * (1 - .8 * z / H), y + (1, -1, -1, 1)[j] * 2.4 * (1 - .8 * z / H), z)
            for j in range(4):
                self.rohr("Freileitung", STAHL, e(j, -.3), e(j, H), .11, 4)
                for i in range(7): self.rohr("Freileitung", STAHL, e(j, i * H / 7), e((j + 1) % 4, (i + 1) * H / 7), .05, 4)
            for z, l in ((21, 5.5), (25.5, 4.2)): self.rohr("Freileitung", STAHL, (x, y - l, z), (x, y + l, z), .14, 4)
            jetzt = [(x, y - 5.2, 19.6), (x, y + 5.2, 19.6), (x, y + 4, 24.1)]
            for p in jetzt: self.rohr("Freileitung", braun, p, (p[0], p[1], p[2] + 1.4), .1, 5)
            for a, b in zip(vor, jetzt):
                l = math.dist(a, b); durch = l * l / 9000; k = 8; pt = [tuple(a[i] + (b[i] - a[i]) * t / k - (4 * durch * (t / k) * (1 - t / k) if i == 2 else 0) for i in range(3)) for t in range(k + 1)]
                for c, d in zip(pt, pt[1:]): self.rohr("Freileitung", (.25, .27, .30), c, d, .045, 3)
            vor = jetzt
        # Notstrom: vier Aggregate im Container, Tank
        for i in range(4):
            y = 30 - i * 6.2; q("Notstrom", W, -742, -729.8, y - 1.25, y + 1.25, .1, 3.0); q("Notstrom", R.DUNKEL, -741.8, -730, y - 1.1, y + 1.1, -.2, .1); q("Notstrom", (.30, .32, .35), -729.85, -729.75, y - 1, y + 1, .4, 2.7); self.rohr("Notstrom", STAHL, (-739, y, 3), (-739, y, 5.2), .22); q("Notstrom", STAHL, -737.5, -733, y - .9, y + .9, 3, 3.5)
        self.rohr("Notstrom", W, (-724, 14, 1.4), (-724, 27, 1.4), 1.25, 12); q("Notstrom", R.BETON, -726, -722, 12.6, 28.4, -.3, .25); U.aussen.schild(-729.6, 20.7, 4.4, 90, 12, 1, "NOTSTROM", "#c8372d"); q("Notstrom", STAHL, -729.8, -729.7, 14.5, 14.7, -.2, 4.9); q("Notstrom", STAHL, -729.8, -729.7, 26.7, 26.9, -.2, 4.9)
        self.wasserturm()
        for x, y in ((-748 + 6, 42), (-708, 46), (-690, 100), (-690, 62), (-684, 20), (-684, -24), (-722, 4)): U.leuchte(x, y, 7, 2, -.2)
        for _ in range(7): U.mensch(self.zufall.uniform(-712, -676), self.zufall.uniform(34, 60), -.2)

    def wasserturm(self):
        """Wasserturm auf Stützen mit gerundetem Tank, Mittelrohr und Pumpenhaus."""
        U, R = self.U, self.R; w = WASSER; x, y, a, b = w["x"], w["y"], w["a"], w["b"]; mitte = w["hoch"] - b; N = 32; W = (.93, .94, .94); r = 9.2; p = []; M = 12
        for i in range(M + 1):
            t = -math.pi / 2 + math.pi * i / M; p += [(x + a * math.cos(t) * math.cos(2 * math.pi * j / N), y + a * math.cos(t) * math.sin(2 * math.pi * j / N), mitte + b * math.sin(t)) for j in range(N)]
        for i in range(M): self.netz("Wasserturm Tank", W if i not in (5, 6) else BLAU, p[i * N:(i + 2) * N], [t for j in range(N) for k in [(j + 1) % N] for t in ((j, k, N + k), (j, N + k, N + j))])
        punkte = [(x + r * math.cos(2 * math.pi * j / 8 + .39), y + r * math.sin(2 * math.pi * j / 8 + .39)) for j in range(8)]; oben = mitte - b * .42
        for j in range(8):
            c, d = punkte[j], punkte[(j + 1) % 8]; self.rohr("Wasserturm", W, (*c, -.3), (*c, oben), .42, 10); U.kasten("Wasserturm", R.BETON, *c, 0, -1, 1, -1, 1, -.3, .3)
            for z in (11, 22): self.rohr("Wasserturm", W, (*c, z), (*d, z), .16, 6)
            for z in (0, 11): self.rohr("Wasserturm", STAHL, (*c, z), (*d, z + 11), .05, 4); self.rohr("Wasserturm", STAHL, (*d, z), (*c, z + 11), .05, 4)
        self.rohr("Wasserturm", W, (x, y, -.3), (x, y, mitte - b + .4), .8, 12); self.rohr("Wasserturm", W, (x, y, w["hoch"] - .1), (x, y, w["hoch"] + 1.4), .5, 8)
        for k in range(2):
            for j, z in enumerate("SPEEDWAY"): t = math.radians((-52 if not k else 128) + (j - 3.5) * 11.5); n = math.degrees(math.atan2(math.cos(t), math.sin(t))); U.aussen.schild(x + (a + .14) * math.cos(t), y + (a + .14) * math.sin(t), mitte, n, 1.9, 2.3, z, "#294a78")
        R.quader("Pumpenhaus", R.WEISS, -684, -674, -40, -32, -.3, 3.6); R.dach("Pumpenhaus", R.BLECH, -684.5, -673.5, -40.5, -31.5, 3.6, 1.2); R.quader("Pumpenhaus Tueren", BLAU, -681, -677, -32, -31.92, -.1, 2.7)
        self.zahlen["Wasserturm, Inhalt (m³)"] = 4 / 3 * math.pi * a * a * b

    def becken(self):
        U, R = self.U, self.R; b = BECKEN; ufer = self.ufer; n = len(ufer); h = self.huelle; innen = lambda d: [(b["x"] + (x - b["x"]) * (1 - d / b["a"]), b["y"] + (y - b["y"]) * (1 - d / b["b"])) for x, y in ufer]
        self.pruefe("Regenrückhaltebecken", h, 12)
        for i, p in enumerate(ufer):                          # Zwickel zwischen Hülle und Ufer
            if p in h: continue
            v = next(ufer[(i - k) % n] for k in range(1, n) if ufer[(i - k) % n] in h); self.netz("Gelaende", (.36, .50, .27), [(*v, -.3), (*p, -.3), (*ufer[(i + 1) % n], -.3)], [(0, 1, 2)])
        w = innen(3 * b["tief"]); tief = innen(3 * b["tief"] + 3); W = -.3 - b["tief"]
        ring = lambda name, f, A, za, B, zb: self.netz(name, f, [(*p, za) for p in A] + [(*p, zb) for p in B], [t for i in range(n) for k in [(i + 1) % n] for t in ((i, k, n + k), (i, n + k, n + i))])
        ring("Regenbecken Ufer", (.45, .54, .30), ufer, -.3, innen(3 * (b["tief"] - .35)), W + .35); ring("Regenbecken Ufer", (.50, .47, .38), innen(3 * (b["tief"] - .35)), W + .35, innen(3 * b["tief"] + 1), W - .3)
        self.netz("Regenbecken Wasser", (.20, .36, .44), [(*p, W) for p in w] + [(b["x"], b["y"], W)], [(i, (i + 1) % n, n) for i in range(n)])
        inhalt = lambda P: abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1]))) / 2
        u, o = inhalt(w), inhalt(innen(3 * (b["tief"] - b["stau"]))); self.zahlen["Regenbecken, Stauraum (m³)"] = b["stau"] * (u + o + math.sqrt(u * o)) / 3; self.zahlen["Regenbecken, Wasserfläche (m²)"] = u
        # Zulauf aus drei Rohren im Westen, Ablauf mit Rechen im Osten, Zaun, Weg für die Pflege
        x, y = b["x"] - b["a"] * .985, b["y"]; q = R.quader; q("Regenbecken Bauwerk", R.BETON, x - 1, x + .2, y - 7, y + 7, -2.6, .5)
        for v in (-4.2, 0, 4.2): self.rohr("Regenbecken Bauwerk", (.12, .13, .14), (x + .1, y + v, -1.3), (x + .35, y + v, -1.3), .8, 14); self.netz("Regenbecken Bauwerk", (.05, .05, .06), [(x + .36, y + v, -1.3)] + [(x + .36, y + v + .8 * math.cos(t), -1.3 + .8 * math.sin(t)) for t in (2 * math.pi * i / 14 for i in range(14))], [(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)])
        q("Regenbecken Bauwerk", R.BETON, x + .2, x + 7, y - 7, y + 7, -2.4, -2.25)
        x = b["x"] + b["a"] * .93; q("Regenbecken Bauwerk", R.BETON, x - 4, x, y - 2, y + 2, -3, .4); q("Regenbecken Bauwerk", STAHL, x - 4.1, x - 3.9, y - 1.6, y + 1.6, -2.6, -.4); q("Regenbecken Bauwerk", STAHL, x - 4, x, y - 2, y - 1.95, .4, 1.4); q("Regenbecken Bauwerk", STAHL, x - 4, x, y + 1.95, y + 2, .4, 1.4)
        aussen = innen(-7); self.zaun("Regenbecken Zaun", aussen, ((b["x"] - b["a"] - 7, y + 14, 5),), 1.6); U.weg([(632, -837), (672, -837), (690, -806)], 5, SCHOTTER, -.215)
        U.aussen.schild(b["x"] - b["a"] - 7.4, y - 6, 1.6, 270, 5, 1, "REGENBECKEN", "#294a78")
        for i in range(0, n, 2):
            if i % 10: p = innen(-13)[i]; U.aussen.baum(*p)
        c = sum(1 for p in self.flaeche if abs(p[0]) < 755 and p[1] > -1080); self.zahlen["Versiegelte Fläche (ha)"] = c / 1e4; self.zahlen["Regen, der in das Becken passt (mm)"] = self.zahlen["Regenbecken, Stauraum (m³)"] / (c * .9) * 1000

    # ---- 5 Camping vor den Toren
    def camping(self):
        U, R, r = self.U, self.R, self.zufall; b, t = CAMP_PLATZ; M = 2 * t + CAMP_WEG; hoch = CAMP_Y0 + CAMP_REIHEN * M; x0, x1 = CAMP_X[0][0], CAMP_X[-1][1]
        P = [(x0 - 6, CAMP_Y0 - CAMP_WEG), (x1 + 6, CAMP_Y0 - CAMP_WEG), (x1 + 6, hoch), (x0 - 6, hoch)]; self.pruefe("Camping vor den Toren", P, 2)
        for x in (-217, 0, 217): U.weg([(x, 489), (x, hoch)], 11, SCHOTTER, -.225)
        for x in (x0 - 3.5, x1 + 3.5): U.weg([(x, CAMP_Y0 - 5), (x, hoch)], 5, SCHOTTER, -.225)
        for k in range(CAMP_REIHEN + 1): y = CAMP_Y0 - CAMP_WEG / 2 + k * M; U.weg([(x0 - 6, y), (x1 + 6, y)], 6, SCHOTTER, -.22)
        haus = {}                                           # (Block, Reihe) → Häuser statt Stellplätzen
        for block, k, art in ((0, 1, "Duschhaus"), (1, 3, "Duschhaus"), (2, 1, "Duschhaus"), (3, 3, "Duschhaus"), (1, 1, "Laden"), (2, 4, "Platzhaus")): haus[block, k] = art
        n = zelte = wc = 0
        for B, (a, c) in enumerate(CAMP_X):
            zahl = int((c - a - 6) / b)
            for k in range(CAMP_REIHEN):
                y0 = CAMP_Y0 + k * M; mx = (a + c) / 2; art = haus.get((B, k))
                for h in (0, 1):
                    y = y0 + t / 2 + h * t
                    for i in range(zahl):
                        x = a + 3 + (i + .5) * b
                        if art and abs(x - mx) < 21 or not art and i in (0, zahl - 1) and k % 2 == 0: continue
                        zelt = B == 3 and k >= ZELTE_AB; n += 1; zelte += zelt
                        if r.random() < .07: continue
                        typ = (3 if r.random() < .6 else 4) if zelt else r.choices((0, 1, 2), (4, 4, 2))[0]
                        self.camper.append([round(x, 1), round(y + r.uniform(-.5, .5), 1), 0 if h else 1, typ, r.randrange(6)])
                        if r.random() < .22: U.mensch(x + r.uniform(1.2, 2.6), y + r.uniform(-4, 4), -.2)
                        if r.random() < .12: U.fahnen.append([round(x + b / 2 - .4, 1), round(y + (t / 2 - .8) * (1 if h else -1), 1), -.2, 6 + i % 3, i % 6])
                if art: self.camp_haus(art, mx, y0 + t)
                elif k % 2 == 0:                            # mobile Toiletten an den Enden der Reihen
                    for x in (a + 3 + b / 2, c - 3 - b / 2):
                        for j in range(6): R.quader("Mobile Toiletten", (.16, .42, .66), x - .55, x + .55, y0 + 4 + j * 1.5, y0 + 5.15 + j * 1.5, -.2, 2.1); R.quader("Mobile Toiletten", R.WEISS, x - .6, x + .6, y0 + 3.95 + j * 1.5, y0 + 5.2 + j * 1.5, 2.1, 2.3); wc += 1
                for x in range(int(a) + 20, int(c), 34): U.leuchte(x, y0 + t, 4.5, 1, -.2)
        # Einfahrt mit Dach am mittleren Weg
        q = R.quader; y = CAMP_Y0 - 14; q("Camping Einfahrt", R.WEISS, -9, 9, y - 2, y + 4, 4.6, 5.0); q("Camping Einfahrt", ROT, -9.1, 9.1, y - 2.1, y + 4.1, 4.9, 5.6)
        for v in (-8, 8): q("Camping Einfahrt", STAHL, v - .2, v + .2, y + .8, y + 1.2, -.3, 4.6)
        q("Camping Einfahrt", R.WEISS, -1.2, 1.2, y - .8, y + 2.8, -.2, 2.7); q("Camping Glas", R.GLAS, -1.25, 1.25, y - .4, y + 2.4, 1.0, 2.1); q("Camping Glas", R.GLAS, -.8, .8, y - .85, y + 2.85, 1.0, 2.1); U.aussen.schild(0, y - 2.25, 5.25, 180, 14, .9, "CAMPING NORD", "#c8372d")
        self.zahlen["Stellplätze Camping vor den Toren"] = n; self.zahlen["davon für Zelte"] = zelte; self.zahlen["Mobile Toiletten am Camping"] = wc

    def camp_haus(self, art, x, y):
        U, R, q, r = self.U, self.R, self.R.quader, self.zufall; l, b = {"Duschhaus": (12, 5), "Laden": (13, 7), "Platzhaus": (15, 6)}[art]
        U.aussen.platte("Camping Hof", SCHOTTER, x - 20, x + 20, y - 11.8, y + 11.8, -.21); q(art + " Nord", R.WEISS, x - l, x + l, y - b, y + b, -.3, 3.3); R.dach(art + " Nord", R.BLECH, x - l - .7, x + l + .7, y - b - .7, y + b + .7, 3.3, 1.8)
        if art == "Duschhaus":
            for i in range(8): u = x - l + 1.6 + i * (2 * l - 3.2) / 7; q("Camping Tueren", BLAU if i > 3 else (.66, .14, .12), u - .5, u + .5, y - b - .05, y + b + .05, -.1, 2.2)
            t = "DUSCHEN · WC"
        elif art == "Laden": q("Camping Glas", R.GLAS, x - l + 1, x + l - 1, y - b - .05, y + b + .05, .3, 2.6); t = "LADEN"
        else:
            t = "PLATZHAUS"; q("Camping Glas", R.GLAS, x - l + 1, x + l - 1, y - b - .05, y + b + .05, .8, 2.5)
        for v, g in ((-1, 180), (1, 0)): U.aussen.schild(x, y + v * (b + .75), 3.45, g, 9, .8, t, "#294a78")
        for _ in range(10): U.mensch(x + r.uniform(-13, 13), y + r.choice((-1, 1)) * r.uniform(b + 1, 11), -.2)
        for v in (-1, 1): U.leuchte(x + v * 17, y, 5, 1, -.2)
        if art == "Laden":
            for i in range(4): c = x - 9 + i * 6; q("Camping Tische", (.62, .48, .32), c - .9, c + .9, y - 10, y - 9.2, .5, .6); q("Camping Tische", STAHL, c - .1, c + .1, y - 9.7, y - 9.5, -.2, .5)

    # ----
    def baue(self):
        self.strassen = set(); self.raster(); self.kameratuerme(); self.kraene(); self.tv_hof(); self.toiletten(); self.sicherheitszentrale(); self.technik(); self.becken(); self.camping()

    def daten(self): return dict(kameras=self.kameras, camper=self.camper)

    def messen(self):
        w = self.wc; oval, feld = (sum(1 for k in self.kameras if k[0] == a) for a in "oi")
        return {"Kameraplätze am Oval": oval, "Kameratürme am Infield-Kurs": feld, "Toiletten und Urinale nach Regel": sum(w["soll"]), "davon in den acht Häusern": sum(w["haus"]), "davon unter den Rängen": sum(w["rang"]),
                "Zuschauer je Erste-Hilfe-Station": self.U.sitze() / self.hilfe, **self.zahlen}

    def fehler(self): return self.stoss + ([] if self.U.sitze() / self.hilfe <= HILFE_REGEL else ["Zu wenige Erste-Hilfe-Stationen"]) + ([] if self.zahlen["Regen, der in das Becken passt (mm)"] >= REGEN * 1000 else ["Regenbecken ist zu klein"])

    # ---- Pläne
    def svg_lage(self):
        return [f'<rect x="{x - 3:.1f}" y="{-y - 3:.1f}" width="6" height="6" fill="#7a3fa0" stroke="#fff" stroke-width="1"/>' for x, y in self.tuerme] + [f'<path d="M{x:.1f} {-y - 5:.1f}l5 9h-10z" fill="#7a3fa0" stroke="#fff" stroke-width="1"/>' for _, x, y in self.kran_orte]

    def svg_umgebung(self, T, f):
        o = []; k = lambda r, c: o.append(f'<rect x="{r[0]}" y="{-r[3]}" width="{r[1] - r[0]}" height="{r[3] - r[2]}" fill="{c}"/>')
        for r, c, t in ((TV_HOF, "#7a3fa0", "G"), (SICHER_HOF, "#24477c", "H"), (TECHNIK_HOF, "#6d7178", "I")): k(r, c); o.append((( r[0] + r[1]) / 2, (r[2] + r[3]) / 2 - 8, t, 24, "#fff"))
        o.append(f'<circle cx="{WASSER["x"]}" cy="{-WASSER["y"]}" r="11" fill="#fff" stroke="#24477c" stroke-width="4"/>'); o.append(f'<polygon points="{f(self.ufer)}" fill="#7fb8dc" stroke="#5c7f4a" stroke-width="5"/>'); o.append((BECKEN["x"], BECKEN["y"] - 8, "K", 24, "#1d2126"))
        M = 2 * CAMP_PLATZ[1] + CAMP_WEG
        for a, b in CAMP_X:
            for i in range(CAMP_REIHEN): k((a, b, CAMP_Y0 + i * M, CAMP_Y0 + i * M + M - CAMP_WEG), "#8a7d6b")
        k((-250, 250, CAMP_Y0 + CAMP_REIHEN * M / 2 - 30, CAMP_Y0 + CAMP_REIHEN * M / 2 + 22), "#5d5346")
        o.append((0, CAMP_Y0 + CAMP_REIHEN * M / 2 - 14, "Camping Nord, %d Plätze" % self.zahlen["Stellplätze Camping vor den Toren"], 34, "#fff"))
        for z in o: T(*z) if isinstance(z, tuple) else self.ziel.append(z)
