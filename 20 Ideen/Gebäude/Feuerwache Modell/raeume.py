"""Maße und Räume der Feuerwache. Alle Zahlen in Metern; x nach rechts und z zur Straße hin, von der Straße aus gesehen. z = 0 ist die Straßenfassade."""

# ---------------------------------------------------------------- MASSE
ACHSE = 5.0                          # Abstand der Tore; DIN 14092-1 verlangt 4,5 m je Stellplatz
TOR = (4.0, 4.5)                     # Durchfahrt der Fahrzeugtore (DIN: mindestens 3,6 × 4,5 m bei Größe 3)
TOR_AB = (3.6, 4.0)                  # Tore der Abrollbehälter
STELLPLATZ = (4.5, 12.5)             # Größe 3 nach DIN 14092-1
WAND = .45
EG, OG = 6.6, 5.8                    # Geschosshöhen des Haupthauses
TRAUFE = EG + OG                     # Unterkante des Gesimses am Haupthaus
TORE = dict(haupt=12, hinten=10, ab=10)
HAUPT = (-41.0, 41.0, -19.2, 0.0)    # x0, x1, z0, z1
KOPF = 11.0                          # Breite der beiden Kopfbauten
TURM = (41.0, 50.0, -9.6, -.6)
RECHTS = (50.0, 65.0, -66.0, -1.2)
LINKS = (-64.0, -53.0, -66.0, -1.2)
HOF = 46.8                           # Haupthaus bis hintere Halle
HINTEN = (-26.0, 26.0, -66.0 - 28.9, -66.0)
HALLE_H = 7.4                        # Unterkante des Gesimses der Hallen
SCHLAUCH = 20.0                      # längster Schlauch (B-Druckschlauch), hängt in voller Länge
TURM_ROLLE = 23.6                    # Höhe der Umlenkrollen
TOR_HOF = (-49.9, -44.1)             # Mitten der beiden Durchfahrten in den Hof: links hinaus, rechts hinein
DURCHFAHRT = (4.6, 4.5)
UEBUNG = (-22.0, 32.0, -52.0, -38.0)     # lässt rundherum die Fahrwege frei, siehe pruefung.py
LEUCHTEN = [(-21.4, -38.6), (-21.4, -51.4), (31.4, -38.6), (31.4, -51.4), (5, -38.6), (-30, -70), (30, -70)]   # Masten nur am Rand des Übungsfeldes
WACHE = 23                           # Betten: 22 Ruheräume und der Raum der Wachleitung

HAUPT_TORE = [(-TORE["haupt"] / 2 + i + .5) * ACHSE for i in range(TORE["haupt"])]
HINTEN_TORE = [(-TORE["hinten"] / 2 + i + .5) * ACHSE for i in range(TORE["hinten"])]
AB_TORE = [-65.35 + 2.25 + i * 4.5 for i in range(TORE["ab"])][::-1]
RECHTS_TORE = [("Lager", -22.5), ("Lager", -27.5), ("Waschhalle", -35.2), ("Werkstatt", -42.6), ("Werkstatt", -48.2), ("Werkstatt", -53.8)]

# ---------------------------------------------------------------- RÄUME: Geschoss, Bau, Name, x0, x1, z0, z1, Bodenbelag
I = WAND
hx0, hx1, hz0, hz1 = HAUPT[0] + I, HAUPT[1] - I, HAUPT[2] + I, HAUPT[3] - I
V, VF, K1, K2, H1 = hz1, -5.65, -7.45, -11.75, -13.55         # vordere Räume, vorderer Flur, Kern, hinterer Flur, hintere Räume
R = []


def raum(g, bau, name, x0, x1, z0, z1, boden="parkett"):
    R.append(dict(g=g, bau=bau, name=name, x0=x0, x1=x1, z0=z0, z1=z1, boden=boden))


