---
typ: arbeitsdokument
tags: [chatgpt, firbrook, pruefung, stadtplan]
---
# Firbrook – Gesamtprüfbericht Stadtkarte und thematische Karten
15.12.2026 · unabhängige thematische Teilprüfung · Quellencommit f2db4e31b2ff2a16e3f214d914d7f34f3f3e0312. Keine Kanonfreigabe. Rahmenfestlegung, Ausnahmenregister und ChatGPT-Arbeitsregelwerk berücksichtigt. Keine reale Verortung; Kanada/Alpen bewusst kombiniert. Keine Prüfung einzelner Pflanzenarten, Nahrungsketten oder Populationen.

## 1. Gesamturteil
Maßstab und gemeinsames geografisches Bezugssystem bestätigt; Linienlängen und Haltestellen im geprüften Umfang plausibel. Hauptprobleme sind abgeleitete Adresszuordnung, fehlende semantische Kreuzungstopologie, unterschiedliche Routinggraphen und Zielpunkte sowie Schutzgebietsmasken. Keine grundlegende geografische Fehlkonstruktion nachgewiesen; keine vollständige Freigabe. Pläne sind Arbeitsstände; Bände maßgeblich; Entwürfe nicht eigenmächtig freigeben.

## 2. Prüfquellen und Verfahren
Aktuelle Stadtplan.svg (Blob 349e4b2c791dca13f68dd42ade918eb74960c4b3), Stadtplan_Skript.py (2bb22e37a0194ebcf78272dbf58fb5aab606e2ae), Gesteinskarte.svg, Lawinenkarte.svg, Schutzgebietskarte.svg, Strassenregister.json, Gebaeudefuehrer.md, Natur-und-Klimaband.md, Ortsband_Candlewick.md, frühere Berichte, Rahmenfestlegung, Ausnahmenregister, README und stand.json. Geometrie in JavaScript aus SVG gelesen; Dijkstra auf rekonstruierten ungerichteten Graphen tatsächlich ausgeführt. Python-Generator und vorhandenes Python-Prüfskript nicht ausgeführt. Keine Änderungen an Karte oder Claude-Werkzeugen.
Quelllinks sind relativ zu diesem Bericht; die historischen Berichte im Anhang enthalten commitfeste Einzelnachweise.

## 3. Adressen
Registerstand 05.12.2026: 16.036 Nummernpunkte, 455 Straßenschlüssel, 824 ohne Zuordnung, 15.211 eindeutige Schlüssel, ein doppelter Schlüssel. Frühere Regex-Stichprobe: 159 Adresskandidaten, 100 Treffer, 59 Nichttreffer. SVG-Nachprüfung: 16.001 erkannte Nummernbeschriftungen, 38 zugeordnete Registerpunkte ohne gleiche Nummer innerhalb 4 m. Keine Gleichsetzung mit Kanonfehlern.
Neue vollständige Auswertung der 55 ausdrücklich mit Adresse markierten Felder des Gebäudeführers: 17 eindeutige, 1 mehrdeutiger, 37 fehlende exakte Registertreffer. Korrigiert frühere Chat-Zählung 18/1/36. Keine Vollerfassung aller Gebäude, Sammeladressen gesondert beachten. Fehlende Treffer u.a. Hauptplatz 1/2/7/10/11, Bahnhofsplatz 1/2/4, Litumaraplatz 6, Sveinssonstraße 7, Straße am Bahnhof 50, Ategnatastraße 2, Matugenaplatz 5/8/12/18, Fenwick Square 1/3, Blandovikastraße 24/26/28.
Rhiannonring 1: Registerpunkte 12672/10765 und 11888/10370, Abstand ca. 878 m. Östliche Nummer sichtbar bei 12672/10766, Abstand zur Registerachse Rhiannonring 18,34 m, Lesesteinweg 49,08 m, keine weiteren Registerachsen innerhalb 50 m. ST-65 wird separat nummeriert (Skript 5306–5322); Gebäudeidentität des östlichen Punkts offen. Vermutung Altbestand, nicht bewiesen. De-la-Haye-Straße 15/17 bewusst entfernt (5301), Kino Bahnhofsplatz 1. Keine neue falsche Primäradresse nachgewiesen.
Grundrissstichprobe: ST-63 Grand Hôtel 60×40 m, ST-67 Kino äußere Abmessungen 30×50 m, ST-65 ca. 42×36 m, ST-64 Gelände 320×220 m und Halle 60×40 m stimmen geometrisch überein; Adressidentität nicht dadurch bewiesen.

