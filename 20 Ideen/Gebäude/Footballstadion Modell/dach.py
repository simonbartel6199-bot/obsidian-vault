"""Rundes, flaches Dach: Es liegt auf dem erhöhten Rand der Fassade auf und lässt über dem Spielfeld eine runde Öffnung frei. Daran sitzt das Flutlicht, und an Stahlseilen hängt ein schmaler LED-Ring."""
import math
import form

PI = math.pi
# ---------------------------------------------------------------- MASSE
ERHOEHT = 4.0 if form.DACH else 0.0                       # so weit liegt der Rand über der Oberkante der Tribünen; genau dort beginnt die flache Unterseite
AUGE = 63.5                         # Radius der runden Öffnung: das Feld mit den Endzonen und dem weißen Rand bleibt frei
DICKE = 2.8                         # Bauhöhe vom Rand bis zur Haut
RIPPEN = 72                         # ein Fachwerkträger je Binderachse, oben und unten mit einer LED-Leiste
RINGE = 8                           # Ringe zwischen Rand und Öffnung
LEISTE = .8                         # Breite der LED-Leisten
RING = dict(radius=56.0, hoch=3.0, unten=.8, seile=36)      # LED-Ring: Unterkante so weit über der Oberkante der Tribünen
FLUT = dict(je=4, lumen=150e3, streu=13.0, nutz=.8)         # Strahler je Rippe, Lichtstrom, halber Winkel bis zur halben Lichtstärke, Abzug für Alterung und Schmutz
FARBEN = dict(dachhaut=(.86, .87, .85), dachglas=(.62, .78, .84), dachrippe=(.80, .79, .75), dachring=(.93, .90, .82), dachlinie=(1, .87, .66), dachled=(1, .90, .72), dachflut=(1, 1, .97), dachkasten=(.13, .15, .16), dachseil=(.55, .57, .58))
LAMPEN = []                         # (Ort, Ziel) je Strahler
pol = form.pol                    # im Oval laufen Öffnung, Ringe und Träger im selben Abstand zur Fassade
# Ohne Dach: ein schmales, rundherum gleich hohes Lichtband auf der Innenkante des Rands
BAND = dict(unten=1.5, hoch=.75, tief=.5, lumen=170e3, streu=8.5)


def strahler(viereck, ort, ziel):
    """Ein Strahler am Ort, auf sein Ziel gerichtet: Leuchtfläche und Gehäuse."""
    LAMPEN.append((ort, ziel)); v = [z - p for p, z in zip(ort, ziel)]; l = math.hypot(*v); v = [c / l for c in v]; s = (-v[2] / math.hypot(v[0], v[2]), 0, v[0] / math.hypot(v[0], v[2])); h = (-s[2] * v[1], s[2] * v[0] - s[0] * v[2], s[0] * v[1])
    eck = lambda x, y, d: tuple(ort[c] + s[c] * x * .48 + h[c] * y * .36 + v[c] * d for c in range(3)); e4 = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    viereck("dachflut", *(eck(x, y, .16) for x, y in e4)); viereck("dachkasten", *(eck(x * 1.08, y * 1.08, -.16) for x, y in e4))
    for (x0, y0), (x1, y1) in zip(e4, e4[1:] + e4[:1]): viereck("dachkasten", eck(x0 * 1.08, y0 * 1.08, -.16), eck(x1 * 1.08, y1 * 1.08, -.16), eck(x1 * 1.08, y1 * 1.08, .15), eck(x0 * 1.08, y0 * 1.08, .15))


