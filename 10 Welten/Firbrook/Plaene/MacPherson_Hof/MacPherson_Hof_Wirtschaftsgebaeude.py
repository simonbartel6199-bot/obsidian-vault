#!/usr/bin/env python3
"""Grundrisse der Wirtschaftsgebäude auf dem MacPherson-Hof, leer und eingerichtet (bestätigt 15.12.2026).

1 Einheit = 1 m, Norden oben. Außenmaße wie im Lageplan (MacPherson_Hof_Lageplan.py).
Koordinaten je Gebäude ab der Innenkante Nordwest (x nach Osten, y nach Süden).
Wände: Feldstein 0,5 m (Scheune, Hofladen), Mauerwerk 0,3 m (Häuschen des Blockheizkraftwerks),
Holz 0,2 m auf Feldsteinsockel (Hallen und Ställe); Innenwände vereinfacht als Linie.

Die Daten stehen Raum für Raum in RAEUME; jeder Raum lässt sich einzeln ausgeben und prüfen.
Fahrzeuge und Geräte stehen als Einrichtung mit ihrer Stellfläche (Länge und Breite überschlagen;
genaue Maße im Fuhrparkdokument).

Aufruf:
  python3 MacPherson_Hof_Wirtschaftsgebaeude.py                     ganzes Blatt, leer und eingerichtet (SVG neben dem Skript)
  python3 MacPherson_Hof_Wirtschaftsgebaeude.py --liste             alle Räume mit Fläche
  python3 MacPherson_Hof_Wirtschaftsgebaeude.py --raum "Werkstatt"  ein Raum: Fläche, Fenster, Tore, Einrichtung, Prüfung; SVG des Raums
  python3 MacPherson_Hof_Wirtschaftsgebaeude.py --raum "Scheune/Tenne"   bei gleichen Namen mit Gebäude davor
  python3 MacPherson_Hof_Wirtschaftsgebaeude.py --pruefen           alle Räume prüfen (Einrichtung im Raum, keine Überschneidung, Tore frei)

Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Palette wie im Stadtplan. Nur Python 3, keine weiteren Pakete."""
import os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", stein="#b9b2a2",
         holzwand="#a8845a", raum="#fbf9f4", neben="#e4ded0", offen="#dfe6d3", weg="#cbbfa2", rot="#8a1216",
         glas="#9fc3d9", holz="#c9a77c", alt="#a8845a", modern="#9aa3a8", stroh="#e3cf86", nass="#cfe0e6",
         gruen="#8fa87a", fahrzeug="#7c8a6e", tier="#d9c6b0")

# Gebäude: lichte Innenmaße, Wandstärke und Baustoff, Lage der Geschosse auf dem Blatt
GEBAEUDE = {
    "Gerätehalle":     dict(ib=55.6, ih=10.3,  wand=0.2, stoff="holzwand", offen="S", geschosse={"Erdgeschoss": (0, 0)}),
    "Scheune":         dict(ib=29.0, ih=17.0, wand=0.5, stoff="stein",    geschosse={"Erdgeschoss": (0, 14), "Heuboden": (32, 14)}),
    "Maschinenhalle":  dict(ib=23.6, ih=14.6, wand=0.2, stoff="holzwand", geschosse={"Erdgeschoss": (64, 14)}),
    "Laufstall":       dict(ib=39.6, ih=19.6, wand=0.2, stoff="holzwand", offen="S", geschosse={"Erdgeschoss": (0, 37)}),
    "Stall für Schafe und Ziegen": dict(ib=17.6, ih=21.6, wand=0.2, stoff="holzwand", offen="O", geschosse={"Erdgeschoss": (43, 37)}),
    "Hofladen mit Käserei": dict(ib=14.0, ih=10.0, wand=0.5, stoff="stein", geschosse={"Erdgeschoss": (65, 37), "Keller": (83, 37)}),
    "Blockheizkraftwerk":  dict(ib=7.4,  ih=4.4,  wand=0.3, stoff="stein", geschosse={"Erdgeschoss": (65, 53)}),
}

# Räume: Gebäude, Geschoss, Rechteck (x, y, b, h), Nebenfläche?, Fenster, Tore, Einrichtung.
#   Fenster: (Wand N/S/W/O, von, Länge)
#   Tore:    (Wand N/S/W/O, von, Ziel, Breite) – Ziel ist ein Raumname oder "außen"; Tür = Breite 0,9 bis 1,2 m
#   Einrichtung: (Name, x, y, b, h, Art); Art: holz, alt, modern, stroh, nass, gruen, fahrzeug, tier
def R(geb, geschoss, name, x, y, b, h, neben=False, fenster=(), tore=(), einr=()):
    return dict(geb=geb, geschoss=geschoss, name=name, x=x, y=y, b=b, h=h, neben=neben,
                fenster=list(fenster), tore=list(tore), einr=list(einr))

