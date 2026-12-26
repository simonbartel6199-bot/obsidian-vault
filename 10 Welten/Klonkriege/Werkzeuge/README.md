---
dokumentart: arbeit
---
# Werkzeuge

Weltdatenbank der Welt Klonkriege nach dem Leitfaden Weltdatenbank. Sie ist ein Werkzeug, kein Kanon: Bei Widerspruch gilt die Notiz. Weltkürzel **KK**.

**Weg der Daten:** Notizen (`Charaktere`, `Personen`, `Völker`, `Gruppen`, `Planeten`, `Raumschiffe`, `Kriegschronik`) → `weltdb.py` → `welt.db`. Es gibt keine Bände und keine erzeugten Stichwortnotizen, deshalb liest `weltdb.py` die Notizen direkt, jede Art an genau einer Stelle.

## Dateien

| Datei | Was sie ist |
|---|---|
| `weltdb.py` | bauen, abfragen, prüfen |
| `welt.db` | die Datenbank, entsteht beim Bau, nicht im Repository |
| `welt_ids.json` | Kennungen aller Dinge außer Personen, nur vom Werkzeug geschrieben |
| `personen_ids.json` | Kennungen der Personen, nur vom Werkzeug geschrieben |
| `alle_notizen.sh` | Prüflauf nach jeder Änderung: bauen, `selbst`, `pruefen`, Tests |
| `pflege.py` | führt die Datenbank nach jedem Push nach (Action „Weltdatenbank Klonkriege“); Bericht in `00 Inbox/Datenbank Klonkriege.md`, nur wenn etwas anzusehen ist |
| `tests/tests.py` | Werkzeugtests mit erwarteten Ergebnissen in `tests/erwartet/` |

## Befehle

| Befehl | Was er tut |
|---|---|
| `python3 weltdb.py bauen` | baut neu; sonst von selbst, sobald eine Notiz, ein Leitfaden oder das Werkzeug neuer ist oder eine Notiz fehlt |
| `python3 weltdb.py ding "<Name oder Kennung>"` | alles zu einem Ding: Namen, Eigenschaften, Beziehungen, Fundstellen |
| `python3 weltdb.py wer "<Name>"` | alle Dinge, auf die ein Name passt |
| `python3 weltdb.py suche "<Wörter>" [--notiz N] [-n 10]` | Volltextsuche |
| `python3 weltdb.py liste <art> [--<feld> "<Teilwort>"]` | Dinge einer Art, gefiltert, etwa `liste planet --region "Outer Rim"` oder `liste person --spezies Togruta` |
| `python3 weltdb.py mitglieder "<Gruppe>"` | wer eine Gruppe führt und wer dazugehört; ihre Notizen in `Gruppen/` und `Personen/` zählen zusammen |
| `python3 weltdb.py verbindung "<A>" ["<B>"]` | wie Personen oder Gruppen zueinander stehen, beide Richtungen |
| `python3 weltdb.py zeitleiste ["<Name>"] [--von JAHR] [--bis JAHR]` | datierte Einträge; Jahre in VSY, etwa `--von 22 --bis 20` |
| `python3 weltdb.py chronik [JAHR oder "<Wort>"]` | Kriegschronik in der Reihenfolge des Krieges, etwa `chronik 20` oder `chronik Rex` |
| `python3 weltdb.py lebt JAHR ["<Gruppe>"]` | wer in diesem Jahr (VSY) lebt; wer kein Geburtsjahr hat, gilt als schon geboren |
| `python3 weltdb.py name "<Name>"` | ob ein Name vergeben ist und welche ähnlich klingen |
| `python3 weltdb.py umbenennen <art> "<alt>" "<neu>"` | nach dem Umbenennen einer Notiz und vor dem nächsten Bau: Das Ding behält seine Kennung |
| `python3 weltdb.py leitfaden "<Wörter>"` | Suche in den Leitfäden |
| `python3 weltdb.py formen "<Typ>"` | Formen eines Dokumenttyps |
| `python3 weltdb.py checkliste "<Typ>"` | Checkliste eines Leitfadens |
| `python3 weltdb.py dokumentart ["<Name>"]` | Dokumentart einer Notiz, ohne Namen die Zahl je Art |
| `python3 weltdb.py pruefen` | Widersprüche: Lebensdaten gegen Status, Jahre desselben Ereignisses auch gegen die Kriegschronik, Kopf gegen Steckbrief und Tabelle |
| `python3 weltdb.py selbst [--bericht DATEI]` | Selbstprüfung nach Leitfaden, Abschnitt 7 |
| `python3 weltdb.py stand` | Zahlen der Datenbank |

