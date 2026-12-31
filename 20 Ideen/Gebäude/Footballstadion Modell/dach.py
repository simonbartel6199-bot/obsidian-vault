"""Rundes, flaches Dach: Es liegt auf dem erhöhten Rand der Fassade auf und lässt über dem Spielfeld eine runde Öffnung frei. Daran sitzt das Flutlicht, und an Stahlseilen hängt ein schmaler LED-Ring."""
import math

PI = math.pi
# ---------------------------------------------------------------- MASSE
ERHOEHT = 4.0                       # so weit liegt der Rand über der Oberkante der Tribünen; genau dort beginnt die flache Unterseite
AUGE = 63.5                         # Radius der runden Öffnung: das Feld mit den Endzonen und dem weißen Rand bleibt frei
DICKE = 2.8                         # Bauhöhe vom Rand bis zur Haut
RIPPEN = 72                         # ein Fachwerkträger je Binderachse, oben und unten mit einer LED-Leiste
RINGE = 8                           # Ringe zwischen Rand und Öffnung
LEISTE = .8                         # Breite der LED-Leisten
RING = dict(radius=56.0, hoch=3.0, unten=.8, seile=36)      # LED-Ring: Unterkante so weit über der Oberkante der Tribünen
FLUT = dict(je=4, lumen=150e3, streu=13.0, nutz=.8)         # Strahler je Rippe, Lichtstrom, halber Winkel bis zur halben Lichtstärke, Abzug für Alterung und Schmutz
FARBEN = dict(dachhaut=(.86, .87, .85), dachglas=(.62, .78, .84), dachrippe=(.80, .79, .75), dachring=(.93, .90, .82), dachlinie=(1, .87, .66), dachled=(1, .90, .72), dachflut=(1, 1, .97), dachkasten=(.13, .15, .16), dachseil=(.55, .57, .58))
LAMPEN = []                         # (Ort, Ziel) je Strahler
pol = lambda t, r, y: (r * math.cos(t), y, r * math.sin(t))


