# Werkzeuge

Skripte, mit denen Stichwortnotizen aus den Bänden erzeugt und nachgepflegt werden. Die Bände in `../Bände/` bleiben maßgeblich; die Dokumente in `../Erzählgrundlagen/` (alles, was beim Erzählen in jeder Szene gebraucht wird) werden wie die Bände mitgelesen; die Skripte lesen nur.

| Skript | Was es tut | Aufruf im Ordner `Werkzeuge` |
|---|---|---|
| `personen.py` | liest alle Personenzeilen mit Name und Alter aus den Bänden (Fließtext `**Name (Alter), Rolle** — …`, Paare `**Vorname (Alter) und Vorname Nachname (Alter), …**`, Listen `- **Name (Alter)**, … — …`, Tabellen mit den Spalten `Name` und `Alter` und Tabellenzellen wie `Wehrführer Name (Alter)`) und schreibt `personen.json`; meldet Namen, die in mehreren Bänden stehen, und Namen mit verschiedenem Alter | `python3 personen.py` |
| `personen_notizen.py` | schreibt aus `personen.json` je Person eine Notiz nach `../Stichworte/Personen/Heute/`; Verbindungen aus den Abschnitten „Leise Verbindungen“, Viertel aus Abschnitt und „wohnt in …“ | `python3 personen_notizen.py` |

| `geschichte_notizen.py` | schreibt für jede Person aus `geschichte_namen.txt` eine Notiz nach `../Stichworte/Personen/Geschichte/` (mit `heute` markierte nach `Heute`); sammelt dafür alle Sätze der Bände, in denen der Name steht; ein Vorname allein zählt nicht in einem Band, in dem eine heutige Person mit diesem Vornamen mit vollem Namen steht (z. B. Nuala und Dónal MacPherson) | `python3 geschichte_notizen.py` |
| `bauwerke_notizen.py` | schreibt je Eintrag des Gebäudeführers (außer den Plätzen ST-09, ST-57) eine Notiz nach `../Stichworte/Bauwerke/`; Name mit Ort in Klammern, außer der Ort steht im Namen; Kurz ist die Kopfzeile des Eintrags, Stichworte die fett ausgezeichneten Punkte mit erstem Satz; Fundstellen über die Nummer in allen Bänden; schreibt `bauwerke.json` | `python3 bauwerke_notizen.py` |
| `teilorte_notizen.py` | schreibt die Teilgebiete der Viertel nach `../Stichworte/Stadtteile und Orte/` und die benannten Orte aus dem Geschichtsbuch (Anhang) samt Caisteal Nèill nach `../Stichworte/Bauwerke/`; Stichworte sind die Sätze des Quellbands, in denen der Name steht; schreibt `teilgebiete.json` | `python3 teilorte_notizen.py` |
| `strassen_notizen.py` | schreibt die Straßen und Plätze aus den Straßentabellen in Kapitel 3 der Viertel- und Ortsbände (dazu Speicherufer, Litumaraplatz, Hauptplatz ST-09 und Rhiannonplatz ST-57) nach `../Stichworte/Straßen und Plätze/`; eine Straße durch mehrere Viertel bekommt eine Notiz; verbunden mit Namensgebern und den Bauwerken an der Straße | `python3 strassen_notizen.py` |
| `natur_notizen.py` | schreibt nach `../Stichworte/Natur und Landschaft/`: die Zonen Tal, Vorland, Gebirge (Natur- und Klimaband 2.1–2.3), Gebirge, Gipfel, Pässe und Gewässer (Ortsnamenregister 2–4) und die Schutzgebiete (Natur- und Klimaband 2.5); Lage je Name in der Liste `LAGE` | `python3 natur_notizen.py` |
| `einzelorte_notizen.py` | schreibt die Einzelhöfe (nach `Stadtteile und Orte`), die Hütten mit eigenem Namen (nach `Bauwerke`, als „Name (Gebirge)“) und die Naturdenkmale Wiekenahorn, Hoflinde und die Sammelnotiz „Naturdenkmale“ (nach `Natur und Landschaft`) | `python3 einzelorte_notizen.py` |
| `ereignisse_notizen.py` | schreibt nach `../Stichworte/Ereignisse/` die benannten und die großen Ereignisse (Liste `E`: Name, Zeile der Zeitleiste, Abschnitt im Geschichtsbuch) und je Kapitel des Geschichtsbuchs eine Epochen-Notiz; Personen über die Fundstellen der Personennotizen | `python3 ereignisse_notizen.py` |
| `feste_notizen.py` | schreibt die Feste und Bräuche, Bräuche der Vereine, Feste der Organisationen und Veranstaltungen aus dem Terminregister (Liste `F`) nach `../Stichworte/Feste und Bräuche/`; Käsepreis und Erntewagenfest aus dem Geschichtsbuch | `python3 feste_notizen.py` |
| `orte_notizen.py` | schreibt je Viertel- und Ortsband eine Notiz nach `../Stichworte/Stadtteile und Orte/`: Prägung, Steckbrief aus Kapitel 1, angrenzende Viertel, Bauwerke, Organisationen, Personen und Fundstellen | `python3 orte_notizen.py` |
| `organisationen_notizen.py` | schreibt die Notizen der Organisationen nach `../Stichworte/Organisationen/`; Kurz, Stichworte und Verbindungen stehen je Organisation im Skript (Liste `ORGS`), die Stichworte werden wörtlich gegen den Hauptband geprüft; die Personen kommen aus `personen.json` nach den Regeln in `orgregeln.py`; Organisationen ohne eigenen Band bekommen ihre Fundstellen über eine Suche (`suche`) in allen Bänden; die Vereine liegen in `../Stichworte/Vereine und Ligen/` |
| `orgregeln.py` | gemeinsame Regeln, welche Person zu welcher Organisation gehört (ganzer Band, Kapitel eines Ortsbands, Rolle im Buch der Menschen); genutzt von `personen_notizen.py` und `organisationen_notizen.py` | — | `python3 organisationen_notizen.py` |
| `hub_notiz.py` | schreibt die Übersicht `../Firbrook.md` (Steckbrief aus dem Stadtbuch, Orte, Epochen, Organisationen, Zahlen, Bände, Erzählgrundlagen, Arbeitsdokumente, Pläne) und die Übersichten `*.base` | `python3 hub_notiz.py` |
| `personen_ids.py` | führt das Register `personen_ids.json`: jede Person bekommt eine feste ID (`FB-P-00001` …), die nie geändert, gelöscht oder neu vergeben wird. `personen_notizen.py` und `geschichte_notizen.py` holen beim Schreiben die ID (Zuordnung über den Notizpfad, sonst Name + Geburtsjahr/Zeit, sonst neue Nummer) und setzen `id:` und die ID als Alias. `abschluss` markiert Personen ohne Notiz als „verwaist“ und meldet Gleichnamige. In Szenen ordnet die Eigenschaft `besetzung` (ID → Rufnamen) jede Nennung zu, siehe Plugin Personenkennung | `python3 personen_ids.py abschluss` |
| `pruefen_personen.py` | prüft alle Personennotizen: Abschnitte der Fundstellen vorhanden, Stichworte wörtlich im Band, Alter im Band, Links auf vorhandene Notizen | `python3 pruefen_personen.py` |

