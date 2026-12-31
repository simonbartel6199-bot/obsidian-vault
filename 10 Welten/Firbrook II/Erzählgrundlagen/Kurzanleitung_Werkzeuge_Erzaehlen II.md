---
typ: arbeitsdokument
welt: "[[Firbrook II|Firbrook]]"
tags: [erzaehlen, werkzeuge]
dokumentart: leitfaden
---
# Kurzanleitung Werkzeuge beim Erzählen

Für den Erzähl-Chat. Welche Befehle wann laufen. Die Regeln selbst stehen in den [[Regeln_Storytelling_Firbrook II|Regeln Storytelling]] und den [[Dialogregeln_Firbrook II|Dialogregeln]]; diese Seite ersetzt sie nicht. Alle Befehle im Ordner `10 Welten/Firbrook II/Werkzeuge`, alle lesen nur, außer `beziehungsnetz.py`.

## Einmal je Sitzung

1. Vault holen (`git pull`), dann [[Regeln_Storytelling_Firbrook II|Regeln Storytelling]] und [[Dialogregeln_Firbrook II|Dialogregeln]] ganz lesen.
2. [[Chronik_Firbrook II|Chronik]] und [[Nachrichtenprotokoll_Firbrook II|Nachrichtenprotokoll]] bis zum letzten erzählten Stand lesen.

## Am Beginn eines neuen Tags

- `python3 termine.py tagesplan JJJJ-MM-TT` – Übersicht des Tages für den Chat (Regeln Storytelling, Kapitel 11).

## Vor jedem Strang

- `python3 szene.py --zeit "JJJJ-MM-TT HH:MM" --ort "<Ort>" --figuren "<Namen>"` – das Szenenpaket ganz lesen, berührte Fundstellen ganz (Kapitel 14). Es enthält auch die fertige Ereigniszeile.
- Meldet das Paket einen Konflikt (Figur laut Kalender anderswo, ⚠ bei einem laufenden Spaß, Fahrzeug im Einsatz), vor dem Schreiben klären.
- Bei Bedarf einzeln nachschlagen:
  - `python3 weltdb.py wo "<Name>"` – wo jemand zuletzt war und mit wem
  - `python3 weltdb.py anwesend "JJJJ-MM-TT HH:MM"` – wer wann wo ist
  - `python3 weltdb.py weiss "<Name>" --bis "JJJJ-MM-TT HH:MM"` – was jemand schon weiß
  - `python3 weltdb.py entfernung "<A>" "<B>"` – Weg und Zeit zu Fuß und mit dem Auto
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

- [[Chronik_Firbrook II|Chronik]]: eine Zeile je Wissensstück, mit Datum, Uhrzeit, Strang, Kapitel; „Wer beteiligt war“ nur, wer es danach weiß (Kapitel 16).
- [[Nachrichtenprotokoll_Firbrook II|Nachrichtenprotokoll]]: jede Nachricht aus dem Text.
- Festlegungen zu Wetter und Sport in die Chroniken („Aus der Geschichte“).
- Beziehungen: Was sich zwischen zwei Hauptfiguren verschoben hat, auch leise, vormerken: `python3 Grafiken/beziehungsnetz.py vormerken <A> <B> --am JJJJ-MM-TT --kapitel "<Titel>, Kapitel <n>" --grund "<was geschah>" [--stufe tragend|vorhanden|lose] [--stimmung "<Wort>"]`. Dann `python3 Grafiken/beziehungsnetz.py fragen`: Es sucht selbst in Chronik und Kapiteln und zeigt alle offenen Fragen. Jede als Fragekarte stellen, eine je Paar, und die Antwort eintragen mit `python3 Grafiken/beziehungsnetz.py antworten <A> <B> nein|stimmung|<Stufe>`. Danach die Texte des Paars im [[Privates_Netz_Firbrook II|Privaten Netz]] nachziehen.
- Rückspeisungen sammeln, nur als Fragekarte fragen, nichts ohne OK eintragen.
- Danach baut sich die Weltdatenbank beim nächsten Aufruf selbst neu.

## Fehler in erzählten Kapiteln

Im Erzähl-Chat Geschriebenes wird nicht rückwärts geändert. Ein Fehler, der stehen bleibt, kommt ins [[Ausnahmenregister II|Ausnahmenregister]] (Abschnitt 8 · Geschichten), nach Simons OK.