## 4. Verkehrsnetz und Routing
Erste Extraktion 1228 Pfade, 50082 Knoten, 50142 Segmentkanten, 178 Komponenten (Vorprüfung), größte 26613. Vom Hauptplatz nur 148 erreichbar. Zusätzliche Nicht-Segment-Punktpaare bei 9 m: 49936, davon 5765 ohne gemeinsamen Pfad; bei 30 m: 349164, davon 90966 ohne gemeinsamen Pfad. Keine Fehlerzählung. Erste Schnittpunktprüfung 361 Kandidaten (233 innen/innen, 128 Ende/innen). Die alte Wortgrenzenheuristik und Erfassung von Doppelpfaden über Zeilenwechsel ließen relevante Straßen aus: Landstraße Ost, Bundesstraße, Bahnhofstraße, Burgweg, Kanalviertel, Eisenbahnerweg, Lakeshore Walk usw. 80 nicht klassifizierte kommentierte Doppelpfade, nicht alle Straßen. Erweiterte Heuristik: 1306 Pfade, 56870 eindeutige Knoten, 56998 nicht degenerierte Segmente. Radius 9 m 56781 erreichbar, Radius 30 m 56839. Neue Schnittpunktberechnung mittels räumlichem 30-m-Index der Segment-Bounding-Boxes; paarweise nicht parallele Segmentintersection; verschiedene Pfade, beide Endpunkte ausgeschlossen, Koordinaten auf 1e-6 m gerundet, Kandidaten nach Pfadpaar/Koordinate dedupliziert. 416 Kandidaten (270 innen/innen, 146 Ende/innen). Segmente an Schnittpunkten unterteilt und verbunden, keine Radiuskanten. 57140 Knoten, 55523 vom Hauptplatz erreichbar (97,17 %). Keine semantische Freigabe: alle geometrischen Schnittpunkte vorläufig verbunden, auch mögliche Überführungen; kollineare Überlagerungen, Rundungslücken, Verkehrsarten und Regeln nicht vollständig modelliert.
Beispiele: Ring/Pass West 3379,74/8188,63; Ring/Pass Ost 21049,89/12755,86; Pass Nord/Wohnstraße 12577/9300, 12853/9300, 13009/9300; Pass Nord/Arenapark 12573/9300; Südachse/Feldweg 12410/14560; Ring/Bundesstraße 12838,68/17794,44.
### Vergleichsrouten (km)
| Route | alte 9 m | alte 30 m | erweitert 9 m | erweitert 30 m | Schnittpunktgraph |
|---|---:|---:|---:|---:|---:|
| Hauptplatz–Bahnhof |4,137|3,270|3,601|2,992|2,432|
| Hauptplatz–Glenhaven |25,601|23,696|5,620|5,457|5,633|
| Hauptplatz–Rennstrecke |6,968|5,594|6,780|5,542|5,206|
| Hauptplatz–Ring Ost |19,096|17,191|12,125|11,961|17,333|
| Glenhaven–Rennstrecke |20,576|20,045|11,719|9,228|6,183|
| Glenhaven–Bahnhof |23,966|23,308|9,050|6,852|6,633|
Nominelle Zielpunkte: Hauptplatz 11970,6/10715 (Snap 20,6 m), Bahnhof 11977/12875 (7,1 m), Glenhaven 16744/10063 (136,6 m), Rennstreckentor 15240/13340 (41,2 m), Ring Ost 21050/12750 (0 m). Snap-Strecken nicht addiert. Glenhaven-Ziel ist Haltestellenkoordinate, nicht Dorfplatz. Keine kanonischen Fahrstrecken; unterschiedliche Graphen/Abtastungen, fehlende Zugänge, keine Einbahnregeln, keine Sperrzeiten, keine Höhenkorrektur. Alte überlange Glenhaven-Route auf fehlende Landstraße zurückzuführen. Radiusverfahren kann sowohl Abkürzungen erzeugen als auch echte Schnittpunkte verpassen (SVG-Stützpunkte nicht identisch mit 5-m-Generatorabtastung). Skript 5821–5875: 30-m-Graph und 9-m-Graph mit unterschiedlichen Straßenmengen; Zielpunkt-Snap teils protokolliert, aber nicht mitgerechnet.
## 5. Kartenebenen
Stadtkarte 31200×24000 SVG-Einheiten, 7200 Legendenrand ausdrücklich vorgesehen (Skript 510). Geografischer Ausschnitt 24000×24000 m = 576 km². Alle drei Zusatzkarten 24000×24000, gleicher Ursprung, gemeinsamer Generator. Exakte SVG-d-Übereinstimmungen mit Stadtkarte: Gestein 36/47 eindeutige Pfade, Lawinen 16/27, Schutz 9/20. Unterschiedliche Pfade kein Fehlernachweis; thematische Flächen und Darstellungsformen. Gesteinskarte gemeinsame Gewässer/Quellen/Grenzen (5536–5564); Lawinenkarte gemeinsame Ring-, Pass-, Bundes- und Landstraße, Bahn, Seilbahn (5781–5819), Anriss 30–50°, Pauschalgefälle 22°, Galerien Ost/West. Schutzkarte 13 Wasserfall-Naturdenkmale, gemeinsame Gewässer und Stadtgrenze (5628–5654). Kein Versatz nachgewiesen. Keine vollständige Polygonüberlagerung oder fachliche Validierung des Lawinenmodells.
## 6. Neue Befunde
### FB-CGPT-0043 – Unterschiedliche Distanzgraphen
Kategorie Routing; mittel; bestätigt (Methodik). Skript 5821–5848; unterschiedliche Straßenmengen und Radien 30/9 m. Vergleichsrouten belegen Sensitivität, nicht identische Generatorausführung. Einheitlichen semantischen Graph verwenden.
### FB-CGPT-0044 – Zielpunkte und nicht enthaltene Zugangswege
Kategorie Routing; mittel; bestätigt. Skript 5839–5875: Gebäudezentren, nächster Knoten; Snap nicht Teil der Distanz. Zugangspunkte und Wegart definieren, getrennt dokumentieren.
### FB-CGPT-0045 – SVG-Abmessungen
Kategorie Kartenformat; gering; widerlegt als Fehler. Skript 510: 7200 Einheiten Legendenrand. Kartenfläche 576 km².
### FB-CGPT-0046 – Schutzgebietsausnahmen
Kategorie Kartenebenen; mittel; bestätigt hinsichtlich Definitionswiderspruch. Skript 401–403 schließt SKI_ZONE aus m_np aus, 217–218 schließt bergS_zone aus; 5571–5576 _ohne enthält CITY, DORF_O/V, RENN und Anlagen, nicht ausdrücklich SKI_ZONE oder bergS_zone; 5596–5607 ordnet übrige Flächen NSG/LSG zu. Natur-und-Klimaband 287 nennt Skigebiet als ungeschützte Ausnahme, 546 Gebirge 100% geschützt. Candlewick laut Ortsband 18 aus NP ausgenommen (nicht zwingend aus sämtlichen Schutzkategorien). Betroffene Flächen nicht vermessen; keine pauschale Behauptung, Candlewick müsse völlig ungeschützt sein. Schutzdefinitionen abgleichen und Masken nach Freigabe konsistent machen.
### FB-CGPT-0047 – Rasterrandgewichtung
Kategorie Statistik; gering; bestätigt (Methodik). Skript 17–20: 481×481 Stützpunkte, 50 m Raster. Ungewichtet 578,4025 statt 576 km²; Differenz 2,4025 km² = 0,417%. Gesteins-/Schutzstatistiken 5519–5523, 5614–5621 ungewichtet; später 5657–5661 korrekt halb/viertel gewichtet, 5734–5739 nutzt dies. Natur-und-Klimaband 384 fordert Gewichtung. Kein Nachweis falscher aktueller kanonischer Tabellen. Einheitliche gewichtete Statistik.
## 7. Befundübersicht
0039 bestätigt als Registermehrdeutigkeit, konkrete östliche Gebäudeidentität offen; 0040 bestätigt/vertieft; 0041 unklar (einheitliche Messpunkte fehlen); 0042 bestätigt/quantifiziert; 0043/0044 bestätigt; 0045 widerlegt; 0046/0047 bestätigt in oben eingeschränktem Umfang. Bestehende 0035 Seilbahnleistung und 0036 Glenhaven-Takt nicht doppelt vergeben.
## 8. Restprüfung und Prioritäten
1. Alle 416 Schnittpunktkandidaten nach Verkehrsebene, realem Anschluss und Mehrfacherfassung klassifizieren, Rundungslücken und kollineare Überlagerungen untersuchen; Fuß-/Fahr-/Bahnnetz trennen, Brücken/Tunnel/Galerien/Sperren berücksichtigen.
2. Gebäude-IDs, Adresse, Grundstück und tatsächlichen Zugang eindeutig verbinden; alle Adressen inklusive Sammeladressen und Sondergebäude abgleichen.
3. Einheitliche Start-/Zielpunkte festlegen, kanonische Wegstrecken aller Orts-/Viertel-/Einsatz-/Nahverkehrsbände unabhängig neu messen; keine Vergleichsrouten übernehmen.
4. Schutzgebietsdefinitionen und exakte Flächen abgleichen; Gefahrenzonen/Verbauungen/Verkehrswege und Gebäude geometrisch überlagern. Gesteinsflächen und Grenzen vollständig prüfen.
5. Python-Prüfskript und Selbsttests ausführen, Extraktionsheuristik verbessern, Ergebnisse mit Hashes und reproduzierbarem Skript sichern. Keine automatische Kanonänderung.
## 9. Historische Prüfberichte (vollständig übernommen, frühere Messstände)
Die nachfolgenden Berichte bleiben als historische Dokumentation erhalten; die neueren Aussagen oben haben bei korrigierten Zählungen Vorrang.
### Erstprüfung
# Stadtplanprüfung Firbrook – 15.12.2026

