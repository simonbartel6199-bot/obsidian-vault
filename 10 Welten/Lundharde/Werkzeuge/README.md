---
dokumentart: leitfaden
---
# Werkzeuge der Lundharde

*Aus Firbrook übernommen (30.12.2026) und an die Bände der Lundharde angepasst. Arbeitswerkzeug, kein Kanon. Kein Werkzeug schreibt in die Bände; einzige Ausnahme ist `jahreswechsel.py`, das nur auf Simons Ansage läuft. Alle Befehle im Ordner `10 Welten/Lundharde/Werkzeuge`, nur Python 3.*

**Weg der Daten:** Bände → Erzeuger → Stichwortnotizen → Weltdatenbank → Prüfungen und Szenenpaket. `quellen.py` sagt allen, welche Bände, Orte und Organisationen es gibt; kommt etwas dazu, wird nur diese Datei ergänzt.

## Nach Änderungen an den Bänden

- Nach jedem Push läuft `pflege.py` von selbst (GitHub Action „Weltdatenbank Lundharde“) und committet das Ergebnis auf `main`.
- `python3 pflege.py` – dasselbe von Hand: führt alles nach und schreibt den Bericht „00 Inbox/Datenbank Lundharde“
- `sh alle_notizen.sh` – nur die Stichwortnotizen und die Datenbank

| Skript | Was es tut |
|---|---|
| `personen.py`, `personen_notizen.py` | alle Menschen mit Alter aus den Bänden, je Mensch eine Notiz |
| `personen_ids.py` | feste Kennungen (LU-P-00001 …), nie neu vergeben |
| `bauwerke_notizen.py` | je Eintrag des Gebäudeführers eine Notiz (R-, N-, K-) |
| `abschnitt_notizen.py` | Orte, Straßen, Organisationen, Vereine, Höfe, Natur, Feste, Ereignisse, Sagen |
| `hub_notiz.py`, `nachbearbeitung.py`, `eigenschaften.py` | Übersichten, Querverweise, Felder für die Tabellen |
| `pruefen_personen.py` | jedes Stichwort wörtlich im Band, jeder Link mit Ziel |

Notizen mit dem Tag `handgepflegt` bleiben, wie sie sind. Heißt in einer anderen Welt schon eine Notiz gleich, bekommt die hiesige den Zusatz „(Lundharde)“.

## Nachschlagen

- `python3 namen.py pruefen "<Name>"`, `vorschlag w 34`, `vorschlag w 34 koog`, `zaehler` – liest das [[Namensregister_der_Lundharde|Namensregister]]; `zaehler --schreiben` setzt dort die Zähler neu (macht `alle_notizen.sh`), der Vorrat wird von Hand ergänzt
- **Eine Karte für alles:** `python3 plan.py finde "<Text>"`, `messen "<A>" "<B>"` (Luftlinie, zu Fuß, mit dem Auto, auch von Ort zu Ort), `umkreis "<A>" [Meter]`, `karte "<A>" [Meter] [Datei]` (kleiner Ausschnitt, auch fürs Handy), `pruefen`; liest `Plaene/Gesamtkarte_Lundharde.svg` und die beiden Register
- Einzelne Pläne: `python3 plan.py liste`, `orte <Plan>`, `messen <Plan> "<A>" "<B>"`
- `python3 termine.py tag JJJJ-MM-TT`, `tagesplan JJJJ-MM-TT`, `pruefen` – rechnet die Regeln der Jahrbücher und des Kreisterminkalenders
- `python3 sonne.py tag JJJJ-MM-TT` · `python3 wetter.py blatt --ab "JJJJ-MM-TT HH:MM"`, `pruefen` – Wetter nach dem Klima der Lundharde, verglichen mit dem Band

### Weltdatenbank

`welt.db` baut sich selbst neu, sobald ein Band neuer ist, und liegt nicht in git. Feste Kennungen: `welt_ids.json`.

| Befehl von `weltdb.py` | Antwort |
|---|---|
| `bauen` · `stand` | neu bauen · Zahlen der Datenbank |
| `ding "<Name>"` · `wer "<Name>"` · `suche "<Wörter>"` · `nachsehen "<Stichworte>"` | ein Ding · alle, auf die der Name passt · Volltext · Dinge, Regeln und Bände zusammen |
| `zahl "<Wort>"` · `bauform "<Bauwerk>"` · `offen "<Ort>"` | Zahlenregister · Baujahr und Stil · Öffnungszeiten |
| `termine JJJJ-MM-TT` · `feiertage JAHR` · `wetter JJJJ-MM-TT` | Termine · Feiertage (bis zur Festlegung nur die bundesweiten) · Wetterchronik |
| `dokumentart "<Dokument>"` · `leitfaden "<Wörter>"` · `formen "<Typ>"` · `checkliste "<Typ>"` · `gedeckt "<Text>"` | Kanonstatus · Leitfäden des Vaults · Ausnahmenregister |
| `selbst` · `pruefen` | Selbstprüfung · Widersprüche im Kanon |

