# Leitfaden für Regelwerke

**Zweck dieses Dokuments:** festlegen, wie ein Regelwerk gebaut, formuliert, geprüft und
gepflegt wird — in jedem Worldbuilding-Projekt. Er ist der Leitfaden über den Leitfäden. Jeder
neue Leitfaden entsteht nach diesen Regeln, jeder bestehende wird bei der nächsten
Überarbeitung daran angeglichen.

**Er sagt nicht, wie die Welt ist.** Wie die Welt ist, steht im Kanon. Wie eine Welt
aufgebaut wird, steht im Leitfaden Worldbuilding; welche Register es gibt und wer welche
Angabe führt, ebenfalls.

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; den Index `Leitfäden.md`; alle Leitfäden, die an den Gegenstand grenzen; alle Dokumente des Gegenstands vollständig (Abschnitt 10) |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `leitfaden "<Wörter>"` für Regeln, die es schon gibt, `formen "<Typ>"` für die Formen, die die Datenbank liest |
| **3 · Schreiben** | Aufbau nach Abschnitt 3, jede Regel prüfbar (Abschnitte 4 bis 6), jede Regel an genau einer Stelle (Abschnitt 8); als Entwurf im Chat |
| **4 · Abschließen** | nach Freigabe in den Vault, Index und angrenzende Leitfäden nachziehen, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 13) |

**Wer entscheidet** (Regelbuch, Abschnitt 1):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler, falsche Verweise auf Abschnitte oder Dateien; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | jeden neuen Leitfaden und jede Änderung an einem Leitfaden; das Auflösen von Widersprüchen und Abweichungen |
| **Der Auftraggeber entscheidet** | jede Änderung an einem Leitfaden; Leitfäden werden nur nach seinem OK geändert |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht vollständig im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Jeder Leitfaden verweist darauf und sagt in einem
Absatz, was er für seinen Dokumenttyp heißt (Abschnitt 3).

---

## 1 · Regelwerk und Kanon

| Art | Beantwortet | Beispiele | `dokumentart` |
|---|---|---|---|
| **Regelwerk** | Wie wird etwas gemacht? | allgemeine Leitfäden (Worldbuilding, Dokumenttypen, Storytelling) und Fachleitfäden zu einzelnen Gegenständen | `leitfaden` (in einer Welt) |
| **Kanon** | Wie ist die Welt? | Ortsbände, Organisationsbände, Personenprofile, Pläne, Register | `kanon`, `entwurf`; Register `register` |
| **Ablage** | Was ist gerade offen oder passiert? | offene Punkte, Chroniken, Übergabedokument | `arbeit`; Chroniken `register` |

**Die Trennung ist strikt.** Ein Regelwerk enthält keine Einwohnerzahlen, keine Namen
von Figuren als Festlegung und keine Einzelfallentscheidungen. Ein Kanondokument
enthält keine Anweisungen an den Schreibenden.

**Der einzige erlaubte Grenzfall:** Ein Regelwerk darf ein Kanonbeispiel zitieren, um
eine Regel zu zeigen. Es bleibt Beispiel und wird als solches erkennbar gemacht.

---

## 2 · Vorrangordnung

Bei Widersprüchen gilt diese Reihenfolge, von oben nach unten:

| Rang | Quelle |
|---|---|
| 1 | **Die Anweisung im laufenden Chat.** Sie schlägt jedes Dokument. |
| 2 | **Die Grundanweisungen des Projekts** — Rahmenfestlegung und Arbeitsregeln |
| 3 | **Dieser Leitfaden** — für Form und Aufbau von Regelwerken |
| 4 | **Der speziellste zuständige Leitfaden** — Fach schlägt Allgemein |
| 5 | **Der allgemeine Leitfaden** |
| 6 | **Kanondokumente** |

**Innerhalb des Kanons gilt:** Bei Widersprüchen zwischen Text und Plan gilt der Plan.

**Speziell schlägt allgemein**, aber nur im eigenen Gegenstand. Ein Fachleitfaden
entscheidet über die Abläufe seines Fachgebiets, nicht über Satzbau.

**Was der Vorrang nicht erlaubt:** eine Regel stillschweigend zu übergehen. Wer eine
untere Regel wegen einer oberen bricht, sagt es in der Antwort in einem Satz.

---

## 2a · Ausnahmen werden dokumentiert

