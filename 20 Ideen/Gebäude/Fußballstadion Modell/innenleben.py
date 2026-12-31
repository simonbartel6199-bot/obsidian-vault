#!/usr/bin/env python3
"""Innenleben des Fußballstadions: Räume unter den Tribünen, auf den Umläufen, in den Türmen und im Haus der Mannschaften.

Wird von stadion.py aufgerufen (bauen) und benutzt dessen Maße und Bauteile. Jeder Raum steht in RAEUME, jede Wand in WAENDE;
daraus entstehen die Raumpläne, die Beschriftung der Ansicht und die Prüfung der Wege.
"""
import math, random

S = None                          # Modul stadion
RAEUME, WAENDE, HINDERNISSE = [], [], []     # Räume; Wände (Ebene, Strecke, Halbdicke); sonstige Hindernisse (Ebene, Vieleck)
ZAEHLER = {}                      # Toiletten je Bereich: Damen, Herren, Urinale, barrierefrei
WAND, HOEHE = .10, 2.70           # Dicke der Innenwände, lichte Höhe der Räume
KABINE, URINAL = .95, .70         # Breite einer WC-Kabine und eines Urinals
GANG = (21.4, 24.35)              # Spielergang hinter den Kabinen: Abstand von der ersten Reihe
KIOSK = (19.3, 21.9)              # Buden auf Umlauf 2
# Mindestzahlen, jeweils der strengere Wert aus § 12 VStättV Bayern und Art. 34 des DFL-Regelwerks: bis 1.000, bis 20.000, darüber je 100 Plätze
TOILETTEN = dict(bayern=((1.2, .8, 1.2), (.8, .4, .6), (.4, .3, .6)), dfl=((3, 1, 2), (1.2, .4, .8), (.9, .3, .6), (.6, .2, .4)))

FARBEN = {
    "innenwand": (.90, .89, .86), "trenn": (.42, .52, .58), "keramik": (.96, .97, .97), "innendecke": (.92, .92, .90), "tuer": (.45, .33, .23), "schirmbild": (.42, .66, .88), "textil_rot": (.68, .13, .10), "textil_blau": (.22, .36, .56), "polster": (.28, .33, .40), "metall": (.70, .73, .75), "becken": (.45, .75, .85), "gold": (.86, .68, .26), "pflanze": (.25, .46, .22),
    "b_team": (.70, .36, .31), "b_gast": (.40, .52, .66), "b_medien": (.52, .50, .70), "b_medizin": (.56, .76, .64), "b_sicher": (.86, .74, .38), "b_wc": (.62, .78, .84), "b_gastro": (.88, .64, .40), "b_technik": (.62, .63, .64), "b_fan": (.84, .52, .50), "b_buero": (.80, .72, .60), "b_vip": (.62, .47, .62), "b_weg": (.80, .78, .73), "b_museum": (.74, .62, .44), "b_hotel": (.60, .66, .52), "b_rasen": (.33, .58, .27),
}
ART = {"team": "Mannschaften", "gast": "Gastmannschaft", "medien": "Medien", "medizin": "Medizin", "sicher": "Sicherheit", "wc": "Toiletten", "gastro": "Essen und Trinken", "technik": "Technik und Lager", "fan": "Fans", "buero": "Büros", "vip": "VIP", "weg": "Wege und Aufzüge", "museum": "Museum", "hotel": "Hotel", "rasen": "Aufwärmen"}


# ---------------------------------------------------------------- Rahmen und Grundbauteile
class Rahmen:
    """Örtliches Achsenkreuz: u längs, d in die Tiefe, dazu die Gruppe der Bauteile."""
    def __init__(self, gruppe, f): self.g, self.f = gruppe, f; o, a, b = f(0, 0), f(1, 0), f(0, 1); self.u, self.d = (a[0] - o[0], a[1] - o[1]), (b[0] - o[0], b[1] - o[1])
    def __call__(self, u, d): return self.f(u, d)
    def w(self, r): x, z = {"r": self.u, "l": (-self.u[0], -self.u[1]), "h": self.d, "v": (-self.d[0], -self.d[1])}[r]; return math.atan2(x, z)


def tribuene(s): return Rahmen("Räume " + s, lambda u, d: S.P(s, u, d))
def eck(grad):
    w = math.radians(grad); return Rahmen("Räume Eckrang", lambda u, d: (S.eckpunkt(w, d)[0] - u * math.cos(w), S.eckpunkt(w, d)[1] - u * math.sin(w)))
def turm(sx): return Rahmen("Räume Turm " + ("rechts" if sx > 0 else "links"), lambda w, n: S.ecke(w, n, sx))
def welt(g): return Rahmen(g, lambda x, z: (x, z))


def block(F, farbe, u0, u1, d0, d1, y0, y1, ohne="u"):
    p, f = S.teil(F.g, farbe); n = len(p); q = [F(u, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]; p += [(x, y, z) for y in (y0, y1) for x, z in q]
    for s, (a, b, c, d) in dict(u=(0, 1, 2, 3), o=(4, 7, 6, 5), v=(0, 4, 5, 1), r=(1, 5, 6, 2), h=(2, 6, 7, 3), l=(3, 7, 4, 0)).items():
        if s not in ohne: f += [(n + a, n + b, n + c), (n + a, n + c, n + d)]


def flaeche(F, farbe, u0, u1, d0, d1, y): S.viereck(S.teil(F.g, farbe), *[(x, y, z) for x, z in (F(u0, d0), F(u1, d0), F(u1, d1), F(u0, d1))])
def stell(F, modul, u, d, y, r="v"): x, z = F(u, d); S.setze(modul, x, y, z, F.w(r))
def mensch(F, u, d, y, r="v", dreh=0.0): x, z = F(u, d); S.MENSCHEN.append((x, y, z, (F.w(r) + dreh + math.pi) % (2 * math.pi) - math.pi))


def reihe(F, modul, a, b, quer, y, r, schritt, laengs="u", frei=()):
    """Stellt gleiche Möbel zwischen a und b auf, ausgelassen werden die Bereiche in frei."""
    n = int((b - a + 1e-6) / schritt); o = 0
    for i in range(n):
        m = (a + b) / 2 + (i - (n - 1) / 2) * schritt
        if any(p - schritt / 2 < m < q + schritt / 2 for p, q in frei): continue
        stell(F, modul, *((m, quer) if laengs == "u" else (quer, m)), y, r); o += 1
    return o


def eintrag(F, name, art, y, u0, u1, d0, d1, flaeche_=None):
    q = [F(u, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]; RAEUME.append(dict(name=name, art=art, y=y, form=q, m2=flaeche_ or abs((u1 - u0) * (d1 - d0)), mitte=F((u0 + u1) / 2, (d0 + d1) / 2), gruppe=F.g, tueren=[]))


def raum(F, name, art, y, u0, u1, d0, d1, tueren=(), glas="", ohne="", h=HOEHE, decke=True, belag=None, wand="innenwand"):
    """Raum mit Wänden, Decke und Licht. tueren: (Seite, Lage, Breite); Seiten: v vorn (d0), h hinten (d1), l (u0), r (u1)."""
    eintrag(F, name, art, y, u0, u1, d0, d1); Y = y + .04; t = WAND; flaeche(F, belag or "b_" + art, u0, u1, d0, d1, Y)
    if decke:
        flaeche(F, "innendecke", u0, u1, d0, d1, y + h); L = u1 - u0
        for i in range(max(1, round((d1 - d0) / 3.2))): m = d0 + (d1 - d0) * (i + .5) / max(1, round((d1 - d0) / 3.2)); block(F, "licht", u0 + L * .15, u1 - L * .15, m - .07, m + .07, y + h - .05, y + h - .01, "o")
    for s in "vhlr":
        if s in ohne: continue
        a, b = (u0, u1) if s in "vh" else (d0, d1); q0, q1 = {"v": (d0, d0 + t), "h": (d1 - t, d1), "l": (u0, u0 + t), "r": (u1 - t, u1)}[s]; offen = [(m - w / 2, m + w / 2) for z, m, w in tueren if z == s]
        B = lambda f, p, q, y0, y1, o="u": block(F, f, *((p, q, q0, q1) if s in "vh" else (q0, q1, p, q)), y0, y1, o)
        for p, q in S.abzug(a, b, offen):
            if s in glas: B("gelaender", p, q, Y, y + h); B("metall", p, q, Y, Y + .08); [B("metall", v, v + .05, Y, y + h) for v in (p, q - .05)]
            else: B(wand, p, q, Y, y + h)
            c = (q0 + q1) / 2; WAENDE.append((y, *((F(p, c), F(q, c)) if s in "vh" else (F(c, p), F(c, q)))))
        for p, q in offen:
            B(wand if s not in glas else "metall", p, q, y + 2.12, y + h, ""); m = (q0 + q1) / 2; RAEUME[-1]["tueren"].append(F((p + q) / 2, m) if s in "vh" else F(m, (p + q) / 2))
            if q - p < 1.5:                            # offen stehendes Türblatt
                l = q - p - .1; i0, i1 = (q1, q1 + l) if s in "vl" else (q0 - l, q0); block(F, "tuer", *((p, p + .05, i0, i1) if s in "vh" else (i0, i1, p, p + .05)), Y, y + 2.08)


def sektor(name, art, w0, w1, d0, d1, y, tueren=()):
    """Raum im Eckrang zwischen zwei Winkeln (Grad); tueren: (Seite, Winkel oder Tiefe, Breite)."""
    F = eck((w0 + w1) / 2); K = lambda w, d: S.eckpunkt(math.radians(w), d); m = max(1, round((w1 - w0) / 3)); W = [w0 + (w1 - w0) * i / m for i in range(m + 1)]; T = lambda f: S.teil(F.g, f); Y = y + .04
    form = [K(w, d0) for w in W] + [K(w, d1) for w in W[::-1]]; a = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(form, form[1:] + form[:1]))) / 2
    RAEUME.append(dict(name=name, art=art, y=y, form=form, m2=a, mitte=K((w0 + w1) / 2, (d0 + d1) / 2), gruppe=F.g, tueren=[]))
    for u, v in zip(W, W[1:]):
        for f, h in (("b_" + art, Y), ("innendecke", y + HOEHE)): S.viereck(T(f), *[(x, h, z) for x, z in (K(u, d0), K(v, d0), K(v, d1), K(u, d1))])
    for d in (d0 + (d1 - d0) * .25, d0 + (d1 - d0) * .75): p, q = K(w0 + (w1 - w0) * .2, d), K(w1 - (w1 - w0) * .2, d); S.stab(T("licht"), (p[0], y + HOEHE - .05, p[1]), (q[0], y + HOEHE - .05, q[1]), .08)
    def zug(p, y0, y1):
        for a, b in zip(p, p[1:]):
            S.viereck(T("innenwand"), (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]))
            if y0 < y + 1: WAENDE.append((y, a, b))
    for s in "vhlr":
        L = lambda w: math.degrees(w / 2 / (8 + (d0 if s == "v" else d1))) if s in "vh" else w / 2; offen = [(m - L(w), m + L(w)) for z, m, w in tueren if z == s]; a, b = (w0, w1) if s in "vh" else (d0, d1); G = (lambda v: K(v, d0 if s == "v" else d1)) if s in "vh" else (lambda v: K(w0 if s == "l" else w1, v))
        for p, q in S.abzug(a, b, offen): n = max(1, round((q - p) / 3)) if s in "vh" else 1; zug([G(p + (q - p) * i / n) for i in range(n + 1)], Y, y + HOEHE)
        for p, q in offen: zug([G(p), G(q)], y + 2.12, y + HOEHE); RAEUME[-1]["tueren"].append(G((p + q) / 2))
    return F


