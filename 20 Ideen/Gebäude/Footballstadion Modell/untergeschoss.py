"""Untergeschoss: Spielertunnel, Zufahrt aufs Feld, Umkleiden und alle Räume hinter den Kulissen. Wird von stadion.py aufgerufen, das die Maße und Werkzeuge mitgibt.

Alles liegt auf Höhe des Rasens unter den Rängen und dem unteren Umlauf. Von innen nach außen: Ring A (Teams), Spielerflur, die beiden Linsen B unter den
Längsseiten (Umkleiden, Presse), Ringflur, Ring C (Küche, Personal, Lager), Ringstraße für Lastwagen, Ring D (Technik, Aufzüge, Fahrzeuge).
Winkel in Grad wie beim Stadion: 0 = Logenseite, 90 = Heimseite, 180 = Videowand, 270 = Gastseite.
"""
import math, random
import form, umlaeufe

PI = math.pi
# ---------------------------------------------------------------- MASSE
RING_A, FLUR_A = (8.6, 22.0), 26.2          # Tiefe hinter der ersten Reihe
LINSE, RING_C, STRASSE, RING_D = 88.0, (92.0, 113.0), (113.0, 119.6), 133.0      # Radius vom Mittelpunkt
HOCH = dict(A=4.2, B=4.4, C=4.6, D=5.2, flur=3.5, strasse=5.2)                   # lichte Höhen
TUNNEL_BREIT, GANG_BREIT = 5.5, 3.4
SCHNITT_REIHEN = dict(heim=7, gast=7, zufahrt=9)      # so viele Reihen schneidet jede Öffnung ein
DURCHLASS = dict(heim=3.5, gast=3.5, zufahrt=4.5)     # lichte Höhe
HOF = (163.0, 216.5)                        # Betriebshof: hier reicht die Straße bis zur Außenwand
TV, RAMPSE = (164.0, 187.0), (195.6, 214.0)
RAMPE = (205.0, 7.5, .08)                   # Richtung, Breite, Steigung
LIFTE = (8, 14, 22, 28, 32, 40, 44, 50, 58, 64)       # dieselben Aufzüge wie in den Umläufen, bis hier unten verlängert
TREPPEN = (12, 24, 30, 48, 60)
FARBEN = dict(r_team=(.52, .72, .62), r_gast=(.80, .60, .52), r_medien=(.74, .64, .82), r_medizin=(.62, .80, .84), r_kueche=(.92, .72, .48), r_lager=(.80, .74, .60), r_technik=(.66, .70, .74), r_personal=(.90, .84, .56), r_sicher=(.58, .66, .84), r_buero=(.86, .80, .74), r_verkehr=(.56, .57, .58),
              flur=(.70, .71, .70), wasser=(.20, .62, .78), turf=(.27, .52, .22), rampe=(.40, .41, .42), rampenwand=(.72, .70, .66), karton=(.70, .54, .36), fliese=(.88, .92, .92), r_bildschirm=(.16, .42, .60))
GRUPPEN = (("team", "Heim und Team"), ("gast", "Gast"), ("medien", "Presse und Fernsehen"), ("medizin", "Medizin"), ("kueche", "Küche"), ("lager", "Lager"), ("technik", "Technik"), ("personal", "Personal"), ("sicher", "Sicherheit"), ("buero", "Verwaltung und Gäste"), ("verkehr", "Fahrzeuge"))

# Räume: Name, Wunschbreite, Art, Gruppe. Die Breiten werden so gestreckt, dass jeder Abschnitt genau voll wird.
A = dict(
    heim=(("Tunnelclub", 18, "lounge", "buero"), ("Trainer Heim", 13, "trainer", "team"), ("Cheftrainer Heim", 7, "buero", "team"), ("Behandlung Heim", 17, "behandlung", "medizin"), ("Röntgen", 7, "roentgen", "medizin"), ("Wasserbecken", 12, "becken", "medizin"), ("Taktikraum Heim", 13, "saal", "team"), ("Ausrüstung Heim", 18, "ausruestung", "team"), ("Wäscherei", 11, "waescherei", "team"),
          ("Cheerleader", 13, "garderobe", "team"), ("Maskottchen", 7, "garderobe", "team"), ("Ballkinder", 7, "warte", "personal"), ("Kette und Tafeln", 6, "spinde", "personal"), ("Rasenpflege", 17, "rasen", "lager"), ("Feldgeräte", 12, "lager", "lager")),
    gast=(("Rettungswagen", 11, "rettung", "medizin"), ("Bühnenteile", 15, "lager", "lager"), ("Künstlergarderoben", 15, "garderobe", "buero"), ("Schiedsrichter", 12, "spinde", "personal"), ("Schiedsrichterinnen", 7, "spinde", "personal"), ("Videobeweis", 7, "leitstelle", "personal"), ("Dopingkontrolle", 8, "arzt", "medizin"), ("Ausrüstung Gast", 14, "ausruestung", "gast"), ("Taktikraum Gast", 12, "saal", "gast"), ("Behandlung Gast", 15, "behandlung", "medizin"), ("Cheftrainer Gast", 7, "buero", "gast"), ("Trainer Gast", 13, "trainer", "gast"), ("Gehirnerschütterung", 7, "arzt", "medizin")),
    loge=(("Fotografen", 11, "presse", "medien"), ("Interviews", 9, "studio", "medien"), ("Pressekonferenz", 18, "podium", "medien"), ("Familien Gast", 12, "warte", "gast"), ("Club am Feld", 34, "lounge", "buero"), ("Ehrengäste", 14, "lounge", "buero"), ("Kinderbetreuung Teams", 8, "warte", "team"), ("Familien Heim", 14, "warte", "team"), ("Spielerrat", 8, "buero", "team")))
B = dict(heim1=(("Duschen Heim", 11, "dusche", "team"), ("Umkleide Heim", 31, "umkleide", "team")), heim2=(("Aufwärmhalle", 27, "halle", "team"), ("Kraftraum", 14, "kraft", "team")),
         gast1=(("Pressestelle", 12, "buero", "medien"), ("Pressezentrum", 29, "presse", "medien")), gast2=(("Umkleide Gast", 31, "umkleide", "gast"), ("Duschen Gast", 11, "dusche", "gast")))
C = ((("Fernsehstudio", 16, "studio", "medien"), ("Bildregie Videowand", 14, "leitstelle", "medien"), ("Tonregie", 8, "leitstelle", "medien"), ("Rechenzentrum", 14, "server", "technik"), ("Empfang Teams", 9, "warte", "team")),
     (("Spielerrestaurant", 26, "mensa", "team"), ("Teamküche", 12, "kueche", "kueche"), ("Zeugwart", 10, "werkstatt", "team"), ("Videoanalyse", 9, "leitstelle", "team")),
     (("Personalrestaurant", 26, "mensa", "personal"), ("Umkleide Damen", 13, "spinde", "personal"), ("Umkleide Herren", 13, "spinde", "personal"), ("Schichtleitung", 6, "buero", "personal")),
     (("Lager Fanshops", 24, "lager", "lager"), ("Dienstkleidung", 10, "ausruestung", "personal"), ("Reinigung", 12, "waescherei", "personal")), (("Werkstatt", 20, "werkstatt", "technik"),),
     (("Warenannahme", 8, "buero", "lager"), ("Kühlraum", 11, "kuehl", "kueche"), ("Tiefkühlraum", 9, "kuehl", "kueche"), ("Trockenlager", 13, "lager", "kueche")),
     (("Hauptküche", 36, "kueche", "kueche"), ("Spülküche", 9, "spuel", "kueche"), ("Küchenleitung", 6, "buero", "kueche")), (("Getränkelager", 15, "fass", "kueche"), ("Bäckerei", 11, "kueche", "kueche"), ("Ordnerzentrale", 14, "saal", "sicher"), ("Einsatzzentrale", 17, "leitstelle", "sicher")),
     (("Polizeiwache", 11, "buero", "sicher"), ("Arrestzellen", 11, "zellen", "sicher"), ("Sanitätszentrum", 22, "sanitaet", "medizin"), ("Ruheraum Personal", 8, "warte", "personal"), ("Akkreditierung", 9, "buero", "medien")),
     (("Geldzählraum", 8, "tresor", "sicher"), ("Buchhaltung", 10, "buero", "buero"), ("Geschäftsstelle", 26, "buero", "buero"), ("Sitzungssaal", 14, "sitzung", "buero"), ("Stadionleitung", 9, "buero", "buero"), ("Gebetsraum", 8, "still", "personal")))
D = ((("Mannschaftsbusse Heim", 34, "bus", "verkehr"),), (("Trafostation Süd", 14, "trafo", "technik"),), (("Lüftung Süd", 20, "lueftung", "technik"), ("Kältezentrale", 22, "kaelte", "technik"), ("Heizzentrale", 22, "heizung", "technik"), ("Rasenheizung", 20, "heizung", "technik")), (("Notstrom Süd", 14, "notstrom", "technik"),), (("Stuhllager", 14, "lager", "lager"), ("Veranstaltungslager", 23, "lager", "lager")), (("Batterieraum", 14, "akku", "technik"),), (("Fernsehtechnik", 14, "server", "medien"),),
     (("Müll und Recycling", 22, "muell", "lager"), ("Leergut", 15, "fass", "lager")), (("Putzmaschinen", 14, "rasen", "lager"),), (("Löschwasser", 24, "wasser", "technik"), ("Sprinklerzentrale", 14, "heizung", "technik"), ("Lüftung Nord", 22, "lueftung", "technik"), ("Kältezentrale Nord", 24, "kaelte", "technik")), (("Trafostation Nord", 14, "trafo", "technik"),), (("Mannschaftsbusse Gast", 37, "bus", "verkehr"),),
     (("Notstrom Ost", 14, "notstrom", "technik"), ("Regenwasser", 24, "wasser", "technik"), ("Lüftung Ost", 20, "lueftung", "technik"), ("Hausanschlüsse", 12, "trafo", "technik"), ("Tiefgarage Ehrengäste", 30, "auto", "verkehr"), ("Parkplätze Spieler", 30, "auto", "verkehr"), ("Elektrokarren", 16, "karren", "verkehr"), ("Archiv", 14, "lager", "buero"), ("Winterdienst", 18, "rasen", "lager")))

RAEUME, OEFFNUNG, GAENGE, SAEULEN, LOECHER, PLAN = [], {}, [], [], [], {}
ABGEFANGEN = [0]
RING_KERN = STRASSE[1]


def vorbereiten(S):
    """Lage der drei Öffnungen in der Tribüne; stadion.py lässt dort die Reihen weg. Ränder als Funktion der Tiefe, damit die Breite gleich bleibt."""
    g = S.blockgrenzen(0); g_ = lambda x, z: min((q for q in g if (S.P(q, 0)[1] > 0) == (z > 0)), key=lambda q: abs(S.P(q, 0)[0] - x)); h = S.GANG / 2; b = TUNNEL_BREIT
    a = g_(40.4, 1); OEFFNUNG["heim"] = (lambda d: a + h / S.radius(a, d), lambda d: a + (h + b) / S.radius(a, d))
    c = g_(40.4, -1); OEFFNUNG["gast"] = (lambda d: c - (h + b) / S.radius(c, d), lambda d: c - h / S.radius(c, d))
    e = min((q for q in g if q > PI + .01)); i = min(q for q in g if q > e + .01); OEFFNUNG["zufahrt"] = (lambda d: e + h / S.radius(e + .01, d), lambda d: i - h / S.radius(e + .01, d))


def ohne_tunnel(S, l, i):
    """Teile einer Reihe ohne die Öffnungen der Tunnel."""
    for n, (p0, p1) in OEFFNUNG.items():
        if i >= SCHNITT_REIHEN[n]: continue
        a, b = p0(i * S.REIHE) - 1e-4, p1(i * S.REIHE); o = []
        for p, q in l: o += [(u, v) for u, v in ((p, min(q, a)), (max(p, b), q)) if v - u > 2e-3] if p < b and q > a else [(p, q)]
        l = o
    return l


def r_tief(t, d):
    """Radius, bei dem die Linie in der Tiefe d die Richtung t (Grad) vom Mittelpunkt aus schneidet."""
    t = math.radians(t); a, b = t - 1.2, t + 1.2
    for _ in range(40):
        m = (a + b) / 2; x, z = S.P(m, d); a, b = (m, b) if math.remainder(form.richtung(x, z) - t, 2 * PI) < 0 else (a, m)
    return form.radius(x, z)


grad = lambda x, z: math.degrees(form.richtung(x, z)) % 360
breite = lambda t, r, b: math.degrees(b / 2 / form.mass(math.radians(t), r))      # halbe Breite b beim Radius r in Grad
Y = .02


