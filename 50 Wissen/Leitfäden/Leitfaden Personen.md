# Leitfaden Personen

**Zweck dieses Dokuments:** festlegen, wie Menschen in den Welten beschrieben werden —
vom kurzen Eintrag im Personenband bis zum eigenen Vollprofil einer Hauptfigur: wie
der jeweilige Band aufgebaut ist, wie tief ein Eintrag geht, was darin zwingend
beantwortet sein muss und wie ein fertiger Absatz aussieht.

**Gegenstand:**
- **Teil P · Personenband** — der Band über alle benannten Menschen eines Ortes oder
  einer Organisation. Wann er entsteht, steht im **Leitfaden Dokumenttypen, Abschnitt
  9.4**, für Organisationen in Abschnitt 5.
- **Teil V · Vollprofil** — nur der Verweis; geregelt im **Leitfaden Vollprofil**.

**Er regelt nicht:** Familie und Umfeld der Hauptfiguren (Leitfaden Kurzprofilband), die
Wechselwirkung zwischen Figuren (Leitfäden zu den Beziehungsnetzen), die Sprechweise
(Leitfaden Dialogregeln) und die Garderobe im Einzelnen (Kleiderschrank).

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden, Teil A und Teil P; Leitfaden Dokumenttypen, Abschnitt 1.2 (Personenzeile) und 9.4 (wann ein Personenband entsteht); Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, wer da ist** | in der Weltdatenbank: `wer "<Name>"`, `ding "<Ort oder Organisation>"`, `suche "<Rolle>"`; vor jeder neuen Person prüfen, ob es sie schon gibt |
| **3 · Benennen** | Namen mit `python3 namen.py vorschlagen …` und `pruefen …` (Leitfaden Namensregister, Abschnitt 4); Alter zum Bezugsjahr der Welt (A 2) |
| **4 · Schreiben** | je Person die Personenzeile und zwei bis fünf Sätze mit Aufhänger (P 4), Gruppen als Sammelabschnitt (P 5); jede Person individuell und vielfältig, kein stereotyper Aufhänger; als Entwurf direkt in den Band und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | Verteilung über den Band prüfen (A 4), Tabelle im Ortsband nachziehen (P 1), `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (P 8) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | neue Personen mit Name, Alter, Rolle und Aufhänger; den Aufstieg in eine tiefere Stufe |
| **Der Auftraggeber entscheidet** | welcher Name vergeben wird; wer ein Kurz- oder Vollprofil bekommt; jede Änderung an einer Person, die in anderen Bänden steht |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für die Menschen eines Ortes heißt das:** Die Läden haben Inhaber, die Werkstätten
laufen, die Handwerke gibt es noch, die Betriebe sind in zweiter oder dritter
Generation. Alte Leute sind Teil des Ortes, nicht sein Problem.

**Für Figuren heißt das:** Sie haben Freunde, die bleiben, Arbeit, die sie können, und
ein Umfeld, das sie trägt. Wer jung ist, hat eine Perspektive; wer alt ist, wird
gebraucht.

**Für beide gilt:** Frauen stehen selbstverständlich in Leitung, Technik, Handwerk und
Einsatz.

**Im Zweifel die schönere Variante.**

**Reibung ist erlaubt, nur nicht als Grundton:** Eine Figur ohne Bruchstelle ist keine
Figur, sondern ein Werbeplakat.

---

## Teil A · Gemeinsame Regeln

### A 1 · Die drei Tiefen

| Tiefe | Wer | Umfang je Person | Wo geregelt |
|---|---|---|---|
| **Eintrag im Personenband** | alle benannten Menschen eines Ortes oder einer Organisation | zwei bis fünf Sätze, 150 bis 600 Zeichen | Teil P |
| **Kurzprofil** | Familie und Umfeld der Hauptfiguren, Nebenfiguren mit eigenen Szenen | — | Leitfaden Kurzprofilband |
| **Vollprofil** | Hauptfiguren | 25.000 bis 50.000 Zeichen | Leitfaden Vollprofil |

**Wer ein tieferes Profil hat, steht in der flacheren Stufe trotzdem** — mit Absatz und
Verweis, damit der Personenband vollständig bleibt.

**Wer Aussehen in Einzelheiten, Innenleben oder Werdegang braucht, steigt eine Stufe
auf.** Der Personenband wird dafür nicht dicker.

### A 2 · Namen, Titel und Alter

**Jeder Name wird vor der Vergabe mit der Namensdatenbank vorgeschlagen und geprüft**,
mit Jahrgangsprüfung (Leitfaden Namensregister, Abschnitt 4).

**Format, überall gleich:** „Vorname Nachname (Alter), Rolle." **Akademische Titel**
werden berufsrealistisch eingesetzt — die Ärztin hat ihren Dr., der Bootsbauer keinen.

**Geführt wird das Geburtsdatum, angezeigt das Alter.** Das Vollprofil führt das Datum
im Steckbrief. Der Personenband und die Tabelle im Ortsband zeigen das Alter **zum
Bezugsjahr der Welt**, das im Kopf des Bandes steht. Wechselt das Bezugsjahr, laufen alle
Stellen mit, an denen das Alter steht.

**Namen als Running Gag für die Leserschaft sind erlaubt** — Personen der
Öffentlichkeit, deren Name beiläufig auf Rolle oder Beruf anspielt, ohne dass die
Figuren es kommentieren (ein Bestatter namens „Jörg G. Stank", eine Ärztin namens
„G. Sund"). Sie dürfen in jede Richtung gehen, bleiben aber ulkig und nehmen der Szene
nicht ihren Ernst. Auch ihre Namen stehen im Vorrat der Namensdatenbank.

### A 3 · Der Aufhänger

**Jede benannte Person bekommt einen Aufhänger** — eine Eigenheit, eine Reibung oder
eine offene Frage, die sie unterscheidbar macht. Kein reines Namedropping.

**Reibung statt zwingender Konflikt.** Ein Aufhänger darf eine Spannung zu einem
bereits etablierten Menschen sein; er muss nicht zum ausgewachsenen Konflikt werden.
Die Prüffrage: *Gibt es hier ein Interesse, das mit jemand Bekanntem in Beziehung steht
— und wenn ja, wie stark soll das ausgespielt werden?* Nicht jede Person braucht eines.

### A 4 · Verteilung

**Alters- und Geschlechterverteilung werden über den ganzen Band geprüft**, nicht je
Eintrag — mit dem Grundsatz als Maßstab: jünger, weiblicher, gemischter als die
Realität, wo das plausibel ist.

### A 5 · In der Weltdatenbank

**Jede Person steht in der Weltdatenbank** (Leitfaden Worldbuilding, Abschnitt 3a). Sie
bekommt beim ersten Eintrag eine feste Kennung, die nie im Band steht; Szenen und Kapitel
ordnen Namen über ihre Besetzung dieser Kennung zu. Gelesen werden diese Formen; sie sind
verbindlich:

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Eintrag** | Personenzeile (Leitfaden Dokumenttypen, 1.2) in jedem Band, in dem die Person vorkommt | Person mit Geburtsjahr aus dem Alter, Rolle und Fundstellen |
| **Verwandtschaft** | „Tochter von …“, „ihr Bruder …“, „verheiratet mit …“; im Vollprofil `**Großvater: Vorname Nachname (86).**` | Familie; die Prüfung meldet unplausible Altersabstände und Widersprüche |
| **Ort** | Jede Person hat einen Ort. Wer fest wohnt: Adresse `Straße Hausnummer` oder „wohnt in …“; im Gebietsband steht die Person unter ihrem Teilgebiet; im Steckbrief der Profile das Feld `\| **Wohnort** \| … \|`. Wer keinen festen Wohnort hat, gehört zu dem Ort, an dem seine Organisation, sein Verein oder sein Betrieb steht (Abschnitt des Bands, Ortszeile des Vereins, Rolle); wer nachweislich von außerhalb kommt (etwa Fahrer von Teams mit Sitz außerhalb), steht „außerhalb des Tals“ (Simon, 25.12.2026) | wohnt in, Viertel, Teilgebiet; sonst verortet bei; außerhalb des Tals |
| **Geburtsdatum** | im Steckbrief `\| **Geburtsdatum** \| 9. Oktober 2000 (26) \|` oder „geboren 16. August 1978“ im Abschnitt der Person | Geburtstag und Alter an jedem Tag der Welt |
| **Namen** | Vor- und Nachname einmalig (Leitfaden Namensregister); Titel stehen vor dem Namen und gehören nicht zum Namen | Namen und Vergabe |

**Eine Person, die nur im Fließtext steht**, ohne Personenzeile, kennt die Datenbank
nicht; wer wiederkommen soll, bekommt eine Personenzeile.

---

## Teil P · Personenband

### P 1 · Wann der Band entsteht

**Sobald die Personenliste eines Ortes zweistellig wird** — oder bei Organisationen,
sobald mehr als 40 Personen benannt sind oder das Personalkapitel den halben Band
einnimmt.

**Im Ortsband bleibt dann:**
- eine **Tabelle** mit Name, Alter, Rolle und Teilgebiet
- der **Verweis** auf den Personenband, mit Dateinamen

**So findet man beim Lesen des Ortsbands jemanden, ohne den Band zu wechseln**, und die
Absätze stehen trotzdem nur einmal.

**In großen Städten** (ab rund 100.000 Einwohnern) gibt es keinen Personenband: Die
Menschen stehen im Stadtteilband, Kapitel 13 (Leitfaden Viertelband, 19b).

---

### P 2 · Umfang

Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften.

| Ort | Richtwert |
|---|---|
| **kleiner Ort, zehn bis zwanzig Personen** | 8.000 bis 18.000 Zeichen |
| **Hauptort, dreißig bis fünfzig Personen** | 18.000 bis 35.000 Zeichen |

**Die Personenzahlen gelten für den Anfang.** Mit der Zeit darf die Zahl steigen, wenn Personen
aus anderen Bänden, Geschichten oder Netzen hinzukommen; der Band wächst dann mit, ohne dass
etwas erzwungen wird.

**Richtwert je Person: 150 bis 600 Zeichen**, zwei bis fünf Sätze. **Die Spannen sind
Richtwerte, keine Vorgabe;** ein Eintrag, der sagt, wer die Person ist, was sie tut und woran
man sie festmacht, ist vollständig, auch wenn er kürzer ist.

---

### P 3 · Gliederung

**Nach Teilgebieten, nicht alphabetisch.** Beim Schreiben sucht man Menschen an einem
Ort, nicht im Register.

**Zuerst ein Abschnitt „Ortsweit"** für die Funktionsträger, die für den ganzen Ort
stehen — Bürgermeisterin, Wehrführung, Pfarrer, Schulleitung. Danach die Teilgebiete.

**Je Teilgebiet:**

1. **Die Personen**, in loser Ordnung — Funktionsträger des Teilgebiets zuerst, dann die
   übrigen
2. **Sammelabschnitte**, wo sie gebraucht werden
3. **Verweis auf das örtliche Beziehungsnetz** als Abschluss — Pflicht

**Was außerhalb der Teilgebiete liegt**, bekommt einen eigenen Abschnitt: Umland, Höfe,
Anlagen, „außerhalb der Mauer".

---

### P 4 · Der Eintrag

**Form: ein kurzer Absatz von zwei bis fünf Sätzen**, nicht eine Zeile.

> **Name (Alter), Rolle oder Wohnlage.** Was die Person tut. Eine Besonderheit ihrer
> Arbeit oder ihres Hauses. Eine Eigenheit oder ein Verhältnis zu anderen.

**Musterabsatz:**

> **Jan-Otto Andresen (58), Bootsbauer am Stintmarkt.** Werkstatt direkt am Wasser,
> Rutsche zum See. Repariert, was auf dem See schwimmt, und baut im Winter ein Boot im
> Jahr. Wohnt über der Werkstatt, seit vierzig Jahren dieselbe Aussicht.

**Pflichtangaben je Eintrag:**
- Name und Alter
- Rolle, Beruf oder Wohnlage
- **ein Aufhänger** nach A 3
- eine Angabe, an der man sie in einer Szene festmachen kann — Ort, Gewohnheit, Uhrzeit

**Was nicht hineingehört:** Aussehen in Einzelheiten, Innenleben, Werdegang. Wer das
braucht, bekommt ein Kurzprofil.

**Verweis, wo es eines gibt.** Personen mit Kurzprofil oder Vollprofil stehen hier
trotzdem — mit Absatz und Verweis.

---

### P 5 · Sammelabschnitte

**Eine eigene Form für Gruppen, die nur gemeinsam vorkommen:** die Stände eines
Wochenmarkts, die Belegschaft einer Werkstatt, die Bewohner eines Hauses, eine
Mannschaft.

**Aufbau:** ein Einleitungssatz zur Gruppe, dann je Mitglied **eine Zeile** nach der
Personenformel:

> Vorname Nachname (Alter), Rolle — Aufhänger.

**Der Auslöser:** Die Personen treten in Szenen nur als Gruppe auf, und einzelne Absätze
würden den Band aufblähen, ohne etwas hinzuzufügen.

**Aufstieg ist möglich:** Wer aus der Gruppe heraustritt und eigene Szenen bekommt,
erhält einen eigenen Absatz — und bleibt in der Gruppe als Zeile stehen.

---

### P 6 · Verbindungen

**Die Verhältnisse zwischen den Menschen eines Ortes stehen im örtlichen
Beziehungsnetz, nicht hier.** Dort sind sie als Tabelle mit Richtung und Stärke
geführt; hier stünden sie nur ein zweites Mal — und driften dann auseinander.

**Je Teilgebiet steht deshalb eine Zeile mit Verweis**, am Ende der Personen:

> *Verbindungen dieses Teilgebiets: siehe örtliches Beziehungsnetz, Abschnitt
> „Kaiviertel".*

**Was trotzdem im Eintrag steht:** eine Verbindung, die zur Person selbst gehört und
sie erklärt — wem sie liefert, bei wem sie arbeitet, mit wem sie verwandt ist. Sie
steht dort als Teil des Aufhängers, nicht als eigene Beziehungsangabe.

**Die Grenze:** Ein Satz über die Person und ihre Lage gehört hierher. Ein Verhältnis
zwischen zwei Personen mit Richtung und Gewicht gehört ins Netz.

---

### P 7 · Was nicht in den Personenband gehört

| Nicht hier | Sondern |
|---|---|
| Hauptfiguren ausformuliert | Vollprofil (Leitfaden Vollprofil) |
| Familie und Umfeld der Hauptfiguren | Kurzprofilband |
| Verhältnisse zwischen Personen des Ortes | örtliches Beziehungsnetz |
| Beziehungen der Hauptfiguren | privates Beziehungsnetz |
| Politik, Ämter, Wirtschaftsverflechtung | öffentliches Netz |
| Beschreibung von Häusern und Läden | Gebäudeführer oder Gebäudebuch |
| Struktur der Organisation, in der jemand arbeitet | Organisationsband |
| Ereignisse aus Geschichten | Chronik |

---

### P 8 · Checkliste Personenband

- [ ] Ist der Band nach Teilgebieten gegliedert, nicht alphabetisch, mit „Ortsweit" vorn?
- [ ] Steht das Bezugsjahr der Altersangaben im Kopf des Bandes?
- [ ] Hat jedes Teilgebiet die Verweiszeile auf das örtliche Beziehungsnetz?
- [ ] Hat jeder Eintrag zwei bis fünf Sätze, mit Aufhänger?
- [ ] Ist jede Person an einem Ort, einer Gewohnheit oder einer Uhrzeit festzumachen?
- [ ] Stehen Personen mit eigenem Profil hier ebenfalls, mit Verweis?
- [ ] Sind Gruppen als Sammelabschnitt geführt statt als Einzelabsätze?
- [ ] Gibt es zu jeder bespielten Einrichtung des Ortes jemanden?
- [ ] Stimmen Alters- und Geschlechterverteilung über den ganzen Band?
- [ ] Hat jede Person ihre Personenzeile, und ist die Datenbank danach neu gebaut?
- [ ] Sind alle Namen mit der Namensdatenbank vorgeschlagen und geprüft?
- [ ] Steht im Ortsband die Tabelle mit Verweis, mit denselben Altersangaben?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?
- [ ] Ist überall die schönere plausible Variante gewählt worden?

---

## Teil V · Vollprofil

**Das Vollprofil regelt der Leitfaden Vollprofil** — Vorarbeit, Umfang, die fünfzehn
Kapitel, die Stimme der Figur und die Formen für die Weltdatenbank. Die gemeinsamen
Regeln aus Teil A gelten auch dort.

---

## Fertig

Ein Personenband ist fertig, wenn jeder Eintrag freigegeben ist, jede Person ihre
Personenzeile und ihren geprüften Namen hat, die Tabelle im Ortsband stimmt, die
Checklisten ganz erfüllt sind und die Selbstprüfung der Weltdatenbank ohne Fehler läuft.
