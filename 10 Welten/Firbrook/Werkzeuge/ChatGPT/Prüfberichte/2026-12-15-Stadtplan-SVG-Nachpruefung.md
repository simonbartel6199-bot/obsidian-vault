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
