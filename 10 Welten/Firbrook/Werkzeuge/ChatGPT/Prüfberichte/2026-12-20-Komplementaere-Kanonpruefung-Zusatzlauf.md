# Komplementäre Kanonprüfung 20.12.2026 – manueller Zusatzlauf

**Teilprüfung; keine vollständige Kanonprüfung.** Auftrag: erneuter Lauf nach fehlgeschlagenem Zugriff. Ausschließlich Firbrook. Tatsächlicher Pfad `10 Welten/Firbrook/`; der verkürzte Pfad `Firbrook/` lieferte HTTP 404. GitHub-Connector funktioniert; lokaler Clone schlug wegen SSL-Zertifikatskette fehl. Keine Umgehung, stattdessen commitfeste API und JS-Gegenproben.

## Prüfgrundlage und Änderungsstatus

- Default-Branch main, Primärquellcommit: `51976e59c5d68d84182d5b22cc66a183f1aec7b9`.
- Eigener letzter semantischer Teilstand: `c4a2c9df628f9fc887e69413eb5a49e0e45f1590` (18.12.). Unveränderte Änderungsbasis: `6942bb328117ed424d2b810e4e6e89dde34c384c`; wegen Restprüfung nicht hochsetzen.
- Technischer Quellcommit: `3c4dc3c306cffddd3f9cef7ec7b0937588049066`, Bericht vom 20.12., 02:45 Uhr MEZ.
- Claude-Quellcommit: `7a925d718e08fe3fd9bc2b0fbe9796fd9d22554c`, Nachtbericht 20.12. Zwischen technischer/Claude-Grundlage und aktuellem Stand keine Änderungen an Primärdokumenten; verbleibende Änderungen Berichte/Prüfstände/Aufräumen.
- Umfang: 1, 2, 3, 6, 7, 8; keine Geografie/Kartografie, Naturplausibilität, Kalenderkollisionen oder eigenständige Nebenfigurenprüfungen.
- Regelwerk, Rahmenfestlegung, Ausnahmenregister, letzter eigener Prüfstand/Berichte, aktuelle technische Ausgabe und Claude-Struktur berücksichtigt. Ausnahmen für externe Fachleitfaden-Links (Ausnahmenregister Z.89) und historische gälische Namensformen anerkannt. Stadtgespräch-Gerüchte ausgenommen; keine vollständige semantische Prüfung dieses Netzes.

## Tatsächlich ausgeführte Gegenproben

- Vollständige Git-Trees: 202 veränderte Dateien (166 Firbrook) seit c4a2c9df, 586 (516 Firbrook) seit unveränderter Änderungsbasis 6942bb32, inklusive generierter und gelöschter Dateien; 84 Firbrook-Dateien abgerufen, 54 davon verändert, 31 alte/aktuelle Inhalte bzw. ID-Datei verglichen. Inhalte gezielt und nicht vollständig semantisch geprüft.
- Technischer Bericht 20.12.: 115/115 ausgewählte Dateien, 244 Regelzeilen, 879 Linkchecks, 1569 IDs, 7 Alterschecks, 11 Wochenendchecks, 2 JSON- und 2 Syntaxchecks, keine Ausführungsfehler; fünf Massenregeln ohne Datensätze. Quellbaum seit technischem Commit ohne geänderte Primär-/Eingabedokumente. Nicht selbst als Python ausgeführt.
- Eigener JS-Abgleich: 1569 IDs eindeutig, 1562 alte ID↔Name-Paare erhalten, 7 neue IDs, 27 fehlende Notizzielpfade sämtlich verwaist; alle sieben Vollprofil-IDs aktiv und namensgleich.
- Alle 7 Geburtstage/Alterswerte gegen Kalender und Stimmenbuch; 28 Stimmfelder exakt gleich, 21 von 21 Paaren in Netzwerkübersicht vorhanden und eindeutig; kein vollständiger semantischer Netzgraph.
- 34 Bischofsamtszeiten, 33 frühere Bischöfe, alle Übergänge lückenlos; 70 datierte Dienstplanzeilen auf Wochentag geprüft, keine Abweichung; 8 Personalposten 329, Zeitannahme Sonntag separat beanstandet; technischer Regex bei fünf Fuhrparkbänden reproduziert (0 Treffer).
- 12 Altbefunde geschlossen, 1 durch Ausnahme gedeckt; FB-CGPT-TECH-0001 und FB-CGPT-0027 nachgeprüft; 12 neue IDs: 9 bestätigt (davon 6 Claude-Gegenprüfungen und 3 eigenständig, darunter Redaktion/Prüfmethodik), 3 unklar. Keine eigenständige erste Entdeckung für Claude-Befunde.

