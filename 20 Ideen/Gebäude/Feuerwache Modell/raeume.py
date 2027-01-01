"""Maße und Räume der Feuerwache. Alle Zahlen in Metern; x nach rechts und z zur Straße hin, von der Straße aus gesehen. z = 0 ist die Straßenfassade."""
import math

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
ALARM = (41.0, 50.0, -18.6, -1.0)    # Alarmflügel der Freiwilligen Feuerwehr zwischen Haupthaus und Turm
TURM = (50.0, 59.0, -9.6, -.6)
RECHTS = (59.0, 74.0, -66.0, -1.2)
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
UETURM = (33.0, 40.4, -48.3, -41.7)  # Übungsturm am rechten Rand des Übungsfeldes
UT_EBENEN = [2.5, 6.0, 8.5, 11.0, 14.5, 18.0, 21.5]      # Fußböden; die Brüstungen liegen einen Meter höher, also auf 3,5, 7 und 12 m
UT_BRUESTUNG = 1.0
# Hof und Technik
TOR_SEITE = (-71.0, 8.0)             # zweite Ausfahrt links hinten: Mitte, Breite
SEITENSTRASSE = (-78.0, -69.0)
TOR_PARK = (84.0, 6.0)               # Tor des Alarmparkplatzes in der Fahrgasse
TORFLUEGEL = [(1.15, 4.3), (1.5, 2.2), (2.0, 2.4)]       # Breite, Höhe; vier Flügel je Falttor
AMPELN = [(-57.9, 30.1, -90), (62.9, 16.9, 90), (-68.4, -61.0, 0), (-78.6, -81.0, 180)]
TANKDACH = (32.0, 48.0, -68.6, -57.4)
TANKINSEL = (34.0, 46.0, -63.8, -62.2)
TANKSPUR = (-59.9, -66.1)            # Mitten der beiden Spuren
TANKLAGER = (54.6, -73.4)
DECKEL = [(51.5, -72.2), (53.0, -72.2), (54.5, -72.2)]   # Domschächte der beiden Erdtanks und des Abscheiders
ABSCHEIDER = [(56.6, -37.2), (56.6, -38.5), (56.6, -39.8)]
BRAND = (8.2, 20.4, -51.6, -49.16)   # 40-Fuß-Container, darauf einer mit 20 Fuß
MUELL = (60.2, 73.8, -73.4, -66.9)
UNTERSTAND = (-54.4, -30.0, -84.9, -75.2)                 # offene Halle für die acht Fahrzeuge draußen: vier Bögen zum Hof, Rückwand zur Fahrgasse
US_BOGEN = (5.3, 3.3, .85)           # Breite, Kämpferhöhe, Stich; das höchste Fahrzeug darunter misst 2,98 m
US_H = 4.7                           # Unterkante des Gesimses
US_JOCHE = [-54 + 5.9 * (i + .5) for i in range(4)]       # Bogenmitten, je Bogen zwei Plätze
PKW_LINKS = [(-62, 3, -82.0, 180), (-62, 12, -96.6, 0)]   # Parkplätze links der hinteren Halle: x links, Anzahl, hintere Kante, Blickrichtung
LADESAEULEN = [(x, -84.25) for x in US_JOCHE] + [(-59.5, -76.1), (-59.5, -96.95)]
UEBHAUS = (66.5, 91.5, -90.5, -76.5) # Atemschutz-Übungshaus
UH_TUER = -83.15
STRECKE, STRECKE_EBENEN = (84, 88, -89, -82), 2
GRUND = (-66.0, 93.5, HINTEN[2] - 3, 17.5)               # Grundstück
ALARMPLATZ = (75.5, 92.5, -58.5, 9.0)                    # Alarmparkplatz: zwei Reihen, dazwischen 6 m Fahrgasse
ALARM_VORN = (52.0, 74.5, 5.5, 11.0)                     # eine weitere Reihe auf dem Vorplatz rechts
BARRIEREFREI = (-41.0, -37.5, 5.5, 10.5)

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
# Erdgeschoss links: Wachzentrale und Besucher
raum(0, "Haupthaus", "Eingangshalle", -38, -33, K1, V, "stein_boden"); raum(0, "Haupthaus", "Sanitätsraum", hx0, -38, K1, -3.2, "fliesen"); raum(0, "Haupthaus", "WC barrierefrei", hx0, -38, -3.2, V, "fliesen"); raum(0, "Haupthaus", "Wachzentrale", -33, -30, K1, V)
raum(0, "Haupthaus", "Treppe West", hx0, -34.5, H1, K1, "stein_boden"); raum(0, "Haupthaus", "Aufzug", -34.5, -32.3, -9.75, K1, "stein_boden"); raum(0, "Haupthaus", "Flur", -34.5, -30, H1, -9.75, "stein_boden")
raum(0, "Haupthaus", "WC", hx0, -36.2, hz0, H1, "fliesen"); raum(0, "Haupthaus", "Besprechung", -36.2, -30, hz0, H1)
# Erdgeschoss rechts: zwei getrennte Schleusen, jeweils Halle → Schwarzbereich → Duschen → Umkleide; der Alarmweg läuft daran vorbei
A1 = -15.6
raum(0, "Haupthaus", "Schwarzbereich Herren", 30, 35, hz0, A1, "gummi"); raum(0, "Haupthaus", "Duschen und WC Herren", 35, hx1, hz0, A1, "fliesen"); raum(0, "Haupthaus", "Alarmgang", 30, hx1, A1, H1, "stein_boden")
raum(0, "Haupthaus", "Schwarzbereich Damen", 30, 32.6, H1, -10.9, "gummi"); raum(0, "Haupthaus", "Duschen und WC Damen", 30, 32.6, -10.9, K1, "fliesen"); raum(0, "Haupthaus", "Alarmflur", 32.6, 34.5, H1, K1, "stein_boden"); raum(0, "Haupthaus", "Treppe Ost", 34.5, hx1, H1, K1, "stein_boden")
raum(0, "Haupthaus", "Umkleide Damen", 30, hx1, K1, -3.4, "fliesen"); raum(0, "Haupthaus", "Kleiderkammer", 30, hx1, -3.4, V)
ax0, ax1, az0, az1 = ALARM[0], ALARM[1] - I, ALARM[2] + I, ALARM[3] - I
raum(0, "Alarmflügel", "Alarmeingang", ax0, ax1, -5.6, az1, "stein_boden"); raum(0, "Alarmflügel", "Umkleide Herren", ax0, ax1, az0, -5.6, "fliesen")