Quellencommit: cf7b09f3899b4485940d66da93f433cfffeed915. Unabhängig von Claude. Thematische Teilprüfung. Keine Änderung des Kanons. Karte 1:1, 24 × 24 km, ausdrücklich zugelassen. Kein realer Ortsbezug.

## Abdeckung
- Ausnahmenregister und eigenes Arbeitsregelwerk eingelesen; Maßstab 1:1 zulässig
- Strassenregister.json vollständig maschinell ausgewertet (16036 Nummernpunkte, 455 Straßenschlüssel)
- Gebäudeführer, sechs Viertelbände, drei Ortsbände, Stadtbuch: regulärer Ausdruck für bekannte Straßennamen plus einzelne Hausnummer; 159 eindeutige Trefferkandidaten, keine vollständige semantische Adressprüfung
- 67 Haltestellenregistereinträge vollständig mit HS_NAMEN im Kartenskript verglichen; Namen und Koordinaten identisch, nicht gegen berechnete Gleise geprüft
- Luftlinien aus sechs nominellen Skriptkoordinaten und Längen zweier Ringstraßen aus Registerpolylinien unabhängig berechnet
- Straßenbahnlinienlängen und Fahrzeiten anhand Nahverkehrsband rechnerisch abgeglichen; Distanzgraph im Kartenskript statisch geprüft

