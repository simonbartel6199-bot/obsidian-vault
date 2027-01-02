"""Karte Bergsee: Straßen und Gassen, Viertel für Viertel. Gezeichnet sind alle elf Viertel innerhalb des Stadtrings; am losen Stadtrand folgen später Felder und Höfe.

Vorgabe (Simon, 01.01.2027): In der Altstadt enge Gassen; bei den Gassen und Straßen Viertel für Viertel vorgehen; die großen Gebäude und Plätze stehen schon, die Straßen laufen außen herum. Die Stadt soll um die 50.000 Einwohner haben, in den Erdgeschossen an den Boulevards liegen vor allem Läden.
So entsteht ein Viertel: Hauptgassen, Brücken und kleine Plätze stehen unten von Hand. Was dazwischen liegt, teilt das Skript mit leicht krummen Gassen, bis die Baublöcke klein genug sind. Gleicher Startwert, gleiches Ergebnis.
Verlauf, Breiten und Blockgrößen sind Vorschläge von Claude (Entwurf). 1 Einheit = 1 m.
"""
import numpy as np
from contourpy import contour_generator
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import verkehr as V, bloecke as BL, haeuser as HA

ART = dict(haupt=("Hauptgasse", 20), gasse=("Gasse", 15), gang=("Gässchen, nur zu Fuß", 0))      # Name, Tempo der Feuerwehr in km/h (0 = zu eng)
ART_N = dict(haupt=("Hauptstraße im Viertel", 35), gasse=("Nebenstraße", 30), gang=("Durchgang, nur zu Fuß", 0))      # außerhalb der Altstadt
BEBAUT, NUTZ = .7, .75      # Anteil der Blockränder mit Häusern; Nutzfläche je m² Geschossfläche
LOCKER = {"Klosterviertel": .3, "Kurviertel": .3, "Ostviertel": .4, "Westviertel": .5}      # hier stehen die Häuser weiter auseinander
WOHNEN = {"Altstadt": .6, "Hafenviertel": .45, "Bahnhofsviertel": .45, "Theaterviertel": .5, "Barockviertel": .6, "Südviertel": .7, "Klosterviertel": .7, "Mühlenviertel": .5, "Kurviertel": .6, "Ostviertel": .8, "Westviertel": 0}      # Annahme: so viel der Nutzfläche ist Wohnung, der Rest Läden, Büros, Hotels und Werkstätten
QM_KOPF = 50      # m² Wohnfläche je Einwohner
# Baustil je Viertel (Simon, 01.01.2027, 22:53 und 22:58) und übliche Geschosse dieses Stils. Gebaut wird niedriger, Villen, Landhäuser und Einfamilienhäuser ausgenommen; was hier steht, sagt der letzte Wert jeder Zone in PLAN
STIL = {"Altstadt": ("Fachwerk, gotische Steinhäuser, Renaissancegiebel, am Klosterboulevard wie in Edinburgh", "4 und 6 bis 8"), "Hafenviertel": ("Belle Époque", "5"), "Bahnhofsviertel": ("Gründerzeit", "5"), "Theaterviertel": ("Beaux-Arts", "5 bis 6"), "Barockviertel": ("Barock", "4"), "Südviertel": ("Art déco", "5"), "Klosterviertel": ("romanische Steinhäuser, weiter außen Rundbogenstil", "3"), "Mühlenviertel": ("Jugendstil-Landhäuser, am Wasser alte Mühlen", "2"), "Kurviertel": ("Villen im antiken Historismus", "3"), "Ostviertel": ("am See Neugotik in Backstein, außen Gartenstadt um 1910", "3, außen 2"), "Westviertel": ("noch offen", "")}
ERSTE = ("Altstadt", "Hafenviertel", "Bahnhofsviertel")      # zuerst gezeichnet; ihr Verlauf bleibt, wie er ist
FEUERWEHR = 3.5      # so breit muss eine Gasse zwischen Häusern für ein Löschfahrzeug mindestens sein
TREPPE = .10      # steilere Gässchen bekommen Stufen
# Hauptgassen: Arbeitsname, Breite, Eckpunkte (x, y, Radius)
PLAN = {"Altstadt": dict(
    start=11, kz="G", farbe="#cb8557", wort="Gassen",
    haupt=[
        ("Domgasse", 10, [(17890, 42802, 0), (18030, 42778, 0)]),
        ("Brückengasse", 8, [(18325, 42972, 0), (18480, 42958, 120), (18620, 42982, 150), (18770, 42962, 120), (18930, 42946, 0), (19060, 42950, 150), (19200, 42990, 150), (19333, 42986, 0)]),
        ("Seegasse", 7, [(17962, 42205, 0), (18085, 42345, 90), (18215, 42490, 120), (18365, 42628, 70), (18425, 42745, 80), (18500, 42850, 60), (18478, 42958, 0)]),
        ("Kaigasse", 6, [(18150, 42690, 0), (18128, 42560, 80), (18168, 42432, 60), (18258, 42372, 0)]),
        ("Chorgasse", 6, [(18391, 42752, 0), (18430, 42752, 30), (18592, 42648, 0)]),
        ("Rathausgasse", 7, [(18333, 43012, 0), (18340, 43075, 60), (18440, 43190, 0)]),
        ("Kirchgasse", 6, [(18640, 43066, 0), (18655, 43130, 60), (18650, 43200, 0)]),
        ("Lange Gasse", 9, [(17640, 42848, 0), (17800, 42958, 150), (17985, 43105, 200), (18200, 43220, 200), (18420, 43292, 200), (18690, 43392, 200), (18900, 43432, 0), (19080, 43440, 150), (19313, 43420, 0)]),
        ("Hafengasse", 8, [(17775, 41650, 0), (17745, 41740, 100), (17662, 41980, 200), (17607, 42202, 0)]),
        ("Schulgasse", 8, [(17607, 42300, 0), (17600, 42480, 150), (17632, 42700, 150), (17646, 42845, 0)]),
        ("Ostgasse", 7, [(19118, 42722, 0), (19098, 42860, 90), (19056, 42990, 60), (19064, 43110, 90), (19074, 43220, 0)]),
        ("Mühlgasse", 7, [(19076, 43220, 0), (19096, 43400, 150), (19080, 43550, 150), (19108, 43676, 0)]),
        ("Straße über dem Tunnel", 12, [(19334, 42792, 0), (19332, 43250, 150), (19313, 43400, 150), (19313, 43702, 0)]),
    ],
    mauer=("Mauergasse", 5, 47, 41905),      # innen am Wallring entlang: Abstand zur Mitte des Rings, beginnt unterhalb dieser Höhe
    fluss=("Flussgasse", 8, 36),      # beidseits am Fluss
    plaetze=[("Kleiner Platz an der Seegasse", 18222, 42497, 46, 30, 47), ("Kleiner Platz an der Brückengasse", 18480, 42952, 48, 34, -6), ("Brückenkopf West", 18860, 42952, 40, 34, -7), ("Brückenkopf Ost", 19050, 42950, 44, 32, 4), ("Kleiner Platz an der Langen Gasse", 17985, 43105, 50, 32, 34), ("Kleiner Platz an der Hafengasse", 17662, 41985, 44, 30, -72), ("Kleiner Platz im Süden", 18690, 43391, 50, 34, 14), ("Kleiner Platz an der Mühlgasse", 19088, 43440, 46, 36, 0), ("Kleiner Platz an der Schulgasse", 17603, 42490, 40, 30, 80), ("Kleiner Platz an der Chorgasse", 18428, 42745, 38, 30, -30)], gross=1.7, tief=55,      # Simon, 01.01.2027, 22:25: auflockern, Straßen wegnehmen
    # Zonen: Punktprüfung, Zielgröße der Blöcke in m², längste Seite, kleinste Tiefe, Krümmung, Breiten je Stufe, Haus: Breite, Tiefe, Geschosse im Mittel
    zonen=[("Kern", 5400, 116, 32, .05, (4.5, 4, 3), (7.5, 12, 2.6)), ("Erweiterung", 9800, 156, 42, .015, (6.5, 5.5, 5), (13, 13, 3))],
), "Hafenviertel": dict(
    start=5, kz="N", farbe="#cf8a80", wort="Straßen", art=ART_N, gross=1.8,
    haupt=[
        ("Hafenstraße", 18, [(17412, 42640, 0), (17412, 41800, 300), (17440, 41530, 300), (17462, 41335, 0)]),
        ("Stadionstraße", 16, [(16958, 41171.5, 0), (17290, 41411, 300), (17440, 41530, 300), (17602, 41655, 0)]),
        ("Seehotelstraße", 14, [(17172, 41340, 0), (17242, 41720, 300), (17256, 41960, 0)]),
        ("Kaufhausstraße", 16, [(17100, 41720, 0), (17612, 41720, 0)]),
        ("Kirchstraße am Hafen", 14, [(17166, 41960, 0), (17572, 41960, 0)]),
        ("Schulstraße am Hafen", 14, [(17235, 42210, 0), (17531, 42210, 0)]),
    ],
    plaetze=[("Marktplatz im Hafenviertel", 17425, 41720, 74, 58, 0), ("Platz am Stadion", 17243, 41388, 84, 50, 35.6)],
    zonen=[("Belle Époque", 8200, 128, 44, 0, (13, 12, 11), (18, 14, 3.7))],
), "Bahnhofsviertel": dict(
    start=8, kz="N", farbe="#c67f95", wort="Straßen", art=ART_N, gross=1.8,
    haupt=[
        ("Arenastraße", 18, [(16950, 42958, 0), (16882, 42690, 200), (16882, 41560, 300), (16866, 41335, 0)]),
        ("Gleisstraße", 16, [(16352, 41778, 0), (16522, 42310, 300), (16688, 42830, 200), (16750, 42925, 0)]),
        ("Passagenstraße", 18, [(16775, 42885, 0), (16892, 42727, 60), (17130, 42727, 300), (17230, 42762, 300), (17392, 42782, 0)]),
        ("Hotelstraße", 16, [(16577, 42482, 0), (17310, 42482, 0)]),
        ("Kirchstraße am Bahnhof", 14, [(16527, 42325, 0), (17267, 42325, 0)]),
        ("Lange Querstraße", 16, [(16444, 42065, 0), (17195, 42065, 0)]),
        ("Mittlere Querstraße", 14, [(16368, 41815, 0), (17126, 41815, 0)]),
        ("Nordkirchstraße", 14, [(16546, 41565, 0), (17057, 41565, 0)]),
        ("Nordstraße", 14, [(16638, 41335, 0), (16993, 41335, 0)]),
    ],
    dazu=[(8, [(16892, 42585.5), (17079.5, 42585.5)]), (8, [(17079.5, 42585.5), (17079.5, 42718)])],      # Gassen hinter und neben der Arena, damit ihre Häuser dort eine Front haben
    plaetze=[("Marktplatz im Bahnhofsviertel", 16882, 42065, 80, 66, 0), ("Platz an der Nordkirche", 16864, 41700, 42, 66, 0)],
    zonen=[("Gründerzeit", 8600, 126, 46, 0, (13, 12, 11), (19, 14, 3.8))],
), "Theaterviertel": dict(
    start=3, kz="N", farbe="#cfa653", wort="Straßen", art=ART_N, gross=1.9,
    haupt=[
        ("Theaterstraße", 18, [(17120, 42952, 0), (17120, 43408, 0)]),
        ("Gleisstraße Süd", 16, [(16888, 43062, 0), (16846, 43290, 200), (16902, 43500, 300), (16948, 43700, 300), (16969, 43900, 300), (16969, 44384, 0)]),
        ("Opernstraße", 16, [(16858, 43230, 0), (17386, 43230, 0)]),
        ("Museumsstraße", 16, [(16876, 43408, 0), (17382, 43408, 0)]),
        ("Arenaweg", 14, [(16922, 43580, 0), (17378, 43580, 0)]),
        ("Schulstraße am Theater", 14, [(16957, 43760, 0), (17375, 43760, 0)]),
        ("Südliche Querstraße", 16, [(16969, 44060, 0), (17369, 44060, 0)]),
        ("Wachstraße", 14, [(16969, 44222, 0), (17366, 44222, 0)]),
        ("Theaterkirchstraße", 16, [(17186, 43408, 0), (17186, 44384, 0)]),
    ],
    plaetze=[("Opernplatz", 17338, 43135, 84, 84, 0), ("Platz am Amphitheater", 17228, 43492, 84, 96, 0), ("Marktplatz im Theaterviertel", 17186, 44060, 74, 62, 0)],
    zonen=[("Beaux-Arts", 8200, 126, 44, 0, (13, 12, 11), (19, 14, 3.7))],
), "Barockviertel": dict(
    start=4, kz="N", farbe="#d0ab3f", wort="Straßen", art=ART_N, gross=1.9,
    haupt=[
        ("Hofstraße", 18, [(17760, 43092, 0), (17760, 43840, 0)]),
        ("Gymnasiumstraße", 16, [(18062, 43252, 0), (18062, 43840, 0)]),
        ("Ordensstraße", 14, [(17540, 42975, 0), (17540, 43840, 0)]),
        ("Kanzleistraße", 16, [(17441, 43250, 0), (17760, 43250, 0)]),
        ("Mittlere Barockstraße", 16, [(17436, 43486, 0), (18325, 43486, 0)]),
        ("Pfarrstraße", 14, [(17433, 43640, 0), (18280, 43640, 0)]),
        ("Parkstraße", 18, [(17428, 43840, 0), (18221, 43840, 0)]),
        ("Östlicher Parkweg", 12, [(18064, 43840, 0), (18064, 44372, 0)]),
    ],
    plaetze=[("Platz an der Hofkirche", 17715, 43190, 66, 76, 0), ("Marktplatz im Barockviertel", 17760, 43640, 80, 66, 0), ("Platz an der Gymnasiumstraße", 18062, 43486, 76, 70, 0)],
    zonen=[("Barock", 7600, 122, 42, 0, (13, 12, 11), (16, 13, 3))],
), "Südviertel": dict(
    start=6, kz="N", farbe="#b98f6e", wort="Straßen", art=ART_N, gross=1.9,
    haupt=[
        ("Markthallenstraße", 18, [(18612, 43542, 0), (18580, 43700, 200), (18562, 43850, 200), (18520, 43970, 200), (18417, 44450, 0)]),
        ("Flussstraße", 14, [(18832, 43660, 0), (18776, 43880, 300), (18690, 44090, 200), (18565, 44460, 0)]),
        ("Badstraße am Markt", 14, [(18320, 43688, 0), (18583, 43688, 0)]),
        ("Südkirchstraße", 16, [(18258, 43905, 0), (18766, 43905, 0)]),
        ("Untere Querstraße", 14, [(18156, 44250, 0), (18636, 44250, 0)]),
    ],
    plaetze=[("Marktplatz im Südviertel, vor der Markthalle", 18400, 43588, 92, 60, 0), ("Kleiner Platz an der Unteren Querstraße", 18470, 44250, 46, 38, 0)],
    zonen=[("Art déco", 8400, 126, 46, 0, (13, 12, 11), (18, 13, 3.5))],
), "Klosterviertel": dict(
    start=2, kz="N", farbe="#a9b070", wort="Straßen", art=ART_N, gross=2.8, tief=75,      # am Westrand liegt der Löschweg schon in der Altstadt (Straße über dem Tunnel)
    haupt=[
        ("Nördliche Klosterstraße", 14, [(19342, 42960, 0), (19750, 42890, 400), (20200, 42845, 400), (20632, 42850, 0)]),
        ("Südliche Klosterstraße", 14, [(19562, 43470, 0), (19690, 43492, 150), (19860, 43640, 200), (20130, 43684, 200), (20332, 43612, 0)]),
        ("Uferweg am Kloster", 12, [(19535, 42786, 0), (19541, 43238, 0)]),
        ("Gartenweg", 12, [(20200, 42642, 0), (20200, 42845, 0)]),
        ("Pflegeheimstraße", 12, [(19562, 43300, 0), (19566, 43716, 0)]),
    ],
    plaetze=[("Marktplatz im Klosterviertel", 19540, 42925, 66, 52, -10), ("Kleiner Platz an der Südlichen Klosterstraße", 19566, 43470, 46, 36, 0)],
    zonen=[("Romanik und Rundbogenstil", 13000, 170, 50, 0, (11, 10, 9), (18, 13, 2.2))],
), "Mühlenviertel": dict(
    start=7, kz="N", farbe="#a292a8", wort="Straßen", art=ART_N, gross=2.8, tief=65,
    haupt=[
        ("Mühlenstraße", 14, [(18868, 43903, 0), (19316, 43903, 0)]),
        ("Brauereistraße", 12, [(18946, 43684, 0), (18926, 43903, 0)]),
        ("Mühlenkirchstraße", 14, [(19216, 43724, 0), (19216, 43903, 100), (19186, 44100, 200), (19196, 44270, 0)]),
        ("Untere Mühlenstraße", 14, [(18852, 44268, 0), (19262, 44268, 0)]),
        ("Kraftwerkstraße", 12, [(18882, 44190, 0), (18782, 44444, 0)]),
        ("Gärtnerweg", 12, [(18905, 44268, 0), (18905, 44434, 0)]),
        ("Schulzentrumstraße West", 14, [(19506, 43736, 0), (19511, 43960, 300), (19552, 44195, 200), (19592, 44314, 0)]),
        ("Schulzentrumstraße Süd", 14, [(19550, 44186, 0), (19980, 44126, 0)]),
        ("Schulzentrumstraße Ost", 14, [(19958, 43830, 0), (19968, 44020, 300), (19998, 44218, 0)]),
        ("Werkstattstraße", 12, [(19968, 44010, 0), (20240, 43990, 300), (20398, 44078, 0)]),
        ("Sportplatzweg", 12, [(20284, 43742, 0), (20325, 43880, 200), (20330, 44035, 0)]),
    ],
    dazu=[(8, [(19448.8, 43777), (19448.1, 43757)])],      # zweite Ausfahrt der Feuerwache auf die B 5
    plaetze=[("Marktplatz im Mühlenviertel", 19222, 43905, 58, 48, 0), ("Kleiner Platz an der Werkstattstraße", 19968, 44012, 44, 36, 0)],
    zonen=[("Einfamilienhäuser mit Gärten", 13500, 175, 50, 0, (9, 8, 7), (13, 10, 2))],
    ohne=[(18690, 43925), (18868, 43925), (18868, 44100), (18690, 44100)],      # Uferwiese zwischen Fluss und Freibad
), "Kurviertel": dict(
    start=9, kz="N", farbe="#b5bf72", wort="Straßen", art=ART_N, gross=2.8, tief=70,
    haupt=[
        ("Kurparkstraße", 14, [(16330, 40900, 0), (16283, 40985, 60), (16290, 41080, 100), (16398, 41285, 150), (16436, 41420, 200), (16440, 41560, 300), (16452, 41722, 0)]),
        ("Badstraße", 14, [(16562, 40988, 0), (16521, 41098, 200), (16478, 41186, 100), (16420, 41240, 60), (16398, 41285, 0)]),
        ("Villenstraße", 14, [(16418, 41345, 0), (16612, 41345, 0)]),
        ("Gleisweg", 10, [(16440, 41610, 0), (16305, 41600, 60), (16240, 41440, 0)]),
        ("Campingstraße", 10, [(16283, 40990, 0), (16215, 40988, 60), (16060, 40902, 100), (15992, 40868, 0)]),
        ("Pensionsweg", 10, [(16098, 40640, 0), (16240, 40583, 0)]),
    ],
    plaetze=[("Marktplatz im Kurviertel", 16420, 41345, 60, 46, 0), ("Kleiner Platz am Gleisweg", 16440, 41606, 42, 34, 0)], ohne=[(15500, 39900), (16300, 39900), (16300, 40490), (16050, 40560), (16100, 40680), (15990, 40790), (15880, 40830), (15500, 40830)],      # steiler Hangwald und Uferpark, bleibt unbebaut
    zonen=[("Villen", 13500, 165, 50, 0, (10, 9, 8), (17, 14, 3))],
), "Ostviertel": dict(
    start=12, kz="N", farbe="#b399bd", wort="Straßen", art=ART_N, gross=6, tief=95,
    haupt=[
        ("Ostkirchallee", 14, [(20905, 41950, 0), (21146, 41950, 0)]),
        ("Schulstraße Ost", 14, [(20764, 42200, 0), (21268, 42200, 0)]),
        ("Gesamtschulstraße", 14, [(20664, 42380, 0), (21242, 42380, 0)]),
        ("Lindenstraße", 14, [(20533, 42600, 0), (21122, 42600, 0)]),
        ("Gartenstraße", 12, [(20620, 42740, 0), (21045, 42740, 0)]),
        ("Ostplatzstraße", 12, [(20720, 42900, 0), (20958, 42900, 0)]),
        ("Neugotische Straße", 14, [(20935, 42200, 0), (20935, 42900, 0)]),
        ("Kurze Oststraße", 12, [(20722, 42380, 0), (20722, 42740, 0)]),
        ("Krankenhausstraße", 14, [(21258, 42455, 0), (21892, 42455, 0)]),
        ("Ostkirchstraße", 14, [(21266, 42455, 0), (21266, 43320, 300), (21305, 43524, 0)]),
        ("Lange Oststraße", 14, [(20940, 43015, 0), (21802, 43015, 0)]),
        ("Supermarktstraße", 12, [(20996, 43340, 0), (21270, 43340, 0)]),
        ("Gärtnereistraße", 14, [(21640, 42455, 0), (21640, 43015, 0)]),
        ("Hinter dem Krankenhaus", 12, [(21266, 42790, 0), (21640, 42790, 0)]),
        ("Bachstraße Ost", 12, [(21296, 42150, 0), (21766, 42150, 0)]),
        ("Aquäduktstraße", 12, [(21008, 41548, 0), (21190, 41548, 30), (21196, 41700, 60), (21262, 41802, 60), (21480, 41818, 200), (21614, 41818, 0)]),
    ],
    plaetze=[("Marktplatz im Ostviertel", 20935, 42600, 72, 60, 0), ("Kleiner Platz an der Kurzen Oststraße", 20722, 42740, 44, 36, 0), ("Kleiner Platz an der Schulstraße Ost", 20935, 42200, 50, 38, 0), ("Kleiner Platz an der Gärtnereistraße", 21640, 42790, 42, 36, 0), ("Kleiner Platz an der Ostkirchstraße", 21266, 43015, 44, 36, 0)], teilung=[(20430, 42480), (20850, 43150), (21330, 42270), (20984, 41560), (20700, 41560), (20300, 42480)],      # darin Zone 0, außerhalb Zone 1
    zonen=[("Villen und Reihenhäuser", 17500, 205, 60, 0, (12, 11, 10), (14, 12, 2.5)), ("Einfamilienhäuser mit Gärten", 15500, 200, 54, 0, (9, 8, 8), (13, 10, 2))],
), "Westviertel": dict(
    start=13, kz="N", farbe="#9a8f9f", wort="Straßen", art=ART_N, gross=9, tief=120,
    haupt=[
        ("Industriestraße", 14, [(16070, 42008, 0), (16230, 42012, 60), (16318, 42070, 60), (16446, 42470, 200), (16462, 42700, 200), (16535, 42950, 200), (16570, 43300, 300), (16570, 43930, 200), (16672, 44110, 80), (16654, 44352, 0)]),
        ("Großmarktstraße", 14, [(15968, 42612, 0), (16215, 42558, 200), (16448, 42484, 0)]),
        ("Baumarktstraße", 14, [(16226, 43408, 0), (16785, 43408, 0)]),
        ("Möbelstraße", 14, [(16230, 43665, 0), (16860, 43665, 0)]),
        ("Autohausstraße", 14, [(16214, 43930, 0), (16570, 43930, 300), (16880, 43900, 0)]),
        ("Betriebshofweg", 12, [(16420, 44165, 0), (16415, 44312, 0)]),
    ],
    plaetze=[("Marktplatz im Westviertel", 16570, 43408, 70, 56, 0)],
    zonen=[("Gewerbe", 40000, 300, 80, 0, (12, 12, 12), (40, 25, 1.6))],
)}