def bauen(S, R, rand):
    global RAND, AUSSEN, R0, R1
    viereck, stab = S.viereck, S.stab; RAND, AUSSEN = rand, R; o = rand + DICKE; R0 = S.TOP + RING["unten"]; R1 = R0 + RING["hoch"]
    w = [2 * PI * (k + .5) / RIPPEN for k in range(RIPPEN + 1)]; rr = [AUGE + .6 + (R - AUGE - .6) * i / RINGE for i in range(RINGE + 1)]
    for k in range(RIPPEN):
        a, b = w[k], w[k + 1]; m = (a + b) / 2; e, q = (-math.sin(a) * LEISTE / 2, math.cos(a) * LEISTE / 2), lambda r, y, s: (r * math.cos(a) + s * e[0], y, r * math.sin(a) + s * e[1])
        for i, (r0, r1) in enumerate(zip(rr, rr[1:])):
            for p, z in ((a, m), (m, b)): viereck("dachglas" if i == 0 else "dachhaut", pol(p, r0, o), pol(z, r0, o), pol(z, r1, o), pol(p, r1, o))
            rm = (r0 + r1) / 2; u, h = rand + .28, o - .25
            stab("dachrippe", pol(a, r0, h), pol(a, r1, h), .4, .4); stab("dachrippe", pol(a, r0, u), pol(a, r1, u), LEISTE, .5); stab("dachrippe", pol(a, r0, u), pol(a, rm, h), .2, .2); stab("dachrippe", pol(a, rm, h), pol(a, r1, u), .2, .2)
            if i: stab("dachrippe", pol(a, r0, u), pol(b, r0, u), .35, .5); stab("dachrippe", pol(a, r0, h), pol(b, r0, h), .3, .3)
        for y in (rand, o + .2): viereck("dachled", q(AUGE + 1.4, y, -1), q(AUGE + 1.4, y, 1), q(R - 1.3, y, 1), q(R - 1.3, y, -1))
        # Ring um die Öffnung mit warmer Lichtlinie; Randring auf der Fassade
        for p, z in ((a, m), (m, b)):
            for g in (((AUGE, rand), (AUGE, o + .2), (AUGE + 1.3, o + .2), (AUGE + 1.3, rand), (AUGE, rand)), ((R - 1.2, rand), (R + .35, rand), (R + .35, rand + .5), (R + 1.0, rand + .8), (R + 1.0, o), (R + .3, o + .2), (R - 1.2, o + .2), (R - 1.2, rand))):
                for (r0, y0), (r1, y1) in zip(g, g[1:]): viereck("dachring", pol(p, r0, y0), pol(z, r0, y0), pol(z, r1, y1), pol(p, r1, y1))
            viereck("dachlinie", pol(p, AUGE - .04, o - .5), pol(z, AUGE - .04, o - .5), pol(z, AUGE - .04, o - .15), pol(p, AUGE - .04, o - .15))
            # Gehäuse des LED-Rings; die Bilder auf beiden Seiten kommen in der Ansicht dazu
            g = [(RING["radius"] + d, y) for d, y in ((-.2, R0), (-.2, R1), (.2, R1), (.2, R0), (-.2, R0))]
            for (r0, y0), (r1, y1) in zip(g, g[1:]): viereck("dachkasten", pol(p, r0, y0), pol(z, r0, y0), pol(z, r1, y1), pol(p, r1, y1))
        if k % (RIPPEN // RING["seile"]) == 0:          # je Aufhängung zwei Seile, die sich zum Dach hin spreizen
            for s in (-.5, .5): stab("dachseil", pol(a, RING["radius"], R1), pol(a + s * 2 * PI / RIPPEN, AUGE, rand + 1.6), .12, .12)
        for r, unten, d in ((S.KREIS + .7, S.TOP - .2, .35), (128.1, S.TOP - .3, .5)): stab("dachrippe", pol(a, r, unten), pol(a, r, rand + .1), d, d)
        # Flutlicht: vier Strahler nebeneinander an der Innenkante, jeder auf einen anderen Punkt des Felds gerichtet
        n = FLUT["je"]
        for i in range(n):
            t = m + (i - (n - 1) / 2) * 1.15 / AUGE; ort = pol(t, AUGE - .5, rand - .1); j = k * n + i
            ziel = (((j * 7 + 3) % 24 + .5) / 24 * 2 - 1, ((j * 5 + j // 24) % 12 + .5) / 12 * 2 - 1); ziel = (math.copysign(abs(ziel[0]) ** .5, ziel[0]) * (S.FX + 3), 0, math.copysign(abs(ziel[1]) ** .5, ziel[1]) * (S.FZ + 3)); LAMPEN.append((ort, ziel))
            v = [z - p for p, z in zip(ort, ziel)]; l = math.hypot(*v); v = [c / l for c in v]; s = (-v[2] / math.hypot(v[0], v[2]), 0, v[0] / math.hypot(v[0], v[2])); h = (-s[2] * v[1], s[2] * v[0] - s[0] * v[2], s[0] * v[1])
            eck = lambda x, y, d: tuple(ort[c] + s[c] * x * .48 + h[c] * y * .36 + v[c] * d for c in range(3)); e4 = ((-1, -1), (1, -1), (1, 1), (-1, 1))
            viereck("dachflut", *(eck(x, y, .16) for x, y in e4)); viereck("dachkasten", *(eck(x * 1.08, y * 1.08, -.16) for x, y in e4))
            for (x0, y0), (x1, y1) in zip(e4, e4[1:] + e4[:1]): viereck("dachkasten", eck(x0 * 1.08, y0 * 1.08, -.16), eck(x1 * 1.08, y1 * 1.08, -.16), eck(x1 * 1.08, y1 * 1.08, .15), eck(x0 * 1.08, y0 * 1.08, .15))


hoehe = lambda r: RAND + DICKE
unterkante = lambda r: RAND


def beleuchtung(S):
    """Waagerechte Beleuchtungsstärke auf dem Feld in Lux, Punkt für Punkt: Mittel und kleinster Wert. Gerechnet mit glockenförmigem Lichtkegel."""
    c = math.log(2) / math.radians(FLUT["streu"]) ** 2; I0 = FLUT["lumen"] * c / PI * FLUT["nutz"]; e = []
    for i in range(13):
        for j in range(7):
            p = (S.FX * (i / 6 - 1), 0, S.FZ * (j / 3 - 1)); E = 0
            for o, z in LAMPEN:
                a, b = [z[q] - o[q] for q in range(3)], [p[q] - o[q] for q in range(3)]; d = math.hypot(*b); w = math.acos(min(1, sum(x * y for x, y in zip(a, b)) / d / math.hypot(*a))); E += I0 * math.exp(-c * w * w) * o[1] / d ** 3
            e.append(E)
    return sum(e) / len(e), min(e)


def daten(): return dict(radius=RING["radius"], unten=round(R0, 2), oben=round(R1, 2), lampen=[[round(c, 1) for c in o] for i, (o, _) in enumerate(LAMPEN) if i % FLUT["je"] == 1])


def zahlen(S, plaetze):
    drin = sum(math.hypot(p[0], p[2]) >= AUGE for p in plaetze); E, k = beleuchtung(S)
    return dict(auge=2 * AUGE, rand=RAND, oben=RAND + DICKE, spann=2 * AUSSEN, erhoeht=ERHOEHT, gedeckt=drin / len(plaetze), flaeche=PI * (AUSSEN ** 2 - AUGE ** 2), breite=AUSSEN - AUGE, strahler=len(LAMPEN), lux=E, luxmin=k, ring=[2 * RING["radius"], RING["hoch"], R0, 2 * PI * RING["radius"]])


def pruefen(S, ok, z):
    d = z["dach"]; e = math.hypot(S.FX, S.FZ); v = math.hypot(S.FX + 6 * S.FUSS, S.FZ + 6 * S.FUSS); r = [ok(AUGE >= v, f"Dachöffnung {2 * AUGE:.0f} m rund: Feldecken liegen {AUGE - e:.1f} m, die Ecken des weißen Rands {AUGE - v:.1f} m innerhalb")]
    r.append(ok(RAND - S.TOP >= 4, f"flaches Dach: Unterseite überall {RAND - S.TOP:.1f} m über der Oberkante der Tribünen, {DICKE:.1f} m dick, Oberseite {RAND + DICKE - S.GELAENDE:.1f} m über dem Gelände"))
    r.append(ok(d["gedeckt"] > .5, f"{100 * d['gedeckt']:.0f}% der Plätze liegen unter dem Dach; {d['flaeche']:.0f} m² Fläche"))
    # freie Sicht im Stehen: vom Auge jedes Platzes zur Oberkante der Tribünen gegenüber, unter Dach und LED-Ring hindurch; und der Ring selbst: Blick zu seiner Mitte gegenüber unter dem Dach
    frei = ring = sicht = 99
    for i, p in enumerate(S.alle_plaetze()):
        if i % 37: continue
        a = (p[0], p[1] + 1.75, p[2]); s = math.hypot(a[0], a[2]); lin = lambda x, r2, y2: a[1] + (y2 - a[1]) * (s - x) / (s + r2)
        frei = min(frei, RAND - max(a[1], S.TOP)); ring = min([ring] + [R0 - lin(q, S.KREIS, S.TOP) for q in (RING["radius"], -RING["radius"]) if s > q])
        if s > AUGE: sicht = min(sicht, RAND - lin(AUGE, RING["radius"], (R0 + R1) / 2))
    r.append(ok(frei > 0 and ring > 0, f"im Stehen (Auge 1,75 m) bleibt der Blick bis zum Rand gegenüber frei: {frei:.1f} m Luft unter dem Dach, {ring:.1f} m unter dem LED-Ring"))
    r.append(ok(sicht > 0, f"LED-Ring {d['ring'][0]:.0f} m Durchmesser, {RING['hoch']:.1f} m hoch, Unterkante {R0:.1f} m über dem Rasen: von jedem Platz unter dem Dach ist gegenüber die Mitte des Rings zu sehen (mindestens {sicht:.1f} m unter der Dachkante)"))
    licht = min(R0 - (o[1] + (y[1] - o[1]) * t) for o, y in LAMPEN for t in [min(1, (math.hypot(o[0], o[2]) - RING["radius"]) / math.hypot(y[0] - o[0], y[2] - o[2]) * .98)])
    r.append(ok(d["luxmin"] / d["lux"] >= .6 and licht > 0, f"Flutlicht: {d['strahler']} Strahler zu {FLUT['lumen'] / 1000:.0f} klm, im Mittel {d['lux']:.0f} Lux auf dem Feld, dunkelste Stelle {100 * d['luxmin'] / d['lux']:.0f} % davon; Strahlmitte läuft {licht:.1f} m unter dem LED-Ring durch")); return all(r)