raum(1, "Haupthaus", "Schulungsraum 1", hx0, -27.5, K1, V); raum(1, "Haupthaus", "Schulungsraum 2", -27.5, -15, K1, V)
raum(1, "Haupthaus", "Küche", -15, -10, K1, V, "fliesen"); raum(1, "Haupthaus", "Aufenthalts- und Speiseraum", -10, 10, K1, V)
raum(1, "Haupthaus", "Wachleitung", 10, 15, VF, V); raum(1, "Haupthaus", "Wehrführung der Freiwilligen", 15, 20, VF, V)
raum(1, "Haupthaus", "Fitnessraum", 20, 30, VF, V, "gummi"); raum(1, "Haupthaus", "Atemschutz: prüfen und montieren", 30, hx1, VF, V, "fliesen")
raum(1, "Haupthaus", "Flur vorn", 10, hx1, K1, VF, "stein_boden")
raum(1, "Haupthaus", "Treppe West", hx0, -34.5, H1, K1, "stein_boden"); raum(1, "Haupthaus", "Aufzug", -34.5, -32.3, -9.75, K1, "stein_boden")
raum(1, "Haupthaus", "Foyer Schulung", -32.3, -20, K2, K1, "stein_boden"); raum(1, "Haupthaus", "WC Schulung", -20, -15, K2, K1, "fliesen"); raum(1, "Haupthaus", "Vorräte", -15, -10, K2, K1, "fliesen")
raum(1, "Haupthaus", "Durchgang", -10, -8, K2, K1, "stein_boden"); raum(1, "Haupthaus", "WC und Duschen Herren", -8, -2, K2, K1, "fliesen"); raum(1, "Haupthaus", "WC und Duschen Damen", -2, 4, K2, K1, "fliesen"); raum(1, "Haupthaus", "Spinde Tagdienst", 4, 10, K2, K1, "fliesen")
raum(1, "Haupthaus", "Putzmittel", 10, 12, K2, K1, "fliesen"); raum(1, "Haupthaus", "Archiv", 12, 14, K2, K1); raum(1, "Haupthaus", "Wäsche und Trocknen", 14, 18, K2, K1, "fliesen"); raum(1, "Haupthaus", "Kompressor", 18, 22.5, K2, K1, "fliesen"); raum(1, "Haupthaus", "Atemschutz: Lager", 22.5, 29, K2, K1, "fliesen")
raum(1, "Haupthaus", "Atemschutz: waschen und trocknen", 29, 34.5, K2, K1, "fliesen"); raum(1, "Haupthaus", "Treppe Ost", 34.5, hx1, H1, K1, "stein_boden")
raum(1, "Haupthaus", "Flur hinten", -34.5, 34.5, H1, K2, "stein_boden"); raum(1, "Haupthaus", "Vorraum Aufzug", -34.5, -32.3, K2, -9.75, "stein_boden")
# Zum Hof: Büros des Tagdienstes, Räume der Freiwilligen, vier Ruheräume für lange Lagen und vier Rutschstangen
HINTERE_RAEUME = [("Stabsraum", hx0, -30), ("Lehrmittel", -30, -25), ("Rutschstange", -25, -22.5), ("Jugendfeuerwehr", -22.5, -15), ("Büro Einsatzplanung", -15, -10), ("Rutschstange", -10, -7.5), ("Büro Gerätewarte", -7.5, -2.5), ("Büro Brandschutz", -2.5, 2.5), ("Gesprächsraum", 2.5, 5), ("Rutschstange", 5, 7.5),
                  ("Ruheraum 1", 7.5, 10), ("Ruheraum 2", 10, 12.5), ("Ruheraum 3", 12.5, 15), ("Ruheraum 4", 15, 17.5), ("Bereitschaftsraum", 17.5, 25), ("Rutschstange", 25, 27.5), ("Feldbetten", 27.5, 30), ("Atemschutz: Annahme schwarz", 30, 33.5), ("Funkwerkstatt", 33.5, hx1)]
