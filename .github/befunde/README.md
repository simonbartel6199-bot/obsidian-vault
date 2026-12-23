# Befunde – gemeinsames Prüfsystem (Version 2.1)

> **Abgeschaltet am 23.12.2026.** Die Nachtprüfung von Claude hat die technische Prüfung von ChatGPT übernommen; ein gemeinsamer Bericht wird nicht mehr gebraucht. Die geplante Aufgabe „Gemeinsamer Befundbericht“ ist ausgeschaltet, die Skripte bleiben liegen.

Drei Ergebnisquellen aus zwei Prüfinstanzen prüfen denselben Kanon auf verschiedene Weise. Dieses
Verzeichnis führt ihre Befunde in einem reproduzierbaren, nachvollziehbaren Bericht zusammen.
Die unabhängigen Prüfungen bleiben unverändert: hier wird nur gelesen, nie korrigiert.

| Prüfinstanz | Methode | Ergebnisquelle |
|---|---|---|
| Claude | Inhaltlich | `00 Inbox/Nachtprüfung JJJJ-MM-TT.md`, Abschnitte „Inhaltlich (Claude)“, „Alle Befunde“ und „Durch das Ausnahmenregister gedeckt“ |
| ChatGPT | Technisch | `10 Welten/Firbrook/Werkzeuge/ChatGPT/Technische_Pruefung/latest.json` |
| ChatGPT | Inhaltlich | `10 Welten/Firbrook/Werkzeuge/ChatGPT/stand.json` + dort genannter Bericht in `Prüfberichte/` |

Technische und inhaltliche Prüfung von ChatGPT sind zwei Methoden, aber keine zwei unabhängigen
Instanzen. Damit: zwei Prüfinstanzen, drei Ergebnisquellen.

Formprüfung und Quellenabgleich laufen in der Nachtprüfung mit
(`.github/nachtpruefung/werkzeuge/form.py` und `abgleich.py`); ihre Befunde kommen mit dem Bericht von Claude.

## Aufruf

```
python3 -I .github/befunde/gemeinsam.py <vault> [--datum JJJJ-MM-TT] [--md <datei>]
        [--json <datei>] [--register <datei>] [--warte-minuten N]
```

Ohne Angaben: Datum von heute, Bericht nach `00 Inbox/Befundbericht JJJJ-MM-TT.md`,
Befunddatei nach `.github/befunde/stand/latest.json` (ein Tagesstand ist über 1 MB groß, die Geschichte steht
in git; mit `--json <datei>` zusätzlich dorthin), Register `.github/befunde/register.json`.
Jeder Lauf legt zusätzlich eine Archivfassung unter `.github/befunde/berichte/JJJJ-MM-TT-rN.md` ab;
gleicher Inhalt ergibt dieselbe Revision, neue Ergebnisse eine neue.

`--warte-minuten N` wartet bis zu N Minuten in Minutenabständen darauf, dass fehlende Ergebnisquellen
für den Zyklus eintreffen. Es gibt keine unbegrenzte Warteschleife: nach Ablauf entsteht ein
vorläufiger Bericht, der die fehlende Quelle ausdrücklich nennt. Treffen später Ergebnisse ein,
entsteht eine neue Revision desselben Tages.

## Ablauf

1. **sammeln** (`quellen.py`) – liest alle drei Ergebnisquellen, prüft jede Eingabe, bildet je Quelle
   einen Metadatensatz (Datum, Beginn/Ende soweit bekannt, geprüfter Commit, Berichtscommit,
   Laufstatus, Alter, Aktualität, Umfang, Vollständigkeit, Fehler) und eine Abdeckungsangabe.
   Fehlende oder defekte Dateien werden als Fehler geführt, nie als leere Befundliste.
