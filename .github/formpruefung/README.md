# Formprüfung

Prüft die Form der Kanondokumente: Tabellen, Codezäune, Abschnittsnummern, Kennungen, Bauwerksbücher.
Ergänzt die Nachtprüfung von Claude und die Technische Prüfung von ChatGPT, ersetzt sie nicht.

```
python3 -I .github/formpruefung/form.py <vault> [<bereich>] [--ohne <ordner>] [--json <datei>]
```

`<bereich>` ist relativ zum Vault, ohne Angabe wird `10 Welten` geprüft. `--ohne` blendet einen
weiteren Ordner aus (mehrfach möglich). Ohne `--json` geht das Ergebnis nach stdout.

## Prüfungen

| Name | Was geprüft wird |
|---|---|
| `tabelle_zeile_abweichend` | Tabellenzeile mit anderer Zellenzahl als der Kopf; Pipes in `[[…]]` und `\|` werden vorher maskiert |
| `zaun_offen` | Codezaun ohne Gegenstück |
| `abschnitt_nummer_doppelt` | dieselbe Abschnittsnummer zweimal unter demselben Elternabschnitt (Nummerierung, die je Teil neu beginnt, ist damit kein Befund) |
| `kennung_unbekannt` | Kennung wie `ST-12`, die keine Stelle im Kanon vergibt |
| `bauwerk_abschnitt_fehlt` | Bauwerksbuch ohne den Abschnitt, den die übrigen Bauwerksbücher haben |

Ausgeschlossen sind `.git`, `.obsidian`, `.trash`, `Backup`, `90 Vorlagen`, `Werkzeuge` und `__pycache__`;
`--ohne` ergänzt weitere.

Die Prüfungen sind Kandidaten, keine Urteile. Jeder Befund nennt Dokument und Zeile, damit er am
Text nachvollziehbar bleibt. Stand 2026-12-17: 1 Befund (`Terminregister.md`, Zeile 343).

Die Befunde fließen über `.github/befunde/gemeinsam.py` in den gemeinsamen Tagesbericht.