raum(0, "Haupthaus", "Fahrzeughalle", -30, 30, hz0, hz1, "hallenboden")
raum(0, "Haupthaus", "Eingangshalle", -38, -33, K1, V, "stein_boden"); raum(0, "Haupthaus", "Erste Hilfe", hx0, -38, K1, V, "fliesen"); raum(0, "Haupthaus", "Wachzentrale", -33, -30, K1, V)
raum(0, "Haupthaus", "Treppe West", hx0, -34.5, H1, K1, "stein_boden"); raum(0, "Haupthaus", "Aufzug", -34.5, -32.3, -9.75, K1, "stein_boden"); raum(0, "Haupthaus", "Flur", -34.5, -30, H1, -9.75, "stein_boden")
raum(0, "Haupthaus", "WC", hx0, -36.2, hz0, H1, "fliesen"); raum(0, "Haupthaus", "Besprechung", -36.2, -30, hz0, H1)
raum(0, "Haupthaus", "Umkleide 1", 30, hx1, K1, V, "fliesen"); raum(0, "Haupthaus", "Umkleide 2", 30, hx1, hz0, H1, "fliesen"); raum(0, "Haupthaus", "Treppe Ost", 34.5, hx1, H1, K1, "stein_boden"); raum(0, "Haupthaus", "Stiefelwäsche", 30, 34.5, H1, K1, "fliesen")

raum(1, "Haupthaus", "Schulungsraum 1", hx0, -27.5, K1, V); raum(1, "Haupthaus", "Schulungsraum 2", -27.5, -15, K1, V)
raum(1, "Haupthaus", "Küche", -15, -10, K1, V, "fliesen"); raum(1, "Haupthaus", "Aufenthalts- und Speiseraum", -10, 10, K1, V)
raum(1, "Haupthaus", "Ruheraum 1", 10, 12.5, VF, V); raum(1, "Haupthaus", "Ruheraum 2", 12.5, 15, VF, V); raum(1, "Haupthaus", "Wachleitung", 15, 20, VF, V)
raum(1, "Haupthaus", "Fitnessraum", 20, 30, VF, V, "gummi"); raum(1, "Haupthaus", "Atemschutz: prüfen und montieren", 30, hx1, VF, V, "fliesen")
raum(1, "Haupthaus", "Flur vorn", 10, hx1, K1, VF, "stein_boden")
raum(1, "Haupthaus", "Treppe West", hx0, -34.5, H1, K1, "stein_boden"); raum(1, "Haupthaus", "Aufzug", -34.5, -32.3, -9.75, K1, "stein_boden")
raum(1, "Haupthaus", "Foyer Schulung", -32.3, -20, K2, K1, "stein_boden"); raum(1, "Haupthaus", "WC Schulung", -20, -15, K2, K1, "fliesen"); raum(1, "Haupthaus", "Vorräte", -15, -10, K2, K1, "fliesen")
raum(1, "Haupthaus", "Durchgang", -10, -8, K2, K1, "stein_boden"); raum(1, "Haupthaus", "Duschen Herren", -8, -2, K2, K1, "fliesen"); raum(1, "Haupthaus", "Duschen Damen", -2, 4, K2, K1, "fliesen"); raum(1, "Haupthaus", "Spinde", 4, 10, K2, K1, "fliesen")
raum(1, "Haupthaus", "Trockenraum", 10, 14, K2, K1, "fliesen"); raum(1, "Haupthaus", "Wäsche", 14, 18, K2, K1, "fliesen"); raum(1, "Haupthaus", "Kompressor", 18, 22.5, K2, K1, "fliesen"); raum(1, "Haupthaus", "Atemschutz: Lager", 22.5, 29, K2, K1, "fliesen")
raum(1, "Haupthaus", "Atemschutz: waschen und trocknen", 29, 34.5, K2, K1, "fliesen"); raum(1, "Haupthaus", "Treppe Ost", 34.5, hx1, H1, K1, "stein_boden")
raum(1, "Haupthaus", "Flur hinten", -34.5, 34.5, H1, K2, "stein_boden"); raum(1, "Haupthaus", "Vorraum Aufzug", -34.5, -32.3, K2, -9.75, "stein_boden")
raum(1, "Haupthaus", "Seminarraum", hx0, -30, hz0, H1); raum(1, "Haupthaus", "Lehrmittel", -30, -25, hz0, H1)
_n = 3
for _i in range(22):
    _x = -25 + 2.5 * _i
    if _i in (4, 16): raum(1, "Haupthaus", "Rutschstange", _x, _x + 2.5, hz0, H1, "gummi")
    else: raum(1, "Haupthaus", f"Ruheraum {_n}", _x, _x + 2.5, hz0, H1); _n += 1
raum(1, "Haupthaus", "Funk- und Elektrowerkstatt", 30, hx1, hz0, H1)

