# Leitfaden Weltdatenbank

**Zweck dieses Dokuments:** festlegen, wie die Weltdatenbank einer Welt aufgebaut ist, gebaut,
befragt und geprüft wird und wie eine neue Welt oder eine neue Art in sie kommt — so, dass
jedes Projekt von Anfang an mit ihr arbeitet und nichts eigens gesagt werden muss.

**Er regelt nicht:** in welcher Form ein einzelner Dokumenttyp geschrieben wird — das steht im
Abschnitt „In der Weltdatenbank“ des Leitfadens dieses Typs (Abfrage `formen`); die gemeinsamen
Formen stehen im Leitfaden Dokumenttypen, 1.2 und 1.7. Den Platz der Datenbank in der Welt
regelt der Leitfaden Worldbuilding, 3a.

**Pfade:** `<Welt>` steht für den Ordner der Welt unter `10 Welten/`. Alle Befehle laufen im
Ordner `10 Welten/<Welt>/Werkzeuge/` als `python3 weltdb.py <befehl>`. Maßgeblich für Befehle
und Tabellen ist die `README.md` dieses Ordners.

---

## 0 · Kurzablauf

| Wann | Was |
|---|---|
| **Vor jeder Arbeit an der Welt** | fragen, was es schon gibt: `ding`, `wer`, `suche`; beim Schreiben eines Typs `formen "<Typ>"` und `checkliste "<Typ>"` |
| **Beim Schreiben** | Namen, Zahlen, Adressen, Termine und Räume aus der Datenbank nehmen, nicht aus dem Gedächtnis; die Formen des Typs einhalten |
| **Nach jeder Änderung an einem Dokument** | `sh alle_notizen.sh` (Notizen und Lesefassungen), dann `python3 weltdb.py selbst`; kein neuer Fehler, neue Hinweise geprüft; Commit und Push |
| **Bei einer Änderung am Werkzeug** | erst in einer Kopie des Vaults (Abschnitt 9), Stand vorher und nachher vergleichen, dann übernehmen |
| **Bei einer neuen Welt** | Abschnitt 8, vor dem ersten Band |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude ändert selbst und nennt es** | Lesestellen des Werkzeugs, die eine verbindliche Form falsch oder gar nicht lesen; offensichtliche Schreib- und Rechenfehler; jeweils in einer Kopie geprüft (Abschnitt 9) |
| **Claude schlägt vor, als Entwurf** | neue Arten, Tabellen und Prüfungen; jede Änderung an einem Dokument, damit die Datenbank es liest |
| **Der Auftraggeber entscheidet** | welche Prüfungen gelten und was sie nicht prüfen; jede neue Form in einem Leitfaden |

---

## 1 · Grundsatz

**Die Weltdatenbank ist ein Werkzeug, kein Kanon.** Sie wird aus den Dokumenten erzeugt und
sagt nichts, was nicht in ihnen steht. Bei Widerspruch gilt das Dokument. Was die Datenbank
falsch liest, wird in ihrer Lesestelle berichtigt, nie in der Datenbank selbst.

**Sie dient vier Dingen:** finden ohne zu blättern · eindeutig zuordnen über feste Kennungen,
auch bei gleichen Namen · verknüpfen (wer wo wohnt, wozu gehört, was weiß) · prüfen, bevor ein
Widerspruch gelesen wird.

**Die Dokumente bleiben Prosa.** Kennungen, Tabellen der Datenbank und Prüfergebnisse stehen
nie im Text eines Bandes.

---

## 2 · Die Dateien

**Alles liegt in `10 Welten/<Welt>/Werkzeuge/`.**