FELD = 55.6 / 9   # Feldbreite der Gerätehalle, rund 6,18 m
def feld(i, name, geraete):
    """Ein offenes Feld der Gerätehalle; geraete: [(Name, b, h, Art)] nebeneinander von Westen, an der Rückwand."""
    x0 = i * FELD; e = []; x = x0 + 0.3
    for n, b, h, art in geraete:
        e.append((n, round(x, 2), 0.3, b, h, art)); x += b + 0.4
    return R("Gerätehalle", "Erdgeschoss", name, round(x0, 2), 0, round(FELD, 2), 10.3, tore=[("S", 0.4, "außen", round(FELD - 0.8, 2))], einr=e)

RAEUME = [
    # ---- Gerätehalle 56 x 9 m: neun offene Felder zwischen Holzstützen, nach Süden offen ----
    feld(0, "Feld 1 · Mähwerke", [("Frontmähwerk Pöttinger Novacat 261 Alpha Motion", 2.57, 1.8, "modern"), ("Heckmähwerk Pöttinger Novadisc 302, hochgeklappt", 1.8, 3.2, "modern")]),
    feld(1, "Feld 2 · Zetter", [("Kreiselzetter Pöttinger HIT V 4240 Alpin", 2.45, 1.8, "modern"), ("Kreiselzetter Pöttinger HIT 4.47", 2.5, 1.9, "modern")]),
    feld(2, "Feld 3 · Schwader", [("Einkreiselschwader Pöttinger TOP 342", 1.95, 3.5, "modern"), ("Zweikreiselschwader Pöttinger TOP V 6520 C", 2.91, 3.65, "modern")]),
    feld(3, "Feld 4 · Ladewagen", [("Ladewagen Pöttinger Boss 2140 LP Alpin", 2.47, 6.13, "modern"), ("Ladewagen Pöttinger Boss 5290 DB", 2.53, 9.54, "modern")]),
    feld(4, "Feld 5 · Miststreuer", [("Miststreuer 10 t, Tandemachse", 2.46, 8.43, "modern"), ("Winterdienststreuer Amazone IceTiger 1.600 l", 2.0, 1.5, "modern")]),
    feld(5, "Feld 6 · Fass und Kipper", [("Fassanhänger 10.000 l", 2.55, 7.0, "modern"), ("Dreiseitenkipper Conow HW80, 16 t", 2.55, 7.1, "modern")]),
    feld(6, "Feld 7 · Vieh und Ballen", [("Viehanhänger Cynkomet T-677", 2.42, 5.74, "modern"), ("Ballentransportwagen, 22 Ballen", 2.44, 8.14, "modern")]),
    feld(7, "Feld 8 · Bodengeräte", [("Grünlandegge 4 m, eingeklappt", 1.75, 2.2, "modern"), ("Wiesenwalze 3 m", 3.2, 1.8, "modern")]),
    R("Gerätehalle", "Erdgeschoss", "Feld 9 · Kleingerät", round(8 * FELD, 2), 0, round(FELD, 2), 10.3,
      tore=[("S", 0.4, "außen", round(FELD - 0.8, 2))],
      einr=[("Striegel", round(8 * FELD + 0.3, 2), 0.3, 3.0, 1.8, "modern"),
            ("Regal mit Schaufeln und Ballengabeln für die Lader", round(8 * FELD + 0.3, 2), 2.5, 0.6, 5.5, "holz"),
            ("Zaunmaterial: Pfähle, Draht, Weidezaungeräte", round(8 * FELD + 3.6, 2), 0.3, 2.2, 3.0, "holz")]),

    # ---- Scheune 30 x 18 m, Feldstein gekalkt, Schiefer; Tenne als Durchfahrt von Nord nach Süd ----
    R("Scheune", "Erdgeschoss", "Werkstatt", 0, 11, 8, 6,
      fenster=[("W", 2.0, 1.2), ("S", 1.0, 1.2)], tore=[("S", 4.6, "außen", 2.8), ("N", 6.6, "Strohlager", 1.0)],
      einr=[("Werkbank mit Schraubstock", 0.05, 11.05, 0.8, 3.0, "holz"), ("Schweißgerät", 0.05, 14.6, 0.7, 0.9, "modern"),
            ("Regal mit Kisten, Lagern und Schrauben", 7.4, 13.4, 0.55, 2.5, "holz"), ("Ständerbohrmaschine", 2.5, 11.05, 0.7, 0.6, "alt"),
            ("Kompressor", 3.6, 11.05, 0.7, 0.6, "modern"), ("Werkzeugwand", 4.6, 11.05, 1.8, 0.3, "holz"),
            ("Café-Racer unter der Plane: Triumph Bonneville T120 von 1968, Peadars Motorrad", 1.5, 12.9, 2.15, 0.8, "alt"),
            ("Werkzeugwagen", 1.0, 15.4, 0.8, 0.5, "modern")]),  # Vollprofil Cilian (Entwurf)
    R("Scheune", "Erdgeschoss", "Futterkammer", 8, 11, 4, 6,
      tore=[("O", 2.5, "Tenne", 1.2)],
      einr=[("Mineralfutter und Lecksteine", 8.05, 11.05, 1.8, 0.8, "holz"), ("Getreide für die Schafe, Kisten", 8.05, 16.1, 2.5, 0.85, "holz"),
            ("Waage", 11.0, 11.05, 0.9, 0.9, "modern")]),
    R("Scheune", "Erdgeschoss", "Strohlager", 0, 0, 12, 11,
      fenster=[("W", 4.0, 1.2)], tore=[("O", 4.0, "Tenne", 4.0), ("S", 6.6, "Werkstatt", 1.0)],
      einr=[("Strohballen, Quader", 0.1, 0.1, 11.8, 3.8, "stroh"), ("Strohballen, Quader", 0.1, 8.0, 5.8, 2.9, "stroh")]),
    R("Scheune", "Erdgeschoss", "Tenne", 12, 0, 6, 17,
      tore=[("N", 0.75, "außen", 4.5), ("S", 0.75, "außen", 4.5), ("W", 4.0, "Strohlager", 4.0), ("W", 13.5, "Futterkammer", 1.2), ("O", 4.0, "Heulager", 4.0)],
      einr=[("Heuaufzug zum Heuboden", 12.1, 8.0, 1.2, 1.2, "modern")]),
    R("Scheune", "Erdgeschoss", "Heulager", 18, 0, 11, 17,
      fenster=[("O", 7.0, 1.2)], tore=[("W", 4.0, "Tenne", 4.0)],
      einr=[("Heu, Rundballen", 18.1, 0.1, 10.8, 3.8, "stroh"), ("Heu, Rundballen", 19.0, 9.0, 9.9, 7.9, "stroh")]),
    R("Scheune", "Heuboden", "Heuboden", 0, 0, 29, 17, neben=True,
      fenster=[("W", 7.5, 2.0), ("O", 7.5, 2.0)],
      einr=[("Heu, Kleinballen", 0.2, 0.2, 11.5, 16.6, "stroh"), ("Luke über der Tenne", 12.1, 8.0, 1.2, 1.2, "modern"),
            ("Stroh, Kleinballen", 18.5, 0.2, 10.3, 16.6, "stroh")]),

    # ---- Maschinenhalle 24 x 15 m, Holz auf Feldsteinsockel, drei Tore nach Süden zum Fahrweg ----
    R("Maschinenhalle", "Erdgeschoss", "Halle", 0, 0, 23.6, 14.6,
      fenster=[("N", 3.0, 2.0), ("N", 11.0, 2.0), ("N", 19.0, 2.0)],
      tore=[("S", 0.72, "außen", 5.0), ("S", 6.44, "außen", 5.0), ("S", 12.16, "außen", 5.0), ("S", 17.88, "außen", 5.0), ("O", 1.0, "außen", 1.0)],
      # vier Tore von 5 m, jedes Fahrzeug steht in der Gasse seines Tors; Maße aus den Datenblättern (Iveco überschlagen)
      einr=[("Fendt 826 Vario Gen5", 1.85, 0.8, 2.75, 5.66, "fahrzeug"),
            ("Fendt Favorit 515 C", 7.72, 1.0, 2.44, 4.48, "fahrzeug"), ("Fendt Farmer 5 S, Reserve", 7.95, 7.0, 1.98, 3.82, "fahrzeug"),
            ("MB-Trac 1100", 12.3, 1.0, 2.24, 4.48, "fahrzeug"), ("Fendt Farmer 308", 14.9, 1.0, 2.14, 4.04, "fahrzeug"),
            ("Iveco Daily 72C21 mit Koffer", 18.0, 0.6, 2.55, 8.3, "fahrzeug"), ("Radlader Kramer 5065e", 21.0, 0.6, 1.6, 5.11, "fahrzeug"),
            ("Hoflader Thaler 3448 T-5A", 21.0, 6.2, 1.66, 4.37, "fahrzeug"), ("Ladestation für den Kramer", 22.7, 0.05, 0.8, 0.5, "modern"),
            ("Schmierstelle und Ölfässer", 5.2, 0.3, 1.4, 0.8, "modern")]),

    # ---- Laufstall 40 x 20 m, Holz; Futtertisch längs, Südseite offen zur Winterweide ----
    R("Laufstall", "Erdgeschoss", "Abkalbebucht 1", 0, 0, 6, 6, fenster=[("N", 2.0, 2.0)], tore=[("S", 2.5, "Futtertisch", 1.2)],
      einr=[("Tiefstreu", 0.2, 0.2, 5.6, 4.6, "stroh"), ("Tränke, frostfrei", 0.2, 5.0, 0.6, 0.6, "nass")]),
    R("Laufstall", "Erdgeschoss", "Abkalbebucht 2", 6, 0, 6, 6, fenster=[("N", 2.0, 2.0)], tore=[("S", 2.5, "Futtertisch", 1.2)],
      einr=[("Tiefstreu", 6.2, 0.2, 5.6, 4.6, "stroh"), ("Tränke, frostfrei", 6.2, 5.0, 0.6, 0.6, "nass")]),
    R("Laufstall", "Erdgeschoss", "Krankenbucht", 12, 0, 6, 6, fenster=[("N", 2.0, 2.0)], tore=[("S", 2.5, "Futtertisch", 1.2)],
      einr=[("Tiefstreu", 12.2, 0.2, 5.6, 4.6, "stroh"), ("Tränke, frostfrei", 12.2, 5.0, 0.6, 0.6, "nass")]),
    R("Laufstall", "Erdgeschoss", "Einstreulager", 18, 0, 21.6, 6, neben=True, fenster=[("N", 8.0, 2.0)],
      tore=[("N", 2.0, "außen", 4.0), ("S", 9.0, "Futtertisch", 4.0)],
      einr=[("Stroh, Rundballen", 24.6, 0.2, 6.0, 4.6, "stroh"), ("Stroh, Rundballen", 31.4, 0.2, 8.0, 4.6, "stroh")]),
    R("Laufstall", "Erdgeschoss", "Futtertisch", 0, 6, 39.6, 4.5,
      tore=[("W", 0.0, "außen", 4.5), ("O", 0.0, "außen", 4.5), ("N", 2.5, "Abkalbebucht 1", 1.2), ("N", 8.5, "Abkalbebucht 2", 1.2),
            ("N", 14.5, "Krankenbucht", 1.2), ("N", 27.0, "Einstreulager", 4.0)],
      einr=[]),
    R("Laufstall", "Erdgeschoss", "Liegehalle", 0, 10.5, 39.6, 9.1,
      tore=[("S", 0.0, "Winterweide", 39.6)],
      einr=[("Fressgitter, 40 Plätze", 0.2, 10.55, 36.0, 0.4, "holz"), ("Tiefstreu", 0.2, 11.8, 29.0, 7.6, "stroh"),
            ("Kälberschlupf", 29.6, 11.8, 4.0, 4.0, "holz"), ("Fangstand mit Treibgang", 35.4, 11.2, 4.0, 6.0, "modern"),
            ("Tränke, frostfrei", 29.8, 17.0, 0.8, 0.8, "nass"), ("Tränke, frostfrei", 32.0, 17.0, 0.8, 0.8, "nass")]),

    # ---- Stall für Schafe und Ziegen 11 x 22 m mit überdachtem Auslauf 7 x 22 m, als Offenstall nach Osten offen ----
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Milchkammer", 0, 0, 3.5, 4,
      fenster=[("N", 1.2, 1.0)], tore=[("W", 1.5, "außen", 1.0), ("O", 1.5, "Melkstand", 0.9)],
      einr=[("Milchkühltank 500 l", 0.1, 0.1, 1.4, 1.0, "nass"), ("Spülbecken", 0.1, 3.3, 1.2, 0.6, "nass"), ("Kannen auf dem Rollwagen", 2.6, 0.1, 0.8, 1.2, "modern")]),
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Melkstand", 3.5, 0, 7.1, 4,
      fenster=[("N", 3.0, 1.2)], tore=[("W", 1.5, "Milchkammer", 0.9), ("S", 0.3, "Futtergang", 1.0), ("S", 5.8, "Schafbucht", 1.2)],
      einr=[("Melkstand, 2 x 6 Plätze, Melkgrube", 4.6, 0.3, 5.5, 2.4, "modern")]),
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Futtergang", 0, 4, 2.5, 17.6,
      tore=[("N", 0.3, "Melkstand", 1.0), ("S", 0.3, "außen", 2.0), ("W", 8.0, "außen", 1.2)],
      einr=[]),
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Schafbucht", 2.5, 4, 8.1, 9,
      tore=[("N", 3.3, "Melkstand", 1.2), ("S", 0.05, "Ablammbuchten", 1.0), ("O", 2.0, "Auslauf", 6.0)],
      einr=[("Fressgitter zum Futtergang", 2.55, 4.3, 0.3, 8.4, "holz"), ("Tiefstreu", 3.2, 4.3, 7.2, 8.5, "stroh")]),
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Ablammbuchten", 2.5, 13, 8.1, 3,
      tore=[("N", 0.05, "Schafbucht", 1.0)],
      einr=[(f"Ablammbucht {k + 1}", round(3.6 + k * 1.4, 2), 13.05, 1.35, 1.4, "stroh") for k in range(5)]
           + [(f"Ablammbucht {k + 6}", round(3.6 + k * 1.4, 2), 14.55, 1.35, 1.4, "stroh") for k in range(5)]),
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Ziegenbucht", 2.5, 16, 8.1, 5.6,
      tore=[("O", 1.0, "Auslauf", 3.5)],
      einr=[("Fressgitter zum Futtergang", 2.55, 16.3, 0.3, 5.0, "holz"), ("Liegepodest, Holz", 3.2, 19.4, 6.0, 1.0, "holz"), ("Kletterstein", 3.2, 16.4, 1.2, 1.2, "alt")]),
    R("Stall für Schafe und Ziegen", "Erdgeschoss", "Auslauf", 10.6, 0, 7.0, 21.6,
      tore=[("O", 2.0, "Weide", 4.0), ("O", 14.0, "Weide", 4.0)],
      einr=[("Raufe für Heu", 11.0, 4.5, 0.8, 5.0, "holz"), ("Raufe für Heu", 11.0, 14.0, 0.8, 5.0, "holz"),
            ("Scherplatz", 12.2, 0.3, 3.5, 3.0, "modern"), ("Tränke, frostfrei", 16.5, 9.5, 0.7, 0.7, "nass"),
            ("Tränke, frostfrei", 16.5, 20.0, 0.7, 0.7, "nass")]),

    # ---- Hofladen mit Käserei 15 x 11 m, Feldstein gekalkt; Reifekeller darunter ----
    R("Hofladen mit Käserei", "Erdgeschoss", "Laden", 0, 0, 6, 10,
      fenster=[("W", 1.0, 1.4), ("W", 6.5, 1.4), ("S", 1.5, 1.4)], tore=[("W", 4.0, "außen", 1.2), ("O", 5.0, "Käserei", 0.9)],
      einr=[("Theke mit Kasse", 3.6, 3.0, 0.8, 3.0, "alt"), ("Kühltheke für Käse, Butter und Fleisch", 4.6, 6.6, 1.0, 2.5, "modern"),
            ("Regal mit Wolle, Gestricktem und Eingemachtem", 0.05, 0.05, 3.0, 0.5, "alt"), ("Tisch mit Körben", 1.2, 7.4, 1.6, 0.9, "alt"),
            ("Milchkannen mit Blumen", 0.05, 8.9, 0.6, 0.6, "alt")]),
    R("Hofladen mit Käserei", "Erdgeschoss", "Hygieneschleuse", 6, 0, 2.5, 3.5,
      tore=[("N", 0.8, "außen", 0.9), ("S", 0.8, "Käserei", 0.9)],
      einr=[("Waschbecken, berührungslos", 6.05, 2.8, 0.6, 0.6, "nass"), ("Spind für Arbeitskleidung", 7.9, 0.05, 0.55, 1.6, "modern")]),
    R("Hofladen mit Käserei", "Erdgeschoss", "Kühlraum", 8.5, 0, 3, 3.5,
      tore=[("S", 1.0, "Käserei", 0.9)],
      einr=[("Regal, Edelstahl", 8.55, 0.05, 2.9, 0.6, "modern"), ("Regal, Edelstahl", 10.85, 0.7, 0.6, 1.8, "modern")]),
    R("Hofladen mit Käserei", "Erdgeschoss", "Milchannahme", 11.5, 0, 2.5, 3.5,
      fenster=[("N", 0.8, 0.9)], tore=[("O", 1.3, "außen", 1.2), ("S", 0.8, "Käserei", 0.9)],
      einr=[("Spülbecken für die Kannen", 11.55, 0.05, 1.5, 0.6, "nass")]),
    R("Hofladen mit Käserei", "Erdgeschoss", "Käserei", 6, 3.5, 8, 6.5,
      fenster=[("S", 1.0, 1.2), ("S", 5.0, 1.2), ("O", 2.0, 1.2)],
      tore=[("N", 0.8, "Hygieneschleuse", 0.9), ("N", 3.5, "Kühlraum", 0.9), ("N", 6.3, "Milchannahme", 0.9), ("W", 1.5, "Laden", 0.9)],
      einr=[("Käsekessel 300 l", 9.8, 5.2, 1.4, 1.4, "modern"), ("Käsetisch mit Formen", 7.2, 5.6, 2.4, 1.0, "modern"),
            ("Käsepresse", 12.6, 5.2, 1.2, 1.0, "modern"), ("Butterfass und Kneter", 12.6, 7.3, 1.2, 1.0, "alt"),
            ("Pasteur", 9.8, 7.4, 1.4, 1.0, "modern"), ("Treppe in den Reifekeller", 6.05, 8.0, 1.2, 1.95, "alt")]),
    R("Hofladen mit Käserei", "Keller", "Reifekeller", 6, 0, 8, 10,
      tore=[("W", 8.0, "Kellerlager", 0.9)],
      einr=[("Treppe von der Käserei", 6.05, 8.0, 1.2, 1.95, "alt"), ("Reifebretter aus Fichte", 6.3, 0.2, 7.4, 0.6, "holz"),
            ("Reifebretter aus Fichte", 6.3, 3.0, 7.4, 0.6, "holz"), ("Reifebretter aus Fichte", 6.3, 5.6, 7.4, 0.6, "holz"),
            ("Käsewendewagen", 12.4, 7.6, 1.2, 0.8, "modern")]),
    R("Hofladen mit Käserei", "Keller", "Kellerlager", 0, 0, 6, 10, neben=True,
      tore=[("O", 8.0, "Reifekeller", 0.9)],
      einr=[("Regale mit Vorrat für den Laden", 0.05, 0.05, 0.6, 7.0, "holz"), ("Butter- und Kistenlager", 3.0, 0.05, 2.9, 0.6, "holz")]),

    # ---- Häuschen des Blockheizkraftwerks 8 x 5 m ----
    R("Blockheizkraftwerk", "Erdgeschoss", "Technikraum", 0, 0, 7.4, 4.4,
      fenster=[("N", 1.0, 1.0)], tore=[("W", 1.6, "außen", 1.2)],
      einr=[("Blockheizkraftwerk: Gasmotor mit Generator", 1.6, 0.1, 3.0, 1.2, "modern"), ("Wärmespeicher 5.000 l", 5.6, 0.1, 1.7, 1.7, "modern"),
            ("Schaltschrank", 1.6, 3.7, 2.0, 0.6, "modern"), ("Gaskühlung und Gasfilter", 5.6, 2.6, 1.7, 1.6, "modern")]),
]