**Sobald es Hauptfiguren und eine Geschichte gibt:** `geschichte` · `wo` · `anwesend` · `straenge` · `weiss` · `weiss_nicht` · `alltag` · `fahrzeuge` · `geburtstage`

**Bleiben leer, solange die Lundharde keine passenden Bände oder Pläne hat:** `achsen` · `zeitleiste` · `entfernung` · `halt` · `fahrt` · `betrieb` · `spiele` · `zonen` · `rennen` · `starter`

## Erzählen

Reihenfolge: [[Kurzanleitung_Werkzeuge_Erzaehlen_Lundharde|Kurzanleitung]].

- `szene.py` – Szenenpaket; `kapitel_pruefen.py` und `faktenabgleich.py` – prüfen einen Abschnitt; `werwo.py` – wer ist wann wo; `tagesblatt.py` – Wetter und Termine der nächsten sieben Tage
- Die Hauptfiguren kommen aus dem [[Projektblatt_Storytelling_Lundharde|Projektblatt Storytelling]], Kapitel 2.

## Prüfen und Ordnung

- `inhalt_pruefen.py`, `gebaeude_pruefen.py`, `planraeume.py`, `entwuerfe.py liste`, `kanonchronik.py`
- `jahreswechsel.py` – macht alle ein Jahr älter. Ändert Bände, nur auf Ansage.

## Pläne

Jeder Plan in `Plaene/` hat sein Skript neben sich; `python3 <Plan>.py` schreibt die SVG neu. Die Zeichenbefehle stehen in `Plaene/planlib.py`. Geändert wird das Skript, nicht die SVG.

**Gesamtkarte:** `Plaene/Gesamtkarte_Skript.py` zeichnet Langby im Maßstab 1 : 1, `Plaene/Gesamtkarte_Reetum.py` zeichnet Reetum, `Plaene/Gesamtkarte_Nesborg.py` Nesborg, `Plaene/Gesamtkarte_Frederikskoog.py` Frederikskoog mit Kleinem Hafen, `Plaene/Gesamtkarte_Sandhoern.py` Sandhörn, `Plaene/Gesamtkarte_Norderhavn.py` Norderhavn, `Plaene/Gesamtkarte_Bakenoog.py` Bakenoog, `Plaene/Gesamtkarte_Holtum.py` Holtum, `Plaene/Gesamtkarte_Osterlund.py` Osterlund, `Plaene/Gesamtkarte_Lundseeinseln.py` Schloßwerder und Fischerwerder, `Plaene/Gesamtkarte_Camping.py` die beiden Campingplätze, `Plaene/Gesamtkarte_Hoefe.py` die zwanzig Höfe und `Plaene/Gesamtkarte_Verkehr.py` Straßen, Bahn, Fähren und Buslinien zwischen den Orten dazu; jedes Skript lädt die vorigen, zusammen schreiben sie `Strassenregister.json` und `Haltestellen.json`. Nach jeder Änderung `Gesamtkarte_Verkehr.py` starten, das erledigt alle 38 Blätter. Danach `Plaene/Gesamtkarte_Lundharde.py` starten (mit `--alles` beides in einem Lauf): Es setzt die Blätter zu der einen Karte `Gesamtkarte_Lundharde.svg` zusammen und zeichnet selbst nichts Neues. `python3 strassenregister.py adresse X Y`, `nummer`, `strasse`, `suche`, `weg "<Adresse>" "<Adresse>"`, `pruefen`, `schreiben` (erneuert [[Strassenregister_Lundharde]]).

## Nicht übernommen

Skripte aus Firbrook, die an Orten oder Bänden hängen, die es hier nicht gibt: Motorsport, Eishockey, Ligen und Spielpläne, Themenkarten (Gestein, Lawinen), Straßennetz (`wege.py`, `karte_db.py`), `einsatzkleidung.py`, `menschen.py` und `person.py` (Personentabellen der Viertelbände), die Weltseite, die Grafiken und die Testfälle.
