# Kanonabgleich

Vergleicht abgeleitete Dokumente mit ihren Quellen und verlinkte Dokumente miteinander. Die anderen
Prüfungen sehen jedes Dokument für sich; dieses Werkzeug sieht die Beziehung zwischen zweien.

```
python3 -I .github/kanonabgleich/abgleich.py <vault> [<bereich>] [--json <datei>]
```

`<bereich>` ist relativ zum Vault, ohne Angabe wird `10 Welten` geprüft. Ohne `--json` geht das
Ergebnis nach stdout. Das Werkzeug liest nur.

## Grundlage

Die Stichwortnotizen nennen ihren eigenen Vertrag: „Maßgeblich ist der verlinkte Band; hier steht
nichts, was nicht dort steht.“ Derselbe Vertrag gilt für die Vollprofile und ihre Hausbücher.
Geprüft wird also nicht, ob ein Satz schön ist, sondern ob er von dem Dokument gedeckt ist, das die
Notiz selbst als Quelle nennt.

## Prüfungen

| Name | Was geprüft wird |
|---|---|
| `quelle_unbekannt` | die Eigenschaft `quelle` nennt ein Dokument, das es in der Welt nicht gibt |
| `quelle_fehlt` | Stichwortnotiz ohne Eigenschaft `quelle` |
| `zahl_nicht_belegt` | Zahl mit Einheit (Einwohner, Personen, Mitglieder, Prozent, Kilometer, Hektar, Euro, Tonnen) steht in keiner der genannten Quellen |
| `wohnsitz_nicht_im_haus` | Vollprofil nennt einen Wohnsitz, das verlinkte Hausbuch nennt die Person nicht – oder das Hausbuch gibt es nicht |

Bei `zahl_nicht_belegt` sind Einheiten bewusst eng gefasst: Jahre, Meter und Stellen tragen zu viele
abgeleitete oder anders formulierte Angaben und erzeugten über tausend Kandidaten. Maßangaben wie
`24 × 24 km` werden nicht als Einzelzahl gelesen.

Die Prüfungen sind Kandidaten, keine Urteile: eine Zahl kann bewusst gerundet, ein zitierter Band
bewusst noch nicht geschrieben sein. Stand 2026-12-17: 1 Befund (`MacPherson-Hofweg.md`: „7,5 km“
steht in keiner der beiden genannten Quellen).

Die Befunde fließen über `.github/befunde/gemeinsam.py` in den gemeinsamen Tagesbericht.
