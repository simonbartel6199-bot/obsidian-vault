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