## Ergebnisse
- Aubry-Ring 9529,8 m (Kanon ca. 9,5 km), Rhiannonring 4110,1 m, aus abgeleiteten Registerpolylinien.
- 67 von 67 Haltestellennamen und Koordinaten in Haltestellenregister und HS_NAMEN identisch. Dies beweist nicht, dass die bedingt gezeichneten Haltestellen tatsächlich auf den generierten Gleisen liegen.
- Linienlängen 9,4 + 7,7 + 11,1 + 4,5 = 32,7 km; rund 33 Linienkilometer plausibel. 31 einzigartige Netzkilometer nicht unabhängig nachgemessen. Fahrzeiten 31,3 / 25,7 / 37 Minuten bei 18 km/h korrekt.
- Registerstand 05.12.2026. 824 nicht zugeordnete Nummernpunkte sind keine 824 Kanonfehler. Adressregex erfasst nur bekannte Straßennamen mit einzelner unmittelbar folgender Nummer; Bereiche, unbekannte Namen und andere Schreibweisen können fehlen. 59 Nichttreffer sind keine bestätigten Fehladressen.
- Bestehende Befunde 0035 (Seilbahnleistung), 0036 (Glenhaven-Takt) nicht doppelt vergeben.

## Neue Befunde
### FB-CGPT-0039 – Doppelte Zuordnung Rhiannonring 1 im Register
Abgeleitetes Adressregister · bestätigt · mittel

Registerpunkte (12672,10765) und (11888,10370), Abstand 878 m. Spital separat nummeriert. Kein Nachweis einer doppelten Primäradresse.

- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Werkzeuge/Strassenregister.json#L1-L1
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Plaene/Stadtplan_Skript.py#L5306-L5322
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/B%C3%A4nde/Gebaeudefuehrer.md#L1178-L1180

Vorschlag: Beide Punkte in ausgeführter Karte überprüfen, abgeleitete Zuordnung berichtigen.

### FB-CGPT-0040 – Unvollständige maschinelle Straßenzuordnung
Abgeleitetes Adressregister · bestätigt · gering

16036 Nummernpunkte, 824 ohne Straßenname, 15211 eindeutige Schlüssel, ein doppelter Schlüssel. 159 maschinell erkannte Adressen in Gebäudeführer, sechs Viertel-, drei Ortsbänden und Stadtbuch; 100 Treffer, 59 ohne direkten Treffer. Sondergebäude und Registeralter begrenzen Aussagekraft. Kein Primärkanonfehler.

- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Werkzeuge/Strassenregister.json#L1-L1
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Werkzeuge/strassenregister.py#L1-L13

Vorschlag: Register bei Bedarf aktualisieren und Sondergebäude ergänzen; Nichttreffer einzeln anhand Karte prüfen.

### FB-CGPT-0041 – Abweichende Luftlinien und nicht einheitlich definierte Zielpunkte
Distanzen · unklar · mittel

Brunnen (11970.6,10715); nominelle Skriptkoordinaten ergeben Bahnhof 2,26 statt 2,5 km, Burg 2,25 statt 2,7, Glenhaven 5,22 statt 5,3, Rennstrecke 4,97 statt 5,4, Kranichsee 6,29 statt 6,9, Blauer Karsee 8,93 statt 9,1. Zielpunkte sind teils Mittelpunkte bzw. Anker, nicht zwingend tatsächliche Eingänge oder Uferpunkte.

- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/B%C3%A4nde/Stadtbuch.md#L34-L51
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Plaene/Stadtplan_Skript.py#L88-L110
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Plaene/Stadtplan_Skript.py#L179-L187
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Plaene/Stadtplan_Skript.py#L338-L345
- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Plaene/Stadtplan_Skript.py#L692-L706

Vorschlag: Messpunkte definieren und aktuelle Karte reproduzierbar nachmessen.

### FB-CGPT-0042 – Distanzgraph verbindet räumlich nahe Punkte ohne explizite Kreuzungstopologie
Messmethodik / Verkehrsnetz · bestätigt · mittel

5-m-Abtastung, query_pairs mit 30 m bzw. 9 m. Verbindungen allein nach Nähe können unbeabsichtigte Abkürzungen erzeugen. Keine konkrete fehlerhafte Wegstrecke nachgewiesen.

- https://github.com/simonbartel6199-bot/obsidian-vault/blob/cf7b09f3899b4485940d66da93f433cfffeed915/10%20Welten/Firbrook/Plaene/Stadtplan_Skript.py#L5821-L5848

Vorschlag: Bei unabhängiger Routennachmessung Kanten entlang der jeweiligen Straße und explizite Anschlussknoten verwenden; Brücken und getrennte Ebenen berücksichtigen.

## Grenzen
Das vollständige Python-Skript wurde nicht ausgeführt und die 7,5 MB große SVG nicht geometrisch ausgewertet. Keine vollständige unabhängige Routensuche, keine Überprüfung aller Straßenanschlüsse, Adressen, Gebäudegrundrisse oder Wege auf Kreuzungsebene. Die bereits gespeicherten Messwerte werden nicht als eigene Nachmessung ausgegeben. Drei bestätigte Register-/Methodikbefunde, ein Klärungspunkt; keine neu nachgewiesene falsche Primäradresse. Keine Änderung an Claude-Werkzeugen oder Karte.

### SVG-Nachprüfung
# SVG-Nachprüfung Stadtplan – 15.12.2026

Quellencommit: 6942bb328117ed424d2b810e4e6e89dde34c384c. SVG-Blob 349e4b2c791dca13f68dd42ade918eb74960c4b3. Vollständiges SVG über GitHub gelesen (7.538.620 Zeichen, 25.704 Zeilen). Python-Ausführung wegen fehlender Netzwerkverbindung zur lokalen Laufzeit nicht möglich; keine Behauptung bestandener Python-Selbsttests. Alternative JavaScript-Auswertung der SVG-Pfade, Koordinaten und Registerdaten tatsächlich durchgeführt. Keine Kanonänderungen.

