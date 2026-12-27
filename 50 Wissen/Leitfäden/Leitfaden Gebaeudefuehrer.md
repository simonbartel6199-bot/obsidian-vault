# Leitfaden Gebäudeführer

**Zweck dieses Dokuments:** festlegen, wie das Verzeichnis aller Bauwerke einer Welt
aufgebaut ist, wie ein Eintrag aussieht und wie tief er je nach Stufe geht.

**Gegenstand:** das Grundlagenwerk zur gebauten Welt. Jedes Bauwerk, das architektonisch
etwas hergibt, bekommt hier seine bauliche Beschreibung — andere Dokumente verweisen
hierher, statt Architektur zu wiederholen. Die Einordnung steht im **Leitfaden
Dokumenttypen, Abschnitt 7**.

**Er regelt nicht:** die eigenen Bücher einzelner Bauwerke (Leitfäden Hausbuch,
Bauwerksbuch, Dienstgebäudebuch) und die Zeichnungen (Leitfaden Pläne).

**Der Gebäudeführer führt die baulichen Fakten.** Maße, Höhen, Material, Aufbau stehen
hier. Hat ein Bauwerk ein eigenes Buch, greift es diese Fakten auf und geht tiefer — es
setzt keine eigenen.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitt 7 (Einordnung); Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `ding "<Bauwerk oder Nummer>"`, `bauform "<Bauwerk>"`, `suche "<Name>"`; dazu Sammelliste, Plan und Vorbildband |
| **3 · Aufnehmen und einstufen** | Aufnahmekriterium prüfen (Abschnitt 1), Stufe A, B, C, E oder G wählen (Abschnitt 2), nächste freie Nummer des Orts vergeben (Abschnitt 4) |
| **4 · Schreiben** | Kopfzeile, kursive Zeile und Beschreibung nach Stufe (Abschnitt 5), Maße fett, reich nach Baustil und Epoche; Maße und Flächen auf Plausibilität rechnen; Stil, Bauweise und Epoche recherchieren, nie aus dem Gedächtnis; als Entwurf direkt in den Führer und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | dieselbe Nummer im Kommentar des Plans, Teilabschluss und Gesamtübersicht nachziehen, `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 8) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Aufnahme, Stufe, Beschreibung, Maße und Material; die nächste freie Nummer nach Abschnitt 4 |
| **Der Auftraggeber entscheidet** | die Freigabe; jeden Wechsel der Stufe, auch zu G; jede Änderung an Maßen, die ein Gebäudebuch oder einen Plan mitzieht |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für den Gebäudeführer heißt das:** Die gebaute Welt ist reich. Zierrat ist erhalten,
Fassaden sind gepflegt, Ensembles sind geschlossen, Baulücken sind die Ausnahme. Was
anderswo abgerissen wurde, steht hier noch.

**Sichtbeton kommt nicht vor.**

**Im Zweifel die reichere Variante.**

**Fachliche Richtigkeit bleibt:** Stilmerkmale, Bauweisen und Maße sind stimmig.

**Reibung ist erlaubt, wenn sie einen Grund hat:** ein Kriegsschaden, eine Baulücke, eine
misslungene Sanierung.

---

## 1 · Aufnahmekriterium

**Aufgenommen wird, was architektonisch etwas hergibt** — historische Substanz,
eigenständige Bauform, Bedeutung im Ortsbild.

**Reine Nutzbauten ohne Beschreibungswert bleiben draußen** und stehen nur im Gebiets-
oder Viertelband. Ein Zweckbau einer Organisation steht stattdessen knapp in seinem
Dienstgebäudebuch.

---

## 2 · Die Stufen

**Jedes Bauwerk bekommt genau eine Stufe**, und sie steht in der Kopfzeile des Eintrags.

| Stufe | Was beschrieben wird |
|---|---|
| **A** | volle Detailtiefe — der komplette Architekturblock |
| **B** | Grundriss und Architektur, knapper |
| **C** | Architektur stichpunktartig |
| **E** | **Ensemble** — nicht das Einzelhaus, sondern das wiederkehrende Muster aus Traufhöhe, Giebelform, Fensterordnung, Material, Rhythmus der Parzellen |
| **G** | **eigenes Gebäudebuch** — hier die vollständigen baulichen Fakten, dort die Vertiefung |

**Stufe G ist eine eigene Stufe**, keine Verweisstufe. Ein Bauwerk mit eigenem Buch wird
hier mit seinen baulichen Fakten vollständig beschrieben — Grundriss, Maße, Höhen,
Fassaden, Material, Aufbau — und das Buch greift sie auf.

### Führer und Buch bei Stufe G

| Gebäudeführer | Gebäudebuch |
|---|---|
| **die Fakten** — Material, Maße, Höhen, Aufbau, Gliederung | **die Vertiefung** — woher, warum, wie im Einzelnen, was es bedeutet, wie es genutzt wird |
| kompakt, mit Tabellen | ausführlich, mit Zusammenhängen |

**Beispiel für dieselbe Fassade:** Im Führer steht, dass sie aus Kalkstein ist, in drei
Zonen über fünf Achsen gegliedert, mit drei Portalen. Im Buch steht, woher der Kalkstein
kam, warum er nur bei Hochwasser transportiert werden konnte und warum deshalb nur diese
eine Seite aus Kalkstein besteht.

**Das Buch übernimmt die Maße aus dem Führer**, statt eigene zu setzen. Weicht es ab, ist
es ein Fehler.

**Wie tief ein Buch den Außenbau vertieft, hängt von seinem Typ ab.** Ein Bauwerksbuch
vertieft ihn ausführlich; ein Dienstgebäudebuch umschreibt ihn grob und legt den
Schwerpunkt auf das Innere.

---

## 3 · Gliederung

**Nach Geografie, nicht nach Bautyp.** Ein Teil je Ort, darin ein Kapitel je Teilgebiet.

**Was außerhalb der Ortslage liegt**, bekommt ein eigenes Kapitel am Ende des Teils.

**Jeder Teil endet mit einem Abschluss**, der die Zahl der Einträge je Stufe nennt.

**Am Ende des Bandes steht eine Gesamtübersicht** aller Einträge mit Nummer, Name, Stufe
und Teilgebiet.

---

## 4 · Nummerierung

**Ortskürzel und laufende Nummer, durchlaufend je Ort:** R-01, R-02, N-01.

**Die Nummer ist dauerhaft.** Sie wird im Gebiets- oder Viertelband, im Gebäudebuch und
in der Sammelliste zitiert. Fällt ein Eintrag weg, bleibt seine Nummer unbesetzt; wird
einer ergänzt, bekommt er die nächste freie Nummer, auch wenn er räumlich dazwischen
liegt.

---

## 5 · Der Eintrag

### Kopfzeile

> ### R-01 · Der Markt · **A**

**Nummer · Name · Stufe.** Bei Stufe G zusätzlich der Verweis auf das Buch und den
Grundriss, mit Dateinamen.

### Zeile darunter

**Kursiv, in einer Zeile:** Baujahr · Stil · Standort · Adresse.

### Die Beschreibung nach Stufe

| Stufe | Umfang | Inhalt |
|---|---|---|
| **A** | 4.500 bis 21.000 Zeichen | Grundriss und Maße, Höhen, Fassaden, Dach, Material, Belag, Besonderheiten — mit Tabellen |
| **B** | 3.000 bis 8.000 Zeichen | Grundriss und Architektur in Absätzen, Maße im Text |
| **C** | 1.300 bis 4.500 Zeichen | Stichpunkte zu Form, Material, Auffälligem |
| **E** | 1.800 bis 8.000 Zeichen | das wiederkehrende Muster, dazu die Ausnahmen davon |
| **G** | 12.000 bis 45.000 Zeichen | die vollständigen baulichen Fakten wie bei A, mit Tabellen |

Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften. **Die Spannen sind Richtwerte,
keine Vorgabe.** Ein Eintrag, der alles beschreibt, was man sieht und misst, ist vollständig,
auch wenn er darunter bleibt; er wird nicht gestreckt. Nach Baustil und Epoche reich
beschrieben, darf er darüber liegen.

**Maße werden fett gesetzt**, damit sie beim Überfliegen gefunden werden.

**Beschrieben wird, was man sieht und misst.** Nutzung, Geschichte, Bewohner und
Ausstattung stehen in den anderen Bänden.

---

## 6 · Die Sammelliste

**Der Vorlauf des Führers.** Was beim Schreiben an Bauwerken erwähnt wird, kommt sofort
dorthin, mit dem, was schon feststeht, und wird später übernommen.

**Sie ist ein speisendes Register** und darf Material enthalten, das nie ausgearbeitet
wird.

**Reale Vorbilder stehen in der Sammelliste oder im Vorbildband, nie im Führer selbst.**

---

## 7 · Was nicht in den Gebäudeführer gehört

| Nicht hier | Sondern |
|---|---|
| Nutzung, Öffnungszeiten, Betrieb | Gebäudebuch, Organisationsband |
| Innenräume im Detail | Gebäudebuch |
| Geschichte über die Baudaten hinaus | Gebäudebuch, Gebietsband |
| Bewohner und Eigentümer | Gebietsband, Personenband |
| reale Vorbilder | Sammelliste, Vorbildband |
| Zweckbauten ohne Beschreibungswert | Gebietsband, Dienstgebäudebuch |

---

## 7a · In der Weltdatenbank

**Was die Weltdatenbank aus dem Gebäudeführer liest** (Leitfaden Worldbuilding,
Abschnitt 3a; Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Eintrag** | Überschrift `### NR · Name · …` mit der Nummer des Bauwerksverzeichnisses; die Nummer behält das Bauwerk für immer | Bauwerk mit fester Kennung |
| **Kopfzeile** | direkt unter der Überschrift kursiv `*Baujahre … · Baustil · Lage*` | Baujahre, Baustil, Lage |
| **Gestalt** | Baustoffe, Dach und Geschosse im Text; fett ausgezeichnete Punkte mit ihrem ersten Satz | Bauform des Bauwerks, Stichworte der Notiz |
| **Räume** | Raumtabelle `\| Raum \| Lage \| Maße \| … \|` | Räume mit Lage im Haus und Maßen |
| **Häuser einer Zeile** | Absatz je Haus, beginnend mit der Adresse fett: `**Hauptplatz 6.** Ein Haus der …` | Baustil an der Adresse |
| **Öffnungszeiten** | ein Satz mit Wochentagen und Spanne im Eintrag | Öffnungszeiten des Bauwerks |
| **Plan** | dieselbe Nummer im Kommentar des Plans (Leitfaden Pläne, 11a) | Lage des Bauwerks |

