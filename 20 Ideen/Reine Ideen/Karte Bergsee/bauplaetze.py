"""Karte Bergsee: Bauplätze für große Gebäude, Schulen, Kirchen, Parks und Gewerbe in der Stadt.

Vorgabe (Simon, 01.01.2027): vor den Gassen zuerst die großen Gebäude und Plätze festlegen; was er genannt hat, steht unten mit „S“. Mit „C“ stehen Vorschläge von Claude. Lage und Maße sind durchweg Entwurf.
Arena und Fußballstadion haben die Maße ihrer eigenen Modelle (20 Ideen/Gebäude). Jede Zeile: Name, Art, Herkunft, Mitte x, y, Länge, Breite, Drehung in Grad (Länge zeigt dorthin, 0 = Osten, 90 = Süden), Baukörper (u, v, Länge, Breite, Höhe) von der Mitte aus, Text.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import gelaende as G, grossbauten as GB, verkehr as V

ART = dict(kultur=("Kultur und Freizeit", "#c2557a"), sport=("Sport, Bäder und Arena", "#dd8a2c"), schule=("Schulen", "#4a74b8"), amt=("Stadt und Hilfe", "#8b6a3a"), handel=("Handel", "#9a5fae"), kirche=("Kirchen", "#7a1f2b"), gewerbe=("Gewerbe und Technik", "#6f7a86"), gruen=("Parks, Friedhof und Camping", "#5d9a48"), antik=("Römische Bauten", "#2f8a80"), mittel=("Mittelalterliche Reste", "#7b6248"), hotel=("Hotels", "#b0533c"))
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


def aquaedukt(n=17, fehlt=(4, 5, 6, 11)):
    """Rest einer Wasserleitung: n Pfeiler, 10 m Abstand, 15 m hoch. Wo beide Nachbarn stehen, trägt der Bogen noch die Rinne."""
    u = [(i - (n - 1) / 2) * 10 for i in range(n)]; aus = [(x, 0, 3.4, 3.6, 5.2 if i in fehlt else 15) for i, x in enumerate(u) if i != 5]
    return aus + [(x + 5, 0, 6.6, 3.2, 15, 0, 11.4) for i, x in enumerate(u[:-1]) if i not in fehlt and i + 1 not in fehlt] + [(-31, 9, 7, 3, 1.6, 20), (-18, -8, 5, 3, 1.3, -35), (34, 8, 6, 3, 1.5, 50)]      # herabgestürzte Stücke


def gutshof():
    """Grundmauern eines römischen Gutshofs (Haupthaus 46 x 26 m, zwei Eckbauten, Säulengang, Hof): kniehoch, nur eine Ecke steht höher."""
    m = lambda u, v, l, b, h=.9: (u, v, l, b, h); aus = [m(0, -20, 46, .9), m(0, 4, 46, .9, .6), m(-23, -8, .9, 24), m(23, -8, .9, 24), m(-9, -12, .9, 16), m(8, -12, .9, 16, .7), m(0, -4, 30, .9, .6), m(-15, -12, 12, .9, .7), m(16, -12, 14, .9, .7)]
    aus += [m(i * 27, 6, 9, .9) for i in (-1, 1)] + [m(i * 27, 15, 9, .9, .6) for i in (-1, 1)] + [m(i * 31.5, 10.5, .9, 9.9) for i in (-1, 1)] + [m(i * 22.5, 10.5, .9, 9.9, .7) for i in (-1, 1)] + [m(-18 + 4 * i, 9, .7, .7, (3.6, 1, 3.6, .8, 3.6, 3.6, .7, 1.4, 3.6, .9)[i]) for i in range(10)]
    return aus + [(-20, -20, 7, 1, 4.6), (-23, -17, 1, 7, 3.8), (24, 24, 10, .9, .6), (-5, 27, 30, .9, .5)]


def burgruine():
    """Ruine einer Höhenburg: Bergfried mit 22 m, Außenwände des Palas, Ringmauer mit Lücken, Tor und Halsgraben-Seite nach Westen."""
    return [(-22, -6, 9, 9, 22), (16, -14, 24, 1.6, 9), (16, 0, 24, 1.6, 6.5), (4, -7, 1.6, 14, 8), (28, -7, 1.6, 14, 4), (-38, 0, 1.8, 30, 7), (-38, -24, 1.8, 9, 4), (-24, -30, 26, 1.8, 6), (12, -30, 30, 1.8, 3.5), (39, -12, 1.8, 30, 4.5), (36, 20, 1.8, 16, 2.5), (18, 30, 30, 1.8, 5), (-12, 30, 18, 1.8, 2), (-34, 24, 7, 7, 9), (-38, 15, 1.8, 5, 5), (4, 16, 11, 1, 2.2), (4, 23, 11, 1, 1.6)]


def stadtmauer(): return [(-32, 0, 26, 2.2, 8), (-14, 0, 10, 2.2, 5.5), (-3, 0, 12, 2.2, 8), (7, 0, 8, 8, 13), (19, 0, 16, 2.2, 8), (31, 0, 8, 2.2, 4), (40, 0, 9, 2.2, 2.2)]      # Mauerstück mit Türmchen
def stadttor(): return [(-9.5, 0, 9, 11, 24), (9.5, 0, 9, 11, 24), (0, 0, 10, 9, 17, 0, 5.5), (0, 0, 4, 4, 23, 0, 17)]      # zwei Türme, dazwischen der Torbogen mit Wehrgang und Dachreiter
def kapelle(): return [(-11, 0, 1, 9, 9), (0, -4.5, 21, 1, 5.5), (-5, 4.5, 11, 1, 3.5), (8, 4.5, 5, 1, 1.5), (11, -2.5, 1, 4, 4), (14, 2, 3, 1, .8), (-20, 12, 1, 14, .9), (0, 16, 40, .8, .9)]      # Giebel, Langhauswände und Rest der Friedhofsmauer
PFLEGE = (80, 60), [(0, -20, 74, 14, 9), (-30, 8, 14, 42, 9), (30, 8, 14, 42, 9)]      # zweigeschossig um einen Gartenhof
TANKE = (60, 40), [(-4, 6, 26, 14, 5.6), (14, -12, 22, 9, 4.6)]


G1, G2, G3, G4, G5, G6, G7, G8 = (schule(n) for n in (260, 260, 400, 230, 300, 220, 250, 200)); GYM, GES = schule(800, False), schule(850, False)
G1, G2, G3, G4, G5, G6, G7, G8, GYM, GES = ((*g[:3], n) for g, n in zip((G1, G2, G3, G4, G5, G6, G7, G8, GYM, GES), (280, 280, 430, 240, 300, 230, 260, 250, 880, 930)))      # mehr Kinder auf denselben Grundstücken, weil mit den gezeichneten Häusern mehr Menschen in der Stadt Platz haben; der Hof reicht weiter
P = [
    ("Fußballstadion am Wasser", "sport", "S", None, None, 234, 171, None, [(0, 72, 208, 12, 18), (0, -62, 124, 33, 27), (84, -2, 36, 130, 27), (-84, -2, 36, 130, 27), (0, 50, 130, 32, 27), (82, -72, 24, 16, 38), (-82, -72, 24, 16, 38)], "31.073 Plätze. Häuserfassade direkt an der Stadionstraße, Glasfront direkt am See."),
    ("Arena zwischen den Häusern", "sport", "S", 16985, 42653, 180, 126, 0, [(0, 9, 120, 104, 23), (-74.75, 46, 29.5, 16, 20), (74.75, 46, 29.5, 16, 20), (0, -56.5, 179, 12, 20), (-83.5, -6.25, 12, 88.5, 20), (83.5, -6.25, 12, 88.5, 20)], "rund 11.000 Plätze, Glasfront nach Süden direkt an der Passagenstraße. An den anderen drei Seiten ist sie von Häusern der Gründerzeit umbaut, von der Straße sieht man nur die Eingangshalle mit der LED-Front."),
    ("Kurpark mit Kurhaus", "gruen", "S", 16552, 40870, 620, 120, 25, [(110, 42, 90, 26, 16), (-30, 42, 40, 22, 12), (110, -30, 16, 16, 9), (-240, 38, 30, 16, 8)], "Kurhaus, Trinkhalle, Musikpavillon und Café, direkt am See. Der zweite Teil ist der Kurpark am Hang (70)."),
    ("Stadtpark", "gruen", "S", 17760, 44140, 580, 370, 0, [(-170, -110, 96, 14, 9), (170, -110, 84, 28, 25), (0, 60, 18, 18, 10)], "rechteckig, mit Orangerie, Palmenhaus, Teich, Alleen, Spielplätzen und Cafés nach dem Vorbild des Parks am Footballstadion, ohne Stadion."),
    ("Oper", "kultur", "S", 17225, 43135, 125, 80, 0, [(0, 0, 118, 62, 30), (18, 0, 40, 74, 24)], "mit Opernplatz zur Südallee."),
    ("Großes Museum", "kultur", "S", 17225, 43330, 170, 105, 0, [(0, -40, 160, 18, 20), (0, 40, 160, 18, 20), (-71, 0, 18, 62, 20), (71, 0, 18, 62, 20), (0, 0, 30, 62, 26)], "vier Flügel um zwei Höfe."),
    ("Kino", "kultur", "S", 17225, 42700, 70, 45, 75, [(0, 0, 64, 38, 17)], "Lichtspielhaus der Belle Époque an der Seeallee."),
    ("Rathaus", "amt", "S", 18275, 43054, 95, 50, 0, [(0, 0, 90, 44, 20), (0, -12, 12, 12, 62)], "mit Turm am Marktplatz."),
    ("Marktplatz", "platz", "S", 18275, 42975, 120, 90, 0, [], "Wochenmarkt zwischen Dom und Rathaus."),
    ("Shoppingmall", "handel", "S", 17055, 42838, 165, 100, -9.2, [(0, 0, 158, 92, 22)], "als Galerie mit Glasdach hinter einer historischen Fassade, zwischen Bahnhof und Sternplatz."),
    ("SB-Warenhaus West", "handel", "S", 16261, 42992, 420, 340, 72, [(-20, -92, 240, 136, 11), (-20, -18, 90, 14, 8), (165, -110, 50, 60, 8), (178, 142, 34, 18, 6), (130, 146, 30, 9, 5)], "Supermarkt für die ganze westliche Stadthälfte: 240 × 136 m Gebäude mit Ladenstraße, Markthalle und Getränkemarkt, rund 2.000 Stellplätze, Tankstelle und Waschstraße an der Weststraße S 3."),
    ("Supermarkt Ost", "handel", "S", 21190, 43220, 100, 70, 58, [(0, -12, 90, 40, 8)], "mit Stellplätzen nahe dem Ostplatz."),
    ("Schulzentrum", "schule", "S", 19740, 44010, 380, 230, -8, [(-150, -85, 60, 40, 12), (-60, -85, 90, 40, 15), (60, -85, 110, 40, 15), (150, -60, 50, 90, 15), (-150, 60, 60, 80, 15), (-40, 75, 90, 50, 12), (70, 75, 60, 45, 12)], "alle Schulformen: Grund-, Förder-, Haupt- und Realschule, Gesamtschule, Gymnasium und Berufsschule, dazu Mensa und Dreifachhalle."),
    ("Grundschule Altstadt West", "schule", "S", 17607, 42250, *G1[:2], 90, G1[2], G1[3]), ("Grundschule Altstadt Ost", "schule", "S", 19130, 43090, *G2[:2], 0, G2[2], G2[3]), ("Grundschule Bahnhofsviertel", "schule", "S", 16740, 42200, *G3[:2], 72, G3[2], G3[3]),
    ("Grundschule Hafenviertel", "schule", "S", 17330, 42090, *G4[:2], 75, G4[2], G4[3]), ("Grundschule Barockviertel", "schule", "S", 17600, 43420, *G5[:2], 0, G5[2], G5[3]), ("Grundschule Südviertel", "schule", "S", 18440, 43760, *G6[:2], 106, G6[2], G6[3]),
    ("Grundschule Theaterviertel", "schule", "S", 17110, 43690, *G7[:2], 0, G7[2], G7[3]), ("Grundschule Ostviertel", "schule", "S", 21020, 42090, *G8[:2], 60, G8[2], G8[3]), None,      # Nummer 22 (Grundschule Westviertel) ist frei, dort wohnt niemand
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
for n, a, x, y, w, l in (("Stadtkirche", "Altstadt", 18640, 43030, -8, 60), ("Hafenkirche", "Hafenviertel", 17335, 41840, -15, 50), ("Kurkapelle", "Kurviertel", 16480, 41240, -30, 40), ("Kirche am Bahnhof", "Bahnhofsviertel", 17010, 42240, -12, 55), ("Nordkirche", "Bahnhofsviertel", 16800, 41700, -12, 48), ("Theaterkirche", "Theaterviertel", 17270, 43640, 0, 50), ("Hofkirche", "Barockviertel", 17640, 43190, 0, 58), ("Pfarrkirche am Park", "Barockviertel", 18165, 43700, 0, 48), ("Südkirche", "Südviertel", 18640, 43850, 0, 50), ("Mühlenkirche", "Mühlenviertel", 19150, 43860, 0, 48), ("Ostkirche", "Ostviertel", 21340, 42900, 0, 55), ("Kirche an der Ostallee", "Ostviertel", 21400, 41760, 0, 45), (None,) * 6, ("Hangkapelle", "Westhang", 15720, 42600, 0, 30), ("Feldkapelle", "Südrand", 17700, 44560, 0, 30), ("Seekapelle", "Ostrand", 21240, 41050, 0, 30)): P.append((n, "kirche", "S", x, y, *_K(l)[:2], w, _K(l)[2], a) if n else None)      # Nummer 48 (Westkirche) ist frei
P += [
    ("Krankenhaus", "amt", "C", 21450, 42590, 250, 210, 0, [(0, -70, 200, 24, 16), (-70, 15, 24, 120, 16), (0, 15, 24, 120, 16), (70, 15, 24, 120, 16)], "rund 300 Betten in vier Geschossen, mit Garten und Notaufnahme."),
    ("Feuerwache", "amt", "S", 19424, 43861, 160, 120, 88, [(-9, 36, 82, 19.2, 17), (36.5, 36, 9, 9, 42), (-67, 14, 11, 64.8, 9), (56, 14, 15, 64.8, 9), (-9, -34, 52, 28.9, 10), (26, -16, 7.4, 6.6, 24)], "an der Ecke B 5 und L 3, nach dem Entwurf aus der Ideennotiz Feuerwache: Haupthaus mit zwölf Toren zum Zubringer L 3, Schlauchturm, Übungshof, hintere Halle; zweite Ausfahrt nach Norden auf die B 5."), ("Polizei", "amt", "C", 17240, 44330, 70, 50, 0, [(0, 0, 60, 34, 16)], ""),
    ("Amtsgericht und Hauptpost", "amt", "C", 17850, 43300, 110, 65, 28, [(0, 0, 100, 52, 15)], "das Landgericht steht in der Altstadt (93)."), ("Stadtbibliothek und Volkshochschule", "kultur", "C", 17050, 43330, 90, 60, 0, [(0, 0, 80, 46, 19)], ""), ("Schauspielhaus", "kultur", "C", 17060, 43140, 80, 55, 0, [(0, 0, 72, 42, 22)], "für Theater, Konzerte und die Musikschule."),
    ("Markthalle", "handel", "C", 18530, 43610, 90, 50, 28, [(0, 0, 82, 42, 15)], "aus Eisen und Glas."), ("Busbahnhof", "gewerbe", "C", 16630, 43115, 130, 40, 70, [(0, 0, 110, 8, 5)], "auf der Westseite des Bahnhofs, dort dürfen Autos fahren."),
    ("Straßenbahnhof", "gewerbe", "C", 16420, 43310, 170, 95, 0, [(0, -8, 140, 62, 10)], "Halle und Werkstatt für Straßenbahnen und Busse."), ("Sportplätze", "sport", "C", 20600, 43760, 240, 170, -44, [(0, 72, 60, 14, 6)], "Laufbahn, zwei Spielfelder und Vereinsheim, auch für das Schulzentrum."),
    ("Bauhof und Wertstoffhof", "gewerbe", "C", 16560, 44195, 150, 110, 5, [(-30, -30, 70, 28, 8), (45, 20, 30, 50, 8)], ""), ("Stadtwerke und E-Werk", "gewerbe", "S", 18762, 44311.5, 200, 120, -68.6, [(-37, 2, 92, 104, 34), (57, -20, 50, 48, 22), (62, 30, 46, 17, 8), (62, 50, 52, 12, 8), (-79, -53, 10, 8, 14)], "am Flussufer, der lange Bau liegt parallel zum Fluss: Kesselhaus mit vier Ecktürmen und vier Schornsteinen nach der Battersea Power Station, Schauseite am Fluss nach dem Kraftwerk Charlottenburg, die Büros im Anbau nach dem alten Elektrizitätswerk in Cottbus; dahinter das Umspannwerk."),
    ("Klärwerk", "gewerbe", "C", 18720, 44960, 220, 150, 100, [(-70, -40, 50, 30, 9)], "unterhalb der Stadt, das gereinigte Wasser geht in den Fluss und nie in den See."),
    ("Römisches Bad", "antik", "S", 16590, 41125, 120, 90, 28, [(0, -6, 36, 4, 9), (0, 20, 36, 4, 9), (-16, 7, 4, 22, 9), (16, 7, 4, 22, 9), (38, 7, 36, 30, 11), (-38, 7, 36, 30, 11), (0, -30, 62, 18, 15), (42, -28, 9, 14, 12)], "Vorbild Bath: offenes Großes Bad, heilige Quelle, kleiner Tempel, Ost- und Westbad; davor eine Trinkhalle aus dem 18. Jahrhundert."),
    ("Römisches Amphitheater", "antik", "S", 17100, 43492, 150, 118, 0, amphitheater(), "in der Größe von Nîmes: 133 × 101 m, 21 m hoch, Arena 69 × 38 m, rund 20.000 Plätze."),
    ("Römische Tempelruine", "antik", "S", 20475, 43195, 70, 50, 170, tempelruine(), "am östlichen Ende des Klosterparks, Blickachse zur Klosterkirche; Podium 27 × 15 m, neun Meter hohe Säulen."),
    ("Feuerwache West", "amt", "S", 16243, 43268, 60, 46, 72, [(-4, -8, 46, 20, 9), (22, 12, 9, 9, 18)], "kleine zweite Wache mit drei Toren, Ausfahrt auf die Weststraße S 3."),
    ("Wellnessbad mit Freibad", "sport", "S", 16420, 41060, 190, 150, 27, [(-45, -38, 78, 46, 13), (-45, -4, 40, 18, 16), (35, -52, 46, 18, 8), (72, 30, 14, 9, 4.5), (72, 48, 14, 9, 4.5), (20, 62, 50, 7, 4)], "Thermen und Saunagarten neben dem Römischen Bad, draußen ein warmes Becken, ein Schwimmbecken und eine Liegewiese."),
    ("Kurpark am Hang", "gruen", "S", 16229, 41238, 300, 200, 65, [(-110, 62, 24, 14, 7), (60, -40, 10, 10, 8)], "zweiter Teil des Kurparks mit Teich, Kräutergarten, Kneippbecken und Aussichtspavillon."),
    ("Jugendstilbad", "sport", "S", 18700, 43690, 85, 60, 28, [(0, -19, 76, 15, 15), (-20, 8, 30, 38, 18), (20, 8, 26, 36, 16), (0, -20, 10, 10, 32)], "zwei Schwimmhallen unter Tonnengewölben, Wannen- und Dampfbad, Uhrturm."),
    ("Flussfreibad", "sport", "S", 18995, 44000, 250, 150, 2, [(0, -68, 200, 7, 4.5), (-94, -68, 9, 9, 9), (94, -68, 9, 9, 9), (-88, -30, 5, 7, 11), (20, 66, 64, 12, 7), (-28, 40, 12, 12, 7)], "ein einziges großes Becken von 150 × 45 m mit Zehnmeterturm und langem hölzernem Kabinenhaus wie an der Waschmühle in Kaiserslautern, dazu ein Thermalbecken von 50 × 25 m mit Trinkpavillon wie in Heidelberg."),
    ("Campingplatz", "gruen", "S", 16142, 40854, 300, 110, 30, [(128, -42, 24, 12, 5), (-40, 0, 18, 9, 4), (60, 0, 18, 9, 4)], "rund 150 Stellplätze für Zelte, Wohnwagen und Hütten, mit Laden, Waschhäusern und Spielplatz; der Uferpark am See liegt jenseits der Uferstraße."),
    ("Pflegeheim am Kurpark", "amt", "S", 16380, 41500, *PFLEGE[0], 70, PFLEGE[1], "rund 100 Plätze um einen Gartenhof."),
    ("Pflegeheim am Stadtpark", "amt", "S", 17480, 43700, *PFLEGE[0], 0, PFLEGE[1], "rund 100 Plätze um einen Gartenhof."),
    ("Pflegeheim im Südviertel", "amt", "S", 18350, 44060, *PFLEGE[0], 16, PFLEGE[1], "rund 100 Plätze um einen Gartenhof."),
    ("Pflegeheim am Klosterpark", "amt", "S", 19480, 43580, *PFLEGE[0], 8, [(0, -21.5, 76, 13, 11), (0, -25, 8.4, 8, 20), (-31.5, 3.5, 13, 37, 12), (30, 4, 16, 38, 14), (-13.5, 23.8, 17, 8.6, 10)], "romanisch, rund 100 Plätze in vier Flügeln um einen Kreuzgang: Wohnflügel mit Eingangsturm, Westflügel nach der Kaiserpfalz Gelnhausen, Saalbau nach der Infirmarie im Kloster Eberbach, Kapelle mit Apsis."),
    ("Pflegeheim an der Ostallee", "amt", "S", 21116, 42830, *PFLEGE[0], 60, PFLEGE[1], "rund 100 Plätze um einen Gartenhof."),
    ("Wertstoffhof Süd", "gewerbe", "S", 19120, 44330, 100, 70, -3, [(-20, -22, 50, 14, 6), (38, 20, 12, 8, 4)], "am Stadtring S 1."), ("Wertstoffhof Ost", "gewerbe", "S", 21984, 42480, 100, 70, 67, [(-20, -22, 50, 14, 6), (38, 20, 12, 8, 4)], "an der Oststraße S 4."),
    ("Tankstelle Süd", "gewerbe", "S", 19320, 44530, *TANKE[0], -75, TANKE[1], "am Zubringer zur Autobahn, mit Ladepark."),
    ("Tankstelle West", "gewerbe", "S", 16270, 44330, *TANKE[0], 16, TANKE[1], "am Stadtring S 1, mit Ladepark."),
    ("Tankstelle Nordost", "gewerbe", "S", 21180, 41330, *TANKE[0], 38, TANKE[1], "an der Uferstraße Richtung Ostufer."),
    ("Altes Südtor", "mittel", "S", 18440, 43192, 30, 14, 0, stadttor(), "steht frei mitten auf dem Südplatz, der letzte Torbau der alten Stadtmauer.", "frei"), ("Rest der Stadtmauer", "mittel", "S", 17734, 42440, 92, 10, 82, stadtmauer(), "90 m Mauer mit einem Turm im Grünstreifen des Wallrings.", "frei"),
    ("Burgruine", "mittel", "S", 15398, 41702, 90, 70, 0, burgruine(), "auf der höchsten Kuppe des Westhangs, rund 95 m über dem See."), ("Ruine der Siechenkapelle", "mittel", "S", 16998, 44702, 60, 40, 10, kapelle(), "vor der Stadt, wo im Mittelalter die Kranken untergebracht waren."),
    ("Römischer Aquädukt", "antik", "S", 21300, 41650, 170, 24, 40, aquaedukt(), "Rest der Wasserleitung vom Osthang in die Stadt, 15 m hoch."), ("Römischer Gutshof", "antik", "S", 20300, 44300, 80, 60, 10, gutshof(), "Grundmauern vor der Stadt, Haupthaus 46 × 24 m."),
    ("Kurhotel", "hotel", "S", 16752, 41450, 190, 130, 0, [(0, -36, 150, 20, 17), (-65, 2, 20, 56, 17), (65, 2, 20, 56, 17), (0, -36, 34, 28, 23), (0, 2, 44, 20, 9)], "großes Haus der Belle Époque an der Grenze zum Kurviertel, vier Geschosse, rund 250 Zimmer, mit Speisesaal, Wintergarten und eigenem Garten."),
    ("Art-déco-Hotel", "hotel", "S", 18606, 44040, 104, 84, 14, [(0, -32, 104, 20, 17), (0, 32, 104, 20, 17), (-42, 0, 20, 44, 17), (42, 0, 20, 44, 17), (-42, -32, 20, 20, 29), (0, 0, 40, 26, 7)], "nimmt einen ganzen Block ein: vier Flügel mit vier Geschossen um einen Lichthof mit Glasdach, Eckturm, rund 220 Zimmer. Aus den 1920er Jahren und damit bewusst jünger als die meisten Viertel."),
    ("Kreisverwaltung", "amt", "S", 18743, 43453, 92, 58, 10, [(0, -22, 88, 13, 11), (0, 22, 88, 13, 11), (-37.5, 0, 13, 31, 11), (37.5, 0, 13, 31, 11), (0, -22, 15, 15, 15), (-36, -30, 7, 7, 24)], "Landratsamt: drei Geschosse um einen Innenhof, Renaissancegiebel und Treppenturm."),
    ("Landgericht", "amt", "S", 18671, 43273, 104, 56, 0, [(0, -19, 100, 14, 15), (0, 19, 100, 14, 15), (-43, 0, 14, 24, 15), (43, 0, 14, 24, 15), (0, 0, 16, 24, 18), (0, -20, 24, 16, 19)], "drei hohe Geschosse um zwei Höfe, dazwischen die Treppenhalle, Front nach Norden zum Wallring B 2."),
    ("Domgarten", "gruen", "S", 18332.6, 42741, 105, 160, -10.25, [(-38, -66, 14, 12, 5)], "hinter dem Chor der Kathedrale: Wegekreuz mit Brunnen, Rosen- und Kräuterbeete, Linden ringsum und ein kleines Gartenhaus."),
    ("Brauerei", "gewerbe", "S", 19023, 43784, 160, 166, 7, [(-63, -52, 17, 34, 20), (-66, -70, 10, 10, 30), (16, -68, 109, 14, 14), (-46, -67.5, 15, 5, 8), (-12, -20, 32, 20, 17), (11, -20, 6, 6, 54), (-10, 3, 40, 15, 13), (62, -14, 21, 82, 16), (-65, 8, 14, 72, 13), (21, 52, 76, 44, 10), (-46, 66, 40, 15, 16)], "aus Backstein und Sandstein um vier Höfe: Sudhaus mit Zinnenturm und Lagerhaus nach der Kulturbrauerei in Berlin, langer Vorderbau, Kesselhaus mit Schornstein und Sheddachhallen nach der Kammgarn in Kaiserslautern, im Vorderbau der Ausschank."),
]
MAERKTE = ("SB-Warenhaus West", "Baumarkt mit Gartencenter", "Cash & Carry", "Möbelhaus", "Fachmärkte", "Autohäuser")      # heutige Bauweise mit Parkplätzen und Baumreihen (Simon)
STADION = ((17167, 41100), (-.585, .811))      # Punkt am Ufer, Richtung vom Wasser zur Straße
EINKAUF = [(17885, 41795, 0), (17945, 42080, 300), (17985, 42420, 300), (17985, 42870, 120), (18205, 42965, 0)]      # Haupteinkaufsstraße: Fähranleger, Dom, Marktplatz
EINKAUF_BREITE = 16
SCHULFORMEN = [("Grundschule", 200), ("Förderschule", 140), ("Hauptschule", 260), ("Realschule", 480), ("Gesamtschule", 920), ("Gymnasium", 750), ("Berufsschule", 1100)]


def _dreh(m, w): w = np.radians(w); r = np.array([np.cos(w), np.sin(w)]); s = np.array([-r[1], r[0]]); return lambda u, v: np.asarray(m, float) + r * u + s * v
def _eck(f, u, v, l, b): return np.array([f(u + i * l / 2, v + j * b / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def anlegen(s):
    """Alle Bauplätze als Flächen und Baukörper."""
    aus = []; see = V.gleich(s["see"], 5); nr = 0
    for zeile in P:
        nr += 1
        if zeile is None: continue      # freie Nummer
        name, art, von, x, y, l, b, w, bau, text, *frei = zeile
        if x is None:      # Stadion: die Wasserseite (v = -93) liegt genau auf der Uferlinie
            u = see[np.hypot(*(see - STADION[0]).T).argmin()]; n = np.array(STADION[1]) / np.hypot(*STADION[1]); m = u + n * 93.4; x, y = m; w = np.degrees(np.arctan2(-n[0], n[1])); f = _dreh(m, w); v0 = -7.8
        else: f = _dreh((x, y), w); v0 = 0
        grund = _eck(f, 0, v0, l, b)
        kinder = text if isinstance(text, int) else None
        aus.append(dict(frei=bool(frei), roh=bau, nr=nr, name=name, art=art, von=von, mitte=grund.mean(0), mitte0=f(0, 0), v0=v0, w=w, l=l, b=b, grund=grund, bau=[dict(p=_eck(_dreh(f(*q[:2]), w + (q[5] if len(q) > 5 else 0)), 0, 0, *q[2:4]), m=f(*q[:2]), l=q[2], b=q[3], h=q[4], ab=q[6] if len(q) > 6 else 0, w=w + (q[5] if len(q) > 5 else 0)) for q in bau], kinder=kinder, text="" if kinder else text, ha=l * b / 1e4))
        if kinder: aus[-1]["hof"] = (l * b - sum(q[2] * q[3] for q in bau)) * .8
    return dict(plaetze=aus, einkauf=V.ausrunden(EINKAUF))


def pruefen(s, k, m=4):
    """Liegt jeder Bauplatz ganz in einem Viertel, frei von Wasser, Straßen, Gleisen und Nachbarn? Gibt Verstöße zurück."""
    from karte import innen
    B = s["bau"]["plaetze"]; alt = {w["id"]: w for w in k["verkehr"]["wege"]}; fehler = []; zu = lambda p: np.vstack([p, p[:1]]); belegt = {}
    linien = [(w["nr"], w["p"], w["breite"] / 2 + 3) for w in s["wege"]] + [(w["id"], w["p"], w["breite"] / 2 + 8) for w in s["gleise"]] + [(i, z, 15) for i in ("uferstrasse", "zubringer", "bergstrasse") for z in V._zuege(alt[i], ~alt[i]["tunnel"])] + [("Fluss", s["fluss"], 45)] + [("Bach", p, 12) for p in s["baeche"][:-1]] + [("Einkaufsstraße", s["bau"]["einkauf"], EINKAUF_BREITE / 2)]
    baum = [(n, cKDTree(V.gleich(p, 4)), d) for n, p, d in linien]; sperr = [(q["name"], q["p"]) for q in s["plaetze"]] + [("Kathedrale", s["kathedrale"]["grund"]), ("Klosterpark", s["kloster"]["park"]), ("Bahnhof", s["bahnhof"]["gelaende"])]
    for q in B:
        if q["frei"]:      # Ruinen auf Plätzen und Boulevards: ringsum müssen 12 m frei bleiben, hier wird nur die Nähe zu Kathedrale und Bauplätzen geprüft
            q["viertel"] = "Altstadt"; q["gefaelle"] = float(np.ptp(s["hoehe"](q["grund"]))); nah = [o["name"] for o in B if o is not q and np.hypot(*(o["grund"] - q["mitte"]).T).min() < 60]; fehler += [(q["name"], nah)] * bool(nah); continue
        f = _dreh(q["mitte"], q["w"]); u, v = np.meshgrid(np.arange(-q["l"] / 2, q["l"] / 2 + .1, m), np.arange(-q["b"] / 2, q["b"] / 2 + .1, m)); p = np.array([f(a, c) for a, c in zip(u.ravel(), v.ravel())]); stadion = q["name"].startswith("Fußball")
        for n, t, d in baum:
            if n == "Fluss" and q["name"] == "Stadtwerke und E-Werk": d = 31      # der Kai liegt direkt am Wasser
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
    B = {q["name"]: q for q in s["bau"]["plaetze"]}; wege, wasser, beete, baum, stell = [], [], [], [], []; rng = np.random.default_rng(7)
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
    # Kurpark am See: Promenade mit vier Baumreihen, Musikpavillon vor dem Kurhaus, zwei Teiche, Beete
    q = B["Kurpark mit Kurhaus"]; f = _dreh(q["mitte"], q["w"]); wege += [(9, np.array([f(-302, 0), f(302, 0)])), (9, np.array([f(110, -58), f(110, 26)]))] + [(5, np.array([f(c + u, v) for u, v in ((-95, -48), (-50, 22), (0, 0), (50, 22), (95, -48))])) for c in (-200, -30, 200)]; beete += [_ell(f, i, 10, 18, 6) for i in (-290, -115, 35, 185, 285)]; wasser += [_ell(f, 110, 12, 9, 9), _ell(f, -130, -36, 34, 13), _ell(f, 235, 38, 30, 11)]
    baum += [x for i in (-1, 1) for a, c in ((-296, 90), (130, 296)) for x in _reihe(f, (a, 8 * i), (c, 8 * i))]; streuen(q, 420, lambda u, v: abs(v) > 18 and abs(u - 110) > 12 and ((u + 130) / 42) ** 2 + ((v + 36) / 20) ** 2 > 1 and ((u - 235) / 38) ** 2 + ((v - 38) / 18) ** 2 > 1)
    # Kurpark am Hang: Rundweg, Teich, Kräutergarten, Kneippbecken
    q = B["Kurpark am Hang"]; f = _dreh(q["mitte"], q["w"]); wege += [(6, np.vstack([_ell(f, 0, 0, 128, 80), [f(128, 0)]])), (5, np.array([f(-128, 0), f(-60, 22), f(0, 0), f(60, -25), f(128, 0)])), (5, np.array([f(0, -98), f(0, 98)]))]; wasser += [_ell(f, -55, -30, 36, 20), _ell(f, 60, 34, 9, 5)]; beete += [_eck(f, 88 + i * 13, 34, 9, 24) for i in (-1, 0, 1)]
    streuen(q, 520, lambda u, v: abs(np.hypot(u / 128, v / 80) - 1) > .09 and abs(u) > 7 and ((u + 55) / 44) ** 2 + ((v + 30) / 28) ** 2 > 1 and not (45 < u < 112 and 18 < v < 52) and np.hypot(u - 60, v + 40) > 14)
    # Bäder: Becken und Liegewiesen mit Bäumen
    q = B["Wellnessbad mit Freibad"]; f = _dreh(q["mitte"], q["w"]); wasser += [_ell(f, -40, 32, 26, 14), _eck(f, 30, 20, 50, 21), _ell(f, 30, -25, 10, 7)]; wege += [(5, np.array([f(-90, 54), f(-5, 54), f(-5, -5), f(60, -5), f(60, 54)]))]; streuen(q, 170, lambda u, v: not (abs(u + 40) < 34 and abs(v - 32) < 22) and not (abs(u - 30) < 33 and abs(v - 20) < 19) and np.hypot(u - 30, v + 25) > 17)
    q = B["Flussfreibad"]; f = _dreh(q["mitte"], q["w"]); wasser += [_eck(f, 0, -33, 150, 45), _eck(f, -80, 40, 50, 25), _ell(f, 95, 5, 12, 9)]; wege += [(6, np.array([f(-118, -60), f(118, -60)])), (6, np.array([f(-118, -4), f(118, -4)])), (5, np.array([f(20, 58), f(20, -4)]))]; streuen(q, 300, lambda u, v: v > 2 and not (-112 < u < -14 and 20 < v < 60) and np.hypot(u - 95, v - 5) > 19 and abs(u - 20) > 6)
    # Campingplatz: Fahrgassen, Stellplätze von je 9 x 10 m als helle Felder, Hecken und Bäume
    q = B["Campingplatz"]; f = _dreh(q["mitte"], q["w"]); wege += [(5, np.array([f(-140, v), f(112, v)])) for v in (-27, 27)] + [(6, np.array([f(-140, -27), f(-140, 27)])), (6, np.array([f(112, -45), f(112, 27)]))]
    stell += [_eck(f, u, v, 8, 9) for v in (-41, -14, 14, 41) for u in range(-130, 106, 10) if not (abs(v) == 14 and (abs(u + 40) < 16 or abs(u - 60) < 16))]; streuen(q, 200, lambda u, v: (abs(v) > 47 or abs(v) < 7 or abs(u) > 118) and not (105 < u < 120))
    # SB-Warenhaus: Fahrgassen des Parkplatzes
    q = B["SB-Warenhaus West"]; f = _dreh(q["mitte"], q["w"]); wege += [(6.5, np.array([f(-200, v), f(u, v)])) for v, u in [(v, 200 if v < 125 else 100) for v in range(0, 165, 16)]] + [(8, np.array([f(u, 0), f(u, 160)])) for u in (-200, -20, 100)]
    for v in range(8, 150, 32): baum += _reihe(f, (-190, v), (190 if v < 120 else 90, v), 18)
    q = B["Kurhotel"]; f = _dreh(q["mitte"], q["w"]); wege += [(6, np.array([f(0, 14), f(0, 65)])), (4, _ell(f, 0, 40, 34, 14))]; beete += [_ell(f, i * 17, 40, 7, 5) for i in (-1, 1)]; streuen(q, 200, lambda u, v: v > 0 and abs(u) > 6 and ((u / 42) ** 2 + ((v - 40) / 21) ** 2 > 1))
    # Domgarten: Wegekreuz auf der Achse des Doms, Rundweg, Brunnen, vier Gartenfelder, Linden am Rand
    q = B["Domgarten"]; f = _dreh(q["mitte"], q["w"]); v0 = -15; wege += [(5, np.array([f(-52, v0), f(52, v0)])), (4, np.array([f(0, -79), f(0, 79)])), (4, np.array([f(*e) for e in ((-44, -72), (44, -72), (44, 72), (-44, 72), (-44, -72))])), (5, _ell(f, 0, v0, 13, 13)), (3, np.array([f(-44, 36), f(44, 36)]))]; wasser.append(_ell(f, 0, v0, 5, 5))
    beete += [_eck(f, i * u, v0 + j * v, 9, 5) for i in (-1, 1) for j in (-1, 1) for u in (16, 30) for v in (22, 31, 40) if not (i < 0 and j < 0 and u == 30 and v > 25)] + [_ell(f, i * 22, 54, 9, 7) for i in (-1, 1)]; baum += [x for i in (-1, 1) for x in _reihe(f, (i * 49, -76), (i * 49, 76), 9) if abs((x - f(0, v0)) @ np.array([-np.sin(np.radians(q["w"])), np.cos(np.radians(q["w"]))])) > 5] + [x for i in (-1, 1) for x in _reihe(f, (-40, i * 77), (40, i * 77), 9)] + [f(i * u, v) for i in (-1, 1) for u, v in ((10, 46), (36, 46), (36, 64), (10, 64))]
    # Hauptfriedhof: Achsenkreuz, Querwege, Alleen
    q = B["Hauptfriedhof"]; f = _dreh(q["mitte"], q["w"]); L, H = q["l"] / 2, q["b"] / 2; wege += [(9, np.array([f(-L + 10, 0), f(L - 10, 0)])), (9, np.array([f(0, -H + 42), f(0, H - 8)]))] + [(4, np.array([f(-L + 12, v), f(L - 12, v)])) for v in (-120, -60, 60, 120)] + [(4, np.array([f(u, -H + 12), f(u, H - 12)])) for u in (-140, -70, 70, 140)]
    for i in (-1, 1): baum += _reihe(f, (-L + 12, 8 * i), (L - 12, 8 * i), 12) + _reihe(f, (8 * i, -H + 48), (8 * i, H - 10), 12) + _reihe(f, (-L + 5, i * (H - 5)), (L - 5, i * (H - 5)), 12) + _reihe(f, (i * (L - 5), -H + 12), (i * (L - 5), H - 12), 12)
    # Römisches Bad: Großes Bad und heilige Quelle. Tempelruine: Allee vom Klostergarten, Wiese mit einzelnen Bäumen. Märkte: Baumreihen um die Parkplätze
    q = B["Römisches Bad"]; f = _dreh(q["mitte"], q["w"]); wasser += [_eck(f, 0, 7, 24, 12), _ell(f, -42, -26, 9, 7)]; t = B["Römische Tempelruine"]; f = _dreh(t["mitte"], t["w"]); a = np.array((19945, 43290.)); z = f(30, 0); r_ = (z - a) / np.hypot(*(z - a)); n_ = np.array([-r_[1], r_[0]]); wege += [(8, np.array([a, z])), (4, np.array([f(30, 0), f(24, 18), f(0, 21), f(-26, 17), f(-28, 0), f(-26, -17), f(0, -21), f(24, -18), f(30, 0)]))]
    for i in (-1, 1): baum += _reihe(lambda x, y: np.array([x, y]), a + r_ * 15 + n_ * 9 * i, z - r_ * 12 + n_ * 9 * i, 12)
    for m in MAERKTE:
        q_ = B[m]; f = _dreh(q_["mitte"], q_["w"]); l, b = q_["l"] / 2 - 5, q_["b"] / 2 - 5
        for i in (-1, 1): baum += _reihe(f, (-l, b * i), (l, b * i), 14) + _reihe(f, (l * i, -b + 14), (l * i, b - 14), 14)
    # E-Werk: öffentlicher Uferweg auf dem Kai, Hof mit Parkplätzen, Linden. Brauerei: Wege durch die Höfe, Kastanien im Biergarten
    q = B["Stadtwerke und E-Werk"]; f = _dreh(q["mitte"], q["w"]); wege += [(7, np.array([f(-98, -55.5), f(98, -55.5)])), (7, np.array([f(-93, -52), f(-93, 57), f(98, 57)])), (5, np.array([f(29, 57), f(29, -2)])), (6, np.array([f(29, 15), f(92, 15), f(92, 57)]))]; stell += [_eck(f, 35 + 2.7 * i, 10.5, 2.4, 5) for i in range(20)]
    baum += _reihe(f, (-60, -50), (-97, -50), 9)[3:] + _reihe(f, (-14, -50), (96, -50), 10) + _reihe(f, (97, -38), (97, 52), 10) + _reihe(f, (-98, -40), (-98, 52), 10)
    q = B["Brauerei"]; f = _dreh(q["mitte"], q["w"]); wege += [(5, np.array([f(-46, -78), f(-44, -40), f(-42, 40), f(-30, 52)])), (5, np.array([f(16, -78), f(16, -40), f(-44, -40)])), (5, np.array([f(16, -40), f(32, -40), f(32, 22), f(-42, 22)]))]; stell += [_eck(f, -20 + 2.7 * i, 16.5, 2.4, 5) for i in range(12)]; baum += [f(u, v) for u in range(-36, 5, 9) for v in (-53, -46)] + [f(u, v) for u in range(28, 49, 9) for v in (-52, -32, -20, -8, 4)] + [f(-51, v) for v in range(-30, 46, 9)]
    q = B["Hauptfriedhof"]; f = _dreh(q["mitte"], q["w"]); streuen(q, 420, lambda u, v: min(abs(v - a) for a in (-120, -60, 0, 60, 120)) > 6 and min(abs(u - a) for a in (-140, -70, 0, 70, 140)) > 6); return dict(wege=wege, wasser=wasser, beete=beete, stell=stell, baum=np.array(baum))


def wahr(s, _pf):
    """Alle Bauplätze in wahrer Größe. Helle Fläche = Grundstück, kräftig = möglicher Baukörper."""
    o = ['<g id="bauplaetze" stroke-linejoin="round">']; w = o.append; g = s["bau"]["gruen"]; e = s["bau"]["einkauf"]; w(f'<!-- Haupteinkaufsstraße, {V.strecke(e)[-1]:.0f} m, ohne Autos (Entwurf) --><path fill="none" stroke="#b98a4c" stroke-width="{EINKAUF_BREITE + 4}" d="{_pf(e)}"/><path fill="none" stroke="#f6dfb0" stroke-width="{EINKAUF_BREITE}" d="{_pf(e)}"/>')
    for q in s["bau"]["plaetze"]:
        f = "#f3e6c8" if q["art"] == "platz" else "#a5cf86" if q["art"] == "gruen" else ART[q["art"]][1]; kopf = f'<!-- {q["nr"]} {q["name"]}, {q["l"]:.0f} x {q["b"]:.0f} m' + (f', {q["kinder"]} Kinder, Hof {q["hof"]:.0f} m²' if q["kinder"] else "") + (" (Wunsch von Simon)" if q["von"] == "S" else " (Vorschlag von Claude, bestätigt)") + " -->"
        w(f'{kopf}<path fill="{f}" fill-opacity="{1 if q["art"] in ("platz", "gruen") else .34}" stroke="{"#a08a62" if q["art"] == "platz" else f if q["art"] != "gruen" else "#4d7f39"}" stroke-width="3"{"" if q["von"] == "S" else " stroke-dasharray=" + chr(34) + "14 8" + chr(34)} d="{_pf(q["grund"], True)}"/>')
    w('<g id="parkwege" fill="none" stroke="#f3ead2">' + "".join(f'<path stroke-width="{b}" d="{_pf(p)}"/>' for b, p in g["wege"]) + "</g>" + "".join(f'<path fill="#e9ddb4" d="{_pf(p, True)}"/>' for p in g["stell"]) + "".join(f'<path fill="#7fb2d6" d="{_pf(p, True)}"/>' for p in g["wasser"]) + "".join(f'<path fill="#d98aa0" d="{_pf(p, True)}"/>' for p in g["beete"]))
    w(GB.plan(s, _pf))
    for q in s["bau"]["plaetze"]:
        if q["name"] not in GB.NAMEN: w("".join(f'<path fill="{ART[q["art"]][1] if q["art"] != "gruen" else "#a8785a"}" stroke="#2a2622" stroke-width="1.5" d="{_pf(b["p"], True, .05)}"/>' for b in q["bau"]))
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
    gross = ("Feuerwache", "Pflegeheim am Klosterpark", "Domgarten", "Stadtwerke und E-Werk", "Brauerei", "Fußballstadion am Wasser", "Arena zwischen den Häusern", "Stadtpark", "Kurpark mit Kurhaus", "SB-Warenhaus West", "Wellnessbad mit Freibad", "Jugendstilbad", "Flussfreibad", "Campingplatz", "Kurhotel", "Art-déco-Hotel", "Burgruine", "Altes Südtor", "Römischer Aquädukt", "Oper", "Großes Museum", "Shoppingmall", "Schulzentrum", "Hauptfriedhof", "Krankenhaus", "Rathaus", "Industriegebiet mit Güterbahnhof", "Schwimmbad", "Römisches Bad", "Römisches Amphitheater", "Römische Tempelruine")
    return dict(klotz=[[round(float(b["m"][0]), 1), round(float(b["m"][1]), 1), b["l"], b["b"], round(float(np.radians(b["w"])), 3), b["h"], ART[q["art"]][1] if q["art"] not in ("antik", "mittel") else "#d9c8a2" if q["art"] == "antik" else "#a8957c"] + [b["ab"]] * bool(b["ab"]) for q in s["bau"]["plaetze"] if q["name"] not in GB.NAMEN for b in q["bau"]], eigen=GB.ansicht(s), orte=[[q["name"], *map(round, map(float, q["mitte"])), 3600 if q["name"] in gross else 1500] for q in s["bau"]["plaetze"]])


def werte(s, ew):
    B = s["bau"]["plaetze"]; return dict(bedarf=bedarf(ew), schulzentrum=dict(SCHULFORMEN), schulen={q["name"]: dict(kinder=q["kinder"], hof_m2=round(q["hof"])) for q in B if q["kinder"]}, plaetze=[dict(nr=q["nr"], name=q["name"], viertel=q["viertel"], ha=round(q["ha"], 2), l=q["l"], b=q["b"], wunsch=q["von"] == "S") for q in B], einkaufsstrasse_m=round(float(V.strecke(s["bau"]["einkauf"])[-1])))