**Eine Anweisung im Chat schlägt jede Regel — aber sie wird festgehalten.** Sonst
stolpert der nächste Durchgang wieder über dieselbe Stelle, meldet sie als Fehler und
kostet eine Runde.

**Festgehalten wird an zwei Stellen:**

| Ort | Was dort steht |
|---|---|
| **Im betroffenen Kanondokument**, direkt beim Element | ein Halbsatz: gegen welche Regel es verstößt und dass es so gewollt ist |
| **Im Ausnahmenregister des Projekts** | eine Zeile: Element, Dokument, verletzte Regel, Grund, Datum der Entscheidung |

**Der Halbsatz im Dokument ist Pflicht**, auch wenn die Ausnahme im Register steht.
Gelesen wird beim Arbeiten das Dokument, nicht das Register.

**Formulierung:** Der Vermerk nennt die Regel und die Entscheidung, nicht die
Vorgeschichte. Beispiel: „Doppelvorname trotz Jahrgang 2002 — bewusst so." Kein
Gegenbeispiel-Muster wie: „Eigentlich falsch, wurde aber nicht geändert."

**Was keine Ausnahme ist:** eine Regel, die für einen ganzen Typ nicht passt. Die wird
in der Regel selbst geändert, nicht Fall für Fall ausgenommen. Häufen sich Ausnahmen
derselben Art, wird die Regel überarbeitet (Abschnitt 12).

---

## 3 · Aufbau eines Leitfadens

Jeder Leitfaden hat dieselbe Reihenfolge:

1. **Titel** als einzige H1
2. **Zweckabsatz** — zwei bis fünf Sätze: wofür er da ist, was er ausdrücklich nicht regelt
3. **Grundlagenzeile**, wenn es externe Quellen gibt (Vorschriften, Normen, Vorbilder)
4. **`## 0 · Kurzablauf`** *(Entwurf)* — eine Tabelle der Schritte: lesen, in der Datenbank
   fragen, schreiben, abschließen, jeweils mit Abschnitt und Befehl; darunter **Wer
   entscheidet**: was Claude selbst berichtigt, was Claude als Entwurf vorschlägt, was der
   Auftraggeber entscheidet
5. **`## Grundsatz`** *(Entwurf)* — Verweis auf den Leitfaden Worldbuilding, dazu ein Absatz
   „Für … heißt das“, die fachliche Grenze des Typs und, wo es sie gibt, die erlaubte
   Reibung. Der volle Grundsatz steht nur im Leitfaden Worldbuilding
6. **Nummerierte Abschnitte** im Muster `## 1 · Titel`, thematisch sortiert, nicht chronologisch
7. **Glossar**, wenn der Leitfaden eigene Begriffe einführt
8. **In der Weltdatenbank**, bei jedem Leitfaden eines Dokumenttyps: welche Formen die
   Datenbank liest und was sie daraus macht
9. **Checkliste** am Ende, wenn er beim Schreiben laufend angewendet wird
10. **`## Fertig`** *(Entwurf)* mit einem Satz, wann das Dokument fertig ist

**Dateiname:** `Leitfaden <Gegenstand>.md`, ohne Datum, ohne Versionsnummer, Umlaute
umschrieben (`Leitfaden Gebaeudefuehrer.md`).

**Abschnittstiefe:** höchstens `###`. Was eine vierte Ebene bräuchte, ist ein eigener
Abschnitt oder ein eigener Leitfaden.

**Umfang:** so lang wie nötig. Ab etwa 700 Zeilen wird geprüft, ob ein Teil ein eigener
Leitfaden ist.

---

## 4 · Wie eine Regel formuliert wird

**Eine Regel ist ein Satz, bei dem man hinterher entscheiden kann, ob er eingehalten
wurde.** Alles andere ist eine Absichtserklärung und gehört nicht in ein Regelwerk.

| Statt | Besser |
|---|---|
| „Beschreibungen sollten nicht zu lang sein." | „Höchstens drei Sätze je Raum." |
| „Namen möglichst passend wählen." | „Vor jeder Vergabe das Namensregister lesen; einen bereits vergebenen Namen nur erneut verwenden, wenn Ort und Jahrgang sich unterscheiden." |
| „Auf Konsistenz achten." | „Ändert sich eine Personalzahl, werden alle Dokumente der zugehörigen Kaskade im selben Zug angepasst." |

**Weitere Anforderungen:**

- **Ein Gegenstand je Regel.** Zwei Anforderungen in einem Satz werden zwei Sätze.
- **Schwellen als Zahl.** „Kurz", „selten" und „sparsam" bekommen einen Wert, wo einer
  bestimmbar ist.