## Nachgeprüfte Altbefunde

- **FB-CGPT-0001 – behoben.** Die gewichtete Mittelung der Teilgebietsmediane ist entfernt; die Schätzung des Durchschnitts wird nun ausdrücklich aus den Altersgruppen hergeleitet. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L19-L58
- **FB-CGPT-0002 – behoben.** Die 700 Stadt-Einpendler werden in 300 aus Ortsgemeinden und 400 von außerhalb des Tals zerlegt; 2.600 Arbeitsplätze von außerhalb des Viertels sind ausdrücklich so benannt. Ausschließlich statistische Bezugsgrößen geprüft, keine räumlichen Grenzen oder Wege. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L77-L80 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L196 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L16 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L43
- **FB-CGPT-0003 – behoben.** Ortsband und Geschichtsbuch nennen Matugena übereinstimmend die Frau des verbannten Cintugnatos; kein unbelegter Witwenstatus mehr. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L242-L244 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Ortsband_Neelville.md#L20 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Ortsband_Neelville.md#L39
- **FB-CGPT-0004 – behoben.** In den Jahren nach 1220 werden Leute in die Werkstätten der Meister gesetzt, nicht mehr in Zünfte; einzelne Käsergilde 1220 ist von allgemeinem Zusammenschluss 1458 unterscheidbar. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L71-L72 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L470 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L548
- **FB-CGPT-0008 – behoben.** Bischofsliste beginnt jetzt um 1240 wie das Geschichtsbuch. 34 Amtszeiten ohne Lücke am Übergang, 33 frühere Bischöfe passen zu 33 Nischen. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L480 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Kathedrale.md#L528-L565 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Kathedrale.md#L419
- **FB-CGPT-0013 – behoben.** Fischer um 900 fischen für die Leute unter der Burg, nicht für den erst um 1180 entstehenden Markt. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Viertelband_West.md#L38 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L454
- **FB-CGPT-0018 – behoben.** 1817 steht ausdrücklich Freiwillige Feuerwehr, nicht jegliche Feuerwehr; 1862 Gründung nach Vorgänger-Pflichtfeuerwehr. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L686 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L712 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Organisationsband_Feuerwehr.md#L34
- **FB-CGPT-0020 – behoben.** Geschichtsbuch unterscheidet die bestehende Steinhalle ausdrücklich von zusätzlichen Holzhallen; Burgbuch datiert erste Steinhalle um 30 v. Chr. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L266 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Burg.md#L2385
- **FB-CGPT-0026 – durch Ausnahme gedeckt.** Heutige gälische Schreibung für vorgeschichtliche Namen ist ausdrücklich zugelassen; eigener Halbsatz im Geschichtsbuch, keine externe Sprachprüfung. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Ausnahmenregister.md#L24 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L200
- **FB-CGPT-0035 – behoben.** Reine Kapazitätsrechnung, keine Strecken-/Kartografieprüfung: 60 Personen × 60/10 = 360 Personen je Stunde und Richtung, jetzt genau so angegeben. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Nahverkehr.md#L23 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Nahverkehr.md#L285-L287
- **FB-CGPT-0044 – behoben.** Rhiannons Vollprofil nennt Dónal als ersten Ansprechpartner und Cilian als hinzugeholten Fachkundigen, wie bei Cilian und im Personenband. Kein eigenständiger Nebenfiguren-Check. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vollprofil_Rhiannon_MacPherson.md#L88 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vollprofil_Cilian_MacPherson.md#L73 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Buch_der_Menschen_Firbrook.md#L797
- **FB-CGPT-0047 – behoben.** Der überholte Arbeitsvermerk in der Fensterbeschreibung wurde entfernt. Nur redaktionelle Nachprüfung, keine Grundriss- oder Kartengeometrieprüfung. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Hausbuch_Groppenstrasse_14.md#L57
- **FB-CGPT-0048 – behoben.** Café La Brioche steht nun übereinstimmend im Vollprofil, Wohnungsbuch, Personenband, Viertelband und Wirtschaftsthemenband; Ladenfront bezeichnet Bauform, nicht Nutzungswiderspruch. Quellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vollprofil_Esme_Bartel.md#L115 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Wohnungsbuch_Zunftgasse_14.md#L31 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Buch_der_Menschen_Firbrook.md#L169-L171 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Viertelband_Altstadt.md#L347 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L75