def moebel():
    """Möbel und Geräte; die Vorderseite zeigt nach +z, der Nullpunkt liegt am Boden."""
    def K(n, f, x0, x1, y0, y1, z0, z1, ohne="u"): S.kasten(S.mteil(n, f), x0, x1, y0, y1, z0, z1, ohne)
    K("WC-Kabine", "trenn", -.475, -.445, .12, 2.05, -.7, .7); K("WC-Kabine", "trenn", .33, .445, .12, 2.05, .67, .7); K("WC-Kabine", "trenn", -.445, -.36, .12, 2.05, .67, .7); K("WC-Kabine", "tuer", -.36, .33, .15, 2.0, .68, .70); K("WC-Kabine", "keramik", -.19, .19, 0, .42, -.45, .08); K("WC-Kabine", "keramik", -.2, .2, .42, .84, -.68, -.5); K("WC-Kabine", "schwarz", -.12, .12, .421, .43, -.36, 0)
    K("Urinal", "keramik", -.17, .17, .55, 1.15, -.05, .24, ""); K("Urinal", "trenn", .33, .37, .5, 1.45, -.05, .42, ""); K("Waschtisch", "keramik", -.38, .38, .74, .88, -.02, .46, ""); K("Waschtisch", "metall", -.03, .03, .88, 1.06, .02, .12); K("Waschtisch", "fenster_aus", -.34, .34, 1.15, 1.9, -.02, 0)
    K("Rolli-WC", "keramik", -.19, .19, 0, .48, -.6, .1); K("Rolli-WC", "keramik", -.2, .2, .48, .9, -.7, -.6)
    for x in (-.42, .38): K("Rolli-WC", "metall", x, x + .04, .80, .86, -.7, .1, "")
    K("Dusche", "fliese", -.475, -.42, 0, 2.05, -.5, .5); K("Dusche", "metall", -.02, .02, 1.0, 2.15, -.48, -.44); K("Dusche", "metall", -.12, .12, 2.12, 2.16, -.48, -.2, ""); K("Dusche", "becken", -.42, .42, .0, .03, -.5, .5)
    for n, f in (("Platz rot", "textil_rot"), ("Platz blau", "textil_blau")):      # offener Spind mit Sitz
        for x in (-.39, .36): K(n, "moebel", x, x + .03, 0, 2.05, -.3, .2)
        K(n, "moebel", -.36, .36, 1.75, 1.8, -.3, .2, ""); K(n, "moebel", -.36, .36, .02, 2.05, -.3, -.27); K(n, "polster", -.36, .36, .36, .47, -.27, .32, ""); K(n, f, -.22, .22, .95, 1.6, -.16, -.08, ""); K(n, f, -.34, .34, 1.38, 1.6, -.16, -.08, "")
    K("Spind", "metall", -.2, .2, .1, 1.9, -.25, .2, ""); K("Bank", "moebel", -.9, .9, .4, .46, -.18, .18, ""); [K("Bank", "metall", x, x + .05, 0, .4, -.15, .15) for x in (-.75, .7)]
    K("Liege", "polster", -.35, .35, .68, .82, -.98, .98, ""); [K("Liege", "metall", x, x + .06, 0, .68, z, z + .06) for x in (-.3, .24) for z in (-.85, .8)]; K("Liege", "keramik", -.3, .3, .82, .9, -.95, -.6)
    K("Eisbad", "metall", -1.1, 1.1, 0, .85, -.9, .9, "uo"); S.viereck(S.mteil("Eisbad", "becken"), (-1.05, .72, -.85), (1.05, .72, -.85), (1.05, .72, .85), (-1.05, .72, .85))
    K("Arbeitsplatz", "innenwand", -.7, .7, .70, .74, -.38, .38, ""); K("Arbeitsplatz", "metall", -.66, -.62, 0, .7, -.34, .34); K("Arbeitsplatz", "metall", .62, .66, 0, .7, -.34, .34); K("Arbeitsplatz", "schwarz", -.3, .3, .86, 1.22, -.2, -.16, ""); K("Arbeitsplatz", "schirmbild", -.28, .28, .88, 1.2, -.16, -.155); K("Arbeitsplatz", "schwarz", -.03, .03, .74, .88, -.2, -.17); K("Arbeitsplatz", "polster", -.23, .23, .42, .5, .45, .9, ""); K("Arbeitsplatz", "polster", -.22, .22, .5, 1.0, .88, .94)
    K("Stuhl", "polster", -.23, .23, .42, .48, -.22, .22, ""); K("Stuhl", "polster", -.23, .23, .48, .9, -.24, -.19); [K("Stuhl", "metall", x, x + .03, 0, .42, z, z + .03) for x in (-.2, .17) for z in (-.2, .17)]
    K("Besprechung", "moebel", -1.6, 1.6, .70, .76, -.6, .6, ""); K("Besprechung", "metall", -.9, .9, 0, .7, -.1, .1)
    for x in (-1.05, 0, 1.05):
        for q in (-1, 1): K("Besprechung", "polster", x - .23, x + .23, .42, .5, q * .75, q * 1.2, ""); K("Besprechung", "polster", x - .23, x + .23, .5, .95, q * 1.15, q * 1.2)
    K("Sofa", "polster", -.95, .95, .12, .42, -.4, .42, ""); K("Sofa", "polster", -.95, .95, .42, .82, -.42, -.22); [K("Sofa", "polster", x, x + .15, .42, .6, -.3, .42) for x in (-.95, .8)]
    K("Regal", "metall", -.6, -.57, 0, 2.1, -.25, .25); K("Regal", "metall", .57, .6, 0, 2.1, -.25, .25); [K("Regal", "metall", -.57, .57, y, y + .03, -.25, .25, "") for y in (.1, .75, 1.4, 2.05)]; [K("Regal", f, x, x + b, y, y + h, -.2, .18) for f, x, b, y, h in (("ware", -.5, .35, .13, .4), ("schirm", -.05, .5, .13, .3), ("ware_b", -.45, .5, .78, .42), ("moebel", .15, .35, .78, .3), ("schirm", -.5, .4, 1.43, .35), ("ware", .05, .4, 1.43, .45))]
    K("Waschmaschine", "keramik", -.4, .4, 0, 1.15, -.4, .4); K("Waschmaschine", "schwarz", -.22, .22, .4, .84, .4, .42); K("Waschmaschine", "schirmbild", -.3, .1, .98, 1.06, .4, .41)
    K("Herd", "metall", -.6, .6, 0, .9, -.45, .45); [K("Herd", "schwarz", x - .16, x + .16, .9, .92, z - .16, z + .16) for x in (-.3, .3) for z in (-.2, .2)]; K("Herd", "metall", -.17, .17, .92, 1.12, -.36, -.06); K("Haube", "metall", -.65, .65, 2.0, 2.35, -.55, .55, ""); K("Arbeitstisch", "metall", -.9, .9, .84, .9, -.35, .35, ""); K("Arbeitstisch", "metall", -.85, .85, .25, .3, -.3, .3, ""); [K("Arbeitstisch", "metall", x, x + .05, 0, .84, z, z + .05) for x in (-.88, .83) for z in (-.33, .28)]; K("Arbeitstisch", "ware", -.5, -.2, .9, 1.02, -.15, .15); K("Arbeitstisch", "laub_b", .1, .5, .9, .98, -.2, .2)
    K("Kühlschrank", "keramik", -.45, .45, 0, 2.0, -.4, .4, ""); K("Kühlschrank", "metall", .3, .34, .8, 1.4, .4, .44); K("Fass", "metall", -.25, .25, 0, .6, -.25, .25); K("Fass", "metall", -.2, .2, .62, 1.2, -.2, .2, "")
    K("Vitrine", "moebel", -.6, .6, 0, .8, -.35, .35); K("Vitrine", "gelaender", -.58, .58, .8, 2.0, -.33, .33); K("Vitrine", "gold", -.12, .12, .8, .9, -.12, .12); K("Vitrine", "gold", -.05, .05, .9, 1.15, -.05, .05); K("Vitrine", "gold", -.2, .2, 1.15, 1.5, -.18, .18); K("Vitrine", "licht", -.5, .5, 1.96, 1.99, -.05, .05, "")
    K("Trikot", "moebel", -.5, .5, .7, 2.1, -.04, 0, ""); K("Trikot", "textil_rot", -.2, .2, .95, 1.75, 0, .03, ""); K("Trikot", "textil_rot", -.36, .36, 1.45, 1.75, 0, .03, "")
    K("Bett", "moebel", -.9, .9, 0, .3, -1.05, 1.0); K("Bett", "keramik", -.88, .88, .3, .55, -1.0, 1.0); K("Bett", "textil_blau", -.89, .89, .56, .58, 0, 1.0); K("Bett", "keramik", -.75, -.1, .55, .68, -.95, -.55); K("Bett", "keramik", .1, .75, .55, .68, -.95, -.55); K("Bett", "moebel", -.95, .95, .3, 1.05, -1.1, -1.03)
    K("Interview", "bild", -1.0, 1.0, .1, 2.25, -.06, 0, ""); [K("Interview", "schirm", x, x + .3, y, y + .16, 0, .01) for x in (-.8, -.15, .5) for y in (.6, 1.1, 1.6)]; K("Interview", "led", -1.0, 1.0, 2.25, 2.3, -.06, .02, ""); K("Interview", "licht", -.85, -.55, 2.3, 2.5, .8, .95, ""); K("Interview", "licht", .55, .85, 2.3, 2.5, .8, .95, "")
    K("Kamera", "schwarz", -.14, .14, 1.35, 1.65, -.3, .25, ""); K("Kamera", "schwarz", -.07, .07, 1.43, 1.57, .25, .42, ""); K("Kamera", "metall", -.03, .03, .0, 1.35, -.03, .03); K("Kamera", "metall", -.35, .35, 0, .04, -.03, .03); K("Kamera", "metall", -.03, .03, 0, .04, -.35, .35)
    K("Podium", "moebel", -2.2, 2.2, 0, .3, -1.0, 1.0); K("Podium", "innenwand", -1.9, 1.9, 1.0, 1.05, .1, .7, ""); K("Podium", "textil_rot", -1.9, 1.9, .3, 1.0, .64, .7); [K("Podium", "polster", x - .24, x + .24, .72, 1.4, -.5, -.42) for x in (-1.2, 0, 1.2)]; [K("Podium", "polster", x - .24, x + .24, .72, .8, -.5, -.02, "") for x in (-1.2, 0, 1.2)]; [K("Podium", "schwarz", x - .02, x + .02, 1.05, 1.3, .3, .33) for x in (-1.2, 0, 1.2)]
    K("Bildschirm", "schwarz", -.75, .75, 1.35, 2.2, 0, .05, ""); K("Bildschirm", "schirmbild", -.71, .71, 1.39, 2.16, .05, .055, ""); K("Taktiktafel", "innenwand", -1.2, 1.2, .9, 2.1, 0, .05, ""); K("Taktiktafel", "b_rasen", -1.05, 1.05, 1.0, 2.0, .05, .055); K("Taktiktafel", "keramik", -.01, .01, 1.0, 2.0, .055, .06)
    K("Rad", "schwarz", -.12, .12, .25, .75, -.55, .5); K("Rad", "metall", -.2, .2, 0, .08, -.6, .6); K("Rad", "polster", -.12, .12, .95, 1.02, -.35, -.05, ""); K("Rad", "metall", -.03, .03, .7, .95, -.25, -.15); K("Rad", "metall", -.25, .25, 1.15, 1.2, .35, .42, ""); K("Rad", "metall", -.03, .03, .7, 1.15, .36, .42)
    K("Mäher", "ware", -.55, .55, .3, .75, -.9, .8); K("Mäher", "schwarz", -.65, .65, 0, .45, -.75, -.35); K("Mäher", "schwarz", -.6, .6, 0, .35, .3, .65); K("Mäher", "metall", -.85, .85, .1, .35, .85, 1.35); K("Mäher", "polster", -.25, .25, .75, 1.2, -.55, -.35); K("Schrank", "metall", -.5, .5, 0, 2.1, -.35, .35, ""); K("Schrank", "led", -.35, .35, 1.7, 1.74, .35, .36); K("Schrank", "schwarz", -.4, .4, .3, 1.5, .35, .36)
    K("Kessel", "metall", -.7, .7, .1, 2.0, -.7, .7, ""); K("Kessel", "ware", -.72, .72, .9, 1.0, -.72, .72, ""); K("Kessel", "metall", -.12, .12, 2.0, 2.65, -.12, .12); K("Container", "laub", -.7, .7, .1, 1.2, -.5, .5, ""); K("Container", "schwarz", -.72, .72, 1.2, 1.28, -.52, .52, "")
    K("Verkaufswagen", "ware", -1.0, 1.0, .15, 1.0, -.45, .45, ""); K("Verkaufswagen", "metall", -1.05, 1.05, 1.0, 1.05, -.5, .5, ""); [K("Verkaufswagen", "metall", x, x + .05, 1.05, 2.2, -.4, -.35) for x in (-.95, .9)]; K("Verkaufswagen", "schirm", -1.15, 1.15, 2.2, 2.3, -.65, .65, "")
    K("Hocker", "polster", -.18, .18, .72, .78, -.18, .18, ""); K("Hocker", "metall", -.03, .03, 0, .72, -.03, .03); K("Stehtisch", "moebel", -.35, .35, 1.05, 1.1, -.35, .35, ""); K("Stehtisch", "metall", -.03, .03, 0, 1.05, -.03, .03); K("Pflanze", "keramik", -.2, .2, 0, .4, -.2, .2); K("Pflanze", "pflanze", -.32, .32, .4, 1.3, -.32, .32); K("Pflanze", "pflanze", -.2, .2, 1.3, 1.7, -.2, .2)
    K("Pult", "innenwand", -.8, .8, .72, .78, -.45, .35, ""); K("Pult", "schwarz", -.78, .78, 0, .72, -.45, -.35); [K("Pult", "schwarz", x - .3, x + .3, .85, 1.2, -.35, -.31, "") for x in (-.38, .38)]; [K("Pult", "schirmbild", x - .28, x + .28, .87, 1.18, -.31, -.305) for x in (-.38, .38)]; K("Pult", "polster", -.24, .24, .45, .52, .5, .95, ""); K("Pult", "polster", -.24, .24, .52, 1.1, .92, .98)
    K("Bus", "ware", -1.27, 1.27, .35, 1.6, -6.1, 6.1, ""); K("Bus", "fenster_aus", -1.25, 1.25, 1.6, 2.9, -6.05, 6.05, ""); K("Bus", "ware", -1.27, 1.27, 2.9, 3.55, -6.1, 6.1, ""); [K("Bus", "schwarz", -1.29, 1.29, 0, 1.0, z - .5, z + .5) for z in (-3.6, 3.9)]; K("Bus", "keramik", -1.28, 1.28, 1.2, 1.3, -6.0, 6.0, "")
    K("Drehkreuz", "stahl", -.12, .12, 0, 1.05, -.65, .65); K("Drehkreuz", "led", -.1, .1, 1.05, 1.09, -.55, .55); K("Drehkreuz", "gelaender", .12, .7, .3, 1.0, -.02, .02)
    K("Heizrohr", "metall", -.5, .5, 2.35, 2.55, -.1, .1, "")
    # Treppen im Turm, je Bauteil zwei Läufe, Antritt bei z = -2.8; das hohe Erdgeschoss braucht zwei Bauteile übereinander
    for name, H, n in (("Turmtreppe", S.TURM_STOCK[1], 14), ("Turmtreppe unten", (S.TURM_STOCK[0] - S.STRASSE) / 2, 9)):
        h = H / 2; a = .272 * n / 2
        for i in range(n):
            y0, y1 = h * i / n, h * (i + 1) / n; z = -a + .272 * i; K(name, "treppe", -1.33, -.05, max(0, y0 - .15), y1, z, z + .28); z = a - .272 * i; K(name, "treppe", .05, 1.33, h + y0 - .15, h + y1, z - .28, z)
        K(name, "treppe", -1.33, 1.33, h - .2, h, a, a + 1.0)
        if n < 14: K(name, "treppe", -1.33, 1.33, H - .2, H, -a - 1.4, -a)


# ---------------------------------------------------------------- Bausteine
def wc(F, bereich, y, u0, u1, d0, d1, art, seite="v", rechts=False):
    """Toilettenanlage mit Vorraum und Waschtischen. art: D Damen, H Herren; seite: Türseite; rechts: Vorraum am Ende u1."""
    z = ZAEHLER.setdefault(bereich, dict(D=0, H=0, U=0, B=0)); a, b = (u1 - 2.2, u1) if rechts else (u0, u0 + 2.2); tm = (a + b) / 2; D = d1 - d0
    raum(F, "Damen" if art == "D" else "Herren", "wc", y, u0, u1, d0, d1, [(seite, tm, 1.1)]); c0, c1 = (u0 + .1, u1 - 2.25) if rechts else (u0 + 2.25, u1 - .1); w = c1 if rechts else c0; hinten, vorn = ("h", "v") if seite == "v" else ("v", "h"); dh, dv = (d1, d0) if seite == "v" else (d0, d1); s = 1 if seite == "v" else -1
    for p, q in ((d0 + .1, (d0 + d1) / 2 - .6), ((d0 + d1) / 2 + .6, d1 - .1)): block(F, "innenwand", w - .04, w + .04, p, q, y + .04, y + HOEHE); WAENDE.append((y, F(w, p), F(w, q)))
    n = int((c1 - c0 + 1e-6) / KABINE); reihe(F, "WC-Kabine", c0, c1, dh - s * .82, y, vorn, KABINE)
    if art == "D" and D >= 4.2: reihe(F, "WC-Kabine", c0, c1, dv + s * .82, y, hinten, KABINE); z["D"] += 2 * n
    elif art == "D": reihe(F, "Waschtisch", c0, c1, dv + s * .12, y, hinten, .95); z["D"] += n
    else: z["H"] += n; z["U"] += reihe(F, "Urinal", c0, c1, dv + s * .15, y, hinten, URINAL)
    reihe(F, "Waschtisch", a + .15, b - .15, dh - s * .12, y, vorn, .85); e = "l" if rechts else "r"; reihe(F, "Waschtisch", d0 + (1.4 if seite == "v" else .7), d1 - (.7 if seite == "v" else 1.4), (u1 - .12) if rechts else (u0 + .12), y, e, .85, "d")