def bauen(S_):
    global S, v4, kiste, BOGEN, RAMPSE; S, v4, kiste = S_, S_.viereck, umlaeufe.kiste
    if form.OVAL: z = zufahrt_grad(); RAMPSE = (z + breite(z, RING_C[1], 7.2) + .8, RAMPSE[1])
    # Bogenlänge auf der Mittellinie des Rings A
    n = 3600; BOGEN = [0.0]
    for i in range(n): BOGEN.append(BOGEN[-1] + math.dist(S.P(2 * PI * i / n, 15), S.P(2 * PI * (i + 1) / n, 15)))
    saeulen(); fluegel = {n: [w(15.0) for w in OEFFNUNG[n]] for n in OEFFNUNG}; mitte = {n: grad(*S.P((OEFFNUNG[n][0](24) + OEFFNUNG[n][1](24)) / 2, 24)) for n in OEFFNUNG}; PLAN["mitte"] = mitte
    f = fluegel; u = 2 * PI
    abschnitt_a(A["heim"], f["heim"][1], f["zufahrt"][0], glas=True); abschnitt_a(A["gast"], f["zufahrt"][1], f["gast"][0]); abschnitt_a(A["loge"], f["gast"][1], f["heim"][0] + u)
    tH, tG = mitte["heim"], mitte["gast"]; q = lambda r, t, b=GANG_BREIT: breite(t, r, b); TB = TUNNEL_BREIT
    innen = lambda t: r_tief(t, FLUR_A)
    zone("B", B["heim1"], tH + q(80, tH, TB), 90 - q(80, 90), innen, LINSE); zone("B", B["heim2"], 90 + q(80, 90), 122, innen, LINSE); zone("B", B["gast1"], 238, 270 - q(80, 270), innen, LINSE); zone("B", B["gast2"], 270 + q(80, 270), tG - q(80, tG, TB), innen, LINSE)
    gaenge = [22, tH, 90, 122, 150, None, 238, 270, tG, 338]; PLAN["gaenge"] = [g for g in gaenge if g is not None]; r0, r1 = RING_C; p = lambda g: q(100, g, TB if g in (tH, tG) else GANG_BREIT); fest = lambda t: (lambda _: t)
    grenzen = [(22 + p(22), tH - p(tH)), (tH + p(tH), 90 - p(90)), (90 + p(90), 122 - p(122)), (122 + p(122), 150 - p(150)), (150 + p(150), HOF[0]), (HOF[1] - 1.5, 238 - p(238)), (238 + p(238), 270 - p(270)), (270 + p(270), tG - p(tG)), (tG + p(tG), 338 - p(338)), (338 + p(338), 382 - p(22))]
    for l, (a, b) in zip(C, grenzen): zone("C", l, a, b, fest(r0), r1)
    kerne = sorted([(5 * k, 1.75, "lift", k) for k in LIFTE if not HOF[0] < 5 * k < HOF[1]] + [(5 * k, 2.35, "treppe", k) for k in TREPPEN]); luecken = []
    kerne = [(t, w * RING_KERN / form.mass(math.radians(t), RING_KERN), art, k) for t, w, art, k in kerne]
    for (a, wa, *_), (b, wb, *_) in zip(kerne, kerne[1:] + [(kerne[0][0] + 360, kerne[0][1])]):
        a += wa; b -= wb
        if a < HOF[0] < b: continue
        luecken.append((a, b))
    for l, (a, b) in zip(D, luecken): zone("D", l, a, b, fest(STRASSE[1]), RING_D)
    assert len(luecken) == len(D), luecken
    for t, w, art, k in kerne: kern(t, w, art, k)
    schacht(40); verkehr(mitte); tunnel(mitte); rampe(); hof(); leute()


def f_bei(l):
    l %= BOGEN[-1]; a, b = 0, len(BOGEN) - 1
    while b - a > 1: m = (a + b) // 2; a, b = (m, b) if BOGEN[m] <= l else (a, m)
    return 2 * PI * (a + (l - BOGEN[a]) / (BOGEN[b] - BOGEN[a])) / (len(BOGEN) - 1)


