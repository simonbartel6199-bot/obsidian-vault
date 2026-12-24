# Leitfaden Weltdatenbank *(Entwurf)*

**Zweck dieses Dokuments:** festlegen, wie die Weltdatenbank einer Welt aufgebaut ist,
gebaut, befragt und geprüft wird und wie eine neue Welt oder eine neue Art in sie kommt —
so, dass jedes Projekt von Anfang an mit ihr arbeitet und nichts eigens gesagt werden muss.

**Er regelt nicht:** in welchen Formen ein einzelner Dokumenttyp geschrieben wird, damit die
Datenbank ihn liest — das steht im Abschnitt „In der Weltdatenbank“ des Leitfadens dieses
Typs; die gemeinsamen Formen stehen im Leitfaden Dokumenttypen, Abschnitt 1.2 und 1.7. Den
Platz der Datenbank in der Welt regelt der Leitfaden Worldbuilding, Abschnitt 3a.

**Er setzt voraus:** Leitfaden Worldbuilding (Abschnitt 3a), Leitfaden Dokumenttypen
(Abschnitt 1.6 und 1.7), Regelbuch Abschnitt 4 (Dokumentarten).

---

## 1 · Zweck und Grundsatz

**Die Weltdatenbank ist ein Werkzeug, kein Kanon.** Sie wird aus den Dokumenten der Welt
erzeugt und sagt nichts, was nicht in ihnen steht. Bei Widerspruch gilt das Dokument; die
Datenbank wird neu gebaut, nie von Hand berichtigt.

**Wofür sie da ist:**
- **finden** — ein Name, eine Zahl, eine Adresse, ein Termin, ein Raum, ohne zu blättern
- **eindeutig zuordnen** — jedes Ding hat eine feste Kennung, auch wenn zwei gleich heißen
- **verknüpfen** — wer wo wohnt, wer wozu gehört, wer was weiß
- **prüfen** — Widersprüche zwischen Dokumenten, Plänen und Geschichte, bevor jemand sie liest

**Die Dokumente bleiben Prosa.** Kennungen, Tabellen der Datenbank und Prüfergebnisse
stehen nie in einem Band; die Datenbank liest die Bände so, wie sie geschrieben sind.

---

## 2 · Die Dateien

**Alles liegt im Ordner `Werkzeuge/` der Welt.**

| Datei | Was sie ist | Versioniert |
|---|---|---|
| `welt.db` | die Datenbank (SQLite) | nein — sie entsteht bei jedem Bau neu |
| `weltdb.py` | das Werkzeug: bauen, abfragen, prüfen | ja |
| `welt_ids.json` | das Kennungsregister: jede je vergebene Kennung | ja |
| `personen_ids.json` | das Kennungsregister der Personen | ja |
| Erzeuger (`*_notizen.py`, `personen.py` …) | lesen je eine Art aus den Dokumenten | ja |
| Datendateien (`*.json`) | Zwischenstände der Erzeuger und Daten der Pläne (Straßenregister, Räume, Vorrat der Namen) | ja |
| `README.md` | Anleitung mit jedem Befehl | ja |

**Wann neu gebaut wird:** sobald eine Quelle neuer ist als die Datenbank — ein Band, eine
Erzählgrundlage, ein Kapitel, ein Kleiderschrank, ein Plan, eine Datendatei oder ein
Leitfaden. Wer die Datenbank befragt, bekommt immer den Stand der Dokumente; der Neubau
läuft von selbst und dauert unter einer Minute.

---

## 3 · Weg der Daten und Erzeuger

> Kanondokumente, Register und Erzählgrundlagen → Erzeuger → Stichwortnotizen und
> Datendateien → Weltdatenbank → erzeugte Register, Lesefassungen, Prüfungen, Szenen

**Eine Lesart je Art.** Jede Art wird an genau einer Stelle gelesen — Personen in einem
Erzeuger, Bauwerke in einem anderen, Kalender in einem dritten. Wer eine Art anders lesen
will, ändert ihren Erzeuger, nicht die Datenbank und nicht die anderen Werkzeuge.