def rolliwc(F, bereich, y, u0, u1, d0, d1, seite="v"):
    ZAEHLER.setdefault(bereich, dict(D=0, H=0, U=0, B=0))["B"] += 1; raum(F, "WC barrierefrei", "wc", y, u0, u1, d0, d1, [(seite, u0 + .75, 1.0)]); s = 1 if seite == "v" else -1; stell(F, "Rolli-WC", u1 - .95, (d1 - .85) if s > 0 else (d0 + .85), y, seite); stell(F, "Waschtisch", u1 - .12, (d0 + .75) if s > 0 else (d1 - .75), y, "l")


def aufzug(F, u0, u1, d0, d1, ebenen, seite):
    """Schacht über alle Ebenen; ebenen: (y, Seite der Tür)."""
    y0, y1 = ebenen[0][0], ebenen[-1][0] + 3.0; block(F, "metall", u0, u1, d0, d1, y0 + .04, y1)
    for y, s in ebenen:
        s = s or seite; m = (u0 + u1) / 2 if s in "vh" else (d0 + d1) / 2; q = {"v": d0 - .04, "h": d1 + .04, "l": u0 - .04, "r": u1 + .04}[s]; eintrag(F, "Aufzug", "weg", y, u0, u1, d0, d1); flaeche(F, "b_weg", u0, u1, d0, d1, y + 2.0)
        for f, h, w in (("schwarz", 2.2, .62), ("stahl", 2.1, .55)): v = .0 if f == "schwarz" else .02; v = -v if s in "vl" else v; block(F, f, *((m - w, m + w, q - .02 + v, q + .02 + v) if s in "vh" else (q - .02 + v, q + .02 + v, m - w, m + w)), y + .04, y + h)
        HINDERNISSE.append((y, [F(u, d) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]))


def theke(F, name, y, u0, u1, d0, d1, seite="h", schild=True):
    """Kiosk als Raum, nach vorn offen mit Tresen."""
    raum(F, name, "gastro", y, u0, u1, d0, d1, ohne=seite); s = 1 if seite == "h" else -1; dv, dh = (d1, d0) if s > 0 else (d0, d1); hin = "v" if s > 0 else "h"
    block(F, "moebel", u0 + .1, u1 - .9, dv - s * .55, dv - s * .05, y + .04, y + 1.02); block(F, "schirm", u0 + .1, u1 - .9, dv - s * .6, dv, y + 1.02, y + 1.08); block(F, "laden", u0 + .3, u1 - .3, dh + s * .11, dh + s * .14, y + 1.2, y + 2.3); reihe(F, "Arbeitstisch", u0 + .2, u1 - .2, dh + s * .5, y, seite, 1.9); reihe(F, "Fass", u1 - .8, u1 - .1, dh + s * 1.3, y, seite, .6); WAENDE.append((y, F(u0, dv - s * .3), F(u1 - .9, dv - s * .3)))
    for q in range(2): mensch(F, u0 + (u1 - u0) * (.3 + .35 * q), dv - s * 1.1, y, seite); mensch(F, u0 + (u1 - u0) * (.25 + .4 * q), dv + s * .9, y, hin)


def sanitaet(F, y, u0, u1, d0, d1, seite="h", name="Erste Hilfe"):
    raum(F, name, "medizin", y, u0, u1, d0, d1, [(seite, u0 + 1.1, 1.4)]); s = 1 if seite == "h" else -1; dh = d0 if s > 0 else d1
    reihe(F, "Liege", u0 + .5, u1 - .2, dh + s * 1.2, y, seite, 1.5); stell(F, "Schrank", u1 - .5, (d1 - .8) if s > 0 else (d0 + .8), y, "l"); stell(F, "Waschtisch", u1 - .12, (d0 + d1) / 2, y, "l"); mensch(F, (u0 + u1) / 2, (d0 + d1) / 2 + .3, y, "l")


def schild(F, text, u, d, y, r, b=2.4, h=.42):
    """Schild, das in Richtung r zeigt."""
    x, z = F(u, d); w = F.w(r); S.SCHILDER.append((text, x, y, z, b, h, w - math.pi))


# ---------------------------------------------------------------- Straßentribüne: Mannschaften und Medien
def kabine(F, name, art, platz, u0, u1, y):
    m = (u0 + u1) / 2; tr = 14.0; hin = "r" if u0 < 0 else "l"
    raum(F, name, art, y, u0, u1, tr, GANG[0], [("h", m + 2.6, 1.4), ("v", m + 4.0, 1.2)]); raum(F, "Duschen " + name.split()[-1], art, y, u0, u1, 9.4, tr, [("h", m + 4.0, 1.2)], belag="b_wc")
    n = reihe(F, platz, tr + .6, GANG[0] - .5, u0 + .42, y, "r", .8, "d") + reihe(F, platz, tr + .6, GANG[0] - .5, u1 - .42, y, "l", .8, "d") + reihe(F, platz, u0 + 1.2, u1 - 1.0, tr + .42, y, "h", .8, frei=[(m + 3.3, m + 4.7)])
    stell(F, "Taktiktafel", m - 2.6, GANG[0] - .12, y, "v"); stell(F, "Bildschirm", m - 5.0, GANG[0] - .12, y, "v"); stell(F, "Liege", m - 3.8, 17.6, y, "r"); stell(F, "Besprechung", m + 2.8, 17.4, y, "h"); stell(F, "Kühlschrank", m + 5.2, GANG[0] - .55, y, "v")
    reihe(F, "Dusche", u0 + .2, m + 2.4, 9.95, y, "h", .95); nd = int((m + 2.2 - u0) / .95); reihe(F, "WC-Kabine", m + 2.6, u1 - .2, 10.2, y, "h", .95); reihe(F, "Urinal", 10.9 + .3, 13.7, u1 - .15, y, "l", .7, "d"); reihe(F, "Waschtisch", m - 1.2, m + 3.0, 13.85, y, "v", .85); stell(F, "Eisbad", u0 + 1.4, 12.7, y, "h"); reihe(F, "Bank", u0 + 3.0, m - 1.4, 12.2, y, "h", 2.2)
    return n, nd


def strasse():
    F = tribuene("Straße"); y = S.STRASSE; g0, g1 = GANG; L = S.LX; q = S.teil(F.g, "innenwand")
    ZAHL["Plätze je Kabine"], ZAHL["Duschen je Kabine"] = kabine(F, "Kabine Heim", "team", "Platz rot", -22.5, -7.5, y); kabine(F, "Kabine Gäste", "gast", "Platz blau", 7.5, 22.5, y)
    # Interviewplätze links und rechts des Tunnels
    for v, name in ((-1, "Spieldelegierte"), (1, "Ball- und Einlaufkinder")):
        a, b = sorted((v * 3.3, v * 7.5)); f = 1.2; ia, ib = (a + f, b) if v > 0 else (a, b - f); raum(F, "Interviews (Indoor-Flash)", "medien", y, a, b, 13.4, g0, [("v", v * (3.3 + .65), 1.0)], ohne="h")
        for i in range(4): d = 14.35 + 1.85 * i; stell(F, "Interview", v * 7.25, d, y, "l" if v > 0 else "r"); stell(F, "Kamera", v * 5.1, d, y, "r" if v > 0 else "l"); block(F, "trenn", *sorted((v * 7.4, v * 6.2)), d + .9, d + .94, y + .04, y + 2.2); (i % 2) and mensch(F, v * 6.6, d, y, "l" if v > 0 else "r")
        raum(F, name, "team", y, a, b, 9.4, 13.4, [("h", v * (3.3 + .65), 1.0)])
        if v < 0: stell(F, "Arbeitsplatz", -6.5, 10.1, y, "h"); stell(F, "Arbeitsplatz", -4.6, 10.1, y, "h"); stell(F, "Schrank", -7.0, 12.6, y, "r")
        else: reihe(F, "Bank", 5.0, 7.3, 9.75, y, "h", 1.9); reihe(F, "Spind", 10.6, 13.1, 7.15, y, "l", .42, "d"); [mensch(F, 5.0 + .8 * i, 10.6, y, "h") for i in range(3)]
    # Heimseite
    raum(F, "Physiotherapie", "medizin", y, -30, -22.5, 14.6, g0, [("h", -24, 1.4), ("v", -24, 1.2)]); reihe(F, "Liege", -29.6, -25, 16.4, y, "h", 1.5); reihe(F, "Liege", -29.6, -25, 19.4, y, "v", 1.5); stell(F, "Schrank", -23, 17.4, y, "l"); mensch(F, -26.6, 17.9, y, "h")
    raum(F, "Sauna und Eisbecken", "medizin", y, -30, -22.5, 9.4, 14.6, [("h", -24, 1.2)], belag="b_wc"); stell(F, "Eisbad", -26, 10.7, y, "h"); stell(F, "Eisbad", -23.9, 10.7, y, "h"); raum(F, "Sauna", "medizin", y, -29.9, -27.4, 9.5, 12.2, [("h", -28.2, .8)], glas="r", belag="moebel"); reihe(F, "Bank", -29.8, -27.6, 9.9, y, "h", 1.9)
    raum(F, "Aufwärmraum", "rasen", y, -37.5, -30, 9.4, g0, [("h", -33.75, 1.6)], belag="b_rasen"); reihe(F, "Rad", 10.2, 16.0, -36.8, y, "r", 1.1, "d"); block(F, "keramik", -31.6, -31.55, 10.5, 14.5, y + .04, y + .06); block(F, "netz", -35, -32, 9.8, 9.82, y + .04, y + 1.6); reihe(F, "Bank", 14.0, 18.0, -30.4, y, "l", 2.0, "d")
    raum(F, "Flur", "weg", y, -39, -37.5, 14.6, g0, [("v", -38.25, 1.1)], ohne="h"); raum(F, "Trainer Heim", "team", y, -45, -39, 14.6, g0, [("h", -40, 1.1)]); reihe(F, "Arbeitsplatz", -44.6, -41.5, 15.2, y, "h", 1.5); stell(F, "Besprechung", -42.6, 18.8, y, "h"); stell(F, "Taktiktafel", -43.2, g0 - .12, y, "v"); reihe(F, "Dusche", -40.2, -39.2, 15.2, y, "h", .95)
    raum(F, "Zeugwart und Wäscherei", "team", y, -45, -37.5, 9.4, 14.6, [("h", -38.25, 1.1)]); reihe(F, "Waschmaschine", -44.8, -40.5, 9.95, y, "h", .9); reihe(F, "Regal", 10.4, 14.4, -37.85, y, "l", 1.25, "d", frei=[(13.6, 14.6)]); reihe(F, "Regal", -44.8, -39.5, 14.2, y, "v", 1.25); stell(F, "Arbeitstisch", -42.5, 12.2, y, "h")
    raum(F, "Platzwart und Geräte", "technik", y, -L + .3, -45, 9.4, g0, [("h", -48.6, 2.4)]); stell(F, "Mäher", -50.6, 12, y, "h"); stell(F, "Mäher", -48.6, 12, y, "h"); reihe(F, "Regal", 10, 19, -45.4, y, "l", 1.25, "d"); reihe(F, "Regal", 14.5, 20, -51.8, y, "r", 1.25, "d"); stell(F, "Arbeitstisch", -49.5, 15.6, y, "h")
    # Gästeseite
    raum(F, "Schiedsrichter", "team", y, 22.5, 28.5, 14.6, g0, [("h", 27.6, 1.1)]); reihe(F, "Platz blau", 17.4, 21.0, 22.92, y, "r", .8, "d"); stell(F, "Arbeitsplatz", 25.2, g0 - .6, y, "v"); stell(F, "Besprechung", 25.8, 18.6, y, "r"); block(F, "innenwand", 22.6, 27.0, 16.9, 17.0, y + .04, y + HOEHE); reihe(F, "Dusche", 22.7, 25.6, 15.2, y, "h", .95); reihe(F, "WC-Kabine", 25.7, 27.7, 15.45, y, "h", .95)
    raum(F, "Flur", "weg", y, 28.5, 30, 14.6, g0, [("v", 29.25, 1.1)], ohne="h"); raum(F, "Trainer Gäste", "gast", y, 22.5, 30, 9.4, 14.6, [("h", 29.25, 1.1)]); reihe(F, "Arbeitsplatz", 22.8, 27.5, 10.0, y, "h", 1.5); stell(F, "Besprechung", 25.2, 12.8, y, "h"); reihe(F, "Dusche", 28.2, 29.8, 10.0, y, "h", .95)
    raum(F, "Arzt und Notfall", "medizin", y, 30, 36, 14.6, g0, [("h", 33, 1.6)]); reihe(F, "Liege", 30.6, 35.4, 16.0, y, "h", 2.0); stell(F, "Schrank", 35.5, 18.4, y, "l"); stell(F, "Waschtisch", 35.85, 19.8, y, "l"); stell(F, "Arbeitsplatz", 31.0, 19.6, y, "r"); mensch(F, 33.2, 18.2, y, "v")
    raum(F, "Flur", "weg", y, 36, 37.5, 14.6, g0, [("v", 36.75, 1.1)], ohne="h"); raum(F, "Dopingkontrolle", "medizin", y, 30, 34.6, 9.4, 14.6, [("r", 13.4, 1.0)]); stell(F, "Arbeitsplatz", 31.2, 13.0, y, "r"); stell(F, "Kühlschrank", 30.6, 14.1, y, "v"); reihe(F, "Stuhl", 32.4, 34.2, 14.2, y, "v", .6); reihe(F, "WC-Kabine", 30.2, 32.2, 10.2, y, "h", .95); reihe(F, "Waschtisch", 32.6, 34.3, 9.55, y, "h", .85)
    raum(F, "Warteraum", "medizin", y, 34.6, 37.5, 9.4, 14.6, [("h", 36.75, 1.1), ("l", 13.4, 1.0)]); reihe(F, "Stuhl", 9.7, 12.7, 37.1, y, "l", .6, "d"); reihe(F, "Stuhl", 9.7, 12.2, 35.0, y, "r", .6, "d")
    # Medien
    raum(F, "Pressekonferenz", "medien", y, 37.5, 45, 9.4, g0, [("h", 38.6, 1.4), ("r", 17.0, 1.2), ("h", 43.9, 1.1)]); stell(F, "Podium", 41.25, 10.6, y, "h"); block(F, "bild", 39.2, 43.3, 9.52, 9.56, y + .4, y + 2.4); n = 0
    for i in range(10): n += reihe(F, "Stuhl", 38.0, 40.95, 12.9 + .72 * i, y, "v", .58) + reihe(F, "Stuhl", 42.1, 44.5, 12.9 + .72 * i, y, "v", .58)
    ZAHL["Pressekonferenz, Stühle"] = n; stell(F, "Kamera", 41.5, 20.6, y, "v"); stell(F, "Kamera", 42.4, 20.6, y, "v"); [stell(F, "Bildschirm", u, 9.6, y, "h") for u in (38.4, 44.1)]; mensch(F, 41.25, 10.0, y + .3, "h")
    raum(F, "Mixed Zone", "medien", y, 45, L - .1, 9.4, g0, [("l", 17.0, 1.2)], ohne="h"); block(F, "metall", 45.2, L - 1.4, g0 - .5, g0 - .45, y + 1.0, y + 1.06); block(F, "bande", 45.2, L - 1.4, g0 - .5, g0 - .46, y + .1, y + 1.0); WAENDE.append((y, F(45.2, g0 - .48), F(L - 1.4, g0 - .48))); reihe(F, "Stehtisch", 46, 51.6, 14.5, y, "h", 1.6); reihe(F, "Interview", 46.0, 51.5, 9.65, y, "h", 2.3); [stell(F, "Bildschirm", L - .22, d, y, "l") for d in (12.5, 15.5)]; ZAHL["Mixed Zone m²"] = round((L - 45.1) * (g0 - .5 - 9.4)); [mensch(F, 46.2 + 1.1 * i, g0 - 1.3 - .7 * (i % 2), y, "h") for i in range(5)]
    # Spielergang, vom Tunnel in beide Richtungen
    a, b = -L, 57.5; eintrag(F, "Spielergang", "weg", y, a, b, g0, g1); flaeche(F, "b_team", a, b, g0, g1, y + .035); flaeche(F, "innendecke", a, b, g0, g1, y + HOEHE); [block(F, "licht", u - .9, u + .9, 22.8, 22.92, y + HOEHE - .05, y + HOEHE - .01, "o") for u in range(-51, 57, 3)]
    for p, r in S.abzug(a, b, [(-49.6, -48.0), (-1.0, 1.0), (40.4, 42.0), (54.8, 57.3)]): block(F, "innenwand", p, r, g1, g1 + .1, y + .04, y + HOEHE); block(F, "textil_rot", p, r, g1 - .01, g1, y + 1.0, y + 1.35); WAENDE.append((y, F(p, g1), F(r, g1)))
    for u0, u1 in ((-49.6, -48.0), (-1.0, 1.0), (40.4, 42.0)): block(F, "tuer", u0, u1, g1, g1 + .06, y + .04, y + 2.12); block(F, "innenwand", u0, u1, g1, g1 + .1, y + 2.12, y + HOEHE)
    schild(F, "Kabine Heim", -12.4, g0 + .03, y + 2.38, "h"); schild(F, "Kabine Gäste", 17.6, g0 + .03, y + 2.38, "h"); schild(F, "Zum Spielfeld", 0, g0 + .06, y + 2.45, "h", 3.0)
    # Toiletten, Aufzüge und Verkaufswagen auf den Umläufen
    U2, U3 = S.UMLAUF[1:]; loch = S.treppenloch("Straße"); luecken = [(loch[i][1] + .05, loch[i + 1][0] - .05) for i in range(3)]
    for (p, r), art, k in zip(luecken, "HDH", (0, 1, 0)): wc(F, "Straße", U2, p, r, 24.45, 28.75, art, "h", k)
    for (p, r), art, k in zip(luecken, "DHD", (0, 0, 1)): wc(F, "Straße", U3, p, r, 24.45, 28.75, art, "h", k)
    for v in (-1, 1):
        for k in (0, 1): p, r = sorted((v * (L - .2 - 2.5 * k), v * (L - 2.6 - 2.5 * k))); aufzug(F, p, r, 26.2, 28.7, [(h, None) for h in S.UMLAUF], "h")
        sanitaet(F, U2, *sorted((v * (L - .7), v * (loch[-1][1] + .1))), 21.6, 26.1, "v")
    for u in (-24, 0, 24): stell(F, "Verkaufswagen", u, 31.6, U3, "v"); mensch(F, u, 32.4, U3, "v")