for _n, _a, _b in HINTERE_RAEUME: raum(1, "Haupthaus", _n, _a, _b, hz0, H1, "gummi" if _n in ("Rutschstange", "Atemschutz: Annahme schwarz") else "parkett")
raum(1, "Alarmflügel", "Seminarraum", ax0, ax1, VF, az1); raum(1, "Alarmflügel", "Flur Alarmflügel", ax0, ax1, K1, VF, "stein_boden"); raum(1, "Alarmflügel", "Flur Ost", ax0, 42.85, az0, K1, "stein_boden")
raum(1, "Alarmflügel", "Geräteprüfung", 42.85, ax1, -12.8, K1, "fliesen"); raum(1, "Alarmflügel", "Florianstube", 42.85, ax1, az0, -12.8)

raum(0, "Schlauchturm", "Schlauchturm", TURM[0] + I, TURM[1] - I, TURM[2] + I, TURM[3] - I, "fliesen")
rx0, rx1, rz0, rz1 = RECHTS[0] + I, RECHTS[1] - I, RECHTS[2] + I, RECHTS[3] - I
raum(0, "Rechtes Gebäude", "Schlauchpflege", rx0, rx1, -9.6, rz1, "fliesen"); raum(0, "Rechtes Gebäude", "Lager Rollcontainer und Material", rx0, rx1, -31, -9.6, "hallenboden")
raum(0, "Rechtes Gebäude", "Waschhalle", rx0, rx1, -39.4, -31, "fliesen"); raum(0, "Rechtes Gebäude", "Fahrzeugwerkstatt", rx0, rx1, -57, -39.4, "hallenboden")
raum(0, "Rechtes Gebäude", "Ersatzteile und Reifen", 65.5, rx1, rz0, -57, "hallenboden"); raum(0, "Rechtes Gebäude", "Meisterbüro", rx0, 65.5, -61.5, -57); raum(0, "Rechtes Gebäude", "Gefahrstofflager", rx0, 65.5, rz0, -61.5, "fliesen")
lx0, lx1, lz0, lz1 = LINKS[0] + I, LINKS[1] - I, LINKS[2] + I, LINKS[3] - I
raum(0, "Linke Halle", "Abrollbehälter", lx0, lx1, lz0, -20.3, "hallenboden"); raum(0, "Linke Halle", "Heizung und Hausanschluss", lx0, lx1, -11, -5, "fliesen"); raum(0, "Linke Halle", "Server, Funk und USV", lx0, lx1, -5, lz1, "fliesen"); raum(0, "Linke Halle", "Notstrom", lx0, lx1, -20.3, -11, "hallenboden")
raum(0, "Hintere Halle", "Fahrzeughalle hinten", HINTEN[0] + I, HINTEN[1] - I, HINTEN[2] + I, HINTEN[3] - I, "hallenboden")
# Atemschutz-Übungshaus: Umkleide → Vorbereitung → Konditionsraum → Schleuse → Übungsraum → Schleuse → Zielraum → zurück zur Nachbereitung
ux0, ux1, uz0, uz1 = UEBHAUS[0] + I, UEBHAUS[1] - I, UEBHAUS[2] + I, UEBHAUS[3] - I; _u = lambda *a: raum(0, "Übungshaus", *a)
_u("Eingang Übungshaus", ux0, 77.5, -84.4, -81.9, "stein_boden"); _u("Umkleide Übung Herren", ux0, 71.2, -81.9, uz1, "fliesen"); _u("Umkleide Übung Damen", ux0, 71.2, uz0, -84.4, "fliesen"); _u("Dusche Übung Herren", 71.2, 73.4, -81.9, uz1, "fliesen"); _u("Dusche Übung Damen", 71.2, 73.4, uz0, -84.4, "fliesen")
_u("Technik Übungshaus", 73.4, 75.5, -81.9, uz1, "hallenboden"); _u("Erste Hilfe", 73.4, 75.5, uz0, -84.4, "fliesen"); _u("Vorbereitung und Nachbereitung", 75.5, 82, -81.9, uz1, "fliesen"); _u("Konditionsraum", 75.5, 80, uz0, -84.4, "gummi"); _u("Leitstand", 77.5, 82, -84.4, -81.9)
_u("Schleuse 1", 80, 82, uz0, -84.4, "gummi"); _u("Übungsraum", 82, ux1, uz0, -81, "gummi"); _u("Zielraum", 82, 89, -81, uz1, "gummi"); _u("Schleuse 2", 89, ux1, -81, uz1, "gummi")