Von der Selbstprüfung laufen die Teile 1, 2, 3, 4 und 6. Die Teile 5, 7, 8 und 9 brauchen Kapitel, Adressen, Karten und Pläne, die es in dieser Welt nicht gibt.

Die Nachtprüfung dieser Welt läuft getrennt von den anderen Welten: `python3 -I .github/nachtpruefung/nacht.py lauf . --welt Klonkriege` im Hauptordner des Vaults.

## Was gelesen wird

| Ordner | Art und Kürzel | Form |
|---|---|---|
| `Charaktere/` | Person `P` | Kopf (`fraktion`, `gruppe`, `heimat`, `status`), Steckbrief `> **Feld:** Wert`, Beziehungen `- [[Name]]: Grund` |
| `Gruppen/`, `Personen/` | Organisation `O` | Tabelle `Merkmal / Angabe`; Verhältnis zu anderen Gruppen als Tabelle mit Link in der ersten Spalte |
| `Völker/` | Volk `O` | Tabelle `Merkmal / Angabe`; Heimat aus dem Kopf; Personen gehören über ihre `spezies` dazu, verglichen mit Name und Aliasen des Volkes |
| `Kriegschronik.md` | Geschehen `C` | `## 22 VSY`, darunter `- **Ereignis:** Text` in der Reihenfolge des Krieges |
| `Planeten/<Region>/` | Planet `G`, Region `G` | Tabelle `Merkmal / Angabe`; Region aus dem Kopf |
| `Raumschiffe/<Klasse>/` | Schiff `FZ`, Raumstation `B` | Tabelle `Merkmal / Angabe`; `Raumstationen` ergibt die Art Station |
| Planetennotizen | Ereignis `E` | `- **Schlacht von … (19 VSY):** Text`, auch Belagerung, Übernahme, Invasion, Mission, Verteidigung, Gefecht, Blockade, Bürgerkrieg |
| alle Notizen | Zeitleiste `H` | jeder Listenpunkt mit einer Jahreszahl in VSY oder NSY |

Eine Notiz in einem anderen Ordner meldet die Selbstprüfung als Fehler, bis es für sie eine Lesestelle gibt. Eigene Charaktere mit demselben Aufbau in `Charaktere/` werden ohne Änderung gelesen.

## Tabellen

| Tabelle | Inhalt |
|---|---|
| `ding`, `alias`, `eigenschaft` | Dinge mit Kennung, ihre Namen, ihre Felder |
| `beziehung` | `mitglied_von`, `fuehrt`, `stammt_von`, `schueler_von`, `liegt_in`, `gehoert_zu`, `sitz_in`, `beschrieben_in`, `geschah_an`, `beteiligt_an`, `bewohnt`, `vom_volk` |
| `verbindung` | Beziehungen zwischen Personen und zwischen Gruppen, mit Grund |
| `zeitleiste` | datierte Einträge, 19 VSY steht als -19 |
| `chronik` | Kriegschronik mit laufender Nummer, Jahr und Verweis auf das Ereignis der Planetennotiz |
| `vergabe` | Namensteile der Personen |
| `abschnitt`, `fundstelle`, `dokument` | Abschnitte mit Volltextsuche, Nennungen, Dokumentart |
| `leitfaden`, `leitfaden_abschnitt`, `leitfaden_form`, `leitfaden_frage` | Leitfäden, getrennt von der Welt |
| `meta` | Zeitpunkt des Baus und Meldungen beim Bauen |
