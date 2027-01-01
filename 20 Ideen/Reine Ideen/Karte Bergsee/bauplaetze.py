"""Karte Bergsee: Bauplätze für große Gebäude, Schulen, Kirchen, Parks und Gewerbe in der Stadt.

Vorgabe (Simon, 01.01.2027): vor den Gassen zuerst die großen Gebäude und Plätze festlegen; was er genannt hat, steht unten mit „S“. Mit „C“ stehen Vorschläge von Claude. Lage und Maße sind durchweg Entwurf.
Arena und Fußballstadion haben die Maße ihrer eigenen Modelle (20 Ideen/Gebäude). Jede Zeile: Name, Art, Herkunft, Mitte x, y, Länge, Breite, Drehung in Grad (Länge zeigt dorthin, 0 = Osten, 90 = Süden), Baukörper (u, v, Länge, Breite, Höhe) von der Mitte aus, Text.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import gelaende as G, verkehr as V

ART = dict(kultur=("Kultur und Freizeit", "#c2557a"), sport=("Sport und Arena", "#dd8a2c"), schule=("Schulen", "#4a74b8"), amt=("Stadt und Hilfe", "#8b6a3a"), handel=("Handel", "#9a5fae"), kirche=("Kirchen", "#7a1f2b"), gewerbe=("Gewerbe und Technik", "#6f7a86"), gruen=("Parks und Friedhof", "#5d9a48"), antik=("Römische Bauten", "#2f8a80"))
JAHRGANG = .0115      # Anteil eines Geburtsjahrgangs an allen Einwohnern; Deutschland 2025: 18,6 % unter 20 Jahren, also 0,93 % je Jahrgang, hier etwas mehr, weil die Stadt jünger sein soll
HOF_GRUND, HOF_WEITER = 8, 5      # m² Schulhof je Kind


def schule(n, grund=True, ecke=1):
    """Grundstück und Baukörper einer Schule für n Kinder: dreigeschossiger Winkel an zwei Seiten, der Rest ist Hof."""
    hof = n * (HOF_GRUND if grund else HOF_WEITER); l = max(70, round((hof * 2.15) ** .5 * 1.12 / 5) * 5); b = max(60, round(l * .88 / 5) * 5); t = 15
    return l, b, [(0, -b / 2 + t / 2 + 3, l - 6, t, 15), (ecke * (l / 2 - t / 2 - 3), t / 2 + 1, t, b - t - 8, 15)], n


def kirche(l=52): return l + 22, 46, [(4, 0, l, 17, 17), (l * .18, 0, 13, 28, 17), (-l / 2 - 1, 0, 10, 10, 46)]


def amphitheater(a=66.5, b=50.5, ai=34.5, bi=19.2, n=36):
    """Oval wie in Nîmes (133 x 101 m, Arena 69 x 38 m, 21 m hoch): drei Ränge, jeder aus n Stücken."""
    aus = []
    for i, h in enumerate((21, 14, 7)):
        t0, t1 = i / 3, (i + 1) / 3; A = [(a + (ai - a) * t, b + (bi - b) * t) for t in (t0, t1)]; w = np.linspace(0, 2 * np.pi, n + 1); P0, P1 = (np.c_[x * np.cos(w), y * np.sin(w)] for x, y in A)
        for c in range(n):
            s = P0[c + 1] - P0[c]; m = (P0[c] + P0[c + 1] + P1[c] + P1[c + 1]) / 4; r = s / np.hypot(*s); q = np.array([-r[1], r[0]]); aus.append((*m.round(2), round(float(np.hypot(*s)), 2), round(abs(float((P0[c] + P0[c + 1] - P1[c] - P1[c + 1]) @ q)) / 2 + .3, 2), h, round(float(np.degrees(np.arctan2(r[1], r[0]))), 2)))
    return aus


def tempelruine():
    """Ruine eines Tempels in der Größe der Maison Carrée (Podium 32 x 15 m, 2,7 m hoch, Säulen 9 m). Eingang nach Westen zum Kloster; zwölf Säulen stehen, der Rest ist Stumpf oder fehlt."""
    aus = [(0, 0, 26.5, 15, 2.7), (15.5, 0, 5, 9, 1.4)]; hoch = {(0, j): 11.7 for j in range(6)} | {(1, 0): 11.7, (1, 5): 7.5, (2, 0): 11.7, (2, 5): 11.7, (3, 0): 11.7, (4, 0): 5.2, (4, 5): 4.1, (6, 0): 11.7, (7, 5): 4.6, (8, 0): 3.8, (10, 0): 6.4, (10, 5): 11.7, (10, 2): 4.4}
    aus += [(12.3 - 2.46 * i, -6.4 + 2.56 * j, 1.1, 1.1, h) for (i, j), h in hoch.items()]      # Säulen, sechs in der Front, elf an den Seiten
    return aus + [(-4, 4.6, 10, .9, 6.5), (-6, -4.6, 6, .9, 4.2), (-12, 1, .9, 7, 5.4), (20, 11, 4, 1.1, 1.1), (8, 15, 1.1, 5, 1.1), (-9, -14, 6, 1.2, 1.2), (-20, 9, 2.4, 2, 1.3)]      # Reste der Cella und herabgestürzte Trommeln


G1, G2, G3, G4, G5, G6, G7, G8, G9 = (schule(n) for n in (290, 290, 340, 260, 270, 220, 200, 200, 120)); GYM, GES = schule(800, False), schule(850, False)
P = [
    ("Fußballstadion am Wasser", "sport", "S", None, None, 234, 171, None, [(0, 72, 208, 12, 18), (0, -62, 124, 33, 27), (84, -2, 36, 130, 27), (-84, -2, 36, 130, 27), (0, 50, 130, 32, 27), (82, -72, 24, 16, 38), (-82, -72, 24, 16, 38)], "31.073 Plätze. Tribüne zur Straße in der Häuserzeile, Glasfront direkt am See."),
    ("Arena zwischen den Häusern", "sport", "S", 16985, 42600, 170, 130, 0, [(0, 2, 118, 104, 22), (-72, 40, 18, 16, 20), (72, 40, 18, 16, 20)], "rund 11.000 Plätze, Glasfront nach Süden zur Straße, links und rechts Häuser."),
    ("Kurpark mit Kurhaus", "gruen", "S", 16645, 40910, 360, 120, 23, [(0, 42, 90, 26, 16), (-130, 40, 40, 24, 12), (0, -30, 16, 16, 9)], "Kurhaus, Trinkhalle und Musikpavillon, direkt am See."),
    ("Stadtpark", "gruen", "S", 17760, 44140, 580, 370, 0, [(-170, -110, 96, 14, 9), (170, -110, 84, 28, 25), (0, 60, 18, 18, 10)], "rechteckig, mit Orangerie, Palmenhaus, Teich, Alleen, Spielplätzen und Cafés nach dem Vorbild des Parks am Footballstadion, ohne Stadion."),
    ("Oper", "kultur", "S", 17225, 43135, 125, 80, 0, [(0, 0, 118, 62, 30), (18, 0, 40, 74, 24)], "mit Opernplatz zur Südallee."),
    ("Großes Museum", "kultur", "S", 17225, 43330, 170, 105, 0, [(0, -40, 160, 18, 20), (0, 40, 160, 18, 20), (-71, 0, 18, 62, 20), (71, 0, 18, 62, 20), (0, 0, 30, 62, 26)], "vier Flügel um zwei Höfe."),
    ("Kino", "kultur", "S", 17225, 42700, 70, 45, 75, [(0, 0, 64, 38, 17)], "Lichtspielhaus der Belle Époque an der Seeallee."),
    ("Rathaus", "amt", "S", 18275, 43054, 95, 50, 0, [(0, 0, 90, 44, 20), (0, -12, 12, 12, 62)], "mit Turm am Marktplatz."),
    ("Marktplatz", "platz", "S", 18275, 42975, 120, 90, 0, [], "Wochenmarkt zwischen Dom und Rathaus."),
    ("Shoppingmall", "handel", "S", 17055, 42838, 165, 100, -9.2, [(0, 0, 158, 92, 22)], "als Galerie mit Glasdach hinter einer historischen Fassade, zwischen Bahnhof und Sternplatz."),
    ("Supermarkt West", "handel", "S", 16235, 43090, 100, 70, 72, [(0, -12, 90, 40, 8)], "mit Stellplätzen an der Weststraße."),
    ("Supermarkt Ost", "handel", "S", 21190, 43220, 100, 70, 58, [(0, -12, 90, 40, 8)], "mit Stellplätzen nahe dem Ostplatz."),
    ("Schulzentrum", "schule", "S", 19740, 44010, 380, 230, -8, [(-150, -85, 60, 40, 12), (-60, -85, 90, 40, 15), (60, -85, 110, 40, 15), (150, -60, 50, 90, 15), (-150, 60, 60, 80, 15), (-40, 75, 90, 50, 12), (70, 75, 60, 45, 12)], "alle Schulformen: Grund-, Förder-, Haupt- und Realschule, Gesamtschule, Gymnasium und Berufsschule, dazu Mensa und Dreifachhalle."),
    ("Grundschule Altstadt West", "schule", "S", 17607, 42250, *G1[:2], 90, G1[2], G1[3]), ("Grundschule Altstadt Ost", "schule", "S", 19130, 43090, *G2[:2], 0, G2[2], G2[3]), ("Grundschule Bahnhofsviertel", "schule", "S", 16740, 42200, *G3[:2], 72, G3[2], G3[3]),
    ("Grundschule Hafenviertel", "schule", "S", 17330, 42090, *G4[:2], 75, G4[2], G4[3]), ("Grundschule Barockviertel", "schule", "S", 17600, 43420, *G5[:2], 0, G5[2], G5[3]), ("Grundschule Südviertel", "schule", "S", 18440, 43760, *G6[:2], 106, G6[2], G6[3]),
    ("Grundschule Theaterviertel", "schule", "S", 17110, 43690, *G7[:2], 0, G7[2], G7[3]), ("Grundschule Ostviertel", "schule", "S", 21020, 42090, *G8[:2], 60, G8[2], G8[3]), ("Grundschule Westviertel", "schule", "S", 16200, 42860, *G9[:2], 72, G9[2], G9[3]),
    ("Gymnasium am Barockviertel", "schule", "S", 17900, 43560, *GYM[:2], 0, GYM[2], GYM[3]), ("Gesamtschule Ost", "schule", "S", 20830, 42510, *GES[:2], 59, GES[2], GES[3]),
    ("Hauptfriedhof", "gruen", "S", 21640, 43560, 440, 390, -48.5, [(0, -170, 40, 20, 12)], "mit Kapelle und alten Alleen, außerhalb des Stadtrings."),
    ("Baumarkt mit Gartencenter", "handel", "S", 16350, 43530, 180, 140, 0, [(-20, -30, 115, 62, 10), (62, -30, 38, 62, 7)], "Parkplatz davor, heutige Bauweise."), ("Cash & Carry", "handel", "S", 16325, 42660, 150, 120, 72, [(0, -24, 110, 62, 10)], "Großmarkt neben der Industrie, heutige Bauweise."), ("Möbelhaus", "handel", "S", 16690, 43530, 170, 140, 0, [(0, -28, 120, 70, 16)], "mit Parkplatz, heutige Bauweise."),
    ("Fachmärkte", "handel", "S", 16735, 43800, 160, 140, 0, [(0, -50, 145, 32, 8), (-58, 18, 32, 90, 8)], "Drogerie, Tierhandel, Elektro, Schuhe, Sport, Getränke, Bau- und Hobbybedarf; heutige Bauweise."),
    ("Schwimmbad", "sport", "S", 21418, 43290, 150, 125, -49, [(-25, 32, 90, 48, 13)], "Hallenbad mit Freibad."), ("Kletterpark", "sport", "S", 21513, 43181, 110, 125, -49, [(0, 38, 50, 36, 17)], "Kletterhalle und Seilgarten."), ("Bowlinghalle", "sport", "S", 21608, 43112, 90, 70, -49, [(0, 8, 62, 40, 9)], "neben Schwimmbad und Kletterpark am Stadtring."),
    ("Autohäuser", "handel", "S", 16390, 43850, 290, 90, 0, [(-100, -12, 55, 34, 8), (0, -12, 55, 34, 8), (100, -12, 55, 34, 8)], "drei Häuser mit Werkstatt, heutige Bauweise."),
    ("Industriegebiet mit Güterbahnhof", "gewerbe", "S", 16225, 42300, 400, 230, 72, [(-120, -55, 120, 70, 14), (20, -55, 120, 70, 14), (140, -55, 80, 70, 14), (-60, 70, 240, 30, 10), (130, 60, 70, 50, 16)], "am Gleis, mit Bahnwerkstatt."),
    ("Läden und Gewerbe Ost", "handel", "S", 21800, 42650, 200, 130, 62, [(-50, -35, 80, 45, 8), (50, -35, 80, 45, 8), (-60, 45, 50, 26, 8)], "kleiner Baumarkt, Drogerie, Gartencenter, Tankstelle und Ladepark."),
]
_K = kirche
for n, a, x, y, w, l in (("Stadtkirche", "Altstadt", 18640, 43030, -8, 60), ("Hafenkirche", "Hafenviertel", 17335, 41840, -15, 50), ("Kurkapelle", "Kurviertel", 16480, 41240, -30, 40), ("Kirche am Bahnhof", "Bahnhofsviertel", 17010, 42240, -12, 55), ("Nordkirche", "Bahnhofsviertel", 16800, 41700, -12, 48), ("Theaterkirche", "Theaterviertel", 17270, 43640, 0, 50), ("Hofkirche", "Barockviertel", 17640, 43190, 0, 58), ("Pfarrkirche am Park", "Barockviertel", 18165, 43700, 0, 48), ("Südkirche", "Südviertel", 18640, 43850, 0, 50), ("Mühlenkirche", "Mühlenviertel", 19150, 43860, 0, 48), ("Ostkirche", "Ostviertel", 21340, 42900, 0, 55), ("Kirche an der Ostallee", "Ostviertel", 21400, 41760, 0, 45), ("Westkirche", "Westviertel", 16420, 42960, 0, 50), ("Hangkapelle", "Westhang", 15720, 42600, 0, 30), ("Feldkapelle", "Südrand", 17700, 44560, 0, 30), ("Seekapelle", "Ostrand", 21240, 41050, 0, 30)): P.append((n, "kirche", "S", x, y, *_K(l)[:2], w, _K(l)[2], a))
P += [
    ("Krankenhaus", "amt", "C", 21450, 42590, 250, 210, 0, [(0, -70, 200, 24, 20), (-70, 15, 24, 120, 20), (0, 15, 24, 120, 20), (70, 15, 24, 120, 20)], "rund 300 Betten, mit Garten und Notaufnahme."),
    ("Feuerwache", "amt", "S", 19418, 43810, 110, 70, 7, [(0, -12, 90, 24, 12), (-38, 18, 12, 12, 24)], "an der Ecke B 5 und L 3, Ausfahrt auf den Zubringer L 3."), ("Polizei", "amt", "C", 17240, 44330, 70, 50, 0, [(0, 0, 60, 34, 16)], ""),
    ("Gericht und Hauptpost", "amt", "C", 17850, 43300, 110, 65, 28, [(0, 0, 100, 52, 20)], ""), ("Stadtbibliothek und Volkshochschule", "kultur", "C", 17050, 43330, 90, 60, 0, [(0, 0, 80, 46, 19)], ""), ("Schauspielhaus", "kultur", "C", 17060, 43140, 80, 55, 0, [(0, 0, 72, 42, 22)], "für Theater, Konzerte und die Musikschule."),
    ("Markthalle", "handel", "C", 18530, 43610, 90, 50, 28, [(0, 0, 82, 42, 15)], "aus Eisen und Glas."), ("Busbahnhof", "gewerbe", "C", 16630, 43115, 130, 40, 70, [(0, 0, 110, 8, 5)], "auf der Westseite des Bahnhofs, dort dürfen Autos fahren."),
    ("Straßenbahnhof", "gewerbe", "C", 16420, 43310, 170, 95, 0, [(0, -8, 140, 62, 10)], "Halle und Werkstatt für Straßenbahnen und Busse."), ("Sportplätze", "sport", "C", 20600, 43760, 240, 170, -44, [(0, 72, 60, 14, 6)], "Laufbahn, zwei Spielfelder und Vereinsheim, auch für das Schulzentrum."),
    ("Bauhof und Wertstoffhof", "gewerbe", "C", 16560, 44195, 150, 110, 5, [(-30, -30, 70, 28, 8), (45, 20, 30, 50, 8)], ""), ("Stadtwerke und Umspannwerk", "gewerbe", "C", 16760, 44190, 130, 110, 5, [(-20, -28, 60, 30, 12)], ""),
    ("Klärwerk", "gewerbe", "C", 18720, 44960, 220, 150, 100, [(-70, -40, 50, 30, 9)], "unterhalb der Stadt, das gereinigte Wasser geht in den Fluss und nie in den See."),
    ("Römisches Bad", "antik", "S", 16590, 41125, 120, 90, 28, [(0, -6, 36, 4, 9), (0, 20, 36, 4, 9), (-16, 7, 4, 22, 9), (16, 7, 4, 22, 9), (38, 7, 36, 30, 11), (-38, 7, 36, 30, 11), (0, -30, 62, 18, 15), (42, -28, 9, 14, 12)], "Vorbild Bath: offenes Großes Bad, heilige Quelle, kleiner Tempel, Ost- und Westbad; davor eine Trinkhalle aus dem 18. Jahrhundert."),
    ("Römisches Amphitheater", "antik", "S", 17100, 43492, 150, 118, 0, amphitheater(), "in der Größe von Nîmes: 133 × 101 m, 21 m hoch, Arena 69 × 38 m, rund 20.000 Plätze."),
    ("Römische Tempelruine", "antik", "S", 20475, 43195, 70, 50, 170, tempelruine(), "am östlichen Ende des Klosterparks, Blickachse zur Klosterkirche; Podium 27 × 15 m, neun Meter hohe Säulen."),
    ("Feuerwache West", "amt", "S", 16243, 43268, 60, 46, 72, [(-4, -8, 46, 20, 9), (22, 12, 9, 9, 18)], "kleine zweite Wache mit drei Toren, Ausfahrt auf die Weststraße S 3."),
]
MAERKTE = ("Baumarkt mit Gartencenter", "Cash & Carry", "Möbelhaus", "Fachmärkte", "Autohäuser")      # heutige Bauweise mit Parkplätzen und Baumreihen (Simon)
STADION = ((17167, 41100), (-.585, .811))      # Punkt am Ufer, Richtung vom Wasser zur Straße
EINKAUF = [(17885, 41795, 0), (17945, 42080, 300), (17985, 42420, 300), (17985, 42870, 120), (18205, 42965, 0)]      # Haupteinkaufsstraße: Fähranleger, Dom, Marktplatz
EINKAUF_BREITE = 16
SCHULFORMEN = [("Grundschule", 170), ("Förderschule", 140), ("Hauptschule", 260), ("Realschule", 480), ("Gesamtschule", 900), ("Gymnasium", 750), ("Berufsschule", 1050)]


def _dreh(m, w): w = np.radians(w); r = np.array([np.cos(w), np.sin(w)]); s = np.array([-r[1], r[0]]); return lambda u, v: np.asarray(m, float) + r * u + s * v
def _eck(f, u, v, l, b): return np.array([f(u + i * l / 2, v + j * b / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def anlegen(s):
    """Alle Bauplätze als Flächen und Baukörper."""
    aus = []; see = V.gleich(s["see"], 5); nr = 0
    for name, art, von, x, y, l, b, w, bau, text in P:
        if x is None:      # Stadion: die Wasserseite (v = -93) liegt genau auf der Uferlinie
            u = see[np.hypot(*(see - STADION[0]).T).argmin()]; n = np.array(STADION[1]) / np.hypot(*STADION[1]); m = u + n * 93.4; x, y = m; w = np.degrees(np.arctan2(-n[0], n[1])); f = _dreh(m, w); grund = _eck(f, 0, -7.8, l, b)
        else: f = _dreh((x, y), w); grund = _eck(f, 0, 0, l, b)
        kinder = text if isinstance(text, int) else None; nr += 1
        aus.append(dict(roh=bau, nr=nr, name=name, art=art, von=von, mitte=grund.mean(0), w=w, l=l, b=b, grund=grund, bau=[dict(p=_eck(_dreh(f(*q[:2]), w + (q[5] if len(q) > 5 else 0)), 0, 0, *q[2:4]), m=f(*q[:2]), l=q[2], b=q[3], h=q[4], w=w + (q[5] if len(q) > 5 else 0)) for q in bau], kinder=kinder, text="" if kinder else text, ha=l * b / 1e4))
        if kinder: aus[-1]["hof"] = (l * b - sum(q[2] * q[3] for q in bau)) * .8
    return dict(plaetze=aus, einkauf=V.ausrunden(EINKAUF))


def pruefen(s, k, m=4):
    """Liegt jeder Bauplatz ganz in einem Viertel, frei von Wasser, Straßen, Gleisen und Nachbarn? Gibt Verstöße zurück."""
    from karte import innen
    B = s["bau"]["plaetze"]; alt = {w["id"]: w for w in k["verkehr"]["wege"]}; fehler = []; zu = lambda p: np.vstack([p, p[:1]]); belegt = {}
    linien = [(w["nr"], w["p"], w["breite"] / 2 + 3) for w in s["wege"]] + [(w["id"], w["p"], w["breite"] / 2 + 8) for w in s["gleise"]] + [(i, z, 15) for i in ("uferstrasse", "zubringer", "bergstrasse") for z in V._zuege(alt[i], ~alt[i]["tunnel"])] + [("Fluss", s["fluss"], 45)] + [("Bach", p, 12) for p in s["baeche"][:-1]] + [("Einkaufsstraße", s["bau"]["einkauf"], EINKAUF_BREITE / 2)]
    baum = [(n, cKDTree(V.gleich(p, 4)), d) for n, p, d in linien]; sperr = [(q["name"], q["p"]) for q in s["plaetze"]] + [("Kathedrale", s["kathedrale"]["grund"]), ("Klosterpark", s["kloster"]["park"]), ("Bahnhof", s["bahnhof"]["gelaende"])]
    for q in B:
        f = _dreh(q["mitte"], q["w"]); u, v = np.meshgrid(np.arange(-q["l"] / 2, q["l"] / 2 + .1, m), np.arange(-q["b"] / 2, q["b"] / 2 + .1, m)); p = np.array([f(a, c) for a, c in zip(u.ravel(), v.ravel())]); stadion = q["name"].startswith("Fußball")
        for n, t, d in baum:
            if (t.query(p)[0] < d).any() and not (stadion and n == "B 11"): fehler.append((q["name"], n, round(float(d - t.query(p)[0].min()))))
        for n, r in sperr:
            if not (n == "Klosterpark" and q["name"] == "Römische Tempelruine") and innen(zu(np.asarray(r)), p[:, 0], p[:, 1]).any(): fehler.append((q["name"], n))
        if not stadion and innen(s["see"], p[:, 0], p[:, 1]).any(): fehler.append((q["name"], "See"))
        for z in {tuple(a) for a in (p // m).astype(int)}:
            if belegt.setdefault(z, q["name"]) != q["name"]: fehler.append((q["name"], belegt[z])); break
        c = [v["name"] for v in s["viertel"] if sum(innen(r, *q["mitte"][:, None]).sum() for r in v["ringe"]) % 2]; q["viertel"] = c[0] if c else "?"
        ecken = {tuple(v["name"] for v in s["viertel"] if sum(int(innen(r, np.array([e[0]]), np.array([e[1]])).sum()) for r in v["ringe"]) % 2) for e in q["grund"]}
        if not stadion and ecken != {(q["viertel"],)}: fehler.append((q["name"], "Viertel", q["viertel"], ecken))
        q["gefaelle"] = float(np.ptp(s["hoehe"](p)))
    return fehler


def bedarf(ew):
    j = ew * JAHRGANG; return dict(jahrgang=round(j), grund=round(j * 4), mittel=round(j * 6), oben=round(j * 3 * .4), beruf=round(j * 3 * .6))


def _reihe(f, a, b, d=11): a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.hypot(*(b - a)) // d)); return [f(*(a + (b - a) * i / n)) for i in range(n + 1)]
def _ell(f, u, v, a, b, n=40): w = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.array([f(u + a * np.cos(x), v + b * np.sin(x)) for x in w])


def gruenanlagen(s):
    """Wege, Wasser, Beete und Bäume in Stadtpark, Kurpark und Friedhof. Linien: (Breite, Punkte)."""
    B = {q["name"]: q for q in s["bau"]["plaetze"]}; wege, wasser, beete, baum = [], [], [], []; rng = np.random.default_rng(7)
    def streuen(q, n, frei):
        f = _dreh(q["mitte"], q["w"]); da = np.array(baum) if baum else np.zeros((0, 2)); neu = []
        for u, v in zip(rng.uniform(-q["l"] / 2 + 6, q["l"] / 2 - 6, n), rng.uniform(-q["b"] / 2 + 6, q["b"] / 2 - 6, n)):
            if frei(u, v) and not any(abs(u - b_[0]) < b_[2] / 2 + 7 and abs(v - b_[1]) < b_[3] / 2 + 7 for b_ in q["roh"]): neu.append(f(u, v))
        baum.extend(x for i, x in enumerate(neu) if (not len(da) or np.hypot(*(da - x).T).min() > 7) and (i == 0 or np.hypot(*(np.array(neu[:i]) - x).T).min() > 7))
    # Stadtpark: zwei Hauptalleen, zwei Diagonalen, ein Rundweg mit vier Reihen Bäumen, Teich, Festwiese, Rosengarten, Spielplätze
    q = B["Stadtpark"]; f = _dreh(q["mitte"], q["w"]); L, H = q["l"] / 2, q["b"] / 2; wege += [(16, np.array([f(-L, 0), f(L, 0)])), (16, np.array([f(0, -H), f(0, H)])), (8, np.array([f(*e) for e in ((-L + 30, -H + 30), (L - 30, -H + 30), (L - 30, H - 30), (-L + 30, H - 30), (-L + 30, -H + 30))]))] + [(5, np.array([f(-L + 30, i * (H - 30)), f(0, 0), f(L - 30, i * (H - 30))])) for i in (-1, 1)]
    for a, b in (((-L + 8, 12), (-50, 12)), ((50, 12), (L - 8, 12)), ((12, -H + 8), (12, -45)), ((12, 95), (12, H - 8))):
        for i in (-1, 1): baum += _reihe(f, *((u, v * i) if abs(v) == 12 else (u * i, v) for u, v in (a, b)))
    for i in (-1, 1): baum += _reihe(f, (-L + 22, i * (H - 22)), (L - 22, i * (H - 22))) + _reihe(f, (i * (L - 22), -H + 34), (i * (L - 22), H - 34))
    wasser.append(_ell(f, 165, 88, 62, 34)); wasser.append(_ell(f, 0, 0, 13, 13)); beete += [_ell(f, -170, 90, 30, 30), _ell(f, -170, -70, 48, 14), _ell(f, 170, -66, 42, 12)]; wege.append((34, np.array([f(-6, 0), f(6, 0)])))
    streuen(q, 900, lambda u, v: min(abs(u), abs(v)) > 22 and abs(abs(v) - abs(u) * (H - 30) / (L - 30)) > 9 and abs(u) < L - 40 and abs(v) < H - 40 and ((u - 165) / 72) ** 2 + ((v - 88) / 44) ** 2 > 1 and np.hypot(u + 170, v - 90) > 58 and np.hypot(u, v) > 48 and not (v > 30 and abs(u + 80) < 42))
    # Kurpark: Promenade mit Musikpavillon
    q = B["Kurpark mit Kurhaus"]; f = _dreh(q["mitte"], q["w"]); wege += [(9, np.array([f(-172, 0), f(172, 0)])), (9, np.array([f(0, -58), f(0, 26)])), (5, np.array([f(-120, -48), f(-60, 22), f(0, 0), f(60, 22), f(120, -48)]))]; beete += [_ell(f, i, 8, 20, 7) for i in (-95, 95)]; wasser.append(_ell(f, 0, 12, 9, 9)); baum += [x for i in (-1, 1) for a in (-165, 25) for x in _reihe(f, (a, 8 * i - 4), (a + 140, 8 * i - 4))]; streuen(q, 260, lambda u, v: abs(v) > 18 and abs(u) > 12)
    # Hauptfriedhof: Achsenkreuz, Querwege, Alleen
    q = B["Hauptfriedhof"]; f = _dreh(q["mitte"], q["w"]); L, H = q["l"] / 2, q["b"] / 2; wege += [(9, np.array([f(-L + 10, 0), f(L - 10, 0)])), (9, np.array([f(0, -H + 42), f(0, H - 8)]))] + [(4, np.array([f(-L + 12, v), f(L - 12, v)])) for v in (-120, -60, 60, 120)] + [(4, np.array([f(u, -H + 12), f(u, H - 12)])) for u in (-140, -70, 70, 140)]
    for i in (-1, 1): baum += _reihe(f, (-L + 12, 8 * i), (L - 12, 8 * i), 12) + _reihe(f, (8 * i, -H + 48), (8 * i, H - 10), 12) + _reihe(f, (-L + 5, i * (H - 5)), (L - 5, i * (H - 5)), 12) + _reihe(f, (i * (L - 5), -H + 12), (i * (L - 5), H - 12), 12)
    # Römisches Bad: Großes Bad und heilige Quelle. Tempelruine: Allee vom Klostergarten, Wiese mit einzelnen Bäumen. Märkte: Baumreihen um die Parkplätze
    q = B["Römisches Bad"]; f = _dreh(q["mitte"], q["w"]); wasser += [_eck(f, 0, 7, 24, 12), _ell(f, -42, -26, 9, 7)]; t = B["Römische Tempelruine"]; f = _dreh(t["mitte"], t["w"]); a = np.array((19945, 43290.)); z = f(30, 0); r_ = (z - a) / np.hypot(*(z - a)); n_ = np.array([-r_[1], r_[0]]); wege += [(8, np.array([a, z])), (4, np.array([f(30, 0), f(24, 18), f(0, 21), f(-26, 17), f(-28, 0), f(-26, -17), f(0, -21), f(24, -18), f(30, 0)]))]
    for i in (-1, 1): baum += _reihe(lambda x, y: np.array([x, y]), a + r_ * 15 + n_ * 9 * i, z - r_ * 12 + n_ * 9 * i, 12)
    for m in MAERKTE:
        q_ = B[m]; f = _dreh(q_["mitte"], q_["w"]); l, b = q_["l"] / 2 - 5, q_["b"] / 2 - 5
        for i in (-1, 1): baum += _reihe(f, (-l, b * i), (l, b * i), 14) + _reihe(f, (l * i, -b + 14), (l * i, b - 14), 14)
    q = B["Hauptfriedhof"]; f = _dreh(q["mitte"], q["w"]); streuen(q, 420, lambda u, v: min(abs(v - a) for a in (-120, -60, 0, 60, 120)) > 6 and min(abs(u - a) for a in (-140, -70, 0, 70, 140)) > 6); return dict(wege=wege, wasser=wasser, beete=beete, baum=np.array(baum))


def wahr(s, _pf):
    """Alle Bauplätze in wahrer Größe. Helle Fläche = Grundstück, kräftig = möglicher Baukörper."""
    o = ['<g id="bauplaetze" stroke-linejoin="round">']; w = o.append; g = s["bau"]["gruen"]; e = s["bau"]["einkauf"]; w(f'<!-- Haupteinkaufsstraße, {V.strecke(e)[-1]:.0f} m, ohne Autos (Entwurf) --><path fill="none" stroke="#b98a4c" stroke-width="{EINKAUF_BREITE + 4}" d="{_pf(e)}"/><path fill="none" stroke="#f6dfb0" stroke-width="{EINKAUF_BREITE}" d="{_pf(e)}"/>')
    for q in s["bau"]["plaetze"]:
        f = "#f3e6c8" if q["art"] == "platz" else "#a5cf86" if q["art"] == "gruen" else ART[q["art"]][1]; kopf = f'<!-- {q["nr"]} {q["name"]}, {q["l"]:.0f} x {q["b"]:.0f} m' + (f', {q["kinder"]} Kinder, Hof {q["hof"]:.0f} m²' if q["kinder"] else "") + (" (Wunsch von Simon)" if q["von"] == "S" else " (Vorschlag von Claude, bestätigt)") + " -->"
        w(f'{kopf}<path fill="{f}" fill-opacity="{1 if q["art"] in ("platz", "gruen") else .34}" stroke="{"#a08a62" if q["art"] == "platz" else f if q["art"] != "gruen" else "#4d7f39"}" stroke-width="3"{"" if q["von"] == "S" else " stroke-dasharray=" + chr(34) + "14 8" + chr(34)} d="{_pf(q["grund"], True)}"/>')
    w('<g id="parkwege" fill="none" stroke="#f3ead2">' + "".join(f'<path stroke-width="{b}" d="{_pf(p)}"/>' for b, p in g["wege"]) + "</g>" + "".join(f'<path fill="#7fb2d6" d="{_pf(p, True)}"/>' for p in g["wasser"]) + "".join(f'<path fill="#d98aa0" d="{_pf(p, True)}"/>' for p in g["beete"]))
    for q in s["bau"]["plaetze"]: w("".join(f'<path fill="{ART[q["art"]][1] if q["art"] != "gruen" else "#a8785a"}" stroke="#2a2622" stroke-width="1.5" d="{_pf(b["p"], True, .05)}"/>' for b in q["bau"]))
    w("</g>"); return "\n".join(o)


def nummern(s):
    """Nummern für den Stadtplan: gefüllt = Simons Wunsch, weiß = Vorschlag von Claude, von Simon bestätigt."""
    o = []
    for q in s["bau"]["plaetze"]:
        f = "#8a6a30" if q["art"] == "platz" else ART[q["art"]][1]; x, y = q["mitte"] if q["ha"] > 1.3 or q["name"] in ("Marktplatz", "Rathaus") else q["grund"][q["grund"][:, 1].argmin()] + (0, -6); S = q["von"] == "S"; o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="36" fill="{f if S else "#fff"}" stroke="{"#fff" if S else f}" stroke-width="6"/><text x="{x:.0f}" y="{y + 16:.0f}" font-size="44" font-weight="700" stroke="none" fill="{"#fff" if S else f}">{q["nr"]}</text>')
    return "".join(o)


def liste(s, X, y, spalten=5, breite=1690):
    B = s["bau"]["plaetze"]; n = -(-len(B) // spalten); o = [f'<text x="{X}" y="{y}" font-size="120" font-weight="700">Große Gebäude und Plätze</text><text x="{X}" y="{y + 90}" font-size="70">Gefüllte Nummer: Wunsch von Simon. Weiße Nummer: Vorschlag von Claude, von Simon bestätigt.</text>']
    for i, q in enumerate(B): a, c = X + 40 + i // n * breite, y + 230 + i % n * 104; f = "#8a6a30" if q["art"] == "platz" else ART[q["art"]][1]; S = q["von"] == "S"; o.append(f'<circle cx="{a}" cy="{c - 20}" r="38" fill="{f if S else "#fff"}" stroke="{f}" stroke-width="6"/><text x="{a}" y="{c - 4}" font-size="44" font-weight="700" text-anchor="middle" fill="{"#fff" if S else f}">{q["nr"]}</text><text x="{a + 62}" y="{c + 2}" font-size="66">{q["name"].replace("&", "&amp;")}</text>')
    return "".join(o), 230 + n * 104


def daten(s):
    """Für die 3D-Ansicht: Baukörper als Kästen und Namen."""
    gross = ("Fußballstadion am Wasser", "Arena zwischen den Häusern", "Stadtpark", "Kurpark mit Kurhaus", "Oper", "Großes Museum", "Shoppingmall", "Schulzentrum", "Hauptfriedhof", "Krankenhaus", "Rathaus", "Industriegebiet mit Güterbahnhof", "Schwimmbad", "Römisches Bad", "Römisches Amphitheater", "Römische Tempelruine")
    return dict(klotz=[[round(float(b["m"][0]), 1), round(float(b["m"][1]), 1), b["l"], b["b"], round(float(np.radians(b["w"])), 3), b["h"], ART[q["art"]][1] if q["art"] != "antik" else "#d9c8a2"] for q in s["bau"]["plaetze"] for b in q["bau"]], orte=[[q["name"], *map(round, map(float, q["mitte"])), 3600 if q["name"] in gross else 1500] for q in s["bau"]["plaetze"]])


def werte(s, ew):
    B = s["bau"]["plaetze"]; return dict(bedarf=bedarf(ew), schulzentrum=dict(SCHULFORMEN), schulen={q["name"]: dict(kinder=q["kinder"], hof_m2=round(q["hof"])) for q in B if q["kinder"]}, plaetze=[dict(nr=q["nr"], name=q["name"], viertel=q["viertel"], ha=round(q["ha"], 2), l=q["l"], b=q["b"], wunsch=q["von"] == "S") for q in B], einkaufsstrasse_m=round(float(V.strecke(s["bau"]["einkauf"])[-1])))
