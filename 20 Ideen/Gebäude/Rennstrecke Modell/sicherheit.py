"""Baut Sicherheit und Streckendienst: Randsteine, Kiesbetten, Leitplanken, Reifenstapel, Streckenposten,
nachgebende Schutzwände und Rettungstore am Oval, dazu den Betriebshof.

Wird von umfeld.py benutzt. Geändert wird nur der Block MASSE. Meter; u = Abstand von der Mitte des Infield-Kurses, links positiv.
"""
import math

# ---------------------------------------------------------------- MASSE
RANDSTEIN = (1.0, .07, 1.5)             # Breite, Höhe an der Rückseite, Länge eines Farbfelds
RANDSTREIFEN = 2.0                      # Gras zwischen Fahrbahn und Kiesbett
KIES = {2: 11, 3: 26, 4: 26, 7: 13, 8: 12, 10: 24, 13: 7, 14: 7}     # Kurve: gewünschte größte Tiefe; Platz begrenzt sie
KIES_AB, KIES_BIS = 26.0, 16.0          # beginnt vor und endet nach der Kurve
REIFEN = (.64, 1.0, 2)                  # Durchmesser, Höhe des Stapels, Reihen
PLANKE_AB = 9.0                         # Leitplanke ohne Kiesbett: Abstand von der Mitte
PLANKE = ((.04, .35), (.38, .69), (.72, 1.03))      # drei Bänder: Unter- und Oberkante
SCHUTZ_NAH = 40.0                       # so nahe Bauten, Wege und Plätze bekommen eine Leitplanke
FREI_OVAL, FREI_BAU = 7.0, 2.0          # Mindestabstand der Leitplanke zum Apron und zu allem anderen
POSTEN = ((2, 1), (3, -1), (4, -1), (5, 1), (6, 1), (7, 1), (8, 1), (9, 1), (10, -1), (14, 1))   # Kurve, Seite (1 = links)
WAND_TIEFE, WAND_HOEHE, ROHR = .76, 1.02, .20       # Schutzwand: 30 Zoll vor dem Beton, 40 Zoll hoch, Rohre 8 Zoll
WAND_MODUL, BLOCK_ABSTAND = 8.53, 3.05  # 28 Fuß je Stück; Schaumblöcke alle 10 Fuß
WAND_AB, WAND_T2_BIS, WAND_T3_AB = 286.0, 1096.0, 1372.0    # Wegmarken s; T4 endet spiegelbildlich zu WAND_AB
TORE = (1037.5, 1410.0)                 # Rettungstore, s
TOR_BREITE = 9.1                        # 30 Fuß
HOF = (-438.0, -386.0, -52.0, 74.0)     # Betriebshof: x von, bis, y von, bis
HALLE = (-412.0, -391.0, -34.0, 40.0)   # Fahrzeughalle
# ----------------------------------------------------------------------
KIESFARBE, STAHL, ROT, WEISS = (.80, .74, .60), (.66, .69, .72), (.78, .20, .17), (.93, .93, .91)
ORANGE, GELB, BLAU, SCHWARZ, GLAS = (.93, .42, .10), (1, .74, .15), (.16, .27, .47), (.10, .10, .11), (.13, .16, .20)
ASPHALT, BETON, DUNKEL = (.38, .39, .41), (.74, .73, .70), (.13, .14, .16)