# ---------------------------------------------------------------------------------------------
def flaeche(r): return r["b"] * r["h"]
def finde(name):
    t = [r for r in RAEUME if f'{r["geb"]}/{r["name"]}' == name or r["name"] == name]
    if not t: sys.exit(f"Kein Raum „{name}“. --liste zeigt alle.")
    if len(t) > 1: sys.exit("Mehrdeutig, bitte mit Gebäude: " + ", ".join(f'„{r["geb"]}/{r["name"]}“' for r in t))
    return t[0]

def tor_frei(r, wand, von, breite):
    """Freihaltefläche innen vor dem Tor: Torbreite x 1 m."""
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    return {"N": (x + von, y, breite, 1.0), "S": (x + von, y + h - 1.0, breite, 1.0),
            "W": (x, y + von, 1.0, breite), "O": (x + b - 1.0, y + von, 1.0, breite)}[wand]

def schneidet(a, b, tol=0.02):
    return a[0] < b[0] + b[2] - tol and b[0] < a[0] + a[2] - tol and a[1] < b[1] + b[3] - tol and b[1] < a[1] + a[3] - tol

AUSGENOMMEN = ("Treppe", "Fressgitter", "Luke", "Heuaufzug", "Tiefstreu")
def pruefe(r):
    """Einrichtung liegt im Raum, überschneidet sich nicht und lässt Tore und Türen frei (bei offenen Seiten
    und Toren über 3 m nur die Durchfahrt in Torbreite); Fenster und Tore liegen in der Wand."""
    meld = []
    m = [(n, (x, y, b, h)) for n, x, y, b, h, _ in r["einr"]]
    for n, q in m:
        if q[0] < r["x"] - 0.01 or q[1] < r["y"] - 0.01 or q[0] + q[2] > r["x"] + r["b"] + 0.01 or q[1] + q[3] > r["y"] + r["h"] + 0.01:
            meld.append(f"ragt aus dem Raum: {n}")
    for i in range(len(m)):
        for j in range(i + 1, len(m)):
            if schneidet(m[i][1], m[j][1]): meld.append(f"überschneidet sich: {m[i][0]} / {m[j][0]}")
    for wand, von, ziel, breite in r["tore"]:
        lang = r["b"] if wand in "NS" else r["h"]
        if von < -0.01 or von + breite > lang + 0.01: meld.append(f"Tor nach {ziel} liegt nicht in der Wand")
        if breite >= 6 or (r["geb"] == "Gerätehalle"):   # offene Seiten und Felder: Fahrzeuge stehen bis an die Kante
            continue
        t = tor_frei(r, wand, von, breite)
        for n, q in m:
            if schneidet(q, t) and not n.startswith(AUSGENOMMEN): meld.append(f"steht vor dem Tor nach {ziel}: {n}")
    for wand, von, l in r["fenster"]:
        lang = r["b"] if wand in "NS" else r["h"]
        if von < 0 or von + l > lang + 0.01: meld.append(f"Fenster nach {wand} ab {von} m liegt nicht in der Wand")
    return meld

