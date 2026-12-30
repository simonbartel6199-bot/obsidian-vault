---
typ: arbeitsdokument
tags: [werkzeuge, grafiken]
---
# Grafiken und Lesefassungen

Erzeugt Übersichtsgrafiken (SVG, HTML) und kurze **Lesefassungen** (Markdown) nach `10 Welten/Firbrook II/Grafiken/`. Sie sind kein Kanon und keine Quelle: maßgeblich bleiben die Bände und Erzählgrundlagen. Sie dienen als schneller Überblick vor dem Erzählen; die Lesefassungen sind kürzer als die Quellen.

| Skript | Quelle | Ausgabe | Stand |
|---|---|---|---|
| `stadtkalender.py` | `Erzählgrundlagen/Terminkalender.md` | `Grafiken/Stadtkalender/`, `Lesefassung_Stadtkalender.md` | bei jedem Lauf ganz neu gelesen |
| `persoenliche_kalender.py` | `Erzählgrundlagen/Persoenliche_Terminkalender.md` | `Grafiken/Persoenliche_Kalender/`, `Lesefassung_Persoenliche_Kalender.md` | Personenseiten und Lesefassung neu gelesen; Wochenrhythmus, Rennwochenenden, Monate, Begegnungen von Hand (BASIS) |
| `beziehungsnetz.py` | `Erzählgrundlagen/Privates_Netz_Firbrook.md` (heutiger Stand), `Arbeitsdokumente/Beziehungsverlauf.md` (Veränderungen) | `Grafiken/Beziehungsnetz/` (HTML, SVG), `Lesefassung_Beziehungsnetz.md` | bei jedem Lauf ganz neu gelesen, nichts von Hand im Skript |
| `feuerwehr_organigramme.py` | Fachleitfaden Feuerwehr, Organisationsband Feuerwehr | `Grafiken/Feuerwehr/`, `Lesefassung_Feuerwehr.md` | fest |
| `funkkommunikation.py` | Fachleitfaden Feuerwehr | `Grafiken/Feuerwehr/Funkkommunikation.svg` | fest |

**Veraltet:** Weicht eine Quelle von den von Hand gesetzten Teilen ab, steht oben in HTML und Lesefassung „Veraltet“ mit den Abweichungen. Dann die Quelle lesen und die Hand-Teile im Skript nachziehen (nach Simons OK).

**Beziehung ändern** (Simon, 30.12.2026: „flexibel auf Veränderungen der Dynamik zwischen Personen anpassbar“): Ein Befehl ändert das Private Netz, trägt die Veränderung in den Verlauf ein und zeichnet neu. Danach das Private Netz lesen und die Texte des Paars nachziehen; Inhalte entscheidet Simon.

    python3 beziehungsnetz.py aendern Seraphina Fiora tragend --am 2027-02-14 --stimmung vertrauter --ausloeser "…"

Stufen: tragend, vorhanden, lose, fremd · `--richtung beide|hin|her` · `--text` für den Satz zum Paar (Pflicht, wenn sich zwei kennenlernen). `beziehungsnetz.py pruefen` meldet fehlende Paare und Verlaufszeilen, die nicht zum Privaten Netz passen; dieselben Hinweise stehen oben in der Grafik. Neue Hauptfiguren und Orte kommen von selbst dazu, sobald sie im Privaten Netz stehen.

**Mitlesen und fragen** (Simon, 30.12.2026: „dass es anhand der Chronik bzw. der mitgeschrieben Geschichte erkennt, bzw. mich dann fragt ob sich was verändert hat und es dann selbst einträgt“): `beziehungsnetz.py fragen` (Teil `beziehungsfragen.py`) durchsucht Chronik und Kapitel und schreibt je Paar eine Frage mit den Fundstellen nach `Arbeitsdokumente/Beziehungsfragen`. Simon kreuzt an oder antwortet im Chat (`antworten`); der nächste Lauf trägt es ein. Läuft in `pflege.py` nach jedem Push, offene Fragen stehen auch im Bericht in 00 Inbox. Das Skript erkennt nur Zeichen (erste Begegnung, Wörter für Nähe, Streit, Versöhnung, Anrede, häufiges Zusammentreffen); was Claude beim Lesen darüber hinaus versteht, kommt mit `vormerken` als Frage dazu. Wörter ergänzen: Liste ZEICHEN. Beantwortete Stellen merkt sich `beziehungsfragen.json`.

**Laufen:** `sh alle_grafiken.sh`; läuft am Ende von `Werkzeuge/alle_notizen.sh` mit und als GitHub Action `.github/workflows/grafiken.yml`, wenn sich eine Quelle oder ein Skript ändert.

**Herkunft:** grafische Vorlagen von ChatGPT (16.12.2026): `Firbrook_Terminkalender.py`, `Firbrook_Beziehungsnetz.py`, `Firbrook_Feuerwehr_Organigramme.py`, `Firbrook_Funkkommunikation.py` und `Werkzeuge/ChatGPT/persoenliche_terminkalender.py` (bleibt dort unverändert). Umgebaut von Claude, damit sie die Quellen bei jedem Lauf lesen. Die von Hand gesetzten Beschreibungen sind ChatGPTs Lesart und nicht gegen den Kanon geprüft.