# ---------------------------------------------------------------- TÜREN: Geschoss, x, z, Richtung der Wand ("x" = Wand läuft in x), Breite
T = [(0, -30, -2.4, "z", 1.1), (0, -33, -3.2, "z", 1.1), (0, -38, -5.2, "z", 1.1), (0, -38, -1.9, "z", 1.0), (0, -35.5, K1, "x", 1.3), (0, -34.5, -12.6, "z", 1.4), (0, -33.4, -9.75, "x", 1.1), (0, -30, -12.4, "z", 1.4), (0, -37.4, H1, "x", 1.0), (0, -31.4, H1, "x", 1.1),
     # Alarmweg: Eingang, Umkleiden, Alarmgang, hinter den Fahrzeugen in die Halle
     (0, 41, -4.5, "z", 1.4), (0, 45.3, -5.6, "x", 1.6), (0, 41, -14.6, "z", 1.4), (0, 33.55, K1, "x", 1.4), (0, 33.55, H1, "x", 1.4), (0, 30, -14.6, "z", 1.6),
     # Rückweg: schwarz, Dusche, weiß
     (0, 30, -16.35, "z", 1.2), (0, 35, -17.2, "z", 1.1), (0, 41, -17.2, "z", 1.1), (0, 30, -12.2, "z", 1.2), (0, 31.3, -10.9, "x", 1.0), (0, 31.3, K1, "x", 1.0),
     (0, 34.5, -12.6, "z", 1.4), (0, 41, -2.2, "z", 1.2), (0, 30, -1.4, "z", 1.4), (0, 59, -5, "z", 1.6),
     (1, -34.5, -12.6, "z", 1.4), (1, -33.4, -9.75, "x", 1.1), (1, -33.4, K2, "x", 1.8), (1, -32.3, -10.7, "z", 1.5), (1, -30.6, K1, "x", 1.4), (1, -24, K1, "x", 1.4), (1, -17.5, K2, "x", 1.0), (1, -26, K2, "x", 3.0), (1, -12.5, K1, "x", 1.1), (1, -12.5, K2, "x", 1.1), (1, -10, -3.2, "z", 1.6),
     (1, -9, K1, "x", 1.6), (1, -9, K2, "x", 1.8), (1, -5, K2, "x", 1.1), (1, 1, K2, "x", 1.1), (1, 7, K2, "x", 1.1), (1, 10, -6.55, "z", 1.4), (1, 12.5, VF, "x", 1.0), (1, 17.5, VF, "x", 1.0), (1, 25, VF, "x", 1.4), (1, 33, VF, "x", 1.3),
     (1, 11, K2, "x", 1.0), (1, 13, K2, "x", 1.0), (1, 16, K2, "x", 1.1), (1, 20.2, K2, "x", 1.1), (1, 25.5, K2, "x", 1.2), (1, 25.5, K1, "x", 1.2), (1, 31.5, K2, "x", 1.2), (1, 31.5, K1, "x", 1.2), (1, 37, K1, "x", 1.4), (1, 34.5, -12.6, "z", 1.4),
     (1, 41, -6.55, "z", 1.4), (1, 50, -6.55, "z", 1.4), (1, 46, VF, "x", 1.2), (1, 41.95, K1, "x", 1.4), (1, 42.85, -10.2, "z", 1.2), (1, 42.85, -15.4, "z", 1.2),
     (0, 63, -9.6, "x", 3.0), (0, 71, -31, "x", 1.4), (0, 71, -39.4, "x", 1.4), (0, 69.5, -57, "x", 3.0), (0, 62, -57, "x", 1.1), (0, -58.5, -20.3, "x", 1.4), (0, -58.5, -11, "x", 1.4), (0, -58.5, -5, "x", 1.2)]