def _zu(p): return np.vstack([p, p[:1]])
def _fl(p): x, y = np.asarray(p).T; return abs(x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2
def _rechteck(x, y, l, b, w): w = np.radians(w); r = np.array([np.cos(w), np.sin(w)]); s = np.array([-r[1], r[0]]); return np.array([np.array([x, y]) + r * i * l / 2 + s * j * b / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


class Bild:
    """Raster über dem Viertel, auf dem Linien und Flächen ausgestanzt werden."""
    def __init__(self, r, m): self.r, self.m = r, m; self.x, self.y = np.arange(r[0], r[2], m) + m / 2, np.arange(r[1], r[3], m) + m / 2; self.X, self.Y = np.meshgrid(self.x, self.y)
    def flaeche(self, p):
        from karte import innen
        a = np.zeros(self.X.shape, bool); p = np.asarray(p); i0, i1 = np.searchsorted(self.y, (p[:, 1].min(), p[:, 1].max())); j0, j1 = np.searchsorted(self.x, (p[:, 0].min(), p[:, 0].max())); s = (slice(i0, i1 + 1), slice(j0, j1 + 1)); a[s] = innen(_zu(p), self.X[s], self.Y[s]); return a
    def drin(self, a, q): j, i = int((q[0] - self.r[0]) // self.m), int((q[1] - self.r[1]) // self.m); return 0 <= i < a.shape[0] and 0 <= j < a.shape[1] and bool(a[i, j])
    def linie(self, a, p, d):
        """Stanzt alles näher als d an der Linie p in a."""
        q = V.gleich(np.asarray(p, float), self.m); q = q[(q[:, 0] > self.r[0] - d) & (q[:, 0] < self.r[2] + d) & (q[:, 1] > self.r[1] - d) & (q[:, 1] < self.r[3] + d)]; n = int(np.ceil(d / self.m)) + 1
        for cx, cy in q:
            j, i = int((cx - self.r[0]) // self.m), int((cy - self.r[1]) // self.m); s = (slice(max(0, i - n), max(0, i + n + 1)), slice(max(0, j - n), max(0, j + n + 1))); a[s] |= (self.X[s] - cx) ** 2 + (self.Y[s] - cy) ** 2 < d * d
    def ringe(self, a, weich=.7): f = nd.gaussian_filter(np.pad(a.astype(float), 2), weich); x = self.r[0] + self.m * (np.arange(f.shape[1]) - 1.5); y = self.r[1] + self.m * (np.arange(f.shape[0]) - 1.5); return [q for q in contour_generator(x, y, f).lines(.5) if len(q) > 3]


def _kasten(p):
    """Kleinstes umschließendes Rechteck: Mitte, Längsrichtung, Länge, Breite."""
    from scipy.spatial import ConvexHull
    h = p[ConvexHull(p).vertices]; e = np.roll(h, -1, 0) - h; w = np.arctan2(e[:, 1], e[:, 0]); best = None
    for a in w:
        r = np.array([np.cos(a), np.sin(a)]); s = np.array([-r[1], r[0]]); u, v = h @ r, h @ s; l, b = np.ptp(u), np.ptp(v)
        if best is None or l * b < best[0]: best = (l * b, r * (u.max() + u.min()) / 2 + s * (v.max() + v.min()) / 2, *((r, l, b) if l >= b else (s, b, l)))
    return best[1:]


def _schnitt(p, c, r):
    """Schnitte der Geraden c + t r mit dem Ring p: Lage t und Nummer der Kante."""
    n = np.array([-r[1], r[0]]); a = (p - c) @ n; b = np.roll(a, -1); i = np.flatnonzero((a > 0) != (b > 0)); f = a[i] / (a[i] - b[i]); q = p[i] + (np.roll(p, -1, 0)[i] - p[i]) * f[:, None]; t = (q - c) @ r; o = np.argsort(t); return t[o], i[o], q[o]


def teilen(ring, zone, rng, enden):
    """Teilt einen Block mit einer Gasse quer zur Längsseite, bis er klein genug ist. Gibt die Gassen als (Linie, Stufe) zurück; je kleiner der Block, desto schmaler die Gasse."""
    from karte import innen
    _, ziel, lang, tief, krumm, *_ = zone; offen = [ring]; aus = []
    while offen:
        p = offen.pop(); A = _fl(p); c, r, l, b = _kasten(p)
        if A < ziel * rng.uniform(.95, 1.5) and l < lang * rng.uniform(.95, 1.25): continue
        s = np.array([-r[1], r[0]]); best = None; E = np.array(enden) if enden else np.zeros((0, 2))
        for v in range(44):
            quer = v < 32 or l > 1.5 * b; w = rng.uniform(-.22, .22) * (1 if krumm > .03 else .35 if krumm else .08); d = s * np.cos(w) + r * np.sin(w) if quer else r * np.cos(w) + s * np.sin(w); m = c + (r * l if quer else s * b) * rng.uniform(-.2, .2); t, i, q = _schnitt(p, m, d)
            for a in range(0, len(t) - 1, 2):
                e, f = q[a], q[a + 1]; L = t[a + 1] - t[a]; i1, i2 = sorted((i[a], i[a + 1])); qa, qb = (e, f) if i[a] < i[a + 1] else (f, e); p1 = np.vstack([p[i1 + 1:i2 + 1], [qb], [qa]]); p2 = np.vstack([p[i2 + 1:], p[:i1 + 1], [qa], [qb]])
                if len(p1) < 3 or len(p2) < 3: continue
                a1, a2 = _fl(p1), _fl(p2)
                if min(a1, a2) < tief * 24: continue
                U = lambda x: np.hypot(*np.diff(_zu(x), axis=0).T).sum(); note = (U(p1) ** 2 / a1 + U(p2) ** 2 / a2) / 16 + 1.6 * abs(a1 - a2) / A + .6 * L / np.sqrt(A)
                for x in (e, f):
                    if len(E): g = np.hypot(*(E - x).T).min(); note += 1.2 if 7 < g < 20 else -.25 if g <= 7 else 0      # entweder genau gegenüber oder deutlich versetzt
                if L < 8 or (best and note >= best[0]) or min(_kasten(p1)[3], _kasten(p2)[3]) < min(tief, b * .9): continue
                best = (note, e, f, L, i1, i2, qa, qb)
        if best is None: continue
        _, e, f, L, i1, i2, qa, qb = best; n = max(2, int(L / 9)); t = np.linspace(0, 1, n + 1); q = qa + (qb - qa) * t[:, None]; no = (qb - qa)[::-1] * (-1, 1)
        kr = rng.normal(0, krumm) * np.sin(np.pi * t) + rng.normal(0, krumm * .45) * np.sin(2 * np.pi * t); g = q + no * kr[:, None]
        if krumm and n > 2 and innen(_zu(p), g[1:-1, 0], g[1:-1, 1]).all(): q = g
        p1 = np.vstack([p[i1 + 1:i2 + 1], q[::-1]]); p2 = np.vstack([p[i2 + 1:], p[:i1 + 1], q]); enden += [qa, qb]; aus.append((q, 2 if A < 2.1 * ziel else 1 if A < 7 * ziel else 0)); offen += [p1, p2]
    return aus


def _zone(s, P, m):
    """Nummer der Zone am Punkt m: In der Altstadt liegt der Kern innerhalb des Wallrings und westlich des Flusses."""
    if len(P["zonen"]) == 1: return 0
    if "teilung" in P: from karte import innen; return int(not innen(_zu(np.array(P["teilung"], float)), np.array([m[0]]), np.array([m[1]])).any())
    W = {w["nr"]: w for w in s["wege"]}; wall = np.vstack([W["B 2"]["p"], W["B 6"]["p"]]); fl = s["fluss"]; q = wall[np.hypot(*(wall - m).T).argmin()]; return 0 if m[0] < fl[np.abs(fl[:, 1] - m[1]).argmin(), 0] and m[0] > q[0] and m[1] < 43200 and (m[1] < q[1] or m[0] > q[0] + 20) else 1


def viertel(s, k, name, ab=1):
    """Gassennetz und Baublöcke eines Viertels."""
    from stadt import linie
    from karte import duenn, innen
    P = PLAN[name]; v = next(q for q in s["viertel"] if q["name"] == name); a = np.vstack(v["ringe"]); B = Bild((*np.floor(a.min(0)) - 20, *np.ceil(a.max(0)) + 20), 2); alt = {w["id"]: w for w in k["verkehr"]["wege"]}; W = {w["nr"]: w for w in s["wege"]}; rng = np.random.default_rng(P["start"])
    im = np.zeros(B.X.shape, bool)
    for r in v["ringe"]: im ^= B.flaeche(r)
    zub = [z for i in ("zubringer", "uferstrasse", "bergstrasse") for z in V._zuege(alt[i], ~alt[i]["tunnel"])]; bau = [q for q in s["bau"]["plaetze"] if B.drin(im, q["mitte"]) and not q["frei"]]; platz = [q for q in s["plaetze"]] + [dict(name=n, p=_rechteck(*q)) for n, *q in P["plaetze"]]
    # Hauptgassen
    haupt = [dict(name=n, b=b, p=linie(e)) for n, b, e in P["haupt"]]; tree = lambda p: cKDTree(V.gleich(p, 4)); fl = s["fluss"]
    if P.get("mauer"):
        n, b, d, oben = P["mauer"]; w = V.gleich(np.vstack([W["B 2"]["p"], W["B 6"]["p"][1:]]), 15); g = V._neben(w, -d); g = g if np.hypot(*(g[len(g) // 2] - s["kathedrale"]["grund"].mean(0))) < np.hypot(*(V._neben(w, d)[len(g) // 2] - s["kathedrale"]["grund"].mean(0))) else V._neben(w, d); g = np.c_[nd.gaussian_filter1d(g[:, 0], 2, mode="nearest"), nd.gaussian_filter1d(g[:, 1], 2, mode="nearest")]; ok = (g[:, 1] > oben) & (g[:, 0] < fl[np.abs(fl[:, 1] - 43150).argmin(), 0] - 36); haupt.append(dict(name=n, b=b, p=g[np.flatnonzero(ok)[0]:np.flatnonzero(ok)[-1] + 1]))
    if P.get("fluss"):
        n, b, d = P["fluss"]; f = fl[np.argsort(fl[:, 1])] if fl[0, 1] > fl[-1, 1] else fl
        for seite, i in (("West", 1), ("Ost", -1)):
            g = V._neben(V.gleich(f[(f[:, 1] > 42500) & (f[:, 1] < 43900)], 10), i * d); drin = np.array([B.drin(im, x) for x in g]) & (cKDTree(V.gleich(np.vstack([W["B 11"]["p"]]), 4)).query(g)[0] > 6) & (cKDTree(V.gleich(W["B 5"]["p"], 4)).query(g)[0] > 6); z, n_ = nd.label(drin); z = np.flatnonzero(z == 1 + np.argmax(np.bincount(z)[1:])); haupt.append(dict(name=f"{n} {'West' if np.median(g[:, 0]) < np.median(f[(f[:, 1] > 42500) & (f[:, 1] < 43900), 0]) else 'Ost'}", b=b, p=g[z[0]:z[-1] + 1]))
    fest = np.zeros(B.X.shape, bool)      # alles, was schon steht
    for w in s["wege"]: B.linie(fest, w["p"], 22 if w["art"] == "ufer" else w["breite"] / 2)
    for z in zub: B.linie(fest, z, 16)
    for z in s["tunnel"]["rampen"]: B.linie(fest, z, 16)
    B.linie(fest, s["see"], 40); fest |= B.flaeche(s["see"]); B.linie(fest, fl, 32); B.linie(fest, s["bau"]["einkauf"], 8)
    for w in s["gleise"]: B.linie(fest, w["p"], w["breite"] / 2 + 10)
    bach = []
    for p in s["baeche"][:-1]:
        if len(c := p[(p[:, 0] > B.r[0] - 900) & (p[:, 0] < B.r[2] + 900) & (p[:, 1] > B.r[1] - 900) & (p[:, 1] < B.r[3] + 900)]) > 1: bach.append(c); B.linie(fest, c, 11)      # beidseits des Bachs bleibt ein Grünstreifen
    if name not in ERSTE: fest |= B.flaeche(s["kloster"]["park"]) | B.flaeche(s["kloster"]["hof"])
    fest |= B.flaeche(s["bahnhof"]["gelaende"]) | B.flaeche(s["bahnhof"]["gebaeude"])
    if "ohne" in P: fest |= B.flaeche(np.array(P["ohne"], float))
    for q in platz: fest |= B.flaeche(q["p"])
    for q in bau: e = np.zeros(B.X.shape, bool); e |= B.flaeche(q["grund"]); fest |= nd.binary_dilation(e, iterations=2) if q["art"] != "platz" else e
    frei = im & ~fest
    for w in haupt: e = np.zeros(B.X.shape, bool); B.linie(e, w["p"], w["b"] / 2); frei &= ~e
    frei &= ~nd.binary_dilation(~im, iterations=1)
    neben = [dict(name="", b=b, p=np.array(p, float), stufe=0) for b, p in P.get("dazu", [])]
    for w in neben: e = np.zeros(B.X.shape, bool); B.linie(e, w["p"], w["b"] / 2); frei &= ~e
    # Bauplätze, die mitten in einem Block liegen, bekommen an zwei Seiten eine Gasse
    for q in bau:
        l, n = nd.label(frei); g = B.flaeche(q["grund"]); rand = l[nd.binary_dilation(g, iterations=5) & ~g]; nah = np.unique(rand[rand > 0])
        if len(nah) != 1: continue
        r_ = [_ for _ in B.ringe(l == nah[0])]; aussen = max(r_, key=_fl)
        if len(r_) < 2 or not any(np.hypot(*(x.mean(0) - q["mitte"])) < 40 for x in r_ if x is not aussen): continue
        mitten = [(q["grund"][i] + q["grund"][(i + 1) % 4]) / 2 for i in range(4)]; d = [(np.hypot(*(aussen - m).T).min(), i) for i, m in enumerate(mitten)]; i = min(d[0][0] + d[2][0], 1e9) > d[1][0] + d[3][0]
        for j in ((1, 3) if i else (0, 2)): m = mitten[j]; u = m - q["grund"].mean(0); w_ = aussen - m; w_ = aussen if P["zonen"][0][4] else aussen[w_ @ u > .93 * np.hypot(*w_.T) * np.hypot(*u)]; z = w_[np.hypot(*(w_ - m).T).argmin()]; neben.append(dict(name="", b=5, p=V.gleich(np.array([m, z]), 8), stufe=0)); e = np.zeros(B.X.shape, bool); B.linie(e, neben[-1]["p"], 2.5); frei &= ~e
    # Übrige Flächen teilen
    l, n = nd.label(frei); enden = [e for w in haupt + neben for e in (w["p"][0], w["p"][-1])]
    for i in range(1, n + 1):
        t = l == i; A = t.sum() * 4
        if A < 400: continue
        r = B.ringe(t); aussen = max(r, key=_fl); assert sum(_fl(x) > 300 for x in r) == 1, ("Insel im Block", name, [x.mean(0).round() for x in r]); ring = duenn(aussen, 1.5)[:-1]; zone = P["zonen"][_zone(s, P, ring.mean(0))]
        for g, st in teilen(ring, zone, rng, enden): neben.append(dict(name="", b=zone[5][min(st, 2)], p=g, stufe=st))
    # Enden bis zur Mitte des Nachbarn verlängern
    achsen = [(w["p"], w["breite"] / 2 + (16 if w["art"] == "ufer" else 8)) for w in s["wege"]] + [(s["bau"]["einkauf"], 18)] + [(w["p"], w["b"] / 2 + 6) for w in haupt] + [(z, 26) for z in zub if name not in ERSTE]; baum = [(tree(p), V.gleich(p, 4), d) for p, d in achsen]; mitte = [np.asarray(q["p"]).mean(0) for q in platz]
    wege = [dict(w, art="haupt") for w in haupt] + [dict(w, art="gasse" if w["b"] >= FEUERWEHR else "gang") for w in neben]
    for w in wege:
        p = w["p"]; kopf = []
        for e in (p[0], p[-1]): c = [(d, tuple(q[i])) for t, q, g in baum for d, i in [t.query(e)] if d < g and not (w["art"] == "haupt" and d < 1e-6)]; kopf.append(np.array([min(c)[1]]) if c and min(c)[0] > .5 else np.zeros((0, 2)))
        w["netz"] = np.vstack([kopf[0], p, kopf[1]])
    # Baublöcke in wahrer Größe
    B1 = Bild(B.r, 1); gas = np.zeros(B1.X.shape, bool); eng = np.zeros(B1.X.shape, bool)
    for w in wege: B1.linie(eng if w["art"] == "gang" else gas, w["p"], w["b"] / 2)
    grob = lambda a: a.repeat(2, 0).repeat(2, 1)[:B1.X.shape[0], :B1.X.shape[1]]; b = (nd.gaussian_filter(grob(im & ~fest).astype("f4"), 1.8) > .5) & ~gas & ~eng; l, n = nd.label(b); gr = np.bincount(l.ravel(), minlength=n + 1); bloecke = []; weg = nd.distance_transform_edt(~(gas | grob(fest))); obj = nd.find_objects(l)
    for i in range(1, n + 1):
        if gr[i] < 260: continue
        o = obj[i - 1]; t = l[o] == i
        if nd.distance_transform_edt(np.pad(t, 1)).max() < 6: continue      # schmale Reste sind kein Bauland
        B2 = Bild((B1.x[o[1].start] - .5, B1.y[o[0].start] - .5, B1.x[o[1].stop - 1] + .5, B1.y[o[0].stop - 1] + .5), 1); rr = sorted(B2.ringe(t, 1), key=_fl); r = rr[-1]; zo = _zone(s, P, r.mean(0)); rand = float((nd.distance_transform_edt(np.pad(t, 1))[1:-1, 1:-1][t] <= P["zonen"][zo][6][1]).sum())
        teile = [x for x in rr if _fl(x) > 260 and (x is r or not innen(_zu(r), *x.mean(0)[:, None]).any())]; summe = sum(map(_fl, teile))      # Blöcke, die nur an einer Ecke zusammenhängen, zählen einzeln
        for x in teile: bloecke.append(dict(p=duenn(x, .6)[:-1], zone=zo, rand=rand * _fl(x) / summe, ha=gr[i] / 1e4 * _fl(x) / summe, tief=float(weg[o][t].max())))
    # Nummern von Nord nach Süd, Hauptgassen zuerst; Höhen und Steigung
    hoch = s["hoehe"]; rest = sorted((w for w in wege if w["art"] != "haupt"), key=lambda w: (w["p"][len(w["p"]) // 2][1] // 90, w["p"][len(w["p"]) // 2][0]))
    wege = [w for w in wege if w["art"] == "haupt"] + rest
    for i, w in enumerate(wege):
        p = V.gleich(w["p"], 6); z = hoch(p); t = V.strecke(p); w.update(nr=f"{P['kz']} {i + ab}", artname=P.get("art", ART)[w["art"]][0], tempo=P.get("art", ART)[w["art"]][1], laenge=float(t[-1]), bruecke=bool((ueber := (ab_fl := cKDTree(V.gleich(fl, 5)).query(V.gleich(w["p"], 2))[0]) < 33).any() and ab_fl.min() < 8)); w["steg"] = V.gleich(w["p"], 2)[ueber]; w["bach"] = [q for c in bach for q in [V.gleich(w["p"], 2)[cKDTree(V.gleich(c, 3)).query(V.gleich(w["p"], 2))[0] < 9]] if len(q) > 3]; z = nd.gaussian_filter1d(z, 2, mode="nearest"); w["steigung"] = 0. if w["bruecke"] or t[-1] < 12 else float(np.abs(np.diff(z) / np.diff(t)).max()); w["treppe"] = w["steigung"] > TREPPE and w["art"] == "gang"; w["hoehe"] = (float(z.min()), float(z.max()))
    return dict(name=name, wege=wege, bloecke=bloecke, plaetze=platz[len(s["plaetze"]):], r=B.r, bild=dict(im=im, frei=int((im & ~fest).sum() * 4)))


def anlegen(s, k):
    aus, ab = {}, {}
    for n, P in PLAN.items(): aus[n] = viertel(s, k, n, ab.get(P["kz"], 1)); BL.nutzen(s, aus[n]); HA.anlegen(s, aus[n], P["start"] + 200); ab[P["kz"]] = ab.get(P["kz"], 1) + len(aus[n]["wege"])
    return aus


def pruefen(s, k, e):
    """Zusammenhang, Bauplätze, Wasser, Blockgrößen, Löschwege."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from karte import innen
    fehler = []; n = len(e["wege"]); P = [V.gleich(w["netz"], 2) for w in e["wege"]]; alt = {w["id"]: w for w in k["verkehr"]["wege"]}; fest = [V.gleich(w["p"], 3) for w in s["wege"]] + [V.gleich(z, 3) for i in ("zubringer", "uferstrasse", "bergstrasse") for z in V._zuege(alt[i], ~alt[i]["tunnel"])] + [V.gleich(s["bau"]["einkauf"], 3)]; fl = [np.vstack([V.gleich(_zu(np.asarray(q["p"])), 2), np.asarray(q["p"]).mean(0)[None]]) for q in s["plaetze"] + e["plaetze"]] + [V.gleich(_zu(q["grund"]), 2) for q in s["bau"]["plaetze"]]
    alle = P + fest + fl; wer = np.repeat(np.arange(len(alle)), [len(p) for p in alle]); t = cKDTree(np.vstack(alle)); q = t.query_pairs(7, output_type="ndarray"); a, b = wer[q[:, 0]], wer[q[:, 1]]; m = (a != b); _, c = connected_components(coo_matrix((np.ones(m.sum()), (a[m], b[m])), shape=(len(alle),) * 2), directed=False); lose = [e["wege"][i]["nr"] for i in range(n) if c[i] != c[n + 1]]
    if lose: fehler.append(("nicht angeschlossen", lose))
    for w in e["wege"]:
        p = V.gleich(w["p"], 2)[1:-1]
        for o in s["bau"]["plaetze"]:
            if o["art"] != "platz" and not o["frei"] and len(p) and innen(_zu(o["grund"]), p[:, 0], p[:, 1]).any(): fehler.append((w["nr"], w["name"], "auf", o["name"]))
        d = cKDTree(V.gleich(s["fluss"], 5)).query(p)[0] if len(p) else np.array([99]); w["art"] != "haupt" and d.min() < 30 and fehler.append((w["nr"], "im Fluss"))
        if innen(s["see"], p[:, 0], p[:, 1]).any(): fehler.append((w["nr"], "im See"))
        if w["steigung"] > .16: fehler.append((w["nr"], "zu steil", round(w["steigung"], 2)))
    for b_ in e["bloecke"]:
        if b_["tief"] > PLAN[e["name"]].get("tief", 50): fehler.append(("Block zu weit vom Löschweg", b_["p"].mean(0).round().tolist(), round(b_["tief"])))
        if b_["ha"] > PLAN[e["name"]].get("gross", 1.1): fehler.append(("Block zu groß", b_["p"].mean(0).round().tolist(), round(b_["ha"], 2)))
    return fehler + BL.pruefen(e) + HA.pruefen(s, e)


def haeuser(s, e):
    """Wie viele Häuser und wie viel Nutzfläche passen an die Blockränder? Je Zone."""
    aus = {}
    for i, (n, *_, (b, t, g)) in enumerate(PLAN[e["name"]]["zonen"]):
        if BL.EINZEL.get(e["name"]) == i: h = sum(q["haus"] is not None for q in e["grund"]); aus[n] = dict(haeuser=h + len(e["hof"]), geschosse=g, nutzflaeche_ha=round((h * BL.EW_HAUS + len(e["hof"]) * BL.EW_HOF) * QM_KOPF / 1e4, 1), platz_ew=int(round(h * BL.EW_HAUS + len(e["hof"]) * BL.EW_HOF, -2))); continue
        if e["bauten"]:      # gezeichnete Häuser werden gezählt statt geschätzt
            H = HA.zonen(e, i); f = sum(h["l"] * h["b"] * h["g"] for h in H if not h["ufer"]); aus[n] = dict(haeuser=len(H), geschosse=round(float(np.mean([h["g"] for h in H])), 1), nutzflaeche_ha=round(f * NUTZ / 1e4, 1), platz_ew=int(round(f * NUTZ * WOHNEN[e["name"]] / QM_KOPF, -2))); continue
        a = sum(q["rand"] - q["uferrand"] for q in e["bloecke"] if q["zone"] == i and q["nutz"] in ("haus", "zeile")) * LOCKER.get(e["name"], BEBAUT) - sum(q["l"] * q["b"] for q in e["zeile"]) * (i == len(PLAN[e["name"]]["zonen"]) - 1); aus[n] = dict(haeuser=int(round(a / b / t, -1)), geschosse=g, nutzflaeche_ha=round(float(a) * g * NUTZ / 1e4, 1), platz_ew=int(round(float(a) * g * NUTZ * WOHNEN[e["name"]] * (i == 0 or e["name"] == "Altstadt") / QM_KOPF, -2)))
    if e["zeile"]: f = sum(q["l"] * q["b"] * q["g"] for q in e["zeile"]); aus["Edinburgher Häuser"] = dict(haeuser=len(e["zeile"]), geschosse=round(float(np.mean([q["g"] for q in e["zeile"]])), 1), nutzflaeche_ha=round(f * NUTZ / 1e4, 1), platz_ew=int(round(f * NUTZ * WOHNEN[e["name"]] / QM_KOPF, -2)))
    return aus


def werte(s, e):
    v = next(q for q in s["viertel"] if q["name"] == e["name"]); h = np.array([b["ha"] for b in e["bloecke"]]); km = lambda a: round(sum(w["laenge"] for w in e["wege"] if w["art"] == a) / 1000, 1); q = [w["p"] for w in e["wege"]]
    return dict(einwohner=v["ew"], haeuser=haeuser(s, e), gassen=len(e["wege"]), km=dict(haupt=km("haupt"), gasse=km("gasse"), gang=km("gang")), bloecke=len(h), block_ha_mittel=round(float(h.mean()), 2), block_ha=[round(float(x), 2) for x in np.percentile(h, (10, 50, 90))], bauland_ha=round(float(h.sum()), 1), gassen_ha=round(e["bild"]["frei"] / 1e4 - float(h.sum()), 1), ew_je_ha_block=round(v["ew"] / h.sum()), bruecken=sum(w["bruecke"] for w in e["wege"]), bachbruecken=sum(len(w["bach"]) > 0 for w in e["wege"]), treppen=sum(w["treppe"] for w in e["wege"]), plaetze=len(e["plaetze"]), **BL.werte(e), gezeichnet=HA.werte(e), tiefster_block_m=round(max(b["tief"] for b in e["bloecke"])))


# ---- Zeichnen ----
STRASSE, BLOCK = "#f7ecd2", PLAN["Altstadt"]["farbe"]
def wahr(s, _pf):
    """Gassen und Baublöcke in wahrer Größe."""
    o = []
    for e in s["gassen"].values():
        o.append(f'<g id="gassen-{e["name"].lower()}" stroke-linejoin="round" stroke-linecap="round"><!-- {len(e["bloecke"])} Baublöcke (Entwurf) --><path fill="{HA.HOF if e["bauten"] else PLAN[e["name"]]["farbe"]}" stroke="#7a4a3a" stroke-width=".8" d="{"".join(_pf(b["p"], True) for b in e["bloecke"])}"/><g fill="none" stroke="{STRASSE}">')
        for w in sorted(e["wege"], key=lambda w: w["b"]):
            d = _pf(w["netz"], tol=.15); o.append(f'<!-- {w["nr"]}{" " + w["name"] if w["name"] else ""}, {w["artname"]}, {w["b"]:g} m breit, {w["laenge"]:.0f} m (Entwurf) -->' + (f'<path d="{_pf(w["steg"])}" stroke="#3a3a3a" stroke-width="{w["b"] + 3:g}" stroke-linecap="butt"/>' if w["bruecke"] else "") + "".join(f'<path d="{_pf(q)}" stroke="#3a3a3a" stroke-width="{w["b"] + 3:g}" stroke-linecap="butt"/>' for q in w["bach"]) + f'<path d="{d}" stroke-width="{w["b"]:g}"/>')
        o.append(f'</g><g fill="{STRASSE}">' + "".join(f'<!-- {q["name"]} --><path d="{_pf(q["p"], True)}"/>' for q in e["plaetze"]) + "</g></g>")
    o.append(BL.wahr(s, _pf)); return "\n".join(o)


def stilzeile(name, z):
    """Baustil und Geschosse eines Viertels für das Viertelblatt."""
    from stadt import ko
    t, u = STIL[name]; g = [ko(q["geschosse"], 1 if q["geschosse"] % 1 else 0) for q in z["haeuser"].values()]; return f"Baustil: {t}." + (f" Geschosse im Mittel {' / '.join(g)}, üblich {u}." if u else "")


def blatt(k, name):
    """Ein Viertel groß, mit den Nummern aller Gassen, in den Koordinaten des Stadtplans."""
    from stadt import wahr as stadt, ko, _pf
    import bauplaetze as BP
    P = PLAN[name]; s = k["stadt"]; e = s["gassen"][name]; z = werte(s, e); x0, y0, x1, y1 = np.round(e["r"]).astype(int); x0 -= 60; x1 += 60; y0 -= 40; y1 += 40; mehr = max(0, 1500 - (x1 - x0)) // 2; x0 -= mehr; x1 += mehr; A = P.get("art", ART); wort = P["wort"]; titel = "Straßen und Gassen" if wort == "Gassen" else "Straßen"; b, h = x1 - x0, y1 - y0; fuss = max(480, 210 + 60 * -(-(4 + len(BL.zeichen(e)) + len(HA.zeichen(e))) // 2)); o = []; w = o.append
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {b} {h + fuss}" width="{b}" height="{h + fuss}" font-family="Helvetica,Arial,sans-serif" fill="#1a1a1a">\n<!-- Karte Bergsee · {name}, {titel} (Entwurf). 1 Einheit = 1 m, Norden oben, gleiche Koordinaten wie auf dem Stadtplan. Erzeugt von gassen.py. -->\n<clipPath id="blatt"><rect x="{x0}" y="{y0}" width="{b}" height="{h}"/></clipPath><rect x="{x0}" y="{y0}" width="{b}" height="{h + fuss}" fill="#f4f1ea"/><g clip-path="url(#blatt)"><path fill="#6fa6cf" d="{_pf(s["see"], True, 1)}"/>{stadt(k, feld=(x0, y0, x1, y1))}')
    alt = {a["id"]: a for a in k["verkehr"]["wege"]}; land = [(nr, z) for nr, i in (("L 1", "uferstrasse"), ("L 2", "bergstrasse"), ("L 3", "zubringer")) for z in V._zuege(alt[i], ~alt[i]["tunnel"])]
    for c, br in (("#4a4a4a", 18), ("#d9c48a", 2)): w(f'<!-- Landstraßen für Autos, offene Strecke --><path fill="none" stroke="{c}" stroke-width="{br}" d="{"".join(_pf(z) for _, z in land)}"/>')
    t = s["tunnel"]; w(f'<!-- Altstadttunnel --><path fill="none" stroke="#3b4a63" stroke-width="5" stroke-opacity=".55" stroke-dasharray="22 14" d="{_pf(t["p"])}{_pf(t["ast"])}"/>'); w('<g id="schrift" text-anchor="middle" paint-order="stroke" stroke="#fffdf6" stroke-linejoin="round">')
    for q in e["wege"]:
        p = q["p"]; L = V.strecke(p); haupt = q["art"] == "haupt"
        for f in {"Chorgasse": (.75,), "Rathausgasse": (.45,), "Mauergasse": (.2, .72), "Kirchgasse": (.4,), "Seegasse": (.2, .6), "Hafenstraße": (.2, .61), "Seehotelstraße": (.3,), "Kaufhausstraße": (.43,), "Arenastraße": (.22, .46, .62), "Passagenstraße": (.6,), "Theaterstraße": (.2,), "Theaterkirchstraße": (.27, .52), "Südliche Querstraße": (.25,), "Hofstraße": (.4,), "Ordensstraße": (.2, .62), "Gymnasiumstraße": (.25, .88), "Östlicher Parkweg": (.6,), "Untere Querstraße": (.25,), "Uferweg am Kloster": (.75,), "Nördliche Klosterstraße": (.35, .75), "Neugotische Straße": (.42,), "Kurze Oststraße": (.3,), "Ostkirchstraße": (.17, .68), "Gärtnereistraße": (.3,)}.get(q["name"], (.5,) if not haupt or L[-1] < 420 else (.22, .72)):
            m = [float(np.interp(L[-1] * f, L, p[:, i])) for i in (0, 1)]; a, c = ([float(np.interp(L[-1] * f + d, L, p[:, i])) for i in (0, 1)] for d in (-12, 12)); g = np.degrees(np.arctan2(c[1] - a[1], c[0] - a[0])); g = (g + 90) % 180 - 90
            w(f'<text transform="translate({m[0]:.1f} {m[1]:.1f}) rotate({g:.0f})" y="{5 if haupt else 2.5}" font-size="{15 if haupt else 7.5}" stroke-width="{4 if haupt else 1.8}"{" font-weight=" + chr(34) + "700" + chr(34) if haupt else ""}>{q["nr"]}{" " + q["name"] if haupt else ""}</text>')
    for q in s["wege"] + [dict(nr=nr, p=z) for nr, z in land]:
        p = V.gleich(q["p"], 10) if q["nr"][0] == "L" else q["p"]; d = (p[:, 0] > x0 + 60) & (p[:, 0] < x1 - 60) & (p[:, 1] > y0 + 60) & (p[:, 1] < y1 - 60)
        if d.sum() > 12: x, y = p[np.flatnonzero(d)[int(d.sum() * .42)]]; w(f'<text x="{x:.0f}" y="{y + 10:.0f}" font-size="30" stroke-width="7" font-weight="700" fill="#8f2f45">{q["nr"]}</text>')
    for q in s["bau"]["plaetze"]:
        if x0 < q["mitte"][0] < x1 and y0 < q["mitte"][1] < y1: 
            teile = q["name"].replace("&", "&amp;").replace(" und ", " und|").split("|") if len(q["name"]) > 20 and " und " in q["name"] else [q["name"].replace("&", "&amp;")]; n = len(teile)
            for i, z_ in enumerate(teile): w(f'<text x="{q["mitte"][0]:.0f}" y="{q["mitte"][1] + 6 + (i - (n - 1) / 2) * 19:.0f}" font-size="17" stroke-width="4" font-weight="700" fill="#3a2a22">{z_}</text>')
    for q in e["plaetze"]:
        if "Marktplatz" in q["name"]: w(f'<text x="{q["p"][:, 0].mean():.0f}" y="{q["p"][:, 1].mean() + 6:.0f}" font-size="17" stroke-width="4" font-weight="700" fill="#5a1620">Marktplatz</text>')
    for x, y, n in ((18110, 42846, "Domplatz"), (18180, 42762, "Kathedrale"), (17990, 42540, "Einkaufsstraße"), (18440, 43200, "Südplatz")) if name == "Altstadt" else (): w(f'<text x="{x}" y="{y}" font-size="17" stroke-width="4" font-weight="700" fill="#5a1620">{n}</text>')
    X, y = x0 + 50, y0 + h; w(f'</g></g><rect x="{x0 + 3}" y="{y0 + 3}" width="{b - 6}" height="{h - 6}" fill="none" stroke="#2a2622" stroke-width="6"/><g id="zeichenerklaerung"><text x="{X}" y="{y + 75}" font-size="62" font-weight="700">{name}, {titel}</text><text x="{X}" y="{y + 120}" font-size="28">Karte Bergsee, Entwurf. {z["gassen"]} {wort} mit {ko(sum(z["km"].values()))} km, {z["bloecke"]} Baublöcke. Alle Namen sind Arbeitsnamen.</text><text x="{X}" y="{y + 149}" font-size="25">{stilzeile(name, z)}</text>')
    for i, (f, d, t_) in enumerate([(STRASSE, min(18, max(3, np.mean(l))), f"{A[a][0]}, {ko(min(l), 1 if min(l) % 1 else 0)}{f' bis {ko(max(l), 1 if max(l) % 1 else 0)}' if max(l) > min(l) else ''} m") for a in A if (l := [w_["b"] for w_ in e["wege"] if w_["art"] == a])] + ([(P["farbe"], 26, "Baublock")] if not e["bauten"] else HA.zeichen(e) + [(HA.HOF, 26, "Höfe und Gärten hinter den Häusern")]) + BL.zeichen(e)): w(f'<g transform="translate({X + i % 2 * 620} {y + 180 + i // 2 * 60})"><path d="M0,0h90" stroke="{P["farbe"]}" stroke-width="30"/><path d="M0,0h90" stroke="{f}" stroke-width="{d}"/><text x="110" y="10" font-size="28">{t_}</text></g>')
    w("".join(f'<rect x="{x1 - 560 + i * 100}" y="{y + 30}" width="100" height="14" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="2"/>' for i in range(4)) + "".join(f'<text x="{x1 - 560 + i * 200}" y="{y + 74}" font-size="28" text-anchor="middle">{i * 200}{" m" if i == 2 else ""}</text>' for i in range(3)) + f'<path d="M{x1 - 80},{y + 110}l-22,14l22,-80l22,80z" fill="#2a2622"/><text x="{x1 - 80}" y="{y + 36}" font-size="32" font-weight="700" text-anchor="middle">N</text></g>\n</svg>'); return "\n".join(o)


def ansicht(s, _pf):
    """Für die 3D-Ansicht: Gassen nach Breite gebündelt, Blöcke, Ausschnitt des feinen Bildes."""
    E = list(s["gassen"].values()); r = np.array([e["r"] for e in E]); x0, y0, x1, y1 = *r[:, :2].min(0), *r[:, 2:].max(0); je = {}
    for e in E:
        for w in e["wege"]: je.setdefault(w["b"], []).append(_pf(w["netz"]))
    return dict(r=[float(x0), float(y0), float(x1 - x0), float(y1 - y0)], linien=[["#e6d8b8", b, "".join(d)] for b, d in sorted(je.items())], bloecke="".join(_pf(b["p"], True, .5) for e in E for b in e["bloecke"]), plaetze="".join(_pf(q["p"], True) for e in E for q in e["plaetze"]))


def bruecken(s):
    """Die Brücken der Gassen mit Höhen: vom Ufer 15 m davor bis 15 m dahinter, über dem Wasser mindestens 3,6 m frei."""
    import gelaende as G
    aus = []
    for w in (w for e in s["gassen"].values() for w in e["wege"] if w["bruecke"]):
        p = V.gleich(w["p"], 3); d = np.flatnonzero(cKDTree(w["steg"]).query(p)[0] < 15); p = p[d[0]:d[-1] + 1]; z = s["hoehe"](p); t = np.linspace(0, 1, len(p)); z = np.maximum(z[0] + (z[-1] - z[0]) * t, G.SEE + 3.6) + .2; auf = cKDTree(w["steg"]).query(p)[0] < 1.6; aus.append(dict(p=p, z=z, bruecke=auf, breite=w["b"]))
    return aus


def nummern(k): return [[w["nr"], w["name"], *np.round(w["p"][len(w["p"]) // 2]).astype(int).tolist()] for e in k["stadt"]["gassen"].values() for w in e["wege"] if w["art"] == "haupt"]