def laenge(f): i = f / 2 / PI * (len(BOGEN) - 1); k = int(i // (len(BOGEN) - 1)); i -= k * (len(BOGEN) - 1); j = int(i); return k * BOGEN[-1] + BOGEN[j] + (BOGEN[j + 1] - BOGEN[j]) * (i - j)


def abschnitt_a(liste, f0, f1, glas=False):
    a, b = laenge(f0) + .15, laenge(f1) - .15; k = (b - a) / sum(r[1] for r in liste); M = lambda s, q: S.P(f_bei(s), RING_A[0] + (RING_A[1] - RING_A[0]) * q)
    for i, (name, w, art, gr) in enumerate(liste): raum("A", name, art, gr, M, a + .08, a + w * k - .08, glas=glas and i == 0); a += w * k


def zone(ring, liste, a, b, ri, ro):
    k = (b - a) / sum(r[1] for r in liste); e = math.degrees(.08 / ro); M = lambda s, q: umlaeufe.pol(math.radians(s), ri(s) + (ro - ri(s)) * q, 0)[::2]
    for name, w, art, gr in liste: raum(ring, name, art, gr, M, a + e, a + w * k - e); a += w * k


def saeulen():
    """Stützen der Tribüne und der Umläufe laufen bis hier herunter. Wo sie in Fluren, Straße oder Hof stünden, müssen Träger sie abfangen."""
    for k in range(S.BINDER):
        t = S.feld(k + .5); f = S.winkel(t); T = S.tief(f); l = [S.P(f, i * S.REIHE) for i in S.STUETZEN if i * S.REIHE < T - 5] + [umlaeufe.pol(t, 121.4, 0)[::2]] + ([umlaeufe.pol(t, 128.1, 0)[::2]] if k not in (71, 0) else [])
        SAEULEN.extend(l)


def raum(ring, name, art, gruppe, M, s0, s1, glas=False):
    n = max(2, math.ceil(math.dist(M(s0, .5), M(s1, .5)) / 3)); s = [s0 + (s1 - s0) * i / n for i in range(n + 1)]; h = HOCH[ring]; farbe = "r_" + gruppe
    x, z = M((s0 + s1) / 2, 0); X, Z_ = M((s0 + s1) / 2, 1); l = math.dist((x, z), (X, Z_)); e = ((X - x) / l, (Z_ - z) / l); o = S.rahmen_ort((x, z), (-e[1], e[0]), e); lok = lambda p: ((p[0] - x) * -e[1] + (p[1] - z) * e[0], (p[0] - x) * e[0] + (p[1] - z) * e[1])
    innen, aussen = [M(t, 0) for t in s], [M(t, 1) for t in s]; poly = innen + aussen[::-1]; fl = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))) / 2
    ecken = [lok(M(t, q)) for t in (s0, s1) for q in (0, 1)]; b = min(abs(p[0]) for p in ecken) - .1; n0, n1 = max(lok(p)[1] for p in innen) + .1, min(lok(p)[1] for p in aussen) - .1; ht = lambda p, y: (p[0], y, p[1])
    offen = art in ("bus", "auto", "karren"); boden = {"halle": "turf", "umkleide": "flur", "dusche": "fliese", "lounge": "holz", "becken": "fliese", "kueche": "fliese", "spuel": "fliese"}.get(art, farbe)
    for i in range(n): v4(boden, ht(innen[i], Y), ht(innen[i + 1], Y), ht(aussen[i + 1], Y), ht(aussen[i], Y)); v4("decke", ht(innen[i], h), ht(innen[i + 1], h), ht(aussen[i + 1], h), ht(aussen[i], h))
    tuerseite = 1 if ring == "A" else 0; nicht = ("" if not offen else "vorn")
    for q, kante in ((0, innen), (1, aussen)):
        if offen and q == 0: continue
        front = q == tuerseite; c = "glas" if front and art in ("kraft", "lounge", "mensa", "halle") else "decke"
        for p, r in zip(kante, kante[1:]): v4(c, ht(p, Y), ht(r, Y), ht(r, h), ht(p, h))
        if front or ring == "B" or (ring == "C" and gruppe in ("kueche", "lager", "medien", "technik")):      # Türen, am Flur mit Farbstreifen und Schild
            m = lok(kante[len(kante) // 2])[1] if n % 2 == 0 else (lok(kante[n // 2])[1] + lok(kante[n // 2 + 1])[1]) / 2; r = 1 if q else -1; breit = 1.4 if gruppe in ("kueche", "lager", "technik", "medizin") else .95; breit = min(breit, b - .2); hoch = 2.9 if q != tuerseite and ring == "C" else 2.2
            for w in (-1, 1): y = m + w * .05; v4("holz" if gruppe in ("buero", "team", "gast", "medien") else "metall", o(-breit, y, Y), o(breit, y, Y), o(breit, y, hoch), o(-breit, y, hoch)); v4("s_grau", o(-.02, y + w * .01, Y), o(.02, y + w * .01, Y), o(.02, y + w * .01, hoch), o(-.02, y + w * .01, hoch))
            for p, t in zip(kante, kante[1:]): e_ = (e[0] * r * .04, e[1] * r * .04); v4(farbe, *((c_[0] + e_[0], y, c_[1] + e_[1]) for c_, y in ((p, 2.35), (t, 2.35), (t, 3.0), (p, 3.0))))
            a, c_, y = o(0, m + r * .12, 2.68)[0], o(0, m + r * .12, 0)[2], 2.68; umlaeufe.SCHILDER.append((a, y, c_, math.atan2(e[1], e[0]), min(2 * b - .3, .42 * len(name) + .8), .6, name, r))
    for t in (s0, s1):
        p, q = M(t, 0), M(t, 1); c = "glas" if glas and t == s0 else "decke"; v4(c, ht(p, Y), ht(q, Y), ht(q, h), ht(p, h))
    # Lichtbänder
    for u in ([0] if b < 5 else [-b / 2, b / 2]): v4("licht", o(u - .12, n0 + 1, h - .02), o(u + .12, n0 + 1, h - .02), o(u + .12, n1 - 1, h - .02), o(u - .12, n1 - 1, h - .02))
    T = n1 - n0; nn = (lambda v: n0 + v) if tuerseite == 0 else (lambda v: n1 - v); st = [(q[0], (q[1] - n0) if tuerseite == 0 else (n1 - q[1])) for q in map(lok, SAEULEN) if abs(q[0]) < b + .6 and n0 - .6 < q[1] < n1 + .6]
    if art == "bus": st = [q for q in st if q[1] > 4]          # vor der Haltebucht werden die Stützen abgefangen
    for u, v in st: S.quader("rahmen", o, u - .45, u + .45, *sorted((nn(v - .45), nn(v + .45))), Y, h)
    R = dict(name=name, art=art, gruppe=gruppe, ring=ring, flaeche=fl, b=b, T=T, o=o, nn=nn, hoch=h, poly=poly, st=st, n=0, winkel=math.atan2(e[1], e[0])); RAEUME.append(R); EINRICHTEN[art](Moebel(R))


class Moebel:
    """Einrichten im Achsenkreuz des Raums: Tür bei v = 0 in der Mitte, u quer von -b bis b, v in den Raum hinein bis T. Wo eine Stütze steht, bleibt das Stück weg."""
    def __init__(s, R): s.R, s.b, s.T, s.h, s.g = R, R["b"], R["T"], R["hoch"], R["gruppe"]
    def frei(s, u0, u1, v0, v1): return u0 >= -s.b - .01 and u1 <= s.b + .01 and v0 >= -.01 and v1 <= s.T + .01 and not any(u0 - .5 < u < u1 + .5 and v0 - .5 < v < v1 + .5 for u, v in s.R["st"])
    def k(s, c, u0, u1, v0, v1, y0, y1): a, b = sorted((s.R["nn"](v0), s.R["nn"](v1))); kiste(c, s.R["o"], u0, u1, a, b, Y + y0, Y + y1)
    def s_(s, u0, u1, v0, v1, *teile):
        """Ein Möbel aus mehreren Kästen: (Farbe, u0, u1, v0, v1, y0, y1), Maße ab der Ecke (u0, v0)."""
        if not s.frei(u0, u1, v0, v1): return 0
        for c, a, b, p, q, y0, y1 in teile: s.k(c, u0 + a, u0 + b, v0 + p, v0 + q, y0, y1)
        return 1
    def q(s, c, *p): v4(c, *(s.R["o"](u, s.R["nn"](v), Y + y) for u, v, y in p))
    def raster(s, w, t, du, dv, v0=1.6, v1=None, rand=.4, mitte=0):
        """Ecken eines Rasters von Möbeln der Größe w × t mit Abständen; mitte = Breite eines freien Mittelgangs."""
        v1 = s.T - rand if v1 is None else v1; o = []; halb = s.b - rand; v = v0
        while v + t <= v1 + 1e-6:
            for a, b in (((mitte / 2, halb), (-halb, -mitte / 2)) if mitte else ((-halb, halb),)):
                k = int((b - a + du) / (w + du)); eng = any(v - .5 < q < v + t + .5 and a - .5 < p < b + .5 for p, q in s.R["st"]); u = a + (0 if mitte or eng else (b - a - k * (w + du) + du) / 2)
                while u + w <= b + 1e-6:            # an einer Stütze rückt das nächste Stück weiter
                    if s.frei(u, u + w, v, v + t): o.append((u, v)); u += w + du
                    else: u += .1
            v += t + dv
        return o
    def wand(s, w, t, abstand=0, tuer=1.5):
        """Plätze ringsum an der Wand: (u, v, Richtung in den Raum)."""
        o = []; k = int(2 * (s.b - t) / w); o += [(-k * w / 2 + (i + .5) * w, s.T, 0) for i in range(k)]; k = int((s.T - 2 * t) / w); a = (s.T - k * w) / 2; o += [(r * s.b, a + (i + .5) * w, r) for i in range(k) for r in (-1, 1)]
        k = int((s.b - t - tuer) / w); return o + [(r * (tuer + (i + .5) * w), 0, 2) for i in range(k) for r in (-1, 1)]


# ---------------------------------------------------------------- Einrichtung
def umkleide(m):
    ziel = 80 if m.g == "team" else 70; w, t = (1.07 if ziel == 80 else .92), .75; farbe = "s_heim" if m.g == "team" else "s_gast"; n = 0
    def an(u, v, r, c, a, b, p, q, y0, y1):        # a, b längs der Wand, p, q von der Wand weg
        if r == 0: m.k(c, u + a, u + b, v - q, v - p, y0, y1)
        elif r == 2: m.k(c, u + a, u + b, v + p, v + q, y0, y1)
        else: x = sorted((u - r * p, u - r * q)); m.k(c, *x, v + a, v + b, y0, y1)
    plaetze = m.wand(w, t); k = int((m.T - 4.4) / w); v0 = (m.T - k * w) / 2          # der Rest steht als zwei Doppelreihen Rücken an Rücken im Raum
    plaetze += [(i * m.b * .56, v0 + (j + .5) * w, r, 1) for i in (-1, 1) for j in range(k) for r in (-1, 1)]
    for u, v, r, *frei in plaetze:
        if n >= ziel: break
        x0, x1, v0, v1 = (u - w / 2, u + w / 2, v - t, v) if r == 0 else (u - w / 2, u + w / 2, v, v + t) if r == 2 else (*sorted((u, u - r * t)), v - w / 2, v + w / 2)
        if not m.frei(x0, x1, v0, v1): continue
        n += 1; h = w / 2
        for a in (-h, h - .05): an(u, v, r, "holz", a, a + .05, .02, t, 0, 2.3)
        an(u, v, r, "moebel", -h, h, .02, .06, 0, 2.3); an(u, v, r, "holz", -h, h, .02, t - .1, 1.75, 1.8); an(u, v, r, "polster" if m.g == "team" else "s_gast", -h + .08, h - .08, .1, t + .05, .3, .48); an(u, v, r, farbe, -.26, .26, .12, .22, .85, 1.55); an(u, v, r, "s_weiss", -.12, .12, .1, .24, 1.0, 1.4); an(u, v, r, "s_weiss", -.14, .14, .2, .48, 1.8, 2.06); an(u, v, r, "licht", -h, h, .06, .12, 2.26, 2.3)
    m.R["n"] = n
    # Football als Zeichen im Teppich, darüber ein Lichtring
    e = lambda c, a, b, y, k=1: [m.q(c, *((x * math.cos(t) * k, m.T / 2 + z * math.sin(t) * k, y) for x, z, t in ((a, b, p), (a, b, q), (0, 0, q), (0, 0, p)))) for p, q in ((2 * PI * i / 32, 2 * PI * (i + 1) / 32) for i in range(32))]
    e("s_weiss", 3.6, 1.95, .02); e(farbe, 3.4, 1.75, .03); m.q("s_weiss", (-1.4, m.T / 2 - .07, .04), (1.4, m.T / 2 - .07, .04), (1.4, m.T / 2 + .07, .04), (-1.4, m.T / 2 + .07, .04))
    for i in range(-3, 4): m.q("s_weiss", (i * .4 - .05, m.T / 2 - .4, .045), (i * .4 + .05, m.T / 2 - .4, .045), (i * .4 + .05, m.T / 2 + .4, .045), (i * .4 - .05, m.T / 2 + .4, .045))
    for i in range(48): p, q = 2 * PI * i / 48, 2 * PI * (i + 1) / 48; m.q("licht", *((x * math.cos(t), m.T / 2 + z * math.sin(t), m.h - .1) for x, z, t in ((6.2, 4, p), (6.2, 4, q), (5.8, 3.7, q), (5.8, 3.7, p))))
    b = 4.6; [m.q(farbe, (x0, v0, .015), (x1, v0, .015), (x1, v1, .015), (x0, v1, .015)) for x0, x1, v0, v1 in ((-b, b, 1.2, 1.5), (-b, b, m.T - 1.7, m.T - 1.4), (-b, -b + .3, 1.2, m.T - 1.4), (b - .3, b, 1.2, m.T - 1.4))]


def dusche(m):
    n = 0; t = m.T
    for u, v in m.raster(1.05, 1.25, 0, 1.5, 2.2, t - .2, .1):
        if n >= 20: break
        n += m.s_(u, u + 1.05, v, v + 1.25, ("glas", 0, .04, 0, 1.25, 0, 2.1), ("glas", 1.01, 1.05, 0, 1.25, 0, 2.1), ("r_wc", 0, 1.05, 1.18, 1.25, 0, 2.3), ("s_metall", .45, .6, .95, 1.18, 2.1, 2.16))
    m.R["n"] = n
    for r in (-1, 1): m.s_(*sorted((r * 1.6, r * (m.b - .2))), .1, .65, ("s_weiss", 0, m.b - 1.8, 0, .55, .75, .9), ("licht", 0, m.b - 1.8, 0, .04, 1.2, 2.0))


def spinde(m):
    for u, v, r in m.wand(.6, .5):
        a = (u - .29, u + .29, v - .5, v) if r == 0 else (u - .29, u + .29, v, v + .5) if r == 2 else (*sorted((u, u - r * .5)), v - .29, v + .29)
        if m.frei(*a): m.k("r_wc" if m.g != "gast" else "s_gast", *a, .1, 2.0); m.R["n"] += 1
    for u, v in m.raster(2.0, .45, 1.2, 1.6, 2, m.T - 1.4, 1.2): m.s_(u, u + 2, v, v + .45, ("holz", 0, 2, 0, .45, .4, .46), ("s_metall", .2, .3, .05, .4, 0, .4), ("s_metall", 1.7, 1.8, .05, .4, 0, .4))


def tischplatz(m, u, v, w=1.6, schirm=True, stuhl=1):
    m.s_(u, u + w, v, v + 1.5, ("holz", 0, w, .7, 1.4, .7, .75), ("metall", .05, .12, .75, 1.35, 0, .7), ("metall", w - .12, w - .05, .75, 1.35, 0, .7), ("polster", w / 2 - .24, w / 2 + .24, .1, .58, .1, .48), ("polster", w / 2 - .24, w / 2 + .24, .05, .12, .48, .95), *((("s_schwarz", w / 2 - .3, w / 2 + .3, 1.22, 1.26, .85, 1.2), ("r_bildschirm", w / 2 - .27, w / 2 + .27, 1.2, 1.22, .88, 1.17)) if schirm else ()))


def buero(m):
    for u, v in m.raster(1.6, 1.5, .5, .8, 1.8, m.T - 1): tischplatz(m, u, v)
    m.s_(-m.b + .2, m.b - .2, m.T - .5, m.T - .05, ("moebel", 0, 2 * m.b - .4, 0, .45, 0, 2.0))


def trainer(m):
    for u, v in m.raster(1.6, 1.5, .5, .9, 1.8, m.T * .55): tischplatz(m, u, v)
    for i in range(int((2 * m.b - .4) / .9)): u = -m.b + .2 + i * .9; m.s_(u, u + .86, m.T - .8, m.T, ("holz", 0, .05, 0, .8, 0, 2.2), ("moebel", 0, .86, .75, .8, 0, 2.2), ("polster", .05, .86, 0, .7, .3, .46), ("s_heim" if m.g == "team" else "s_gast", .2, .66, .6, .7, .9, 1.5))
    m.s_(-m.b + .1, -m.b + .25, 1, m.T * .5, ("s_weiss", 0, .1, 0, m.T * .5 - 1, .9, 2.1))


def saal(m):
    m.k("s_schwarz", -min(m.b - .5, 3), min(m.b - .5, 3), m.T - .12, m.T - .05, 1.1, 3.4); w = min(m.b - .5, 3) - .1; m.k("r_bildschirm", -w, w, m.T - .15, m.T - .12, 1.2, 3.3); m.s_(-.5, .5, m.T - 2.2, m.T - 1.6, ("holz", 0, 1, 0, .6, 0, 1.1))
    for u, v in m.raster(.6, .9, .12, .25, 1.8, m.T - 3, mitte=1.4): m.R["n"] += m.s_(u, u + .6, v, v + .9, ("polster", .04, .56, .15, .65, .2, .46), ("polster", .04, .56, .08, .16, .46, .95), ("s_grau", .25, .35, .3, .4, 0, .2))


def podium(m):
    saal(m); w = min(m.b - 1, 4); m.k("moebel", -w - .5, w + .5, m.T - 2.6, m.T - .1, 0, .35); m.k("holz", -w + 1, w - 1, m.T - 1.7, m.T - 1.1, .35, 1.1); m.k("s_heim", -w, w, m.T - .3, m.T - .2, .6, 3.0)
    for i in range(5): u = -1.6 + i * .8; m.k("s_schwarz", u - .02, u + .02, m.T - 1.7, m.T - 1.66, 1.1, 1.4); m.k("s_weiss", -w + .3 + i * w * .42, -w + 1.1 + i * w * .42, m.T - .33, m.T - .3, 2.2, 2.6)
    for r in (-1, 1): m.s_(r * 2 - .3, r * 2 + .3, .6, 1.2, ("s_schwarz", .25, .35, .25, .35, 0, 1.4), ("s_schwarz", .1, .5, .05, .6, 1.4, 1.75))


def presse(m):
    for u, v in m.raster(1.2, 1.5, .02, .7, 1.8, m.T - .8, .8, mitte=1.6): n = m.frei(u, u + 1.2, v, v + 1.5); tischplatz(m, u, v, 1.2); m.R["n"] += n
    for x in (-m.b / 2, m.b / 2): m.k("r_bildschirm", x - 1, x + 1, m.T - .1, m.T - .06, 1.9, 3.0)


def behandlung(m):
    for u, v in m.raster(.8, 2.0, 1.5, 1.3, 1.8, m.T - 1.2): m.R["n"] += m.s_(u, u + .8, v, v + 2, ("polster" if m.g != "gast" else "s_gast", 0, .8, 0, 2, .62, .75), ("s_metall", .1, .7, .3, 1.7, .1, .62), ("s_weiss", .15, .65, 1.6, 1.98, .75, .85))
    m.s_(-m.b + .1, m.b - .1, m.T - .6, m.T, ("s_weiss", 0, 2 * m.b - .2, 0, .6, 0, .9), ("s_weiss", 0, 2 * m.b - .2, .25, .6, 1.5, 2.2), ("r_wc", 0, 2 * m.b - .2, 0, .6, .9, .94))


def arzt(m): m.s_(-m.b + .5, -m.b + 1.3, 3, 5, ("polster", 0, .8, 0, 2, .6, .75), ("s_metall", .1, .7, .3, 1.7, 0, .6)); tischplatz(m, m.b - 2.2, 3); m.s_(-m.b + .1, m.b - .1, m.T - .5, m.T, ("s_weiss", 0, 2 * m.b - .2, 0, .5, 0, 2.1)); m.s_(m.b - 1.4, m.b - .2, 6.5, 8.5, ("s_weiss", 0, .1, 0, 2, 0, 2.2), ("s_weiss", 0, 1.2, 0, .1, 0, 2.2))


def roentgen(m): m.s_(-1.1, 1.1, 6, 8.4, ("s_weiss", .3, 1.9, 0, 2.4, .7, .85), ("s_metall", .8, 1.4, .8, 1.6, 0, .7), ("s_metall", 2.0, 2.2, 1, 1.4, 0, 2.6), ("s_metall", .8, 2.2, 1, 1.4, 2.5, 2.7), ("s_weiss", .8, 1.4, .9, 1.5, 1.8, 2.5)); m.k("glas", -m.b, m.b, 3.6, 3.68, 1, 2.6); m.k("s_grau", -m.b, m.b, 3.6, 3.68, 0, 1); tischplatz(m, -m.b + .4, 1.6)


def becken(m):
    for u, v, w, t in ((-m.b + .6, 2.6, m.b - 1.2, 3.4), (.6, 2.6, m.b - 1.2, 3.4), (-m.b + .6, 7.4, 2 * m.b - 1.2, m.T - 8.4)):
        if not m.frei(u, u + w, v, v + t): t *= .5
        m.s_(u, u + w, v, v + t, ("r_wc", 0, .3, 0, t, 0, .7), ("r_wc", w - .3, w, 0, t, 0, .7), ("r_wc", 0, w, 0, .3, 0, .7), ("r_wc", 0, w, t - .3, t, 0, .7), ("wasser", .3, w - .3, .3, t - .3, 0, .58), ("s_metall", w / 2 - .3, w / 2 - .25, 0, .4, .7, 1.4), ("s_metall", w / 2 + .25, w / 2 + .3, 0, .4, .7, 1.4))


def kraft(m):
    for i, (u, v) in enumerate(m.raster(1.7, 1.9, .9, 1.2, 1.8, m.T - 1)):
        if i % 3 == 0: m.s_(u, u + 1.7, v, v + 1.9, *(("s_grau", a, a + .08, b, b + .08, 0, 2.3) for a in (.2, 1.42) for b in (.4, 1.5)), ("s_metall", 0, 1.7, .5, .54, 1.4, 1.44), ("s_schwarz", 0, .08, .3, .74, 1.2, 1.64), ("s_schwarz", 1.62, 1.7, .3, .74, 1.2, 1.64), ("polster", .7, 1.0, .5, 1.8, .3, .45))
        elif i % 3 == 1: m.s_(u, u + 1.7, v, v + 1.9, ("s_schwarz", .4, 1.3, 0, 1.9, .05, .22), ("s_grau", .4, 1.3, 1.75, 1.85, .22, 1.35), ("r_bildschirm", .6, 1.1, 1.7, 1.75, 1.1, 1.4))
        else: m.s_(u, u + 1.7, v, v + 1.9, ("s_metall", 0, 1.7, .6, 1.2, 0, .9), *(("s_schwarz", .1 + .32 * j, .32 + .32 * j, .5, 1.3, .9, 1.08) for j in range(5)))


def halle(m):
    L = min(m.b - .8, 14); n = 0
    for i in range(int(2 * L / 2.286) + 1):
        u = -L + i * 2.286; m.q("s_weiss", (u - .05, 1.2, .01), (u + .05, 1.2, .01), (u + .05, m.T - .8, .01), (u - .05, m.T - .8, .01))
    for v in (1.2, m.T - .8): m.q("s_weiss", (-L, v - .05, .012), (L, v - .05, .012), (L, v + .05, .012), (-L, v + .05, .012))
    for u in (-L * .55, 0, L * .55): m.s_(u - .6, u + .6, m.T - 3.2, m.T - 2, ("s_grau", 0, 1.2, .4, 1.2, 0, .2), ("s_heim", .35, .85, .3, .6, .3, 1.6))
    for i in range(8): u = -L * .7 + i * L * .2; m.s_(u, u + .3, 3, 3.3, ("s_orange", 0, .3, 0, .3, 0, .05), ("s_orange", .08, .22, .08, .22, .05, .4))


def regal(m, u, v, w, t, inhalt, hoch=2.4, f=3):
    c = inhalt; teile = [("s_metall", a, a + .06, 0, t, 0, hoch) for a in (0, w - .06)]
    for i in range(f): y = .15 + i * (hoch - .2) / f; teile += [("s_metall", 0, w, 0, t, y, y + .04), (c[i % len(c)], .12, w * .58, .06, t - .06, y + .04, y + .04 + (hoch - .2) / f * .62), (c[(i + 1) % len(c)], w * .62, w - .12, .06, t - .06, y + .04, y + .04 + (hoch - .2) / f * .5)]
    return m.s_(u, u + w, v, v + t, *teile)


def lager(m):
    for u, v in m.raster(2.7, 1.1, .02, 2.2, 2.4, m.T - .3, .3, mitte=2.6): m.R["n"] += regal(m, u, v, 2.7, 1.1, ("karton", "s_weiss", "karton", "polster"), min(3.6, m.h - .8))


def kuehl(m):
    for u, v in m.raster(2.2, .9, .02, 1.6, 2.2, m.T - .3, .3, mitte=1.8): regal(m, u, v, 2.2, .9, ("s_weiss", "karton", "r_essen", "gruenpflanze"), 2.4, 4)
    for u in (-m.b / 2, m.b / 2): m.k("s_metall", u - .9, u + .9, m.T - .8, m.T - .1, m.h - 1.1, m.h - .4)


def ausruestung(m):
    for u, v in m.raster(2.2, .7, .02, 1.6, 2.2, m.T - .3, .3, mitte=1.8): regal(m, u, v, 2.2, .7, ("s_heim", "s_weiss", "s_schwarz") if m.g != "gast" else ("s_gast", "s_weiss", "s_schwarz"), 2.4, 4)
    m.s_(1.6, m.b - .3, .6, 1.3, ("holz", 0, m.b - 1.9, 0, .7, 0, 1))


def waescherei(m):
    for v in (m.T - .95, m.T - 5):
        for i in range(int((2 * m.b - .6) / 1.0)): u = -m.b + .3 + i; m.s_(u, u + .95, v, v + .9, ("s_weiss", 0, .95, 0, .9, 0, 1.7), ("s_grau", .2, .75, -.03, 0, .5, 1.05), ("r_bildschirm", .55, .85, -.02, 0, 1.4, 1.55))
    for u, v in m.raster(1.2, .8, .7, 1, 2.4, m.T - 6.4): m.s_(u, u + 1.2, v, v + .8, ("s_heim", 0, 1.2, 0, .8, .25, .9), ("s_weiss", .1, 1.1, .1, .7, .9, 1.05))


def garderobe(m):
    for v in (m.T - .7, m.T - 4.4, m.T - 8.1):
        for i in range(int((2 * m.b - 1.2) / 1.3)): u = -m.b + .6 + i * 1.3; m.s_(u, u + 1.25, max(0, v - .9), v + .6, ("holz", 0, 1.25, .95, 1.45, .7, .76), ("glas", .15, 1.1, 1.42, 1.46, .95, 1.9), ("licht", .08, .15, 1.4, 1.46, .95, 1.9), ("licht", 1.1, 1.17, 1.4, 1.46, .95, 1.9), ("polster", .4, .85, .3, .75, 0, .48))
    m.s_(m.b - .8, m.b - .1, 1, 3.6, ("s_metall", 0, .06, 0, 2.6, 1.7, 1.76), ("s_heim", 0, .5, .1, 1.2, .6, 1.65), ("gold", 0, .5, 1.3, 2.4, .6, 1.65))


def sofa(m, u, v, c="polster"): return m.s_(u, u + 3.4, v, v + 3, (c, 0, 2.2, 0, .8, 0, .42), (c, 0, 2.2, 0, .2, .42, .8), (c, 0, 2.2, 2.2, 3, 0, .42), (c, 0, 2.2, 2.8, 3, .42, .8), (c, 2.5, 3.4, 1, 1.9, 0, .42), ("holz", .5, 1.7, 1.2, 1.8, 0, .4))


def lounge(m):
    for i, (u, v) in enumerate(m.raster(3.4, 3.0, 1.1, 1.2, 1.8, m.T - 3)): sofa(m, u, v, "polster" if i % 2 else "r_trinken")
    w = m.b * 1.3; m.s_(-w / 2, w / 2, m.T - 1.9, m.T, ("moebel", 0, w, 0, .5, 0, 1.12), ("gold", 0, w, -.03, .53, 1.12, 1.16), ("holz", 0, w, 1.5, 1.9, 0, 2.6), ("licht", 0, w, 1.46, 1.5, 1.4, 1.46), ("licht", 0, w, 1.46, 1.5, 1.95, 2.01), *(("r_essen" if j % 2 else "wasser", .3 + j * .5, .42 + j * .5, 1.36, 1.46, 1.46, 1.78) for j in range(int(w / .5) - 1)))
    for i in range(int(w)): m.s_(-w / 2 + i + .3, -w / 2 + i + .7, m.T - 2.6, m.T - 2.2, ("polster", 0, .4, 0, .4, .6, .75), ("s_metall", .17, .23, .17, .23, 0, .6))


def warte(m):
    for u, v in m.raster(3.4, 3, .5, .9, 1.8, m.T - 1.2): sofa(m, u, v)
    m.s_(-m.b + .1, m.b - .1, m.T - .6, m.T, ("holz", 0, 2 * m.b - .2, 0, .6, 0, .95)); m.k("r_bildschirm", -1, 1, m.T - .08, m.T - .04, 1.5, 2.6)


def still(m):
    for u, v in m.raster(.7, 1.2, .3, .4, 3, m.T - 1): m.s_(u, u + .7, v, v + 1.2, ("r_team", 0, .7, 0, 1.2, 0, .03))
    m.k("licht", -.6, .6, m.T - .06, m.T - .03, 1, 2.6)


def leitstelle(m):
    w = 2 * m.b - .8; k = max(2, int(w / 1.9))
    for i in range(k):
        for j in range(2): u = -w / 2 + i * w / k; m.k("s_schwarz", u + .03, u + w / k - .03, m.T - .2, m.T - .1, 1.0 + j * 1.1, 2.05 + j * 1.1); m.k(("r_bildschirm", "leiste1", "r_technik", "wasser", "turf")[(i * 2 + j) % 5], u + .08, u + w / k - .08, m.T - .23, m.T - .2, 1.05 + j * 1.1, 2.0 + j * 1.1)
    for u, v in m.raster(1.5, 1.5, .06, 1.2, 1.9, m.T - 2.4): m.R["n"] += m.frei(u, u + 1.5, v, v + 1.5); tischplatz(m, u, v, 1.5)


def studio(m):
    m.k("s_heim", -m.b + .5, m.b - .5, m.T - .3, m.T - .15, 0, 3.4); m.k("r_bildschirm", -1.6, 1.6, m.T - .35, m.T - .3, 1.1, 2.9); m.s_(-1.8, 1.8, m.T - 3.4, m.T - 2.4, ("holz", 0, 3.6, 0, .9, 0, .8), ("gold", 0, 3.6, -.03, .93, .8, .85))
    for u in (-2.4, 0, 2.4): m.s_(u - .4, u + .4, 2.6, 3.6, ("s_schwarz", .37, .43, .47, .53, 0, 1.3), ("s_schwarz", .2, .6, .1, .9, 1.3, 1.7)); m.k("licht", u - .3, u + .3, m.T - 5, m.T - 4.4, 3.2, 3.4)


def zellen(m):
    n = max(3, int((2 * m.b) / 2.6)); w = 2 * m.b / n
    for r in (0, 1):
        v0, v1 = (m.T - 3.6, m.T) if r else (m.T - 9.4, m.T - 5.8)
        for i in range(n):
            u = -m.b + i * w; m.k("decke", u, u + .1, v0, v1, 0, 3); m.k("holz", u + .3, u + 1.1, v1 - 2.2, v1 - .2, 0, .5); m.k("s_metall", u + w - .7, u + w - .3, v1 - .6, v1 - .2, 0, .42); m.R["n"] += 1
            for j in range(int(w / .14)): m.k("s_grau", u + j * .14, u + j * .14 + .03, v0, v0 + .03, 0, 3)
    tischplatz(m, 1.6, 1.2)


def sanitaet(m):
    for u, v in m.raster(1.0, 2.1, 1.7, 1.9, 2.4, m.T - .8): m.R["n"] += m.s_(u, u + 1, v, v + 2.1, ("s_weiss", 0, 1, 0, 2.1, .45, .68), ("s_metall", .1, .9, .2, 1.9, .1, .45), ("polster", .2, .8, 1.6, 2, .68, .8), ("r_medizin", 1.5, 1.54, 0, 2.1, .3, 2.1), ("s_metall", -.5, -.2, 1.6, 1.9, 0, 1.1), ("r_bildschirm", -.5, -.2, 1.58, 1.6, 1.1, 1.4))


def kueche(m):
    reihen = m.raster(2.4, 1.1, .02, 1.5, 2.2, m.T - 1.4, 1.2, mitte=1.6)
    for i, (u, v) in enumerate(reihen):
        herd = (int(v * 10) // 26) % 2; m.s_(u, u + 2.4, v, v + 1.1, ("s_metall", 0, 2.4, 0, 1.1, .1, .9), *((("s_schwarz", .1 + .55 * j, .5 + .55 * j, .15, .95, .9, .95) for j in range(4)) if herd else (("s_weiss", .2, 1.1, .2, .9, .9, .94), ("r_essen", 1.3, 1.7, .3, .7, .9, 1.05), ("gruenpflanze", 1.8, 2.2, .3, .7, .9, 1.02)))); 
        if herd and m.frei(u, u + 2.4, v, v + 1.1): m.k("s_metall", u, u + 2.4, v - .1, v + 1.2, 2.2, 2.8); m.k("licht", u + .3, u + 2.1, v + .45, v + .6, 2.18, 2.2); m.k("s_metall", u + 1, u + 1.4, v + .4, v + .8, 2.8, m.h)
    w = 2 * m.b - .4; m.s_(-m.b + .2, m.b - .2, m.T - .8, m.T, *((c, i * 1.1, i * 1.1 + 1.05, 0, .8, 0, 2.0) for i, c in zip(range(int(w / 1.1)), ("s_metall", "s_metall", "s_weiss") * 30)))


def spuel(m): kueche(m)


def mensa(m):
    for u, v in m.raster(2.4, 2.4, .8, .5, 1.8, m.T - 2.8): m.R["n"] += 6 * m.s_(u, u + 2.4, v, v + 2.4, ("holz", .1, 2.3, .8, 1.6, .7, .75), ("metall", .3, .4, .9, 1.5, 0, .7), ("metall", 2, 2.1, .9, 1.5, 0, .7), *(("polster", .2 + .7 * j, .62 + .7 * j, a, a + .42, 0, .46) for j in range(3) for a in (.25, 1.73)))
    w = 2 * m.b - 2; m.s_(-w / 2, w / 2, m.T - 2.2, m.T, ("s_metall", 0, w, 0, .8, 0, .9), ("glas", 0, w, .1, .14, .9, 1.4), ("licht", 0, w, .1, .5, 1.4, 1.44), ("s_metall", 0, w, 1.6, 2.2, 0, 2), *(("r_essen" if j % 2 else "gruenpflanze", .3 + j * .8, .9 + j * .8, .25, .65, .9, .96) for j in range(int(w / .8) - 1)))


def sitzung(m):
    L = min(m.T - 6, 10); a = (m.T - L) / 2; m.s_(-1, 1, a, a + L, ("holz", 0, 2, 0, L, .7, .76), ("moebel", .6, 1.4, .6, L - .6, 0, .7))
    for i in range(int(L / .8)):
        for r in (-1, 1): v = a + .2 + i * .8; m.s_(r * 1.5 - .3, r * 1.5 + .3, v, v + .6, ("polster", 0, .6, 0, .6, .2, .48), ("polster", *((0, .08) if r < 0 else (.52, .6)), 0, .6, .48, 1.05)); m.R["n"] += 1
    m.k("r_bildschirm", -1.6, 1.6, m.T - .1, m.T - .05, 1, 2.8)


def tresor(m): m.k("s_metall", -m.b + .1, m.b - .1, m.T - 1.6, m.T - .1, 0, 2.6); m.k("s_grau", -.7, .7, m.T - 1.66, m.T - 1.6, .2, 2.2); [tischplatz(m, u, v) for u, v in m.raster(1.6, 1.5, .4, .8, 2, m.T - 4)]


def server(m):
    for u, v in m.raster(.7, 1.1, .02, 1.3, 1.8, m.T - .5, .6): m.R["n"] += m.s_(u, u + .7, v, v + 1.1, ("s_schwarz", 0, .7, 0, 1.1, 0, 2.1), ("leiste1", .1, .14, -.02, 0, .3, 1.9), ("r_bildschirm", .3, .6, -.02, 0, 1.2, 1.24))


def werkstatt(m):
    for u, v in m.raster(2.6, 1.0, 1.2, 2.2, 2.4, m.T - 1.5): m.s_(u, u + 2.6, v, v + 1, ("holz", 0, 2.6, 0, 1, .8, .9), ("s_metall", .1, .3, .1, .9, 0, .8), ("s_metall", 2.3, 2.5, .1, .9, 0, .8), ("s_orange", .4, .9, .3, .7, .9, 1.15), ("s_grau", 1.6, 2.1, .3, .7, .9, 1.3))
    m.s_(-m.b + .3, m.b - .3, m.T - .6, m.T, ("moebel", 0, 2 * m.b - .6, 0, .6, 0, .9), ("s_metall", 0, 2 * m.b - .6, .5, .6, 1.1, 2.4))


def rasen(m):
    for i, (u, v) in enumerate(m.raster(1.6, 2.6, 1.2, 1.2, 2.2, m.T - 1)): c = ("turf", "s_orange", "s_heim")[i % 3]; m.s_(u, u + 1.6, v, v + 2.6, (c, .2, 1.4, .8, 2.3, .4, .95), ("s_schwarz", 0, .25, .3, .8, 0, .5), ("s_schwarz", 1.35, 1.6, .3, .8, 0, .5), ("s_schwarz", 0, .3, 1.7, 2.4, 0, .7), ("s_schwarz", 1.3, 1.6, 1.7, 2.4, 0, .7), ("s_schwarz", .5, 1.1, 1.3, 1.8, .95, 1.4), ("s_metall", 0, 1.6, 0, .3, .1, .45))


def fass(m):
    for u, v in m.raster(1.3, 1.3, .35, 1.3, 2.2, m.T - .5): m.R["n"] += m.s_(u, u + 1.3, v, v + 1.3, ("holz", 0, 1.3, 0, 1.3, 0, .14), *(("s_metall", a, a + .55, b, b + .55, h, h + .6) for a in (.08, .68) for b in (.08, .68) for h in (.14, .78)))


def muell(m):
    for i, (u, v) in enumerate(m.raster(2.4, 5.5, 1.1, 1, 1.6, m.T - 1)): c = ("turf", "wasser", "s_gelb", "s_grau")[i % 4]; m.s_(u, u + 2.4, v, v + 5.5, (c, 0, 2.4, 0, 5.5, .2, 2.3), ("s_schwarz", .2, 2.2, .3, 5.2, 2.3, 2.36))


def lueftung(m):
    for u, v in m.raster(2.6, 7.5, 1.3, 1, 2.0, m.T - .5): m.R["n"] += m.s_(u, u + 2.6, v, v + 7.5, ("s_metall", 0, 2.6, 0, 7.5, .2, 2.8), ("s_grau", .3, 2.3, -.03, 0, .5, 2.5), ("s_metall", .7, 1.9, 5.8, 7, 2.8, m.h), *(("s_grau", -.02, 0, 1 + 2 * j, 2.6 + 2 * j, .6, 2.3) for j in range(3)))


def kaelte(m):
    for u, v in m.raster(2.8, 7.5, 1.6, 1, 2.0, m.T - .5): m.R["n"] += m.s_(u, u + 2.8, v, v + 7.5, ("wasser", .2, 1.3, 0, 7.5, .4, 1.5), ("s_weiss", 1.5, 2.6, 0, 7.5, .4, 1.5), ("s_grau", .6, 2.2, 2, 5.5, 1.5, 2.5), ("s_metall", .4, .7, 6.8, 7.1, 1.5, m.h), ("s_metall", 2, 2.3, 6.8, 7.1, 1.5, m.h))


def heizung(m):
    for u, v in m.raster(1.8, 2.6, 1.0, 1.6, 2.2, m.T - .8): m.R["n"] += m.s_(u, u + 1.8, v, v + 2.6, ("s_orange", 0, 1.8, 0, 2.6, .2, 2.0), ("s_grau", .6, 1.2, -.05, 0, .7, 1.4), ("s_metall", .7, 1.1, 2, 2.4, 2, m.h))
    for y in (3.6, 4.1): m.k("r_trinken" if y < 4 else "wasser", -m.b + .3, m.b - .3, m.T - .6, m.T - .3, y, y + .28)


def wasser(m):
    v0, v1 = 3.2, m.T - .4; m.k("beton", -m.b + .3, m.b - .3, v0, v1, 0, 3.6); m.k("wasser", -m.b + .6, m.b - .6, v0 + .3, v1 - .3, 3.6, 3.62)
    for u in (-m.b / 2, m.b / 2): m.s_(u - .7, u + .7, 1.6, 2.9, ("r_trinken", 0, 1.4, 0, 1, .3, 1.1), ("s_metall", .5, .9, .8, 1.3, 1.1, 2.4))


def trafo(m):
    for u, v in m.raster(2.2, 2.0, 1.2, 1.8, 2.2, m.T - 1): m.R["n"] += m.s_(u, u + 2.2, v, v + 2, ("s_grau", 0, 2.2, 0, 2, .2, 2.0), ("s_gelb", .8, 1.4, -.02, 0, 1.1, 1.6), *(("s_weiss", .35 + .6 * j, .55 + .6 * j, .9, 1.1, 2.0, 2.5) for j in range(3)))


def notstrom(m):
    for u, v in m.raster(2.2, 5.5, 1.6, 1.4, 2.4, m.T - .6): m.R["n"] += m.s_(u, u + 2.2, v, v + 5.5, ("s_gelb", 0, 2.2, 0, 5.5, .3, 2.4), ("s_schwarz", .1, 2.1, 0, 5.5, 0, .3), ("s_grau", .3, 1.9, -.04, 0, .6, 2.1), ("s_metall", .9, 1.3, 4.4, 4.8, 2.4, m.h))


def akku(m):
    for u, v in m.raster(1.0, .8, .02, 1.3, 2.0, m.T - .6, .5): m.R["n"] += m.s_(u, u + 1, v, v + .8, ("s_weiss", 0, 1, 0, .8, 0, 2.2), ("leiste1", .15, .85, -.02, 0, 1.9, 1.96))


def wagen(m, u, v, c, L=4.6): return m.s_(u, u + 1.9, v, v + L, (c, 0, 1.9, 0, L, .35, .85), (c, .15, 1.75, L * .22, L * .8, .85, 1.42), ("s_schwarz", .12, 1.78, L * .24, L * .78, .95, 1.32), *(("s_schwarz", a, a + .22, b, b + .66, 0, .66) for a in (0, 1.68) for b in (.5, L - 1.2)), ("s_weiss", .15, .5, -.01, .02, .55, .72), ("s_weiss", 1.4, 1.75, -.01, .02, .55, .72))


def auto(m):
    for i, (u, v) in enumerate(m.raster(1.9, 4.6, .5, 1.4, m.T - 5, m.T - .3, .5)): m.R["n"] += wagen(m, u, v, ("s_weiss", "s_schwarz", "s_grau", "s_heim", "s_gast", "s_metall")[(i * 5 + i // 7) % 6])


def karren(m):
    for u, v in m.raster(1.4, 2.6, 1, 1.2, 1, m.T - .5): m.R["n"] += m.s_(u, u + 1.4, v, v + 2.6, ("s_weiss", 0, 1.4, 0, 2.6, .3, .7), ("polster", .1, 1.3, 1, 1.5, .7, 1.1), ("s_weiss", 0, 1.4, .4, 1.9, 1.85, 1.92), *(("s_metall", a, a + .05, b, b + .05, .7, 1.85) for a in (.02, 1.33) for b in (.42, 1.82)), *(("s_schwarz", a, a + .2, b, b + .45, 0, .45) for a in (0, 1.2) for b in (.25, 1.9)))


def bus(m):
    """Haltebucht neben der Ringstraße: zwei Busse hintereinander."""
    c = "s_heim" if "Heim" in m.R["name"] else "s_gast"; L = 12.5
    for a in (-L - 1.5, 1.5): m.R["n"] += m.s_(a, a + L, .4, 2.95, (c, 0, L, 0, 2.55, .4, 3.6), ("s_schwarz", .3, L - .3, -.02, 2.57, 1.7, 2.9), ("s_weiss", 0, L, -.03, 2.58, 1.2, 1.35), *(("s_schwarz", a, a + 1, b, b + .4, 0, 1) for a in (1.6, L - 3.4) for b in (0, 2.15)))
    for u in range(-12, 13, 4): m.s_(u, u + 2.4, m.T - .8, m.T - .2, ("holz", 0, 2.4, 0, .6, .4, .48), ("s_metall", .2, .3, .1, .5, 0, .4), ("s_metall", 2.1, 2.2, .1, .5, 0, .4))


def rettung(m):
    for u in (-m.b + 1.0, m.b - 3.1): m.R["n"] += m.s_(u, u + 2.1, m.T - 7.6, m.T - 1.6, ("s_weiss", 0, 2.1, 1.4, 6, .4, 2.6), ("s_weiss", 0, 2.1, 0, 1.4, .4, 1.3), ("s_schwarz", .1, 2, .6, 1.4, 1.3, 2.2), ("s_orange", -.01, 2.11, 1.5, 5.9, 1.1, 1.4), ("wasser", .3, 1.8, 1.5, 1.9, 2.6, 2.8), *(("s_schwarz", a, a + .3, b, b + .7, 0, .7) for a in (0, 1.8) for b in (.6, 4.4)))


EINRICHTEN = {k: v for k, v in globals().items() if callable(v) and k in "umkleide dusche spinde buero trainer saal podium presse behandlung arzt roentgen becken kraft halle lager kuehl ausruestung waescherei garderobe lounge warte still leitstelle studio zellen sanitaet kueche spuel mensa sitzung tresor server werkstatt rasen fass muell lueftung kaelte heizung wasser trafo notstrom akku auto karren bus rettung".split()}


# ---------------------------------------------------------------- Wege
def band(farbe, ri, ro, y, a=0, b=360, schritt=2.5):
    """Ringstück zwischen zwei Radien, die vom Winkel abhängen dürfen."""
    n = max(1, round((b - a) / schritt)); g = lambda r, t: umlaeufe.pol(math.radians(t), r(t) if callable(r) else r, y)
    for i in range(n): s, t = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; v4(farbe, g(ri, s), g(ro, s), g(ro, t), g(ri, t))


def verkehr(mitte):
    """Flure und Ringstraße."""
    innen = lambda t: r_tief(t, RING_A[1]); flur = lambda t: r_tief(t, FLUR_A); linse = lambda t: 53 <= t % 180 <= 0 or any(a <= t % 360 <= b for a, b in ((mitte["heim"] - 2, 122), (238, mitte["gast"] + 2)))
    n = 144
    for i in range(n):
        a, b = i * 2.5, i * 2.5 + 2.5; m = a + 1.25
        for farbe, y in (("flur", Y - .005), ("decke", HOCH["flur"])): band(farbe, innen, RING_C[0], y, a, b)
        for r in ((r_tief(m, 24.1), 90) if linse(m) else ((r_tief(m, 22) + RING_C[0]) / 2,)): band("licht", r - .1, r + .1, HOCH["flur"] - .02, a + .4, b - .4)
        band("r_verkehr", STRASSE[0], STRASSE[1], Y - .004, a, b); band("wand", STRASSE[0], STRASSE[1], HOCH["strasse"], a, b)
        band("licht", 116.2, 116.45, HOCH["strasse"] - .03, a + .5, b - .5); band("s_weiss", 114.35, 114.47, Y + .004, a, b); band("s_weiss", 116.35, 116.47, Y + .004, a + .3, a + 1.5)
    # radiale Gänge zwischen den Räumen, vom Spielerflur bis zur Ringstraße
    for g in PLAN["gaenge"]:
        w = TUNNEL_BREIT if g in (mitte["heim"], mitte["gast"]) else GANG_BREIT; o = S.am_kreis(g / 5)
        S.viereck("flur", *(o(u, r, Y - .003) for u, r in ((-w / 2, RING_C[0]), (w / 2, RING_C[0]), (w / 2, RING_C[1]), (-w / 2, RING_C[1])))); S.viereck("decke", *(o(u, r, HOCH["flur"]) for u, r in ((-w / 2, RING_C[0]), (w / 2, RING_C[0]), (w / 2, RING_C[1]), (-w / 2, RING_C[1]))))
        S.viereck("licht", *(o(u, r, HOCH["flur"] - .02) for u, r in ((-.1, RING_C[0] + 1), (.1, RING_C[0] + 1), (.1, RING_C[1] - 1), (-.1, RING_C[1] - 1)))); GAENGE.append((g, w))
        S.viereck("wand", *(o(u, RING_C[1] - .02, y) for u, y in ((-w / 2 - .3, HOCH["flur"]), (w / 2 + .3, HOCH["flur"]), (w / 2 + .3, HOCH["strasse"]), (-w / 2 - .3, HOCH["strasse"]))))
    for a, b in ((RING_C[0], HOCH["C"]),): band("decke", a + .05, a + .06, 0, 0, 0)
    for f in range(0, 360, 5):                      # Sockel über dem Flur bis zur Decke der Straße
        p = [umlaeufe.pol(math.radians(f + d), RING_C[1] - .03, 0) for d in (0, 5)]; v4("wand", *((q[0], y, q[2]) for q, y in ((p[0], HOCH["C"]), (p[1], HOCH["C"]), (p[1], HOCH["strasse"]), (p[0], HOCH["strasse"]))))
    # Stützen: in den Räumen stehen sie schon, sonst zählen, was abgefangen werden muss
    drin = {id(x) for x in ()}; ABGEFANGEN[0] = len(SAEULEN) - sum(len(r["st"]) for r in RAEUME)


def wandzug(farbe, p, y0, y1):
    for a, b in zip(p, p[1:]): v4(farbe, (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]))


def tunnel(mitte):
    """Die drei Öffnungen: vorn offen eingeschnitten mit Brüstungen, dahinter überdeckt."""
    for n, (l, r) in OEFFNUNG.items():
        reihen, h, weit = SCHNITT_REIHEN[n], DURCHLASS[n], n == "zufahrt"; farbe = dict(heim="s_heim", gast="s_gast", zufahrt="wand")[n]; dc = reihen * S.REIHE; ende = RING_A[1]; d = [dc + (ende - dc) * i / 6 for i in range(7)]
        for i in range(24): a, b = -.12 + (ende + .12) * i / 24, -.12 + (ende + .12) * (i + 1) / 24; v4("rampe" if weit else "flur", *((*(lambda p: (p[0], Y, p[1]))(S.P(f(q), q)),) for f, q in ((l, a), (r, a), (r, b), (l, b))))
        for s, f in ((-1, l), (1, r)):
            for i in range(reihen):
                o = S.H[i] + S.BRUESTUNG; q = [S.P(f(max(-.12, e * S.REIHE)), max(-.12, e * S.REIHE) if e else -.12) for e in (i, i + 1)]; wandzug("bruestung", q, 0, o); q2 = [S.P(f(e * S.REIHE) + s * .12 / S.radius(f(0), 0), e * S.REIHE) for e in (i, i + 1)]; v4("handlauf", (q[0][0], o, q[0][1]), (q[1][0], o, q[1][1]), (q2[1][0], o, q2[1][1]), (q2[0][0], o, q2[0][1]))
            glas = n == "heim" and s == 1; p = [S.P(f(e), e) for e in d]
            if glas: k = [S.P(f(e), e) for e in (dc, RING_A[0])]; wandzug(farbe, k, 0, h); wandzug(farbe, [S.P(f(e), e) for e in (RING_A[0], ende)], h, HOCH["A"])
            else: wandzug(farbe, p, 0, h)
            if not glas: wandzug("licht", [S.P(f(e) - s * .03 / S.radius(f(0), e), e) for e in d], 2.55, 2.63); wandzug("s_weiss", [S.P(f(e) - s * .02 / S.radius(f(0), e), e) for e in d], 1.0, 1.12)
        for a, b in zip(d, d[1:]):
            v4("s_grau", *((*(lambda p: (p[0], h, p[1]))(S.P(f(q), q)),) for f, q in ((l, a), (r, a), (r, b), (l, b))))
            m = (a + b) / 2; v4("licht", *((*(lambda p: (p[0], h - .02, p[1]))(S.P(f(q), q)),) for f, q in ((l, m - .12), (r, m - .12), (r, m + .12), (l, m + .12))))
        # Stirnwand über der Öffnung und Schild zum Feld
        a, b = S.P(l(dc), dc), S.P(r(dc), dc); o = S.H[reihen] + S.BRUESTUNG; v4("bruestung", (a[0], h, a[1]), (b[0], h, b[1]), (b[0], o, b[1]), (a[0], o, a[1])); m = (l(dc) + r(dc)) / 2; x, z = S.P(m, dc - .06); umlaeufe.SCHILDER.append((x, (h + o) / 2, z, m, 4.2, .95, dict(heim="HEIM", gast="GAST", zufahrt="ZUFAHRT")[n], -1))
    # Zufahrt weiter durch Ring C bis zur Straße, als breite Durchfahrt; hier wird der Flur höher
    t = zufahrt_grad(); o = S.am_kreis(t / 5); h = DURCHLASS["zufahrt"]; w = 3.6
    for c, y in (("rampe", Y + .001), ("s_grau", h)): v4(c, *(o(u, r, y) for u, r in ((-w, 87.4), (w, 87.4), (w, RING_C[1]), (-w, RING_C[1]))))
    for u in (-w, w): v4("wand", o(u, RING_C[0], 0), o(u, RING_C[1], 0), o(u, RING_C[1], h), o(u, RING_C[0], h))
    for r in range(94, 113, 4): v4("licht", o(-w, r, h - .02), o(w, r, h - .02), o(w, r + .2, h - .02), o(-w, r + .2, h - .02))
    umlaeufe.SCHILDER.append((*o(0, RING_C[1] + .05, 4.85), form.phi(math.radians(t)), 6, .6, "ZUM SPIELFELD", 1))


def zufahrt_grad(): l, r = OEFFNUNG["zufahrt"]; return grad(*S.P((l(40) + r(40)) / 2, 40))


def deckel(o, b, n0, n1, u, r0, r1, h, farbe="decke"):
    """Decke mit rechteckigem Loch."""
    for a, c, p, q in ((-b, b, n0, r0), (-b, b, r1, n1), (-b, -u, r0, r1), (u, b, r0, r1)): v4(farbe, o(a, p, h), o(c, p, h), o(c, q, h), o(a, q, h))


def kern(t, w, art, k):
    """Treppenhaus oder Aufzugsgruppe zwischen Ringstraße und unterem Umlauf."""
    o = S.am_kreis(k); r0, r1 = STRASSE[1], RING_D; b = math.radians(w) * form.mass(S.feld(k), r0) - .1; h = HOCH["D"]
    v4("flur", o(-b, r0, Y), o(b, r0, Y), o(b, r1, Y), o(-b, r1, Y))
    for u in (-b, b): v4("decke", o(u, r0, 0), o(u, r1, 0), o(u, r1, h), o(u, r0, h))
    v4("decke", o(-b, r1, 0), o(b, r1, 0), o(b, r1, h), o(-b, r1, h)); v4("licht", o(-b + .5, 127, h - .02), o(b - .5, 127, h - .02), o(b - .5, 127.2, h - .02), o(-b + .5, 127.2, h - .02))
    if art == "lift": v4("decke", o(-b, r0, h), o(b, r0, h), o(b, r1, h), o(-b, r1, h)); schacht(k)
    else:
        u, a, c = 3.95, 121.5, 125.0; deckel(o, b, r0, r1, u, a, c, h); m = S.treppenhaus(o, 124.9, 1.55, 17, 7.6, [S.GELAENDE], lambda y: (0, 1), 0.0); PLAN.setdefault("treppen", []).append((k, m)); G = S.GELAENDE
        for (p, q), (p2, q2) in (((-u, a), (u, a)), ((-u, c), (u, c)), ((-u, a), (-u, c)), ((u, a), (u, c))): v4("wand", o(p, q, h), o(p2, q2, h), o(p2, q2, G), o(p, q, G))
        LOECHER.append([[round(x, 2) for x in o(p, q, 0)[::2]] for p, q in ((-u, a), (u, a), (u, c), (-u, c))])
        weg = lambda l: (lambda t, r: abs(math.remainder(t - S.feld(k), 2 * PI)) * form.mass(S.feld(k), 123) < u + .5 and a - .4 < r < c + .6)(*form.lage(l[0], l[2])) and abs(l[1] - G) < 1
        umlaeufe.LEUTE[:] = [l for l in umlaeufe.LEUTE if not weg(l)]
        umlaeufe.SCHILDER.append((*o(0, r0 - .06, 4.7), form.phi(S.feld(k)), 5, .6, "Treppe zum Umlauf", -1))
    if art == "lift": umlaeufe.SCHILDER.append((*o(0, r0 - .06, 4.7), form.phi(S.feld(k)), 5, .6, "Aufzüge und Lasten", -1))


def schacht(k):
    """Die beiden Kabinen laufen aus den Umläufen bis hier herunter; Türen zur Ringstraße und nach außen."""
    o = S.am_kreis(k); n0, n1 = S.KREIS + .5, S.KREIS + 3.1
    for u in (-1.35, 1.35):
        for a in (-1.25, 1.25): v4("metall", o(u + a, n0, 0), o(u + a, n1, 0), o(u + a, n1, S.GELAENDE), o(u + a, n0, S.GELAENDE))
        for n in (n0, n1): v4("metall", o(u - 1.25, n, 0), o(u + 1.25, n, 0), o(u + 1.25, n, S.GELAENDE), o(u - 1.25, n, S.GELAENDE))
        for n in (n0 - .03, n1 + .03): v4("s_metall", o(u - .9, n, Y), o(u + .9, n, Y), o(u + .9, n, 2.3), o(u - .9, n, 2.3)); v4("s_schwarz", *(o(u + a, n + (.01 if n > n1 else -.01), y) for a, y in ((-.02, Y), (.02, Y), (.02, 2.3), (-.02, 2.3))))


def lkw(o, u, r0, r1, farbe, vorn=1):
    """Sattelzug: Auflieger und Zugmaschine; vorn = 1, wenn die Zugmaschine außen steht."""
    k = lambda c, a, b, n0, n1, y0, y1: kiste(c, o, u + a, u + b, *sorted((r0 + n0, r0 + n1) if vorn > 0 else (r1 - n0, r1 - n1)), y0, y1); L = r1 - r0
    k(farbe, -1.27, 1.27, 0, L - 3, 1.1, 3.95); k("s_grau", -1.1, 1.1, 0, L - 1, .7, 1.1); k("s_weiss", -1.24, 1.24, L - 2.5, L - .3, .7, 3.3); k("s_schwarz", -1.26, 1.26, L - 1.5, L - .28, 1.9, 2.9)
    for n in (1.2, 2.5, 3.8, L - 4.4, L - 1.6):
        for a in (-1.25, .9): k("s_schwarz", a, a + .35, n - .5, n + .5, 0, 1.0)


def hof():
    """Betriebshof hinter der Videowand: fünf Laderampen und die Stellplätze der Übertragungswagen; die Ringstraße läuft hindurch."""
    h = 5.6; a, b = HOF; band("r_verkehr", STRASSE[1], RING_D, Y - .004, a, b); band("wand", STRASSE[1], RING_D, HOCH["strasse"], a, b)
    for t in range(int(a) + 2, int(b) - 1, 6): band("licht", 126, 126.3, HOCH["strasse"] - .03, t, t + 3)
    for t in (a, b): p = [umlaeufe.pol(math.radians(t), r, 0)[::2] for r in (STRASSE[1], RING_D)]; wandzug("wand", p, 0, HOCH["strasse"])
    c, w, _ = RAMPE; c, _, _ = rampenort(); q = breite(c, RING_D, w)
    for s, e in ((a, c - q), (c + q, b)): n = max(2, round((e - s) / 2.5)); wandzug("wand", [umlaeufe.pol(math.radians(s + (e - s) * i / n), RING_D, 0)[::2] for i in range(n + 1)], 0, HOCH["strasse"])
    z = zufahrt_grad(); g = breite(z, RING_C[1], 7.2)
    for s, e in ((a, TV[0]), (TV[1], z - g), (z + g, RAMPSE[0]), (RAMPSE[1], b)): wandzug("wand", [umlaeufe.pol(math.radians(t), RING_C[1], 0)[::2] for t in (s, (s + e) / 2, e)], 0, HOCH["strasse"])
    # Ring C vor dem Hof: links Übertragungswagen, rechts Laderampen
    for s, e, art in ((*TV, "tv"), (*RAMPSE, "dock")):
        r0, r1 = (RING_C[0], RING_C[1]); band("r_verkehr", r0, r1, Y - .003, s, e); band("wand", r0, r1, HOCH["strasse"], s, e)
        for t in (s, e): wandzug("wand", [umlaeufe.pol(math.radians(t), r, 0)[::2] for r in (r0, r1)], 0, HOCH["strasse"])
        n = 8; wandzug("wand", [umlaeufe.pol(math.radians(s + (e - s) * i / n), r0, 0)[::2] for i in range(n + 1)], 0, HOCH["strasse"]); band("licht", 106, 106.3, HOCH["strasse"] - .03, s + 1, e - 1)
        zahl = 7 if art == "tv" else 5; PLAN[art] = zahl; schritt = (e - s) / zahl
        for i in range(zahl):
            t = s + (i + .5) * schritt; o = S.am_kreis(t / 5)
            if art == "tv": lkw(o, 0, 96, 111.6, ("s_weiss", "s_schwarz", "s_zelt")[i % 3]); kiste("s_schwarz", o, -1.9, -1.6, 94, 110, 0, .06)
            else:
                if i != 2: lkw(o, 0, 97.6, 113.6, ("s_weiss", "s_orange", "s_heim", "s_weiss")[i % 4])
                kiste("s_gelb", o, -1.7, -1.5, 97.5, 111, 0, .02); kiste("s_gelb", o, 1.5, 1.7, 97.5, 111, 0, .02); kiste("s_schwarz", o, -1.4, 1.4, 97.2, 97.5, .4, 1.2); v4("s_metall", *(o(u, 97.12, y) for u, y in ((-1.4, 1.22), (1.4, 1.22), (1.4, 4), (-1.4, 4)))) if i == 9 else None
                umlaeufe.SCHILDER.append((*o(0, 97.0, 4.5), form.phi(math.radians(t)), 1.6, .8, str(i + 1), 1))
                for u, r in ((-1.3, 93.4), (.3, 94.2)): kiste("karton", o, u, u + 1.1, r, r + 1.1, 1.2, 2.3)
        if art == "dock": band("beton", r0 + .05, 97.2, 1.2, s, e); n = 8; wandzug("beton", [umlaeufe.pol(math.radians(s + (e - s) * i / n), 97.2, 0)[::2] for i in range(n + 1)], 0, 1.2); wandzug("wand", [umlaeufe.pol(math.radians(s + (e - s) * i / n), 97.25, 0)[::2] for i in range(n + 1)], 4.1, HOCH["strasse"])
        m = (s + e) / 2; x, _, z = umlaeufe.pol(math.radians(m), 112.9, 0); umlaeufe.SCHILDER.append((x, 4.85, z, form.phi(math.radians(m)), 7, .6, "Fernsehhof" if art == "tv" else "Anlieferung", 1))
        PLAN.setdefault("felder", []).append(("Fernsehhof" if art == "tv" else "Anlieferung", "medien" if art == "tv" else "lager", [umlaeufe.pol(math.radians(s + (e - s) * i / 8), r, 0)[::2] for r, l in ((r0, range(9)), (r1, range(8, -1, -1))) for i in l], form.phi(math.radians(m)), .5 * math.radians(e - s) * (r1 * r1 - r0 * r0)))


def rampenort():
    """Die Rampe folgt der Zufahrt im Park, also der Himmelsrichtung. Im Oval trifft sie die Außenwand deshalb etwas schräg: Ort in Grad, Achsenkreuz und Versatz gegenüber dem Kreis."""
    w = math.radians(RAMPE[0]); c, s = math.cos(w), math.sin(w); a, b = 90, 170
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if form.radius(m * c, m * s) < RING_D else (a, m)
    v = a - RING_D; return grad(a * c, a * s), (lambda u, n, y: (-s * u + c * (n + v), y, c * u + s * (n + v))), v


def rampe():
    """Einfahrt für Lastwagen, Busse und Rettungswagen: unter Fassade und Vorplatz hindurch, dann offen bis zum Gelände."""
    t, w, st = RAMPE; o = rampenort()[1]; r0 = RING_D; G = S.GELAENDE; r2 = r0 + G / st; licht = 5.0; r1 = r0 + (G - .9 - licht) / st; y = lambda r: max(0, (r - r0) * st); u = w / 2; PLAN["rampe"] = (r1, r2)
    v4("rampe", o(-u, r0, Y), o(u, r0, Y), o(u, r2, G), o(-u, r2, G)); v4("rampe", o(-u, r2, G + .01), o(u, r2, G + .01), o(u, r2 + 60, G + .01), o(-u, r2 + 60, G + .01))
    for r in range(int(r0), int(r2) + 56, 6): v4("rampenwand", *(o(a, q, min(G + .01, y(q)) + .03) for a, q in ((-.07, r + .5), (.07, r + .5), (.07, r + 3.5), (-.07, r + 3.5))))
    for s in (-u, u):
        v4("rampenwand", o(s, r0, 0), o(s, r1, y(r1)), o(s, r1, y(r1) + licht), o(s, r0, licht)); v4("rampenwand", o(s, r1, y(r1)), o(s, r2, G), o(s, r2, G + 1.1), o(s, r1, G + 1.1)); a = s + math.copysign(.35, s); v4("rampenwand", o(s, r1, G + 1.1), o(s, r2, G + 1.1), o(a, r2, G + 1.1), o(a, r1, G + 1.1)); v4("rampenwand", o(a, r1 - .4, G - .3), o(a, r2, G - .3), o(a, r2, G + 1.1), o(a, r1 - .4, G + 1.1)); v4("rampenwand", o(s, r2, G - .3), o(a, r2, G - .3), o(a, r2, G + 1.1), o(s, r2, G + 1.1))
    v4("rampenwand", o(-u, r0, licht), o(u, r0, licht), o(u, r1, y(r1) + licht), o(-u, r1, y(r1) + licht)); v4("rampenwand", o(-u, r1, y(r1) + licht), o(u, r1, y(r1) + licht), o(u, r1, G + 1.1), o(-u, r1, G + 1.1)); v4("rampenwand", o(-u, r1, G + 1.1), o(u, r1, G + 1.1), o(u, r1 - .4, G + 1.1), o(-u, r1 - .4, G + 1.1)); v4("rampenwand", o(-u, r1 - .4, G - .3), o(u, r1 - .4, G - .3), o(u, r1 - .4, G + 1.1), o(-u, r1 - .4, G + 1.1))
    for r in range(int(r0) + 3, int(r1), 7): v4("rampenlicht", *(o(a, q, y(q) + licht - .03) for a, q in ((-1.5, r), (1.5, r), (1.5, r + .3), (-1.5, r + .3))))
    umlaeufe.SCHILDER.append((*o(0, r1 + .06, G + .1), math.radians(t), 6.5, .9, "Anlieferung und Teams", 1)); PLAN["rampenloch"] = [[round(x, 2) for x in o(a, r, 0)[::2]] for a, r in ((-u, r1), (u, r1), (u, r2), (-u, r2))]


def leute():
    """Mannschaft im Tunnel, Personal in Fluren und Räumen; nur für das Bild."""
    import seitenlinie
    z = random.Random(9)
    for nr, n in enumerate(("heim", "gast")):
        l, r = OEFFNUNG[n]
        for i in range(16): d = 2.5 + i // 2 * 2.1; f = l(d) + (r(d) - l(d)) * ((.33, .67)[i % 2] + z.uniform(-.06, .06)); x, y = S.P(f, d); seitenlinie.STEHENDE[nr].append((x, Y, y, f + PI + z.uniform(-.2, .2)))
    for R in RAEUME:
        if R["art"] in ("lounge", "mensa", "kueche", "leitstelle", "presse", "warte", "sanitaet", "ausruestung", "werkstatt", "umkleide", "lager", "buero", "kraft"):
            for _ in range(max(2, int(R["flaeche"] / 45))): u, v = z.uniform(-R["b"] + .5, R["b"] - .5), z.uniform(1.1, 1.6) if z.random() < .5 else z.uniform(.8, R["T"] - .8); x, y, q = R["o"](u, R["nn"](v), Y); umlaeufe.LEUTE.append((x, y, q, z.uniform(0, 2 * PI)))
    for _ in range(70): t = z.uniform(0, 2 * PI); umlaeufe.LEUTE.append((*umlaeufe.pol(t, z.uniform(89, 91), Y), z.uniform(0, 2 * PI)))
    augen = [q[0] for q in blicke().values()]; umlaeufe.LEUTE[:] = [l for l in umlaeufe.LEUTE if all(math.dist(l[:3], a) > 3.4 for a in augen)]


# ---------------------------------------------------------------- Zahlen, Daten, Prüfung, Plan
SUCHE = lambda n: next(r for r in RAEUME if r["name"] == n)


def zahlen():
    fl = {g: sum(r["flaeche"] for r in RAEUME if r["gruppe"] == g) for g, _ in GRUPPEN}; t = zufahrt_grad()
    return dict(raeume=len(RAEUME), flaeche=sum(fl.values()), gruppen=fl, umkleide=[SUCHE("Umkleide Heim")["n"], SUCHE("Umkleide Gast")["n"]], presse=SUCHE("Pressezentrum")["n"], umkleideflaeche=[SUCHE("Umkleide Heim")["flaeche"], SUCHE("Umkleide Gast")["flaeche"]], rampe=S.GELAENDE / RAMPE[2], docks=PLAN["dock"], tv=PLAN["tv"], treppen=len(TREPPEN), lifte=len(LIFTE), abgefangen=ABGEFANGEN[0], parkplaetze=sum(r["n"] for r in RAEUME if r["art"] == "auto"), tunnel=TUNNEL_BREIT)


def blicke():
    def in_(name, u=-.72, v=1.2, zu=.35, zv=.75, h=1.1, auge=1.7):
        R = SUCHE(name); o = lambda a, b, y: [round(x, 2) for x in R["o"](a * R["b"], R["nn"](b), y)]; return [o(u, v, auge), o(zu, zv * R["T"], h)]
    e = lambda d, f, y: [round(S.P(f, d)[0], 2), y, round(S.P(f, d)[1], 2)]; l, r = OEFFNUNG["heim"]; m = lambda d, k=.5: l(d) + (r(d) - l(d)) * k; p = lambda t, r, y: [round(x, 2) for x in umlaeufe.pol(math.radians(t), r, y)]
    g = OEFFNUNG["zufahrt"]; g_ = lambda d: (g[0](d) + g[1](d)) / 2
    return dict(tunnel=[e(20.5, m(20.5, .5), 1.75), e(0, m(0, .5), 1.9)], tunnelfeld=[e(-9, m(0, 1.6), 1.8), e(8, m(8), 2.6)], heim=in_("Umkleide Heim", -.14, 1.0, .34, .72), gast=in_("Umkleide Gast", .3, 1.2, -.3, .7), club=in_("Tunnelclub", .3, 1.4, -.5, .8, 1), halle=in_("Aufwärmhalle"), presse=in_("Pressekonferenz", -.5, 1, .2, .95, 1.4), kueche=in_("Hauptküche", -.3, 1.2, .5, .7, 1), leitstelle=in_("Einsatzzentrale", -.7, 1.1, .3, .95, 1.6), sani=in_("Sanitätszentrum"), behandlung=in_("Behandlung Heim"), feldclub=in_("Club am Feld", -.6, 1.2, .3, .9, .9),
                strasse=[p(100, 115.4, 1.9), p(112, 116.6, 1.7)], hof=[p(207.5, 128, 2.4), p(201, 105, 1.9)], fernseh=[p(189, 128, 2.6), p(174, 106, 1.8)], technik=in_("Kältezentrale", .02, .7, .45, .7, 1.4), zufahrt=[p(zufahrt_grad(), 108, 2.0), e(0, g_(0), 1.4)], rampe=[[round(x, 2) for x in rampenort()[1](math.radians(4.5) * (PLAN["rampe"][1] + 22), PLAN["rampe"][1] + 22, S.GELAENDE + 12)], [round(x, 2) for x in rampenort()[1](0, PLAN["rampe"][0], S.GELAENDE - 1)]])


def daten():
    """Für die 3D-Ansicht: Löcher im Boden, Blickpunkte und Raumnamen für die Ansicht von oben."""
    namen = []
    for n, w, poly in [(r["name"], r["winkel"], r["poly"]) for r in RAEUME] + [(n, w, p) for n, _, p, w, _ in PLAN["felder"]]:
        k = len(poly) // 2; m = [(poly[i][0] + poly[-1 - i][0]) / 2 for i in (k // 2,)][0], [(poly[i][1] + poly[-1 - i][1]) / 2 for i in (k // 2,)][0]
        if k % 2 == 0: i = k // 2 - 1; q = (poly[i][0] + poly[-1 - i][0]) / 2, (poly[i][1] + poly[-1 - i][1]) / 2; m = (m[0] + q[0]) / 2, (m[1] + q[1]) / 2
        breit, tief = math.dist(poly[0], poly[k - 1]), math.dist(poly[k // 2], poly[-1 - k // 2]); namen.append([n, round(m[0], 2), round(m[1], 2), round(w % (2 * PI), 3), round(breit, 1), round(tief, 1)])
    return dict(loecher=LOECHER, rampe=PLAN["rampenloch"], blick=blicke(), namen=namen)


def pruefen(ok, z):
    r = []; n = [len(R["poly"]) for R in RAEUME]; namen = [R["name"] for R in RAEUME]; r.append(ok(len(set(namen)) == len(namen) and min(R["b"] for R in RAEUME) > 1.9 and min(R["T"] for R in RAEUME) > 6, f"Untergeschoss: {len(RAEUME)} Räume, {z['unten']['flaeche']:.0f} m²; schmalster {min(2 * R['b'] for R in RAEUME):.1f} m breit; {ABGEFANGEN[0]} von {len(SAEULEN)} Stützen müssen über Wegen und Hof abgefangen werden"))
    # keine zwei Räume überschneiden sich: jede Ecke und Mitte liegt nur im eigenen Raum
    def drin(p, poly):
        c = False
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
        return c
    felder = [(R["name"], R["poly"]) for R in RAEUME] + [(f[0], f[2]) for f in PLAN["felder"]]; w = zufahrt_grad(); o = S.am_kreis(w / 5); ZU = [o(u, q, 0)[::2] for u, q in ((-3.5, 88), (3.5, 88), (3.5, 113), (-3.5, 113))]; felder.append(("Durchfahrt", ZU))
    stoss = []
    for i, (a, p) in enumerate(felder):
        cx, cz = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p); probe = [(cx, cz)] + [(cx + (q[0] - cx) * .97, cz + (q[1] - cz) * .97) for q in p]
        stoss += [(a, b) for j, (b, q) in enumerate(felder) if j != i and abs(q[0][0] - cx) + abs(q[0][1] - cz) < 130 and any(drin(x, q) for x in probe)]
    r.append(ok(not stoss, f"keine Überschneidung der Räume {stoss[:3]}"))
    # lichte Höhe unter den Reihen: Decke plus 50 cm liegt überall unter der Tribüne
    luft = min(S.H[int(RING_A[0] / S.REIHE)] - .45 - HOCH["A"], *(S.H[SCHNITT_REIHEN[n]] - .45 - DURCHLASS[n] for n in OEFFNUNG)); r.append(ok(luft >= .3, f"Tunnel: {TUNNEL_BREIT} m breit, {DURCHLASS['heim']} m hoch; Zufahrt {(OEFFNUNG['zufahrt'][1](0) - OEFFNUNG['zufahrt'][0](0)) * S.radius(PI, 0):.1f} m breit, {DURCHLASS['zufahrt']} m hoch; über den Decken bleiben mindestens {luft:.2f} m bis zur Tribüne"))
    r.append(ok(z["unten"]["umkleide"][0] >= 80 and z["unten"]["umkleide"][1] >= 70 and SUCHE("Duschen Heim")["n"] >= 20 and SUCHE("Duschen Gast")["n"] >= 20, f"Umkleiden: Heim {z['unten']['umkleide'][0]} Plätze auf {z['unten']['umkleideflaeche'][0]:.0f} m², Gast {z['unten']['umkleide'][1]} auf {z['unten']['umkleideflaeche'][1]:.0f} m², je {SUCHE('Duschen Heim')['n']} Duschen; Pressezentrum {z['unten']['presse']} Arbeitsplätze"))
    m = [x for _, l in PLAN["treppen"] for x in l]; r.append(ok(max(x[1] for x in m) <= .1781 and min(x[2] for x in m) >= 1.55, f"{len(TREPPEN)} Treppen und {len(LIFTE)} Aufzugsgruppen zum unteren Umlauf, Stufen {max(x[1] for x in m) * 100:.1f} cm; Rampe {S.GELAENDE / RAMPE[2]:.0f} m lang mit {RAMPE[2]:.0%}, {PLAN['rampe'][0] - RING_D:.0f} m davon überdeckt"))
    r.append(ok(STRASSE[1] - STRASSE[0] >= 6.5 and RING_D - RING_C[1] >= 19, f"Ringstraße {STRASSE[1] - STRASSE[0]:.1f} m breit, {HOCH['strasse']} m hoch; Hof {RING_D - RING_C[1]:.0f} m tief vor {PLAN['dock']} Laderampen und {PLAN['tv']} Übertragungswagen; Fahrzeuge: " + ", ".join(f"{R['name']} {R['n']}" for R in RAEUME if R["art"] in ("bus", "auto", "karren", "rettung"))))
    r.append(ok(all(R["n"] > 0 for R in RAEUME if R["art"] in ("bus", "auto", "karren", "rettung", "lueftung", "kaelte", "heizung", "trafo", "notstrom", "akku", "sanitaet", "zellen", "behandlung", "lager")), f"jede Anlage steht frei von Stützen {[R['name'] for R in RAEUME if R['n'] == 0 and R['art'] in ('bus', 'auto', 'karren', 'rettung', 'lueftung', 'kaelte', 'heizung', 'trafo', 'notstrom', 'akku', 'sanitaet', 'zellen', 'behandlung', 'lager')]}"))
    return all(r)


def svg():
    """Plan des Untergeschosses, Räume nach Gruppe gefärbt und beschriftet."""
    X = 158 if form.OVAL else 152; hexe = lambda c: "#%02x%02x%02x" % tuple(round(v * 255) for v in FARBEN["r_" + c]); o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-X} {-X} {2 * X} {2 * X + 30}" font-family="Helvetica,Arial,sans-serif"><title>Untergeschoss, 1 Einheit = 1 m</title><rect x="{-X}" y="{-X}" width="{2 * X}" height="{2 * X + 30}" fill="#f4f1ea"/><polygon points="{" ".join(f"{x},{y}" for x, y in form.linie(umlaeufe.FASSADE))}" fill="#cfc4ae" stroke="#8a7648"/>']
    viel = lambda p, f, r="#fff", w=.3: o.append(f'<polygon points="{" ".join(f"{a:.2f},{b:.2f}" for a, b in p)}" fill="{f}" stroke="{r}" stroke-width="{w}"/>'); ring = lambda r0, r1, c: (viel([umlaeufe.pol(math.radians(t), r1, 0)[::2] for t in range(0, 360, 2)], c), viel([umlaeufe.pol(math.radians(t), r0, 0)[::2] for t in range(0, 360, 2)], "#dfe0dc"))
    t, w, _ = RAMPE; a = rampenort()[1]; viel([a(u, r, 0)[::2] for u, r in ((-w / 2, 132), (w / 2, 132), (w / 2, 160), (-w / 2, 160))], "#8f9092"); h = [umlaeufe.pol(math.radians(HOF[0] + (HOF[1] - HOF[0]) * i / 20), r, 0)[::2] for r, l in ((118, range(21)), (RING_D, range(20, -1, -1))) for i in l]; viel(h, "#8f9092", "none"); ring(*STRASSE, "#8f9092")
    viel([S.P(2 * PI * i / 240, RING_A[0]) for i in range(240)], "#b9b3a4", "#777"); viel([S.P(2 * PI * i / 240, 0) for i in range(240)], "#5b9a45", "#333"); o.append(f'<rect x="{-S.FX:.2f}" y="{-S.FZ:.2f}" width="{2 * S.FX:.2f}" height="{2 * S.FZ:.2f}" fill="none" stroke="#fff" stroke-width=".6"/>')
    for n, (l, r) in OEFFNUNG.items(): e = 47.4 if n == "zufahrt" else RING_A[1]; viel([S.P(f(d), d) for f, q in ((l, (0, 6, 12, 18, e)), (r, (e, 18, 12, 6, 0))) for d in q], "#8f9092" if n == "zufahrt" else "#dfe0dc", "none")
    for k in TREPPEN: a = S.am_kreis(k); viel([a(u, r, 0)[::2] for u, r in ((-3.9, 121.5), (3.9, 121.5), (3.9, 125), (-3.9, 125))], "#c4552d")
    for k in LIFTE: a = S.am_kreis(k); viel([a(u, r, 0)[::2] for u, r in ((-2.6, 119.9), (2.6, 119.9), (2.6, 122.5), (-2.6, 122.5))], "#4b3f8f")
    for R in RAEUME: viel(R["poly"], hexe(R["gruppe"]))
    for _, g, p, *_ in PLAN["felder"]: viel(p, hexe(g))
    for n, x, z, f, b, tf in daten()["namen"]:
        quer = b > tf * 1.15; g = math.degrees(f) + (90 if quer else 0); g = (g + 90) % 180 - 90; platz = (b if quer else tf) - 1; gr = min(2.7, platz / (.52 * len(n)), (tf if quer else b) * .5); o.append(f'<text transform="translate({x:.1f} {z:.1f}) rotate({g:.1f})" y="{gr * .35:.2f}" font-size="{gr:.2f}" text-anchor="middle" fill="#1b2220">{n}</text>')
    T = lambda x, y, s, g=3.4, c="#fff", r=0: o.append(f'<text transform="translate({x:.1f} {y:.1f}) rotate({r})" font-size="{g}" text-anchor="middle" fill="{c}">{s}</text>'); T(0, 2, "Spielfeld", 5); x, y = S.P((OEFFNUNG["heim"][0](0) + OEFFNUNG["heim"][1](0)) / 2, -4); T(x, y, "Tunnel Heim", 2.8); x, y = S.P((OEFFNUNG["gast"][0](0) + OEFFNUNG["gast"][1](0)) / 2, -2); T(x, y, "Tunnel Gast", 2.8); a = rampenort()[1]; x, _, y = a(0, 146, 0); T(x - 2, y + 9, "Rampe zur Straße", 3.4, "#222")
    for i, (g, n) in enumerate((*GRUPPEN, ("", "Treppen"), ("lift", "Aufzüge"))): x, y = -146 + 60 * (i % 5), X - 4 + 9 * (i // 5); o.append(f'<rect x="{x}" y="{y}" width="5" height="5" fill="{"#c4552d" if not g else "#4b3f8f" if g == "lift" else hexe(g)}"/><text x="{x + 7}" y="{y + 4.2}" font-size="4.4" fill="#222">{n}</text>')
    return "\n".join(o + ["</svg>"])