- **FB-CGPT-TECH-0001 – bestätigt.** Aktueller technischer Snapshot: 5 Regelzeilen mass_balance, alle passed, jeweils 0 checks. Strenger Regex per JS an fünf gleichartigen Eingabedokumenten nachgebildet; 0 Treffer. Alternative Textsuche erfasst u. a. Miststreuer mit 10 t Nutzlast, 5.920 kg leer, 16.000 kg Gesamtmasse (Differenz 80 kg; nicht als widersprüchlich bewiesen). https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Werkzeuge/ChatGPT/Technische_Pruefung/latest.json · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/chatgpt-kanonpruefung/pruefen.py#L117-L121 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Fuhrparkdokument_MacPherson_Hof.md#L178
- **FB-CGPT-0027 – weiterhin methodische Grenze.** Ulf-Zeitfeld 900–900 korrekt. Iantumara 1220–1336 umfasst 1336 Erwähnung ihres Grabes trotz Tod 1259; Feld ist ausdrücklich Fundstellenjahre, keine Lebenszeit. Verbesserter Generator erfasst Jahreszahlen näher am Namen, aber trennt Ereignis und retrospektive Erwähnung nicht. Verbleibende methodische Grenze, kein Primärkanonwiderspruch. https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Stichworte/Personen/Geschichte/Ulf%20Breitschulter.md#L7 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Stichworte/Personen/Geschichte/Iantumara.md#L7 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L488 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L510 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Werkzeuge/geschichte_notizen.py#L49-L76

## Neue Befund-IDs und Gegenproben

### FB-CGPT-0049 – Stimmenbuch im privaten Netz noch als offen gekennzeichnet
Kategorie: Redaktion / Erzählgrundlagen · Schwere: gering · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: unabhängig.

Primärquellen unabhängig: Das private Netz Z.9 bezeichnet das Stimmenbuch als offen. Das neue Stimmenbuch existiert, Dialogregeln Z.68–74 schreiben seine Benutzung vor; alle 28 Stimmfelder der sieben stimmen mit Vollprofilen überein.

Reproduktion: Wortlaut in privatem Netz mit dem vorhandenen Dokument und Dialogregeln vergleichen.
Unverbindlicher Vorschlag: Arbeitsvermerk durch Link auf Stimmenbuch ersetzen.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Privates_Netz_Firbrook.md#L9 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Stimmenbuch_Firbrook.md#L5-L13 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Dialogregeln_Firbrook.md#L68-L74

### FB-CGPT-0050 – Eporedorix: Rückkehr 1250 statt 1253
Kategorie: Chronologie · Schwere: mittel · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude-Hinweis, unabhängig an Primärquellen bestätigt.

Burgbuch Z.1054 datiert die Heimkehr auf 1253; Geschichtsbuch Z.420 auf 1250, Z.422–434 datiert den Folgekonflikt 1253.

