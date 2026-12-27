# Leitfaden Organisationsband

**Zweck dieses Dokuments:** festlegen, wie tief jedes Kapitel eines Organisationsbands
geht, was darin zwingend beantwortet sein muss und wie ein fertiger Absatz aussieht.

**Gegenstand:** der Band über eine Organisation — Behörde, Betrieb, Verband, Einrichtung
mit eigenem Personal. Wann eine Organisation einen eigenen Band bekommt, steht im
**Leitfaden Dokumenttypen, Abschnitt 8.3**; die gemeinsamen Bausteine dort in Abschnitt 1.

**Er regelt nicht:** die Gebäude der Organisation (Leitfaden Dienstgebäudebuch), ihre
Fahrzeugtechnik (Fuhrparkdokument), ihre Personenprofile ab der Auslagerungsschwelle
(Leitfaden Personen, Teil P) und das fachliche Handwerk.

**Zur Abgrenzung vom Fachleitfaden:** Der **Fachleitfaden** gilt einmal für die ganze
Welt und beschreibt, **wie im Einsatz oder Betrieb gearbeitet wird** — Befehlsketten,
Verfahren, Regeln. Der **Organisationsband** beschreibt, **wer dafür antritt** — Struktur,
Personal, Ausstattung, Aufstellung. Der Fachleitfaden ist das Handwerk, der
Organisationsband die Aufstellung.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitte 1 und 8.3 (gemeinsame Bausteine, wann eine Organisation einen Band bekommt); die Projektfassung des Fachleitfadens; Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `ding "<Organisation>"`, `wer "<Name>"`, Fahrzeuge mit `fahrzeuge "<Organisation>"`, Zahlen mit `zahl "<Wort>"`, Formen mit `formen "Organisationsband"`; dazu die Quellen aus Abschnitt 1 |
| **3 · Grundlagen klären** | Träger, Zuständigkeitsgebiet, Standorte, Dienstform und das Rechenmodell der Personalstärke müssen feststehen (Abschnitt 1) |
| **4 · Schreiben** | die dreizehn Kapitel in ihrer Folge (Abschnitt 3), Nachträge als Buchstabenkapitel; jedes Kapitel als Entwurf direkt in den Band und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Mitziehen** | Stellplätze mit Dienstgebäudebuch und Plan, Fahrzeuge und Beladung mit dem Fuhrparkdokument, Personalstärken mit Gesellschaftsstruktur und Zahlenregister |
| **6 · Abschließen** | Eintrag im Erzeuger der Organisationen, Register nachziehen (Regelbuch 3.5), `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 18) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | alles Neue: Kapitelinhalte, Personal, Fahrzeuge, Zahlen, die noch in keinem Register stehen; das Rechenmodell der Personalstärke; das Auslagern der Profile in einen Personenband |
| **Der Auftraggeber entscheidet** | die Freigabe jedes Kapitels; Träger, Dienstform und Zuschnitt; jeden Widerspruch zu Plan, Fuhrparkdokument oder Kanon; jede schönere Variante, die bestehenden Kanon ändert |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Organisationen heißt das:** Die Stellen sind besetzt, das Gerät ist gepflegt, die
Ausbildung findet statt, die Werkstatt ist in Betrieb, die Leitung kann ihren Job, die
Frauen sind in Führung, Technik und Einsatz selbstverständlich, der Nachwuchs kommt
nach, und das alte Fahrzeug steht restauriert in der Halle statt verschrottet zu sein.

**Im Zweifel die schönere Variante.**

**Fachliche Richtigkeit bleibt:** Normen, Technik, Abläufe und Fachsprache werden
korrekt abgebildet.

---

## 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Gebietsband** des Standorts | Lage, Zuständigkeitsgebiet, Umfeld |
| **Fachleitfaden** | Verfahren und Begriffe, die hier vorausgesetzt werden |
| **Gebäudebücher** der Standorte und ihre Pläne | Hallen, Stellplätze, Wege |
| **Fuhrparkdokument** | technische Daten der Fahrzeuge |
| **Bände benachbarter Organisationen** | Überschneidungen, gegenseitige Hilfe |
| **Namensregister · Zahlenregister · Vorbildband** | vor jeder Person, jeder Zahl, jedem Vorbild |

**Was vorher feststehen muss:** Träger, Zuständigkeitsgebiet, Standorte, Dienstform und
das Rechenmodell der Personalstärke.

---

## 2 · Umfang des ganzen Bandes

Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften.

| Organisation | Richtwert |
|---|---|
| **kleine Einheit, ein Standort, wenige Fahrzeuge** | 25.000 bis 40.000 Zeichen |
| **mittlere Organisation mit Abteilungen** | 40.000 bis 55.000 Zeichen |
| **große Organisation, mehrere Standorte, Profile ausgelagert** | 55.000 bis 100.000 Zeichen |

**Die Spannen sind Richtwerte, keine Vorgabe.** Ein Kapitel, das seine Pflichtfragen beantwortet,
ist vollständig, auch wenn es unter der Untergrenze bleibt. Es wird nicht gestreckt, um sie
zu erreichen.

**Was den Umfang treibt:** die Zahl der Standorte, die Zahl der Einheiten und die Frage,
ob die Personenprofile noch im Band stehen.

---

## 3 · Die Kapitelfolge

**Erst die Struktur, dann die Dinge, dann die Menschen, dann die Regeln, zuletzt das
Verhältnis nach außen.**

| # | Kapitel | |
|---|---|---|
| 1 | Überblick, Träger und Finanzierung | Pflicht |
| 2 | Geschichte | Pflicht |
| 3 | Struktur | Pflicht |
| 4 | Standorte | Pflicht |
| 5 | Ausstattung | Pflicht |
| 6 | Personal | Pflicht |
| 7 | Qualifikationen und Ausbildungswege | Pflicht |
| 8 | Nachwuchs | Pflicht |
| 9 | Abläufe | Pflicht |
| 10 | Belastung und Nachsorge | Pflicht |
| 11 | Kultur und Traditionen | Pflicht |
| 12 | Kennzeichnung und Erscheinungsbild | Pflicht |
| 13 | Verhältnis zu anderen Organisationen | Pflicht |
| 14 | Übungskalender | Zusatz, wenn die Organisation regelmäßig übt |

**Kapitel 14 ist ein Zusatz.** Es gehört in den Band, wenn die Organisation feste Übungs- oder
Ausbildungsdienste hat (Feuerwehr, Rettungsdienst, Bergwacht, Technisches Hilfswerk). Weil es
am Ende steht, verschiebt es keine Verweise.

**Nachträge werden als Buchstabenkapitel eingeschoben** — 5a hinter 5 —, damit bestehende
Verweise gültig bleiben.

---

## 4 · Kapitel 1 · Überblick, Träger und Finanzierung

**Umfang:** 2.000 bis 4.500 Zeichen.

### Der Zuschnitt-Kasten — Pflicht, ganz oben

**Er steht vor allem anderen** und nennt vier Dinge: was dieser Band enthält, was
ausdrücklich woanders steht, wohin die Verweise gehen, und welche Besonderheit diese
Organisation gegenüber dem Normalfall hat.

**Musterabsatz:**

> **Zuschnitt.** Die Stadt hat keine Berufsfeuerwehr, sondern eine Freiwillige Wehr mit
> hauptamtlichem Tagdienst; der Band ist entsprechend schlanker. Die **Leitungsebene der
> Ebene** steht im Kreisband, die **Fahrzeugtechnik** im Fuhrparkdokument, die
> **Wachgebäude** in ihren eigenen Büchern, die **Befehls- und Handlungsketten** im
> Fachleitfaden.

### Der Steckbrief

| Feld | |
|---|---|
| **Träger** — wer betreibt, wer beauftragt, wer zahlt | Pflicht |
| **Finanzierung** — Haushalt der Ebene, Beiträge, Spenden, Erlöse | Pflicht |
| **Zuständigkeitsgebiet** | Pflicht |
| **Standorte**, mit Verweis auf ihre Gebäudebücher | Pflicht |
| **Personalstärke**, nach Art aufgeschlüsselt | Pflicht |
| **Fahrzeugzahl** | Pflicht |
| **Gründung** | Pflicht |
| **Leitung** als Personenzeile | Pflicht |
| Rufname und Kennungssystem | optional |

**Die Finanzierung gehört in den Überblick, nicht in ein eigenes Kapitel.** Sie ergibt
sich meist aus dem Träger: bei einer Behörde das nächsthöhere Amt, bei einem Hilfsverband
Beiträge und Spenden, bei einem Betrieb die Erlöse. **Wer über Neuanschaffungen
entscheidet, gehört dazu** — das ist oft die Quelle der Reibung aus Kapitel 13.

**Einsatz- und Fallzahlen stehen im Zahlenregister**, das sie auch führt. Im Band
erscheinen sie nur, wenn sie etwas erklären.

---

## 5 · Kapitel 2 · Geschichte

**Umfang:** 1.500 bis 8.700 Zeichen.

**Zweck:** Fast alles, was eine Organisation eigenartig macht, hat einen historischen
Grund. Das Kapitel liefert ihn.

**Pflichtfragen:**
- Wann und warum gegründet, von wem?
- Welche Umzüge, Zusammenlegungen, Auflösungen und Neugründungen gab es?
- Welche Einsätze oder Ereignisse haben die Organisation verändert?
- Was ist von früher geblieben — ein Gebäude, ein Fahrzeug, ein Brauch, eine Zuständigkeit?

**Form:** datierte Abschnitte, nach jedem Bruch ein Absatz **„Was das bedeutet"**.

**Das alte Gerät bleibt erhalten.** Nach dem Grundsatz steht das erste Fahrzeug
restauriert in der Halle und wird zu Umzügen gefahren, statt verschrottet zu sein.

---

## 6 · Kapitel 3 · Struktur

**Umfang:** 3.200 bis 10.000 Zeichen.

**Vier Teile:**

| Teil | Inhalt |
|---|---|
| **Gliederung** | Abteilungen, Züge, Einheiten, wer wem untersteht |
| **Dienstformen** | Wechseldienst, Tagdienst, Bereitschaft, Ehrenamt — und wie sie ineinandergreifen |
| **Führungsdienste** | wer wann führt, in welcher Rolle, **mit Vertretung für jede Führungsrolle** |
| **Stärken** | wie viele Personen je Einheit und Dienstform |

**Die Vertretung ist für jede Führungsrolle verbindlich.** Eine Organisation, deren
einzige Führungskraft ausfallen kann, hat keine Führung — und genau das fällt erst auf,
wenn eine Szene es braucht.

### Pflichtabschnitt „Woraus sich die Stärke ergibt"

**Die Personalstärke folgt aus einem Modell, nicht aus dem Gefühl.** Das Modell steht im
Band, mit seinen Annahmen:

1. **Mindestbesetzung je Einheit** — wie viele Personen braucht jedes Fahrzeug, jede
   Schicht, jede Stelle tatsächlich, nicht wie viele Plätze es gibt
2. **Summe je Diensttag**
3. **Ausfallreserve** für Urlaub, Krankheit und Ausbildung
4. **Ergebnis je Abteilung oder Schicht**

**Musterabsatz:**

> **Woraus sich die Stärke ergibt.** Der Zug bindet bei Mindestbesetzung zwölf Kräfte:
> Führungsfahrzeug 1/1, Löschfahrzeug 1/5, Tanklöschfahrzeug 1/1, Drehleiter 1/1. Dazu
> zwei im Bootsdienst und zwei Springer für die Sonderfahrzeuge — **16 je Diensttag**.
> Mit zwei Ausfällen für Urlaub, Krankheit und Lehrgänge ergeben sich **18 je
> Abteilung**. Anwärter zählen mit, fahren im ersten Jahr aber nur unter Aufsicht.

**Ein Modell ohne Ausfallreserve ist kein Modell.**

---

## 7 · Kapitel 4 · Standorte

**Umfang:** 1.700 bis 3.500 Zeichen für das ganze Kapitel.

**Je Standort:** Lage, Art des Gebäudes, Baujahr, was hier stationiert ist, wer hier
Dienst tut — dann **der Verweis auf das Gebäudebuch und seine Pläne, mit Dateinamen**.

**Die Stellplatzbelegung steht hier und im Gebäudebuch.** Das ist eine bewusste
Doppelung: Hier ist wichtig, **welches Fahrzeug wo steht**; im Gebäudebuch ist wichtig,
**wie man dorthin kommt** — durch welches Tor, an welcher Halle vorbei.

**Bei Widerspruch entscheidet der Plan.** Beide Bücher stehen gegenseitig in der
„Zieht mit"-Liste, damit eine Umstellung nie nur in einem landet.

**Was hier nicht steht:** Hallenmaße, Raumaufteilung, Sozialräume, Zufahrtsbreiten.

---

## 8 · Kapitel 5 · Ausstattung

**Umfang:** 1.800 bis 12.300 Zeichen, je nach Fuhrparkgröße.

**Je Fahrzeug oder Gerät eine Zeile:** Kennung · Typ · Baujahr · Aufbau · Besatzung ·
Schwerpunkt · **typische Beladung in Stichworten**.

**Die Dreiteilung der Fahrzeugangaben:**

| Angabe | Wo |
|---|---|
| Kennung, Typ, Baujahr, Besatzung, Schwerpunkt | **hier** |
| **typische Beladung** | **hier geführt**, im Fuhrparkdokument übernommen |
| Maße, Technik, Aufbaudetails, Leistungsdaten | **allein im Fuhrparkdokument** |

**Pflichtabschnitt „Warum diese Ausstattung".** Sie folgt aus Gebiet und Risiko — Wasser,
Höhe, Industrie, Entfernungen, Sonderobjekte. Ohne diesen Absatz ist die Liste eine
Behauptung.

**Ab drei Standorten** wandert die Verteilung in ein eigenes Verteilungsdokument, ein Register
(Regelbuch 4.2); hier
bleiben Summen und Verweis.

---

## 9 · Kapitel 6 · Personal

**Umfang:** 3.400 bis 11.600 Zeichen mit der Aufstellung, je Profil im Band rund 600 bis 1.200 Zeichen.

**Aufstellung und Profile werden getrennt.** Die Aufstellung ist eine Tabelle, die
Profile stehen darunter — oder ab der Schwelle im eigenen Personenband.

### Die Aufstellung

**Je Person eine Zeile:** Name · Alter · Rolle · Zusatzqualifikation · Einheit oder
Abteilung · **Einschränkung der Verfügbarkeit**.

**Die Verfügbarkeit wird negativ geführt.** Vermerkt wird nur, **wer tagsüber nicht
verfügbar ist**, mit kurzem Grund — arbeitet auswärts, Wechselschicht, pendelt weit.
Verfügbarkeit ist der Normalfall und braucht keinen Eintrag.

### Die Profile

**Je Person ein Absatz:** Aussehen, Wesen, Werdegang, Umfeld, Eigenheit — nach dem
Baustein aus dem Leitfaden Dokumenttypen.

**Ausgelagert in einen Personenband, sobald eines zutrifft:**
- mehr als **40 benannte Personen**
- das Personalkapitel nimmt **mehr als die Hälfte des Bandes** ein

**Im Band bleiben dann** Personalstruktur, Aufstellungstabelle und Führungsdienste.

---

## 10 · Kapitel 7 · Qualifikationen und Ausbildungswege

**Umfang:** 2.000 bis 5.400 Zeichen.

**Der Grundqualifikationssatz nennt immer seine Ausnahme.** „Jede Kraft hat X" ist falsch,
sobald jemand im Lehrgang ist. Richtig: „Jede Kraft hat nach abgeschlossener Ausbildung X
— ausgenommen Anwärter und Kräfte, die einen dieser Lehrgänge gerade machen."

**Je Person eine Zeile:** Zusatzqualifikation, Zuordnung, Besonderheit.

**Die Ausbildungswege stehen hier**, nicht im Fachleitfaden: wie man hineinkommt, welche
Lehrgänge in welcher Reihenfolge, wie lange das dauert, wer sie ausbildet.

---

## 11 · Kapitel 8 · Nachwuchs

**Umfang:** 1.200 bis 2.500 Zeichen.

**Pflichtfragen:**
- Gibt es eine Jugend- oder Nachwuchsabteilung, ab welchem Alter, mit wie vielen?
- Wer betreut sie, und wann trifft sie sich?
- Wie kommt man als Erwachsener hinein — Quereinstieg, Bewerbung, Ansprache?
- Wie viele bleiben, und was passiert beim Übergang in den aktiven Dienst?

**Das Kapitel ist der Weg, auf dem Figuren dazukommen** — und damit eines der
brauchbarsten für Geschichten.

**Nach dem Grundsatz kommt der Nachwuchs nach.** Eine Organisation mit leerer
Jugendabteilung ist die graue Variante; sie braucht einen Anlass, nicht die Gewohnheit.

---

## 12 · Kapitel 9 · Abläufe

**Umfang:** 2.500 bis 7.000 Zeichen.

**Form:** Tabelle **nach Anlass**, nicht nach Einheit — man sucht beim Schreiben den
Anlass, nicht das Fahrzeug.

**Pflichtfragen:**
- Wer rückt bei welchem Anlass aus, mit welchen Einheiten, in welcher Reihenfolge?
- Wer ergänzt von auswärts, und nach wie vielen Minuten?
- Wer entscheidet über Nachforderung?
- Welche Sonderfälle gibt es — Wasser, Höhe, Gefahrgut, Großschadenslage, Sonderobjekte?

**Optional:** was bei Personalmangel geschieht. **Nur dort, wo es eine echte Besonderheit
gibt** — eine Einheit mit knapper Decke, ein Betrieb, der an einer Person hängt. Wo die
Rollenverteilung nach Besatzungsstärke ohnehin geregelt ist, wäre der Abschnitt eine
Wiederholung der Regel.

**Das Handwerk selbst steht im Fachleitfaden.** Hier steht nur, wer antritt.

---

## 13 · Kapitel 10 · Belastung und Nachsorge

**Umfang:** 1.200 bis 3.100 Zeichen.

**Pflichtfragen:**
- Wie geht die Organisation mit schweren Einsätzen oder Vorfällen um?
- Wer kümmert sich — eigene Kräfte, externe Stellen, informell?
- Was ist üblich, und was wird nicht ausgesprochen?
- Wer trägt es mit, wenn jemand nicht mehr kann?

**Das Kapitel bleibt sachlich.** Es beschreibt Strukturen und Gewohnheiten, nicht
Einzelschicksale — die gehören zu den Personen.

**Nach dem Grundsatz funktioniert die Nachsorge.** Sie ist vorhanden, sie wird genutzt,
und niemand wird dafür schief angesehen.

---

## 14 · Kapitel 11 · Kultur und Traditionen

**Umfang:** 1.300 bis 6.400 Zeichen.

**Zweck:** die Ebene, auf der Szenen in einer Organisation tatsächlich spielen.

**Pflichtfragen:**
- Welche wiederkehrenden Termine gibt es — Übungsabend, Feste, Jahresversammlung?
- Welche Rituale und Ehrungen?
- Wie redet man miteinander, wer duzt wen, welche Spitznamen gibt es?
- Was passiert, wenn jemand anfängt, und was, wenn jemand aufhört?
- Gibt es eine Ehrenabteilung, und welche Rolle spielt sie?

**Der Küchen- und Kaffeeteil gehört dazu.** Wer kocht, wer spült, wo gesessen wird, was
seit zwanzig Jahren am selben Tag gegessen wird — daraus bestehen die meisten Szenen in
einer Wache.

---

## 15 · Kapitel 12 · Kennzeichnung und Erscheinungsbild

**Umfang:** 1.400 bis 9.300 Zeichen.

**Vier Teile:**

| Teil | Inhalt |
|---|---|
| **Fahrzeuge** | Farbe, Beschriftung, Kennungsschema, Beklebung, Warneinrichtungen |
| **Schutzausrüstung** | Typen, Farben, wer welche trägt, seit wann |
| **Dienst- und Einsatzkleidung** | Alltag, Einsatz, Anlass |
| **Woran man Funktionen erkennt** | **Pflicht** — Helmfarben, Kennzeichnungswesten, Abzeichen, Ärmelstreifen |

**Der vierte Teil ist der wichtigste für Szenen.** Wer eine Einsatzstelle beschreibt, muss
sagen können, woran die Figur erkennt, wer hier führt — und das geht nur, wenn es
festgelegt ist.

**Die Designdateien gehören zu diesem Band** und werden hier verwiesen. Sie folgen den
Regeln dieses Kapitels, nicht denen des Leitfadens Pläne — kein Maßstab, kein Nordpfeil,
dafür Beschriftungsschema und Farbordnung der Organisation.

---

## 16 · Kapitel 13 · Verhältnis zu anderen Organisationen

**Umfang:** 1.600 bis 5.000 Zeichen.

**Pflichtfragen:**
- Mit wem arbeitet die Organisation regelmäßig zusammen, und woran?
- Wo überschneiden sich Zuständigkeiten?
- Wer hilft wem aus, in welche Richtung, und wie oft?
- Welche Reibung gibt es — und hat sie einen Anlass?

**Die Reibungsregel gilt auch hier:** Nicht jede Nachbarschaft ist konfliktbeladen. Ein
Zuständigkeitsstreit braucht einen Ursprung; sonst bleibt es bei sachlicher
Zusammenarbeit mit unterschiedlichen Gewohnheiten.

**Häufigster Anlass für echte Reibung ist Geld** — wer was bezahlt, wer wessen Gerät
mitbenutzt, wer bei Beschaffungen bevorzugt wird. Das knüpft an Kapitel 1 an.

---

## 16a · Kapitel 14 · Übungskalender *(Zusatz)*

**Umfang:** 5.000 bis 10.000 Zeichen.

**Zweck:** jeder Übungsdienst eines Zeitraums mit Tag, Zeit, Ort und Inhalt, damit eine
Geschichte weiß, was an einem bestimmten Abend auf der Wache los ist.

**Pflichtfragen:**
- Für welchen Zeitraum gilt der Kalender?
- Nach welchen Formeln liegen die Dienste? (Die Formeln stehen in Kapitel 11, der Kalender wendet sie an.)
- Was gilt an Feiertagen und in den Ferien?
- Wer leitet eine Übung, und woran entscheidet sich das?
- Was wird an jedem Termin geübt, und wo?

**Der Kopf** ist ein Absatz mit dem Zeitraum, dem Verweis auf die Formeln in Kapitel 11, der
Feiertagsregel und der Regel, wer leitet.

**Die Tabelle** hat je Dienst eine Zeile: Datum · Tag · Dienst · Zeit · Ort · Übung. Den Ort
schreibt man so, wie er im Gebäudeführer oder im Gebietsband heißt. Bei Übungen mit
Fachberatern steht der Fachberater mit in der Spalte Übung.

**Abweichungen von der Formel**, etwa eine Jahreshauptübung an einem anderen Samstag, stehen
mit Grund im Ausnahmenregister.

**Der Zeitraum** reicht vom Erzählstand bis zum Ende des folgenden Kalenderjahrs. Bevor die
Geschichte ihn erreicht, wird der Kalender fortgeschrieben.

**Ins Terminregister** kommt nur der Rahmen mit Verweis auf dieses Kapitel, nicht jeder
einzelne Abend.

---

## 17 · Was nicht in den Organisationsband gehört

| Nicht hier | Sondern |
|---|---|
| Hallenmaße, Raumaufteilung, Wege im Gebäude | Gebäudebuch und Pläne |
| Fahrzeugtechnik, Maße, Leistungsdaten | Fuhrparkdokument |
| Befehlsketten, Verfahren, Einsatzhandwerk | Fachleitfaden |
| Personenprofile ab der Auslagerungsschwelle | Personenband |
| Beschreibung des Ortes, in dem die Organisation liegt | Gebietsband |
| Einsatz- und Fallzahlen | Zahlenregister |
| Ereignisse aus Geschichten | Chronik |
| Ablauf einer einzelnen Übung als Szene | Geschichte und Chronik |

---

## 17a · In der Weltdatenbank

**Was die Weltdatenbank aus dem Organisationsband liest** (Leitfaden Worldbuilding,
Abschnitt 3a; Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Organisation** | ein Band je Organisation; Name, Kurzbeschreibung, Stichworte und Verbindungen stehen im Erzeuger der Organisationen | Organisation mit Notiz und Verbindungen |
| **Personal** | Personenzeile (Leitfaden Dokumenttypen, 1.2) oder Personaltabelle mit `Name` in der ersten Spalte, darunter Dienstgrad, Funktion, Zusatzausbildungen; Tabellen je Standort oder Einheit unter `### Standort · Einheit` | Mitglieder mit Standort, Dienstgrad, Funktion und Ausbildungen |
| **Zugehörigkeit** | wer zur Organisation gehört, ergibt sich aus ganzem Band, Kapitel oder Rolle; die Regeln dafür stehen im Erzeuger der Organisationen | Beziehung „Mitglied von“ |
| **Standorte** | Name oder Nummer wie im Gebäudeführer, Adresse `Straße Hausnummer` | Standorte mit Lage |
| **Sprechstunden und Öffnungszeiten** | ein Satz mit dem Namen der Stelle vor der Zeit: Wochentage, Spanne, Zeitraum | Öffnungszeiten |
| **Fahrzeuge** | stehen im Fuhrparkdokument; der Band nennt sie mit Funkrufnamen und Typ wie dort | Fahrzeuge mit Stellplatz |