**Am einfachsten:** `sh alle_notizen.sh` erzeugt alle Notizen in der richtigen Reihenfolge neu und prüft sie (`pruefen_personen.py` prüft inzwischen auch alle Links und Abschnitte aller Stichwortnotizen).

**Grafiken und Lesefassungen:** `alle_notizen.sh` ruft am Ende `Grafiken/alle_grafiken.sh` auf; das erzeugt Übersichtsgrafiken und kurze Lesefassungen (Stadtkalender, persönliche Kalender, Beziehungsnetz, Feuerwehr) nach `10 Welten/Firbrook/Grafiken/`. Kein Kanon; Einzelheiten in `Grafiken/README.md`.

Reihenfolge nach einer Änderung an einem Band: `personen.py`, `personen_notizen.py`, `geschichte_notizen.py`, `bauwerke_notizen.py`, `teilorte_notizen.py`, `organisationen_notizen.py`, `strassen_notizen.py`, `natur_notizen.py`, `einzelorte_notizen.py`, `ereignisse_notizen.py`, `feste_notizen.py`, `orte_notizen.py`, `hub_notiz.py`, `personen_ids.py abschluss`, `pruefen_personen.py`.

Notizen mit dem Tag `handgepflegt` überschreibt das Skript nicht.

**Personen-IDs:** `personen_ids.json` nie von Hand umnummerieren und keine Einträge löschen; eine ID gehört für immer zu ihrer Person.