| Datei | Was sie ist | Im Repository |
|---|---|---|
| `welt.db` | die Datenbank (SQLite) | nein, sie entsteht beim Bau |
| `weltdb.py` | bauen, abfragen, prüfen | ja |
| `welt_ids.json` | Kennungsregister aller Dinge | ja, nur vom Werkzeug geschrieben |
| `personen_ids.json` | Kennungsregister der Personen | ja, nur vom Werkzeug geschrieben |
| Erzeuger (`personen.py`, `*_notizen.py` …) | lesen je eine Art und schreiben Notizen und Datendateien | ja |
| `eigenschaften.py` | schreibt Felder aus der Datenbank in die Personennotizen (Ämter, Geburtstag, Ort, Wohnort, Arbeit, Familie) für die Ansichten in `Personen.base`; `weltdb.py` liest sie nicht zurück | ja |
| `kanonchronik.py` | vergleicht nach jedem Push die Datenbank mit `kanonstand.json` und schreibt die Änderungen am Kanon (neu, entfallen, umbenannt, geänderte Eigenschaften) oben in `Kanonchronik Firbrook.md` | ja |
| `karte_db.py` | leitet Kartenpunkte für Betriebe, Organisationen und Vereine aus Adresse, Ort oder Text ab (`lage.quelle` „abgeleitet über …“) und prüft Karte gegen Datenbank (Viertel, Hausnummern, Beschriftungen) | ja |
| `inhalt_pruefen.py` | inhaltliche Prüfungen nach jedem Push: Beruf und Alter, Ämter in der Geschichte, Termine der Hauptfiguren zur selben Zeit; Liste in `00 Inbox/Inhalt Firbrook.md` | ja |
| `werwo.py` | wer ist wann wo: Abfrage je Person oder für alle acht, Wochenraster `Erzählgrundlagen/Wochenraster_Firbrook.md` | ja |
| `weltseite.py` | baut die Seite zum Durchklicken (Artifact auf claude.ai, Link in `weltseite/artifact.json`) mit Personen, Orten und Bauwerken, Fahrzeugen, Teams und Festen und der Karte; wird im Chat neu veröffentlicht, nicht von der Action | ja |
| `gebaeude_pruefen.py` | prüft Grundrisse und Beschreibungen von Gebäuden auf Plausibilität und architektonische Richtigkeit (Türen, Fenster, Treppen, Möbel, Erreichbarkeit, Nutzung, Normen nach Baujahr, Stil, Maße); nur auf Abruf, Bericht `00 Inbox/Gebäudeprüfung <Name>.md` | ja |
| Datendateien (`*.json`) | Zwischenstände der Erzeuger, Daten der Pläne (Straßenregister, Räume, Vorrat der Namen) | ja |
| `alle_notizen.sh` | alle Erzeuger in der richtigen Reihenfolge, danach die Grafiken und Lesefassungen | ja |
| `tests/` | Werkzeugtests mit erwarteten Ergebnissen | ja |
| `README.md` | jeder Befehl, jede Tabelle | ja |

**Der Bau läuft von selbst:** `weltdb.verbindung()` und jeder Befehl bauen neu, sobald eine
Quelle neuer ist als `welt.db` — Band, Erzählgrundlage, Kapitel, Kleiderschrank, Plan,
Datendatei oder Leitfaden. Von Hand: `python3 weltdb.py bauen`.

---

## 3 · Weg der Daten

> Dokumente → Erzeuger → Stichwortnotizen und Datendateien → `weltdb.py` → Datenbank →
> erzeugte Register, Lesefassungen, Prüfungen, Szenen

| Regel | Heißt |
|---|---|
| **Eine Lesart je Art** | Jede Art wird an genau einer Stelle gelesen. Wer sie anders lesen will, ändert diese Stelle, nicht die übrigen Werkzeuge. |
| **Erzeugtes nie von Hand** | Notizen, Lesefassungen, erzeugte Register und Datendateien schreibt nur ihr Erzeuger, mit `dokumentart: abgeleitet` oder `register` im Kopf. |
| **Unabhängige Prüfung** | Eine Prüfung, die einen Lesefehler der Datenbank finden soll, liest die Dokumente selbst. |
| **Leitfäden getrennt** | Leitfäden stehen in eigenen Tabellen, nie bei den Abschnitten der Welt, damit ihre neutralen Beispiele nicht geprüft werden. |

---

## 4 · Kennungen

**Form:** Weltkürzel, Art, fünfstellige Nummer, etwa `XX-P-00001`. Vergeben wird sie vom
Werkzeug beim ersten Lesen; sie wird nie geändert, gelöscht oder neu vergeben, auch nicht nach
Umbenennung oder wenn das Ding aus den Dokumenten verschwindet.