# ---------------------------------------------------------------------------------------------
def svg_text(x, y, s, gr=0.42, farbe=None, fett=False, kursiv=False, anker="middle"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Georgia, serif" font-size="{gr:.3f}" fill="{farbe or P["schrift"]}" text-anchor="{anker}"'
            f'{" font-weight=\"bold\"" if fett else ""}{" font-style=\"italic\"" if kursiv else ""}>{s}</text>')

def raum_svg(r, eingerichtet, beschriften=True):
    o = []; W = GEBAEUDE[r["geb"]]["wand"]
    farbe = P["neben"] if r["neben"] else P["raum"]
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    o.append(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{farbe}" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- {r["name"]}, {flaeche(r):.1f} m² -->')
    for wand, von, l in r["fenster"]:
        q = {"N": (x + von, y - W, l, W), "S": (x + von, y + h, l, W), "W": (x - W, y + von, W, l), "O": (x + b, y + von, W, l)}[wand]
        o.append(f'<rect x="{q[0]:.2f}" y="{q[1]:.2f}" width="{q[2]:.2f}" height="{q[3]:.2f}" fill="{P["glas"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Fenster {l} m nach {wand} -->')
    for wand, von, ziel, br in r["tore"]:
        if ziel in ("außen", "Weide", "Winterweide"):
            q = {"N": (x + von, y - W, br, W), "S": (x + von, y + h, br, W), "W": (x - W, y + von, W, br), "O": (x + b, y + von, W, br)}[wand]
            o.append(f'<rect x="{q[0]:.2f}" y="{q[1]:.2f}" width="{q[2]:.2f}" height="{q[3]:.2f}" fill="{P["weg"]}" stroke="{P["rot"]}" stroke-width="0.06"/><!-- {"Tor" if br > 1.5 else "Tür"} {br} m nach {ziel} -->')
        else:
            q = {"N": (x + von, y - 0.12, br, 0.24), "S": (x + von, y + h - 0.12, br, 0.24), "W": (x - 0.12, y + von, 0.24, br), "O": (x + b - 0.12, y + von, 0.24, br)}[wand]
            o.append(f'<rect x="{q[0]:.2f}" y="{q[1]:.2f}" width="{q[2]:.2f}" height="{q[3]:.2f}" fill="{P["raum"]}"/><!-- Durchgang {br} m nach {ziel} -->')
    if eingerichtet:
        for n, mx, my, mb, mh, art in r["einr"]:
            o.append(f'<rect x="{mx}" y="{my}" width="{mb}" height="{mh}" fill="{P.get(art, P["holz"])}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.03"/><!-- {n} -->')
    if beschriften:
        gr = min(0.6, 0.9 * b / (0.5 * len(r["name"])))
        o.append(svg_text(x + b / 2, y + h / 2 - 0.1, r["name"], gr, fett=eingerichtet))
        o.append(svg_text(x + b / 2, y + h / 2 + 0.6, f"{flaeche(r):.1f} m²".replace(".", ","), min(0.45, gr), P["schrift2"]))
    return o

def blatt(eingerichtet):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -4 106 70" width="3180" height="2100">',
         f'<rect x="-3" y="-4" width="106" height="70" fill="{P["papier"]}"/>']
    for geb, d in GEBAEUDE.items():
        for gs, (ox, oy) in d["geschosse"].items():
            W = d["wand"]
            o.append(f'<g transform="translate({ox},{oy})"><!-- {geb} · {gs} -->')
            o.append(f'<rect x="{-W}" y="{-W}" width="{d["ib"] + 2 * W}" height="{d["ih"] + 2 * W}" fill="{P[d["stoff"]]}"/><!-- Außenwand {W} m -->')
            for r in RAEUME:
                if r["geb"] == geb and r["geschoss"] == gs: o += raum_svg(r, eingerichtet)
            if d.get("offen"):
                s = d["offen"]
                q = {"S": (0, d["ih"], d["ib"], W), "O": (d["ib"], 0, W, d["ih"])}[s]
                o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["offen"]}"/><!-- offene Seite -->')
            titel = geb if len(d["geschosse"]) == 1 else f"{geb} · {gs}"
            o.append(svg_text(d["ib"] / 2, -1.1, titel, 0.75, fett=True))
            o.append('</g>')
    leg = [(P["stein"], "Feldstein 0,5 m / Mauerwerk"), (P["holzwand"], "Holzwand auf Feldsteinsockel"), (P["offen"], "offene Seite"),
           (P["glas"], "Fenster"), (P["weg"], "Tor oder Tür nach außen"), (P["neben"], "Nebenfläche")]
    if eingerichtet:
        leg += [(P["fahrzeug"], "Fahrzeug"), (P["modern"], "Gerät, Technik"), (P["stroh"], "Heu, Stroh, Einstreu"),
                (P["holz"], "Holz: Regal, Gitter, Raufe"), (P["alt"], "altes Stück"), (P["nass"], "Wasser, Milch")]
    o.append(svg_text(86, 50.5, "Legende", 0.6, fett=True))
    for k, (f, s) in enumerate(leg):
        o.append(f'<rect x="80" y="{51.3 + k * 0.95}" width="0.9" height="0.65" fill="{f}" stroke="{P["kontur"]}" stroke-width="0.04"/>')
        o.append(svg_text(81.3, 51.85 + k * 0.95, s, 0.5, anker="start"))
    o.append(f'<rect x="63" y="62" width="10" height="0.3" fill="{P["kontur"]}"/><!-- Maßstab 10 m -->')
    o.append(svg_text(68, 61.6, "10 m", 0.55))
    o.append(f'<path d="M100 -3 l-0.8 2 l1.6 0 z" fill="{P["kontur"]}"/>'); o.append(svg_text(100, 0.2, "N", 0.6))
    o.append(svg_text(30, 64.5, f'MacPherson-Hof · Wirtschaftsgebäude ({"eingerichtet" if eingerichtet else "leer"})', 1.1, fett=True))
    o.append('</svg>')
    return "\n".join(o)

