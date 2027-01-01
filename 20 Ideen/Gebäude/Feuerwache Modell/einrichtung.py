"""Möbel, Menschen, Bäume und die Autos der Mannschaft. Die Einsatzfahrzeuge stehen in fahrzeuge.py."""
import math
from bauteile import kasten, prisma, dreh, stab, stumpf, modul, saeulig, setze, lage


def rad(u, d, r=.5, b=.3):
    s = 1 if u > 0 else -1
    for x0, x1, q, f in ((u - s * b, u, r, "reifen"), (u - s * .02, u + s * .015, r * .55, "felge")):
        a, e = sorted((x0, x1)); n = 14; from_ = [(r + q * math.cos(2 * math.pi * i / n), d + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
        laengs(f, [(y, z) for y, z in from_], a, e)


def laengs(f, form, u0, u1):
    """Seitenprofil (y, d) quer zum Fahrzeug von u0 nach u1 gezogen, konvex."""
    from bauteile import koerper
    a = sum(form[i][0] * form[(i + 1) % len(form)][1] - form[(i + 1) % len(form)][0] * form[i][1] for i in range(len(form)))
    if a < 0: form = form[::-1]
    n = len(form); koerper(f, [(u0, y, d) for y, d in form] + [(u1, y, d) for y, d in form], [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def leiter(f, a, b, breite, n):
    for s in (-1, 1): stab(f, (s * breite / 2, a[0], a[1]), (s * breite / 2, b[0], b[1]), .07, .12)
    for i in range(n): t = (i + .5) / n; y, d = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; kasten(f, -breite / 2, breite / 2, y - .02, y + .02, d - .02, d + .02)


def moebel():
    with modul("Bett"): kasten("holz", -.5, .5, .15, .38, -1.05, 1.05); kasten("stoff_weiss", -.47, .47, .38, .55, -1.0, 1.0); kasten("stoff_blau", -.48, .48, .5, .59, -.45, 1.02); kasten("stoff_weiss", -.34, .34, .55, .66, -.95, -.55); kasten("holz", -.5, .5, .15, .95, -1.1, -1.05)
    with modul("Schrank"): kasten("holz", -.5, .5, 0, 2.05, -.3, .3); kasten("holz_dunkel", -.01, .01, .08, 2.0, .3, .31)
    with modul("Spind"): kasten("stahl_grau", -.2, .2, 0, 1.9, -.25, .25); kasten("schwarz", .1, .13, 1.0, 1.15, .25, .27)
    with modul("Alarmspind"):             # offener Haken mit Einsatzjacke, Hose und Helm
        kasten("stahl_grau", -.3, -.28, 0, 1.95, -.25, .25); kasten("stahl_grau", -.28, .3, 1.7, 1.73, -.25, .25); kasten("stahl_grau", -.28, .3, .0, .06, -.25, .25); kasten("einsatz", -.2, .2, .75, 1.55, -.12, .14); kasten("fahrzeug_gelb", -.21, .21, 1.02, 1.08, -.13, .15); kasten("einsatz", -.17, .17, .32, .78, -.1, .1)
        dreh("helm", [(.15, 1.73), (.14, 1.84), (.05, 1.93)], 0, 0, 9); [kasten("schwarz", s * .04, s * .15, .06, .34, -.1, .17) for s in (-1, 1)]
    with modul("Doppelspind"):            # 80 cm: links 30 cm verschlossen für private Kleidung, rechts 50 cm offen für die Einsatzkleidung
        kasten("stoff_blau", -.4, -.1, 0, 1.95, -.25, .25); kasten("schwarz", -.16, -.14, 1.0, 1.15, .25, .27); kasten("stahl_grau", .38, .4, 0, 1.95, -.25, .25); kasten("stahl_grau", -.1, .38, 1.7, 1.73, -.25, .25); kasten("stahl_grau", -.1, .38, 0, .06, -.25, .25); kasten("einsatz", -.03, .33, .75, 1.55, -.12, .14); kasten("fahrzeug_gelb", -.04, .34, 1.02, 1.08, -.13, .15); kasten("einsatz", 0, .3, .32, .78, -.1, .1)
        dreh("helm", [(.15, 1.73), (.14, 1.84), (.05, 1.93)], .14, 0, 9); [kasten("schwarz", .15 + s * .03, .15 + s * .13, .06, .34, -.1, .17) for s in (-1, 1)]
    with modul("Bank"): kasten("holz", -.9, .9, .4, .46, -.17, .17); [kasten("stahl_grau", s * .7 - .03, s * .7 + .03, 0, .4, -.14, .14) for s in (-1, 1)]
    with modul("Stiefelwäsche"): kasten("stahl", -.8, .8, 0, .14, -.35, .35); kasten("stahl", -.8, .8, .14, 1.1, -.35, -.29); [dreh("stoff_blau", [(.1, .14), (.1, .5)], a, 0, 9) for a in (-.5, -.2, .2, .5)]; stab("stahl", (-.7, 1.1, -.1), (.7, 1.1, -.1), .05)
    with modul("Waschrinne"): kasten("stahl", -.9, .9, .7, .95, -.25, .25); [stab("stahl", (a, 1.25, -.2), (a, 1.2, .02), .04) for a in (-.6, 0, .6)]; kasten("stahl_grau", -.85, .85, 0, .7, -.2, .1)
    with modul("Wäschewagen"): kasten("fahrzeug_gelb", -.34, .34, .15, .95, -.3, .3); kasten("schwarz", -.3, .3, .95, 1.0, -.27, .27); [dreh("schwarz", [(.05, 0), (.05, .15)], a, c, 6) for a in (-.25, .25) for c in (-.2, .2)]
    with modul("Serverschrank"): kasten("schwarz", -.35, .35, 0, 2.1, -.45, .45); [kasten("blaulicht", -.25, .1, .4 + .3 * i, .43 + .3 * i, .45, .46) for i in range(5)]
    with modul("Gefahrstoffschrank"): kasten("fahrzeug_gelb", -.58, .58, 0, 1.95, -.3, .3); kasten("schwarz", -.005, .005, .1, 1.9, .3, .31); kasten("rot", -.4, -.15, 1.3, 1.55, .3, .31)
    with modul("Schreibtisch"): kasten("holz", -.8, .8, .71, .75, -.4, .4); [kasten("stahl_grau", s * .74, s * .78, 0, .71, -.35, .35) for s in (-1, 1)]; kasten("schwarz", -.3, .3, .85, 1.2, -.2, -.16); kasten("schwarz", -.05, .05, .75, .86, -.2, -.16)
    with modul("Stuhl"): kasten("stoff_rot", -.22, .22, .42, .48, -.22, .22); kasten("stoff_rot", -.22, .22, .55, .9, .18, .22); [kasten("stahl_grau", a - .015, a + .015, 0, .9 if c > 0 else .42, c - .015, c + .015) for a in (-.2, .2) for c in (-.2, .2)]
    with modul("Tisch lang"): kasten("holz", -1.1, 1.1, .71, .76, -.45, .45); [kasten("holz_dunkel", a - .04, a + .04, 0, .71, c - .04, c + .04) for a in (-1.0, 1.0) for c in (-.37, .37)]
    with modul("Schultisch"): kasten("holz", -.7, .7, .71, .74, -.3, .3); [kasten("stahl_grau", s * .64, s * .67, 0, .71, -.27, .27) for s in (-1, 1)]
    with modul("Sofa"): kasten("leder", -1.1, 1.1, .12, .42, -.42, .42); kasten("leder", -1.1, 1.1, .42, .82, .22, .42); [kasten("leder", s * .92, s * 1.1, .42, .62, -.42, .22) for s in (-1, 1)]
    with modul("Werkbank"): kasten("holz", -1.0, 1.0, .85, .92, -.38, .38); kasten("stahl_grau", -.95, -.4, .05, .85, -.33, .33); kasten("stahl_grau", .4, .95, .05, .85, -.33, .33); kasten("stahl_grau", -1.0, 1.0, 1.1, 1.9, -.38, -.34); [kasten("fahrzeug_rot", -.8 + .4 * i, -.7 + .4 * i, 1.25, 1.7, -.34, -.3) for i in range(5)]
    with modul("Regal"):
        [kasten("stahl_grau", a - .03, a + .03, 0, 2.6, c - .03, c + .03) for a in (-1.2, 1.2) for c in (-.37, .37)]
        for i, y in enumerate((.2, .95, 1.7, 2.45)): kasten("stahl_grau", -1.2, 1.2, y, y + .05, -.4, .4); [kasten(("karton", "fahrzeug_rot", "stoff_blau", "karton", "fahrzeug_gelb")[(i + j) % 5], -1.1 + j * .46, -.72 + j * .46, y + .05, y + .35 + .08 * ((i * 2 + j) % 3), -.3, .3) for j in range(5) if i < 3]
    with modul("Flaschenregal"):
        [kasten("stahl_grau", s * 1.0 - .03, s * 1.0 + .03, 0, 1.9, -.3, .3) for s in (-1, 1)]
        for y in (.25, .75, 1.25, 1.75): kasten("stahl_grau", -1.0, 1.0, y - .04, y, -.3, .3); [laengs_z("fahrzeug_gelb", -.85 + .28 * i, y + .1, .09, -.28, .25) for i in range(7)]
    with modul("Waschbecken"): kasten("keramik", -.3, .3, .72, .88, -.22, .22); kasten("spiegel", -.28, .28, 1.2, 1.9, -.23, -.21)
    with modul("WC"): kasten("keramik", -.19, .19, .05, .42, -.3, .25); kasten("keramik", -.2, .2, .42, .95, -.32, -.2)
    with modul("Dusche"): kasten("glas_hell", .43, .45, .05, 2.0, -.45, .45); kasten("keramik", -.45, .45, .0, .05, -.45, .45); stab("stahl", (-.35, 2.0, 0), (-.1, 2.1, 0), .05)
    with modul("Küchenzeile"): kasten("holz_dunkel", -1.5, 1.5, .05, .86, -.3, .3); kasten("stahl", -1.5, 1.5, .86, .9, -.32, .32); kasten("schwarz", -.3, .3, .9, .91, -.2, .2); kasten("holz_dunkel", -1.5, 1.5, 1.45, 2.1, -.32, 0)
    with modul("Kochinsel"): kasten("holz_dunkel", -1.2, 1.2, .05, .86, -.5, .5); kasten("kalkstein", -1.3, 1.3, .86, .92, -.58, .58); [dreh("stahl", [(.14, .92), (.14, 1.12)], a, 0, 10) for a in (-.5, .1, .6)]
    with modul("Laufband"): kasten("schwarz", -.4, .4, .05, .2, -.9, .9); [stab("stahl_grau", (s * .36, .2, .7), (s * .36, 1.25, .85), .06) for s in (-1, 1)]; kasten("schwarz", -.4, .4, 1.2, 1.45, .8, .88)
    with modul("Rudergerät"): kasten("stahl_grau", -.05, .05, .3, .38, -1.1, .8); kasten("schwarz", -.18, .18, .38, .45, -.4, -.1); dreh("schwarz", [(.3, .1), (.3, .6)], 0, .95, 12)
    with modul("Hantelbank"): kasten("leder", -.15, .15, .4, .48, -.6, .6); stab("stahl", (-1.0, 1.1, .5), (1.0, 1.1, .5), .04); [kasten("schwarz", s * .78, s * .92, .9, 1.3, .3, .7) for s in (-1, 1)]; [stab("stahl_grau", (s * .5, 0, .5), (s * .5, 1.1, .5), .06) for s in (-1, 1)]
    with modul("Waschmaschine"): kasten("fahrzeug_weiss", -.35, .35, 0, 1.0, -.35, .35); prisma("schwarz", [(.2 * math.cos(a), .5 + .2 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))], .35, .37)
    with modul("Kompressor"): kasten("stoff_blau", -.9, .9, .1, 1.5, -.45, .45); kasten("schwarz", -.6, .1, .8, 1.3, .45, .47); [dreh("fahrzeug_gelb", [(.12, .1), (.12, 1.4), (.04, 1.55)], 1.15 + .28 * i, -.2, 9) for i in range(3)]
    with modul("Rollcontainer"):          # Gitterwagen 1,2 × 0,8 m
        kasten("stahl_grau", -.6, .6, .16, .22, -.4, .4); [kasten("schwarz", a - .04, a + .04, 0, .16, c - .05, c + .05) for a in (-.5, .5) for c in (-.3, .3)]; [kasten("alu", a - .02, a + .02, .22, 1.65, c - .02, c + .02) for a in (-.58, .58) for c in (-.38, .38)]
        [kasten("alu", -.58, .58, y, y + .03, c - .012, c + .012) for y in (.7, 1.15, 1.62) for c in (-.38, .38)]; kasten("fahrzeug_rot", -.52, .1, .22, .9, -.34, .34); kasten("karton", .14, .5, .22, 1.2, -.34, .34); kasten("fahrzeug_gelb", -.5, .05, .9, 1.3, -.3, .3)
    with modul("Hebebühne"):
        for s in (-1, 1): [kasten("fahrzeug_gelb", s * 1.75, s * 2.05, 0, 4.2, c - .2, c + .2) for c in (-2.6, 2.6)]; kasten("fahrzeug_gelb", s * .75, s * 1.15, .1, .22, -4.3, 4.3)
    with modul("Arbeitsgrube"):
        kasten("grube", -.5, .5, .004, .012, -4.8, 4.8); [kasten("fahrzeug_gelb", s * .5, s * .62, .004, .03, -4.9, 4.9) for s in (-1, 1)]; [kasten("fahrzeug_gelb", -.62, .62, .004, .03, s * 4.8, s * 4.92) for s in (-1, 1)]
    with modul("Waschportal"): [kasten("stahl", s * 2.1, s * 2.5, 0, 4.4, -.4, .4) for s in (-1, 1)]; kasten("stahl", -2.5, 2.5, 4.4, 4.9, -.45, .45); [dreh("stoff_blau", [(.45, .2), (.45, 3.9)], s * 1.7, 0, 12) for s in (-1, 1)]
    with modul("Schlauchwäsche"):         # Waschanlage mit Trog und Haspel
        kasten("stahl", -4.5, 1.6, .6, .95, -.45, .45); [kasten("stahl_grau", a - .05, a + .05, 0, .6, c - .05, c + .05) for a in (-4.3, -2.4, -.4, 1.4) for c in (-.35, .35)]; kasten("stoff_blau", 1.7, 3.1, .2, 1.6, -.6, .6); kasten("schlauch", -4.4, 1.5, .93, .97, -.08, .08)
    with modul("Schlauchrolle"): laengs_z("schlauch", 0, .24, .24, -.05, .05); laengs_z("kupfer", 0, .24, .07, -.06, .06)
    with modul("Schlauchregal"):
        [kasten("stahl_grau", s * 1.2 - .03, s * 1.2 + .03, 0, 2.2, -.28, .28) for s in (-1, 1)]
        for y in (.1, .8, 1.5): kasten("stahl_grau", -1.2, 1.2, y - .04, y, -.28, .28); [(laengs_x("schlauch", y + .25, 0, .24, -1.08 + .135 * i, -.99 + .135 * i)) for i in range(17)]
    with modul("Generator"): kasten("stoff_blau", -2.2, 2.2, .3, 2.0, -.8, .8); kasten("schwarz", -2.3, 2.3, 0, .3, -.85, .85); dreh("stahl", [(.14, 2.0), (.14, 5.6)], -1.6, 0, 9)
    with modul("Kessel"): dreh("stahl", [(.7, .15), (.75, .3), (.75, 2.1), (.5, 2.35)], 0, 0, 14); kasten("stoff_rot", .55, 1.0, .5, 1.1, -.25, .25); stab("kupfer", (0, 2.3, 0), (0, 4.5, 0), .2)
    with modul("Autowrack"):
        laengs("wrack", [(.3, 2.0), (.8, 1.95), (.95, .9), (1.3, .35), (1.32, -.9), (.95, -1.75), (.3, -1.9)], -.82, .82); [kasten("scheibe", s * .81, s * .835, .9, 1.25, -.95, .35) for s in (-1, 1)]; [rad(s * .82, d, .3, .2) for s in (-1, 1) for d in (1.25, -1.25)]
    with modul("PKW a"): auto("auto_a")
    with modul("PKW b"): auto("auto_b")
    with modul("PKW c"): auto("auto_c")
    for f in ("einsatz", "hemd"):
        with modul("Mensch " + f):
            [kasten(f if f == "einsatz" else "hose", s * .03, s * .17, 0, .85, -.09, .09) for s in (-1, 1)]; kasten(f, -.22, .22, .83, 1.45, -.13, .13); [kasten(f, s * .22, s * .32, .82, 1.42, -.08, .08) for s in (-1, 1)]; dreh("haut", [(.07, 1.45), (.11, 1.56), (.1, 1.7), (.03, 1.77)], 0, 0, 8)
            if f == "einsatz": dreh("helm", [(.16, 1.64), (.14, 1.76), (.05, 1.83)], 0, 0, 9); [kasten("fahrzeug_gelb", -.325, .325, y, y + .05, -.135, .135) for y in (1.0,)]
    with modul("Baum"):
        dreh("stamm", [(.2, 0), (.14, .4), (.11, 3.2)], 0, 0, 7)
        for i, (u, y, d, q) in enumerate(((0, 4.3, 0, 1.9), (.9, 3.6, .5, 1.25), (-.8, 3.8, -.6, 1.3), (-.3, 3.5, 1.0, 1.15), (.4, 5.5, -.3, 1.4), (-.5, 5.2, .5, 1.2))):
            dreh("laub" if i % 2 else "laub_hell", [(q * math.cos(w), y + q * .95 * math.sin(w)) for w in (-1.45, -.85, -.3, .25, .8, 1.45)], u, d, 9, winkel=i * .7)
    with modul("Kandelaber"):
        dreh("eisen", [(.26, 0), (.26, .25), (.12, .4), (.09, 1.0), (.06, 3.6), (.1, 3.7)], 0, 0, 9); stab("eisen", (-.6, 3.5, 0), (.6, 3.5, 0), .06); [dreh("licht", [(.06, a + .05), (.19, a + .2), (.17, a + .4), (.04, a + .5)], u, 0, 9) for u, a in ((-.6, 3.5), (.6, 3.5), (0, 3.9))]
    with modul("Hydrant"): dreh("fahrzeug_rot", [(.16, 0), (.12, .1), (.12, .75), (.17, .8), (.05, 1.0)], 0, 0, 9); stab("alu", (-.25, .6, 0), (.25, .6, 0), .12)


def auto(f):
    laengs(f, [(.3, 2.15), (.75, 2.1), (.9, 1.0), (1.4, .35), (1.43, -1.0), (.98, -1.95), (.3, -2.1)], -.86, .86); [kasten("scheibe", s * .85, s * .872, .93, 1.32, -1.1, .4) for s in (-1, 1)]; [rad(s * .86, d, .32, .2) for s in (-1, 1) for d in (1.35, -1.3)]


def laengs_z(f, u, y, r, d0, d1, n=10): prisma(f, [(u + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], d0, d1)
def laengs_x(f, y, d, r, u0, u1, n=10): laengs(f, [(y + r * math.cos(2 * math.pi * i / n), d + r * math.sin(2 * math.pi * i / n)) for i in range(n)], u0, u1)