def kioskzeile(s, bereich, zahl):
    """Barrierefreie Toiletten neben den Buden auf Umlauf 2, auf einer Ebene mit den Rollstuhlplätzen."""
    F = tribuene(s); g = S.gaenge(s); y = S.UMLAEUFE[s][1]; platz = []
    for a, b in zip(g, g[1:]): m = (a + b) / 2 + .6; platz.append((m + 3.25, m + 5.65)); 
    for a, b in zip(g, g[1:]): m = (a + b) / 2 + .6; platz.append((m - 5.65, m - 3.25))
    for a, b in platz:
        ber = bereich(a) if callable(bereich) else bereich
        if zahl.get(ber, 0) <= 0: continue
        zahl[ber] -= 1; rolliwc(F, ber, y, a, b, KIOSK[0] - .2, KIOSK[1] + .1, "h")


# ---------------------------------------------------------------- Westkurve
def west():
    F = tribuene("West"); y = S.STRASSE; A, B = S.TRIB["West"]; d0, d1 = 11.7, 16.85; k = A + .2
    plan = [("S", 5.0), ("D", 14.75), ("G", 2.2), ("H", 15.7), ("K", 4.6), ("H", 15.7), ("G", 2.2), ("D", 14.75)]
    for art, b in plan:
        if art == "S": sanitaet(F, y, k, k + b, d0, d1)
        elif art == "G": eintrag(F, "Flur", "weg", y, k, k + b, d0, d1); flaeche(F, "b_weg", k, k + b, d0, d1, y + .04)
        elif art == "K": theke(F, "Bierstand", y, k, k + b, d0, d1)
        else: wc(F, "Westkurve", y, k, k + b, d0, d1, art, "h")
        k += b
    eintrag(F, "Technikgang", "weg", y, A + .2, B - .2, 9.3, d0); flaeche(F, "b_weg", A + .2, B - .2, 9.3, d0, y + .035); k = A + .2
    def reg(a, b, n="Regal"): reihe(F, n, a + .2, b - .2, 6.0, y, "h", 1.25)
    zimmer = [("Fanraum", "fan", 13), ("Lager für Fahnen und Choreos", "fan", 13), ("Fanprojekt", "fan", 8), ("Werkstatt", "technik", 7), ("Server und Funk", "technik", 6), ("Trafo", "technik", 6), ("Notstrom", "technik", 6), ("Heizung und Lüftung", "technik", 10), ("Löschwasser", "technik", 6.1)]
    for name, art, b in zimmer:
        a, e = k, k + b; raum(F, name, art, y, a, e, 5.6, 8.95, [("h", a + (3.4 if "Fahnen" in name else 1.8), 1.4 if art == "technik" else 1.1)]); k = e
        if name == "Fanraum": reihe(F, "Sofa", a + .5, e - 3, 6.2, y, "h", 2.2); reihe(F, "Stehtisch", a + 3, e - .5, 8.0, y, "h", 1.6); reihe(F, "Trikot", a + .5, e - .5, 5.72, y, "h", 1.4)
        elif "Fahnen" in name: reg(a, e); block(F, "textil_rot", a + 3.5, e - .6, 7.6, 8.3, y + .04, y + .5); block(F, "schirm", a + 4.5, e - 1.6, 7.7, 8.2, y + .5, y + .8)
        elif name == "Fanprojekt": stell(F, "Besprechung", a + 5.2, 7.5, y, "h"); reihe(F, "Arbeitsplatz", a + .3, a + 3.4, 6.2, y, "h", 1.5)
        elif name == "Werkstatt": reihe(F, "Arbeitstisch", a + .2, e - .2, 6.05, y, "h", 1.9); reihe(F, "Regal", a + 3.2, e - .2, 8.6, y, "v", 1.25)
        elif name in ("Heizung und Lüftung", "Löschwasser"): reihe(F, "Kessel", a + .4, e - .4, 6.6, y, "h", 1.9)
        else: reihe(F, "Schrank", a + .3, e - .3, 6.1, y, "h", 1.1); name == "Notstrom" and stell(F, "Kessel", a + 4.4, 7.6, y, "h")
    U = S.UMLAEUFE["West"]; loch = S.treppenloch("West"); l = [(loch[i][1] + .05, loch[i + 1][0] - .05) for i in range(3)]
    for yy, arten in ((U[1], "DHD"), (U[2], "HDH")):
        for (p, r), art in zip(l, arten): wc(F, "Westkurve", yy, p, r, 24.45, 28.75, art, "v")
    for p, r in ((A + .2, loch[0][0] - .1), (loch[-1][1] + .1, B - .2)): aufzug(F, p, r, 24.7, 27.2, [(h, None) for h in U], "v")
    # Zäune zwischen den Stehblöcken, je Block eine Treppe, und zur runden Ecke
    T = lambda f: S.teil("Westkurve Zäune", f); g = S.gaenge("West")
    for u in [(a + b) / 2 for a, b in zip(g, g[1:])] + [B + .11]:
        for i, h in enumerate(S.HW):
            d = i * S.WESTKURVE[3]; (a, b), (c, e) = F(u, d), F(u, d + S.WESTKURVE[3]); S.viereck(T("gelaender"), (a, h, b), (c, h, e), (c, h + 2.2, e), (a, h + 2.2, b)); S.stab(T("stahl"), (a, h + 2.2, b), (c, h + 2.2, e), .06)
            if i % 4 == 0: S.stab(T("stahl"), (a, h, b), (a, h + 2.2, b), .06)
    ZAHL["Stehblöcke West"] = len(g); schild(F, "Fanraum", A + 7.5, 8.98, y + 2.4, "h")


# ---------------------------------------------------------------- Osttribüne mit Gästebereich
def ost():
    F = tribuene("Ost"); y = S.STRASSE; A, B = S.TRIB["Ost"]; d1 = 16.85; t = S.GAST_FLUR; k = A + .2
    raum(F, "Polizeiwache", "sicher", y, k, k + 7, 9.4, d1, [("h", k + 1.2, 1.2), ("r", 13.6, 1.0)]); reihe(F, "Arbeitsplatz", k + .3, k + 5, 10.1, y, "h", 1.55); block(F, "moebel", k + 2.2, k + 6.5, 14.6, 15.1, y + .04, y + 1.05); reihe(F, "Stuhl", k + 2.6, k + 6.4, 16.4, y, "v", .6); mensch(F, k + 4, 13.8, y, "h"); k += 7
    raum(F, "Verwahrraum 1", "sicher", y, k + 1.3, k + 4.4, 9.4, 13.1, [("l", 12.2, .9)]); raum(F, "Verwahrraum 2", "sicher", y, k + 1.3, k + 4.4, 13.1, d1, [("l", 14.2, .9)]); eintrag(F, "Flur", "weg", y, k, k + 1.3, 9.4, d1); flaeche(F, "b_weg", k, k + 1.3, 9.4, d1, y + .04); block(F, "innenwand", k, k + 1.3, d1 - .1, d1, y + .04, y + HOEHE); WAENDE.append((y, F(k, d1), F(k + 1.3, d1)))
    for a, b in ((9.6, 12.9), (13.3, 16.6)): reihe(F, "Bank", a, b, k + 4.05, y, "l", 1.6, "d"); reihe(F, "Bank", k + 1.5, k + 3.7, a + .15, y, "h", 1.9)
    k += 4.4; raum(F, "Ordnungsdienst und Brandmeldezentrale", "sicher", y, k, k + 4.7, 9.4, d1, [("h", k + 1.0, 1.1)]); reihe(F, "Schrank", k + .2, k + 4.5, 9.9, y, "h", 1.05); stell(F, "Besprechung", k + 2.4, 12.8, y, "r"); reihe(F, "Spind", 14.4, 16.5, k + 4.35, y, "l", .42, "d"); k += 4.7
    sanitaet(F, y, k, k + 4.5, 12.2, d1); k += 4.5; wc(F, "Ost", y, k, k + 9.15, 12.2, d1, "D", "h"); k += 9.15; wc(F, "Ost", y, k, t - .1, 12.2, d1, "H", "h", True)
    k = t + .1; wc(F, "Gäste", y, k, k + 13.7, 12.2, d1, "H", "h"); k += 13.7; theke(F, "Kiosk Gäste", y, k, k + 4.5, 12.2, d1); k += 4.5; wc(F, "Gäste", y, k, k + 12.0, 12.2, d1, "D", "h"); k += 12.0; sanitaet(F, y, k, B - .2, 12.2, d1, name="Erste Hilfe Gäste")
    U = S.UMLAEUFE["Ost"]; loch = S.treppenloch("Ost"); l = [(loch[0][1] + .05, loch[1][0] - .05), (loch[1][1] + .05, t - .1), (loch[2][1] + .05, loch[3][0] - .05)]
    for yy, arten in ((U[1], "DHD"), (U[2], "HDH")):
        for (p, r), art, ber in zip(l, arten, ("Ost", "Ost", "Gäste")): wc(F, ber, yy, p, r, 24.45, 28.75, art, "v", ber == "Ost" and p > -10)
    for p, r in ((A + .2, loch[0][0] - .1), (loch[-1][1] + .1, B - .2)): aufzug(F, p, r, 24.7, 27.2, [(h, None) for h in U], "v")
    # Eigener Einlass für Gäste in der Gasse: Vordach, Drehkreuze, Kontrolle und Kasse
    a, b, c = 11.5, 33.5, S.HINTEN; G = tribuene("Ost"); G.g = "Gästeeinlass"; T = lambda f: S.teil(G.g, f); block(G, "glas", a, b, c + .5, c + 5.0, y + 3.3, y + 3.38, ""); block(G, "led", a, b, c + 4.98, c + 5.04, y + 3.26, y + 3.42, "")
    for u in [a + (b - a) * i / 4 for i in range(5)]: block(G, "stahl", u - .07, u + .07, c + 4.7, c + 4.84, y, y + 3.3)
    n = 8
    for i in range(n): u = 13.0 + i * 1.0; stell(G, "Drehkreuz", u, c + 3.6, y, "h")
    for u0, u1 in ((a, 12.8), (21.2, 24.0), (28.4, b)): block(G, "gelaender", u0, u1, c + 3.58, c + 3.62, y, y + 2.2); block(G, "stahl", u0, u1, c + 3.56, c + 3.64, y + 2.2, y + 2.26); WAENDE.append((y, G(u0, c + 3.6), G(u1, c + 3.6)))
    for u in (a, b): block(G, "gelaender", u - .02, u + .02, c + .1, c + 3.6, y, y + 2.2); block(G, "stahl", u - .04, u + .04, c + .1, c + 3.6, y + 2.2, y + 2.26); WAENDE.append((y, G(u, c + .1), G(u, c + 3.6)))
    block(G, "kiosk", 24.0, 28.4, c + 2.6, c + 4.6, y, y + 2.6, ""); block(G, "laden", 24.4, 28.0, c + 4.6, c + 4.64, y + 1.1, y + 2.1); reihe(G, "Arbeitstisch", 13.2, 21.0, c + 1.6, y, "h", 2.4); schild(G, "Einlass Gäste", 17, c + 5.08, y + 3.75, "h", 6, .8); schild(G, "Kasse", 26.2, c + 4.7, y + 2.35, "h", 1.6, .36)
    ZAHL["Drehkreuze Gäste"] = n; HINDERNISSE.append((y, [G(u, d) for u, d in ((24, c + 2.6), (28.4, c + 2.6), (28.4, c + 4.6), (24, c + 4.6))]))
    for i in range(7): mensch(G, 13.4 + 1.1 * i, c + 5.6 + (i % 3) * .7, y, "v")
    for i in range(3): mensch(G, 14 + 2.5 * i, c + 2.4, y, "h")