- **Ausnahmen stehen bei der Regel**, nicht in einem eigenen Abschnitt am Ende.
- **Der Regelgrund steht nur dort, wo er das Anwenden erleichtert.** Sonst weggelassen.
- **Kein Konjunktiv** und keine Höflichkeitsformeln: „wird", nicht „sollte möglichst".

---

## 5 · Beispiele und Gegenbeispiele

**Jede Regel, die ohne Beispiel missverstanden werden kann, bekommt eines.** Ein
Beispiel ist kein Schmuck, sondern die Definition des Grenzfalls.

**Das Muster:** ein zutreffendes Beispiel, ein nicht zutreffendes, beide kurz und aus
diesem Projekt. Gegenbeispiele werden als solche gekennzeichnet und nie so gesetzt,
dass sie beim Überfliegen wie die Regel aussehen.

**Grenzfälle sind wichtiger als der Normalfall.** Der Normalfall wird ohnehin richtig
gemacht.

---

## 6 · Prüfbarkeit

**Zu jeder Regel gehört ein Erkennungsmerkmal:** woran sieht man, dass sie verletzt
wurde? Wer das nicht beantworten kann, hat keine Regel formuliert, sondern eine
Stimmung beschrieben.

**Checklisten** stehen am Ende eines Leitfadens und enthalten nur Fragen, die mit Ja
oder Nein beantwortbar sind.

**Selbstprüfung:** Wo ein Leitfaden das vorsieht, wird das Ergebnis nach der Arbeit
gegen ihn gehalten. Gefundene Fehler werden benannt und behoben. Findet sich nichts,
wird das Ergebnis der Prüfung nicht in den Chat geschrieben.

**Prüfung durch die Datenbank:** Lässt sich ein Verstoß an den Daten der Welt
erkennen (Zahl, Name, Adresse, Zeit, Fläche), bekommt die Regel eine Prüfung in der
Selbstprüfung der Weltdatenbank, und der Leitfaden nennt sie.

---

## 7 · Keine negativen Verweise, keine Historie

**Ein Leitfaden beschreibt den gültigen Stand.** Er enthält keine Sätze darüber, was
früher galt, was geändert wurde oder was jemand vorher falsch gemacht hat.

**Änderungen ersetzen den Text**, sie kommentieren ihn nicht. Aus einer Regel wird eine
andere Regel, nicht eine Regel mit angehängter Korrektur.

**Wo Historie gebraucht wird**, steht sie in den offenen Punkten oder im Übergabedokument
der Sitzung, nicht im Regelwerk.

---

## 8 · Jede Regel steht genau an einer Stelle

**Wiederholung ist der häufigste Fehler in gewachsenen Regelwerken** und die Ursache
fast aller Widersprüche.

- Eine Regel gehört in den Leitfaden, dessen Gegenstand sie betrifft.
- Andere Leitfäden verweisen darauf, statt sie zu wiederholen: „Namen nach
  `Leitfaden Namensregister.md`, Abschnitt 1."
- **Kurzfassungen sind erlaubt**, wenn sie als solche erkennbar sind und die Quelle
  nennen. Sie enthalten nie eine Einzelheit, die in der Quelle fehlt.

**Wenn eine Regel an zwei Stellen passt**, entscheidet, wer sie beim Arbeiten zuerst
braucht.

---

## 9 · Widersprüche melden statt auflösen

**Ein gefundener Widerspruch zwischen zwei Regeln oder zwischen Regel und Kanon wird
benannt**, nicht im Vorbeigehen entschieden.

**Das Verfahren:** in der Antwort beide Seiten nennen, den Vorschlag zur Auflösung
machen, entscheiden lassen. Erst danach wird geschrieben.

**Ausnahme:** Offensichtliche Schreib- und Rechenfehler werden jederzeit ohne Zustimmung
berichtigt und die Berichtigung genannt. Verschiebt die Berichtigung weitere Dinge,
wird der Auftraggeber vorher über die Änderung informiert; berichtigt wird trotzdem,
denn ein Fehler bleibt ein Fehler.

---

## 10 · So entsteht ein neuer Leitfaden