## Gemessene Längen in km
| Weg | SVG |
|---|---:|
| Ringstraße | 57,729 |
| Aubry-Ring | 9,531 |
| Pass Nord | 9,814 |
| Pass Süd | 7,565 |
| Salzpass | 10,844 |
| Pilgrims Pass | 9,564 |
| Tram 1 | 9,337 |
| Tram 2 | 7,732 |
| Tram 3 | 11,063 |
| Tram E | 4,449 |
| Bahnstrecke (nur gezeichneter Abschnitt) | 10,724 |
| Bahnschleife | 5,059 |
| Seilbahn (Planprojektion) | 4,643 |
| Regionalbus Warmes Land | 11,587 |
| Passbus West | 16,952 |
| Passbus Ost | 17,317 |
| Wanderbus Nord | 16,804 |
| Wanderbus Süd | 11,033 |
| Skibus | 11,401 |
| Shuttle Arena | 6,720 |
| Shuttle Stadion | 4,296 |

SVG-Punkte sind gerundet und teilweise ausgedünnt. Hauptbahn endet grafisch vor dem separat gezeichneten Gleisfeld; 10,724 km nicht direkt mit 11,1 km bis Kopfbahnhof vergleichen. Seilbahn nur horizontale Projektion. Summe Tram 32,581 km, nicht einzigartige Netzlänge.

## Haltestellen
67 Symbole, 67 Namenskommentare, 67 Registerzeilen. Alle innerhalb der geprüften Toleranzen (Symbol 30 m, Textanker 2 m, Gleis 30 m); maximaler Abstand zu einer jeweils zugeordneten Gleisachse 2,868 m. Kein neuer Befund.

## Adressen
16001 erkannte Nummernbeschriftungen; 38 zugeordnete Registerpunkte ohne gleichlautende sichtbare Nummer innerhalb 4 m. Darunter De-la-Haye-Straße 15/17 (laut Skript bewusst entfernt), Wohnnummern im Bereich der neuen Grundschule, Spital (Registerpunkt ungefähr, tatsächliche Nummer bei 11881/10350). FB-CGPT-0039: östliche Nummer 1 bei 12672/10766 sichtbar, Spitalnummer ebenfalls sichtbar, aber östliche Straßenzuordnung nicht unabhängig bewiesen. FB-CGPT-0040 bleibt Registerbefund, keine 38 neuen Kanonfehler.

## Verkehrsgraph
1228 durch Kommentar-/Doppelpfad-Heuristik erfasste Straßenpfade, 50082 Knoten, 178 Komponenten, größte Komponente 26613 Knoten. Nur exakt gemeinsame Stützpunkte verbunden. Keine Aussage über tatsächliche Isolation: Kreuzungen im Segmentinneren, Rundung, nicht klassifizierte Pfade und unterschiedliche Verkehrsebenen können Komponenten trennen. Keine vollständige Routennachmessung. Keine neuen IDs.

## Grenzen
JavaScript-Auswertung ist kein Lauf des gespeicherten Python-Skripts. Python-Selbsttests, vollständige explizite Kreuzungstopologie, unabhängige Gebäudeidentifikation und konkrete Routen bleiben offen. Ausnahmenregister und bisherige Prüfregeln gelten unverändert.



## 10. Fortsetzung der Abschlussprüfung – Verkehr und Adressen (15.12.2026)
Quellen: Stadtplan_Skript.py (Blob 2bb22e37a0194ebcf78272dbf58fb5aab606e2ae), Stadtbuch Z. 34–51, 197; Themenband_Infrastruktur Z. 164–180; Bauwerksbuch_Rennstrecke Z. 171–222; Ortsbände Glenhaven, Candlewick, Neelville jeweils Entfernungstabelle Z. 26 ff. Keine Kanonänderung.