def einzelraum(r):
    m = 1.5; W = GEBAEUDE[r["geb"]]["wand"]
    x0, y0, bb, hh = r["x"] - m, r["y"] - m - 0.8, r["b"] + 2 * m, r["h"] + 2 * m + 0.8
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {bb} {hh}" width="{bb * 60:.0f}" height="{hh * 60:.0f}">',
         f'<rect x="{x0}" y="{y0}" width="{bb}" height="{hh}" fill="{P["papier"]}"/>',
         f'<rect x="{r["x"] - W}" y="{r["y"] - W}" width="{r["b"] + 2 * W}" height="{r["h"] + 2 * W}" fill="{P[GEBAEUDE[r["geb"]]["stoff"]]}"/>']
    o += raum_svg(r, True, beschriften=False)
    for n, x, y, b, h, _ in r["einr"]:
        kurz = n.split(",")[0]
        o.append(svg_text(x + b / 2, y + h / 2 + 0.1, kurz, min(0.35, 0.95 * max(b, 1.0) / (0.5 * max(1, len(kurz))))))
    o.append(svg_text(r["x"] + r["b"] / 2, y0 + 0.6, f'{r["geb"]} · {r["geschoss"]} · {r["name"]} · {flaeche(r):.1f} m²'.replace(".", ","), 0.42, fett=True))
    o.append('</svg>')
    return "\n".join(o)

