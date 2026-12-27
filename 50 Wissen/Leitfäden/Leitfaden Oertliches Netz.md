# Leitfaden Örtliches Beziehungsnetz

**Zweck dieses Dokuments:** festlegen, wie das Netz der Verhältnisse zwischen den
Menschen eines Ortes aufgebaut ist und wie eine Verbindung notiert wird.

**Gegenstand:** wer im Ort mit wem zu tun hat und warum — Nachbarschaften,
Verwandtschaften, Geschäftsbeziehungen, alte Geschichten, Feindschaften. Die Einordnung
steht im **Leitfaden Dokumenttypen, Abschnitt 9.5**.

**Er regelt nicht:** die Menschen selbst (Leitfaden Personen, Teil P), die Hauptfiguren
untereinander (Leitfaden Privates Netz), Politik und Wirtschaft (Leitfaden Öffentliches
Netz).

**Dieses Netz führt die Verhältnisse des Ortes.** Der Personenband verweist darauf und
führt sie nicht mit — sonst driften beide auseinander.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitt 9.5 (Einordnung); den Personenband des Ortes; Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, wer da ist** | in der Weltdatenbank: `wer "<Name>"` je Person, `ding "<Teilgebiet>"`, `suche "<Betrieb oder Verein>"` |
| **3 · Warten auf den Personenband** | das Netz entsteht nach dem Personenband und verbindet nur, was es gibt (Abschnitt 1) |
| **4 · Schreiben** | Gliederung wie der Personenband (Abschnitt 3), je Verbindung eine Zeile mit Richtung und Grund (Abschnitt 5), Konstellationen am Ende (Abschnitt 6); als Entwurf direkt ins Netz und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | Verweiszeilen im Personenband prüfen, `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 9) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Verbindungen mit Richtung und Grund, Konstellationen |
| **Der Auftraggeber entscheidet** | die Freigabe; jede Verbindung, die einen Eintrag im Personenband ändert |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für ein Ortsnetz heißt das:** Die Leute kennen einander, helfen aus, liefern
gegenseitig, halten Plätze frei. Nachbarschaft funktioniert. Alte Rechnungen gibt es,
aber sie sind die Ausnahme und nicht der Grundton.

**Im Zweifel die schönere Variante.**

---

## 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Personenband des Ortes** | wer benannt ist, mit Rolle und Teilgebiet |
| **Ortsband** | Gliederung, Einrichtungen, Erwerbsstruktur |
| **Themenbände** | Vereine, Betriebe, Einrichtungen, in denen Leute zusammenkommen |
| **Weltdatenbank** | `wer "<Name>"`: Schreibweise, Alter, Rolle, bestehende Verbindungen |

**Was vorher feststehen muss:** die benannten Personen des Ortes. **Das Netz entsteht
nach dem Personenband**, nicht davor — es verbindet, was es gibt.

**In großen Städten** (ab rund 100.000 Einwohnern) entsteht das örtliche Netz erst ganz
am Schluss, für die ganze Stadt: vor allem Entscheidungsträger und kirchliche
Organisationen, daneben kleinere Querverbindungen quer durch die Stadt. Die Verweiszeilen
im Menschenkapitel der Stadtteilbände sind seine Vormerkungen.

---

## 2 · Umfang

Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften.

| Ort | Richtwert |
|---|---|
| **kleiner Ort, zehn bis zwanzig Personen** | 8.000 bis 12.000 Zeichen |
| **Hauptort, dreißig bis fünfzig Personen** | 10.000 bis 18.000 Zeichen |

**Die Spannen sind Richtwerte, keine Vorgabe.** Ein Netz, das seine Verbindungen vollständig
führt, ist fertig, auch wenn es darunter bleibt; es wird nicht gestreckt.

**Richtwert: eine Zeile je Verbindung**, dazu die Konstellationen am Ende.

**Das Netz ist kurz — und das ist Absicht.** Es beantwortet, wer mit wem zu tun hat, nicht
wie es sich anfühlt. Das Innenleben steht bei den Personen.

---

## 3 · Aufbau

| # | Abschnitt | |
|---|---|---|
| 1 | Notation | Pflicht |
| 2 | Je Teilgebiet die Verbindungen **innerhalb** | Pflicht |
| 3 | Quer durch den Ort — Verbindungen zwischen Teilgebieten | Pflicht |
| 4 | Nach außen — Verbindungen zu anderen Orten | Pflicht |
| 5 | Konstellationen | Pflicht |
| 6 | Spitznamen und Ortsbezeichnungen | optional |

**Die Gliederung folgt dem Personenband**, damit man beide nebeneinander lesen kann.

---

## 4 · Die Notation

**Projektweit gleich, in allen Netzen:**

| Zeichen | Bedeutung |
|---|---|
| **A ↔ B** | beidseitig etwa gleich stark |
| **A → B** | einseitig gerichtet; A wendet sich B zu, nicht umgekehrt |
| *stärker als* / *schwächer als* | relative Einordnung, wo mehrere Verbindungen im selben Geflecht stehen |

---

## 5 · Die Verbindungstabelle

**Form: zwei Spalten, eine Zeile je Verbindung.**

| Verbindung | Grund |
|---|---|
| Kalle Diercks → Sonja Berg | liefert ihr jeden Morgen seinen Fang |
| Merle Tammsaar → Ellen Voss | jobbt bei ihr neben dem Studium |
| Hendrik Suhr ↔ Steffi Reimers | arbeiten am selben Kai, er an Land, sie an Bord |

**Die Spalte „Grund" ist der eigentliche Inhalt.** Sie beantwortet, **woran** die Verbindung
hängt: eine Lieferung, ein Arbeitsverhältnis, eine gemeinsame Vergangenheit, ein
Liegeplatz, eine Verwandtschaft.

**Pflichtangaben je Zeile:**
- beide Namen, vollständig
- **die Richtung** über das Zeichen
- der Grund in einem Halbsatz

**Was nicht hineingehört:** Gefühle, Vorgeschichte in Sätzen, Bewertungen. Wo eine
Verbindung mehr braucht, ist sie entweder eine Konstellation (Abschnitt 6) oder gehört zu
einer Hauptfigur und damit ins private Netz.

**Einseitigkeit ist die wichtigste Information.** Wer liefert, wer bezieht; wer sucht, wer
lässt sich suchen. Genau das geht in einem Fließtext verloren.

---

## 6 · Konstellationen

**Der einzige Abschnitt mit Fließtext**, am Ende des Bandes.

**Zweck:** Verhältnisse, an denen mehr als zwei Personen hängen und die sich nicht in
Zeilen fassen lassen — eine Erbengemeinschaft, drei Betriebe an einer Straße, eine
Familie über mehrere Teilgebiete, ein Streit mit mehreren Beteiligten.

**Je Konstellation 300 bis 1.100 Zeichen:**
- Wer ist beteiligt?
- Woran hängt es?
- Wer weiß davon, wer nicht?
- Was hält es zusammen oder auseinander?

**Ausgeschrieben werden nur die, die es wirklich gibt.** Ein Ort mit zwanzig Personen hat
selten mehr als drei bis fünf.

---

## 7 · Verhältnis zum Personenband

| | Personenband | Örtliches Netz |
|---|---|---|
| **Frage** | Wer ist das, und was tut die Person? | Wer hat mit wem zu tun, und warum? |
| **Form** | Absatz je Person, zwei bis fünf Sätze | Zeile je Verbindung |
| **Führt** | die Personen | **die Verhältnisse** |

**Im Eintrag des Personenbands darf eine Verbindung stehen**, wenn sie die Person
erklärt — wem sie liefert, bei wem sie arbeitet, mit wem sie verwandt ist. Sie steht dort
als Teil des Aufhängers.

**Ein Verhältnis mit Richtung und Gewicht gehört hierher.** Der Personenband verweist je
Teilgebiet mit einer Zeile auf den passenden Abschnitt dieses Netzes.

---

## 8 · Was nicht ins örtliche Netz gehört

| Nicht hier | Sondern |
|---|---|
| Beschreibung der Personen | Personenband |
| Beziehungen der Hauptfiguren untereinander | privates Netz |
| Ämter, Mandate, geschäftliche Verflechtung auf Ebene der Politik | öffentliches Netz |
| Vereinsstrukturen und Mitgliederlisten | Themenband |
| Was in Geschichten passiert ist | Chronik |

---

## 8a · In der Weltdatenbank

**Was die Weltdatenbank aus dem örtlichen Netz liest** (Leitfaden Worldbuilding, Abschnitt 3a).
Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Verbindung** | Tabellenzeile `\| A ↔ B \| Grund \|` oder mit Stufe `\| A ↔ B \| tragend \| Grund \|`; als Liste `- **A ↔ B** — Grund`; einseitig mit `→`. Die Stufe kann auch aus der Überschrift kommen (Tragend, Vorhanden, Lose) | Verbindung zwischen zwei Personen mit Richtung, Stufe und Grund |
| **Personen** | mit vollem Namen wie in ihrer Personenzeile; unter der Überschrift `## n · Vorname Nachname` einer Person reicht in deren Abschnitt der Vorname | Zuordnung zur Person |
| **Ortsbezeichnungen** | Spitznamen für Orte, die die Datenbank kennen soll, stehen im Projektblatt Dialog der Welt | Namen für Orte |
| **Laufende Späße** | im Kapitel mit „Späße“ oder „Rituale“ im Titel je Spaß `- **Name des Spaßes** Text`, Beteiligte mit Namen im Text | wiederkehrende Gags mit Beteiligten; die Prüfung zählt, wann sie zuletzt vorkamen |

**Gelesen werden nur Personen, die die Datenbank kennt.** Wer im Netz steht, hat seine
Personenzeile in einem Band.

---

## 9 · Checkliste

- [ ] Steht die Notation oben, und ist sie die des Projekts?
- [ ] Folgt die Gliederung dem Personenband?
- [ ] Hat jede Zeile beide Namen, eine Richtung und einen Grund?
- [ ] Sind einseitige Verhältnisse als einseitig notiert?
- [ ] Gibt es einen Abschnitt für Verbindungen zwischen den Teilgebieten?
- [ ] Gibt es einen Abschnitt für Verbindungen nach außen?
- [ ] Stehen nur tatsächlich vorhandene Konstellationen im Fließtext?
- [ ] Ist jede Person des Netzes im Personenband vorhanden?
- [ ] Verweist der Personenband je Teilgebiet hierher?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Stehen Verbindungen und Späße in der Form aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Das örtliche Netz ist fertig, wenn es freigegeben ist, jede Person im Personenband
steht, jede Zeile Richtung und Grund hat, die Checkliste ganz erfüllt ist und die
Selbstprüfung der Weltdatenbank ohne Fehler läuft.