2. **Ausnahmen zuordnen** (`ausnahmen.py`) – prüft je Befund, ob eine genehmigte Ausnahme aus dem
   Ausnahmenregister greift. Nennt die Dokumentspalte Bände in Backticks, muss jedes Dokument des
   Befunds darunter fallen (`*` als Platzhalter, z. B. `Viertelband_*.md`); ein Eintrag für zwei Bände
   deckt also keinen Befund, der fünf nennt. Nötig sind Dokumentdeckung **und** Elementdeckung (mindestens drei
   gemeinsame bedeutungstragende Wörter und ein Drittel des Elements). Bloße Wortähnlichkeit
   unterdrückt keinen Befund; unklare Fälle bleiben als Prüfbedarf sichtbar.
3. **gruppieren** (`zuordnung.py`) – ordnet Befunde demselben Sachverhalt zu, wenn die Ähnlichkeit
   hoch genug ist, und weist vier Stufen aus: `identisch` (hohe Sicherheit, wird zusammengeführt),
   `wahrscheinlich`, `verwandt`, `verschieden`. Nur `identisch` wird automatisch gruppiert.
4. **Register führen** (`register.py`) – vergibt stabile IDs (`FB-GEM-000001`), führt Verlauf,
   Mitglieder, Bewertungen und Ausnahmen fort und markiert verschwundene Befunde als
   `Nicht erneut geprüft`, niemals automatisch als `Behoben`.
5. **Bericht** (`bericht.py`) – baut die 16 Kapitel, kennzeichnet den Bericht als vorläufig, solange
   eine Ergebnisquelle fehlt, und weist Prüfabdeckung und technische Grenzen aus.

## Datenmodell

Ein Befund ist ein Wörterbuch mit 21 Feldern (`schema.json` beschreibt sie im Einzelnen):
`id`, `original_ids`, `source`, `method`, `category`, `title`, `description`, `severity`,
`status`, `confidence`, `files`, `locations`, `entities`, `evidence`, `source_commit`,
`first_seen`, `last_seen`, `last_verified`, `proposal`, `reviews` sowie dem Feld `original`
für den unveränderten Ursprungsdatensatz.

- Fehlende Angaben werden als `unbekannt` ausgewiesen, nicht geschätzt und nicht erfunden.
- `severity_original` und `status_original` halten die Bewertung der Quelle unverändert fest.
  Die gemeinsame Skala lautet Kritisch, Hoch, Mittel, Gering, Hinweis, Unbekannt; es gibt keine
  stille Einebnung abweichender Einstufungen.
- Statuswerte: Neu, Offen, Bestätigt, Strittig, Verdachtsfall, Informationslücke, Durch Ausnahme
  gedeckt, Bewusst offengelassen, Zurückgestellt, Außerhalb des Prüfumfangs, Behoben, Widerlegt,
  Nicht erneut geprüft.
- Sagen die Prüfinstanzen Verschiedenes und hat eine davon „Durch Ausnahme gedeckt“, gilt die Ausnahme (Ausnahmenregister geht vor); sonst „Strittig“.
- Ursprungs-IDs werden unverändert übernommen (`ChatGPT` liefert `FB-CGPT-…`/`FB-MECH-…`).
  Der Claude-Bericht hat keine eigenen IDs; seine Befunde erhalten eine inhaltsbasierte Ersatzkennung
  `FP-…`; sie ist in den technischen Grenzen als Ersatzkennung ausgewiesen.

## Zuordnung

Merkmale je Befund: Wortmenge (normalisiert, ohne Füllwörter), Dokumente, Zeilennähe, Kategorie,
Entitäten, Zahlen, Titel. Die Ähnlichkeit ist eine gewichtete Summe plus Jaccard-Koeffizient der
Wortmengen. Zusätzlich gilt:

- Getrennte Entitäten (etwa zwei verschiedene Personen) schließen eine Zusammenführung aus.
- Getrennte Zahlen erlauben höchstens `wahrscheinlich`.
- Für `identisch` müssen Wortlaut **und** mindestens zwei weitere Merkmale deutlich passen; gleiche
  Kategorie im gleichen Dokument allein genügt nicht.
