# Leitfaden Personen

**Zweck dieses Dokuments:** festlegen, wie Menschen in den Welten beschrieben werden —
vom kurzen Eintrag im Personenband bis zum eigenen Vollprofil einer Hauptfigur: wie
der jeweilige Band aufgebaut ist, wie tief ein Eintrag geht, was darin zwingend
beantwortet sein muss und wie ein fertiger Absatz aussieht.

**Gegenstand:**
- **Teil P · Personenband** — der Band über alle benannten Menschen eines Ortes oder
  einer Organisation. Wann er entsteht, steht im **Leitfaden Dokumenttypen, Abschnitt
  9.4**, für Organisationen in Abschnitt 5.
- **Teil V · Vollprofil** — das eigene Dokument über eine Hauptfigur. Wer ein
  Vollprofil bekommt, steht im **Leitfaden Worldbuilding, Abschnitt 8**; die
  Kapitelfolge im **Leitfaden Dokumenttypen, Abschnitt 9.2**.

**Er regelt nicht:** Familie und Umfeld der Hauptfiguren (Leitfaden Kurzprofilband), die
Wechselwirkung zwischen Figuren (Leitfäden zu den Beziehungsnetzen), die Sprechweise
(Leitfaden Dialogregeln) und die Garderobe im Einzelnen (Kleiderschrank).

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden, Teil A und Teil P; Leitfaden Dokumenttypen, Abschnitt 1.2 (Personenzeile) und 9.4 (wann ein Personenband entsteht); Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, wer da ist** | in der Weltdatenbank: `wer "<Name>"`, `ding "<Ort oder Organisation>"`, `suche "<Rolle>"`; vor jeder neuen Person prüfen, ob es sie schon gibt |
| **3 · Benennen** | Namen mit `python3 namen.py vorschlagen …` und `pruefen …` (Leitfaden Namensregister, Abschnitt 4); Alter zum Bezugsjahr der Welt (A 2) |
| **4 · Schreiben** | je Person die Personenzeile und zwei bis fünf Sätze mit Aufhänger (P 4), Gruppen als Sammelabschnitt (P 5); jede Person individuell und vielfältig, kein stereotyper Aufhänger; als Entwurf im Chat, erst nach Freigabe in den Band |
| **5 · Abschließen** | Verteilung über den Band prüfen (A 4), Tabelle im Ortsband nachziehen (P 1), `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (P 8) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | neue Personen mit Name, Alter, Rolle und Aufhänger; den Aufstieg in eine tiefere Stufe |
| **Der Auftraggeber entscheidet** | welcher Name vergeben wird; wer ein Kurz- oder Vollprofil bekommt; jede Änderung an einer Person, die in anderen Bänden steht |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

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
| **Eintrag im Personenband** | alle benannten Menschen eines Ortes oder einer Organisation | zwei bis fünf Sätze, acht bis zwölf Zeilen | Teil P |
| **Kurzprofil** | Familie und Umfeld der Hauptfiguren, Nebenfiguren mit eigenen Szenen | — | Leitfaden Kurzprofilband |
| **Vollprofil** | Hauptfiguren | 440 bis 600 Zeilen | Teil V |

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
| **Wohnort** | Adresse `Straße Hausnummer` oder „wohnt in …“; im Gebietsband steht die Person unter ihrem Teilgebiet; im Kurzprofil `\| **Wohnort** \| … \|` | wohnt in, Viertel, Teilgebiet |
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

---

### P 2 · Umfang

| Ort | Richtwert |
|---|---|
| **kleiner Ort, zehn bis zwanzig Personen** | 120 bis 220 Zeilen |
| **Hauptort, dreißig bis fünfzig Personen** | 280 bis 450 Zeilen |

**Richtwert je Person: acht bis zwölf Zeilen**, inklusive Leerzeilen.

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
| Hauptfiguren ausformuliert | Vollprofil (Teil V) |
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

### V 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Namensdatenbank** | Namen vorschlagen und prüfen, mit Jahrgang (Leitfaden Namensregister, Abschnitt 4) |
| **Gebietsband des Wohnorts** | wo sie lebt, was es dort gibt |
| **Personenband des Wohn- und Arbeitsorts** | wer dort schon lebt — Nachbarn, Kollegen, Ladeninhaber |
| **Gebäudebuch der Wohnung** | wie sie wohnt |
| **Organisationsband des Arbeitgebers** | Rolle, Einheit, Dienstform |
| **Beziehungsnetze** | wer schon existiert und wie die Verhältnisse stehen |
| **Kurzprofile der Familie** | wer dazugehört |

**Was vorher feststehen muss:** Name, Geburtsdatum, Wohnort, Beruf und die eine
Eigenschaft, aus der sich der Rest entwickelt.

**Ein Vollprofil entsteht nicht auf einen Schlag.** Es wächst mit den Geschichten, in
denen die Figur vorkommt — was beim Schreiben entsteht, kommt nach der Regel zur
Rückspeisung sofort hierher zurück.

**Die Hauptfigur steht auch im Personenband ihres Ortes**, mit Absatz und Verweis auf
dieses Profil (A 1).

---

### V 2 · Umfang des ganzen Profils

**Richtwert: 440 bis 600 Zeilen.**

**Die Kapitel schwanken stark, das Ganze kaum.** Hat eine Figur wenig Hobbys, hat sie
meist mehr Innenleben — die Summe bleibt erstaunlich stabil.

| Kapitel | Umfang |
|---|---|
| I · Steckbrief | 12–20 |
| II · Aussehen und Stil | 40–80 |
| III · Persönlichkeit | 40–90 |
| IV · Beruf | 15–50 |
| V · Herkunft und Familie | 12–35 |
| VI · Wohnen | 15–32 |
| VII · Freunde | 15–30 |
| VIII · Beziehungsdynamik | 35–71 |
| IX · Auftreten nach außen | 18–25 |
| X · Lieblingsorte und Hobbys | 33–82 |
| XI · Essen und Ernährung | 12–18 |
| XII · Ausstattung | 13–23 |
| XIII · Fortbewegung | 11–19 |
| XIV · Typischer Alltag | 13–24 |
| XV · Eigenheiten auf einen Blick | 50–70 |

**Alle fünfzehn Kapitel sind verbindlich, in dieser Reihenfolge.** Hat ein Kapitel in
einer Welt keine Entsprechung, bleibt es mit einer Zeile stehen, die das festhält. Die
Nummerierung ändert sich nie, damit Profile vergleichbar bleiben.

---

### V 3 · Kapitel I · Steckbrief

**Umfang:** 12 bis 20 Zeilen. **Tabelle, keine Sätze, keine Verweise.**

| Feld | |
|---|---|
| **Name** | Pflicht |
| **Rufname** | nur, wenn er vom Namen abweicht |
| **Geburtsdatum**, daneben das abgeleitete **Alter** | Pflicht |
| **Körpergröße** | Pflicht |
| **Wohnort** | Pflicht |
| **Beruf und Arbeitgeber** | Pflicht |
| **Beziehungsstatus, mit wem** | Pflicht |
| **Zugehörigkeiten** — Einheit, Verein, Band, Gemeinde | Pflicht |

**Kein Fahrzeug** — das steht in Kapitel XII bei den Gegenständen.

**Keine Verweise im Steckbrief.** Sie stehen in den Kapiteln, in denen man sie erwartet:
die Wohnung in VI, der Arbeitgeber in IV, die Freunde in VII.

**Geführt wird das Geburtsdatum, angezeigt das Alter** (A 2). Mit dem Jahreswechsel der
Welt verschiebt sich das Alter, das Datum nicht.

---

### V 4 · Kapitel II · Aussehen und Stil

**Umfang:** 40 bis 80 Zeilen. **Vier Teile in dieser Reihenfolge:**

| Teil | Inhalt |
|---|---|
| **Maße und Figur** | Größe, Gewicht, Figurtyp, Schwerpunkte — als Einleitungssatz |
| **Körpertabelle** | Partie für Partie von oben nach unten |
| **Haare, Gesicht, Haut** | Farbe, Länge, Form, Besonderheiten, Narben, Zeichnungen |
| **Stil** | Stilprinzip und die drei bis fünf Stücke, die man immer an ihr sieht |

**Die Körpertabelle ist der Kern des Kapitels.** Wer eine Figur über Jahre schreibt,
beschreibt sie sonst jedes Mal etwas anders — die Tabelle hält sie fest.

**Das Profil führt die Garderobe.** Der Kleiderschrank ist die Ausführung und übernimmt
von hier; hier steht nur, was die Figur ausmacht.

**Veränderliche Merkmale werden als veränderlich markiert** — Haarlänge, Bart, Bräune,
Gewicht, Fingernägel, alles, was in einer Szene anders sein kann als im Profil. Ohne
diese Markierung widerspricht jede Winterszene dem Profil.

---

### V 5 · Kapitel III · Persönlichkeit

**Umfang:** 40 bis 90 Zeilen. **Sieben Blöcke, alle verbindlich, in dieser Reihenfolge:**

| Block | Beantwortet |
|---|---|
| **Kernwesen** | der eine Zug, aus dem sich alles andere erklärt |
| **Werte und Antrieb** | wofür sie einsteht, was sie treibt |
| **Unter Druck** | wie sie reagiert, wenn es eng wird |
| **Humor und Kommunikationsstil** | wie sie redet, worüber sie lacht |
| **Schwächen und Widersprüche** | woran sie scheitert, wo sie nicht zu sich selbst passt |
| **Beziehungen** | Konfliktstil, Nähe und Distanz |
| **Verborgenes** | was sie nicht zeigt — **und wer davon weiß** |

**Jeder Block ist ein Absatz, kein Stichwortfeld.** Beschrieben wird Verhalten, nicht
Eigenschaft: „handelt aus dem Bauch, statt lange abzuwägen" statt „impulsiv".

**„Unter Druck" ist der brauchbarste Block.** Im Alltag verhalten sich Figuren
austauschbar; in der Ausnahme unterscheiden sie sich — und Szenen spielen meist in der
Ausnahme.

**„Verborgenes" darf nicht leer bleiben.** Jede Figur hat etwas, das sie nicht zeigt;
wenn nicht, ist sie noch nicht fertig gedacht. **Die Angabe, wer davon weiß**, ist die
Brücke zu den Beziehungsnetzen, wo dieselbe Frage als Asymmetrie auftaucht.

**Was die Figur aus ihrer Arbeit mit nach Hause nimmt, steht hier** — je nachdem, ob es
jemand mitbekommt, in „Verborgenes" oder in „Schwächen und Widersprüche".

---

### V 6 · Kapitel IV · Beruf

**Umfang:** 15 bis 50 Zeilen.

**Pflichtfragen:**
- Was macht sie beruflich, wo, seit wann, mit welcher Ausbildung?
- Wie sieht ein Arbeitstag aus?
- Was kann sie besonders gut, was nicht?
- Wie steht sie zu ihrer Arbeit — Berufung, Broterwerb, Übergang?
- **Wie kommt sie finanziell zurecht, was leistet sie sich, was nicht?**

**Die wirtschaftliche Lage steht hier**, nicht beim Wohnen: Das Geld steht dort, wo es
herkommt.

**Der Verweis auf den Organisationsband gehört hierher**, samt Rolle und Einheit.
Umgekehrt steht die Figur in der Aufstellung dort — **zwei Ausschnitte derselben
Person:** Hier steht, was die Arbeit für sie bedeutet, dort, was ihre Rolle für den
Betrieb bedeutet.

---

### V 7 · Kapitel V · Herkunft und Familie

**Umfang:** 12 bis 35 Zeilen.

**Pflichtfragen:**
- Wo ist sie aufgewachsen, in welchen Verhältnissen?
- Wer gehört zur Familie, mit Alter und Verhältnis?
- Was prägt bis heute?

**Optional:** wie der Kontakt heute ist.

**Verweis auf die Kurzprofile**, statt die Familienmitglieder hier auszuformulieren.

---

### V 8 · Kapitel VI · Wohnen

**Umfang:** 15 bis 32 Zeilen.

**Pflichtfragen:**
- Wo wohnt sie, mit wem, seit wann?
- In welcher Form — Eigentum, Miete, geerbt, geteilt?
- Welcher Raum ist ihrer, und wie sieht es dort aus?
- Was bedeutet ihr das Wohnen — Rückzug, Durchgangsstation, Lebensprojekt?

**Verweis auf das Gebäudebuch**, statt die Wohnung zu beschreiben. Hier steht nur, **was
die Figur damit zu tun hat**.

---

### V 9 · Kapitel VII · Freunde

**Umfang:** 15 bis 30 Zeilen.

**Pflichtfragen:**
- Wer gehört zum engen Kreis, seit wann, woher?
- Wer ist Bekanntschaft, wer Freundschaft?
- Wie hält sie Kontakt, und wer meldet sich zuerst?

**Verweis auf das private Beziehungsnetz**, das die Dynamik führt. **Hier steht ihre
Seite, dort die Wechselwirkung.**

---

### V 10 · Kapitel VIII · Beziehungsdynamik

**Umfang:** 35 bis 71 Zeilen.

**Pflichtfragen:**
- Wie verhält sie sich in einer Beziehung?
- Was braucht sie, was gibt sie?
- Was ist ihr Konfliktmuster?
- Wie zeigt sie Zuneigung?

**Optional:** frühere Beziehungen und was davon geblieben ist.

**Die aktuelle Beziehung steht mit Namen** und verweist auf das private Beziehungsnetz.

---

### V 11 · Kapitel IX · Auftreten nach außen

**Umfang:** 18 bis 25 Zeilen.

**Das Kapitel umfasst, was die Figur öffentlich von sich zeigt.** In modernen Welten sind
das die Netzwerke; in anderen Ruf, Auftreten und das, was man über sie erzählt.

**Pflichtfragen:**
- Wo zeigt sie sich, und wie oft?
- Was zeigt sie, was nicht?
- Wie unterscheidet sich das Bild von der Person?
- Wer aus ihrem Umfeld sieht das, und was denkt der darüber?

---

### V 12 · Kapitel X · Lieblingsorte und Hobbys

**Umfang:** 33 bis 82 Zeilen — das Kapitel mit der weitesten Spanne, weil manche Figuren
ein Hobby haben und andere fünf.

**Pflichtfragen:**
- Was macht sie in ihrer freien Zeit, wie oft, allein oder mit wem?
- Wo hält sie sich gern auf, und warum dort?
- Was davon kostet Geld, Zeit oder Kraft?

**Orte mit Verweis** auf Gebäudebuch oder Gebietsband.

**Hobbys mit Ausrüstung** verweisen auf Kapitel XII, statt sie doppelt zu führen.

---

### V 13 · Kapitel XI · Essen und Ernährung

**Umfang:** 12 bis 18 Zeilen.

**Pflichtfragen:**
- Was isst sie regelmäßig, was nie?
- Kocht sie, und wie?
- Wo isst sie auswärts?
- Was trinkt sie, morgens und abends?

**Der Nutzen liegt in den Szenen.** Jede zweite Szene spielt an einem Tisch oder mit
einem Becher in der Hand.

---

### V 14 · Kapitel XII · Ausstattung

**Umfang:** 13 bis 23 Zeilen.

**Je Gegenstand eine Zeile:** was es ist · Modell oder Machart · Besonderheit · **wo es
steht**.

**Hier steht auch das Fahrzeug** als Gegenstand; wie sie damit unterwegs ist, steht in
Kapitel XIII.

**Nur Dinge, die vorkommen.** Eine vollständige Inventarliste braucht niemand — ein
Gegenstand gehört hierher, wenn er in einer Szene auftauchen kann oder etwas über die
Figur sagt.

**Der Standort verweist auf das Gebäudebuch**, wenn es eines gibt.

---

### V 15 · Kapitel XIII · Fortbewegung

**Umfang:** 11 bis 19 Zeilen.

**Pflichtfragen:**
- Womit bewegt sie sich im Alltag, womit auf Strecke?
- Wie fährt sie — schnell, vorsichtig, gern, ungern?
- Was kann sie nicht oder tut sie nicht?

---

### V 16 · Kapitel XIV · Typischer Alltag

**Umfang:** 13 bis 24 Zeilen.

**Aufbau: ein Absatz je wiederkehrendem Tagestyp** — Arbeitstag, freier Tag, Wochenende,
Dienstwoche.

**Pflichtfragen:**
- Wie sieht jeder Tagestyp aus, von morgens bis abends?
- Was ist fest, was wechselt?
- Wann ist sie erreichbar, wann nicht?

**Das Kapitel ist der Terminkalender der Figur** und beantwortet die Frage, die jede
Szenenplanung zuerst stellt: Wo ist diese Person gerade? Im Personenband steht dieselbe
Frage als Kurzform — die eine Angabe, an der man jemanden festmacht (P 4).

---

### V 17 · Kapitel XV · Eigenheiten auf einen Blick

**Umfang:** 50 bis 70 Zeilen. **Das Kapitel mit der engsten Spanne über alle Profile.**

**Es ist die Kurzfassung fürs Schreiben** — das meistgelesene Kapitel, weil man es vor
einer Szene überfliegt.

**Was hineingehört:** Reflexe, Marotten, Gesten, Vorlieben und Abneigungen, körperliche
Gewohnheiten, kleine Regeln, die sich die Figur selbst gesetzt hat.

**Was nicht hineingehört:** Zusammenfassungen dessen, was oben schon steht.

#### Die Stimme der Figur — Pflicht, am Schluss des Kapitels

**Das Vollprofil führt die Sprachmuster.** Sie stehen als Kasten am Ende von Kapitel XV:

| Teil | Inhalt |
|---|---|
| **Sprachmuster** | Tonlage, Tempo, Satzbau, Humorform, wie sie unter Druck spricht |
| **Referenzsatz** | die Variante der Figur zum projektweiten Referenzsatz, mit dem, was verändert ist |
| **Beispielsätze** | drei bis fünf Sätze mit der Situation in Klammern davor |
| **Schriftliche Nachrichten** | wie sie schreibt — Länge, Zeichen, Emojis, Tempo der Antwort |

**Das Stimmenbuch übernimmt diesen Kasten** als Kompaktfassung für den Story-Chat. Ändert
er sich hier, läuft das Stimmenbuch mit.

**Ein wiederkehrendes Zitat außerhalb des Kastens gehört nur dann hierher, wenn es eine
Eigenschaft belegt** — dann beim Merkmal, nicht als Zitatsammlung.

---

### V 18 · Was nicht ins Vollprofil gehört

| Nicht hier | Sondern |
|---|---|
| Beschreibung der Wohnung oder des Hauses | Gebäudebuch |
| Struktur des Arbeitgebers | Organisationsband |
| Wechselwirkung mit anderen Figuren | Beziehungsnetz |
| Garderobe im Einzelnen | Kleiderschrank |
| Familienmitglieder ausformuliert | Kurzprofilband |
| Ereignisse aus Geschichten | Chronik |

---

### V 19 · Checkliste Vollprofil

- [ ] Sind alle fünfzehn Kapitel vorhanden, in fester Reihenfolge?
- [ ] Steht im Steckbrief das Geburtsdatum und daneben das abgeleitete Alter?
- [ ] Ist der Steckbrief frei von Verweisen?
- [ ] Sind veränderliche Merkmale als veränderlich markiert?
- [ ] Hat die Persönlichkeit alle sieben Blöcke, jeder als Absatz?
- [ ] Nennt „Verborgenes", wer davon weiß?
- [ ] Steht die wirtschaftliche Lage im Berufskapitel?
- [ ] Verweisen Wohnen, Freunde und Beruf auf ihre führenden Dokumente?
- [ ] Ist jeder Gegenstand mit Standort geführt?
- [ ] Beantwortet der Alltag, wann die Figur wo und wann sie erreichbar ist?
- [ ] Enthält Kapitel XV nur Neues, keine Zusammenfassung?
- [ ] Steht am Ende von Kapitel XV der Stimmenkasten mit allen vier Teilen?
- [ ] Stimmt das Stimmenbuch mit dem Kasten überein?
- [ ] Ist der Name mit der Namensdatenbank vorgeschlagen und geprüft?
- [ ] Steht die Figur auch im Personenband ihres Ortes, mit Verweis?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Liegt das Profil zwischen 440 und 600 Zeilen, und wenn nicht, warum?

---

## Fertig *(Entwurf)*

Ein Personenband ist fertig, wenn jeder Eintrag freigegeben ist, jede Person ihre
Personenzeile und ihren geprüften Namen hat, die Tabelle im Ortsband stimmt, die
Checklisten ganz erfüllt sind und die Selbstprüfung der Weltdatenbank ohne Fehler läuft.
