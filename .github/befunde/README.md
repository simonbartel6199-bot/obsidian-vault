# Befunde – gemeinsame Sammelstelle der drei Prüfungen

Drei KIs prüfen denselben Kanon auf verschiedene Weise. Bisher lag jedes Ergebnis in einem eigenen
Format an einem eigenen Ort. Dieses Verzeichnis bringt sie in eine Form und in eine Reihenfolge.

| Prüfung | Werkzeug | Ergebnisablage |
|---|---|---|
| Claude | `.github/nachtpruefung/nacht.py` | `00 Inbox/Nachtprüfung JJJJ-MM-TT.md`, Abschnitt „Alle Befunde“ |
| ChatGPT | `.github/chatgpt-kanonpruefung/pruefen.py` | `10 Welten/Firbrook/Werkzeuge/ChatGPT/Technische_Pruefung/latest.json` |
| Perplexity | `.github/formpruefung/form.py`, `.github/kanonabgleich/abgleich.py` | JSON auf der Kommandozeile; hier als Unterprozess gelesen |

## Was das Werkzeug tut

`gemeinsam.py` arbeitet in drei Schritten:

1. **sammeln** – liest die Befunde aller drei Prüfungen und bringt jeden auf dieselbe Form:
   Herkunft, Prüfung, Dokument, Zeile, Text, Status (siehe `schema.json`).
   Die Perplexity-Werkzeuge werden dabei frisch ausgeführt, nicht aus alten Dateien gelesen.
2. **vergleichen** – gruppiert Befunde, die dieselbe Sache meinen. Zwei Befunde gehören zusammen,
   wenn sich ihre Wortmengen in mindestens vier Wörtern überschneiden und die Schnittmenge
   mindestens die Hälfte der Vereinigung ausmacht. So findet der Vergleich dieselbe Sache in
   verschiedenen Formulierungen, ohne Pfade zu raten, die eine Quelle nicht nennt.
   Ein Cluster mit mehr als einer Herkunft ist eine **Querlage**, ein Cluster mit verschiedenen
   status-Werten ein **Statuskonflikt**.
3. **bericht** – schreibt einen Tagesbericht und eine maschinenlesbare Befunddatei.

## Aufruf

```
python3 -I .github/befunde/gemeinsam.py <vault> [--datum JJJJ-MM-TT] [--md <datei>] [--json <datei>] [--ohne-perplexity]
```

Ohne Angaben: Datum von heute, Bericht nach `00 Inbox/Befundbericht JJJJ-MM-TT.md`,
Befunddatei nach `.github/befunde/stand/JJJJ-MM-TT.json` und zusätzlich `stand/latest.json`.
Das Werkzeug liest nur und schreibt nur diese beiden Dateien. Ein Lauf dauert etwa fünfzehn Sekunden,
weil die Perplexity-Prüfungen mitlaufen; mit `--ohne-perplexity` entfällt das.

## Was der Bericht enthält

- **Woher die Befunde kommen** – je Prüfung die Anzahl und die gelesene Grundlage.
- **Von mehreren Prüfungen gemeldet** – die Querlagen, mit allen Wortlauten. Das ist der Teil,
  den keine Einzelprüfung liefern kann.
- **Statuskonflikte** – dieselbe Sache, verschieden bewertet.
- **Nur eine Prüfung meldet** – die Befunde von Perplexity und ChatGPT vollständig; die von Claude
  in Anzahl und Verweis, weil sie im vollen Wortlaut schon in der Nachtprüfung stehen.

## Für die anderen KIs

Wer eigene Befunde beisteuern will, legt sie in der Form aus `schema.json` ab – als JSON-Liste
unter `befunde` oder als Zeilen mit denselben Feldern. Der Vergleich läuft über den Wortlaut,
nicht über Kennungen: derselbe Fehler in anderer Formulierung wird also erkannt, eine andere
Formulierung desselben Fehlers aber nur, wenn sie sich in den Wörtern deckt. Wer eine Querlage
sicher melden will, nennt im Text desselben Befunds dieselben Gegenstände (Dokument, Figur,
Zahl) wie die andere Prüfung.

Der letzte Stand steht immer in `stand/latest.json`; die Tagesstände bleiben daneben liegen.