# ---------------------------------------------------------------- Eckrang: Arbeitsräume der Medien, Toiletten
def ecke():
    y = S.STRASSE; g0, g1 = GANG; c = 360 / 56             # halber Abstand der Stützen in Grad
    F = sektor("Akkreditierung", "medien", .6, c, 9.4, g0, y, [("h", 3.4, 1.4)]); reihe(F, "Arbeitsplatz", -.8, .8, 16.5, y, "h", 1.5); stell(F, "Regal", 0, 12.0, y, "h"); mensch(F, 0, 17.6, y, "h")
    F = sektor("Medienarbeitsraum", "medien", c, 3 * c, 9.4, g0, y, [("h", 2 * c, 1.4)]); n = 0
    for d in (11.2, 13.0, 14.8, 16.6, 18.4): b = (8 + d) * math.tan(math.radians(c)) - .45; n += reihe(F, "Arbeitsplatz", -b, b, d, y, "h", 1.42)
    ZAHL["Medienarbeitsraum, Plätze"] = n; [stell(F, "Bildschirm", u, 9.6, y, "h") for u in (-.9, .9)]
    F = sektor("Fotografen", "medien", 3 * c, 5 * c, 9.4, g0, y, [("h", 4 * c, 1.4)]); n = 0
    for d in (11.2, 13.0, 14.8, 16.6, 18.4): b = (8 + d) * math.tan(math.radians(c)) - .45; n += reihe(F, "Arbeitsplatz", -b, b, d, y, "h", 1.42)
    ZAHL["Fotografen, Plätze"] = n; [stell(F, "Bildschirm", u, 9.6, y, "h") for u in (-.9, .9)]; reihe(F, "Spind", 1.4, 3.0, 20.9, y, "v", .42)
    F = sektor("TV-Studio", "medien", 5 * c, 7 * c, 9.4, 16.6, y, [("h", 6 * c, 1.4)]); block(F, "bild", -1.7, 1.7, 9.7, 9.76, y + .04, y + 2.5); block(F, "led", -1.7, 1.7, 9.76, 9.8, y + 2.3, y + 2.36); block(F, "innenwand", -1.1, 1.1, 11.4, 12.0, y + .04, y + .95); [stell(F, "Hocker", u, 10.9, y, "h") for u in (-.7, 0, .7)]; [stell(F, "Kamera", u, 14.6, y, "v") for u in (-1.5, 0, 1.5)]; mensch(F, -.4, 10.9, y, "h"); mensch(F, .5, 10.9, y, "h")
    F = sektor("Regie und Kameratechnik", "medien", 5 * c, 7 * c, 16.6, g0, y, [("h", 6 * c + 3, 1.4), ("v", 6 * c, 1.4)]); reihe(F, "Schrank", 17.4, 20.6, 2.35, y, "l", 1.05, "d"); reihe(F, "Pult", -2.6, -.9, 19.0, y, "h", 1.7)
    # Gang der Medien, Fortsetzung des Spielergangs
    K = lambda w, d: S.eckpunkt(math.radians(w), d); T = lambda f: S.teil("Räume Eckrang", f); W = [7 * c * i / 15 for i in range(16)]; RAEUME.append(dict(name="Gang der Medien", art="weg", y=y, form=[K(w, g0) for w in W] + [K(w, g1) for w in W[::-1]], m2=math.radians(7 * c) * (g1 - g0) * (8 + 22.9), mitte=K(3.5 * c, 22.9), gruppe="Räume Eckrang", tueren=[]))
    for i, (u, v) in enumerate(zip(W, W[1:])):
        for f, h in (("b_weg", y + .035), ("innendecke", y + HOEHE)): S.viereck(T(f), *[(x, h, z) for x, z in (K(u, g0), K(v, g0), K(v, g1), K(u, g1))])
        p, q = K(u, g1), K(v, g1); zu = i != 7; S.viereck(T("innenwand"), *[(x, h, z) for (x, z), h in ((p, y + (.04 if zu else 2.12)), (q, y + (.04 if zu else 2.12)), (q, y + HOEHE), (p, y + HOEHE))]); zu and WAENDE.append((y, p, q))
    p, q = K(7 * c, g0), K(7 * c, g1); S.viereck(T("innenwand"), (p[0], y, p[1]), (q[0], y, q[1]), (q[0], y + HOEHE, q[1]), (p[0], y + HOEHE, p[1])); WAENDE.append((y, p, q))
    x, z = K((W[7] + W[8]) / 2, g1 + .06); S.SCHILDER.append(("Medien", x, y + 2.4, z, 2.0, .42, -math.radians((W[7] + W[8]) / 2) - math.pi))
    # Öffentlich: Toiletten zwischen den Stützen, auf allen drei Ebenen
    for i, art in ((8, "D"), (10, "H"), (12, "E")):
        F = eck(i * c)
        if art == "E": sanitaet(F, y, -2.75, .1, 17.7, 22.0, "h"); rolliwc(F, "Eckrang", y, .2, 2.75, 18.6, 21.4, "h")
        else: wc(F, "Eckrang", y, -2.8, 2.8, 17.7, 22.0, art, "h")
    for yy, plan in ((S.UMLAEUFE["West"][1], ((4, "D"), (8, "H"))), (S.UMLAEUFE["West"][2], ((4, "H"), (8, "D")))):
        for i, art in plan: wc(eck(i * c), "Eckrang", yy, -3.55, 3.55, 24.4, 28.7, art, "v")
        theke(eck(6 * c), "Kiosk", yy, -3.0, 3.0, 24.6, 28.2, "v")


# ---------------------------------------------------------------- Wassertribüne: Küche, Lager, Personal; VIP
def wasser():
    F = tribuene("Wasser"); y = S.STRASSE; A, B = S.TRIB["Wasser"]; d0, d1 = 9.4, 14.4; k = A + .2; loch = S.treppenloch("Wasser")
    plan = [("Müll und Wertstoffe", "technik", 8), ("Getränkelager", "gastro", 10), ("Kühlhaus", "gastro", 6), ("Zentralküche", "gastro", 22), ("Spülküche", "gastro", 7), ("D", "", 8.25), ("Erste Hilfe", "medizin", 6), ("H", "", 10.3), ("Umkleide Personal", "buero", 10), ("Treffpunkt Ordner", "sicher", 12), ("Lager Fanshop", "technik", 10), ("Haustechnik Wasser", "technik", 12.05)]
    for name, art, b in plan:
        a, e = k, k + b; k = e
        if len(name) == 1: wc(F, "Wasser", y, a, e, d0, d1, name, "h", name == "D"); continue
        if name == "Erste Hilfe": sanitaet(F, y, a, e, d0, d1); continue
        raum(F, name, art, y, a, e, d0, d1, [("h", (a + e) / 2, 2.0 if art in ("technik", "gastro") else 1.2)] + ([("r", 12.0, 1.4)] if name in ("Getränkelager", "Kühlhaus", "Zentralküche") else [("l", 12.0, 1.4)] if name == "Spülküche" else []))
        if name[0] == "M": reihe(F, "Container", a + .3, e - .3, 10.1, y, "h", 1.5); reihe(F, "Container", 11.2, 14.0, a + .8, y, "r", 1.5, "d")
        elif name == "Getränkelager": reihe(F, "Fass", a + .3, e - .3, 9.9, y, "h", .56); reihe(F, "Fass", a + .3, e - .3, 10.5, y, "h", .56); reihe(F, "Regal", a + .3, a + 3.7, 14.1, y, "v", 1.25)
        elif name == "Kühlhaus": reihe(F, "Kühlschrank", a + .2, e - .2, 9.95, y, "h", .95); reihe(F, "Regal", 10.6, 13.9, a + .4, y, "r", 1.25, "d")
        elif name == "Zentralküche":
            for d in (10.9, 12.5): reihe(F, "Herd" if d < 12 else "Arbeitstisch", a + 2, e - 2, d, y, "h", 1.35 if d < 12 else 1.95)
            reihe(F, "Haube", a + 2, e - 2, 10.9, y, "h", 1.35); reihe(F, "Arbeitstisch", a + .5, e - .5, 9.85, y, "h", 1.95); reihe(F, "Kühlschrank", a + .5, a + 6, 13.95, y, "v", .95); [mensch(F, a + 3 + 3 * i, 11.7, y, "v" if i % 2 else "h") for i in range(6)]
        elif name == "Spülküche": reihe(F, "Arbeitstisch", a + .2, e - .2, 9.85, y, "h", 1.95); reihe(F, "Waschmaschine", a + 1.8, e - .3, 11.8, y, "h", .95)
        elif name[:3] == "Umk": reihe(F, "Spind", a + .2, e - .2, 9.75, y, "h", .42); reihe(F, "Bank", a + .5, e - .5, 11.4, y, "h", 2.2); reihe(F, "Dusche", a + .2, a + 3.2, 13.8, y, "v", .95)
        elif name[0] == "T": reihe(F, "Stuhl", a + .5, e - .5, 11.0, y, "v", .6); reihe(F, "Stuhl", a + .5, e - .5, 12.0, y, "v", .6); stell(F, "Bildschirm", (a + e) / 2, 9.55, y, "h"); reihe(F, "Regal", 10, 14, e - .4, y, "l", 1.25, "d")
        elif name[0] == "L": reihe(F, "Regal", a + .2, e - .2, 9.8, y, "h", 1.25); reihe(F, "Regal", a + .8, e - .8, 11.8, y, "h", 1.25)
        else: reihe(F, "Kessel", a + .5, e - .5, 10.4, y, "h", 2.0); reihe(F, "Schrank", a + .3, a + 4.6, 13.95, y, "v", 1.05)
    eintrag(F, "Versorgungsgang", "weg", y, A + .2, B - .2, d1, 18.55); flaeche(F, "b_weg", A + .2, B - .2, d1, 18.55, y + .035)
    for i in range(20): u = A + 3 + (B - A - 6) * i / 19; block(F, "licht", u - .8, u + .8, 15.4, 15.5, y + 3.0, y + 3.04, "")
    U = S.UMLAEUFE["Wasser"]; l = [(loch[i][1] + .05, loch[i + 1][0] - .05) for i in range(3)]; e0, e1 = 31.05, 35.35
    wc(F, "Wasser", U[1], *l[0], e0, e1, "D", "v"); wc(F, "Wasser", U[1], *l[2], e0, e1, "H", "v", True); wc(F, "Wasser", U[3], *l[0], e0, e1, "H", "v"); wc(F, "Wasser", U[3], *l[2], e0, e1, "D", "v", True); theke(F, "Kiosk", U[3], l[1][0], l[1][1], e0 + .3, e1, "v")
    # Aufzüge an den Enden; auf Straßenhöhe führt ein Flur neben dem Shop dorthin
    for v in (-1, 1):
        a, b = sorted((v * (B - .15), v * (B - 2.6))); aufzug(F, a, b, 28.7, 31.2, [(U[0], "v")] + [(h, "r" if v < 0 else "l") for h in U[1:]], "v"); m = v * (B - 1.4); eintrag(F, "Flur zum Aufzug", "weg", y, a, b, 18.6, 28.7); flaeche(F, "b_weg", a, b, 18.6, 28.7, y + .05); w = v * (B - 2.65); block(F, "innenwand", w - .05, w + .05, 18.6, 31.2, y + .04, y + 3.0); block(F, "innenwand", *sorted((w, v * (B - .1))), 31.2, 31.3, y + .04, y + 3.0); flaeche(F, "innendecke", *sorted((w, v * (B - .1))), 18.6, 28.7, y + 3.0); WAENDE.append((y, F(w, 18.6), F(w, 31.2)))
    # VIP: Garderobe, Toiletten, Küche; Glaswand zwischen Foyer und den Treppen vom Oberrang
    y3 = U[2]; a, b = l[0]; wc(F, "VIP", y3, a, a + 6.0, e0, e1, "D", "v"); wc(F, "VIP", y3, a + 6.0, a + 12.0, e0, e1, "H", "v"); raum(F, "Garderobe", "vip", y3, a + 12.0, b, e0, e1, ohne="v"); block(F, "moebel", a + 12.2, b - 1.1, e0 + .1, e0 + .6, y3 + .04, y3 + 1.0); [block(F, "textil_blau" if i % 3 else "textil_rot", a + 12.5 + i * .3, a + 12.65 + i * .3, e1 - 1.4, e1 - .9, y3 + .7, y3 + 1.6, "") for i in range(13)]; WAENDE.append((y3, F(a + 12.2, e0 + .3), F(b - 1.1, e0 + .3)))
    a, b = l[2]; raum(F, "VIP-Küche", "gastro", y3, a, a + 9, e0, e1, [("v", a + 1.4, 1.2)]); reihe(F, "Herd", a + 2.5, a + 8.7, e1 - .7, y3, "v", 1.3); reihe(F, "Haube", a + 2.5, a + 8.7, e1 - .7, y3, "v", 1.3); reihe(F, "Arbeitstisch", a + 2.6, a + 8.6, e0 + 2.0, y3, "h", 1.95); reihe(F, "Kühlschrank", e0 + .6, e1 - .3, a + .5, y3, "r", .95, "d", frei=[(e0, e0 + .8)]); raum(F, "Logenservice", "vip", y3, a + 9, b, e0, e1, [("v", a + 10.4, 1.1)], glas="v"); reihe(F, "Arbeitsplatz", a + 9.4, b - .4, e1 - 1.4, y3, "h", 1.5); stell(F, "Sofa", b - 1.6, e0 + 1.4, y3, "l")
    for a, b in loch:
        block(F, "gelaender", a, b, 31.02, 31.06, y3, y3 + 2.6); block(F, "metall", a, b, 31.0, 31.08, y3 + 2.6, y3 + 2.68); WAENDE.append((y3, F(a, 31.04), F(b, 31.04)))
        for u in (a, b): block(F, "gelaender", u - .02, u + .02, 31.04, 36.3, y3, y3 + 2.6); block(F, "metall", u - .04, u + .04, 31.04, 36.3, y3 + 2.6, y3 + 2.68); WAENDE.append((y3, F(u, 31.04), F(u, 36.3)))
    for i in range(9): u = -52 + 13 * i; stell(F, "Stehtisch", u, 28.4, y3, "v"); mensch(F, u + .6, 28.4, y3, "l")
    for u in (-14, 14): stell(F, "Sofa", u, 27.6, y3, "v"); stell(F, "Sofa", u, 29.8, y3, "v"); stell(F, "Pflanze", u + 1.6, 28.6, y3)


# ---------------------------------------------------------------- Türme
TURMPLAN = {-1: ("Vereinsmuseum", "Ruhmeshalle", "Geschäftsstelle", "Geschäftsstelle", "Einsatzzentrale", "Sitzungssaal"), 1: ("Kinderwelt", "Glasstudio und Lounge", "Hotel", "Hotel", "Restaurant im Turm", "Skybar")}


