---
typ: idee
dokumentart: arbeit
art: Bauwerk
stimmung: []
passt_zu:
buendel:
status: offen
verwendet_in:
tags: [idee]
---
# Idee Footballstadion

## Idee
„Lass uns gleichzeitig ein American Footballstadion bauen. Für 70.000 Zuschauer, komplett runde Tribünen ums feld. Vorbilder sind (nur zur Inspiration) das Coliseum in Los Angeles, das Lambeau field in Green Bay, das Ohio stadium in Columbus und das Beaver stadium der Penn State Nittany Lions. Die Tribünen sollen dabei so nah wie möglich am Feld sein“ (Simon, 31.12.2026)

„Erstmal ohne Dach.“ (Simon, 31.12.2026)

## Stand
Fest ist, was oben in Simons Worten steht. Alles andere stammt von Claude und trägt *(Entwurf)*. Gebaut sind bisher nur die Tribünen und das Spielfeld.

3D-Ansicht: [Footballstadion in 3D](https://claude.ai/artifact/UGogtUW82KsXkbNtv2wdSr) (privat, nur mit Simons Konto). Wer dort auf einen Platz tippt, sitzt darauf.

![[Footballstadion Grundriss.svg]]

![[Footballstadion Schnitt.svg]]

## Form *(Entwurf)*
Eine geschlossene Schüssel ohne Ecken und Lücken. Der Grundriss besteht nur aus Bögen, kein Stück der Tribüne ist gerade. Er folgt dem langen Feld: Bei einem echten Kreis lägen die Plätze an den Längsseiten weit weg.

| Stelle | Abstand vom Feldrand bis zur Brüstung |
|---|---|
| An den Ecken des Felds | 4,7 m |
| Hinter der Mitte der Endzone | 10,7 m |
| An der Mittellinie | 12,0 m |
| Rundherum im Mittel | 9,3 m |

- **Untergrenze:** Nach dem Regelbuch der NFL kommen um das Feld 6 Fuß weißer Rand, 6 Fuß bis zur Sperrlinie und 3 Fuß bis zur Wand, zusammen 4,57 m.
- **Mittellinie:** Die Mannschaftsbänke müssen mindestens 30 Fuß (9,14 m) hinter der Seitenlinie stehen. Dahinter bleiben 2,9 m bis zur Wand. Zum Vergleich: Im Coliseum waren es nach dem Umbau von 1993 bis zu 54 Fuß (16,5 m).
- **Rundung gegen Nähe:** Noch rundere Längsseiten würden die Plätze an der Mittellinie weiter vom Feld wegrücken.

## Plätze *(Entwurf)*
| Teil | Reihen | Sitze |
|---|---|---|
| Unten | 1 bis 20 | 12.826 |
| Mitte | 21 bis 48 | 22.983 |
| Oben | 49 bis 79 | 34.306 |
| Rollstuhlplätze | an beiden Umläufen | 368 |
| **Zusammen** | | **70.483** |

- **Ein Rang:** Alle 79 Reihen steigen in einem Zug an. Ein überhängender zweiter Rang wie in Ohio brächte kaum Nähe, weil man von seinen vorderen Reihen den Feldrand an den engen Stellen nicht mehr sähe.
- **Steigung:** im Mittel 32°, höchstens 34,8°. Die oberste Reihe liegt 40,5 m über dem Rasen.
- **Sicht:** Der C-Wert sagt, wie weit man über den Kopf des Vordermanns hinwegsieht. Er liegt überall bei mindestens 60 mm (Minimum), im Median bei 80 mm, auf 40 % der Plätze bei den empfohlenen 90 mm oder mehr.
- **Entfernung:** im Mittel 93 m bis zur Feldmitte, vom weitesten Platz 135 m.
- **Zugänge:** 116 Zugänge auf zwei Höhen. Zwischen zwei Treppen liegen höchstens 28 Sitze.
- **Im Boden:** Der Rasen liegt 9,4 m unter dem Gelände. So geht es ebenerdig auf den unteren Umlauf, und außen ragt die Schüssel nur 31 m auf.
- **Außenmaße:** 258 × 200 m.

## Grenzen
- **Vordere Reihen:** Die erste Reihe liegt 0,9 m über dem Rasen. Wer vor der Bankzone sitzt, schaut teilweise gegen stehende Spieler. Höher ginge es nur mit steileren Reihen oder mehr Abstand.
- **Regelbuch:** Fließtext und Plan der NFL nennen für die Sperrlinie an den Seiten verschiedene Maße (6 und 9 Fuß hinter dem weißen Rand). Mit 4,7 m reicht der Platz auch beim größeren Maß bis zur Linie, danach bleiben aber nur rund 10 cm.
- **Noch nicht gebaut:** Mannschaftsbänke, Spielertunnel und Zufahrt aufs Feld, Treppen vom Gelände zum oberen Umlauf, Fassade, Flutlicht, Videowände, Kabinen und alle Räume unter den Rängen.
- **Fluchtwege, Statik und Grundwasser** sind nicht gerechnet.
- **Farben:** Das Grün der Sitze ist ein Platzhalter.

## Reale Vorbilder
Nur zur Inspiration, nichts ist nachgebaut.
- **Los Angeles Memorial Coliseum:** 1993 wurde der Boden um 11 Fuß abgesenkt und die Laufbahn entfernt, 14 neue Reihen rückten näher ans Feld.
- **Lambeau Field:** Eine Schüssel um das ganze Feld; 1995 wurde die offene Nordseite geschlossen.
- **Ohio Stadium:** Hufeisen mit überhängendem Oberrang. Nach 1998 wurde die Laufbahn entfernt und das Feld abgesenkt, damit die Plätze näher heranrücken.
- **Beaver Stadium:** 1978 wurden die Ränge in Teile zerlegt und angehoben. Wo vorher die Laufbahn war, kamen rund 16.000 Plätze dazu.

## Dateien
- `Footballstadion Modell/stadion.py` ist die Quelle. Ohne Zusatz baut es Modell, Pläne und 3D-Ansicht, mit `--pruefen` rechnet es Plätze, Abstände und Sicht nach.
- `Footballstadion Modell/Footballstadion.glb` ist das 3D-Modell der Tribünen ohne Sitze.

## Quellen
- [NFL-Regelbuch 2024](https://operations.nfl.com/media/24emxacq/2024-nfl-rulebook.pdf), Regel 1: Feld, Ränder, Bänke, Tore
- [Sightline (Wikipedia)](https://en.wikipedia.org/wiki/Sightline_(architecture)): C-Werte 60, 90 und 120 mm
- [FIFA Stadium Guidelines, Sitz- und Stehplätze](https://publications.fifa.com/fr/football-stadiums-guidelines/technical-guideline/stadium-guidelines/seating-and-standing-areas): Sitzbreite 50 cm, Reihentiefe 80 cm, rund 28 Sitze zwischen zwei Treppen
- [Coliseum (USC)](https://usctrojans.com/sports/2017/8/15/coliseum-overview), [Lambeau Field](https://en.wikipedia.org/wiki/Lambeau_Field), [Ohio Stadium](https://en.wikipedia.org/wiki/Ohio_Stadium), [Beaver Stadium](https://en.wikipedia.org/wiki/Beaver_Stadium)
- [US-Norm ADA, Abschnitt 221.2.1.1](https://www.corada.com/documents/2010ADAStandards/221-2-1-1): 36 Rollstuhlplätze plus einer je 200 Plätze über 5.000, hier also 364

## Offene Fragen
- Wie heißt das Stadion, und in welcher Stadt oder Welt steht es?
- Welche Mannschaft spielt dort, und welche Farben hat sie?
- Wie soll es außen aussehen?