**Die Erzeuger schreiben nur Abgeleitetes:** Stichwortnotizen, Lesefassungen, erzeugte
Register und Datendateien, jeweils mit `dokumentart: abgeleitet` oder `register` im Kopf.
Was sie schreiben, wird nie von Hand geändert.

**Eine Prüfung, die unabhängig bleiben soll,** liest die Dokumente selbst und nicht die
Datenbank, damit ein Lesefehler der Datenbank nicht zugleich ihre eigene Prüfung täuscht.

---

## 4 · Kennungen

**Jedes Ding bekommt eine feste Kennung** aus Weltkürzel, Art und laufender Nummer, etwa
`XX-P-00001`. Sie wird beim ersten Lesen vergeben, im Kennungsregister festgehalten und nie
geändert, gelöscht oder neu vergeben — auch nicht, wenn das Ding umbenannt wird oder aus den
Dokumenten verschwindet.

| Kürzel | Art |
|---|---|
| `P` | Personen |
| `A` | Adressen |
| `S` | Straßen und Plätze |
| `G` | Gebiete: Viertel, Teilgebiete, Dörfer, Höfe, Zonen |
| `N` | Natur: Gipfel, Pässe, Gewässer, Wälder, Wiesen, Schutzgebiete |
| `B` | Bauwerke ohne Nummer im Bauwerksverzeichnis |
| `O` | Organisationen |
| `BT` | Betriebe |
| `V` | Vereine |
| `FK` | Fraktionen |
| `AC` | Achsen des öffentlichen Netzes |
| `F` | Feste, Bräuche, Veranstaltungen |
| `T` | Termine |
| `E` | Ereignisse und Epochen |
| `H` | Einträge der Zeitleiste |
| `FZ` | Fahrzeuge |
| `TM` | Teams |
| `R` | Räume |
| `K` | Kleidungsstücke |
| `C` | Geschehen der Chronik |
| `NA` | Nachrichten |
| `EZ` | Einsätze |

**Bauwerke mit Nummer im Bauwerksverzeichnis** behalten diese Nummer als Kennung (Leitfaden
Gebäudeführer, 7a).

**Kennungen stehen nur** in der Datenbank, in den Kennungsregistern, in den
Stichwortnotizen und in der Besetzung der Kapitelnotizen — nie im Text eines Bandes.

**Ein neues Kürzel** wird erst vergeben, wenn eine neue Art dazukommt (Abschnitt 9); es
darf mit keinem bestehenden verwechselt werden.

---

## 5 · Arten und Tabellen

**Alles mit Kennung steht in der Tabelle der Dinge**, mit Art und Namen. Dazu kommen:

| Tabelle | Inhalt |
|---|---|
| **Namen** | jeder Name, Kurzname und jede Kennung eines Dings, ohne Groß- und Kleinschreibung |
| **Eigenschaften** | Felder eines Dings: Alter, Adresse, Fläche, Baustil, Ruhetag, Sitze … |
| **Beziehungen** | zwischen zwei Dingen: liegt in, wohnt in, Mitglied von, führt, arbeitet bei, Familie, beteiligt an, besitzt … |
| **Abschnitte** | jeder Abschnitt jedes Dokuments der Welt mit Volltextsuche |
| **Fundstellen** | wo ein Ding genannt ist, mit Dokument, Abschnitt und Zeile |
| **Dokumente** | jedes Dokument der Welt mit seiner Dokumentart |
| **Netze** | Verbindungen, Spitznamen, laufende Späße; Pfeile des öffentlichen Netzes für sich |
| **Zeit** | Termine je Tag, Öffnungszeiten, Wetter, Spiele, Rennen, Zeitleiste |
| **Erzählen** | Stränge, Aufenthalte, Geschehen, Nachrichten, Profile der Hauptfiguren |
| **Pläne** | Lagen, Hausnummern, Straßenverläufe, Zonen der Themenkarten, Räume und Maße |
| **Register** | Zahlen, Ausnahmen, Namen und ihre Vergabe |
| **Leitfäden** | Abschnitte mit eigener Volltextsuche, Formen und Fragen der Checklisten — getrennt von der Welt, damit ihre neutralen Beispiele nicht geprüft werden |