| Schritt | Was passiert |
|---|---|
| **1 · Gegenstand abgrenzen** | In einem Satz: was regelt er, was regelt er nicht, welcher bestehende Leitfaden grenzt an? |
| **2 · Ist-Erhebung** | Alle vorhandenen Dokumente dieses Gegenstands **vollständig lesen**. Das Regelwerk wird aus dem abgeleitet, was da ist, nicht neu erfunden. |
| **3 · Muster ziehen** | Was machen alle gleich? Das wird Regel. Was macht nur eines? Das wird geprüft, nicht verallgemeinert. |
| **4 · Abweichungen listen** | Unterschiede zwischen gleichartigen Dokumenten werden gesammelt und zur Entscheidung vorgelegt, nicht stillschweigend vereinheitlicht. |
| **5 · Entwurf** | Nach Abschnitt 3 dieses Leitfadens aufgebaut. |
| **6 · Abnahme** | Vorlegen, ändern, freigeben. |
| **7 · Einordnen** | In die Vorrangordnung einhängen, Querverweise in angrenzenden Leitfäden setzen, doppelte Regeln dort löschen. |

**Ein Leitfaden wird nie aus dem Gedächtnis geschrieben**, auch nicht über einen
Gegenstand, der eben bearbeitet wurde.

---

## 11 · Sprache und Form

- **Deutsch**, sachlich, dritte Person oder unpersönlich. Keine Anrede.
- **Tabellen** für alles Aufzählbare mit zwei oder mehr Merkmalen, Fließtext für
  Begründungen und Grenzfälle.
- **Fettdruck** für den tragenden Teil einer Regel, höchstens einmal je Absatz.
- **Keine Emojis, keine Symbole** außer den Trennzeichen `·` und `—`.
- **Zahlen:** Maße, Mengen und Beträge als Ziffern, alles andere bis zwölf ausgeschrieben.
- **Dateinamen und Abschnitte** werden in Code-Auszeichnung genannt, damit sie beim
  Suchen auffindbar sind.

---

## 12 · Pflege

**Ein Leitfaden wird geändert, sobald eine Entscheidung ihn überholt** — nicht am Ende
der Sitzung und nicht beim nächsten Mal.

**Wer eine Regel ändert, prüft im selben Zug:**

- Gibt es Kurzfassungen dieser Regel in anderen Leitfäden?
- Widerspricht die neue Regel einem Kanondokument? Dann wird der Kanon mit angepasst
  oder der Widerspruch gemeldet.
- Wird die Regel durch eine Ausnahme im Kanon bereits gebrochen? Dann gehört die
  Ausnahme in die Regel.

**Eine Regel, die zweimal hintereinander nicht befolgt werden konnte, ist falsch
formuliert** und wird überarbeitet, nicht wiederholt.

---

## 13 · Checkliste vor dem Fertigstellen

- [ ] Steht im Zweckabsatz, was der Leitfaden **nicht** regelt?
- [ ] Hat er einen Kurzablauf mit „Wer entscheidet“, und verweist der Grundsatz auf den Leitfaden Worldbuilding?
- [ ] Ist jede Regel ein prüfbarer Satz mit erkennbarem Verstoß?
- [ ] Hat jede missverständliche Regel ein Beispiel und ein Gegenbeispiel?
- [ ] Steht jede Regel genau einmal im gesamten Regelwerk?
- [ ] Sind alle Verweise auf andere Leitfäden mit Dateiname und Abschnitt versehen?
- [ ] Enthält der Leitfaden Kanoninhalte, die dort nicht hingehören?
- [ ] Enthält er Sätze über frühere Stände oder Korrekturen?
- [ ] Ist die Vorrangordnung eingehalten, oder widerspricht er einem höherrangigen Leitfaden?
- [ ] Ist jede bewusste Ausnahme im Dokument vermerkt und im Ausnahmenregister eingetragen?
- [ ] Sind Schwellen beziffert, wo ein Wert bestimmbar ist?
- [ ] Nennt der Leitfaden eines Dokumenttyps im Abschnitt „In der Weltdatenbank“ die Formen, die die Datenbank liest?
- [ ] Hat jede Regel, deren Verstoß an den Daten erkennbar ist, eine Prüfung in der Datenbank?
- [ ] Steht am Ende ein `## Fertig` mit dem Satz, wann das Dokument fertig ist?

---

## Fertig *(Entwurf)*

Ein Leitfaden ist fertig, wenn er nach Abschnitt 3 aufgebaut ist, jede Regel prüfbar ist
und genau einmal steht, er freigegeben, im Index eingetragen und mit den angrenzenden
Leitfäden abgeglichen ist und die Checkliste ganz erfüllt ist.
