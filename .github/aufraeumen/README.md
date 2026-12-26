# Aufräumen

`berichte.py` löscht wiederkehrende Prüfberichte, die älter als zwei Tage sind. Der jeweils neueste Bericht
enthält alle offenen Befunde, ältere braucht es nicht mehr; die Geschichte steht in git.

```
python3 -I .github/aufraeumen/berichte.py <vault> [--tage N] [--heute JJJJ-MM-TT] [--probe]
```

- Behalten werden die Berichte von heute und den zwei Tagen davor (Datum im Dateinamen, Europe/Berlin).
- Der neueste Bericht jeder Art bleibt immer, auch wenn er älter ist.
- `--probe` listet nur auf und löscht nichts.

Gelöscht werden nur diese Arten:

| Art | Pfad |
|---|---|
| Befundbericht | `00 Inbox/Befundbericht JJJJ-MM-TT.md`, `.github/befunde/berichte/`, `.github/befunde/stand/JJJJ-MM-TT.json`, `.github/befunde/alt/` |
| ChatGPT inhaltlich | `10 Welten/<Welt>/Werkzeuge/ChatGPT/Prüfberichte/JJJJ-MM-TT-*.md` |
| ChatGPT technisch | `10 Welten/<Welt>/Werkzeuge/ChatGPT/Technische_Pruefung/JJJJMMTTT*.json` |

Berichte der Nachtprüfung löscht nicht das Alter, sondern das Abarbeiten: `.github/nachtpruefung/berichte.py`.

Einmalige Berichte (Figurenbestand, Terminkandidaten, Kanonstatus, Prüfberichte in `00 Inbox`, alles unter
`00 Inbox/Kanonrevision/`) bleiben unberührt.

Die Action `.github/workflows/berichte-aufraeumen.yml` ruft das Skript jeden Morgen um 5:23 UTC auf
(nach der Nachtprüfung) und committet die Löschungen.