| Kürzel | Art | Kürzel | Art |
|---|---|---|---|
| `P` | Personen | `F` | Feste, Bräuche, Veranstaltungen |
| `A` | Adressen | `T` | Termine |
| `S` | Straßen und Plätze | `E` | Ereignisse und Epochen |
| `G` | Gebiete: Viertel, Teilgebiete, Dörfer, Höfe, Zonen | `H` | Einträge der Zeitleiste |
| `N` | Natur: Gipfel, Pässe, Gewässer, Wälder, Wiesen, Schutzgebiete | `FZ` | Fahrzeuge |
| `B` | Bauwerke ohne Nummer im Bauwerksverzeichnis | `TM` | Teams |
| `O` | Organisationen | `R` | Räume |
| `BT` | Betriebe | `K` | Kleidungsstücke |
| `V` | Vereine | `C` | Geschehen der Chronik |
| `FK` | Fraktionen | `NA` | Nachrichten |
| `AC` | Achsen des öffentlichen Netzes | `EZ` | Einsätze |

**Bauwerke mit Nummer** im Bauwerksverzeichnis behalten diese Nummer als Kennung.

**Wo Kennungen stehen dürfen:** Datenbank, Kennungsregister, Stichwortnotizen, Besetzung der
Kapitelnotizen. Nirgends sonst.

**Neue Art, neues Kürzel:** nur mit einer neuen Art (Abschnitt 9), nie verwechselbar mit einem
bestehenden.

---

## 5 · Arten und Tabellen

**Die Tabelle der Dinge** führt alles mit Kennung, mit Art und Namen. Daneben:

| Tabelle | Inhalt |
|---|---|
| **Namen** | jeder Name, Kurzname und jede Kennung eines Dings, ohne Groß- und Kleinschreibung |
| **Eigenschaften** | Felder eines Dings: Alter, Adresse, Fläche, Baustil, Ruhetag, Sitze … |
| **Beziehungen** | liegt in, wohnt in, Mitglied von, führt, arbeitet bei, Familie, beteiligt an, besitzt … |
| **Abschnitte** | jeder Abschnitt jedes Dokuments der Welt, mit Volltextsuche |
| **Fundstellen** | jede Nennung eines Dings mit Dokument, Abschnitt und Zeile |
| **Dokumente** | jedes Dokument der Welt mit seiner Dokumentart |
| **Netze** | Verbindungen, Spitznamen, Späße; die Pfeile des öffentlichen Netzes in eigener Tabelle |
| **Zeit** | Termine je Tag, Öffnungszeiten, Wetter, Spiele, Rennen, Zeitleiste |
| **Erzählen** | Stränge, Aufenthalte, Geschehen, Nachrichten, Profile der Hauptfiguren |
| **Pläne** | Lagen, Hausnummern, Straßenverläufe, Zonen der Themenkarten, Räume und Maße |
| **Register** | Zahlen, Ausnahmen, Namen und ihre Vergabe |
| **Leitfäden** | Abschnitte mit eigener Volltextsuche, Formen, Fragen der Checklisten |

**Die genauen Spalten** stehen im Kopf von `weltdb.py` und in der README.

---

## 6 · Abfragen

| Frage | Befehl |
|---|---|
| Was oder wer ist das? | `ding "<Name oder Kennung>"`, `wer "<Name>"` |
| Wo steht etwas? | `suche "<Wörter>"` (Welt), `leitfaden "<Wörter>"` (Leitfäden) |
| Wie weit, wie hin? | `entfernung "<A>" "<B>"`, `halt "<Ort>"`, `fahrt "<A>" "<B>"`, `zonen "<Ding>"` |
| Was ist an einem Tag? | `termine JJJJ-MM-TT`, `offen "<Ort>" "JJJJ-MM-TT HH:MM"`, `wetter JJJJ-MM-TT`, `feiertage JAHR`, `spiele`, `rennen` |
| Was ist geschehen, wer weiß es? | `geschichte "<Name>"`, `wo "<Name>" --zeit …`, `weiss "<Name>"`, `weiss_nicht "<Name>"`, `straenge` |
| Was gehört dazu? | `achsen "<Name>"`, `zahl "<Wort>"`, `bauform "<Bauwerk>"`, `alltag "<Name>"`, `fahrzeuge "<Name>"` |
| Wie schreibe ich einen Typ? | `formen "<Typ>"`, `checkliste "<Typ>"` |
| Welche Art hat ein Dokument? | `dokumentart "<Name>"` |
| Ist etwas widersprüchlich? | `pruefen`, `selbst` |

