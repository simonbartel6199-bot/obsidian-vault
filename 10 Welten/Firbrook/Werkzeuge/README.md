# Werkzeuge

Skripte, mit denen Stichwortnotizen aus den Bänden erzeugt und nachgepflegt werden. Die Bände in `../claude/` bleiben maßgeblich; die Skripte lesen nur.

| Skript | Was es tut | Aufruf im Ordner `Werkzeuge` |
|---|---|---|
| `personen.py` | liest alle Personenzeilen mit Name und Alter aus den Bänden (Fließtext `**Name (Alter), Rolle** — …`, Listen `- **Name (Alter)**, … — …` und Tabellen mit den Spalten `Name \| Alter`) und schreibt `personen.json`; meldet Namen, die in mehreren Bänden stehen, und Namen mit verschiedenem Alter | `python3 personen.py` |
| `personen_notizen.py` | schreibt aus `personen.json` je Person eine Notiz nach `../Stichworte/Personen/Heute/`; Verbindungen aus den Abschnitten „Leise Verbindungen“, Viertel aus Abschnitt und „wohnt in …“ | `python3 personen_notizen.py` |

Notizen mit dem Tag `handgepflegt` überschreibt das Skript nicht.