# ---------------------------------------------------------------------------------------------
if __name__ == "__main__":
    a = sys.argv[1:]
    if "--liste" in a:
        for r in RAEUME:
            print(f'{r["geb"]:<28} {r["geschoss"]:<12} {r["name"]:<26} {flaeche(r):7.1f} m²{"  (Nebenfläche)" if r["neben"] else ""}')
    elif "--pruefen" in a:
        n = 0
        for r in RAEUME:
            for z in pruefe(r):
                print(f'{r["geb"]}/{r["name"]}: {z}'); n += 1
        print(f"{n} Befunde")
    elif "--raum" in a:
        r = finde(a[a.index("--raum") + 1])
        print(f'{r["geb"]} · {r["geschoss"]} · {r["name"]}: {flaeche(r):.1f} m², {r["b"]} x {r["h"]} m')
        for w, v, l in r["fenster"]: print(f"  Fenster nach {w}, {l} m, ab {v} m")
        for w, v, z, br in r["tore"]: print(f"  {'Tor' if br > 1.5 else 'Tür'} {br} m in der Wand {w} ab {v} m nach {z}")
        for n, x, y, b, h, art in r["einr"]: print(f"  {n}: {b} x {h} m bei {x}/{y} ({art})")
        for z in pruefe(r): print("  Prüfung:", z)
        ziel = os.path.join(HIER, f'Raum_{r["geb"]}_{r["name"]}.svg'.replace(" ", "_").replace("·", "").replace("__", "_"))
        open(ziel, "w", encoding="utf-8").write(einzelraum(r)); print(ziel)
    else:
        for eingerichtet, datei in ((False, "MacPherson_Hof_Wirtschaftsgebaeude.svg"), (True, "MacPherson_Hof_Wirtschaftsgebaeude_eingerichtet.svg")):
            open(os.path.join(HIER, datei), "w", encoding="utf-8").write(blatt(eingerichtet)); print(os.path.join(HIER, datei))
