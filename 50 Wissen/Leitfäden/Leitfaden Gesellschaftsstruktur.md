# Leitfaden Gesellschaftsstruktur

**Zweck dieses Dokuments:** festlegen, wie die Zahlenseite einer Bevölkerung aufgebaut
ist, welche Angaben zwingend hineingehören und wie sie mit den übrigen Bänden
zusammenhängt.

**Gegenstand:** der Band über die Bevölkerung eines Ortes oder einer Ebene — Zahlen,
Verteilung, Erwerb, Herkunft, Wohnen, Generationen. Die Einordnung steht im **Leitfaden
Dokumenttypen, Abschnitt 9.8**.

**Er regelt nicht:** die einzelnen Menschen (Personenband, Kurzprofile, Vollprofile), die
Wirtschaft als Branche (Themenband Wirtschaft) und die Beschreibung der Viertel
(Viertelband).

**Dieser Band führt die Sozialstruktur.** Zahlen, Altersaufbau, Haushalte,
Eigentumsquoten und Mieten stehen hier — und nur hier. Die Gebiets- und Viertelbände
verweisen darauf.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitt 9.8 (Einordnung); Regelbuch, Abschnitte 2, 3 und 5 (vor dem Schreiben, Ablauf, Zahlen und Maße) |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `zahl "<Wort>"` für jeden Wert, `ding "<Teilgebiet>"`, `ding "<Arbeitgeber>"`; dazu die Quellen aus Abschnitt 1 |
| **3 · Warten, bis die Quellen stehen** | der Band entsteht spät: Einwohnerzahl, Gliederung und Personalstärken der großen Arbeitgeber müssen feststehen (Abschnitt 1) |
| **4 · Schreiben** | die sechs Kapitel in fester Folge (Abschnitt 3); jede Summe gerechnet, jede Tabelle mit Bestandteilen; jedes Kapitel als Entwurf direkt in den Band und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | jede Zahl, die auch anderswo steht, mit Zeile im Zahlenregister; „Zieht mit“-Liste; `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 11) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | jede Zahl, die noch in keinem Register steht; Gruppen mit eigener Geschichte; Sondertabellen |
| **Der Auftraggeber entscheidet** | die Freigabe jedes Kapitels; jede Zahl, die eine Zahl in einem anderen Band ändert; jeden Widerspruch zwischen Bänden |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für eine Bevölkerung heißt das:** Es gibt junge Leute, die bleiben, und solche, die
zurückkommen. Wohnraum ist knapp, aber nicht aussichtslos. Zugezogene werden Teil des
Ortes. Frauen arbeiten selbstverständlich in allen Bereichen und Rängen. Alte Menschen
wohnen mitten im Ort und nicht am Rand.

**Im Zweifel die schönere Variante.**

**Fachliche Richtigkeit bleibt:** Zahlen müssen zueinander passen und plausibel sein.

---

## 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Gebietsband** | Einwohnerzahl, Gliederung, Infrastruktur |
| **Zahlenregister** | alle bereits festgelegten Werte |
| **Organisationsbände** | Personalstärken der großen Arbeitgeber |
| **Themenband Wirtschaft** | Betriebe, Branchen, Beschäftigte |
| **Viertelbände** | Bebauung und Prägung, aus denen die Sozialstruktur folgt |

**Was vorher feststehen muss:** Gesamteinwohnerzahl, Gliederung in Teilgebiete und die
Personalstärken der großen Arbeitgeber.

**Dieser Band entsteht spät.** Er fasst zusammen, was anderswo festgelegt ist — wer ihn
zuerst schreibt, erfindet Zahlen, die später nicht passen.

---

## 2 · Umfang

Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften.

| Ort | Richtwert |
|---|---|
| **kleiner Ort** | Kapitel im Gebietsband, kein eigener Band |
| **Hauptort mit Vierteln** | 15.000 bis 25.000 Zeichen |
| **Stadt als oberste Ebene** | 20.000 bis 40.000 Zeichen |

**Die Spannen sind Richtwerte, keine Vorgabe.** Ein Kapitel, das seine Pflichtfragen beantwortet,
ist vollständig, auch wenn es unter der Untergrenze bleibt. Es wird nicht gestreckt, um sie
zu erreichen.

---

## 3 · Die sechs Kapitel

| # | Kapitel | Inhalt |
|---|---|---|
| 1 | **Zahlen** | Einwohner nach Teilgebieten, Altersaufbau, Haushalte, Pendeln |
| 2 | **Wer wo wohnt** | je Teilgebiet die Sozialstruktur |
| 3 | **Wovon man lebt** | größte Arbeitgeber, Verteilung nach Bereichen, Folgen |
| 4 | **Herkunft und Zugehörigkeit** | Zuzug, Sprachen, Konfessionen, Gruppen mit eigener Geschichte |
| 5 | **Wohnen und Mieten** | Eigentum, Preise, Wohnraumlage |
| 6 | **Generationen** | wer bleibt, wer geht, wer zurückkommt |

**Die Reihenfolge ist bindend.** Sie geht von der Zahl über den Raum und die Arbeit zur
Zeit.

---

## 4 · Kapitel 1 · Zahlen

**Umfang:** 3.500 bis 6.000 Zeichen. **Das Kapitel mit der höchsten Kaskadendichte im ganzen
Kanon.**

**Pflichttabellen:**

| Tabelle | Enthält |
|---|---|
| **Einwohner nach Teilgebieten** | je Teilgebiet Zahl und Anteil, dazu die **Summenzeile** |
| **Altersaufbau** | Gruppen mit Zahl und Anteil |
| **Haushalte** | Zahl, durchschnittliche Größe, Anteile nach Art |
| **Pendeln** | wie viele hinaus, wie viele herein, wohin |

**Jede Summe wird gerechnet, nie fortgeschrieben**, und **jede Tabelle nennt, woraus sie
besteht.**

**Sondertabellen nach Bedarf:** Saisonbevölkerung, Gäste, Studierende, Beschäftigte ohne
Wohnsitz — überall dort, wo die Tagesbevölkerung erheblich von der Einwohnerzahl
abweicht.

**„Zieht mit"-Liste ist hier Pflicht.** Jede Zahl dieses Kapitels steht auch anderswo:
im Gebietsband, im Zahlenregister, in Arbeitgeberlisten, in Organisationsbänden.

---

## 5 · Kapitel 2 · Wer wo wohnt

**Umfang:** je Teilgebiet 300 bis 600 Zeichen, dazu der Vergleich.

**Pflichtfragen je Teilgebiet:**
- Wer wohnt hier — Alter, Haushaltsform, Erwerbslage?
- Wie unterscheidet es sich vom Nachbarteilgebiet?
- Was folgt aus der Bebauung? Große Altbauwohnungen ziehen andere Leute an als
  Reihenhäuser.
- Verändert sich das gerade?

**Dieser Band führt, das Viertelband verweist.** Im Viertelband steht, was die
Sozialstruktur für das Viertel bedeutet; hier steht sie im Vergleich zu allen anderen.

**Der Vergleich ist der Zweck des Kapitels.** Einzeln betrachtet sagt eine Sozialstruktur
wenig; nebeneinander zeigt sie, wie eine Stadt funktioniert.

---

## 6 · Kapitel 3 · Wovon man lebt

**Umfang:** 3.000 bis 5.500 Zeichen.

**Drei Teile:**

| Teil | Inhalt |
|---|---|
| **Die größten Arbeitgeber** | Tabelle mit Beschäftigtenzahl und **Summenzeile** |
| **Verteilung nach Bereichen** | Anteile über die Erwerbszweige |
| **„Was daraus folgt"** | Pflichtabsatz |

**Die Arbeitgebertabelle ist die häufigste Fehlerquelle des ganzen Kanons.** Ändert sich
eine Personalstärke in einem Organisationsband, ändert sich hier die Zeile **und** die
Summe. Beides gehört in die „Zieht mit"-Liste beider Bände.

**Was daraus folgt:** Abhängigkeit von einem Arbeitgeber, Pendlerlage, Krisenanfälligkeit,
wer den Ort trägt, wenn ein Bereich wegbricht.

**Betriebe unterhalb der Größenschwelle werden nicht einzeln genannt**, sondern als
Gruppe mit Zahl — „alles andere ist kleinteilig" ist eine gültige und oft wichtige
Aussage.

---

## 7 · Kapitel 4 · Herkunft und Zugehörigkeit

**Umfang:** 3.500 bis 6.000 Zeichen.

**Pflichtfragen:**
- Woher stammen die Menschen — alteingesessen, zugezogen, aus welcher Richtung?
- Welche Sprachen werden gesprochen, und wo?
- Welche Konfessionen oder Weltanschauungen gibt es, mit welchem Gewicht?
- Wer ist wann gekommen, und warum?

**Gruppen mit eigener Geschichte bekommen einen eigenen Abschnitt** — eine
Sprachminderheit, die Nachkommen einer Zuwanderung, eine Konfessionsgemeinschaft, eine
Gruppe von Geflüchteten einer bestimmten Zeit.

**Je Gruppe:** wann und warum gekommen · wo sie heute lebt · was von ihrer Herkunft
geblieben ist · wie sie sich zum Rest verhält · ob sie als eigene Gruppe wahrgenommen
wird oder längst nicht mehr.

**Der eigene Abschnitt hält die Gruppe zusammen**, statt sie über vier Kapitel zu
verstreuen.

**Nach dem Grundsatz:** Zugezogene werden Teil des Ortes. Reibung darf es geben, aber
Ausgrenzung ist die Ausnahme und braucht einen Anlass.

---

## 8 · Kapitel 5 · Wohnen und Mieten

**Umfang:** 2.000 bis 4.000 Zeichen.

**Pflichtfragen:**
- Wie verteilt sich Eigentum und Miete?
- Was kostet Wohnraum, im Vergleich zwischen den Teilgebieten?
- Wie ist die Lage — knapp, entspannt, saisonal verzerrt?
- Wer baut, wer vermietet, wer verwaltet?
- Wohin gehen die, die hier nichts finden?

**Preise als Spannen, nicht als Punktwerte.** Sie veralten sonst bei jeder Änderung.

---

## 9 · Kapitel 6 · Generationen

**Umfang:** 2.000 bis 4.000 Zeichen.

**Pflichtfragen:**
- Wer bleibt nach der Schule, wer geht?
- Wohin gehen die, die gehen — und kommen welche zurück?
- Was hält junge Familien, was vertreibt sie?
- Wie leben die Alten — im Ort, bei der Familie, in Einrichtungen?
- Was verändert sich über zwanzig Jahre?

**Das Kapitel schaut als einziges in die Zeit.** Es beantwortet, wohin sich die
Bevölkerung bewegt, und liefert damit den Hintergrund für alles, was in Geschichten als
Sorge oder Hoffnung auftaucht.

**Nach dem Grundsatz:** Es gibt Rückkehrer, und junge Leute haben eine Perspektive.

---

## 10 · Was nicht in die Gesellschaftsstruktur gehört

| Nicht hier | Sondern |
|---|---|
| einzelne benannte Personen | Personenband, Profile |
| Beschreibung der Teilgebiete | Gebietsband, Viertelband |
| Branchen, Betriebe im Einzelnen | Themenband Wirtschaft |
| Struktur der Arbeitgeber | Organisationsband |
| politische Verhältnisse | öffentliches Netz |
| Ereignisse aus Geschichten | Chronik |

---

## 10b · Große Städte

**Große Stadt:** ab rund 100.000 Einwohnern, unabhängig von der Zahl der Viertel.

**Jeder Stadtteil bekommt seine eigene Gesellschaftsstruktur** — ein Band für die ganze
Stadt wäre zu groß und unübersichtlich. Ein allgemeines Dokument für die ganze Stadt
entsteht, wenn es Sinn macht. Die benannten Betriebe eines Stadtteils hängen an Personen
seiner Gesellschaftsstruktur (Leitfaden Viertelband, 19b).

---

## 10a · In der Weltdatenbank

**Die Zahlen der Gesellschaftsstruktur kommen über das Zahlenregister in die Datenbank.**
Jede Zahl aus den sechs Kapiteln, die auch anderswo steht, hat eine Zeile im
Zahlenregister mit der Fundstelle `Gesellschaftsstruktur <Kapitel>`. Die Datenbank meldet,
wenn zum selben Gegenstand verschiedene Zahlen stehen.

**Teilgebiete, Gruppen und Arbeitgeber heißen wie ihre Dinge in der Datenbank**, also mit
dem Namen aus Gebiets-, Orts- und Organisationsbänden, damit jede Nennung als Fundstelle
zugeordnet wird.

---

## 11 · Checkliste

- [ ] Sind alle sechs Kapitel vorhanden, in fester Reihenfolge?
- [ ] Nennt jede Tabelle ihre Bestandteile und hat eine gerechnete Summenzeile?
- [ ] Stimmen die Einwohnerzahlen mit Gebietsband und Zahlenregister überein?
- [ ] Stimmen die Arbeitgeberzahlen mit den Organisationsbänden überein?
- [ ] Steht die „Zieht mit"-Liste im Band?
- [ ] Vergleicht Kapitel 2 die Teilgebiete, statt sie einzeln zu beschreiben?
- [ ] Hat Kapitel 3 seinen Absatz „Was daraus folgt"?
- [ ] Hat jede Gruppe mit eigener Geschichte einen eigenen Abschnitt?
- [ ] Sind Preise als Spannen angegeben?
- [ ] Blickt Kapitel 6 tatsächlich in die Zeit?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Hat jede Zahl, die auch anderswo steht, ihre Zeile im Zahlenregister?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Die Gesellschaftsstruktur ist fertig, wenn jedes Kapitel freigegeben ist, jede Summe
gerechnet ist, jede geteilte Zahl im Zahlenregister steht und mit den anderen Bänden
übereinstimmt, die Checkliste ganz erfüllt ist und die Selbstprüfung der Weltdatenbank
ohne Fehler läuft.