- Gruppen entstehen nur um einen Keim; es gibt keine transitive Verkettung, die unterschiedliche
  Sachverhalte zusammenzieht. Originalbefunde werden nie gelöscht.
- Jede Gruppe trägt eine stabile ID aus dem Register. Sie überlebt neue Instanzen, geänderte
  Formulierungen, verschobene Zeilen, geänderte Schweregrade, Schließung und Wiederauftreten, weil
  die Zuordnung über Ursprungs-IDs und Registereinträge fortgeschrieben wird.

## Register

`register.json` (Schema 2) enthält `zaehler`, `befunde` (je `FB-GEM-…` mit Titel, Beschreibung,
Status, Schweregrad, `verlauf`, `mitglieder`, `reviews`, `ausnahme`) und `zuordnungen`
(`"Quelle|Methode|Ursprungs-ID" → FB-GEM-…`). Gelöste Befunde bleiben erhalten; Berichte und Stände
werden nicht überschrieben, sondern als Revisionen ergänzt.

## Unabhängigkeit

Je Befund wird ausgewiesen, welche Instanzen ihn unabhängig fanden, welche ihn übernommen haben
(Wortlautgleichheit ab Jaccard 0,85 mit mindestens sechs gemeinsamen Wörtern), welche ihn anders
bewerteten und welche ihn nicht prüften. Zwei Methoden derselben Instanz zählen nicht als zwei
unabhängige Bestätigungen; eine Mehrheit bestätigt nichts automatisch.

## Prüfabdeckung

Je Quelle werden, soweit angegeben, gegenübergestellt: inventarisierte, gelesene, technisch
geprüfte, inhaltlich geprüfte und übergreifend geprüfte Dokumente, ausgeführte Regeln, tatsächlich
geprüfte Datensätze, fehlgeschlagene Regeln, Regeln ohne Datensatz und nicht geprüfte Bereiche.
Unbekannte Werte bleiben unbekannt und werden nicht rechnerisch ergänzt. Eine Regel mit null
Datensätzen ist kein Nachweis eines geprüften Sachverhalts. Eine vollständige technische Prüfung ist
keine vollständige semantische Prüfung.

## Tests

```
python3 -m unittest discover -s .github/befunde/tests -v
```

Die Tests decken die im Auftrag genannten Situationen ab: gleicher Befund in anderer
Formulierung, zwei verschiedene Befunde im selben Dokument, fehlende Prüfinstanz, defektes JSON,
veralteter Bericht, widersprüchliche Bewertungen, wiederauftretender behobener Befund,
verschwundener Befund ohne Nachprüfung, ausnahmengedeckter Befund, bewusst ausgeschlossener Bereich,
Regel ohne Datensatz, unterschiedliche Commitstände, mehrere Berichte am selben Tag, Erhalt der
Ursprungs-IDs und stabile IDs sowie technische und inhaltliche ChatGPT-Prüfung als eine Instanz.

## Technische Grenzen

- Die Zuordnung ist eine Heuristik aus Wortlaut, Dokument, Zeile, Kategorie, Entitäten und Zahlen.
  Inhaltlich gleiche Sachverhalte mit ganz anderer Formulierung werden nicht sicher erkannt; sie
  bleiben getrennt und erscheinen höchstens als mögliche Überschneidung.
- Ob eine Instanz einen Befund übernommen hat, wird aus Wortlautgleichheit geschlossen. Das ist ein
  Indiz, kein Beweis.
- Der Claude-Bericht liefert keine eigenen Befund-IDs; dort greift die
  Ersatzkennung `FP-…`, die an den Wortlaut gebunden ist.
- Angaben zur Prüfabdeckung sind nur so genau wie die Selbstauskunft der Quellen.
- Die Kanonhoheit bleibt beim Auftraggeber. Das System schlägt vor, es korrigiert nichts.