def turmraeume(sx):
    F = turm(sx); plan = TURMPLAN[sx]; zuf = random.Random(41 + sx); n0, n1 = S.TURM[1], S.TURM[2]
    def innen(farbe, y): S.vieleck(S.teil(F.g, farbe), [F(w, n) for w, n in S.turm_form(-.35)], y + .07)
    def ganz(name, art, y): S_ = S.TURM[0] * (n1 - n0) - 6.4 * 8 - 12; RAEUME.append(dict(name=name, art=art, y=y, form=[F(w, n) for w, n in S.turm_form(-.35)], m2=S_, mitte=F(0, 16 if art not in ("buero", "hotel") else 31.4), gruppe=F.g, tueren=[]))
    # Kern: drei Aufzüge und zwei Treppenhäuser
    for y in [S.STRASSE] + S.TURM_BODEN:
        block(F, "innenwand", -3.2, 3.2, 22.15, 22.25, y + .08, y + 4.5); block(F, "innenwand", -.05, .05, 22.2, 28, y + .08, y + 4.5)
        for w in (-1.07, 1.07): block(F, "innenwand", w - .05, w + .05, 20, 22.2, y + .08, y + 4.5)
        for w in (-2.13, 0, 2.13): block(F, "stahl", w - .55, w + .55, 19.93, 19.98, y + .06, y + 2.15); block(F, "schwarz", w - .62, w + .62, 19.96, 19.99, y + .06, y + 2.25); eintrag(F, "Aufzug", "weg", y, w - 1.05, w + 1.05, 20.0, 22.2)
        for w in (-1.6, 1.6): block(F, "tuer", w - .55, w + .55, 28.02, 28.06, y + .06, y + 2.15); eintrag(F, "Treppenhaus", "weg", y, w - 1.55, w + 1.55, 22.2, 28); S.STRASSE < y < S.TURM_BODEN[-1] and stell(F, "Turmtreppe", w, 25.1, y + .06, "v"); y == S.STRASSE and [stell(F, "Turmtreppe unten", w, 25.1, y + .06 + i * (S.TURM_STOCK[0] - y) / 2, "v") for i in (0, 1)]
    y = S.STRASSE; ganz("Empfang Museum und Verwaltung" if sx < 0 else "Empfang VIP und Hotel", "weg", y); block(F, "moebel", -2.5, 2.5, 30.4, 31.0, y + .04, y + 1.05); block(F, "schirm", -2.6, 2.6, 30.3, 31.1, y + 1.05, y + 1.1); [mensch(F, w, 29.7, y, "h") for w in (-1.2, 1.2)]; stell(F, "Sofa", -6.2, 30, y, "r"); stell(F, "Pflanze", -6.4, 27.5, y); stell(F, "Sofa", 5.6, 26.5, y, "l")
    schild(F, "Empfang", 0, 28.1, y + 2.75, "h", 2.4, .45)
    for j, (name, h) in enumerate(zip(plan, S.TURM_BODEN)):
        y = h + .06; art = {"Vereinsmuseum": "museum", "Ruhmeshalle": "museum", "Geschäftsstelle": "buero", "Einsatzzentrale": "sicher", "Sitzungssaal": "buero", "Kinderwelt": "fan", "Glasstudio und Lounge": "vip", "Hotel": "hotel", "Restaurant im Turm": "gastro", "Skybar": "gastro"}[name]; innen("b_" + art, h); ganz(name, art, h)
        # je Geschoss Toiletten an der Seite zur Wassertribüne
        if name != "Hotel":
            for d, a in ((20.2, "Damen"), (24.2, "Herren")):
                raum(F, a, "wc", h + .04, -7.6, -5.0, d, d + 3.9, [("r", d + .8, .9)]); ber = ZAEHLER.setdefault("Türme", dict(D=0, H=0, U=0, B=0)); reihe(F, "WC-Kabine", d + 1.45, d + 3.8, -6.8, y, "r", KABINE, "d"); reihe(F, "Waschtisch", -7.4, -6.2, d + .15, y, "h", .85); ber["D" if a == "Damen" else "H"] += 2
        if name == "Vereinsmuseum":
            for w in (-6, -3, 0, 3, 6): stell(F, "Vitrine", w, 13.6, y, "h")
            for w in (-4.5, -1.5, 1.5, 4.5): stell(F, "Vitrine", w, 17.0, y, "v")
            for d in (20.5, 22.5, 24.5, 26.5): stell(F, "Vitrine", 5.6, d, y, "l")
            for w in (-5, -2, 1): stell(F, "Vitrine", w, 31.6, y, "v")
            [mensch(F, zuf.uniform(-6, 6), 15.3 + zuf.uniform(-.4, .4), y, "v", zuf.uniform(-1, 1)) for _ in range(6)]; [mensch(F, zuf.uniform(-4, 2), 30, y, "h", zuf.uniform(-1, 1)) for _ in range(3)]
        elif name == "Ruhmeshalle":
            block(F, "moebel", -2.2, 2.2, 14.4, 16.0, y, y + .5); stell(F, "Vitrine", -1.2, 15.2, y + .3, "v"); stell(F, "Vitrine", 1.2, 15.2, y + .3, "v"); [reihe(F, "Trikot", 20.4, 27.6, 3.3, y, "r", 1.2, "d")]; reihe(F, "Stuhl", -5.5, 1.5, 30.8, y, "h", .62); reihe(F, "Stuhl", -5.5, 1.5, 31.8, y, "h", .62); block(F, "schwarz", -5, 1, 33.9, 34.0, y + .8, y + 3.2, ""); block(F, "schirmbild", -4.8, .8, 33.86, 33.9, y + .95, y + 3.05, "")
            for w in (-6.4, -4.6, 4.6, 6.4): stell(F, "Vitrine", w, 13.4, y, "h")
            [mensch(F, zuf.uniform(-5, 5), 17.4, y, "v") for _ in range(4)]
        elif name == "Geschäftsstelle":
            chef = j == 3; raum(F, "Besprechung", "buero", h + .04, -7.4, -2.4, 12.4, 18.2, [("r", 17.2, .9)], glas="hr"); stell(F, "Besprechung", -4.9, 15.3, y, "r"); stell(F, "Bildschirm", -4.9, 12.55, y, "h"); raum(F, "Vorstand" if chef else "Kartenverkauf und Mitglieder", "buero", h + .04, 1.6, 7.4, 12.4, 18.2, [("l", 17.2, .9)], glas="hl"); reihe(F, "Arbeitsplatz", 2.0, 7.0, 13.6, y, "h", 1.6 if not chef else 2.4); stell(F, "Sofa", 5.4, 17.2, y, "v")
            for d in (29.6, 32.4): reihe(F, "Arbeitsplatz", -6.8, 2.4 if d > 30 else 4.6, d, y, "h", 1.55)
            reihe(F, "Arbeitsplatz", 20.4, 27.6, 6.4, y, "r", 1.6, "d"); stell(F, "Pflanze", 0, 15, y); reihe(F, "Schrank", -1.6, .9, 12.9, y, "h", 1.05); [mensch(F, zuf.uniform(-4, 3), 31.2, y, "h") for _ in range(2)]
        elif name == "Einsatzzentrale":            # Blick auf alle Tribünen, die Räume liegen nebeneinander und sind verbunden
            for a, b, t in ((-7.5, -2.6, "Polizei"), (-2.6, 2.6, "Regie und Stadionsprecher"), (2.6, 7.5, "Feuerwehr, Rettung, Ordner")): raum(F, t, "sicher", h + .04, a, b, 11.6, 17.4, [("h", b - 1.0, 1.0)] + ([("r", 16.2, 1.0)] if b < 5 else []) + ([("l", 16.2, 1.0)] if a > -5 else []), glas="hlr", ohne="v"); [stell(F, "Pult", a + (b - a) * q, 12.9, y, "h") for q in (.2, .5, .8)]; [mensch(F, a + (b - a) * q, 14.6, y, "v") for q in (.35, .7)]
            raum(F, "Lageraum", "sicher", h + .04, -6.6, -.4, 29.4, 33.8, [("v", -1.4, 1.0)], glas="v"); stell(F, "Besprechung", -3.6, 31.6, y, "h"); reihe(F, "Bildschirm", -6.2, -1, 33.65, y, "v", 1.7); reihe(F, "Schrank", 20.4, 27.6, 3.65, y, "r", 1.05, "d"); stell(F, "Sofa", 2.6, 31.5, y, "v")
        elif name == "Sitzungssaal":
            for w in (-3.4, 0, 3.4): stell(F, "Besprechung", w, 15, y, "h")
            stell(F, "Taktiktafel", 0, 19.85, y, "v"); reihe(F, "Stuhl", -5, 2, 30.6, y, "h", .62); reihe(F, "Stuhl", -5, 2, 31.6, y, "h", .62); [stell(F, "Pflanze", w, 12.6, y) for w in (-6.6, 6.6)]; reihe(F, "Sofa", 20.6, 27.6, 6.6, y, "l", 2.4, "d")
        elif name == "Kinderwelt":
            for w, d, f in ((-5, 14, "ware"), (-3.4, 15.2, "platte_c"), (-4.6, 16.4, "ware_b"), (4.8, 14.2, "gold"), (3.4, 16.2, "textil_rot")): block(F, f, w - .7, w + .7, d - .5, d + .5, y, y + .5)
            block(F, "becken", 3.5, 7.0, 15.2, 18.0, y, y + .55); block(F, "gelaender", 3.4, 7.1, 15.1, 15.14, y, y + 1.0); [stell(F, "Sofa", w, 12.8, y, "v") for w in (-2, 2)]; [stell(F, "Tisch", w, d, y) for w, d in ((-4, 31), (-1, 32), (5.6, 22), (5.6, 25.5))]; [mensch(F, zuf.uniform(-3, 3), zuf.uniform(14, 18), y, "v", zuf.uniform(-2, 2)) for _ in range(5)]; stell(F, "Bildschirm", 0, 19.85, y, "v")
        elif name == "Glasstudio und Lounge":
            raum(F, "Glasstudio mit Blick aufs Feld", "medien", h + .04, -7.4, -1.4, 11.7, 17.2, [("r", 16.0, 1.0)], glas="hr", ohne="v"); block(F, "innenwand", -5.6, -3.2, 13.0, 13.6, y, y + .95); [stell(F, "Hocker", w, 12.6, y, "h") for w in (-5.2, -4.4, -3.6)]; [stell(F, "Kamera", w, 15.8, y, "v") for w in (-6.2, -4.4, -2.6)]; [mensch(F, w, 12.6, y, "h") for w in (-5.2, -3.6)]
            reihe(F, "Sofa", .4, 7.2, 12.8, y, "v", 2.3); reihe(F, "Stehtisch", 0, 7, 15.6, y, "v", 1.7); block(F, "moebel", 4.0, 4.7, 20.4, 27.4, y, y + 1.1); block(F, "schirm", 3.9, 4.8, 20.3, 27.5, y + 1.1, y + 1.16); reihe(F, "Hocker", 20.8, 27.2, 5.3, y, "l", .9, "d"); reihe(F, "Sofa", -6.4, 2.2, 32.4, y, "h", 2.4); [mensch(F, w, 16.4, y, "v") for w in (1.5, 3.2, 5.0)]
        elif name == "Hotel":
            nr = 0
            for w0, w1, t in ((-7.6, -4.5, "r"), (4.5, 7.6, "l")):
                for i in range(3):
                    a = 14.0 + 4.7 * i; b = a + 4.7
                    raum(F, "Zimmer", "hotel", h + .04, w0, w1, a, b, [(t, b - .7, .9)], ohne="l" if w0 < 0 else "r"); q = 1 if w0 < 0 else -1; m = (w0 + w1) / 2; stell(F, "Bett", m - q * .4, a + 1.3, y, "h"); stell(F, "Dusche", m + q * .9, b - 1.9, y, "l" if q > 0 else "r"); nr += 1
            for a, b in ((-6.9, -2.6), (-2.6, 1.7)): raum(F, "Zimmer", "hotel", h + .04, a, b, 29.6, 34.3, [("v", b - .7, .9)], ohne="h"); stell(F, "Bett", a + 1.4, 31.2, y, "r"); stell(F, "Dusche", b - .7, 32.2, y, "l"); stell(F, "Stuhl", a + 2.4, 33.4, y, "h"); nr += 1
            reihe(F, "Sofa", -3.6, 3.6, 13.6, y, "h", 2.4); stell(F, "Pflanze", 0, 16.4, y); ZAHL["Hotelzimmer"] = ZAHL.get("Hotelzimmer", 0) + nr
        elif name == "Restaurant im Turm":
            for d in (12.9, 15.4): [stell(F, "Tisch", w, d, y) for w in (-6, -3, 0, 3, 6)]
            [stell(F, "Tisch", w, d, y) for w, d in ((-5, 31), (-2, 31), (1, 31), (-3.5, 33), (6.2, 20.6), (6.2, 23.4), (6.2, 26.2))]; block(F, "moebel", -2.6, 2.6, 18.6, 19.2, y, y + 1.1); [mensch(F, w, 14.1, y, "v") for w in (-4.4, 1.4, 4.5)]; reihe(F, "Herd", 20.6, 27.4, 3.85, y, "r", 1.3, "d")
        else:
            block(F, "moebel", -4.5, 4.5, 16.6, 17.2, y, y + 1.1); block(F, "schirm", -4.6, 4.6, 16.4, 17.3, y + 1.1, y + 1.16); block(F, "laden", -2.9, 2.9, 19.86, 19.9, y + 1.0, y + 2.6); reihe(F, "Hocker", -4.4, 4.4, 15.9, y, "h", .9); [stell(F, "Stehtisch", w, 12.8, y) for w in (-6, -3.6, -1.2, 1.2, 3.6, 6)]; reihe(F, "Sofa", -6, 2.4, 32.6, y, "h", 2.4); [stell(F, "Stehtisch", w, 30.6, y) for w in (-4.8, -2, .8)]; [mensch(F, w, 13.5, y, "v") for w in (-5.4, -3, .6, 3)]; mensch(F, 0, 18.2, y, "v")