class Sicherheit:
    def __init__(self, U):
        self.U, self.R = U, U.R; self.reifen, self.posten, self.blink = [], [], []
        P = self.R.INF; self.kum = [0.0]
        for a, b in zip(P, P[1:]): self.kum.append(self.kum[-1] + math.dist(a, b))
        self.nor = []
        for i in range(len(P)):
            a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; l = math.dist(a, b); self.nor.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
        # Anfang und Ende jeder Kurve auf dem Kurs
        self.kurve = {}
        for k in self.R.KURVEN:
            i = min(range(len(P)), key=lambda j: math.dist(P[j], k["scheitel"])); h = math.radians(k["winkel"]) * k["radius"] / 2
            self.kurve[k["nr"]] = (self.kum[i] - h, self.kum[i] + h, 1 if k["richtung"] == "links" else -1, k["radius"])

    # ---- Schutzwand: der Beton rückt in den Kurven um ihre Tiefe nach außen, die Fahrbahn bleibt gleich breit
    def rueck(self, s):
        L = self.R.OVAL_LAENGE; s %= L; t = lambda a, b: max(0, min((s - a) / 9, (b - s) / 9, 1))
        return WAND_TIEFE * max(t(WAND_AB, WAND_T2_BIS), t(WAND_T3_AB, L - WAND_AB))

    def mauerstuecke(self):
        """Wegmarken der Betonmauer, unterbrochen an den Toren."""
        g = [0.0] + [x for t in TORE for x in (t - TOR_BREITE / 2, t + TOR_BREITE / 2)] + [self.R.OVAL_LAENGE]
        return [self.R.linie(a, b) for a, b in zip(g[::2], g[1::2])]

    def zug(self, name, farbe, a, b):
        q = [x for y in zip(a, b) for x in y]
        if len(q) > 3: self.R.sammle(name, farbe, q, [t for i in range(0, len(q) - 2, 2) for t in ((i, i + 1, i + 2), (i + 1, i + 3, i + 2))])

    def schutzwand(self):
        R = self.R; L = R.OVAL_LAENGE; self.wandlaenge = 0
        def p(s, tief, z): return R.quer(s, -(R.innen(s) + min(tief, self.rueck(s))), R.aussen_hoehe(s) + z)
        for a, b in ((WAND_AB, WAND_T2_BIS), (WAND_T3_AB, L - WAND_AB)):
            n = round((b - a) / WAND_MODUL)
            for i in range(n):
                s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; S = R.linie(s0 + .02, s1 - .02, 3); tor = any(abs((s0 + s1) / 2 - t) < TOR_BREITE / 2 + WAND_MODUL / 2 - 2 for t in TORE)
                f = (.97, .97, .95) if i % 2 else (.90, .91, .91)
                for r in range(5): z = .02 + r * ROHR; self.zug("Schutzwand", f, [p(s, 0, z) for s in S], [p(s, 0, z + ROHR - .018) for s in S])
                self.zug("Schutzwand Fugen", (.62, .64, .65), [p(s, .012, .0) for s in S], [p(s, .012, WAND_HOEHE) for s in S])
                self.zug("Schutzwand", f, [p(s, 0, WAND_HOEHE) for s in S], [p(s, ROHR, WAND_HOEHE) for s in S]); self.zug("Schutzwand", STAHL, [p(s, ROHR, WAND_HOEHE) for s in S], [p(s, ROHR, 0) for s in S])
                self.wandlaenge += math.dist(p(s0, 0, 0), p(s1, 0, 0))
            for i in range(round((b - a) / BLOCK_ABSTAND)):
                s = a + 6 + i * BLOCK_ABSTAND
                if s > b - 6 or any(abs(s - t) < TOR_BREITE / 2 for t in TORE): continue
                q = [p(s + v * w, d, z) for z in (.04, WAND_HOEHE - .03) for v, w, d in ((-1, .42, ROHR), (1, .42, ROHR), (1, .28, WAND_TIEFE), (-1, .28, WAND_TIEFE))]
                R.sammle("Schutzwand Schaum", (.86, .62, .64), q, [(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7)])

    def tore(self):
        """Rettungstore: Flügel in der Schutzwand, Pfosten, Netztor im Fangzaun, Rampe nach außen und Weg zur Nordstraße."""
        R, U = self.R, self.U; b = TOR_BREITE / 2
        for s in TORE:
            h = R.aussen_hoehe(s); x, y, _ = U.p(s, -.3, 0); w = R.oval(s)[2]
            for v in (-1, 1):
                U.kasten("Rettungstor", GELB, x, y, w, v * b - .25, v * b + .25, -.32, .32, h - .3, h + 7.4)
            U.kasten("Rettungstor", GELB, x, y, w, -b, b, -.12, .12, h + 7.1, h + 7.4)
            for i in range(12):        # gestreifte Flügel an der Innenseite, dahinter Riegel
                u0 = -b + .25 + i * (TOR_BREITE - .5) / 12; a = [R.quer(s + u, -(R.innen(s) - .015), h + z) for u, z in ((u0, .06), (u0 + .71, .06), (u0 + .71, WAND_HOEHE), (u0, WAND_HOEHE))]
                R.sammle("Rettungstor", GELB if i % 2 else SCHWARZ, a, [(0, 1, 2), (0, 2, 3)])
            for z in (.35, .75): U.kasten("Rettungstor", STAHL, x, y, w, -b, b, .1, .2, h + z, h + z + .1)
            # Rampe über die Böschung, 9 % Gefälle
            e0, l = .0, (h + .25) / .09; q = [U.p(s + v * b, e, z) for e, z in ((e0, h), (l, -.22)) for v in (-1, 1)] + [U.p(s + v * b, e, -.3) for e in (e0, l) for v in (-1, 1)]
            R.sammle("Rettungsweg", ASPHALT, q, [(0, 1, 3), (0, 3, 2)]); R.sammle("Rettungsweg", (.42, .56, .31), q, [(0, 2, 6), (0, 6, 4), (1, 3, 7), (1, 7, 5)])
            q = [R.quer(s + v * b, -(R.innen(s) + t), h) for t in (0, 1.4) for v in (-1, 1)]; R.sammle("Rettungsweg", ASPHALT, q, [(0, 1, 3), (0, 3, 2)])
            a = U.p(s, l, 0); U.weg([a[:2], (a[0], 334)], 8, z=-.235)
            for v in (-1, 1): X, Y, _ = U.p(s + v * (b + 1.5), l + 4, 0); U.leuchte(X, Y, 6, 2, -.2)

    # ---- Infield-Kurs
    def ort(self, i, u): (x, y), (a, b) = self.R.INF[i], self.nor[i]; return x + a * u, y + b * u

    def hindernisse(self):
        U, R = self.U, self.R; r = []
        r += [(R.HOF_WEST, R.HOF_OST, -260, R.HOF_NORD), (R.HOF_ZUSATZ[0], R.HOF_ZUSATZ[1], -80, R.HOF_ZUSATZ[3]), (*U.masse["FANPLATZ"],), (*HOF,), (-32, 32, -49, -43)]
        r += [(x - 13, x + 13, y - 5, y + 5) for _, x, y, _ in U.masse["WAND_NEU"]]
        b, t = U.masse["PLATZ_CAMPING"]; r += [(x - b / 2, x + b / 2, y - t / 2, y + t / 2) for x, y, _ in U.camp] + [(x - 8, x + 8, y - 5, y + 5) for x, y in U.camp_haus]
        kreis = [(p, 3.0) for p in U.strasse] + [(q[:2], 6.4) for q in (tuple(a + (b - a) * k / 24 for a, b in zip(U.tunnel_achse[2], U.tunnel_achse[3])) for k in range(25))]
        kreis += [((a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4), 3.0) for a, b in zip(U.strasse, U.strasse[1:]) for k in range(4)]
        return r, kreis

    def planen(self):
        """Legt für jede Seite fest, wo Kies liegt und wo die Leitplanke steht."""
        R, U = self.R, self.U; P, K = R.INF, self.kum; n = len(P); rechtecke, kreise = self.hindernisse(); halb = R.INFIELD_BREITE / 2
        def naehe(i):
            """Alles, was höchstens 62 m entfernt ist, als Abstandsfunktion zur Leitplanke und zum Apron."""
            px, py = P[i]; k = lambda a, b, c, e, x, y: math.hypot(max(a - x, x - b, 0), max(c - y, y - e, 0))
            re = [q for q in rechtecke if k(*q, px, py) < 62]; kr = [q for q in kreise if math.dist(q[0], (px, py)) < 68]; ap = [q for q in self.U.apron if math.dist(q, (px, py)) < 62]
            eigen = [P[j] for j in range(0, n, 3) if abs(K[j] - K[i]) > 75 and math.dist(P[j], (px, py)) < 74]
            return (lambda x, y: min([99] + [k(*q, x, y) for q in re] + [math.dist(p, (x, y)) - r for p, r in kr] + [math.dist(p, (x, y)) - PLANKE_AB for p in eigen]),
                    lambda x, y: min([99] + [math.dist(p, (x, y)) for p in ap]) if self.U.drin(x, y) else -1)
        naeher = {i: naehe(i) for i in range(0, n, 3)}
        self.kies, self.planke = {1: [0.0] * n, -1: [0.0] * n}, {1: [0.0] * n, -1: [0.0] * n}
        for seite in (1, -1):
            platz, nah = [], []
            for i in range(0, n, 3):
                u = halb + 1; best = 0; na = 99.0; bau, apron = naeher[i]
                while u < 48:
                    x, y = self.ort(i, seite * u); d = bau(x, y)
                    if d < FREI_BAU or apron(x, y) < FREI_OVAL: na = u if d < FREI_BAU else 99; break
                    best = u; u += 1
                platz += [best] * 3; nah += [na] * 3
            platz, nah = platz[:n], nah[:n]
            wunsch = [0.0] * n
            for nr, tief in KIES.items():
                a, b, dreh, _ = self.kurve[nr]
                if dreh == seite: continue
                for i in range(n):
                    k = min((K[i] - a + KIES_AB) / (KIES_AB + (b - a) * .35), (b + KIES_BIS - K[i]) / (KIES_BIS + (b - a) * .25), 1)
                    if k > 0: wunsch[i] = max(wunsch[i], tief * (k * k * (3 - 2 * k)))
            aussen = []
            for i in range(n):
                kies = halb + RANDSTREIFEN + wunsch[i] + 1.6 if wunsch[i] > 1.5 else 0
                b = max(PLANKE_AB, kies); muss = kies or nah[i] < SCHUTZ_NAH
                aussen.append((min(b, platz[i]), bool(muss) and platz[i] >= PLANKE_AB - .6))
            # weich, aber nie über den freien Platz hinaus
            b = [q[0] for q in aussen]; b = [min(b[max(0, i - 3):i + 4]) for i in range(n)]
            for _ in range(8): b = [b[0]] + [(b[i - 1] + 2 * b[i] + b[i + 1]) / 4 for i in range(1, n - 1)] + [b[-1]]
            da = [q[1] and b[i] > PLANKE_AB - 1 for i, q in enumerate(aussen)]
            for nr, v in POSTEN:                       # Schutz vor jedem Posten
                if v != seite: continue
                m = self.posten_i(nr)
                for i in range(n):
                    if abs(K[i] - K[m]) < 14 and b[i] > PLANKE_AB - 1: da[i] = True
            for i in range(n):                         # Brückenpfeiler auf beiden Seiten
                if abs(P[i][0] - U.masse['BRUECKEN_X']) < 26 and P[i][1] < 130: b[i] = max(b[i], PLANKE_AB); da[i] = True
            for i in range(n):                         # kurze Lücken schließen, kurze Stücke weglassen
                if not da[i] and b[i] > PLANKE_AB - 1 and any(da[max(0, i - 8):i]) and any(da[i + 1:i + 9]): da[i] = True
            i = 0
            while i < n:
                j = i
                while j < n and da[j] == da[i]: j += 1
                if da[i] and j - i >= 7: self.planke[seite][i:j] = b[i:j]
                i = j
            for i in range(n):
                g = self.planke[seite][i] - 1.6 - halb - RANDSTREIFEN
                if wunsch[i] > .4 and g > .2: self.kies[seite][i] = min(g, wunsch[i])

    def posten_i(self, nr):
        a, b, _, r = self.kurve[nr]; ziel = a - 4 if r < 60 else (a + b) / 2
        return min(range(len(self.kum)), key=lambda i: abs(self.kum[i] - ziel))

    @staticmethod
    def stuecke(da):
        i = 0
        while i < len(da):
            j = i
            while j < len(da) and bool(da[j]) == bool(da[i]): j += 1
            if da[i]: yield i, j
            i = j

    def randsteine(self):
        R, K = self.R, self.kum; halb = R.INFIELD_BREITE / 2; b, h, feld = RANDSTEIN; self.steine = 0
        for nr, (a, e, dreh, r) in self.kurve.items():
            if r > 60: continue
            for v, s0, s1 in ((dreh, a - 5, e + 5), (-dreh, a - 16, a + 2), (-dreh, e - 6, e + 20)):      # innen, außen am Eingang, außen am Ausgang
                for m in range(int((s1 - s0) / feld)):
                    q = []
                    for t in (s0 + m * feld, s0 + (m + .5) * feld, s0 + (m + 1) * feld):
                        if not 0 < t < K[-1]: break
                        i = max(j for j in range(max(0, int(t / 2.2) - 60), len(K)) if K[j] <= t) if t < K[-1] else len(K) - 1; f = (t - K[i]) / max(1e-6, K[min(i + 1, len(K) - 1)] - K[i])
                        c, d = self.ort(i, v * halb), self.ort(min(i + 1, len(K) - 1), v * halb); c2, d2 = self.ort(i, v * (halb + b)), self.ort(min(i + 1, len(K) - 1), v * (halb + b))
                        q += [(c[0] + (d[0] - c[0]) * f, c[1] + (d[1] - c[1]) * f, .055), (c2[0] + (d2[0] - c2[0]) * f, c2[1] + (d2[1] - c2[1]) * f, .055 + h)]
                    if len(q) < 6 or any(R.lage(x, y)[1] - R.innen(R.lage(x, y)[0]) < R.APRON + .3 for x, y, _ in q[1::4]): continue
                    q += [(x, y, -.05) for x, y, _ in q[1::2]]
                    R.sammle("Randsteine", ROT if m % 2 else WEISS, q, [(0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4), (1, 6, 3), (6, 7, 3), (3, 7, 5), (7, 8, 5)]); self.steine += feld

    def kurs(self):
        R, U = self.R, self.U; halb = R.INFIELD_BREITE / 2; n = len(R.INF); self.randsteine(); self.kiesflaeche = self.plankenlaenge = 0; z0 = U.zufall
        for v in (1, -1):
            for i, j in self.stuecke([k > .4 for k in self.kies[v]]):
                I = range(i, j); a = [self.ort(k, v * (halb + RANDSTREIFEN)) for k in I]; b = [self.ort(k, v * (halb + RANDSTREIFEN + self.kies[v][k])) for k in I]
                self.zug("Kiesbett", KIESFARBE, [(*q, .02) for q in a], [(*q, .02) for q in b])
                m = max(1, round(max(self.kies[v][i:j]) / 2.2))      # geharkte Rillen
                for r in range(1, m): self.zug("Kiesbett Rillen", (.70, .64, .51), [(*self.ort(k, v * (halb + RANDSTREIFEN + self.kies[v][k] * r / m)), .03) for k in I], [(*self.ort(k, v * (halb + RANDSTREIFEN + self.kies[v][k] * r / m + .22)), .03) for k in I])
                self.kiesflaeche += sum((self.kies[v][k] + self.kies[v][k + 1]) / 2 * math.dist(a[k - i], a[k - i + 1]) * .5 + (self.kies[v][k] + self.kies[v][k + 1]) / 2 * math.dist(b[k - i], b[k - i + 1]) * .5 for k in range(i, j - 1))
            for i, j in self.stuecke(self.planke[v]):
                I = range(i, j); o = self.planke[v]; line = lambda d, z: [(*self.ort(k, v * (o[k] + d)), z) for k in I]
                for u, h in PLANKE:
                    self.zug("Leitplanke", STAHL, line(0, u), line(.05, (u + h) / 2)); self.zug("Leitplanke", STAHL, line(.05, (u + h) / 2), line(0, h))
                p = line(.12, 0); self.plankenlaenge += sum(math.dist(a, b) for a, b in zip(p, p[1:]))
                for k in range(0, len(p), 2): x, y, _ = p[k]; R.quader("Leitplanke Pfosten", (.50, .53, .56), x - .05, x + .05, y - .05, y + .05, -.1, 1.0)
                # Reifenstapel vor der Leitplanke, wo dahinter das Kiesbett endet
                d, h, reihen = REIFEN
                for a, b in self.stuecke([self.kies[v][k] > max(3, .45 * max(self.kies[v][max(0, k - 40):k + 40])) for k in I]):
                    J = range(i + a, i + b)
                    self.zug("Reifenstapel", SCHWARZ, [(*self.ort(k, v * (o[k] - d)), .0) for k in J], [(*self.ort(k, v * (o[k] - d)), h * .92) for k in J])
                    for r in range(reihen):
                        q = [self.ort(k, v * (o[k] - .05 - d * (r + .5))) for k in J]; rest = d / 2 * (r % 2)
                        for (x0, y0), (x1, y1) in zip(q, q[1:]):
                            l = math.dist((x0, y0), (x1, y1))
                            while rest < l: self.reifen.append([round(x0 + (x1 - x0) * rest / l, 2), round(y0 + (y1 - y0) * rest / l, 2)]); rest += d
                            rest -= l
        for nr, v in POSTEN: self.streckenposten(nr, v)

    def streckenposten(self, nr, v):
        R, U = self.R, self.U; i = self.posten_i(nr); o = (self.planke[v][i] or PLANKE_AB) + 2.3; x, y = self.ort(i, v * o); a, b = self.nor[i]; w = math.atan2(-a * v, b * v) + math.pi   # +v zeigt zur Strecke
        k = lambda n, f, *m: U.kasten(n, f, x, y, w, *m); n = "Streckenposten"; self.nr_ort = getattr(self, "nr_ort", {}); self.nr_ort[nr] = (x, y)
        k(n, BETON, -1.7, 1.7, -1.3, 1.3, -.3, .5); k(n, ORANGE, -1.7, 1.7, 1.24, 1.3, .5, 1.35)
        for s in (-1, 1):
            k(n, ORANGE, s * 1.7 - .03, s * 1.7 + .03, -1.3, 1.3, .5, 1.35)
            for q in (-1.2, 1.2): k(n, STAHL, s * 1.6 - .05, s * 1.6 + .05, q - .05, q + .05, .5, 3.0)
        k(n, ORANGE, -2, 2, -1.7, 1.8, 3.0, 3.12); k(n, (.78, .20, .17), -1.4, -1.1, -1.1, -.8, .5, 1.1)
        # Lichttafel auf einem Mast daneben, zur anfahrenden Seite gedreht
        c, s = math.cos(w), math.sin(w); px, py = R.INF[max(0, i - 14)]; X, Y = x + 2.9 * c * (1 if (px - x) * c + (py - y) * s > 0 else -1), y + 2.9 * s * (1 if (px - x) * c + (py - y) * s > 0 else -1)
        g = math.atan2(px - X, py - Y); U.kasten(n, STAHL, X, Y, 0, -.06, .06, -.06, .06, -.3, 2.4); U.kasten(n, DUNKEL, X, Y, -g, -.62, .62, -.12, .06, 2.3, 3.54)
        self.posten.append([round(X + math.sin(g) * .09, 2), round(Y + math.cos(g) * .09, 2), 2.92, round(math.degrees(g), 1)])
        for q in (-.7, .7): U.mensch(x + q * c, y + q * s, .5); U.menschen[-1][4] = 7

    # ---- Fahrzeuge des Streckendienstes: Längsachse v, vorn +v
    def pickup(self, x, y, w, f, art):
        k = lambda n, c, *m, z=0: self.U.kasten("Dienstwagen" + n, c, x, y, w, *m)
        for q in (-1, 1):
            for r in (-1.75, 1.8): k("", SCHWARZ, q * .98 - .14, q * .98 + .14, r - .42, r + .42, .0, .84)
        k("", f, -1.0, 1.0, -2.9, 2.9, .45, 1.0); k("", f, -.98, .98, 1.1, 2.88, 1.0, 1.22); k("", f, -.92, .92, -.75, 1.1, 1.0, 1.95); k(" Scheiben", GLAS, -.94, .94, -.6, .95, 1.28, 1.8); k(" Scheiben", GLAS, -.8, .8, -.78, 1.13, 1.28, 1.8)
        k("", GELB, -.7, .7, -.05, .25, 1.95, 2.1); k("", WEISS, -.85, .85, 2.88, 2.94, .75, .95); self.blink.append([*(round(q, 1) for q in (x, y)), 2.2])
        if art == "feuer": k("", ROT, -.98, .98, -2.85, -.85, 1.0, 1.75); k("", STAHL, -.7, .7, -2.6, -1.2, 1.75, 2.0); k("", SCHWARZ, -.3, .3, -1.9, -1.3, 2.0, 2.35)
        elif art == "pritsche": k("", DUNKEL, -.9, .9, -2.8, -.85, 1.0, 1.05); k("", ORANGE, -.6, -.2, -2.4, -2.0, 1.05, 1.7); k("", STAHL, .1, .8, -2.5, -1.2, 1.05, 1.5)
        elif art == "abschlepp":
            k("", STAHL, -.95, .95, -3.6, -.85, 1.0, 1.35)
            for q in (-.5, .5): self.U.kasten("Dienstwagen", GELB, x, y, w, q - .08, q + .08, -3.9, -1.2, 1.9, 2.1)
            k("", GELB, -.7, .7, -1.5, -1.2, 1.35, 2.1); k("", STAHL, -.05, .05, -3.8, -3.7, .7, 1.9); k("", STAHL, -.9, .9, -4.6, -4.4, .35, .5); k("", STAHL, -.1, .1, -4.4, -3.5, .35, .5)

    def lkw(self, x, y, w, art):
        k = lambda c, *m, n="": self.U.kasten("Dienstwagen" + n, c, x, y, w, *m); f = {"rettung": WEISS, "kehr": GELB, "trockner": WEISS, "luft": BLAU}[art]
        lang = {"rettung": 3.3, "kehr": 3.0, "trockner": 2.9, "luft": 3.4}[art]
        for q in (-1, 1):
            for r in (-lang + 1.1, lang - 1.1): k(SCHWARZ, q * 1.0 - .15, q * 1.0 + .15, r - .46, r + .46, 0, .92)
        k(f, -1.08, 1.08, lang - 2, lang, .5, 2.2); k(GLAS, -1.1, 1.1, lang - 1.5, lang + .02, 1.35, 2.0, n=" Scheiben"); k(GELB, -.8, .8, lang - 1.3, lang - 1.0, 2.2, 2.35); self.blink.append([round(x, 1), round(y, 1), 2.6])
        if art == "rettung": k(WEISS, -1.15, 1.15, -lang, lang - 2, .5, 2.85); k(ROT, -1.17, 1.17, -lang - .02, lang - 2, 1.15, 1.5)
        elif art == "kehr": k(f, -1.05, 1.05, -lang, lang - 2, .7, 2.4); k(DUNKEL, -1.3, 1.3, -.7, .3, .05, .45)
        elif art == "trockner": k(DUNKEL, -1.05, 1.05, -lang, lang - 2, .7, .95); k(STAHL, -.55, .55, -lang + .2, .5, 1.1, 2.15); k(ORANGE, -.6, .6, -lang - .5, -lang + .3, .3, 1.7); k(DUNKEL, -.45, .45, .5, .7, 1.2, 2.05)
        else: k(f, -1.1, 1.1, -lang, lang - 2, .7, 2.7); k(SCHWARZ, -1.5, 1.5, -lang - .5, -lang, .15, .4)

    def betriebshof(self):
        """Westlich des Tunnels, mit eigener Ausfahrt auf den Apron zwischen T3 und T4."""
        R, U = self.R, self.U; q = R.quader; x0, x1, y0, y1 = HOF; a, b, c, d = HALLE; n = "Betriebshof"; r = U.zufall
        q(n + " Platz", R.HOF, x0, x1, y0, y1, -.3, .02)
        # Ausfahrt zum Apron und Anschluss an die Infield-Straße
        ap = min(U.apron, key=lambda p: abs(p[1] - 8) if p[0] < 0 else 1e9); U.weg([(x0 + 1, 8), (ap[0] - 1.5, 8)], 10, z=.015)
        st = min(U.strasse, key=lambda p: abs(p[1] - 56) if p[0] < -300 else 1e9); U.weg([(x1 - 1, 56), (st[0], 56)], 8, z=.015)
        # Halle mit Toren nach Westen, Büro und Werkstatt im Nordteil
        q(n, WEISS, a, b, c, d, -.3, 5.6); q(n + " Dach", R.BLECH, a - .6, b + .6, c - .6, d - 15, 5.55, 5.85); q(n + " Band", ROT, a - .1, b + .1, c - .1, d + .1, 4.9, 5.6)
        for i in range(9): y = c + 4.2 + i * 6.4; q(n + " Tore", (.80, .82, .83) if i % 3 else DUNKEL, a - .06, a, y - 2.4, y + 2.4, 0, 4.2); q(n + " Tore", GELB, a - 1.0, a - .75, y + 2.75, y + 3.0, 0, 1.1)
        q(n, WEISS, a, b, d - 15, d, 5.6, 9.0); q(n + " Band", ROT, a - .1, b + .1, d - 15.1, d + .1, 8.4, 9.1); q(n + " Dach", R.BLECH, a + .3, b - .3, d - 14.7, d - .3, 9.0, 9.2)
        for z in (1.0, 6.3): q(n + " Glas", R.GLAS, a - .05, b + .05, d - 14, d - 1, z, z + 1.7); q(n + " Glas", R.GLAS, a + 1.5, b - 1.5, d, d + .05, z, z + 1.7)
        S = U.aussen.schild; S(a - .2, (c + d) / 2 - 6, 5.25, 270, 26, 1.2, "STRECKENDIENST", "#c8372d"); S(b + .2, (c + d) / 2 - 6, 5.25, 90, 26, 1.2, "STRECKENDIENST", "#c8372d"); S((a + b) / 2, d + .2, 8.75, 0, 14, 1.0, "FEUERWEHR", "#c8372d")
        # Fahrzeuge vor der Halle, Nase zur Ausfahrt
        west = math.pi / 2; self.flotte = {}
        reihe = [("feuer", 6), ("trockner", 6), ("rettung", 3), ("luft", 3)]; y = y0 + 6; self.flotte = dict(feuer=6, abschlepp=4, trockner=6, luft=3, rettung=3, kehr=3, pritsche=3)
        for art, zahl in reihe:
            for _ in range(zahl):
                if abs(y - 8) < 7: y = 16
                x = x0 + 12
                self.pickup(x, y, west, ROT, art) if art == "feuer" else self.lkw(x, y, west, art)
                y += 5.0
        for i in range(4): self.pickup(x1 - 6 - i * 4.4, y1 - 6, 0, WEISS, "abschlepp")
        for i in range(3): self.lkw(x0 + 15 + i * 4.6, y1 - 6, math.pi, "kehr")
        for i in range(3): self.pickup(a + 4 + i * 5, y0 + 6, 0, WEISS, "pritsche")
        # Tanklager, Ersatzteile für Wand, Zaun und Leitplanken, Reifenlager
        q(n + " Lager", WEISS, b - 7, b - 1, y0 + 3, y0 + 5.6, .3, 2.6); q(n + " Lager", BETON, b - 8, b, y0 + 2, y0 + 6.6, 0, .3)
        for i in range(5): q(n + " Lager", (.90, .91, .91), a + 1 + i * 1.3, a + 1.9 + i * 1.3, d + 5, d + 13.5, .0, 1.0)
        for i in range(4): q(n + " Lager", STAHL, a + 9, a + 13, d + 5 + i * 2.2, d + 5.3 + i * 2.2, 0, 1.6)
        for i in range(4):
            for k in range(3): self.reifen.append([round(a + 15.5 + i * .7, 2), round(d + 6 + k * .7, 2)])
        for x, y in ((x0 + 3, y0 + 3), (x0 + 3, -12), (x0 + 3, 26), (x0 + 3, y1 - 3), (x1 - 1, y0 + 3), (x1 - 1, y1 - 14), (a - 2, c - 3), (a - 2, d + 2)): U.leuchte(x, y, 7, 2)
        for _ in range(16): U.mensch(x0 + 20 + r.uniform(-2, 4), r.uniform(c, d)); U.menschen[-1][4] = r.choice((7, 7, 0))

    def baue(self): self.planen(); self.kurs(); self.schutzwand(); self.tore(); self.betriebshof()

    def sperre(self, m, zahl):
        """Abstand der Leitplanke von der Mitte je Schritt der ganzen Runde, 99 = frei; links und rechts."""
        aus = {1: [99] * zahl, -1: [99] * zahl}
        for i in range(zahl):
            t = i * m - self.R.INFIELD_AB
            if not 0 <= t <= self.kum[-1]: continue
            j = min(range(len(self.kum)), key=lambda k: abs(self.kum[k] - t))
            for v in (1, -1): aus[v][i] = round(self.planke[v][j], 1) or 99
        return [aus[1], aus[-1]]

    def daten(self): return dict(reifen=[z for p in self.reifen for z in p], posten=self.posten, blink=self.blink)

    def messen(self, t, um):
        """Misst am fertigen Modell."""
        R = self.R; INF = R.INF[::2]; halb = R.INFIELD_BREITE / 2; pl = [p[:2] for p in t["Leitplanke"][::4]]; kies = [p[:2] for p in t["Kiesbett"]]; ap = self.U.apron
        spalt = lambda p, a: math.hypot(max(a[0] - p[0], p[0] - a[1], 0), max(a[2] - p[1], p[1] - a[3], 0))
        kiste = lambda n: (min(p[0] for p in t[n]), max(p[0] for p in t[n]), min(p[1] for p in t[n]), max(p[1] for p in t[n])); hof = kiste("Betriebshof Platz")
        beton = [p for p in t["Mauer innen"][::2]]; wand = [p for p in t["Schutzwand"] if True]
        kurve = [p for p in beton if abs(p[0]) > 330]
        S = [self.kum[self.posten_i(nr)] for nr, _ in POSTEN]
        return {"Kiesbetten (m²)": self.kiesflaeche, "Leitplanken (m)": self.plankenlaenge, "Randsteine (m)": self.steine, "Reifenstapel": len(self.reifen),
                "Leitplanke zur Fahrbahn, kleinster Abstand (m)": min(math.dist(p, q) for p in pl for q in INF) - halb,
                "Leitplanke zum Apron, kleinster Abstand (m)": min(math.dist(p, q) for p in pl for q in ap),
                "Kiesbett zur Fahrbahn, kleinster Abstand (m)": min(math.dist(p, q) for p in kies for q in INF) - halb,
                "Streckenposten, größter Abstand am Infield-Kurs (m)": max(b - a for a, b in zip(sorted(S), sorted(S)[1:])),
                "Schutzwand, Länge (m)": self.wandlaenge, "Schutzwand, Luft zwischen Stahl und Beton (m)": min(min(math.dist(p[:2], w[:2]) for w in wand[::3]) for p in kurve[::9]),
                "Betriebshof zum Apron (m)": min(spalt(p, hof) for p in ap), "Betriebshof zum Infield-Kurs (m)": min(spalt(p, hof) for p in INF) - halb,
                "Betriebshof zum Camping (m)": min(spalt((x, y), hof) for x, y, _ in self.U.camp) - 7}

    # ---- Lageplan
    def svg_unten(self, f):
        x0, x1, y0, y1 = HOF; a, b, c, d = HALLE; halb = self.R.INFIELD_BREITE / 2 + RANDSTREIFEN
        o = [f'<rect x="{x0}" y="{-y1}" width="{x1 - x0}" height="{y1 - y0}" fill="#d5d6d8"/><rect x="{a}" y="{-d}" width="{b - a}" height="{d - c}" fill="#3c5a78"/>', f'<path d="M{x0} -8h-17M{x1} -56h21" stroke="#8b8e94" stroke-width="8"/>']
        for v in (1, -1):
            for i, j in self.stuecke([k > .4 for k in self.kies[v]]): o.append(f'<polygon points="{f([self.ort(k, v * halb) for k in range(i, j)] + [self.ort(k, v * (halb + self.kies[v][k])) for k in reversed(range(i, j))])}" fill="#e6cf94"/>')
        return o

    def svg_oben(self, f):
        R = self.R; o = []
        for v in (1, -1):
            for i, j in self.stuecke(self.planke[v]): o.append(f'<polyline points="{f([self.ort(k, v * self.planke[v][k]) for k in range(i, j)])}" fill="none" stroke="#1d2126" stroke-width="1.3"/>')
        for a, b in ((WAND_AB, WAND_T2_BIS), (WAND_T3_AB, R.OVAL_LAENGE - WAND_AB)): o.append(f'<polyline points="{f([R.quer(s, -R.innen(s) - .5) for s in R.linie(a, b, 5)])}" fill="none" stroke="#2f8f5b" stroke-width="3"/>')
        for s in TORE: x, y, _ = R.quer(s, -R.innen(s) - 1); o.append(f'<rect x="{x - 6:.1f}" y="{-y - 4:.1f}" width="12" height="8" fill="#f0b400" stroke="#1d2126"/>')
        return o + [f'<rect x="{x - 3.5:.1f}" y="{-y - 3.5:.1f}" width="7" height="7" fill="#ec6b1a" stroke="#1d2126" stroke-width=".8"/>' for x, y in self.nr_ort.values()]