**Im Code:** `import weltdb` · `weltdb.verbindung()` · `weltdb.finde("<Name>")` → Kennungen ·
`weltdb.ding(<Kennung>)` → Felder.

---

## 7 · Prüfen

**`python3 weltdb.py selbst`** schreibt einen Bericht mit Fehlern und Hinweisen; geändert wird
nichts.

| Teil | Prüft |
|---|---|
| **1 Links** | Beziehungen, Kennungen und Fundstellen zeigen auf Dinge, Bände und Abschnitte, die es gibt; keine Kennung doppelt; kein Ding ohne Namen |
| **2 Werkzeuge** | jeder Band wird gelesen; keine Tabelle leer; kein Fehler beim Bauen; jeder Befehl steht in der README |
| **3 Verknüpfungen** | Räume in keinem Haus, Vereine ohne Mitglied, Feste ohne Zeile im Kalender, Termine ohne Ort, Späße ohne Beteiligte |
| **4 Vollständigkeit** | Bauwerke ohne Punkt auf dem Plan, Dokumente ohne Dokumentart, Achsen ohne Beteiligte, Leitfäden ohne Abschnitt zur Datenbank |
| **5 Aus der Geschichte** | was die Geschichte setzt und in keinem Band steht |
| **6 Namen** | Namen gegen die Grundsätze des Namensregisters |
| **7 Adressen** | jede Adresse der Bände gegen den Plan |
| **8 Karten** | Orte gegen die Zonen der Themenkarten |
| **9 Pläne** | Räume und Flächen der Grundrisse gegen ihre Bücher |

**Umgang mit Befunden:**
- **Fehler** werden behoben, bevor weitergearbeitet wird.
- **Hinweise** werden geprüft: Lesefehler des Werkzeugs berichtige ich selbst; was eine
  Entscheidung über die Welt braucht, lege ich vor.
- **Bestätigt Abweichendes** kommt ins Ausnahmenregister oder in die Datendatei der
  bestätigten Lagen und wird nicht mehr gemeldet.
- **Vergleich statt Gesamtzahl:** Maßgeblich ist, was gegenüber dem Stand vorher neu ist;
  Hinweise aus der Arbeit anderer Chats bleiben unangetastet.

**Weitere Prüfungen:** `pruefen`, Faktenabgleich und Kapitelprüfung laufen gegen Szenen und
Kapitel (Leitfaden Storytelling, C6a); die Werkzeugtests mit `python3 tests/tests.py`; die
Nachtprüfung der Welt führt alles zusammen und schreibt ihren Bericht in die Inbox. Jede Welt hat
ihre eigene Nachtprüfung mit eigenem Bericht und eigenem Stand; sie sieht nur ihre Welt.

---

## 8 · Eine neue Welt einrichten

**Die Datenbank kommt vor dem ersten Band.**

1. **Weltkürzel** festlegen: zwei Buchstaben, mit keinem bestehenden verwechselbar.
2. **Werkzeuge kopieren:** `Werkzeuge/` einer bestehenden Welt mit Datenbank nach
   `10 Welten/<Welt>/Werkzeuge/`, ohne `welt.db`, Kennungsregister und Datendateien.
3. **Umstellen**, was der alten Welt gehört: Weltkürzel, Pfade, Namen der Dokumente, Liste der
   Hauptfiguren, Organisationen im Erzeuger der Organisationen, Lesestellen für Dokumente, die
   es in der neuen Welt nicht gibt.
4. **Namensdatenbank** mit den Herkünften der neuen Welt anlegen (Leitfaden Namensregister, 3).
5. **Leere Kennungsregister** anlegen und `python3 weltdb.py bauen`.
6. **`selbst`** muss ohne Dokumente fehlerfrei laufen.
7. **Je neuem Dokumenttyp** vor dem ersten Band seine Lesestelle prüfen oder bauen (Abschnitt 9).
8. **Automatik und eigene Nachtprüfung** einrichten: Nachführen der Datenbank nach jedem Push und
   eine Nachtprüfung nur für diese Welt.