# ---------------------------------------------------------------- Haus der Mannschaften: Einfahrt für den Bus, Spielereingang
def mannschaftshaus():
    F = welt("Mannschaftseingang"); y = S.STRASSE; z1 = S.FRONT; zi = z1 - S.HAUS_TIEFE; g0, g1 = S.VZ + GANG[0], S.VZ + GANG[1]
    # Verbindung vom Spielergang ins Haus
    block(F, "innenwand", S.LX, 57.5, g0 - .1, g0, y, y + HOEHE + .15); block(F, "innenwand", 57.5, 57.6, g0 - .1, zi, y, y + HOEHE + .15); block(F, "weiss", S.LX, 57.7, g0 - .2, zi, y + HOEHE + .02, y + HOEHE + .2, ""); WAENDE.extend([(y, (S.LX, g0), (57.5, g0)), (y, (57.55, g0), (57.55, zi))])
    raum(F, "Spielereingang", "team", y, 54.75, 57.45, zi + .05, z1 - .5, [("v", 56.1, 1.8), ("r", 71.5, 1.6)]); stell(F, "Sofa", 55.2, 70, y, "r"); stell(F, "Sofa", 55.2, 74, y, "r"); mensch(F, 56.4, 68.6, y, "r")
    eintrag(F, "Mannschaftsbus", "team", y, 57.6, 63.7, 64.5, z1); flaeche(F, "asphalt", 57.6, 63.7, 64.5, z1 + .02, y + .05); stell(F, "Bus", 60.9, 71.2, y + .05, "h"); [block(F, "licht", 58.2, 63.2, z, z + .15, y + 4.4, y + 4.46, "") for z in (67.5, 71, 74.5)]; HINDERNISSE.append((y, [(59.6, 65.1), (62.2, 65.1), (62.2, 77.3), (59.6, 77.3)]))
    block(F, "stein_b", 57.5, 63.85, 64.4, 64.5, y, y + 4.6); block(F, "stein_b", 57.5, 57.6, 64.4, zi, y, y + 4.6); block(F, "stein_b", 63.75, 63.85, 64.4, zi, y, y + 4.6); block(F, "zink", 57.4, 63.95, 64.3, zi, y + 4.6, y + 4.75, ""); mensch(F, 58.4, 72.5, y, "l"); mensch(F, 58.4, 70.4, y, "l"); S.SCHILDER.append(("Mannschaften", 60.65, y + 4.68, z1 + .8, 3.6, .5, math.pi)); schild(F, "Spielereingang", 57.63, 71.5, y + 2.4, "r", 2.2, .4)


ZAHL = {}


def bauen(modul):
    global S
    S = modul; S.FARBEN.update(FARBEN); S.FARBEN["fliese"] = (.78, .86, .88); moebel(); strasse(); west(); ost(); ecke(); wasser(); turmraeume(-1); turmraeume(1); mannschaftshaus()
    kioskzeile("Straße", "Straße", {"Straße": 10}); kioskzeile("Wasser", "Wasser", {"Wasser": 12}); kioskzeile("Ost", lambda u: "Gäste" if u > S.GAST_FLUR else "Ost", {"Ost": 4, "Gäste": 3}); kioskzeile("West", "Westkurve", {"Westkurve": 1})


# ---------------------------------------------------------------- Blickpunkte und Beschriftung für die Ansicht
def blicke():
    """Gruppen von Blickpunkten: (Name, Standort, Ziel, Text, Schnitthöhe oder None, Ebene)."""
    o = []; Y = S.STRASSE; U = S.UMLAUF; st, we, os_, wa = (tribuene(s) for s in ("Straße", "West", "Ost", "Wasser"))
    def innen(F, name, a, b, text, y=Y, h=1.65, zh=1.2): (x, z), (p, q) = F(*a), F(*b); return [name, [x, y + h, z], [p, y + zh, q], text, None, -1]
    def oben(name, F, u, d, y, hoch, text, e): x, z = F(u, d); return [name, [x, y + hoch, z + hoch * .32], [x, y, z], text, y + 2.5, e]
    m = welt("x"); T = [r for r in RAEUME if r["art"] != "weg"]; z = ZAEHLER; g = {k: v for k, v in z.items() if k not in ("Türme", "VIP")}; becken = sum(v["D"] + v["H"] for v in g.values()); n = lambda v: f"{v:,}".replace(",", ".")
    o.append(("Innenleben von oben", [
        oben("Straßenebene", m, 0, 12, Y, 190, f"Die Ebene auf Höhe der Straße, waagerecht aufgeschnitten. Zusammen hat das Stadion {len(T)} Räume. Zum Lesen hineinzoomen.", 0),
        oben("Kabinentrakt", st, 0, 16, Y, 50, "Unter der Straßentribüne: Kabinen links und rechts des Tunnels, dahinter der Spielergang, daneben Physiotherapie, Trainer, Schiedsrichter und Arzt.", 0),
        oben("Medienräume", st, 47, 17, Y, 34, "Pressekonferenz und Mixed Zone am Weg der Mannschaften zum Bus.", 0),
        oben("Medien unter dem Eckrang", m, -72, 53, Y, 42, "Unter der runden Ecke: Akkreditierung, Arbeitsräume für Presse und Fotografen, TV-Studio mit Regie.", 0),
        oben("Unter der Westkurve", we, -3, 14, Y, 62, "Fanraum, Lager für Fahnen und Choreos, Toiletten, Bierstand und die Technik des Hauses.", 0),
        oben("Unter der Osttribüne", os_, -3, 16, Y, 62, "Polizeiwache und Ordnungsdienst, daneben getrennt der Bereich der Gäste mit eigenem Einlass in der Gasse.", 0),
        oben("Küche und Lager am Wasser", wa, 0, 18, Y, 88, "Hinter Läden und Restaurants: Zentralküche, Kühlhaus, Lager, Personalräume. Ein Gang verbindet alles.", 0),
        oben("Umlauf 2", m, 0, 7, U[1], 190, "Erstes Obergeschoss: Buden, Toiletten, Aufzüge und die Rollstuhlplätze auf einer Ebene.", 1),
        oben("Umlauf 3", m, 0, 7, U[2], 190, "Zweites Obergeschoss: Zugang zu den Oberrängen, am Wasser die Logen mit Foyer, Garderobe und Küche.", 2),
        oben("Umlauf 4 am Wasser", wa, 0, 26, S.UMLAEUFE["Wasser"][3], 95, "Drittes Obergeschoss, nur am Wasser: Zugang zum Oberrang über den Logen.", 3)]))
    o.append(("Mannschaften", [
        innen(st, "Spielergang", (-5, 22.9), (12, 22.7), "Der Gang hinter den Kabinen. Links geht es durch den Tunnel aufs Feld, geradeaus zu den Medien und zum Bus."),
        innen(st, "Kabine Heim", (-9.2, 20.4), (-18, 15.6), f"Die Heimkabine mit {ZAHL['Plätze je Kabine']} offenen Spinden, Taktiktafel und Liege.", zh=.9),
        innen(st, "Kabine Gäste", (20.8, 20.4), (11, 15.6), "Die Gästekabine ist gleich groß und gleich eingerichtet.", zh=.9),
        innen(st, "Duschen und Eisbecken", (-9.0, 12.6), (-20, 10.6), f"Hinter jeder Kabine liegen {ZAHL['Duschen je Kabine']} Duschen, Toiletten und ein Eisbecken.", zh=.8),
        innen(st, "Physiotherapie", (-25.4, 20.9), (-28.6, 15.4), "Sechs Liegen direkt neben der Kabine.", zh=.7),
        innen(st, "Aufwärmraum", (-33.6, 20.6), (-34, 10), "Kunstrasen, Räder und ein kleines Tor zum Aufwärmen.", zh=.9),
        innen(st, "Schiedsrichter", (24.2, 20.4), (27.6, 17.4), "Die Kabine der Schiedsrichter mit eigenen Duschen und Platz für den Spielbericht.", zh=.8),
        innen(st, "Arzt und Notfall", (30.6, 20.6), (34.6, 16.2), "Der Untersuchungsraum neben den Kabinen, mit breiten Türen für Tragen.", zh=.8),
        innen(m, "Mannschaftsbus", (56.2, 85.5), (60.6, 74), "Der Bus fährt durch die Fassade ins Haus. Von hier führt ein geschützter Gang zu den Kabinen.", zh=1.3)]))
    f = eck(12.86)
    o.append(("Medien", [
        innen(st, "Interviews am Tunnel", (3.9, 21.0), (7.0, 15.2), "Acht Interviewplätze liegen links und rechts des Tunnels, auf dem Weg in die Kabinen."),
        innen(st, "Mixed Zone", (45.9, 19.8), (51, 12.5), "Hier warten bis zu 50 Journalisten. Die Spieler gehen hinter der Absperrung vorbei."),
        innen(st, "Pressekonferenz", (38.3, 20.6), (41.6, 10.6), f"Podium für drei Personen, {ZAHL['Pressekonferenz, Stühle']} Stühle, Kameras an der Rückwand.", h=1.8, zh=1.0),
        innen(f, "Medienarbeitsraum", (1.9, 20.4), (-.6, 11), "Arbeitsplätze für die Presse unter dem Eckrang.", zh=.9),
        innen(eck(38.57), "TV-Studio", (1.5, 16.0), (-.6, 10), "Das Studio im Innern. Ein zweites mit Blick aufs Feld liegt im rechten Turm.")]))
    o.append(("Fans und Betrieb", [
        innen(we, "Fanraum", (-29.2, 8.4), (-39, 6.4), "Der Raum der Fans unter der Westkurve.", zh=.9),
        innen(we, "Bierstand", (-3.7, 21.2), (-3.7, 14), "Unter der Westkurve, zwischen den Toiletten."),
        innen(we, "Toiletten", (-16.9, 14.4), (-9, 14.1), f"Das Stadion hat {n(becken)} Toiletten und {n(sum(v['U'] for v in g.values()))} Urinale, dazu {sum(v['B'] for v in g.values())} barrierefreie. Das reicht nach den Regeln der DFL für alle Plätze.", zh=1.1),
        innen(os_, "Einlass Gäste", (9.5, 37.6), (20, 33.0), f"Eigener Einlass für Gäste in der Gasse, mit Kasse und {ZAHL['Drehkreuze Gäste']} Drehkreuzen.", h=1.9, zh=1.7),
        innen(os_, "Polizeiwache", (-34.8, 16.0), (-39, 11), "Die Wache unter der Osttribüne, daneben zwei Verwahrräume.", zh=.9),
        innen(wa, "Zentralküche", (-16.0, 13.4), (-26, 10.4), "Hier wird für Restaurants, Buden und Logen gekocht.", zh=1.0),
        innen(wa, "VIP-Garderobe", (-26.5, 29.4), (-24, 34), "Garderobe und Toiletten am Foyer der Logen. Die Glaswand trennt es von den Treppen des Oberrangs.", y=U[2])]))
    for sx, seite in ((-1, "Linker Turm"), (1, "Rechter Turm")):
        F = turm(sx); L = [oben(f"{seite}: Eingang", F, 0, 21.5, Y, 41, "Empfang mit drei Aufzügen und zwei Treppenhäusern.", 4)]
        for j, (name, y) in enumerate(zip(TURMPLAN[sx], S.TURM_BODEN)): L.append(oben(f"{seite}, {j + 1}. OG: {name}", F, 0, 21.5, y + .05, 41, TURMTEXT[name], 4))
        o.append((seite, L)); I = lambda j: S.TURM_BODEN[j] + .06
        L += [innen(F, "Im Museum", (6.4, 18.6), (-3, 14.4), "Vitrinen mit Pokalen und Erinnerungsstücken. Die Ausstellung ist ein Vorschlag.", y=I(0)), innen(F, "In der Einsatzzentrale", (0, 16.6), (0, 8), "Regie, Stadionsprecher, Polizei, Feuerwehr und Rettungsdienst sitzen nebeneinander und sehen alle Tribünen.", y=I(4), zh=-1.5)] if sx < 0 else [innen(F, "Im Glasstudio", (-3.5, 16.8), (-5.0, 9), "TV-Studio mit Blick aufs Spielfeld.", y=I(1), zh=.6), innen(F, "Hotelzimmer", (-5.2, 17.0), (-7.0, 13.4), "Eines von 16 Hotelzimmern hinter der Videowand, mit Blick nach draußen.", y=I(2), zh=.8), innen(F, "In der Skybar", (5.8, 19.0), (-3, 11), "Die Bar im obersten Geschoss.", y=I(5), zh=.9)]
    return [[n_, [[a, [round(v, 2) for v in p], [round(v, 2) for v in q], t, c and round(c, 2), e] for a, p, q, t, c, e in L]] for n_, L in o]


TURMTEXT = {"Vereinsmuseum": "Museum des Vereins, auf einer Ebene mit Umlauf 2.", "Ruhmeshalle": "Pokale, Trikots und ein kleines Kino.", "Geschäftsstelle": "Büros des Vereins hinter der Videowand, mit Blick aufs Wasser.", "Einsatzzentrale": "Polizei, Feuerwehr, Rettungsdienst, Regie und Stadionsprecher nebeneinander, mit Blick auf alle Tribünen.", "Sitzungssaal": "Sitzungen und Mitgliederversammlungen im obersten Geschoss.",
            "Kinderwelt": "Spielen und Betreuung für Familien, auf einer Ebene mit Umlauf 2.", "Glasstudio und Lounge": "TV-Studio mit Blick aufs Feld, daneben die Lounge der Logengäste.", "Hotel": "Acht Zimmer hinter der Videowand, alle mit Fenster nach draußen.", "Restaurant im Turm": "Essen mit Blick aufs Spielfeld und aufs Wasser.", "Skybar": "Bar im obersten Geschoss."}


def beschriftung():
    """Name, Ebene, x, y, z, Breite in x, Breite in z für jeden Raum."""
    o = []
    for r in RAEUME:
        if r["name"] in ("Flur", "Sauna", "Treppenhaus", "Hotel", "Einsatzzentrale"): continue
        xs, zs = [p[0] for p in r["form"]], [p[1] for p in r["form"]]; e = 4 if "Turm" in r["gruppe"] else _ebene(r["y"]); schraeg = "Turm" in r["gruppe"] or r["gruppe"] == "Räume Eckrang"; b, t = max(xs) - min(xs), max(zs) - min(zs)
        if schraeg: a = math.sqrt(r["m2"]); b, t = min(b, a * 1.05), min(t, a * .8)
        o.append([{"WC barrierefrei": "Rolli-WC"}.get(r["name"], r["name"]), e, round(r["mitte"][0], 2), round(r["y"] + 2.3, 2), round(r["mitte"][1], 2), round(b, 1), round(t, 1)])
    return o

# ---------------------------------------------------------------- Raumpläne als SVG
def _hell(art): return "#" + "".join(f"{round(255 * (.35 + .65 * c)):02x}" for c in FARBEN["b_" + art])