- **FB-CGPT-0042/0043 vertieft:** Hauptplatz autofrei, Granitpoller an Einmündungen; Tram 1 und 2 kreuzen dort. Allgemeiner ungerichteter Distanzgraph unterscheidet Fuß-, Kfz- und Schienenverkehr nicht. Dies ist ein bestätigter Modellmangel, kein nachgewiesener konkreter falscher Kfz-Fahrweg. Generator Z. 5821–5875.
- Brückeninventar: ST-12 Salz- und Diviciacosbrücke (Straße und Tram), ST-13 Stege, ST-25 Ringbrücke, ST-47 Lawinengalerien West/Ost, ST-35 unterirdische Stadionrampe (Generator Z. 3624–3629), ST-44 Rennstreckenanlagen mit vier Zuschauerbrücken, drei Postenbögen und zwei Tunneln T/T2. Startbrücke ist gesondertes Anzeige-/Tragwerk. Galerien sind Schutzbauten entlang derselben Trasse, keine selbständige Verbindung. Über-/Unterführungen nur an tatsächlichen Anschlüssen verbinden, nicht an Projektionsebenen. Inventar und Funktionen textlich abgeglichen; keine vollständige geometrische Freigabe.
- Ortsbandvergleich: Glenhaven–Candlewick 5,1 km und Glenhaven–Neelville 16,7 km beidseitig gleich; Glenhaven–Pilgrims Pass 9,0 km = 5,1 + 3,9 km über Candlewick. Glenhaven–Rennstrecke 6,3 km, Candlewick–Bahnhof 11,9 km, Candlewick–Neelville 19,0 km ohne unabhängigen Routennachweis. Neelville–Bahnhof 10,6 km für Regionalbus oder Bahn formuliert; getrennte Trassenmessung erforderlich, kein nachgewiesener Widerspruch. FB-CGPT-0041 bleibt offen; frühere sechs Luftlinienmessungen gelten unverändert.
- Adressen: 16.036 Registerpunkte, 15.212 zugeordnet, 15.211 eindeutige Schlüssel, 824 nicht zugeordnet, Rhiannonring 1 doppelt. 55 explizite Gebäudeführerfelder, 17 eindeutig, 1 mehrdeutig, 37 ohne exakten Treffer. Keine erneute Zählung und keine neuen bestätigten Primäradressfehler.
- **Abschlussgrenze:** 416 geometrische Kreuzungskandidaten noch nicht vollständig semantisch klassifiziert; Gebäudeidentitäten/Zugänge, sämtliche kanonische Strecken, vollständige Bauwerksgeometrien und Ebenenzuordnung noch nicht abschließend geprüft. Keine Freigabe.

## 11. Vertiefung: Gebäudeadressfelder und Rennstreckenbauwerke
Vollständiger Textabgleich aller 55 expliziten Adressfelder gegen Generatorzeilen unter 4000 Zeichen (keine Dekompression von _HN, keine geometrische Identifikation). 11 Felder mit wörtlichem Treffer. Ein fehlender Literal-Treffer ist kein Fehler. Sammeladresse DK-07 bleibt ein Feld.

