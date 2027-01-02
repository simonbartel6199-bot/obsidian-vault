"""Kandidaten für den Gebäudeführer der Karte Bergsee.

Neue Kandidaten unten in LISTE eintragen (nächste freie Kennung, nie eine alte neu vergeben), dann `python3 kandidaten.py`.
Das schreibt die Notiz und die Auswahlseite neu. Simons Auswahl steht in wahl.json ({"Kennung": true oder false}), sie
kommt aus dem Datenspeicher der Seite (Sammlung „wahl“) und gewinnt immer gegen die Vorauswahl hier.
"""
import json, pathlib

ORTE = ["Altstadt", "Hafenviertel", "Kurviertel", "Bahnhofsviertel", "Theaterviertel", "Barockviertel", "Südviertel", "Klosterviertel", "Mühlenviertel", "Ostviertel", "Westviertel", "Rand der Stadt", "Inseldorf", "Großes Dorf am Westufer", "Kleines Dorf am Ostufer", "Umland"]
DOERFER = ORTE[12:15]
# Kennung, Ort, Name, Platz auf dem Stadtplan, vorgeschlagene Stufe, Stichwort; neu="JJJJ-MM-TT" bei Nachträgen
LISTE = [
 (101, "Altstadt", "Kathedrale mit Domplatz", "", "G", "gotisch, möglicher Grundriss 138 × 78 m"),
 (102, "Altstadt", "Domgarten mit Gartenhaus", "94", "C", "hinter dem Chor, Wegekreuz mit Brunnen"),
 (103, "Altstadt", "Rathaus", "8", "A", "mit Turm am Marktplatz"),
 (104, "Altstadt", "Marktplatz", "9", "B", "zwischen Dom und Rathaus"),
 (105, "Altstadt", "Kreisverwaltung", "92", "B", "Renaissancegiebel, Treppenturm, Innenhof"),
 (106, "Altstadt", "Landgericht", "93", "B", "drei hohe Geschosse, zwei Höfe, Treppenhalle"),
 (107, "Altstadt", "Stadtkirche", "36", "B", "die Pfarrkirche der Altstadt neben dem Dom"),
 (108, "Altstadt", "Altes Südtor", "84", "B", "letzter Torbau der Stadtmauer, steht frei"),
 (109, "Altstadt", "Rest der Stadtmauer mit Turm", "85", "C", "92 m im Grünstreifen des Wallrings"),
 (110, "Altstadt", "Fachwerkgassen", "", "E", "rund 3.300 Häuser, geschnitzte Balken"),
 (111, "Altstadt", "Gotische Steinhäuser an Dom und Marktplatz", "", "E", "rund 190 Häuser mit Spitzbogenfenstern"),
 (112, "Altstadt", "Renaissancehäuser der Einkaufsstraße", "", "E", "rund 220 Häuser mit Stufengiebeln"),
 (113, "Altstadt", "Häuser wie in Edinburgh am Klosterboulevard", "", "E", "71 hohe, schmale Steinhäuser mit Durchgängen"),
 (114, "Altstadt", "Brücken über den Fluss", "", "C", "die Brücken der Altstadt als ein Eintrag"),
 (201, "Hafenviertel", "Fußballstadion am Wasser", "1", "G", "31.073 Plätze, Glasfront direkt am See"),
 (202, "Hafenviertel", "Fährhaus mit Fähranleger", "", "B", "zwei Stege, Kai und Platz am See"),
 (203, "Hafenviertel", "Häuser der Belle Époque", "", "E", "rund 710 Häuser mit Mansarddächern und Balkonen"),
 (204, "Hafenviertel", "Häuserzeile am Uferboulevard", "", "E", "Cafés, Läden und kleine Pensionen, läuft durch mehrere Viertel"),
 (301, "Kurviertel", "Kurhaus mit Trinkhalle und Musikpavillon", "3", "A", "direkt am See"),
 (302, "Kurviertel", "Kurpark am See und am Hang", "3, 70", "B", "mit Teich, Kneippbecken und Aussichtspavillon"),
 (303, "Kurviertel", "Römisches Bad", "65", "A", "nach dem Vorbild Bath, mit Trinkhalle aus dem 18. Jahrhundert"),
 (304, "Kurviertel", "Wellnessbad mit Freibad", "69", "B", "Thermen und Saunagarten neben dem römischen Bad"),
 (305, "Kurviertel", "Villen im antiken Historismus", "", "E", "rund 320 Häuser mit Säulen und Innenhöfen"),
 (2312, "Kurviertel", "Campingplatz", "73", "G", "rund 150 Stellplätze; Wege und Gebäude sollen begehbar sein"),
 (401, "Bahnhofsviertel", "Bahnhof", "", "A", "Halle 190 × 66 m, Empfangsgebäude 150 m lang"),
 (402, "Bahnhofsviertel", "Arena zwischen den Häusern", "2", "G", "rund 11.000 Plätze, Glasfront zur Straße"),
 (403, "Bahnhofsviertel", "Kurhotel", "90", "A", "Belle Époque, drei Flügel, rund 250 Zimmer"),
 (404, "Bahnhofsviertel", "Kino", "7", "A", "Lichtspielhaus der Belle Époque an der Seeallee"),
 (405, "Bahnhofsviertel", "Shoppingmall", "10", "B", "Grenzfall: Handel, aber als Galerie mit Glasdach hinter historischer Fassade"),
 (406, "Bahnhofsviertel", "Gründerzeithäuser", "", "E", "rund 1.610 Häuser, viele mit Erker und Läden"),
 (501, "Theaterviertel", "Oper mit Opernplatz", "5", "A", "an der Südallee"),
 (502, "Theaterviertel", "Großes Museum", "6", "A", "vier Flügel um zwei Höfe"),
 (503, "Theaterviertel", "Römisches Amphitheater", "66", "A", "133 × 101 m, 21 m hoch"),
 (504, "Theaterviertel", "Schauspielhaus", "57", "B", "für Theater, Konzerte und die Musikschule"),
 (505, "Theaterviertel", "Stadtbibliothek und Volkshochschule", "56", "A", "ein gemeinsames Haus"),
 (506, "Theaterviertel", "Polizei", "54", "C", "am Südrand des Viertels"),
 (507, "Theaterviertel", "Häuser im Beaux-Arts-Stil", "", "E", "rund 840 Häuser aus hellem Stein, manche mit Kuppel"),
 (601, "Barockviertel", "Stadtpark", "4", "B", "21,5 ha, rechteckig, mit Alleen und Teich"),
 (602, "Barockviertel", "Orangerie und Palmenhaus", "4", "A", "die beiden großen Bauten im Stadtpark"),
 (603, "Barockviertel", "Amtsgericht und Hauptpost", "55", "B", "gemeinsames Grundstück von 110 × 65 m"),
 (604, "Barockviertel", "Hofkirche", "42", "B", "die Kirche zum Barockviertel"),
 (605, "Barockviertel", "Gymnasium am Barockviertel", "23", "C", "800 Kinder und Jugendliche"),
 (606, "Barockviertel", "Barocke Bürgerhäuser", "", "E", "rund 1.500 Häuser mit Mansarddach"),
 (607, "Barockviertel", "Barockpalais", "", "E", "60 Palais mit Dreiecksgiebel"),
 (701, "Südviertel", "Art-déco-Hotel", "91", "A", "füllt einen ganzen Block, Lichthof, rund 220 Zimmer"),
 (702, "Südviertel", "Jugendstilbad", "71", "A", "zwei Schwimmhallen unter Tonnengewölben, Uhrturm"),
 (703, "Südviertel", "Markthalle", "58", "B", "aus Eisen und Glas"),
 (704, "Südviertel", "Südkirche", "44", "C", "die Kirche im Art-déco-Viertel"),
 (705, "Südviertel", "Art-déco-Häuser", "", "E", "rund 600 Häuser um Höfe"),
 (706, "Südviertel", "Eckhäuser mit Stufenturm", "", "E", "33 Häuser mit goldener Spitze"),
 (801, "Klosterviertel", "Kloster mit romanischer Klosterkirche", "", "G", "Kirche 118 × 52 m, Kreuzgang, Wirtschaftshof"),
 (802, "Klosterviertel", "Klostergarten und Klosterpark", "", "B", "43,6 ha mit Kloster und Garten"),
 (803, "Klosterviertel", "Römische Tempelruine", "67", "B", "neun Meter hohe Säulen am Ende des Parks"),
 (804, "Klosterviertel", "Romanische Steinhäuser", "", "E", "rund 420 Häuser dicht am Kloster"),
 (805, "Klosterviertel", "Häuser im Rundbogenstil", "", "E", "rund 440 freistehende Häuser mit Gärten"),
 (2304, "Klosterviertel", "Pflegeheim am Klosterpark", "77", "B", "romanischer Bau, rund 100 Plätze"),
 (901, "Mühlenviertel", "Feuerwache", "53", "G", "im Beaux-Arts-Stil, eigener Entwurf"),
 (902, "Mühlenviertel", "Flussfreibad", "72", "B", "Becken 150 × 45 m, Zehnmeterturm, langes Kabinenhaus"),
 (903, "Mühlenviertel", "Schulzentrum", "13", "B", "alle Schulformen, mit Mensa und Dreifachhalle"),
 (904, "Mühlenviertel", "Alte Mühlen am Bach", "", "B", "im Baustil festgelegt, noch nicht eingezeichnet"),
 (905, "Mühlenviertel", "Jugendstil-Landhäuser", "", "E", "rund 630 Häuser mit großen Gärten"),
 (906, "Mühlenviertel", "Wohnhöfe", "", "E", "zehn Höfe nur zum Wohnen, fünf davon im Ostviertel"),
 (2213, "Mühlenviertel", "Brauerei", "95", "B", "roter Backstein, Sudhaus mit Eckturm, mehrere Höfe"),
 (2310, "Mühlenviertel", "Stadtwerke und E-Werk", "63", "B", "historisches Kraftwerk am Flussufer"),
 (1001, "Ostviertel", "Krankenhaus", "52", "A", "rund 300 Betten, vier Geschosse, mit Garten"),
 (1002, "Ostviertel", "Römischer Aquädukt", "88", "B", "170 m Bögen, 15 m hoch"),
 (1003, "Ostviertel", "Schwimmbad", "30", "C", "Hallenbad mit Freibad"),
 (1004, "Ostviertel", "Neugotische Villen und Reihenhäuser", "", "E", "rund 1.020 Häuser aus rotem Backstein, am See"),
 (1005, "Ostviertel", "Gartenstadt", "", "E", "rund 620 Landhäuser um 1910 mit großen Dächern"),
 (1101, "Westviertel", "Feuerwache West", "68", "C", "kleine zweite Wache mit drei Toren"),
 (2201, "Westviertel", "SB-Warenhaus", "11", "G", "240 × 136 m mit rund 2.000 Stellplätzen"),
 (2210, "Westviertel", "Industriegebiet mit Güterbahnhof", "34", "C", "am Gleis, mit Bahnwerkstatt"),
 (1201, "Rand der Stadt", "Burgruine", "86", "B", "Westhang, 95 m über dem See, Bergfried 22 m"),
 (1202, "Rand der Stadt", "Ruine der Siechenkapelle", "87", "C", "Südrand, einst weit vor den Toren"),
 (1203, "Rand der Stadt", "Bahnviadukt über das Bachtal", "", "B", "Südrand, rund 675 m lang"),
 (1204, "Rand der Stadt", "Hauptfriedhof mit Kapelle", "25", "B", "Ostrand, alte Alleen"),
 (1205, "Rand der Stadt", "Römischer Gutshof", "89", "C", "Ostrand, Grundmauern einer Villa rustica"),
 (1301, "Inseldorf", "Dorfkirche mit Kirchhof", "", "C", "16 m über dem See", "2027-01-02"),
 (1302, "Inseldorf", "Weinbergkapelle", "", "C", "82 m über dem See in den Reben", "2027-01-02"),
 (1303, "Inseldorf", "Rathaus der Insel", "", "C", "mit Auskunft und Bücherei", "2027-01-02"),
 (1304, "Inseldorf", "Grandhotel", "", "A", "am Westufer, Belle Époque", "2027-01-02"),
 (1305, "Inseldorf", "Kursaal", "", "B", "an der Promenade im Seebad", "2027-01-02"),
 (1306, "Inseldorf", "Badehaus auf Pfählen", "", "B", "steht im See, mit Steg zum Strand", "2027-01-02"),
 (1307, "Inseldorf", "Kelter mit Ausschank", "", "C", "das Haus der Winzer, 29 m über dem See", "2027-01-02"),
 (1308, "Inseldorf", "Fährhaus am Hafenplatz", "", "C", "vor den beiden Fährstegen", "2027-01-02"),
 (1309, "Inseldorf", "Fischerei mit Netzhaus und Räucherei", "", "C", "am Bootshafen", "2027-01-02"),
 (1310, "Inseldorf", "Bunte Häuser am Hafen und im Ostdorf", "", "E", "rund 510 Putzhäuser mit flachen Ziegeldächern", "2027-01-02"),
 (1311, "Inseldorf", "Villen und Pensionen im Seebad", "", "E", "rund 220 Häuser der Belle Époque, auch auf der Höhe", "2027-01-02"),
 (2405, "Inseldorf", "Feuerwehr der Insel", "", "G", "eigene Freiwillige Feuerwehr, 25 m über dem See"),
 (1312, "Inseldorf", "Bauhof der Insel", "", "C", "auf demselben Grundstück wie die Feuerwehr"),
 (2408, "Inseldorf", "Wasserwerk der Insel", "", "C", "41 m über dem See"),
 (2409, "Inseldorf", "Pumpwerk der Insel", "", "C", "2 m über dem See"),
]
# Nicht vorgeschlagen: Kennung, Grund, Name, Platz, Ort
RAUS = [
 (2001, "Kirchen und Kapellen", "Hafenkirche", "37", "Hafenviertel"), (2002, "Kirchen und Kapellen", "Kurkapelle", "38", "Kurviertel"),
 (2003, "Kirchen und Kapellen", "Kirche am Bahnhof", "39", "Bahnhofsviertel"), (2004, "Kirchen und Kapellen", "Nordkirche", "40", "Bahnhofsviertel"),
 (2005, "Kirchen und Kapellen", "Theaterkirche", "41", "Theaterviertel"), (2006, "Kirchen und Kapellen", "Pfarrkirche am Park", "43", "Barockviertel"),
 (2007, "Kirchen und Kapellen", "Mühlenkirche", "45", "Mühlenviertel"), (2008, "Kirchen und Kapellen", "Ostkirche", "46", "Ostviertel"),
 (2009, "Kirchen und Kapellen", "Kirche an der Ostallee", "47", "Ostviertel"), (2010, "Kirchen und Kapellen", "Hangkapelle", "49", "Rand der Stadt"),
 (2011, "Kirchen und Kapellen", "Feldkapelle", "50", "Rand der Stadt"), (2012, "Kirchen und Kapellen", "Seekapelle", "51", "Rand der Stadt"),
 (2101, "Schulen", "Grundschule Altstadt West", "14", "Altstadt"), (2102, "Schulen", "Grundschule Altstadt Ost", "15", "Altstadt"),
 (2103, "Schulen", "Grundschule Bahnhofsviertel", "16", "Bahnhofsviertel"), (2104, "Schulen", "Grundschule Hafenviertel", "17", "Hafenviertel"),
 (2105, "Schulen", "Grundschule Barockviertel", "18", "Barockviertel"), (2106, "Schulen", "Grundschule Südviertel", "19", "Südviertel"),
 (2107, "Schulen", "Grundschule Theaterviertel", "20", "Theaterviertel"), (2108, "Schulen", "Grundschule Ostviertel", "21", "Ostviertel"),
 (2109, "Schulen", "Gesamtschule Ost", "24", "Ostviertel"),
 (2202, "Gewerbe", "Supermarkt Ost", "12", "Ostviertel"),
 (2203, "Gewerbe", "Baumarkt mit Gartencenter", "26", "Westviertel"), (2204, "Gewerbe", "Cash & Carry", "27", "Westviertel"),
 (2205, "Gewerbe", "Möbelhaus", "28", "Westviertel"), (2206, "Gewerbe", "Fachmärkte", "29", "Westviertel"),
 (2207, "Gewerbe", "Kletterpark", "31", "Ostviertel"), (2208, "Gewerbe", "Bowlinghalle", "32", "Ostviertel"),
 (2209, "Gewerbe", "Autohäuser", "33", "Westviertel"),
 (2211, "Gewerbe", "Läden und Gewerbe Ost", "35", "Ostviertel"), (2212, "Gewerbe", "Tankstellen", "81, 82, 83", "Rand der Stadt"),
 (2214, "Gewerbe", "Die 20 großen Höfe", "", "Umland"),
 (2301, "Reine Nutzbauten", "Pflegeheim am Kurpark", "74", "Kurviertel"), (2302, "Reine Nutzbauten", "Pflegeheim am Stadtpark", "75", "Barockviertel"),
 (2303, "Reine Nutzbauten", "Pflegeheim im Südviertel", "76", "Südviertel"),
 (2305, "Reine Nutzbauten", "Pflegeheim an der Ostallee", "78", "Ostviertel"), (2306, "Reine Nutzbauten", "Busbahnhof", "59", "Westviertel"),
 (2307, "Reine Nutzbauten", "Straßenbahnhof", "60", "Westviertel"), (2308, "Reine Nutzbauten", "Sportplätze", "61", "Mühlenviertel"),
 (2309, "Reine Nutzbauten", "Bauhof und Wertstoffhöfe", "62, 79, 80", "Westviertel"),
 (2311, "Reine Nutzbauten", "Klärwerk", "64", "Rand der Stadt"),
 (2401, "Schulen", "Grundschule und Kita der Insel", "", "Inseldorf"),
 (2402, "Gewerbe", "Dorfladen und Post der Insel", "", "Inseldorf"),
 (2403, "Gewerbe", "Die vier Höfe der Insel", "", "Inseldorf"),
 (2404, "Reine Nutzbauten", "Arzt und Apotheke der Insel", "", "Inseldorf"),
 (2406, "Reine Nutzbauten", "Mehrzweckhalle und Sportplatz der Insel", "", "Inseldorf"),
 (2407, "Reine Nutzbauten", "Friedhof der Insel", "", "Inseldorf"),
]
STUFEN = dict(A="volle Beschreibung", B="knappere Beschreibung", C="Stichpunkte", E="Ensemble, also viele ähnliche Häuser als ein Eintrag", G="bekommt ein eigenes Buch")
SEITE = "https://claude.ai/artifact/64EjYiGSP3qLrucM5VPkPg"

