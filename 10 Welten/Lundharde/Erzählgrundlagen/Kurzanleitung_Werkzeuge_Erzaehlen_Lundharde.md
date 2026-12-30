---
typ: arbeitsdokument
welt: "[[Lundharde]]"
tags: [erzaehlen, werkzeuge]
dokumentart: leitfaden
---
# Kurzanleitung Werkzeuge beim Erzählen

> [!note] Bis es Hauptfiguren gibt
> `szene.py`, `werwo.py` und die Ereigniszeile brauchen die Hauptfiguren aus dem [[Projektblatt_Storytelling_Lundharde#2 · Hauptfiguren|Projektblatt Storytelling, Kapitel 2]]. Alles andere läuft schon.

Für den Erzähl-Chat. Welche Befehle wann laufen. Die Regeln selbst stehen in den [[Regeln_Storytelling_Lundharde|Regeln Storytelling]] und den [[Dialogregeln_Lundharde|Dialogregeln]]; diese Seite ersetzt sie nicht. Alle Befehle im Ordner `10 Welten/Lundharde/Werkzeuge`, alle lesen nur.

## Einmal je Sitzung

1. Vault holen (`git pull`), dann [[Regeln_Storytelling_Lundharde|Regeln Storytelling]] und [[Dialogregeln_Lundharde|Dialogregeln]] ganz lesen.
2. [[Chronik_Lundharde|Chronik]] und [[Nachrichtenprotokoll_Lundharde|Nachrichtenprotokoll]] bis zum letzten erzählten Stand lesen.

## Am Beginn eines neuen Tags

- `python3 termine.py tagesplan JJJJ-MM-TT` – Übersicht des Tages für den Chat (Regeln Storytelling, Kapitel 11).

## Vor jedem Strang

- `python3 szene.py --zeit "JJJJ-MM-TT HH:MM" --ort "<Ort>" --figuren "<Namen>"` – das Szenenpaket ganz lesen, berührte Fundstellen ganz (Kapitel 14). Es enthält auch die fertige Ereigniszeile.
- Meldet das Paket einen Konflikt (Figur laut Kalender anderswo, ⚠ bei einem laufenden Spaß, Fahrzeug im Einsatz), vor dem Schreiben klären.
- Bei Bedarf einzeln nachschlagen:
  - `python3 weltdb.py wo "<Name>"` – wo jemand zuletzt war und mit wem
  - `python3 weltdb.py anwesend "JJJJ-MM-TT HH:MM"` – wer wann wo ist
  - `python3 weltdb.py weiss "<Name>" --bis "JJJJ-MM-TT HH:MM"` – was jemand schon weiß
  - `python3 plan.py messen <Plan> "<A>" "<B>"` – Luftlinie auf einem Plan
  - `python3 weltdb.py offen "<Ort>" "JJJJ-MM-TT HH:MM"` – geöffnet oder nicht
  - `python3 weltdb.py wetter JJJJ-MM-TT --uhr H:MM --ort "<Ort>"` – Wetter und Temperatur
  - `python3 weltdb.py gedeckt "<Text>"` – ob das Ausnahmenregister etwas deckt

## Nach jedem Strang, bevor er gezeigt wird

1. Abschnitt in eine Datei schreiben.
2. `python3 kapitel_pruefen.py <Datei> --abschnitt JJJJ-MM-TT` – beginnt der Abschnitt das Kapitel: mit Kapitelüberschrift und ohne `--abschnitt` (Kapitel 17).
3. Ergebnis lesen:
   - **F** (Fehler): Regel verletzt – benennen, Abschnitt neu schreiben, neue Fassung zeigen.
   - **H** (Hinweis): an der Stelle nachlesen; stimmt der Text mit den Bänden nicht überein, neu schreiben, sonst stehen lassen.
   - **gedeckt: Ausnahmenregister …**: gewollt, kein Befund.
   - Nichts gefunden: dazu nichts im Chat.
4. Dann die Prüflisten (Regeln Storytelling, Kapitel 18; Dialogregeln, Kapitel 11).

## Nach jedem Kapitel

- [[Chronik_Lundharde|Chronik]]: eine Zeile je Wissensstück, mit Datum, Uhrzeit, Strang, Kapitel; „Wer beteiligt war“ nur, wer es danach weiß (Kapitel 16).
- [[Nachrichtenprotokoll_Lundharde|Nachrichtenprotokoll]]: jede Nachricht aus dem Text.
- Festlegungen zu Wetter und Sport in die Chroniken („Aus der Geschichte“).
- Rückspeisungen sammeln, nur als Fragekarte fragen, nichts ohne OK eintragen.
- Danach baut sich die Weltdatenbank beim nächsten Aufruf selbst neu.

## Fehler in erzählten Kapiteln

Im Erzähl-Chat Geschriebenes wird nicht rückwärts geändert. Ein Fehler, der stehen bleibt, kommt ins [[Ausnahmenregister_Lundharde|Ausnahmenregister]], nach Simons OK.