Reproduktion: Beide Jahresangaben und Ereignisüberschriften vergleichen.
Unverbindlicher Vorschlag: Rückkehrjahr in Museumsbeschreibung auf 1250 berichtigen, Schlachtjahr 1253 beibehalten.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Burg.md#L1054 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L416-L424

### FB-CGPT-0051 – Pferdekopf-Banner vor dem Hauswappen
Kategorie: Chronologie / Heraldik · Schwere: gering · Status: unklar (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude nennt Widerspruch; eigene Bewertung: Verdachtsfall.

Burgbuch Z.1059 sagt, das Hauswappen habe am Tag der Schlacht noch nicht bestanden; Z.2305 beschreibt ein rotes Pferdekopf-Banner an diesem Tag, Z.88 das spätere Hauswappen mit silbernem Pferdekopf und drei goldenen Sternen. Das Banner ist nicht als vollständiges Hauswappen beschrieben; persönliches Feldzeichen kann dem dynastischen Wappen vorausgehen.

Reproduktion: Beschreibungen von Banner, Schild und Hauswappen nebeneinander lesen.
Unverbindlicher Vorschlag: Persönliches Banner vor der Schlacht und späteres dynastisches Wappen unterscheiden oder Datierung klären; nicht automatisch als Widerspruch ändern.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Burg.md#L88 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Burg.md#L1059 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Bauwerksbuch_Burg.md#L2305

### FB-CGPT-0052 – Eishockey-Torruf mit Aufstellungsruf verwechselt
Kategorie: Institutionen / Sportkultur · Schwere: mittel · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude-Hinweis, unabhängig bestätigt.

Sportthemenband Z.342 ordnet Glück auf dem Tor zu; Eishockey-Vereinsbuch Z.322 ordnet Fire in the hole dem Tor und Z.324 Glück auf der Aufstellung zu.

Reproduktion: Ereignisbezogene Rufzuordnung über beide Bände abgleichen.
Unverbindlicher Vorschlag: Torruf im Sportthemenband an Vereinsbuch angleichen.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Vereine_und_Sport.md#L342 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vereinsbuch_Eishockey.md#L322-L324

### FB-CGPT-0053 – Esmes regelmäßiger Kontakt zum Café am Park fehlt in beiden privaten Netzen
Kategorie: Personen / Beziehungsnetz · Schwere: gering · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude-Hinweis, unabhängig bestätigt.

Vollprofil Esme Z.184 und 224: Sie holt regelmäßig bei Harriet Moorhouse einen Scone. Privates Netz Z.198 und Umfeld Z.200 führen Harriet jeweils nur für Justine und Simon. Die Querverbindung betrifft Esme selbst; keine eigenständige Prüfung der Nebenfigur.

Reproduktion: Rückwärtsreferenz aus Vollprofil Esme zu den beiden Netzlisten verfolgen.
Unverbindlicher Vorschlag: Esme als regelmäßige Kundin in beiden Netzlisten ergänzen, ohne zusätzliche Beziehungsdynamik zu erfinden.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vollprofil_Esme_Bartel.md#L184 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vollprofil_Esme_Bartel.md#L224 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Privates_Netz_Firbrook.md#L198 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Privates_Netz_Firbrook_Umfeld.md#L200

### FB-CGPT-0054 – Esmes morgendliche Begegnungen vor regulärer Geschäftsöffnung
Kategorie: Personen / Betriebsabläufe · Schwere: gering · Status: unklar (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude nennt Widerspruch; eigene Bewertung: Verdachtsfall.

Umfeld Z.77–78 nennt Aufschließen der Goldschmiede und Stühle des Cafés bei Esmes Vorbeigehen; Vollprofil Z.224 lässt sie vor 6 bzw. kurz nach 7:30 gehen. Wirtschaft Z.331 nennt Tischaufstellen nach Lieferfenster um 9 und Werkstattöffnung um 10. Aufschließen kann Vorbereitung sein, Stühle sind nicht ausdrücklich Tische; einzelne Beobachtung und allgemeiner Tagesablauf können koexistieren.

Reproduktion: Zeitangaben und genaue Verben abgleichen; keine Terminkollision prüfen.
Unverbindlicher Vorschlag: Ggf. Vorbereitungszeiten oder spätere Begegnungstage präzisieren; keine gesicherte Betriebsregelverletzung.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Privates_Netz_Firbrook_Umfeld.md#L77-L78 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Vollprofil_Esme_Bartel.md#L224 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L331

### FB-CGPT-0055 – Zeitung in Justines Alltag um 4:45 vor Verkaufsbeginn
Kategorie: Personen / Institutionen · Schwere: gering · Status: unklar (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude nennt Widerspruch; eigene Bewertung: Informationslücke, nicht gesichert.

Umfeld Z.97: Zeitungsübergabe gegen 4:45; Kulturband Z.193: Zeitung um 5 an Kiosk und Bahnhof, Z.196: nächtliche Anlieferung. Verkauf an Kiosk/Bahnhof und frühere Zustellung sind nicht gleichzusetzen. Keine Routen-/Transportwege geprüft.

Reproduktion: Zeitpunkte und Vertriebskanal unterscheiden.
Unverbindlicher Vorschlag: Nur wenn dieselbe Ausgabe erst um 5 für alle verfügbar ist, Übergabezeit präzisieren; sonst als zulässige frühere Zustellung kenntlich machen.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Privates_Netz_Firbrook_Umfeld.md#L97 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Kultur_und_Medien.md#L190-L196

### FB-CGPT-0056 – Personalbedarfsannahme Straßenbahn widerspricht Sonntags-Betriebsfenster
Kategorie: Institutionen / Personalrechnung · Schwere: mittel · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude-Hinweis, unabhängig bestätigt.

Nahverkehr Z.47 rechnet täglich mit 5–24 Uhr; Z.106–109 nennt Sonntag 7–24 Uhr plus separaten Nachtbetrieb. Reguläre tägliche Fenster 19×7=133 h vs 19×6+17=131 h, ohne Nacht-/Taktgewichtung. Acht Personalposten summieren sich korrekt zu 329; Zahl nicht als falsch bestätigt.

Reproduktion: Zeitfenster arithmetisch vergleichen und 95+50+37+35+50+15+35+12 summieren. Keine Wege, Linienlängen oder örtliche Fahrzeiten prüfen.
Unverbindlicher Vorschlag: Annahme als Näherung ausweisen oder Bedarf mit Sonntags- und Nachtbetrieb neu berechnen.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Nahverkehr.md#L47-L58 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Nahverkehr.md#L105-L109

### FB-CGPT-0057 – Bahnhofsladen: eine Stunde vor oder zum ersten Zug
Kategorie: Institutionen / Betriebsablauf · Schwere: gering · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude-Hinweis, unabhängig bestätigt.

Personenband Z.255: Öffnung um fünf, eine Stunde vor erstem Zug; Wirtschaft Z.94: ab fünf, zum ersten Zug; Nahverkehr Z.207–208: Betriebsfenster ab fünf. Widerspruch der relativen Betriebszeit, nicht der Person oder eines Verkehrswegs.

Reproduktion: Direkte Öffnungsbeschreibungen vergleichen; Fahrplanfenster nur als Gegenprobe.
Unverbindlicher Vorschlag: Relativen Zeitpunkt in Personenband an die festgelegte Öffnungsregel angleichen.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Buch_der_Menschen_Firbrook.md#L255 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L94 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Nahverkehr.md#L205-L208

### FB-CGPT-0058 – Aufräumworkflow entfernt ältere eigene Prüfberichte vom Default-Branch
Kategorie: Prüfung der Prüfung / Archiv · Schwere: mittel · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: unabhängig.

Commit 51976e59 löscht u. a. den eigenen Bericht vom 17.12. und dessen technischen Snapshot; Skript Z.37–38, 67–69, 93 enthält beide ChatGPT-Berichtstypen, löscht nach zwei Tagen bis auf den neuesten je Ordner. Git-Historie bleibt, aber alte Berichte sind im aktuellen Baum nicht mehr zugänglich; stand.json referenziert sogar einen entfernten Bericht vom 15.12. Dies gefährdet die geforderte fortlaufende Abdeckung und historische Vergleichbarkeit.

Reproduktion: Vollständige Trees 3c4dc3c3 und 51976e59 vergleichen und Löschregeln lesen.
Unverbindlicher Vorschlag: Mit Simon entscheiden, ob ChatGPT-Berichte separat archiviert oder vom Cleanup ausgenommen werden; bis dahin keine Änderung des Workflows.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/aufraeumen/berichte.py#L37-L38 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/aufraeumen/berichte.py#L67-L69 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/aufraeumen/berichte.py#L93 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/workflows/berichte-aufraeumen.yml · https://github.com/simonbartel6199-bot/obsidian-vault/commit/51976e59c5d68d84182d5b22cc66a183f1aec7b9

### FB-CGPT-0059 – Benanntenzählung Neustadt und Fischerwiek zwischen Bänden nicht synchron
Kategorie: Kanon / aggregierte Registerzahlen · Schwere: mittel · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: Claude-Hinweis, unabhängig bestätigt.

Neustadt: 77 (43 Frauen/34 Männer) im Personenband vs 76 (42/34) im Viertelband. Fischerwiek: 56 (28/28), 13 Bunte Reihe vs 55 (28/27), 12 Bunte Reihe. Nur Summen der bereits vorhandenen Register geprüft, keine Einzelprüfung von Nebenfiguren oder Adressen.

Reproduktion: Kopf-/Schlusssummen zweier Bände paarweise vergleichen.
Unverbindlicher Vorschlag: Nach freigegebener Primärliste die aggregierten Zähler in den Viertelbänden synchronisieren.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Buch_der_Menschen_Firbrook.md#L243 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Viertelband_Altstadt.md#L583 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Buch_der_Menschen_Firbrook.md#L672 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Viertelband_West.md#L521

### FB-CGPT-0060 – Explizit genehmigte Ausnahme im gemeinsamen Bericht als strittig
Kategorie: Prüfung der Prüfung / Befundklassifikation · Schwere: mittel · Status: bestätigt (neu im eigenen Register) · Quelle: 51976e59c5d68d84182d5b22cc66a183f1aec7b9 · Abgleich: unabhängiger Abgleich.

Gemeinsamer Bericht 20.12. r1 Z.133–139 führt FB-GEM-000159 (gleicher Satz Burgbuch/Gebäudeführer) als strittig, nennt jedoch nur Claude mit Status durch Ausnahme gedeckt. Ausnahmenregister Z.80 deckt die wörtliche Übernahme der Bauwerkszeitleisten und Absätze explizit ab. Keine gegenteilige Primärfeststellung in dieser Berichtsposition; Klassifikation bedarf technischer Klärung, kein Kanonfehler.

Reproduktion: Abschnitt 7 des gemeinsamen Berichts gegen Ausnahme abgleichen; konkrete ID als Reproduktionsbeispiel.
Unverbindlicher Vorschlag: Wenn keine echte Gegenposition existiert, gedeckte Befunde nicht als strittig führen; Zuordnung im gemeinsamen Generator prüfen, keine automatische Änderung.
Fundstellen: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/befunde/berichte/2026-12-20-r1.md#L133-L139 · https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Ausnahmenregister.md#L80

## Claude-Abgleich und Prüfung der Prüfung

Aktuelle Quelle: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/00%20Inbox/Nachtpr%C3%BCfung%202026-12-20.md. Vor dem Lesen des Berichts wurden Primärquellen, Altfunde und die deterministischen Gegenproben ausgewertet. Claudes 0 offene Skriptbefunde sind nicht gleichbedeutend mit 0 inhaltlichen Hinweisen. Historische Rückkehrdatierung, Torruf, Esmes fehlender Kontakt, Personalbedarfsannahme, Bahnhofsladen und aggregierte Zähler bestätigt; differenzierte Bewertungen von Banner, Zeitungszustellung und Geschäftsöffnung oben.
- Milch: https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Land_Alm_und_Forstwirtschaft.md#L333-L337 lässt ausdrücklich Überschüsse der Käsereien zu. https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/B%C3%A4nde/Buch_der_Menschen_Firbrook.md#L771 und https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/10%20Welten/Firbrook/Erz%C3%A4hlgrundlagen/Privates_Netz_Firbrook_Umfeld.md#L164 belegen Hupen an Hofeinfahrt, nicht zwingend Abholung von Milch an genau diesem Hof. Kein gesicherter Widerspruch, kein eigener neuer Fehler.
- Noch nicht geprüft: historische fachliche Rüstungsdatierung und Kreuzzeichen/Rückkehrteilnehmer, Ausrufungsereignis mit räumlicher Deutung (keine Kartenprüfung), weitere geänderte Sachverhalte. Natur- und Haltestellenbefunde ausgeschlossen. Keine Einzelprüfung neu hinzugekommener Nebenfiguren. Keine eigenständige fachhistorische Externrecherche zu Rüstungen.
- Frühere Claude-Hinweise nach eigener Prüfung: 329 Beschäftigte (acht Posten), Simons Reisemobil zwei Schlafplätze (Vollprofil Z.216, Fuhrpark Z.54), Nordwest Donnerstag 19:30 am eigenen Standort plus monatlich gemeinsam (Organisationsband Z.499,645 und Terminregister Z.41), La Brioche als Café konsistent. Nicht alle früheren Claude-Hinweise geprüft.
- Claude meldet Parser-Lücken für MacPherson-Hof, Privatfahrzeuge, Stadtwerke. Die alternative Textsuche belegt weiterhin den eigenen Massenbilanz-Blindfleck; der Privatfuhrpark folgt einem anderen Schema (Fahrzeugübersicht, Besitzer, Detailabschnitte statt Funkrufname). Kein vollständiger Fuhrparkdurchlauf.
- Der gemeinsame Bericht https://github.com/simonbartel6199-bot/obsidian-vault/blob/51976e59c5d68d84182d5b22cc66a183f1aec7b9/.github/befunde/berichte/2026-12-20-r1.md führt noch den semantischen Stand 18.12. als veraltet; dieser neue Teilstand ist erst bei einem späteren gemeinsamen Lauf berücksichtigt. Eigener Befund FB-CGPT-0060 zur falschen/unklaren Statusklassifikation.

## Rest und nächste Tiefenprüfung

Nur Teilabdeckung der 166 Firbrook-Änderungen seit 18.12. beziehungsweise 516 seit der weiterhin gültigen Änderungsbasis; noch nicht alle zulässigen Änderungen, transitiven Folgen, historischen Register, institutionellen Detailbereiche, Profile und Altbefunde abgeschlossen. Die alten ausgeschlossenen Geografie-/Natur-Befunde bleiben unverändert. Die Historienrotation bleibt in Bearbeitung; als nächstes weitere zulässige historische Altbefunde und Register, danach Personen-/Institutionsnetz. Der technische Lauf von heute ist nicht neu als Python ausgeführt worden; die eigene JS-Prüfung ist eine zusätzliche unabhängige Gegenprobe.

Ausschließlich dieser neue Prüfbericht und der eigene stand.json werden per gemeinsamem Commit fortgeschrieben. Kein Kanon, keine Pläne, keine Claude-Dateien oder ältere Berichte geändert. Der eigene Prüfstand enthält weiterhin alle älteren Befunde. Ältere Dateien wurden bereits vom separaten Aufräumworkflow entfernt (FB-CGPT-0058), nicht durch diesen Lauf.