T += [(1, {"Stabsraum": -32, "Funkwerkstatt": 34.02}.get(_n, (_a + _b) / 2), H1, "x", .95 if _b - _a < 3 or _n == "Funkwerkstatt" else 1.2) for _n, _a, _b in HINTERE_RAEUME]
T += [(0, 69, -81.9, "x", 1.0), (0, 69, -84.4, "x", 1.0), (0, 71.2, -79, "z", .9), (0, 71.2, -87.5, "z", .9), (0, 74.45, -81.9, "x", 1.0), (0, 74.45, -84.4, "x", 1.2), (0, 76.5, -81.9, "x", 1.3), (0, 76.5, -84.4, "x", 1.3), (0, 77.5, -83.15, "z", 1.0),
      (0, 80, -87, "z", 1.2), (0, 82, -87, "z", 1.2), (0, 90, -81, "x", 1.2), (0, 89, -79, "z", 1.2), (0, 82, -79, "z", 1.2)]
STANGEN = [(r["x0"] + .75, -15.6) for r in R if r["name"] == "Rutschstange"]
AUFZUG = [("schwarz", 30.2, 31.9, -18.7, -17.1), ("weiß", 30.2, 31.9, -2.25, -.5)]      # zwei Lastenaufzüge: gebrauchtes Gerät hinten hinauf, geprüftes vorn hinunter
AUSSEN_X = {hx0, hx1, ax0, ax1, rx0, rx1, lx0, lx1, TURM[0] + I, TURM[1] - I, HINTEN[0] + I, HINTEN[1] - I, ux0, ux1}
AUSSEN_Z = {hz0, hz1, az0, az1, rz0, rz1, lz0, lz1, TURM[2] + I, TURM[3] - I, HINTEN[2] + I, HINTEN[3] - I, uz0, uz1}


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


SPINDE = (65, 18)                    # Doppelspinde Herren, Damen; so stehen sie im Modell