def zielpunkt(S, j):
    """Verteilt die Strahler gleichmäßig über das Feld, an den Rändern etwas dichter."""
    z = (((j * 7 + 3) % 24 + .5) / 24 * 2 - 1, ((j * 5 + j // 24) % 12 + .5) / 12 * 2 - 1); return math.copysign(abs(z[0]) ** .5, z[0]) * (S.FX + 3), 0, math.copysign(abs(z[1]) ** .5, z[1]) * (S.FZ + 3)


def lichtband(S, rand):
    """Offenes Stadion: Das Flutlicht steht als durchgehendes Band auf der Innenkante des Rands, auch über Logen und Videowand, und bleibt überall gleich hoch."""
    global RAND, AUSSEN, R0, R1
    RAND, AUSSEN, R0, R1 = rand, 0, rand, rand; b = BAND; y0 = S.TOP + b["unten"]; y1 = y0 + b["hoch"]; n = 288; linien = [[], []]
    for i in range(n + 1):
        f = 2 * PI * i / n; x, z = S.P(f, S.tief(f)); t = form.richtung(x, z); nah = lambda m, w: S.sichel_tiefe(f, w) if abs(math.remainder(t - m, 2 * PI)) < (1.45 if form.OVAL else 1.27) else 0
        d = S.tief(f, S.KREIS - max(nah(0, S.LOGE[0]), nah(PI, S.WAND)) + .1); d = min(d, S.K_D + .25) if S.K0 - .012 < f < S.K1 + .012 else min(d, S.BAND[-1] * S.REIHE + .5)
        for q, l in zip((0, b["tief"]), linien): l.append(S.P(f, d + q))
    p = lambda k, i, y: (linien[k][i][0], y, linien[k][i][1])
    for i in range(n):
        for k, u, o in ((0, y0, y1), (1, y0, y1)): S.viereck("dachring", p(k, i, u), p(k, i + 1, u), p(k, i + 1, o), p(k, i, o))
        for y in (y0, y1): S.viereck("dachring", p(0, i, y), p(0, i + 1, y), p(1, i + 1, y), p(1, i, y))
        S.viereck("dachlinie", *((q[0], q[1], q[2]) for q in (p(1, i, y0 - .01), p(1, i + 1, y0 - .01), p(0, i + 1, y0 - .01), p(0, i, y0 - .01))))
        if i % 4 == 0: m = [(a + c) / 2 for a, c in zip(linien[0][i], linien[1][i])]; S.stab("dachrippe", (m[0], S.H[-1], m[1]), (m[0], y0, m[1]), .18, .18)
    for i in range(n):
        a, c = p(0, i, 0), p(0, i + 1, 0)
        x, z = (a[0] + c[0]) / 2, (a[2] + c[2]) / 2; l = math.hypot(x, z); strahler(S.viereck, (x - x / l * .25, y0 + b["hoch"] / 2, z - z / l * .25), zielpunkt(S, i))


def bauen(S, R, rand):
    global RAND, AUSSEN, R0, R1
    if not form.DACH: return lichtband(S, rand)
    viereck, stab = S.viereck, S.stab; RAND, AUSSEN = rand, R; o = rand + DICKE; R0 = S.TOP + RING["unten"]; R1 = R0 + RING["hoch"]
    w = [2 * PI * (k + .5) / RIPPEN for k in range(RIPPEN + 1)]; rr = [AUGE + .6 + (R - AUGE - .6) * i / RINGE for i in range(RINGE + 1)]
    for k in range(RIPPEN):
        a, b = w[k], w[k + 1]; m = (a + b) / 2; e, q = (-math.sin(form.phi(a)) * LEISTE / 2, math.cos(form.phi(a)) * LEISTE / 2), lambda r, y, s: (lambda p: (p[0] + s * e[0], y, p[2] + s * e[1]))(pol(a, r, 0))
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
        for r, unten, d in ((S.KREIS + .7, S.TOP - .2, .35), (128.1, S.TOP - .3, .5)): stab("dachrippe", form.pol(a, r, unten), form.pol(a, r, rand + .1), d, d)
        # Flutlicht: vier Strahler nebeneinander an der Innenkante, jeder auf einen anderen Punkt des Felds gerichtet
        n = FLUT["je"]
        for i in range(n):
            t = m + (i - (n - 1) / 2) * 1.15 / form.mass(m, AUGE); strahler(viereck, pol(t, AUGE - .5, rand - .1), zielpunkt(S, k * n + i))


hoehe = lambda r: RAND + DICKE
unterkante = lambda r: RAND


def beleuchtung(S):
    """Waagerechte Beleuchtungsstärke auf dem Feld in Lux, Punkt für Punkt: Mittel und kleinster Wert. Gerechnet mit glockenförmigem Lichtkegel."""
    art = FLUT if form.DACH else BAND; c = math.log(2) / math.radians(art["streu"]) ** 2; I0 = art["lumen"] * c / PI * FLUT["nutz"]; e = []
    for i in range(13):
        for j in range(7):
            p = (S.FX * (i / 6 - 1), 0, S.FZ * (j / 3 - 1)); E = 0
            for o, z in LAMPEN:
                a, b = [z[q] - o[q] for q in range(3)], [p[q] - o[q] for q in range(3)]; d = math.hypot(*b); w = math.acos(min(1, sum(x * y for x, y in zip(a, b)) / d / math.hypot(*a))); E += I0 * math.exp(-c * w * w) * o[1] / d ** 3
            e.append(E)
    return sum(e) / len(e), min(e)


def daten():
    if not form.DACH: return dict(unten=round(R0, 2), lampen=[[round(c, 1) for c in o] for i, (o, _) in enumerate(LAMPEN) if i % 3 == 1])
    return dict(linie=form.linie(RING["radius"], 144), unten=round(R0, 2), oben=round(R1, 2), lampen=[[round(c, 1) for c in o] for i, (o, _) in enumerate(LAMPEN) if i % FLUT["je"] == 1])


def zahlen(S, plaetze):
    E, k = beleuchtung(S)
    if not form.DACH: return dict(rand=RAND, erhoeht=0, gedeckt=0, strahler=len(LAMPEN), lux=E, luxmin=k, auge=0, ring=[0, 0, 0, 0], band=[S.TOP + BAND["unten"], BAND["hoch"]], oeffnung=[0, 0])
    drin = sum(form.radius(p[0], p[2]) >= AUGE for p in plaetze); u = form.linie(RING["radius"], 360)
    return dict(auge=2 * AUGE, oeffnung=form.spanne(AUGE), rand=RAND, oben=RAND + DICKE, spann=2 * AUSSEN, erhoeht=ERHOEHT, gedeckt=drin / len(plaetze), flaeche=form.flaeche(AUSSEN) - form.flaeche(AUGE), breite=AUSSEN - AUGE, strahler=len(LAMPEN), lux=E, luxmin=k, ring=[form.spanne(RING["radius"])[0], RING["hoch"], R0, sum(math.dist(a, b) for a, b in zip(u, u[1:] + u[:1])), form.spanne(RING["radius"])[1]])


def pruefen(S, ok, z):
    d = z["dach"]
    if not form.DACH: return offen(S, ok, z)
    e, v = form.radius(S.FX, S.FZ), form.radius(S.FX + 6 * S.FUSS, S.FZ + 6 * S.FUSS); r = [ok(AUGE >= v, f"Dachöffnung {d['oeffnung'][0]:.0f} × {d['oeffnung'][1]:.0f} m: Feldecken liegen {AUGE - e:.1f} m, die Ecken des weißen Rands {AUGE - v:.1f} m innerhalb")]
    r.append(ok(RAND - S.TOP >= 4, f"flaches Dach: Unterseite überall {RAND - S.TOP:.1f} m über der Oberkante der Tribünen, {DICKE:.1f} m dick, Oberseite {RAND + DICKE - S.GELAENDE:.1f} m über dem Gelände"))
    r.append(ok(d["gedeckt"] > .5, f"{100 * d['gedeckt']:.0f}% der Plätze liegen unter dem Dach; {d['flaeche']:.0f} m² Fläche"))
    # freie Sicht im Stehen: vom Auge jedes Platzes zur Oberkante der Tribünen gegenüber, unter Dach und LED-Ring hindurch; und der Ring selbst: Blick zu seiner Mitte gegenüber unter dem Dach
    frei = ring = sicht = 99
    for i, p in enumerate(S.alle_plaetze()):
        if i % 37: continue
        a = (p[0], p[1] + 1.75, p[2]); s = form.radius(a[0], a[2]); lin = lambda x, r2, y2: a[1] + (y2 - a[1]) * (s - x) / (s + r2)
        frei = min(frei, RAND - max(a[1], S.TOP)); ring = min([ring] + [R0 - lin(q, S.KREIS, S.TOP) for q in (RING["radius"], -RING["radius"]) if s > q])
        if s > AUGE: sicht = min(sicht, RAND - lin(AUGE, RING["radius"], (R0 + R1) / 2))
    r.append(ok(frei > 0 and ring > 0, f"im Stehen (Auge 1,75 m) bleibt der Blick bis zum Rand gegenüber frei: {frei:.1f} m Luft unter dem Dach, {ring:.1f} m unter dem LED-Ring"))
    r.append(ok(sicht > 0, f"LED-Ring {d['ring'][0]:.0f} × {d['ring'][4]:.0f} m, {RING['hoch']:.1f} m hoch, Unterkante {R0:.1f} m über dem Rasen: von jedem Platz unter dem Dach ist gegenüber die Mitte des Rings zu sehen (mindestens {sicht:.1f} m unter der Dachkante)"))
    licht = min(R0 - (o[1] + (y[1] - o[1]) * t) for o, y in LAMPEN for t in [min(1, (form.radius(o[0], o[2]) - RING["radius"]) / math.hypot(y[0] - o[0], y[2] - o[2]) * .98)])
    r.append(ok(d["luxmin"] / d["lux"] >= .6 and licht > 0, f"Flutlicht: {d['strahler']} Strahler zu {FLUT['lumen'] / 1000:.0f} klm, im Mittel {d['lux']:.0f} Lux auf dem Feld, dunkelste Stelle {100 * d['luxmin'] / d['lux']:.0f} % davon; Strahlmitte läuft {licht:.1f} m unter dem LED-Ring durch")); return all(r)


def offen(S, ok, z):
    """Ohne Dach: Lichtband auf dem Rand, freie Bahn über Tribüne und Logen, Blendung, Beleuchtungsstärke."""
    d = z["dach"]; y = S.TOP + BAND["unten"]; hoehe = [p[1] for n in ("dachring", "dachlinie") for p in S.TEILE[n][0]]; r = [ok(max(hoehe) - min(hoehe) <= BAND["hoch"] + .02, f"ohne Dach: Rand und Lichtband rundherum gleich hoch, Oberkante {max(hoehe) - S.GELAENDE:.1f} m über dem Gelände")]
    winkel = min(math.degrees(math.atan2(o[1] - 1.5, math.hypot(o[0], o[2]))) for o, _ in LAMPEN); r.append(ok(winkel >= 20, f"Strahler stehen von der Feldmitte aus mindestens {winkel:.0f}° hoch, also über der üblichen Blickrichtung"))
    frei = 99                                       # Strahlmitte über den Köpfen der obersten Reihen
    for o, q in LAMPEN:
        l = math.hypot(q[0] - o[0], q[2] - o[2])
        for w in range(1, 40, 2):
            k = w / l; x, h, zz = o[0] + (q[0] - o[0]) * k, o[1] - o[1] * k, o[2] + (q[2] - o[2]) * k; g = min(range(0, 360, 5), key=lambda g: math.dist((x, zz), S.P(math.radians(g), 40))); f = math.radians(g); a, b = S.P(f, 0); dd = (x - a) * math.cos(f) + (zz - b) * math.sin(f)
            if 0 < dd < S.tief(f): frei = min(frei, h - S.lauf(dd) - 1.9)
    r.append(ok(frei > 0, f"Strahlmitte bleibt {frei:.1f} m über stehenden Zuschauern")); r.append(ok(d["luxmin"] / d["lux"] >= .6 and d["lux"] >= 2000, f"Flutlicht: {d['strahler']} Strahler zu {BAND['lumen'] / 1000:.0f} klm, im Mittel {d['lux']:.0f} Lux, dunkelste Stelle {100 * d['luxmin'] / d['lux']:.0f} % davon")); return all(r)