---

## 9 · Eine neue Art oder Form aufnehmen

**Zuerst die Lesestelle, dann das Dokument.**

1. **Form festlegen** und im Leitfaden des Typs unter „In der Weltdatenbank“ eintragen (nach OK).
2. **Kopie anlegen:** den Vault in einen Arbeitsordner kopieren; dort `selbst` und
   `tests/tests.py` laufen lassen und das Ergebnis als Stand vorher festhalten.
3. **Lesestelle bauen** im Erzeuger der Art oder in `weltdb.py`; neue Art mit neuem Kürzel
   (Abschnitt 4); neue Tabelle im Schema und in der Beschreibung am Kopf von `weltdb.py`.
4. **Prüfen in der Kopie:** neu bauen, `selbst`, `tests/tests.py`; jede Abweichung vom Stand
   vorher erklären. Verschieben sich nur Zeilennummern, wird das erwartete Ergebnis mit
   `tests/tests.py <Fall> --neu` übernommen.
5. **README ergänzen:** jeder neue Befehl und jede neue Tabelle (sonst Fehler in Teil 2).
6. **Übernehmen:** Änderungen als Patch auf den aktuellen Vault anwenden, neu bauen, `selbst`,
   Commit und Push; wird der Push abgewiesen, erst `git pull --rebase`, dann erneut.

**Typische Lesefehler,** auf die eine neue Lesestelle zu prüfen ist:

| Fehler | Abhilfe |
|---|---|
| Maß hinter einem Straßennamen als Hausnummer gelesen („Rodelweg 3,0 km“) | Zahlen mit Komma oder Einheit sind keine Hausnummer |
| Titel aus der ersten Zeile gelesen, die jetzt der Kopf ist | Titel aus der ersten Zeile `# …` |
| Überschrift am Dateianfang erwartet | Überschrift im ganzen Text suchen |
| Zeilennummern verschoben durch einen neuen Kopf | Kopf nur mit Dokumentart als Leerzeilen lesen |
| Summenzeile einer Tabelle als Ding gelesen („zusammen“) | Summenzeilen auslassen |
| Pfeile des öffentlichen Netzes als private Verbindung | eigene Tabelle; private Verbindungen gelten als Duzen |
| fett statt kursiv, andere Trennzeichen | die Form des Leitfadens ist maßgeblich; Abweichung im Dokument berichtigen |

**Ändert sich eine bestehende Form,** werden Leitfaden, Lesestelle und betroffene Dokumente im
selben Zug angeglichen.

---

## 10 · Was nicht in die Datenbank gehört

- **Kanon, der nur dort steht** — was die Welt sagt, steht in einem Dokument.
- **Handeinträge** — auch nicht in den Kennungsregistern und Datendateien der Erzeuger.
- **Chat-Sätze** — Beschlüsse aus dem Gespräch kommen zuerst in ihr Dokument.
- **Neutrale Beispiele als Welt** — Leitfäden nur in ihren eigenen Tabellen.
- **Zugangsdaten** und Daten von außerhalb der Welt.

---

## 11 · Checkliste

- [ ] Vor der Arbeit gefragt, was es schon gibt (`ding`, `wer`, `suche`, `formen`)?
- [ ] Liegen Datenbank, Werkzeug, Kennungsregister und README in `10 Welten/<Welt>/Werkzeuge/`?
- [ ] Wird jede Art an genau einer Stelle gelesen?
- [ ] Steht keine Kennung im Text eines Bandes, und ist keine neu vergeben?
- [ ] Hat jeder Dokumenttyp seine Form im Leitfaden, und liest die Datenbank sie?
- [ ] Steht jeder Befehl in der README?
- [ ] Nach der Änderung: `alle_notizen.sh`, `selbst` ohne neuen Fehler, neue Hinweise geprüft, Commit und Push?
- [ ] Änderung am Werkzeug zuerst in einer Kopie geprüft, mit Stand vorher und nachher?

---

## Fertig

Die Datenbank ist in Ordnung, wenn sie aus dem aktuellen Stand gebaut ist, ihre
Selbstprüfung ohne Fehler läuft, jeder neue Hinweis geprüft ist und die Werkzeugtests wie
vorher laufen.