# ---------------------------------------------------------------- FAHRZEUGE
# Länge, Breite, Höhe, Radstand, Überhang vorn, Sitze, Quelle der Maße: D = Datenblatt, V = vergleichbares Fahrzeug oder Fahrgestell, A = angenommen.
# Radstand und Überhang vorn sind bei V und A ebenfalls nur vergleichbare Werte. Bei Drehleitern zählt der Korb zum Überhang.
FLOTTE = {
    "ELW 1 Schäfer": (5.99, 2.04, 2.8, 3.64, 1.0, 4, "V"), "HLF 20 WISS": (9.23, 2.5, 3.3, 4.9, 1.43, 6, "D"), "PTLF 4000": (8.0, 2.55, 3.5, 4.35, 1.45, 2, "V"), "DLK 23/12 Scania": (10.3, 2.5, 3.2, 4.55, 2.6, 2, "D"),
    "ELW 1 WAS": (7.62, 2.24, 3.08, 4.325, 1.0, 4, "V"), "HLF 20 VARUS": (8.6, 2.35, 3.3, 4.16, 1.3, 8, "D"), "DLK 23/12 Atego": (10.05, 2.5, 3.3, 4.76, 2.35, 3, "D"), "RW-K": (7.9, 2.55, 3.3, 4.5, 1.4, 3, "A"),
    "TLF 20/40": (8.0, 2.5, 3.3, 4.1, 1.4, 3, "V"), "LF 10 Ziegler": (7.3, 2.5, 3.3, 3.95, 1.4, 9, "V"), "RW-L": (8.8, 2.55, 3.4, 4.5, 1.45, 6, "D"), "LF 20 KatS": (8.6, 2.5, 3.3, 3.95, 1.4, 9, "D"),
    "GW-L2 Ziegler": (8.4, 2.55, 3.3, 4.25, 1.4, 6, "V"), "GW-Taucher": (8.5, 2.55, 3.5, 4.55, 1.45, 6, "A"), "ELW 2": (9.0, 2.55, 3.5, 4.85, 1.3, 3, "A"), "WLF-K": (9.7, 2.55, 3.9, 5.15, 1.5, 3, "D"), "WLF Bad Orb": (9.21, 2.5, 3.37, 4.9, 1.45, 3, "V"),
    "GW-G": (8.6, 2.5, 3.3, 4.76, 1.3, 3, "D"), "GW-Hygiene": (7.3, 2.3, 3.1, 4.35, 1.05, 4, "D"), "MLF Ziegler": (6.5, 2.35, 2.9, 3.75, 1.05, 6, "D"), "KLEF": (6.32, 2.17, 2.95, 3.64, 1.0, 2, "D"), "TLF 4000 Schmitz": (8.0, 2.5, 3.3, 4.25, 1.45, 3, "D"),
    "GW-HFS": (8.4, 2.55, 3.3, 4.5, 1.4, 3, "V"), "GW-Höhenrettung": (8.02, 2.4, 3.3, 4.16, 1.3, 6, "D"), "GW-IuK": (10.59, 2.55, 3.8, 5.425, 1.45, 3, "D"), "GW-L Unimog": (7.0, 2.5, 3.3, 3.85, 1.15, 3, "V"), "WLF Arocs": (9.2, 2.55, 3.5, 4.6, 1.5, 2, "V"),
    "GW-Mess": (7.82, 2.55, 3.3, 4.16, 1.3, 2, "D"), "CBRN-Erkunder": (5.93, 2.02, 2.75, 3.665, 1.0, 4, "V"), "GW-Drohne": (6.9, 2.24, 2.95, 3.665, 1.0, 4, "V"), "GW-T Unimog": (7.0, 2.5, 3.3, 3.85, 1.15, 3, "V"), "TLF 3000 Unimog": (7.15, 2.55, 3.2, 3.85, 1.15, 2, "V"),
    "MZF": (5.99, 2.04, 2.8, 3.64, 1.0, 6, "V"), "ELW 1 Gelände": (5.99, 2.04, 2.6, 3.64, 1.0, 4, "V"), "ELW UG-ÖEL": (7.37, 2.02, 2.98, 4.325, 1.0, 4, "V"), "FwA-Notstrom": (4.4, 1.9, 2.4, .75, 2.5, 0, "A"),
    "KdoW Ranger": (5.37, 1.92, 2.05, 3.27, .95, 5, "V"), "KdoW Grenadier": (4.9, 1.93, 2.15, 2.92, .9, 5, "D"), "KdoW Explorer": (4.47, 1.87, 1.75, 2.77, .85, 5, "V"), "KdoW ID.3": (4.26, 1.81, 1.7, 2.77, .85, 5, "V")}
TYP = {n: q[:3] for n, q in FLOTTE.items()}; ACHSEN = {n: q[3:5] for n, q in FLOTTE.items()}; SITZE = {n: q[5] for n, q in FLOTTE.items()}
# Simon zählt von rechts nach links (von der Straße gesehen): Platz 1 ist Tor 12 im Haupthaus und Tor 30 in der hinteren Halle. Die Listen laufen von links nach rechts, deshalb umgedreht.
VORN = ["ELW 1 Schäfer", "HLF 20 WISS", "PTLF 4000", "DLK 23/12 Scania", "ELW 1 WAS", "HLF 20 VARUS", "DLK 23/12 Atego", "RW-K", "TLF 20/40", "LF 10 Ziegler", "RW-L", "LF 20 KatS"][::-1]
HINTEN_VORN = ["GW-L2 Ziegler", "GW-Taucher", "ELW 2", "WLF-K", "WLF Bad Orb", "GW-G", "GW-Hygiene", "MLF Ziegler", "KLEF", "TLF 4000 Schmitz"][::-1]
# Zweite Reihe: von Simon bestätigt am 01.01.2027; hinter jedem Fahrzeug steht eins mit verwandter Aufgabe
HINTEN_REIHE2 = ["GW-HFS", "GW-Höhenrettung", "GW-IuK", "GW-L Unimog", "WLF Arocs", "GW-Mess", "CBRN-Erkunder", "GW-Drohne", "GW-T Unimog", "TLF 3000 Unimog"][::-1]
# Im Unterstand links der hinteren Halle: Nummer des Platzes von rechts; die Elektroautos teilen sich eine Ladesäule
DRAUSSEN = {1: "KdoW Explorer", 2: "KdoW ID.3", 3: "KdoW Ranger", 4: "KdoW Grenadier", 5: "MZF", 6: "ELW 1 Gelände", 7: "ELW UG-ÖEL", 8: "FwA-Notstrom"}