if __name__ == "__main__":
    hier = pathlib.Path(__file__).parent; wahl = json.loads((hier / "wahl.json").read_text())
    daten = [dict(id=str(z[0]), ort=z[1], name=z[2], platz=z[3], stufe=z[4], text=z[5], neu=z[6] if len(z) > 6 else "", vor=True) for z in LISTE]
    daten += [dict(id=str(z[0]), grund=z[1], name=z[2], platz=z[3], ort=z[4], vor=False) for z in RAUS]
    assert len({d["id"] for d in daten}) == len(daten) and set(wahl) <= {d["id"] for d in daten} and {d["ort"] for d in daten} <= set(ORTE)
    plaetze = [int(p) for d in daten for p in d["platz"].split(", ") if p]; fehlt = set(range(1, 96)) - {22, 48} - set(plaetze); assert not fehlt, fehlt
    drin = lambda d: wahl.get(d["id"], d["vor"])
    html = (hier / "auswahl_vorlage.html").read_text().replace("/*DATEN*/", json.dumps(dict(orte=ORTE, doerfer=DOERFER, stufen=STUFEN, liste=daten), ensure_ascii=False).replace("<", "\\u003c"))
    (hier / "auswahl.html").write_text(html)

    def tabelle(ds): return "\n".join(["| Kennung | Kandidat | Platz | Stufe | Stichwort |", "|---|---|---|---|---|"] + [f"| {d['id']} | **{d['name']}** | {d['platz'] or '–'} | {d.get('stufe', 'offen')} | {d.get('text') or d['grund']} |" for d in ds])
    ja = [d for d in daten if drin(d)]; nein = [d for d in daten if d["vor"] and not drin(d)]; t = []
    for o in ORTE:
        ds = [d for d in ja if d["ort"] == o]
        if ds: t.append(f"### {o}\n{tabelle(ds)}")
        elif o in DOERFER: t.append(f"### {o}\nNoch keine Gebäude auf der Karte.")
    weg = "\n".join(f"- {d['name']} ({d['ort']}, Kennung {d['id']})" for d in nein) or "Noch nichts gestrichen."
    gruende = list(dict.fromkeys(z[1] for z in RAUS))
    aus = "\n".join(f"- **{g}:** " + ", ".join(d["name"] + (f" ({d['platz']})" if d["platz"] else "") for d in daten if d.get("grund") == g and not drin(d)) for g in gruende)
    (hier / "Kandidaten Gebäudeführer Karte Bergsee.md").write_text(f"""---
typ: idee
dokumentart: arbeit
art: Bauwerk
status: entwurf
tags: [idee]
---
# Kandidaten Gebäudeführer Karte Bergsee

*(Entwurf)* Gehört zu [[Idee Karte Bergsee]] und [[Große Gebäude Karte Bergsee]]. Welche Bauwerke einmal in den Gebäudeführer der Karte kommen. Vorauswahl und Stufen sind Vorschläge von Claude nach dem [[Leitfaden Gebaeudefuehrer]], Simon wählt aus.

„Mache eine Liste von Gebäuden für einen Gebäudeführer für die Karte des Bergsees. Les dafür die Regeln des Gebäudeführers durch. Schreibe die Liste mit, wenn in den Dörfern auf der Karte neue Kandidaten dazukommen. Nicht jede Kirche und jede Schule, kein Gewerbebetrieb und nicht jedes auf der Karte benannte Gebäude kommt rein. Aus der Stadt die meisten aber schon.“ (Simon, 02.01.2027)

„Die Brauerei, das Pflegeheim und den SB-Supermarkt hab ich mit reingenommen. Dem Campingplatz würde ich auch ein Bauwerksbuch geben, damit die Wege und Gebäude konsistent begehbar sind. Dafür findest du in der Lundharde ein Beispiel (das kannst du verlinken, damit man später es schneller findet wenn man es anlegt). Die Stadtwerke hab ich auch drin, weil sie in einem historischen Gebäude sitzen, das Pflegeheim wird romanisch, den Supermarkt würde ich als Bauwerksbuch anlegen weil ich ein paar lustige Ideen dafür habe. Gestrichen hab ich nichts.“ (Simon, 02.01.2027, 09:16)

„Die Feuerwehr wird ausführlicher und bekommt ein Dienstgebäudebuch. Der Bauhof bleibt C“ (Simon, 02.01.2027, zur Insel)

Zum Streichen: [Auswahlseite]({SEITE}) (privat, nur mit Simons Konto)

**Stand:** {len(ja)} drin, {len(nein)} von Simon gestrichen.

- **Platz** ist die Nummer auf dem Stadtplan. Die Gebäude im Inseldorf haben keine Nummern, sie stehen in [[Inseldorf Karte Bergsee]]. Dass es sie gibt, ist ein Vorschlag von Claude, den Simon noch nicht bestätigt hat. Alle Namen sind Arbeitsnamen.
- **Stufe:** {", ".join(f"{k} = {v}" for k, v in STUFEN.items())}.
- **Kennung** gehört nur zu dieser Liste. Die dauerhafte Nummer im Gebäudeführer braucht ein Ortskürzel und kommt erst mit den Namen.

## Kandidaten
{chr(10).join(x + chr(10) for x in t)}
## Eigene Bücher
Diese Kandidaten haben Stufe G: {", ".join(d["name"] for d in ja if d.get("stufe") == "G")}. Campingplatz, SB-Warenhaus und die Feuerwehr der Insel hat Simon festgelegt (02.01.2027), die übrigen sind Vorschläge von Claude. Regeln: [[Leitfaden Bauwerksbuch]], für die Feuerwachen [[Leitfaden Dienstgebaeudebuch]].

- **Campingplatz, Beispiel in der Lundharde:** [[Campingbuch_der_Lundharde|Campingbuch der Lundharde]]. Am besten passt Kapitel 4, der Platz am See mit 149 Stellplätzen; hier sind es rund 150. Dazu gehören der [[10 Welten/Lundharde/Plaene/Orte/Camping_See_Plan.svg|Platzplan See]] mit seinem Skript `Camping_See_Plan.py` im selben Ordner und der [[10 Welten/Lundharde/Plaene/Orte/Camping_Kueste_Plan.svg|Platzplan Küste]]. Ziel laut Simon: Wege und Gebäude sind „konsistent begehbar“.
- **SB-Warenhaus:** Simon hat dafür „ein paar lustige Ideen“, sie stehen noch aus.

## Von Simon gestrichen
{weg}

## Nicht vorgeschlagen
Auf der Karte, aber nach Simons Regeln nicht in der Vorauswahl. Auf der Auswahlseite lässt sich jedes davon zurückholen.

{aus}

Einzelne Wohnhäuser, kleine Plätze und Parkblöcke, die übrigen Brücken und die Tunnel stehen nicht einzeln in der Liste. Landhäuser am Westhang und Höfe am Stadtrand kommen dazu, sobald sie gezeichnet sind.

## Ändern
Neue Kandidaten in `kandidaten.py` eintragen und das Skript ausführen. Simons Auswahl steht in `wahl.json` und bleibt dabei erhalten.
""")
    print(len(ja), "drin,", len(nein), "gestrichen,", len(daten), "gesamt")