def _zeichne(o, L, waende, f, klein=.55):
    """Räume, Wände und Namen; f rechnet Weltpunkte in Blattpunkte um."""
    p = lambda q: " ".join("%.2f,%.2f" % f(*c) for c in q); wege = [r for r in L if r["art"] == "weg"]
    for r in sorted(L, key=lambda r: -r["m2"]): o.append(f'<polygon points="{p(r["form"])}" fill="{_hell(r["art"])}" stroke="#4b443b" stroke-width=".08"><title>{r["name"]}, {r["m2"]:.0f} m²</title></polygon>')
    for a, b in waende: (x, y), (q, w) = f(*a), f(*b); o.append(f'<path d="M{x:.2f} {y:.2f}L{q:.2f} {w:.2f}" stroke="#2c2620" stroke-width=".16"/>')
    for r in L:
        if r["name"] == "Sauna": continue
        F_ = [f(*c) for c in r["form"]]; xs, zs = [c[0] for c in F_], [c[1] for c in F_]; b, t = max(xs) - min(xs), max(zs) - min(zs); x, z = f(*r["mitte"])
        if r["gruppe"] == "Räume Eckrang": q = math.sqrt(r["m2"]); b, t = min(b, q * 1.05), min(t, q * .8)
        quer = t > b * 1.4; lang, kurz = (t, b) if quer else (b, t); w = r["name"].split(); z2 = [" ".join(w[:-(-len(w) // 2)]), " ".join(w[-(-len(w) // 2):])] if len(w) > 1 else w
        g1 = min(1.9, lang * .94 / (.54 * len(r["name"])), kurz * .7); g2 = min(1.9, lang * .94 / (.54 * max(map(len, z2))), kurz * .4); zeilen, g = (z2, g2) if g2 > g1 and len(z2) > 1 else ([r["name"]], g1); g = max(g, klein)
        o.append(f'<text font-size="{g:.2f}" text-anchor="middle" fill="#1f1b16"' + (f' transform="rotate(-90 {x:.2f} {z:.2f})"' if quer else "") + ">" + "".join(f'<tspan x="{x:.2f}" y="{z + g * (.35 + (i - (len(zeilen) - 1) / 2) * 1.05):.2f}">{t_}</tspan>' for i, t_ in enumerate(zeilen)) + "</text>")


def _grund(o, f, y):
    p = lambda q: " ".join("%.2f,%.2f" % f(*c) for c in q); X, Z = S.LX, S.LZ; flach = lambda q, c: o.append(f'<polygon points="{p(q)}" fill="{c}"/>')
    for s in S.TRIB:
        l, r = S.TRIB[s]; flach([S.P(s, l, 0), S.P(s, r, 0), S.P(s, r, S.hin(s)), S.P(s, l, S.hin(s))], "#e9e3d7")
        for lo in S.treppenloch(s): flach([S.P(s, lo[0], S.hin(s) - 5.2), S.P(s, lo[1], S.hin(s) - 5.2), S.P(s, lo[1], S.hin(s)), S.P(s, lo[0], S.hin(s))], "#cfc6b4")
    bogen = lambda d: [S.eckpunkt(math.pi / 2 * i / 24, d) for i in range(25)]; flach(bogen(0) + bogen(S.HINTEN)[::-1], "#e9e3d7")
    flach([(-X, -Z), (X, -Z), (X, Z), (-X, Z)], "#a9c58b"); [flach([F(w, n) for w, n in S.turm_form(0)], "#e9e3d7") for F in (turm(-1), turm(1))]


def _blatt(b, h, titel): return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {b} {h}" font-family="Helvetica,Arial,sans-serif">', f'<title>{titel}, 1 Einheit = 1 m</title><rect width="{b}" height="{h}" fill="#fbf8f2"/>']
def _titel(o, x, y, t, g=3): o.append(f'<text x="{x}" y="{y}" font-size="{g}" font-weight="bold" fill="#1f1b16">{t}</text>')


def _legende(o, x, y, breite):
    a = x
    for k in ART:
        if a > breite - 30: a, y = x, y + 4.2
        o.append(f'<rect x="{a}" y="{y - 2.1}" width="2.6" height="2.6" fill="{_hell(k)}" stroke="#4b443b" stroke-width=".1"/><text x="{a + 3.6}" y="{y}" font-size="2.3" fill="#1f1b16">{ART[k]}</text>'); a += 7 + 1.25 * len(ART[k])


def plaene():
    """Zwei Blätter: die Ebene auf Straßenhöhe und darüber Umläufe und Turmgeschosse."""
    unten = _blatt(204, 196, "Räume auf Straßenhöhe"); f = lambda x, z: (x + 102, z + 100); _grund(unten, f, 0); U = lambda e: [r for r in RAEUME if _ebene(r["y"]) == e and "Turm" not in r["gruppe"]]; W = lambda e: [(a, b) for y, a, b in WAENDE if _ebene(y) == e and not (abs(a[0]) > S.VX + .5 and a[1] < -S.VZ - .5)]
    _zeichne(unten, U(0) + [r for r in RAEUME if "Turm" in r["gruppe"] and abs(r["y"] - S.STRASSE) < .1], W(0), f); _titel(unten, 3, 6, "Räume auf Straßenhöhe"); _legende(unten, 3, 187, 200)
    unten.append('<text x="102" y="100" font-size="4" text-anchor="middle" fill="#3f5c24">Spielfeld</text><text x="102" y="11" font-size="3" text-anchor="middle" fill="#17475a">Wasser</text><text x="102" y="181.5" font-size="3" text-anchor="middle" fill="#4b443b">Straße</text>')
    oben = _blatt(204, 480, "Räume in den oberen Geschossen")
    for i, e in enumerate((1, 2)): g = lambda x, z, i=i: (x + 102, z + 108 + i * 186); _grund(oben, g, e); _zeichne(oben, U(e), W(e), g); _titel(oben, 3, 8 + i * 186, f"Umlauf {e + 1}")
    oben.append('<text x="60" y="194" font-size="2.6" fill="#1f1b16">Umlauf 4 gibt es nur am Wasser: Herren, Kiosk und Damen, dazu die Treppen zum Oberrang.</text>')
    for sx, seite, zeile in ((-1, "Linker Turm", 0), (1, "Rechter Turm", 1)):
        F = turm(sx); o_ = F(0, 0); _titel(oben, 3, 384 + zeile * 44, seite)
        for j, y in enumerate(S.TURM_BODEN):
            mx, my = 21 + j * 32.4, 393 + zeile * 44; h = lambda x, z, mx=mx, my=my: ((x - o_[0]) * F.d[0] + (z - o_[1]) * F.d[1] - 10 + mx - 12, my + 10 - ((x - o_[0]) * F.u[0] + (z - o_[1]) * F.u[1]))
            L = [dict(r) for r in RAEUME if r["gruppe"] == F.g and abs(r["y"] - y) < .3]; ganz_ = next(r for r in L if r["name"] == TURMPLAN[sx][j]); L.remove(ganz_); oben.append(f'<polygon points="{" ".join("%.2f,%.2f" % h(*c) for c in ganz_["form"])}" fill="{_hell(ganz_["art"])}" stroke="#2c2620" stroke-width=".2"/>'); _zeichne(oben, L, [], h, .8); oben.append(f'<text x="{mx}" y="{my + 21.5}" font-size="2.1" text-anchor="middle" fill="#1f1b16">{j + 1}. OG: {ganz_["name"]}</text>')
    _legende(oben, 3, 471, 200)
    return {"Fussballstadion Räume Straße.svg": "\n".join(unten + ["</svg>"]), "Fussballstadion Räume oben.svg": "\n".join(oben + ["</svg>"])}


# ---------------------------------------------------------------- Prüfung
def bedarf(plaetze):
    """Mindestzahl der Becken (Damen, Herren, Urinale) für das ganze Stadion."""
    def summe(stufen, grenzen): return [sum(max(0, min(plaetze, b) - a) / 100 * st[i] for st, a, b in zip(stufen, grenzen, grenzen[1:])) for i in range(3)]
    b, d = summe(TOILETTEN["bayern"], (0, 1000, 20000, 1e9)), summe(TOILETTEN["dfl"], (0, 100, 1000, 20000, 1e9)); return [math.ceil(max(p, q) - 1e-6) for p, q in zip(b, d)]


def _getrennt(p, q, rand=.04):
    """Trennende Achse zwischen zwei konvexen Vielecken."""
    for f in (p, q):
        for (x0, z0), (x1, z1) in zip(f, f[1:] + f[:1]):
            l = math.hypot(x1 - x0, z1 - z0)
            if l < 1e-6: continue
            nx, nz = (z1 - z0) / l, (x0 - x1) / l; a, b = [x * nx + z * nz for x, z in p], [x * nx + z * nz for x, z in q]
            if min(a) > max(b) - rand or min(b) > max(a) - rand: return True
    return False


def _ebene(y): return min(range(4), key=lambda i: abs((1.5, 7.9, 12.88, 17.81)[i] - y))


def wege(raster=.2, frei=.3):
    """Sucht von den Zugängen aus auf jeder Ebene einen Weg zu jeder Tür. Möbel zählen nicht mit."""
    from collections import deque
    fehlt = []; X, Z0, Z1 = 100, S.KAI, S.FRONT + 2; nx, nz = int(2 * X / raster), int((Z1 - Z0) / raster); idx = lambda x, z: (int((x + X) / raster), int((z - Z0) / raster))
    for e in range(4):
        zu = bytearray(nx * nz)
        def sperre(form, r=0.0):
            x0, x1, z0, z1 = min(p[0] for p in form) - r, max(p[0] for p in form) + r, min(p[1] for p in form) - r, max(p[1] for p in form) + r; (i0, k0), (i1, k1) = idx(x0, z0), idx(x1, z1)
            for i in range(max(0, i0), min(nx, i1 + 1)):
                for k in range(max(0, k0), min(nz, k1 + 1)):
                    x, z = (i + .5) * raster - X, (k + .5) * raster + Z0
                    if len(form) == 2:
                        (a, b), (c, d) = form; l = (c - a) ** 2 + (d - b) ** 2; t = max(0, min(1, ((x - a) * (c - a) + (z - b) * (d - b)) / l)) if l else 0
                        if math.hypot(x - a - t * (c - a), z - b - t * (d - b)) < r: zu[i * nz + k] = 1
                    else: zu[i * nz + k] = 1
        for y, a, b in WAENDE:
            if _ebene(y) == e: sperre([a, b], frei)
        for y, f in HINDERNISSE:
            if _ebene(y) == e: sperre(f, .1)
        for s, u, d, bu, bd, oben in S.STUETZEN:
            if oben > (1.5, 7.9, 12.88, 17.81)[e] + 1: sperre([S.P(s, u - bu, d - bd), S.P(s, u + bu, d + bd)] * 2, .1)
        for s in S.TRIB:
            if e < len(S.UMLAEUFE[s]):
                for a, b in S.treppenloch(s): sperre([S.P(s, a + .9, S.hin(s) - 5.2), S.P(s, b - .9, S.hin(s))] * 2)
            t = [4.4, 16, 20.8, 28.2][e] if s != "West" else [5.5, 14.0, 21.1, 99][e]; t = 21.6 if s == "Wasser" and e == 2 else t; l, r = S.TRIB[s]; sperre([S.P(s, l, 0), S.P(s, r, t)] * 2)
        start = [(0, S.FRONT - 4), (S.VX + S.HINTEN + 8, 0), (-S.VX - S.HINTEN - 6, 0), (15.2, -S.VZ - 23)] if e == 0 else [S.P(s, u, S.hin(s) - 6.3) for s, u in (("Straße", 0), ("Ost", -10), ("Ost", 10), ("West", 0), ("Wasser", 0)) if e < len(S.UMLAEUFE[s])] + ([S.P("Wasser", 45.75, 33)] if e == 2 else [])
        if e == 1: start = [S.P("Straße", 0, 31.5) if q == S.P("Straße", 0, S.hin("Straße") - 6.3) else q for q in start]
        dq = deque(); da = bytearray(nx * nz)
        for q in start:
            i, k = idx(*q); da[i * nz + k] = 1; dq.append((i, k))
        while dq:
            i, k = dq.popleft()
            for a, b in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
                if 0 <= a < nx and 0 <= b < nz and not zu[a * nz + b] and not da[a * nz + b]: da[a * nz + b] = 1; dq.append((a, b))
        for r in RAEUME:
            if "Turm" in r["gruppe"] or _ebene(r["y"]) != e or r["name"] in ("Aufzug", "Mannschaftsbus"): continue
            ziele = r["tueren"] or [r["mitte"]]; ok = False
            for x, z in ziele:                         # ein Punkt einen halben Meter hinter der Tür, im Raum
                mx, mz = r["mitte"]; l = math.hypot(mx - x, mz - z) or 1; i, k = idx(x + (mx - x) / l * .7, z + (mz - z) / l * .7); ok |= any(da[(i + a) * nz + k + b] for a in range(-2, 3) for b in range(-2, 3))
            if not ok: fehlt.append((e, r["name"], r["gruppe"], tuple(round(v, 1) for v in r["mitte"])))
    return fehlt


def pruefen():
    n = S.zahlen(); B = bedarf(n["summe"]); G = {k: v for k, v in ZAEHLER.items() if k not in ("Türme", "VIP")}; ist = [sum(v[k] for v in G.values()) for k in "DHUB"]; ro = math.ceil(max(n["rolli"] / 10, (B[0] + B[1]) / 12))
    print(f"Toiletten nötig: Damen {B[0]}, Herren {B[1]}, Urinale {B[2]}, barrierefrei {ro}; vorhanden: {ist} (ohne VIP und Türme)")
    t = n["tribuenen"]; pl = {"Straße": sum(t["Straße"]["sitz"]) + t["Straße"]["rolli"], "Eckrang": n["ecke"], "Wasser": sum(t["Wasser"]["sitz"]) + t["Wasser"]["rolli"], "Westkurve": t["West"]["steh"], "Gäste": n["gaeste"]}; pl["Ost"] = sum(t["Ost"]["sitz"]) + t["Ost"]["rolli"] - n["gastrolli"]
    for k, p in pl.items(): soll = [math.ceil(p / n["summe"] * b) for b in B]; v = ZAEHLER[k]; print(f"  {k}: {p} Plätze, anteilig {soll}, vorhanden {[v[q] for q in 'DHU']}, barrierefrei {v['B']}", "" if all(v[q] >= s for q, s in zip("DHU", soll)) else "ZU WENIG")
    print("Räume:", len([r for r in RAEUME if r["art"] != "weg"]), "mit", round(sum(r["m2"] for r in RAEUME if r["art"] != "weg")), "m²;", ZAHL)
    kon = [r for r in RAEUME if r["art"] != "weg" and r["name"] != "Sauna"]; fehler = []
    for i, a in enumerate(kon):
        for b in kon[i + 1:]:
            if abs(a["y"] - b["y"]) < 1.2 and "Turm" not in a["gruppe"] and "Turm" not in b["gruppe"] and not _getrennt(a["form"], b["form"], .3 if "Eckrang" in a["gruppe"] else .04): fehler.append(("Räume", a["name"], b["name"], round(a["y"], 2), [round(v, 1) for v in a["mitte"]]))
        if "Turm" in a["gruppe"]: continue
        for s in S.TRIB:
            U = S.UMLAEUFE[s]; e = min(range(len(U)), key=lambda i: abs(U[i] - a["y"]))
            if abs(U[e] - a["y"]) < .3:
                for p, q in S.treppenloch(s):
                    if not _getrennt(a["form"], [S.P(s, p, S.hin(s) - 5.2), S.P(s, q, S.hin(s) - 5.2), S.P(s, q, S.hin(s)), S.P(s, p, S.hin(s))]): fehler.append(("Treppe", a["name"], s, round(a["y"], 2)))
        for s, u, d, bu, bd, oben in S.STUETZEN:
            if oben > a["y"] + 1 and a["name"][:6] not in ("Kabine", "Mixed ") and not _getrennt(a["form"], [S.P(s, u - bu, d - bd), S.P(s, u + bu, d - bd), S.P(s, u + bu, d + bd), S.P(s, u - bu, d + bd)], .3): fehler.append(("Stütze", a["name"], s, round(u, 1), d, round(a["y"], 2)))
    print("Überschneidungen:", len(fehler)); [print("  ", f) for f in fehler]; f = wege(); print("Räume ohne Weg:", len(f)); [print("  ", q) for q in f]