def draussen():
    """Standorte (Name, x, z); alle schauen durch die Bögen in den Hof."""
    return [(n, US_JOCHE[(8 - i) // 2] + (1.25 if i % 2 else -1.25), -76.4 - TYP[n][0] / 2) for i, n in DRAUSSEN.items()]


# Abrollbehälter: Auswahl von Simon bestätigt am 01.01.2027. Länge, Breite, Höhe, Bauart; Kofferhöhen nach dem Prospekt, Mulde, Tank und Kran/Rüst angenommen.
ABROLL = {"AB-Mulde": (6.9, 2.5, 1.75, "mulde"), "AB-Hochwasser": (6.9, 2.5, 2.5, "koffer3"), "AB-Dekon": (6.9, 2.5, 2.63, "dekon"), "AB-Atemschutz": (6.9, 2.5, 2.63, "koffer4"), "AB-MANV": (6.9, 2.5, 2.63, "zelt"),
          "AB-Kran/Rüst": (6.9, 2.5, 2.3, "pritsche"), "AB-Lüfter": (6.9, 2.5, 2.6, "luefter"), "AB-Waldbrand": (5.9, 2.5, 2.4, "koffer3"), "AB-Schaum": (6.9, 2.5, 2.56, "koffer4"), "AB-Wasser": (6.9, 2.5, 2.4, "tank")}
AB = (6.9, 2.5, 2.63)                # größter Abrollbehälter
# Die drei vordersten Tore liegen so nah am Haupthaus, dass der Wechsellader im Hof wenden muss; dort stehen die Behälter, die am wenigsten eilig sind.
AB_ART = [(n, q[3]) for n, q in ABROLL.items()]

# ---------------------------------------------------------------- ALARMIERUNG
DIENST = (8, 18, 20)                 # Uhr, Uhr, Hauptamtliche; nachts alarmiert die Leitstelle von außen
BESETZUNG = [("ELW 1", 2, 4), ("HLF 1", 6, 6), ("DLK 1", 2, 2), ("HLF 2", 6, 8), ("TLF 1", 2, 2), ("ZENTRALE", 2, 2)]      # besetzt, Sitze; Verteilung von Simon bestätigt am 01.01.2027
TAGDIENST = {"ELW 1": "ELW 1 Schäfer", "HLF 1": "HLF 20 WISS", "DLK 1": "DLK 23/12 Scania", "HLF 2": "HLF 20 VARUS", "TLF 1": "PTLF 4000"}      # Vorschlag: die Fahrzeuge an den Toren 12, 11, 9, 7 und 10
# Bildschirme: Geschoss, Inhalt, x, Höhe der Mitte über dem Boden, z, Blickrichtung (90 = nach rechts), Maßstab, beidseitig, Aufhängung bis Höhe
SCHIRME = [(0, "einsatz", x, 4.94, -14.8, 90, 1.0, True, EG - 1.1) for x in (-15, 0, 15)] + [(0, "einsatz", x, 5.2, -79.75, 90, 1.0, True, HALLE_H - .25) for x in (-15, 15)] + [(0, "einsatz", -29.84, 2.2, -15.6, 90, 1.0, False, 0), (0, "besetzung", 29.84, 2.2, -10.5, -90, 1.0, False, 0), (0, "einsatz", 45.3, 3.05, -5.44, 0, .95, False, 0)]
SCHIRME += [(0, "einsatz", -30.16, 1.9, -4.6, -90, .7, False, 0), (0, "besetzung", -30.16, 1.9, -6.2, -90, .7, False, 0)]
SCHIRME += [(1, "einsatz", x, 2.48, z, 90, .6, True, 4.6) for x, z in ((-12, -12.65), (8.8, -12.65), (24, -12.65), (22, -6.55))] + [(1, "einsatz", -5.2, 1.95, K1 + .08, 0, 1.0, False, 0), (1, "besetzung", -2.9, 1.95, K1 + .08, 0, 1.0, False, 0), (1, "besetzung", 14.92, 1.9, -2.6, -90, .7, False, 0)]
OHNE_GEBER = ("Aufzug", "Vorraum Aufzug", "Rutschstange", "Archiv", "Fahrzeughalle", "Fahrzeughalle hinten", "Schlauchturm")


def _geber():
    """In jedem Raum ein Lautsprecher mit Blitzleuchte über der Tür, in Räumen über 60 m² zwei, in den langen Fluren alle acht Meter."""
    aus = []
    for q in R:
        if q["name"] in OHNE_GEBER: continue
        mx, mz, d = (q["x0"] + q["x1"]) / 2, (q["z0"] + q["z1"]) / 2, .16 if q["g"] == 0 else .08; l = []
        for g, x, z, w, _ in T:
            if g != q["g"]: continue
            if w == "x" and q["x0"] < x < q["x1"]: l += [(g, x, c + s * d, 0 if s > 0 else 180) for c, s in ((q["z0"], 1), (q["z1"], -1)) if abs(z - c) < .5]
            if w == "z" and q["z0"] < z < q["z1"]: l += [(g, c + s * d, z, 90 if s > 0 else -90) for c, s in ((q["x0"], 1), (q["x1"], -1)) if abs(x - c) < .5]
        lang = q["x1"] - q["x0"]
        if q["name"].startswith("Flur ") and lang > 16: l = [(q["g"], q["x0"] + (i + .5) * lang / round(lang / 8), q["z1"] - d, 180) for i in range(round(lang / 8))]
        elif not l: l = [(q["g"], mx, q["z0"] + d, 0)]
        else: l = l[:1] + ([max(l, key=lambda p: abs(p[1] - l[0][1]) + abs(p[2] - l[0][2]))] if flaeche(q) > 60 and len(l) > 1 else [])
        aus += l
    return aus


ALARMGEBER = _geber()
HALLENGEBER = [(x, 4.9, -.47, 180) for x in (-20, -10, 0, 10, 20)] + [(x, 4.9, hz0 + .02, 0) for x in (-20, -5, 10, 25)] + [(x, 5.3, HINTEN[3] - I - .02, 180) for x in (-20, 0, 20)] + [(x, 5.3, HINTEN[2] + I + .02, 0) for x in (-20, 0, 20)]
HOFLAUTSPRECHER = [(-20, 5.6, HAUPT[2] - .1, 180), (20, 5.6, HAUPT[2] - .1, 180), (-20, 5.9, HINTEN[3] + .1, 0), (20, 5.9, HINTEN[3] + .1, 0)]
SIRENE = ((TURM[0] + TURM[1]) / 2, 25.5, (TURM[2] + TURM[3]) / 2)      # in der offenen Bogenhalle des Schlauchturms, wie eine Glocke


# ---------------------------------------------------------------- SOLAR
def _solar():
    """Gebäude, Dachseite, Höhe der Mansarde, Reihen, Module je Reihe, von u, bis u, waagerechte Tiefe der Schräge, Himmelsseite im Modell."""
    aus = []
    for R_, h, seiten in ((HINTEN, 2.9, "SNOW"), (RECHTS, 2.4, "OW"), (UEBHAUS, 2.4, "SN")):
        t = (min(R_[1] - R_[0], R_[3] - R_[2]) - 3.5) / 2 * .45
        for s in seiten:
            a, b = (R_[0], R_[1]) if s in "SN" else (R_[2], R_[3]); a, b = a + 1.75, b - 1.75
            if s in "NO": a, b = -b, -a
            n_r = int((math.hypot(t, 1) - .25) / 1.16); rand = (.25 + n_r * 1.16) * t / math.hypot(t, 1); n = int((b - a - 2 * rand - .2) / 1.78); aus.append((R_, s, h, n_r, n, a, b, t, None))
    return aus


SOLARFELDER = _solar()
MODULE_ZAHL = sum(q[3] * q[4] for q in SOLARFELDER)
SOLAR_KWP = MODULE_ZAHL * .44        # Modul 1,76 × 1,13 m mit 440 W