**Eine neue Organisation** bekommt mit ihrem Band ihren Eintrag im Erzeuger der
Organisationen. Prüfungen der Datenbank, die aus dem Band folgen (etwa Dienstjahre oder
Rollen ohne Ausbildung), nennt die Projektfassung des Fachleitfadens.

---

## 18 · Checkliste

- [ ] Steht der Zuschnitt-Kasten ganz oben, mit allen vier Angaben?
- [ ] Nennt der Steckbrief Träger, Finanzierung und wer über Anschaffungen entscheidet?
- [ ] Hat jede Führungsrolle eine Vertretung?
- [ ] Steht der Abschnitt „Woraus sich die Stärke ergibt", mit Ausfallreserve?
- [ ] Verweist jeder Standort auf sein Gebäudebuch und seine Pläne?
- [ ] Stimmt die Stellplatzbelegung mit Gebäudebuch und Plan überein?
- [ ] Hat die Ausstattung ihren Abschnitt „Warum diese Ausstattung"?
- [ ] Sind Aufstellung und Profile getrennt?
- [ ] Ist die Verfügbarkeit negativ geführt, mit Grund?
- [ ] Nennt der Grundqualifikationssatz seine Ausnahme?
- [ ] Ist beschrieben, woran man Funktionen erkennt?
- [ ] Greift eine der beiden Auslagerungsschwellen für die Profile?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Gibt es feste Übungsdienste? Wenn ja: Hat der Übungskalender Zeitraum, Formeln aus Kapitel 11, Feiertagsregel und Leitung, und stehen Abweichungen im Ausnahmenregister?
- [ ] Beantwortet jedes Kapitel seine Pflichtfragen? Liegt ein Kapitel über seiner Spanne, gehört alles hinein?
- [ ] Haben Personal, Standorte und Sprechstunden die Form aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Hat die Organisation ihren Eintrag im Erzeuger der Organisationen?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Der Organisationsband ist fertig, wenn jedes Kapitel freigegeben ist, jedes Kapitel
seine Pflichtfragen beantwortet, Dienstgebäudebuch,
Fuhrparkdokument und Register mitgezogen sind, die Checkliste ganz erfüllt ist und die
Selbstprüfung der Weltdatenbank ohne Fehler läuft.