raum(0, "Schlauchturm", "Schlauchturm", TURM[0] + I, TURM[1] - I, TURM[2] + I, TURM[3] - I, "fliesen")
rx0, rx1, rz0, rz1 = RECHTS[0] + I, RECHTS[1] - I, RECHTS[2] + I, RECHTS[3] - I
raum(0, "Rechtes Gebäude", "Schlauchpflege", rx0, rx1, -9.6, rz1, "fliesen"); raum(0, "Rechtes Gebäude", "Lager Rollcontainer und Material", rx0, rx1, -31, -9.6, "hallenboden")
raum(0, "Rechtes Gebäude", "Waschhalle", rx0, rx1, -39.4, -31, "fliesen"); raum(0, "Rechtes Gebäude", "Fahrzeugwerkstatt", rx0, rx1, -57, -39.4, "hallenboden")
raum(0, "Rechtes Gebäude", "Ersatzteile und Reifen", 56.5, rx1, rz0, -57, "hallenboden"); raum(0, "Rechtes Gebäude", "Meisterbüro", rx0, 56.5, rz0, -57)
lx0, lx1, lz0, lz1 = LINKS[0] + I, LINKS[1] - I, LINKS[2] + I, LINKS[3] - I
raum(0, "Linke Halle", "Abrollbehälter", lx0, lx1, lz0, -20.3, "hallenboden"); raum(0, "Linke Halle", "Heizung und Technik", lx0, lx1, -11, lz1, "fliesen"); raum(0, "Linke Halle", "Notstrom", lx0, lx1, -20.3, -11, "hallenboden")
raum(0, "Hintere Halle", "Fahrzeughalle hinten", HINTEN[0] + I, HINTEN[1] - I, HINTEN[2] + I, HINTEN[3] - I, "hallenboden")

# ---------------------------------------------------------------- TÜREN: Geschoss, x, z, Richtung der Wand ("x" = Wand läuft in x), Breite
T = [(0, -30, -2.4, "z", 1.1), (0, -33, -3.2, "z", 1.1), (0, -38, -3.2, "z", 1.1), (0, -35.5, K1, "x", 1.3), (0, -34.5, -12.6, "z", 1.4), (0, -33.4, -9.75, "x", 1.1), (0, -30, -12.4, "z", 1.4), (0, -37.4, H1, "x", 1.0), (0, -31.4, H1, "x", 1.1),
     (0, 30, -4, "z", 1.6), (0, 30, -16, "z", 1.6), (0, 30, -10.5, "z", 1.4), (0, 34.5, -12.6, "z", 1.4), (0, 33, K1, "x", 1.2), (0, 33, H1, "x", 1.2), (0, 41, -8.3, "z", 1.4), (0, 50, -5, "z", 1.6),
     (1, -34.5, -12.6, "z", 1.4), (1, -33.4, -9.75, "x", 1.1), (1, -33.4, K2, "x", 1.8), (1, -32.3, -10.7, "z", 1.5), (1, -30.6, K1, "x", 1.4), (1, -24, K1, "x", 1.4), (1, -17.5, K2, "x", 1.0), (1, -26, K2, "x", 3.0), (1, -12.5, K1, "x", 1.1), (1, -12.5, K2, "x", 1.1), (1, -10, -3.2, "z", 1.6),
     (1, -9, K1, "x", 1.6), (1, -9, K2, "x", 1.8), (1, -5, K2, "x", 1.1), (1, 1, K2, "x", 1.1), (1, 7, K2, "x", 1.1), (1, 10, -6.55, "z", 1.4), (1, 11.25, VF, "x", .95), (1, 13.75, VF, "x", .95), (1, 17.5, VF, "x", 1.0), (1, 25, VF, "x", 1.4), (1, 33, VF, "x", 1.3),
     (1, 12, K2, "x", 1.1), (1, 16, K2, "x", 1.1), (1, 20.2, K2, "x", 1.1), (1, 25.5, K2, "x", 1.2), (1, 25.5, K1, "x", 1.2), (1, 31.5, K2, "x", 1.2), (1, 31.5, K1, "x", 1.2), (1, 37, K1, "x", 1.4), (1, 34.5, -12.6, "z", 1.4), (1, 41, -8.3, "z", 1.4),
     (1, -32, H1, "x", 1.4), (1, -27.5, H1, "x", 1.1), (1, 32, H1, "x", 1.3),
     (0, 54, -9.6, "x", 3.0), (0, 62, -31, "x", 1.4), (0, 62, -39.4, "x", 1.4), (0, 60.5, -57, "x", 3.0), (0, 53, -57, "x", 1.1), (0, -58.5, -20.3, "x", 1.4), (0, -58.5, -11, "x", 1.4)]
