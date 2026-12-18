# Hybridprüfung Firbrook – Option B

Unabhängige technische Prüfung mit Python-Standardbibliothek, ohne KI-API. Workflow manuell oder täglich 02:00 Europe/Berlin (zwei UTC-Cron-Auslöser, Zeitzonenfilter; am Frühlingswechsel 01:00, am Herbstwechsel zweite 02:00). GitHub kann verzögern. Nur eigene technische Berichte werden geschrieben. Bei konkurrierenden Pushes schlägt der Push bewusst fehl; kein Force-Push. Claude bleibt unverändert.

Start lokal aus Repository-Wurzel: python3 .github/chatgpt-kanonpruefung/pruefen.py --selftest und danach python3 .github/chatgpt-kanonpruefung/pruefen.py.

ChatGPT 03:00 Europe/Berlin: zuerst Technische_Pruefung/latest.json lesen, Datum, Quellcommit, Fehler und Abdeckung kontrollieren. Fehlende/veraltete technische Ergebnisse ausdrücklich melden. Kandidaten an Primärquellen und Ausnahmenregister prüfen, Änderungen seit eigenem semantischem Stand unabhängig prüfen, Tiefenrotation und Claude-Abgleich wie bisher. Technischer Stand ist kein semantischer Prüfstand. Keine automatische Schließung von Befunden.

Version 0.1: Inventar/Hash, JSON-/Python-Syntax, ID-Eindeutigkeit, Weltjahr-Alter der sieben Hauptfiguren, einfache Wikilink-Ziele, explizite gleichmonatige Rennwochenenden mit Jahr, eng definierte Massenbilanz. Regeln können null Treffer haben; das ist keine vollständige inhaltliche Prüfung. Karten/Natur und Stichwort-Einzelprüfung ausgeschlossen; gemischte Bände nur mit eng definierten Regeln. Alias-/Ankerauflösung, Beziehungsgraph, vollständige Kalenderregeln, Institutionen und weitere Rechenregeln sind Ausbauaufgaben. Keine Behauptung vollständiger semantischer Abdeckung. Bei Fehlern Status partial und nonzero exit.
