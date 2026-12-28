#!/usr/bin/env python3
"""Stichwortnotizen der Organisationen (Firbrook).

Liest die Angaben je Organisation aus ORGS, prüft jedes Stichwort wörtlich
gegen seinen Band (Fettdruck entfernt), sammelt die Personen aus personen.json
und schreibt die Notizen nach Stichworte/Organisationen/ (Vereine nach
Stichworte/Vereine und Ligen/). Stichworte stehen entweder wörtlich im
Hauptband oder als (Band, Text). Hat eine Organisation keinen eigenen Band,
sucht `suche` (regulärer Ausdruck) die Fundstellen in allen Bänden.
Notizen mit dem Tag `handgepflegt` werden nicht überschrieben.
Aufruf: python3 organisationen_notizen.py   (nach personen.py)
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
sys.path.insert(0, HIER)
from orgregeln import orgs_von
VEREINE = {'Firbrook Athletic 1900', 'Firbrook HK', 'Candlewick HC', 'Kilbrannan Rovers', 'IK Skarvik'}  # Ordner „Vereine und Ligen“

# typ, aliases, Bände (erster = Hauptband), Kurz, Stichworte (wörtlich im Hauptband), Verbunden mit
ORGS = [
 dict(name='Freiwillige Feuerwehr der Stadt', typ='organisation', art='Feuerwehr',
  aliases=['Feuerwehr', 'Stadtwehr', 'Florian Firbrook'],
  baende=['Organisationsband_Feuerwehr', 'Personenband_Feuerwehr', 'Fuhrparkdokument_Feuerwehr', 'Dienstgebaeudebuch_Feuerwache'],
  zeit='gegründet 1862',
  kurz='Rein ehrenamtliche Freiwillige Feuerwehr mit zwei Wachen, ohne Hauptamtliche; Träger ist die Stadt.',
  stichworte=['Die Stadt hat keine Berufsfeuerwehr, sondern eine rein ehrenamtliche Freiwillige Feuerwehr mit zwei Wachen, ohne Hauptamtliche',
   'Drehleiter, Rüstwagen mit Kran, Wechselladersystem mit elf Abrollbehältern und Boot',
   'Hauptwache in Kirchacker am Aubry-Ring', 'Wache Nordwest an der Südseite des Aubry-Rings',
   'rund 117 Aktive (Hauptwache 99, Wache Nordwest 18)',
   'Jugendfeuerwehr mit 25 Jugendlichen, Kinderfeuerwehr mit 15 Kindern und Ehrenabteilung mit rund 30 Mitgliedern',
   'Wehrleiterin Ivy Cormier, Stellvertreter Rhys Okafor', '„Florian Firbrook“'],
  verbunden=['Stadtverwaltung Firbrook', 'Rettungsdienst der Stadt', 'Kirchacker', 'Klosterbrunn', 'Ivy Cormier', 'Rhys Okafor']),
 dict(name='Rettungsdienst der Stadt', typ='organisation', art='Rettungsdienst',
  aliases=['Rettungsdienst', 'Malteser', 'Johannes Firbrook'],
  baende=['Organisationsband_Rettungsdienst', 'Fuhrparkdokument_Rettungsdienst'],
  zeit='Malteser im Tal seit der Jahrtausendwende',
  kurz='Öffentlicher Rettungsdienst des Tals; Träger ist die Stadt, durchgeführt von den Maltesern.',
  stichworte=['Durchgeführt wird er von den Maltesern, die die Stadt beauftragt',
   'fünf RTW am Tag, ein eigenes Medical Intervention Car und in jedem Dorf ein Notfallkrankenwagen',
   'Rettungswache am Krankenhaus in Klosterbrunn', 'Hilfsfrist', '15 Minuten nach Landesrecht',
   'rund 95 Vollzeitstellen hauptberuflich', '18 Ehrenamtliche in den Schnelleinsatzgruppen',
   'Leitung Rettungsdienst Gwendolyn Harcourt', 'Ärztliche Leitung Rettungsdienst Dr. Corinne Lafrance',
   '„Johannes Firbrook“'],
  verbunden=['Stadtverwaltung Firbrook', 'Freiwillige Feuerwehr der Stadt', 'Klosterbrunn', 'Glenhaven', 'Neelville', 'Candlewick', 'Gwendolyn Harcourt', 'Dr. Corinne Lafrance']),
 dict(name='Stadtverwaltung Firbrook', typ='organisation', art='Verwaltung',
  aliases=['Stadtverwaltung', 'Stadt Firbrook', 'Stadtrat', 'Rathaus'],
  baende=['Organisationsband_Stadtverwaltung'],
  zeit='Stadtrecht 1203, gewählter Rat 1848',
  kurz='Verwaltung der eigenständigen Stadt, über der kein Kreis steht; führt auch die Verwaltungsgeschäfte von Glenhaven, Neelville und Candlewick.',
  stichworte=['Firbrook ist eine eigenständige Stadt; über ihr steht kein Kreis',
   'Organe sind der Stadtrat und die hauptamtliche Bürgermeisterin',
   'Rathaus am Nordbogen des Hauptplatzes (ST-08)', 'Bürgerbüro daneben, durch den gedeckten Gang verbunden (ST-14)',
   '344 Stellen in der Kernverwaltung', 'Gästebeitrag (Kurtaxe)',
   '1203 Stadtrecht mit eigenem Rat und Siegel', 'Davina Ó Néill (*1982), Bürgermeisterin'],
  verbunden=['Neustadt', 'Glenhaven', 'Neelville', 'Candlewick', 'Freiwillige Feuerwehr der Stadt', 'Firbrooker Verkehrsbetriebe', 'Davina Ó Néill']),
 dict(name='Firbrooker Verkehrsbetriebe', typ='organisation', art='Unternehmen',
  aliases=['FVB', 'Verkehrsbetriebe'],
  baende=['Themenband_Nahverkehr'],
  zeit='',
  kurz='Stadteigenes Unternehmen für Straßenbahn, Bus, Bahn und Seilbahn.',
  stichworte=['Die Firbrooker Verkehrsbetriebe (FVB) sind ein stadteigenes Unternehmen',
   'Sie fahren Straßenbahn, Bus, Bahn und Seilbahn', 'Ca. 329 Beschäftigte',
   'Straßenbahn-Betriebshof an der Isabeaustraße außerhalb der bebauten Stadt',
   'Kundencenter im Bahnhof', 'Ersatzteile für die DÜWAG-Wagen werden zum Teil selbst gefertigt'],
  verbunden=['Stadtverwaltung Firbrook', 'Seonaid Whitaker']),
 dict(name='Firbrook Athletic 1900', typ='organisation', art='Verein',
  aliases=['Firbrook Athletic', 'die Eisenbahner', 'Athletic'],
  baende=['Vereinsbuch_Fussball', 'Ligenband'],
  zeit='gegründet 1900',
  kurz='Fußballverein der Stadt in der National Football League (NFL).',
  stichworte=['die Eisenbahner', '1900 von Ruairidh MacLachlan', 'National Football League (NFL), geschlossene Liga',
   'Stadion am Ostrand von Kirchacker, rund 37.700 Plätze (ST-41), Maletstraße 2',
   'Rot #bb0000, Grau #666666, Schwarz #000000, Dunkelrot #70071c, Leuchtrot #ed0404',
   '„Dìleas gu Bràth“ (gälisch: „Treu für immer“)', 'rund 9.000',
   'Präsidentin Mhairi McKinnon; Vorstandsvorsitzender der AG Alexandre Beaulieu'],
  verbunden=['Kirchacker', 'Ruairidh MacLachlan', 'Mhairi McKinnon', 'Kilbrannan Rovers', 'Ronald Baird', 'Donald Crawford', 'Alasdair Napier', 'Henrik Strand']),
 dict(name='Firbrook HK', typ='organisation', art='Verein',
  aliases=['Firbrook Håndboldklub', 'Fischerwiek Håndboldklub', 'die Nordlichter', 'FHK'],
  baende=['Vereinsbuch_Handball', 'Ligenband'],
  zeit='gegründet 1931',
  kurz='Handballverein aus der Fischerwiek; die Frauen sind ein Spitzenteam der obersten Liga.',
  stichworte=['nordisch, aus der Fischerwiek', 'Blau #0038a8, Rot #ce1126, Weiß #ffffff, Orange #ff4c00, Anthrazit #2e2e2e',
   'Arena (ST-35), gemeinsam mit dem Eishockeyverein', '„die Nordlichter“', 'rund 2.500',
   '1931 von der Sportlehrerin Astrid Momsen als Fischerwiek Håndboldklub, im Gasthaus Zum Netz',
   'Vorsitzende Bente Kjeldsen; Geschäftsführer der Spielbetriebs-GmbH Kjell Sandberg'],
  verbunden=['Fischerwiek', 'Astrid Momsen', 'Bente Kjeldsen', 'IK Skarvik']),
 dict(name='Candlewick HC', typ='organisation', art='Verein',
  aliases=['Candlewick Ospreys', 'Ospreys'],
  baende=['Vereinsbuch_Eishockey', 'Ligenband'],
  zeit='gegründet 1913',
  kurz='Eishockeyverein der Stadt, Mannschaft Candlewick Ospreys; gegründet von früheren Bergleuten aus Candlewick.',
  stichworte=['1913 in Firbrook von früheren Bergleuten aus Candlewick, benannt nach dem Dorf, das sie verlassen hatten',
   'Violett #241773, Altgold #9e7c0c, Blau #003594, Schwarz #000000, Gelb #ffd100',
   'Arena (ST-35), gemeinsam mit dem Firbrook HK', 'rund 4.000',
   'Präsident Malcolm Tremblay; Vorstand der AG Kristian Holmqvist (Sport) und Nadine Boucher (Finanzen) (Kapitel 6)'],
  verbunden=['Candlewick', 'Glenhaven', 'Malcolm Tremblay', 'Kelsey Marchand', 'Jordan Leclair', 'Mettenschicht', 'Firbrook HK', 'Lorne Chisholm', 'Réjean Thibodeau', 'Bjarne Ekholm']),
 dict(name='Kilbrannan Rovers', typ='organisation', art='Verein',
  aliases=[],
  baende=['Ligenband', 'Vereinsbuch_Fussball'],
  zeit='gegründet 1904',
  kurz='Fußballverein aus Kilbrannan in der NFL; Gründungsmitglied der Liga und Derby-Rivale von Firbrook Athletic.',
  stichworte=['Kilbrannan, Nachbarstadt in den Bergen', 'Grün #1b5e20, Weiß #ffffff', 'Gründungsmitglied der NFL 1976/77, Highland Conference',
   '„Derby der Pässe“ gegen Firbrook Athletic, erstes Spiel 1904', 'Frauen in der WFC'],
  verbunden=['Firbrook Athletic 1900']),
 dict(name='IK Skarvik', typ='organisation', art='Verein',
  aliases=[],
  baende=['Ligenband', 'Vereinsbuch_Handball'],
  zeit='',
  kurz='Handballverein aus Skarvik in der NHL; bei den Frauen der große Rivale des Firbrook HK.',
  stichworte=['Skarvik, Stadt des Fußballvereins IF Skarvik', 'Smaragdgrün #0a6b3c, Gold #f2c200', 'Conference Nord der NHL',
   '„Nordduell“ gegen den Firbrook HK', 'Frauen: 9 Meistertitel, Rekordsieger im Pokal (8)'],
  verbunden=['Firbrook HK']),
 # --- ab hier: Organisationen ohne eigenen Band; Stichworte als (Band, Text), Fundstellen per Suche ---
 dict(name='Polizeiinspektion', art='Polizei', ordner='Organisationen', nummer='ST-37',
  aliases=['Polizei', 'Stadtwache'], baende=['Viertelband_Unterstadt', 'Gebaeudefuehrer', 'Stadtbuch'],
  zeit='Stadtwache seit 1848, Amtshaus 1891',
  kurz='Polizei der Stadt und der Dörfer im Amtshaus an der Ategnatastraße in der Unterstadt; ein eigener Organisationsband ist vorgemerkt.',
  stichworte=[('Gebaeudefuehrer', 'Nach der Abdankung des Fürsten stellt die Stadt eine eigene Wache auf, zuerst im Rathaus'),
   ('Gebaeudefuehrer', 'Kommandant Clermont Mostyn bekommt ein eigenes Haus an der Ategnatastraße, mit Hof und Ställen'),
   ('Viertelband_Unterstadt', 'das Amtshaus von 1891 aus grauem Kalkstein, mit Uhr und Wappen im Giebel und der blauen Laterne über der Tür, die die ganze Nacht brennt'),
   ('Viertelband_Unterstadt', 'Ategnatastraße 2'),
   ('Gebaeudefuehrer', 'die Ställe im Hof sind die Fahrzeughalle'),
   ('Viertelband_Unterstadt', 'Wach- und Streifendienst rund um die Uhr in fünf Schichten, dazu Kriminalpolizei und Verwaltung; zuständig für Stadt und Dörfer mit zusammen über 40.000 Einwohnern und vielen Gästen'),
   ('Organisationsband_Stadtverwaltung', 'nachts übernimmt die Polizei, was tags der Vollzugsdienst tut')],
  suche=r'Polizei', verbunden=['Unterstadt', 'Stadtverwaltung Firbrook', 'Clermont Mostyn']),
 dict(name='Glenhaven Ring GmbH', art='Betrieb', ordner='Organisationen',
  aliases=['Glenhaven Ring', 'Circuit Isabeau Fitz-Néel', 'Glenhaven Ring – Circuit Isabeau Fitz-Néel'], baende=['Organisationsband_Rennstrecke', 'Bauwerksbuch_Rennstrecke', 'Ortsband_Glenhaven'],
  zeit='gegründet 1971',
  kurz='Betreibt die Rennstrecke mit Strecke, Veranstaltungen, Hotel und Restaurant im Clubhaus; Gesellschafter sind Automobilclub Salzpass, Stadt, Ortsgemeinde Glenhaven und die Höfe des Kessels.',
  stichworte=[('Organisationsband_Rennstrecke', 'Gesellschaft **1971** mit dem Vergleich zwischen Stadt, Club und Dorf'),
   ('Organisationsband_Rennstrecke', 'Geschäftsführerin **Jenna Maddox** (49)')],
  suche=r'Glenhaven Ring', verbunden=['Rennstrecke mit ihren Bauten (Tal)', 'Glenhaven', 'Jenna Maddox', 'Vito McGrath']),
 dict(name='Bergwacht', art='Rettung', ordner='Organisationen',
  aliases=[], baende=['Geschichtsbuch', 'Stadtbuch', 'Organisationsband_Rettungsdienst'],
  zeit='gegründet 1951',
  kurz='Eigene Organisation für die Rettung im Gebirge, gegründet nach dem Lawinenwinter 1951; Band und Standort sind offen.',
  stichworte=[('Geschichtsbuch', 'Der Bergführer Rory MacAskill zieht mit Freiwilligen, Sonden und Schaufeln von Hang zu Hang und holt in diesem Winter dreiundzwanzig Menschen lebend aus dem Schnee'),
   ('Geschichtsbuch', 'Im Frühjahr gründet er mit ihnen die Bergwacht'),
   ('Gebaeudefuehrer', 'Rory MacAskill und die neue Bergwacht bauen zwei Schutzhütten aus Stein mit Winterraum'),
   ('Stadtbuch', 'seit dem Lawinenwinter 1951; Rettung im Gebirge, auf Almen, Pisten und an den Pässen'),
   ('Organisationsband_Rettungsdienst', 'Im Gelände abseits der Straße rettet die Bergwacht und übergibt die Patienten am nächsten mit dem Fahrzeug erreichbaren Punkt an den Rettungsdienst'),
   ('Geschichtsbuch', 'Alastair MacGlashan, der Leiter der Bergwacht, versorgt es mit seinen Leuten zu Fuß und mit dem Hubschrauber mit Brot, Medikamenten und Heizöl')],
  suche=r'Bergwacht', verbunden=['Rory MacAskill', 'Alastair MacGlashan', 'Rettungsdienst der Stadt', 'Freiwillige Feuerwehr der Stadt', 'Glenhaven']),
 dict(name='Freiwillige Feuerwehr Glenhaven', art='Feuerwehr', ordner='Organisationen',
  aliases=['Dorfwehr Glenhaven'], baende=['Ortsband_Glenhaven', 'Fuhrparkdokument_Feuerwehr'], zeit='',
  kurz='Eigene Freiwillige Feuerwehr des Dorfs Glenhaven.',
  stichworte=[('Ortsband_Glenhaven', 'eigene Freiwillige Feuerwehr mit eigenem Feuerwehrhaus (GF DK-04)'),
   ('Ortsband_Glenhaven', 'rund 26; viel für 480 Einwohner'),
   ('Ortsband_Glenhaven', 'Wehrführer Duncan Rideout (46), Stellvertreterin Kendra Penney (33), Gerätewart Wade Coombs (52)'),
   ('Ortsband_Glenhaven', 'jeden zweiten Mittwoch ab 19:30 im Feuerwehrhaus'),
   ('Ortsband_Glenhaven', 'StLF 20/25'), ('Ortsband_Glenhaven', 'TLF 3000-V')],
  suche={'Ortsband_Glenhaven': r'Wehr|Feuerwehrhaus', 'Organisationsband_Feuerwehr': r'Glenhaven', 'Fuhrparkdokument_Feuerwehr': r'Glenhaven', 'Gebaeudefuehrer': r'DK-04'},
  verbunden=['Glenhaven', 'Freiwillige Feuerwehr der Stadt']),
 dict(name='Freiwillige Feuerwehr Neelville', art='Feuerwehr', ordner='Organisationen',
  aliases=['Dorfwehr Neelville'], baende=['Ortsband_Neelville', 'Fuhrparkdokument_Feuerwehr'], zeit='gegründet nach dem Brand von 1755',
  kurz='Eigene Freiwillige Feuerwehr des Dorfs Neelville.',
  stichworte=[('Ortsband_Neelville', 'eigene Freiwillige Feuerwehr mit eigenem Feuerwehrhaus am Anger (GF DV-04), gegründet nach dem Brand von 1755'),
   ('Ortsband_Neelville', 'rund 24; im Alltag rückt das LF mit einer Staffel aus'),
   ('Ortsband_Neelville', 'Wehrführer Leif Ohrt (58), Stellvertreterin Freya Wiese (35), Gerätewart Lars Detlefsen (47)'),
   ('Ortsband_Neelville', 'jeden zweiten Montag ab 19:30 im Feuerwehrhaus'), ('Ortsband_Neelville', 'LF 16-TS')],
  suche={'Ortsband_Neelville': r'Wehr|Feuerwehrhaus', 'Organisationsband_Feuerwehr': r'Neelville', 'Fuhrparkdokument_Feuerwehr': r'Neelville', 'Gebaeudefuehrer': r'DV-04'},
  verbunden=['Neelville', 'Freiwillige Feuerwehr der Stadt']),
 dict(name='Freiwillige Feuerwehr Candlewick', art='Feuerwehr', ordner='Organisationen',
  aliases=['Dorfwehr Candlewick'], baende=['Ortsband_Candlewick', 'Fuhrparkdokument_Feuerwehr'], zeit='Feuerwehrhaus von 1893',
  kurz='Eigene Freiwillige Feuerwehr des Dorfs Candlewick.',
  stichworte=[('Ortsband_Candlewick', 'eigene Freiwillige Feuerwehr im Feuerwehrhaus aus gelbem Backstein von 1893 an der Main Street (GF BS-05)'),
   ('Ortsband_Candlewick', 'das TLF fasst höchstens 1/2; die übrigen Aktiven rücken zu Fuß nach'),
   ('Ortsband_Candlewick', 'Wehrführer Callum Strachan (52), Stellvertreterin Mairi Lowther (38), Gerätewart Garth Moffat (61)'),
   ('Ortsband_Candlewick', 'jeden zweiten Donnerstag ab 19:30 im Feuerwehrhaus'), ('Ortsband_Candlewick', 'TLF 4000'),
   ('Ortsband_Candlewick', 'einen Einsatzplan für den Stollen')],
  suche={'Ortsband_Candlewick': r'Wehr|Feuerwehrhaus', 'Organisationsband_Feuerwehr': r'Candlewick', 'Fuhrparkdokument_Feuerwehr': r'Candlewick', 'Gebaeudefuehrer': r'BS-05'},
  verbunden=['Candlewick', 'Freiwillige Feuerwehr der Stadt', 'Freiwillige Feuerwehr Glenhaven']),
 dict(name='Abtei St. Johannes', art='Kloster', ordner='Organisationen', nummer='ST-30',
  aliases=['Kloster', 'Abtei', 'Abtei St. Johannes im Tal', 'Konvent'], baende=['Bauwerksbuch_Kloster', 'Gebaeudefuehrer', 'Geschichtsbuch'],
  zeit='am Mühlkanal seit 1096–1130',
  kurz='Benediktinerabtei in Klosterbrunn mit rund 60 Mönchen; Bau und Gelände stehen im Bauwerksbuch Kloster.',
  stichworte=[('Bauwerksbuch_Kloster', 'Abtei St. Johannes im Tal, nach ihrem Patron Johannes dem Täufer'),
   ('Bauwerksbuch_Kloster', 'Kloster eines Konvents von rund 60 Mönchen; Kirche zugleich Kirche von Klosterbrunn; Isla-Hochschule für Theologie; Gästehaus; Besucherzentrum mit Laden und Café'),
   ('Bauwerksbuch_Kloster', 'Rund 60 Mönche leben hier nach der Regel des heiligen Benedikt, geleitet vom Abt; heute ist es Abt Ciarán'),
   ('Bauwerksbuch_Kloster', 'Abt Ilbert, einer der Überlebenden, erklärt den Hang zum Ort für Einsiedler, nicht für ein Kloster, und baut das Kloster am Mühlkanal neu, romanisch'),
   ('Bauwerksbuch_Kloster', 'Abt Étienne lässt sie Stück für Stück durch die heutige ersetzen, in englischer Spätgotik'),
   ('Organisationsband_Stadtverwaltung', 'der Friedhof auf dem Klostergelände gehört allein dem Kloster')],
  suche=r'Abtei|Konvent|\bAbt\b', verbunden=['Klosterbrunn', 'Isla-Hochschule', 'Orden des heiligen Johannes', 'Abt Ciarán', 'Abt Ilbert', 'Abt Étienne']),
 dict(name='Orden des heiligen Johannes', name_offen=True, art='Ritterorden', ordner='Organisationen',
  aliases=['Ordensritter', 'Kommende', 'Ordensbrüder'], baende=['Geschichtsbuch'], zeit='um 1170–1811',
  kurz='Ritterorden, der um 1170 Hospiz und Kommende im Tal gründete und 1811 das Tal verließ.',
  stichworte=[('Geschichtsbuch', 'ein Ritter des Ordens des heiligen Johannes, der Pilger und Kranke pflegt und schützt'),
   ('Geschichtsbuch', 'gründet er am Salzpass ein Hospiz für Pilger, Säumer und Kranke'),
   ('Geschichtsbuch', 'die weißen Kreuze auf rotem Grund vor der Brust'),
   ('Geschichtsbuch', 'die Ordensritter pflegen die Verwundeten aller Seiten'),
   ('Geschichtsbuch', 'die Ordensritter vermitteln den Frieden, der Zoll geht zur Hälfte an die Stadt'),
   ('Geschichtsbuch', 'Im Jahr 1811 hebt er die Kommende des Ordens auf'),
   ('Geschichtsbuch', 'Nach über sechshundert Jahren verlassen die letzten Ordensritter das Tal')],
  suche=r'Ordensritter|Ordensbr|Kommende|Komtur', verbunden=['Bruder Baudri', 'Herluin', 'Florent', 'Abtei St. Johannes']),
 dict(name="Bistum Allt a' Ghiuthais", art='Kirche', ordner='Organisationen',
  aliases=['Bistum', 'Domkapitel', 'Bischof'], baende=['Bauwerksbuch_Kathedrale', 'Geschichtsbuch'], zeit='seit um 1240',
  kurz='Bistum des Tals mit der Kathedrale St. Nikolaus als Bischofskirche.',
  stichworte=[('Geschichtsbuch', 'Um 1240 kommt er als Bischof zurück'),
   ('Bauwerksbuch_Kathedrale', 'vertreten durch das Domkapitel'),
   ('Bauwerksbuch_Kathedrale', 'Das Bistumswappen ist gespalten'),
   ('Bauwerksbuch_Kathedrale', 'Domkapitel, Dompropst, Domorganist, Domkapellmeister, Küster, Dombauhütte mit Steinmetzen'),
   ('Bauwerksbuch_Kathedrale', 'Bischöfe tragen keinen Familiennamen'),
   ('Bauwerksbuch_Kathedrale', 'Camulogenos, der erste Bischof, legt mit Iantumara den Grundstein')],
  suche=r'Bistum|Domkapitel|Bischof', verbunden=['Kathedrale St. Nikolaus (Neustadt)', 'Bischof Camulogenos', 'Abtei St. Johannes']),
 dict(name='Isla-Hochschule', art='Hochschule', ordner='Organisationen', nummer='ST-30',
  aliases=['Hochschule', 'Isla-Hochschule für Theologie'], baende=['Bauwerksbuch_Kloster', 'Viertelband_Klosterbrunn'], zeit='gegründet 1923',
  kurz='Hochschule für Theologie der Abtei St. Johannes in Klosterbrunn.',
  stichworte=[('Bauwerksbuch_Kloster', 'Die Isla-Hochschule für Theologie liegt in der Nordwestecke des Bezirks an der Straße'),
   ('Bauwerksbuch_Kloster', 'Abt Aodh gründete sie 1923 aus der Klosterschule und gab ihr den Namen der Isla, die dort 1763 die Mädchen unterrichtete'),
   ('Bauwerksbuch_Kloster', 'College-Hof in englischer Spätgotik und Tudor gebaut'),
   ('Bauwerksbuch_Kloster', 'Zwei Wappenschilde zeigen ein goldenes Kreuz auf Blau und ein offenes Buch auf Rot, also Glaube und Wissen'),
   ('Viertelband_Klosterbrunn', 'rund 40: Dozentinnen und Dozenten, Bibliothek, Verwaltung'),
   ('Viertelband_Klosterbrunn', 'rund 40–60 im Wohnheim am Kloster')],
  suche=r'Isla-Hochschule', verbunden=['Abtei St. Johannes', 'Klosterbrunn', 'Abt Aodh', 'Isla']),
 dict(name='Agatha-MacCorquodale-Schulen', art='Schule', ordner='Organisationen', nummer='ST-27',
  aliases=['die MacCorquodale', 'Schulzentrum', 'MacCorquodale-Gymnasium', 'MacCorquodale-Realschule', 'Grundschule Fischerwiek'],
  baende=['Viertelband_Fischerwiek', 'Gebaeudefuehrer'], zeit='Schulpalast 1912, Grundschule 1928',
  kurz='Schulzentrum der Stadt in der Fischerwiek mit Gymnasium, Realschule und Grundschule.',
  stichworte=[('Viertelband_Fischerwiek', 'MacCorquodale-Gymnasium und MacCorquodale-Realschule für die ganze Stadt und die Dörfer und die Grundschule Fischerwiek'),
   ('Viertelband_Fischerwiek', 'Direktorin Agatha MacCorquodale setzt im Rat ein Gymnasium und eine Realschule für Jungen und Mädchen durch'),
   ('Viertelband_Fischerwiek', '1912 ist der Schulpalast aus Backstein fertig, 1928 kommt die Grundschule dazu, 1974 die Dreifeldhalle'),
   ('Viertelband_Fischerwiek', 'Rund 2.850 Schülerinnen und Schüler und rund 200 Lehrkräfte in vier Bauten an einem Ort'),
   ('Viertelband_Fischerwiek', 'Sveinssonstraße 7')],
  suche=r'MacCorquodale|Schulzentrum', verbunden=['Fischerwiek', 'Agatha MacCorquodale', 'Stadtverwaltung Firbrook']),
 dict(name='Stadtwerke', art='Unternehmen', ordner='Organisationen',
  aliases=['Bauhof', 'Müllabfuhr', 'Stadtwerke mit Bauhof'], baende=['Organisationsband_Stadtwerke', 'Fuhrparkdokument_Stadtwerke', 'Stadtbuch', 'Viertelband_Kirchacker', 'Buch_der_Menschen_Firbrook'], zeit='',
  kurz='Stadtwerke Firbrook GmbH, ganz im Besitz der Stadt: Strom, Wärme, Wasser, Abfall, Abwasser und Bauhof für das ganze Tal, gegründet 1868.',
  stichworte=[('Organisationsband_Stadtwerke', 'Stadtwerke Firbrook GmbH'), ('Organisationsband_Stadtwerke', 'Gwenaëlle McCarthy'), ('Organisationsband_Stadtwerke', '223 Stellen'), ('Organisationsband_Stadtwerke', '53 Fahrzeuge'), ('Organisationsband_Stadtwerke', 'Lawinendienst des Bauhofs'), ('Organisationsband_Stadtwerke', 'Netzleitstelle im Heizkraftwerk'), ('Stadtbuch', 'Stadtwerke mit Wasser, Strom und Fernwärme (Themenband Infrastruktur, vorgemerkt)'),
   ('Stadtbuch', 'Träger von allem sind die Stadtwerke'),
   ('Stadtbuch', 'Müllabfuhr der Stadtwerke, Wertstoffhof an der Sveinssonstraße'),
   ('Viertelband_Kirchacker', 'deren Betriebshof vor dem Stadtrand an der Isabeaustraße liegt'),
   ('Viertelband_Kirchacker', 'Am Betriebshof 4'),
   ('Themenband_Nahverkehr', 'von denen sie den Strom für Bahnen, Busse und Seilbahn beziehen')],
  suche=r'Stadtwerk|Bauhof', verbunden=['Stadtverwaltung Firbrook', 'Firbrooker Verkehrsbetriebe', 'Kirchacker', 'Gwenaëlle McCarthy', 'Lars Krismes', 'Barnabas Maguire', 'Freiwillige Feuerwehr der Stadt', 'Rettungsdienst der Stadt', 'Polizeiinspektion', 'Glenhaven', 'Neelville', 'Candlewick']),
]


def plain(t):
    return re.sub(r'\s*\*\([^)]*\)\*', '', t).replace('**', '') if False else t.replace('**', '').replace('*(Entwurf)*', '').replace('*(offen)*', '')


def clean(h):
    h = re.sub(r'\s*\*\((?:Entwurf|offen)\)\*', '', h)
    return h.replace('**', '').replace('*', '').strip()


_cache = {}
def text(b):
    if b not in _cache:
        p = os.path.join(BAND, b + '.md')
        if not os.path.exists(p): p = os.path.join(ERZ, b + '.md')
        _cache[b] = open(p, encoding='utf-8').read()
    return _cache[b]


def kapitel(b):
    return [clean(z.lstrip('#')) for z in text(b).split('\n') if z.startswith('## ') and not z.startswith('## Gliederung')]


def treffer(muster, nur=None):
    """Band -> Liste der Überschriften (## oder ###), unter denen das Muster vorkommt.
    muster ist ein regulärer Ausdruck oder ein dict Band -> Ausdruck."""
    if isinstance(muster, dict):
        nur = list(muster)
    out = {}
    for f in sorted(os.listdir(BAND) + (sorted(os.listdir(ERZ)) if os.path.isdir(ERZ) else [])):
        b = f[:-3]
        if not f.endswith('.md') or (nur and b not in nur) or b.startswith('Namensregister'):
            continue
        h = None; hs = []
        for z in text(b).split('\n'):
            m = muster[b] if isinstance(muster, dict) else muster
            if re.match(r'^#{2,3} ', z):
                h = clean(z.lstrip('#'))
                if re.search(m, z) and h not in hs: hs.append(h)
                continue
            if h and re.search(m, z) and h not in hs:
                hs.append(h)
        if hs:
            out[b] = hs
    return out


def main():
    P = json.load(open(os.path.join(HIER, 'personen.json'), encoding='utf-8'))
    global GEB
    bj = os.path.join(HIER, 'bauwerke.json')
    GEB = json.load(open(bj, encoding='utf-8')) if os.path.exists(bj) else {}
    fehler = 0
    for o in ORGS:
        ordner = 'Vereine und Ligen' if o['name'] in VEREINE else 'Organisationen'
        ziel = os.path.join(STICH, ordner); os.makedirs(ziel, exist_ok=True)
        stw = []
        for s in o['stichworte']:
            b, s = s if isinstance(s, tuple) else (o['baende'][0], s)
            if s not in plain(text(b)):
                print('FEHLT im Band:', o['name'], '|', b, '|', s); fehler += 1
            stw.append(s)
        pers = {}
        for p in P:
            if o['name'] in orgs_von(p):
                pers.setdefault(p['name'], p)
        pfad = os.path.join(ziel, o['name'] + '.md')
        if os.path.exists(pfad) and 'handgepflegt' in open(pfad, encoding='utf-8').read().split('---')[1]:
            print('übersprungen (handgepflegt):', o['name']); continue
        quellen = list(o['baende'])
        fund = treffer(o['suche'], o.get('nur')) if o.get('suche') else {}
        for b in fund:
            if b not in quellen: quellen.append(b)
        fm = ['---', 'typ: organisation', 'welt: "[[Firbrook]]"',
              'aliases: ' + json.dumps(o['aliases'], ensure_ascii=False),
              'art: ' + o['art'],
              *(['nummer: ' + o['nummer']] if o.get('nummer') else []),
              *(['zeit: "' + o['zeit'] + '"'] if o['zeit'] else []),
              'quelle: ' + json.dumps(o['baende'], ensure_ascii=False),
              'tags: [firbrook, stichwort, organisation, entwurf]', '---']
        body = ['# ' + o['name'], '',
                '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
                *(['> [!warning] Name *(offen)*', '> Der Name dieser Notiz ist vorläufig; der eigentliche Name wird noch festgelegt.', ''] if o.get('name_offen') else []),
                '## Kurz', o['kurz'], '', '## Stichworte'] + ['- ' + s for s in stw]
        verb = list(o['verbunden'])
        if o.get('nummer') and GEB.get(o['nummer']) and GEB[o['nummer']] not in verb:
            verb.insert(0, GEB[o['nummer']])
        body += ['', '## Verbunden mit', '- ' + ' · '.join('[[' + v + ']]' for v in verb)]
        if pers:
            body += ['', f'## Personen ({len(pers)})']
            for n in sorted(pers, key=lambda n: n.split()[-1] + ' ' + n):
                p = pers[n]
                rolle = p['rolle'].rstrip('.').strip()
                body.append(f"- [[{n}]] ({p['alter']})" + (' · ' + rolle if rolle else ''))
        body += ['', '## Fundstellen']
        if fund:
            for b in quellen:
                if b in fund:
                    body.append(f'- [[{b}]]')
                    body += [f'  - [[{b}#{h}]]' for h in fund[b][:12]]
                    if len(fund[b]) > 12: body.append(f'  - … und {len(fund[b]) - 12} weitere Abschnitte')
        else:
            for b in o['baende']:
                body.append(f'- [[{b}]]')
                if b == o['baende'][0]:
                    body += [f'  - [[{b}#{h}]]' for h in kapitel(b)]
        # alte Fassung in anderem Ordner entfernen
        for alt in ('Organisationen', 'Vereine und Ligen'):
            ap = os.path.join(STICH, alt, o['name'] + '.md')
            if alt != ordner and os.path.exists(ap): os.remove(ap)
        open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n')
        print('geschrieben:', ordner + '/' + o['name'], f'({len(pers)} Personen, {sum(map(len, fund.values()))} Fundstellen)')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