**Welche Form eines Dokuments wozu wird,** steht im Abschnitt „In der Weltdatenbank“ seines
Leitfadens; die Datenbank selbst gibt sie mit der Abfrage `formen` aus.

---

## 6 · Abfragen

**Gefragt wird die Datenbank, nicht das Gedächtnis** (Leitfaden Worldbuilding, 3a). Jeder
Befehl steht in der Anleitung der Werkzeuge; die wichtigsten:

| Frage | Befehl |
|---|---|
| Was ist das, wer ist das? | `ding`, `wer` |
| Wo steht etwas? | `suche` (Volltext der Welt), `leitfaden` (Volltext der Leitfäden) |
| Wo liegt es, wie weit ist es? | `entfernung`, `zonen`, `halt`, `fahrt` |
| Was ist an einem Tag? | `termine`, `offen`, `wetter`, `feiertage`, `spiele`, `rennen` |
| Was ist geschehen, wer weiß es? | `geschichte`, `wo`, `weiss`, `weiss_nicht`, `straenge` |
| Wer gehört wozu? | `achsen`, `zahl`, `bauform`, `alltag`, `fahrzeuge` |
| Wie schreibe ich einen Typ? | `formen`, `checkliste` |
| Welche Art hat ein Dokument? | `dokumentart` |

**Im Code** öffnet `weltdb.verbindung()` die Datenbank und baut sie vorher neu, wenn nötig.

---

## 7 · Prüfen

**Die Selbstprüfung** (`weltdb.py selbst`) schreibt einen Bericht mit Fehlern und Hinweisen;
geändert wird nichts.

| Teil | Prüft |
|---|---|
| **1 Links** | Beziehungen, Kennungen und Fundstellen zeigen auf Dinge, Bände und Abschnitte, die es gibt; keine Kennung doppelt, kein Ding ohne Namen |
| **2 Werkzeuge** | jeder Band wird von einem Werkzeug gelesen, keine Tabelle leer, kein Fehler beim Bauen, jeder Befehl in der Anleitung |
| **3 Verknüpfungen** | Räume in keinem Haus, Vereine ohne Mitglied, Feste ohne Zeile im Kalender, Termine ohne Ort, Späße ohne Beteiligte |
| **4 Vollständigkeit** | Bauwerke ohne Punkt auf dem Plan, Dokumente ohne Dokumentart, Achsen ohne Beteiligte, Leitfäden ohne Abschnitt zur Datenbank |
| **5 Aus der Geschichte** | was die Geschichte setzt und in keinem Band steht |
| **6 Namen** | Namen gegen die Grundsätze des Namensregisters |
| **7 Adressen** | jede Adresse der Bände gegen den Plan |
| **8 Karten** | Orte gegen die Zonen der Themenkarten |
| **9 Pläne** | Räume und Flächen der Grundrisse gegen ihre Bücher |

**Fehler** werden behoben, bevor weitergearbeitet wird. **Hinweise** werden geprüft und
zur Entscheidung vorgelegt, wenn eine Entscheidung nötig ist; was bestätigt bleibt, kommt in das
Ausnahmenregister oder eine Datendatei der bestätigten Lagen, damit es nicht wieder gemeldet
wird.

**Die weiteren Prüfungen** (`pruefen`, Faktenabgleich, Kapitelprüfung) laufen gegen Szenen
und Kapitel (Leitfaden Storytelling, C6a). **Die Nachtprüfung** führt alle zusammen über
jede Welt und schreibt ihren Bericht in die Inbox.

---

## 8 · Eine neue Welt einrichten

**Die Datenbank kommt vor dem ersten Band.**

1. **Weltkürzel festlegen** — zwei Buchstaben, mit keinem bestehenden verwechselbar.
2. **Werkzeuge übernehmen** — den Ordner `Werkzeuge/` einer bestehenden Welt mit Datenbank in
   die neue Welt kopieren, ohne Datenbank, Kennungsregister und Datendateien.