| ID | Adresse | Generatorzeilen mit Literal |
|---|---|---|
| ST-07 | Hauptplatz 11 | kein Literal |
| ST-08 | Hauptplatz 2 | kein Literal |
| ST-11 | Metzgergasse 17 | kein Literal |
| ST-14 | Hauptplatz 1 | 4887 |
| ST-15 | Hauptplatz 7 | kein Literal |
| ST-68 | Hauptplatz 10 | 4887 |
| ST-16 | Salzstraße 7 | kein Literal |
| ST-17 | Köhlergasse 10 | kein Literal |
| ST-18 | Müllergasse 2 | kein Literal |
| ST-19 | Litumaraplatz 6 | kein Literal |
| ST-54 | Pfeilmachergasse 9 | kein Literal |
| ST-65 | Rhiannonring 1 | 5306 |
| ST-23 | Bahnhofsplatz 2 | kein Literal |
| ST-63 | Bahnhofsplatz 4 | kein Literal |
| ST-67 | Bahnhofsplatz 1 | 3367, 5301 |
| ST-24 | Proinsiasplatz 1 | kein Literal |
| ST-61 | Straße am Bahnhof 50 | kein Literal |
| ST-27 | Sveinssonstraße 7 | kein Literal |
| ST-28 | Steinarplatz 1 | kein Literal |
| ST-30 | Islastraße 1 | kein Literal |
| ST-31 | Ó-Ceallaigh-Straße 7 | kein Literal |
| ST-32 | Haworthstraße 2 | kein Literal |
| ST-53 | Aubry-Ring 140 | kein Literal |
| ST-55 | Ó-Ceallaigh-Straße 1 | kein Literal |
| ST-59 | Kurstraße 3 | 5291 |
| ST-60 | Kurstraße 1 | 5291 |
| ST-62 | Ategnatastraße 5 | kein Literal |
| ST-34 | Burgweg 2 | kein Literal |
| ST-35 | MacIlwraithstraße 1 | kein Literal |
| ST-64 | Eisenbahnerweg 1 | 5330, 5346 |
| ST-36 | MacIlwraithstraße 3 | kein Literal |
| ST-37 | Ategnatastraße 2 | 2224, 2253 |
| ST-38 | Dónalsplatz 1 | kein Literal |
| ST-41 | Maletstraße 2 | kein Literal |
| ST-42 | Aubry-Ring 337 | kein Literal |
| ST-43 | Eannaplatz 1 | kein Literal |
| ST-56 | Maletstraße 1 | kein Literal |
| ST-44 | Isabeaustraße 33 | 5293 |
| ST-45 | Isabeaustraße 31 | kein Literal |
| ST-46 | Ategnatastraße 37 | kein Literal |
| ST-66 | Ategnatastraße 39 | 4585 |
| DK-02 | Blandovikastraße 9 | kein Literal |
| DK-03 | Blandovikastraße 13 | kein Literal |
| DK-04 | Esunertosplatz 4 | kein Literal |
| DK-05 | Esunertosplatz 1 | kein Literal |
| DK-06 | Esunertosplatz 3 | kein Literal |
| DK-07 | Blandovikastraße 24, 26 und 28 | kein Literal |
| DV-02 | Matugenaplatz 12 | kein Literal |
| DV-03 | Matugenaplatz 5 | kein Literal |
| DV-04 | Matugenaplatz 18 | kein Literal |
| DV-05 | Matugenaplatz 8 | kein Literal |
| BS-02 | Glück-auf-Weg 1 | 5293 |
| BS-03 | Cathal Street 5 | kein Literal |
| BS-04 | Fenwick Square 3 | kein Literal |
| BS-05 | Fenwick Square 1 | kein Literal |

Rennstrecke: JSON-Geometrien _RG und _IN (Generator Z. 4720, 4747) tatsächlich geparst. Mittelpunkte der Bounding-Boxen (m), maximale Punktdistanz als Diagonale, nicht Brückenlänge:

| Objekt | x | y | Diagonale m |
|---|---:|---:|---:|
| ST-44 Fußgängerbrücke I über die Strecke | 15090.00 | 13511.00 | 100.38 |
| ST-44 Fußgängerbrücke I über die Strecke | 16465.00 | 14717.00 | 62.68 |
| ST-44 Fußgängerbrücke I über die Strecke | 15867.00 | 13804.00 | 120.31 |
| ST-44 Tunnel T ins Fahrerlager, Portal | 15277.00 | 13871.00 | 17.30 |
| ST-44 Tunnel, Portal | 15223.00 | 13897.00 | 17.30 |
| ST-44 Fußgängerbrücke I über die Strecke vom Hotel zwischen Kurve 12 und 13, 70 m | 15012.00 | 13644.00 | 70.52 |
| ST-44 Tunnel T2 zum Campingplatz, 14 m, Portal | 15985.00 | 13796.00 | 17.24 |
| ST-44 Tunnel, Portal | 15968.00 | 13738.00 | 17.24 |
| ST-44 Startbrücke über der Start- und Ziellinie, Spannweite ca. 22 m von der Stütze hinter der Leitplanke bis zur Stütze auf der Boxenmauer, mit LED-Anzeige als Startampel, auf der auch Grafiken eingeblendet werden können, Wiederholer an beiden Seiten | 15152.20 | 13654.05 | 21.54 |
| ST-44 Bogen am Fuß der Bergauf-Geraden | 16548.65 | 13957.55 | 24.22 |
| ST-44 Bogen zwischen Kurve 5 und 6 | 16189.75 | 14679.95 | 24.21 |
| ST-44 Bogen zwischen Kurve 9 und 10 | 15260.70 | 14371.40 | 24.21 |

Vier Zuschauerbrücken und vier Tunnelportale liegen bis auf Rundung an den kanonischen Koordinaten (Bauwerksbuch Rennstrecke Z. 176–185). Drei Postenbögen und Startbrücke vorhanden. Portalabstände T = 59.93 m, T2 = 60.44 m; beide ca. 60 m plausibel. Kein Nachweis der Durchfahrtshöhen aus 2D-Geometrie. Keine vollständige Kreuzungs-, Adress- oder Routenfreigabe.
