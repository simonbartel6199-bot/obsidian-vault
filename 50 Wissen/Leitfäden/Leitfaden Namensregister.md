# Leitfaden Namensregister

**Zweck dieses Dokuments:** festlegen, wie das Namensregister einer Welt aufgebaut ist,
nach welchen Grundsätzen Namen vergeben werden und wie ein Name eingetragen wird.

**Gegenstand:** der Vorrat aller Vor- und Nachnamen einer Welt, mit der Angabe, wie oft
jeder bereits vergeben ist. **Vorrat und Zähler führt die Namensdatenbank der Welt**; das
Register wird aus ihr erzeugt und nicht von Hand geändert. Ausgewählt, geprüft und gezählt
wird mit der Datenbank, nicht mit dem Register.

**Er regelt nicht:** alle übrigen Register (Leitfaden Register und Chroniken) und die
Personen selbst (Personenleitfäden).

**Die Grundsätze stehen hier und als Kurzfassung im Kopf des Registers**, damit beim
Benennen niemand woanders nachschlagen muss.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden, vor allem die acht Grundsätze (Abschnitt 1) und den Vergabeweg (Abschnitt 4) |
| **2 · Vorschlagen** | mit dem Namenswerkzeug der Welt, im Ordner `Werkzeuge/`: `python3 namen.py vorschlagen --geschlecht w\|m --jahr <Geburtsjahr> [--regional\|--ueberregional] [--ort "<Ort>"] [--organisation "<Org>"]`; Nachnamen mit `--nachname`, Personen der Geschichte mit `--historisch` |
| **3 · Prüfen** | `python3 namen.py pruefen "<Vorname Nachname>" --jahr <Geburtsjahr> --ort "<Ort>"`; ohne Befund weiter |
| **4 · Neuer Name** | steht er nicht im Vorrat: `python3 namen.py neu "<Name>" --rolle … --gruppe "<Gruppe>"`, erst dann vergeben |
| **5 · Abschließen** | Person im Band anlegen, `sh alle_notizen.sh` (schreibt das Register neu), `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 6) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Namen aus dem Vorrat; neue Namen für den Vorrat |
| **Der Auftraggeber entscheidet** | welcher Name vergeben wird; jede Ausnahme von den Grundsätzen (gleicher Nachname ohne Verwandtschaft, Doppelvorname gegen den Jahrgang, weitergegebener voller Name) |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Namen heißt das:** Die Welt ist vielfältig. Regionale Namen stehen neben
zugezogenen, alte Namen neben neuen, und Herkunft zeigt sich in Namen, ohne zur
Schublade zu werden.

**Fachliche Richtigkeit bleibt:** Namen passen zu Jahrgang und Herkunft.

---

## 1 · Die Grundsätze der Vergabe

| # | Grundsatz | Regel |
|---|---|---|
| 1 | **Mischung** | etwa zwei Drittel regionale, ein Drittel überregionale Namen |
| 2 | **Jahrgang** | der Vorname passt zum Geburtsjahr |
| 3 | **Kombination** | regionaler Vorname mit allgemeinem Nachnamen und umgekehrt ist der Normalfall |
| 4 | **Ähnlichkeit** | auch klanglich zu nahe Namen werden gemieden, nicht nur identische |
| 5 | **Obergrenze** | **höchstens fünf Vergaben je Name** im ganzen Projekt |
| 6 | **Kein Bezug** | Träger desselben Namens stehen **in keiner Verbindung zueinander** |
| 7 | **Ein Name je Zusammenhang** | ein Name möglichst nur einmal in seinem Zusammenhang: in der Geschichte einmal je Epoche, in der Gegenwart nur bei Personen, die nichts miteinander zu tun haben |
| 8 | **Voller Name eindeutig** | Vor- und Nachname zusammen werden in der ganzen Welt **nur einmal** vergeben, für Gegenwart und Geschichte gemeinsam; Vor- und Nachnamen einzeln zählen weiter nach den Grundsätzen 4 bis 7. Ausnahme: ein Name, den eine Familie über Generationen weitergibt — bei beiden Personen festgehalten, mit Unterscheidung („der Ältere“ oder die Lebensjahre), im Ausnahmenregister |

### Zu Grundsatz 4 · Ähnlichkeit

**Zu nah ist, was man beim Lesen verwechselt** — Boyens neben Boysen, Ketels neben
Ketelsen. Besonders streng gilt das innerhalb einer Organisation, einer Gruppe oder eines
Teilgebiets.

### Zu Grundsatz 5 und 6 · Obergrenze und kein Bezug

**Ein Name darf bis zu fünfmal vergeben werden**, aber seine Träger dürfen **keinen Bezug
zueinander** haben: nicht im selben Ort, nicht in derselben Organisation, nicht in
derselben Gruppe, nicht im selben Beziehungsnetz.

**Der Grund:** Zwei Janas an derselben Wache erzeugen in jeder Szene eine Verwechslung.
Zwei Janas in verschiedenen Ecken der Welt merkt niemand.

**Gleicher Nachname heißt beim Lesen Verwandtschaft.** Tragen zwei Personen denselben
Nachnamen ohne verwandt zu sein, ist das eine Ausnahme und wird vermerkt — im Eintrag
beider Personen und im Ausnahmenregister. Sind sie verwandt, steht die Verwandtschaft
ausdrücklich in beiden Einträgen.

### Zu Grundsatz 2 · Jahrgang

**Maßgeblich ist das Geburtsjahr, nicht das Alter.** Mit dem Jahreswechsel der Welt
verschiebt sich das Alter, die Jahrgangsgruppe nicht.

**Doppelvornamen mit Bindestrich** gehören überwiegend zu älteren Jahrgängen; bei
jüngeren sind sie ohne Bindestrich üblich. Abweichungen sind möglich, werden aber im
Ausnahmenregister vermerkt.

---

## 2 · Aufbau des Registers

| # | Abschnitt | Gliederung |
|---|---|---|
| — | **Kopf** | Zweck mit dem Hinweis, dass das Register erzeugt wird, Kurzfassung der Grundsätze, Lesart des Zählers |
| 1 | **Vornamen weiblich** | nach Jahrgangsgruppe |
| 2 | **Vornamen männlich** | nach Jahrgangsgruppe |
| 3 | **Nachnamen** | nach Herkunftsart |
| 4 | **Doppelnamen und Namenskombinationen** | Vornamen mit und ohne Bindestrich, Ehenamen |
| 5 | **Nicht-regionale Herkunft** | nach Herkunftsraum |
| 6 | **Sondergruppen** | je Ort oder Gruppe mit eigener Namenstradition |
| 7 | **Zahlen** | Bestand und Vergaben |

### Die Jahrgangsgruppen

**Fünf Gruppen**, benannt nach Geburtsjahren mit dem heutigen Alter in Klammern:

> vor 1955 · 1955–1970 · 1970–1985 · 1985–2000 · nach 2000

**Die Grenzen richten sich nach dem Jahr der Welt** und werden bei einem Projekt mit
anderer Zeit angepasst.

### Die Nachnamen nach Herkunftsart

**Nach Bildung gegliedert**, nicht alphabetisch — etwa patronymisch, Orts- und
Herkunftsnamen, Berufs- und Übernamen, überregional übliche, regionale Bildungen. Die
Arten richten sich nach der Region der Welt.

### Sondergruppen

**Ein eigener Abschnitt, wo ein Ort oder eine Gruppe eine eigene Namenstradition hat** —
eine Siedlung mit anderer Herkunft, eine Sprachminderheit. Gegliedert nach Nachnamen und
Vornamen, bei Vornamen nach älteren und jüngeren Jahrgängen.

---

## 3 · Die Namensdatenbank und der Zähler

**Jede Welt hat ihre eigene Namensdatenbank.** Sie besteht aus dem Vorrat, also allen Namen
mit Rolle, Herkunftsgruppe und Jahrgangsgruppe oder Epoche, dazu der Festlegung, welche
Herkünfte in dieser Welt regional sind, und aus den Zählern, die aus den Personen der Welt
berechnet werden. Das Register ist die lesbare Fassung dieser Datenbank.

**Eine neue Welt mit anderen Namensherkünften baut ihre eigene Namensdatenbank**, bevor der
erste Name vergeben wird: einen eigenen Vorrat aus ihren Herkünften, eine eigene Festlegung,
was regional ist, eigene Jahrgangsgruppen und Epochen. Den Vorrat einer anderen Welt
übernimmt sie nicht; übernommen werden darf nur das Werkzeug.

**Gezählt wird aus den Personen der Welt**, nicht von Hand: Jede Person mit Vor- und
Nachnamen zählt bei ihrem Vornamen und bei ihrem Nachnamen; Vornamen und Nachnamen zählen
getrennt. Dieselbe Person zählt einmal, auch wenn sie mehrfach genannt ist.

**Lebende und Personen der Geschichte zählen getrennt:**

> Helle **(1)** · Olwen **(h1)** · Alasdair **(1 · h1)** · Janne

Helle hat eine lebende Trägerin, Olwen eine in der Geschichte, Alasdair beides. Lebend ist,
wer in der Gegenwart der Welt vorkommt; Geschichte, wer nur in der Vergangenheit vorkommt.
**Namen ohne Zahl sind frei.** Die Obergrenze von fünf gilt für jeden der beiden Zähler; ein
Name mit **(5)** ist für Lebende gesperrt, mit **(h5)** für die Geschichte.

**Nachtrag:** Nennen die Bände einen Träger, der noch keine eigene Person in der Datenbank
ist, zählt er als Nachtrag am Namen mit, damit kein vergebener Name frei erscheint. Ist die
Person angelegt, entfällt der Nachtrag.

### In der Weltdatenbank

| Teil | Wo und wie |
|---|---|
| **Vorrat** | eine Datendatei im Ordner `Werkzeuge/` der Welt: je Name Rolle, Herkunftsgruppe, Jahrgangsgruppe oder Epoche, regional ja oder nein; in der Datenbank die Tabelle der Namen |
| **Vergabe** | aus den Personen der Welt gerechnet (Personenzeilen der Bände): Vor- und Nachname jeder Person, lebend oder Geschichte; in der Datenbank die Tabelle der Vergaben |
| **Register** | vom Namenswerkzeug der Welt erzeugt, mit `dokumentart: register` im Kopf; nie von Hand geändert |
| **Werkzeug** | schlägt freie Namen vor, prüft einen Namen gegen alle Grundsätze und nimmt einen neuen Namen in den Vorrat auf |

**Ein neuer Name kommt zuerst in den Vorrat**, dann zur Person; danach wird die Datenbank
neu gebaut und das Register neu erzeugt.

---

## 4 · So wird ein Name vergeben

1. **Jahrgangsgruppe oder Epoche bestimmen** aus dem Geburtsjahr oder der Zeit
2. **Vorschläge aus der Datenbank holen:** nur freie Namen oder solche unter fünf, passend
   zu Jahrgang oder Epoche, regional oder überregional, ohne Träger und ohne klanglich nahen
   Namen im selben Ort oder in derselben Organisation
3. **Den gewählten Namen mit der Datenbank prüfen:** voller Name frei, kein Bezug, keine
   Ähnlichkeit im Umfeld, Jahrgang passend
4. **Mischung und Kombination prüfen:** Stimmt das Verhältnis regional zu überregional, und
   passt die Kombination?
5. **Person in den Bänden anlegen**
6. **Datenbank neu bauen:** Zähler und Register folgen von selbst

**Ein neuer Name, der noch nicht im Vorrat steht**, wird zuerst in der passenden Gruppe in
den Vorrat aufgenommen und dann vergeben.

**Gefunden wird mit der Datenbank**, nicht mit dem Gedächtnis und nicht durch Blättern im
Register.

*Beispiel:* Vorrat `Werkzeuge/namen_vorrat.json`, Werkzeug `Werkzeuge/namen.py`
mit `vorschlagen`, `pruefen` und `neu`; das Register schreibt `alle_notizen.sh`.

---

### Arbeitsnamen, Straßen und Haltestellen in großen Städten *(Entwurf)*

**Große Stadt:** ab rund 100.000 Einwohnern, unabhängig von der Zahl der Viertel.

- **Vorbildnamen bleiben im Kanon**, bis Orte und Gebäude ihre eigenen Namen haben; erlaubt
  ist nur der Zusatz „(Arbeitsname)“. Offene Gebäudenamen führt eine eigene Liste.
- **Beschriftungen in Plänen** behalten die Arbeitsnamen bis zum nächsten Planschritt;
  Texte und Register werden sofort umbenannt.
- **Straßennamen** werden erst vergeben, wenn alle Namen der Geschichte feststehen. Ein
  Name, den ein Kapitel nennt, darf stehen bleiben, steht aber als **vorgemerkt** im
  Ortsnamenregister (Herkunft, Plan-Lage, „tragende Straße, Stufe 1“).
- **Haltestellen** bekommen Namen erst mit den Straßennamen. Bis zum Verkehrsband werden sie
  nur erwähnt, wenn sie Zugang zu einer Einrichtung, einem Gebäude oder einem Platz geben.

---

## 5 · Die Zahlen

**Am Ende des Registers steht eine Tabelle:**

| | Register | davon lebend vergeben | davon in der Geschichte vergeben |
|---|---|---|---|
| Vornamen weiblich | | | |
| Vornamen männlich | | | |
| Nachnamen | | | |

Dazu die gesperrten Namen und die über fünf. **Sie wird mit dem Register erzeugt**, nicht
von Hand geführt, und zeigt, ob der Vorrat noch reicht.

---

## 6 · Checkliste

- [ ] Hat die Welt ihre eigene Namensdatenbank?
- [ ] Trägt das Register die acht Grundsätze als Kurzfassung im Kopf?
- [ ] Wurde der Name mit der Datenbank vorgeschlagen und geprüft?
- [ ] Stand ein neuer Name zuerst im Vorrat?
- [ ] Passt der Vorname zum Geburtsjahr?
- [ ] Ist der Name höchstens fünfmal vergeben?
- [ ] Hat kein anderer Träger desselben Namens einen Bezug zu dieser Person?
- [ ] Ist kein klanglich zu naher Name im selben Umfeld?
- [ ] Ist ein gleicher Nachname ohne Verwandtschaft vermerkt?
- [ ] Stimmt die Mischung regional zu überregional?
- [ ] Wurde das Register nach dem Anlegen neu erzeugt?
- [ ] Trägt das erzeugte Register im Kopf `dokumentart: register`?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Ein Name ist vergeben, wenn er mit der Datenbank vorgeschlagen und geprüft ist, im
Vorrat steht, die Person im Band angelegt ist, das Register neu erzeugt ist und die
Selbstprüfung der Weltdatenbank ohne Fehler läuft.