**Die Sammelliste und die Stufe** liest die Datenbank nicht; maßgeblich für sie bleibt der
Gebäudeführer selbst.

---

## 8 · Checkliste

- [ ] Erfüllt jedes Bauwerk das Aufnahmekriterium?
- [ ] Ist der Band nach Geografie gegliedert?
- [ ] Hat jeder Eintrag Nummer, Name und Stufe in der Kopfzeile?
- [ ] Ist jede Nummer dauerhaft und nur einmal vergeben?
- [ ] Steht die kursive Zeile mit Baujahr, Stil, Standort und Adresse?
- [ ] Passt der Umfang zur Stufe?
- [ ] Hat jedes Bauwerk mit eigenem Buch Stufe G, mit Verweis?
- [ ] Übernehmen die Gebäudebücher die Maße aus dem Führer, ohne abzuweichen?
- [ ] Sind Maße fett gesetzt?
- [ ] Hat jeder Teil einen Abschluss, der Band eine Gesamtübersicht?
- [ ] Stehen reale Vorbilder nur in Sammelliste oder Vorbildband?
- [ ] Kommt kein Sichtbeton vor?
- [ ] Ist überall die reichere plausible Variante gewählt worden?
- [ ] Hat jeder Eintrag die Überschrift mit Nummer und die Kopfzeile aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Steht dieselbe Nummer im Kommentar des Plans?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Ein Eintrag ist fertig, wenn er freigegeben ist, Nummer, Stufe und Umfang stimmen, die
Nummer im Plan steht, Teilabschluss und Gesamtübersicht nachgezogen sind und die
Selbstprüfung der Weltdatenbank ohne Fehler läuft.