3. **Umstellen** — Weltkürzel, Pfade, Namen der Dokumente und alles, was der alten Welt
   gehört (Liste der Hauptfiguren, Organisationen im Erzeuger, Marker der Mundart), auf die
   neue Welt.
4. **Namensdatenbank anlegen** — eigener Vorrat mit den Herkünften der neuen Welt (Leitfaden
   Namensregister, Abschnitt 3).
5. **Leeres Kennungsregister anlegen** und die Datenbank zum ersten Mal bauen.
6. **Selbstprüfung** laufen lassen; ohne Dokumente muss sie ohne Fehler durchlaufen.
7. **Mit jedem neuen Dokumenttyp** seine Lesestelle prüfen oder bauen (Abschnitt 9), bevor
   der erste Band dieses Typs geschrieben wird.

---

## 9 · Eine neue Art oder Form aufnehmen

**Zuerst der Erzeuger, dann das Dokument.**

1. **Form festlegen** — wie der Typ geschrieben wird, damit sie lesbar ist; im Leitfaden des
   Typs unter „In der Weltdatenbank“ eintragen.
2. **Lesestelle bauen** — im Erzeuger der Art oder in `weltdb.py`; bei einer neuen Art ein
   Kürzel vergeben (Abschnitt 4).
3. **In einer Kopie prüfen** — Datenbank neu bauen, Selbstprüfung und Werkzeugtests laufen
   lassen und mit dem Stand vorher vergleichen; neue Befunde müssen erklärt sein.
4. **Anleitung ergänzen** — jeder neue Befehl und jede neue Tabelle steht in der Anleitung
   der Werkzeuge.
5. **Übernehmen und sichern** — erst dann in den Vault, mit Commit.

**Ändert sich eine bestehende Form,** werden Leitfaden, Lesestelle und die betroffenen
Dokumente im selben Zug angeglichen.

---

## 10 · Was nicht in die Datenbank gehört

- **Kein Kanon, der nur dort steht.** Was die Welt sagt, steht in einem Dokument.
- **Keine Handeinträge.** Was falsch gelesen wird, wird in der Lesestelle berichtigt, nicht in
  der Datenbank.
- **Keine Chat-Sätze.** Was nur im Gespräch beschlossen wurde, kommt zuerst in das
  zuständige Dokument.
- **Keine neutralen Beispiele als Welt.** Leitfäden stehen in eigenen Tabellen und werden nicht
  gegen die Welt geprüft.
- **Keine Zugangsdaten**, keine Daten von außerhalb der Welt.

---

## 11 · Checkliste

- [ ] Liegt die Datenbank mit Werkzeug, Kennungsregistern und Anleitung im Ordner `Werkzeuge/` der Welt?
- [ ] Wird jede Art an genau einer Stelle gelesen?
- [ ] Steht keine Kennung im Text eines Bandes?
- [ ] Hat jede neue Art ein eigenes Kürzel, und ist keine Kennung neu vergeben?
- [ ] Hat jeder Dokumenttyp seine Form im Abschnitt „In der Weltdatenbank“ seines Leitfadens, und liest die Datenbank sie?
- [ ] Steht jeder Befehl in der Anleitung?
- [ ] Läuft die Selbstprüfung ohne Fehler, und sind alle Hinweise geprüft?
- [ ] Wurde jede Änderung am Werkzeug zuerst in einer Kopie geprüft?

---

## Fertig

Der Leitfaden Weltdatenbank regelt das Werkzeug, mit dem jede Welt gesucht, verknüpft und
geprüft wird — den Grundsatz, dass die Datenbank Werkzeug und kein Kanon ist, die Dateien im
Ordner der Werkzeuge und den Neubau von selbst, den Weg der Daten mit einer Lesart je Art,
die festen Kennungen mit ihren Kürzeln, die Arten und Tabellen, die Abfragen, die
Selbstprüfung in neun Teilen und die weiteren Prüfungen, das Einrichten einer neuen Welt, das
Aufnehmen einer neuen Art oder Form, was nicht in die Datenbank gehört, und eine Checkliste.