T += [(1, r["x0"] + 1.25, H1, "x", .95) for r in R if r["g"] == 1 and (r["name"].startswith("Ruheraum") or r["name"] == "Rutschstange") and r["z1"] == H1]
STANGEN = [(r["x0"] + .75, -15.6) for r in R if r["name"] == "Rutschstange"]
AUSSEN_X = {hx0, hx1, rx0, rx1, lx0, lx1, TURM[0] + I, TURM[1] - I, HINTEN[0] + I, HINTEN[1] - I}
AUSSEN_Z = {hz0, hz1, rz0, rz1, lz0, lz1, TURM[2] + I, TURM[3] - I, HINTEN[2] + I, HINTEN[3] - I}


def innenwaende(g):
    """Trennwände aus den Raumkanten: [(Richtung, feste Koordinate, von, bis, [Türen])]; doppelte Kanten werden vereinigt."""
    linien = {}
    for r in R:
        if r["g"] != g or r["bau"] == "Schlauchturm": continue
        for c in (r["x0"], r["x1"]):
            if c not in AUSSEN_X: linien.setdefault(("z", c), []).append((r["z0"], r["z1"]))
        for c in (r["z0"], r["z1"]):
            if c not in AUSSEN_Z: linien.setdefault(("x", c), []).append((r["x0"], r["x1"]))
    aus = []
    for (w, c), l in linien.items():
        l.sort(); v = [list(l[0])]
        for a, b in l[1:]:
            if a <= v[-1][1] + .01: v[-1][1] = max(v[-1][1], b)
            else: v.append([a, b])
        for a, b in v: aus.append((w, c, a, b, [((x if w == "x" else z), br) for gg, x, z, ww, br in T if gg == g and ww == w and abs((z if w == "x" else x) - c) < .01 and a < (x if w == "x" else z) < b]))
    return aus


def raum_bei(g, x, z): return next((r["name"] for r in R if r["g"] == g and r["x0"] < x < r["x1"] and r["z0"] < z < r["z1"]), None)


def flaeche(r): return (r["x1"] - r["x0"]) * (r["z1"] - r["z0"])


def flaechen(*namen, g=None): return sum(flaeche(r) for r in R if any(r["name"].startswith(n) for n in namen) and g in (None, r["g"]))


# ---------------------------------------------------------------- FAHRZEUGE: Länge, Breite, Höhe in m (Richtwerte DIN/FNFW, Höchstmaße)
TYP = {"ELW 1": (6.0, 2.1, 3.1), "KdoW": (5.25, 2.0, 2.2), "HLF 20": (8.6, 2.5, 3.3), "LF 20": (8.6, 2.5, 3.3), "DLK 23/12": (11.0, 2.5, 3.3), "TLF 4000": (8.0, 2.5, 3.3), "RW": (8.6, 2.55, 3.3), "GW-L2": (8.3, 2.55, 3.3), "ELW 2": (10.0, 2.55, 3.5), "WLF": (8.75, 2.55, 3.62)}
AB = (6.9, 2.55, 2.5)                # Abrollbehälter; Länge nach DIN 14505, Höhe angenommen
VORN = ["ELW 1", "HLF 20", "HLF 20", "DLK 23/12", "TLF 4000", "RW", "ELW 1", "HLF 20", "LF 20", "DLK 23/12", "GW-L2", "WLF"]
HINTEN_VORN = ["WLF", "WLF", "WLF", "GW-L2", "GW-L2", "LF 20", "LF 20", "TLF 4000", "TLF 4000", "ELW 2"]
HINTEN_REIHE2 = ["KdoW", "KdoW", "WLF", "GW-L2", "RW", "HLF 20", "LF 20", "LF 20", "DLK 23/12", "HLF 20"]
# Die drei vordersten Tore liegen so nah am Haupthaus, dass der Wechsellader im Hof wenden muss; dort stehen die Behälter, die nie eilig sind.
AB_ART = [("AB-Pritsche", "pritsche"), ("AB-Mulde", "mulde"), ("AB-Logistik", "koffer"), ("AB-Atemschutz", "koffer"), ("AB-Hygiene", "koffer"), ("AB-Gefahrgut", "koffer"), ("AB-Aufenthalt", "koffer"), ("AB-Wasser", "tank"), ("AB-Schaum", "tank"), ("AB-Schlauch", "koffer")]