## nachbearbeitung.py
Läuft in `alle_notizen.sh` nach allen Generatoren: löscht Stichwortnotizen, die kein Generator mehr schreibt (Marke `.laufbeginn`, außer `handgepflegt`), entflicht doppelte Aliase, ergänzt unter „Verbunden mit“ Links auf genannte Notizen und Rückverweise für Notizen ohne eingehenden Link. Titel „Dr.“: `personen.py` führt eine Person mit und ohne Titel zusammen.

## strassenregister.py
Arbeitsregister für Claude, kein Kanon: Hausnummern der Karte mit Lage und Straße (`Strassenregister.json`), Abfrage nach Punkt, Nummer oder Straße. Verfahren, Verlässlichkeit und offene Stellen in `Strassenregister.md`. Läuft nicht in `alle_notizen.sh`; nach Änderungen an Hausnummern oder Straßennamen im Kartenskript neu aufbauen.

## Arbeitsdokumente
In `../Arbeitsdokumente/` liegen Arbeitsdokumente (Stadtband, Gestaltungskatalog). Sie sind kein Kanon; die Generatoren lesen sie nicht, `hub_notiz.py` verlinkt sie, `pruefen_personen.py` kennt sie als Linkziel.

## Spielpläne und Ligen
Die Spielpläne der Ligen erzeugen `spielplan_fussball.py` (NFL, WFC), `spielplan_handball.py` (NHL Frauen und Männer) und danach `spielplan_eishockey.py` (MLH, braucht den Handballplan wegen der Arena). Ohne Argument rechnen sie die festen Saisons 2026/27 und 2027/28 unverändert nach; mit einem Jahr kommt eine neue Saison dazu (`python3 spielplan_fussball.py 2028`, dann handball, dann eishockey).

`ligen.py` baut daraus:
- `python3 ligen.py plaene 2026/27` – den Band `../Bände/Ligaspielplaene_2026_27.md` mit allen Spielen aller Ligen; nicht von Hand ändern.
- `python3 ligen.py ergebnisse 2026/27 --bis "JJJJ-MM-TT HH:MM"` – die Ergebnisse aller Spiele, die zu diesem Zeitpunkt vorbei sind, Tabellen „Stand Spieltag X“, Founders' Cup und Pokal der NHL, nach `ergebnisse_2026_27.json` und in die Sportchronik (Teil unter der Kopfzeile). Spiele der Vereine aus dem Tal bekommen einen Verlauf: Tore mit Minute und Schütze aus dem Kader der Vereinsbücher, Halbzeit- und Drittelstände, im Handball der Stand alle zehn Minuten. Festlegungen aus der Geschichte (Tabelle „Aus der Geschichte“ im Kopf der Sportchronik) gelten immer; passt keine Rechnung dazu, steht ein Hinweis in der Sportchronik.
- `python3 ligen.py blatt 2026/27 --ab "JJJJ-MM-TT HH:MM"` – druckt die Spiele aus dem Tal ab diesem Zeitpunkt mit vorgeschlagenem Verlauf.
- `python3 motorsport.py ergebnisse --bis "JJJJ-MM-TT HH:MM"` und `python3 motorsport.py blatt --ab …` – dasselbe für die Rennwochenenden am Ring aus Rennkalender und Starterfeldern: Qualifying und Rennen, Klassement, Wertungen der Clubserien (25, 18, 15, 12, 10, 8, 6, 4, 2, 1 Punkte), in die Motorsportchronik. Festlegungen in der Tabelle „Aus der Geschichte“ der Motorsportchronik.
- `python3 sport.py` – rechnet beides bis zur **Zeit der Geschichte** (spätester Zeitpunkt in der Chronik) und schreibt `../Erzählgrundlagen/Spieltagsblatt_Firbrook.md` mit den Spielen und Rennen der nächsten sieben Tage; ohne Einträge in der Chronik passiert nichts. `python3 sport.py --bis "…"` mit Zeitpunkt von Hand. Gemeinsame Teile: `sport_gemeinsam.py`.
- Automatisch: Die GitHub Action `.github/workflows/spieltage.yml` startet `sport.py`, sobald die Chronik oder die Sport- oder Motorsportchronik in den Vault kommt, und committet, was sich geändert hat. Von Hand lässt sie sich mit einem Zeitpunkt starten. Die Ergebnisse laufen also mit der Zeit der Geschichte, nicht mit der wirklichen Zeit.
- Stärke der Vereine in vier Stufen je Liga, Regionalliga und Conferences der NHL: `ligen_staerke.json`. Wird die Stärke geändert, ändern sich auch schon gespielte Ergebnisse; deshalb nur zwischen zwei Saisons.
