# Leitfaden Fuhrparkdokument *(Entwurf)*

**Zweck dieses Dokuments:** festlegen, wie das Dokument über die Fahrzeuge einer Organisation aufgebaut ist, was je Fahrzeug darin steht und wie es mit Organisationsband, Dienstgebäudebuch und Designdateien zusammenhängt.

**Gegenstand:** der Fuhrpark jeder Organisation mit Fahrzeugen — Feuerwehr, Rettungsdienst, Bergwacht, Bauhof, Verkehrsbetrieb. Ein Fuhrparkdokument je Organisation; kleine Nachbarorganisationen mit wenigen Fahrzeugen, die keinen eigenen Band lohnen, stehen darin in eigenen Kapiteln.

**Er regelt nicht:** Struktur, Personal und Abläufe der Organisation (Leitfaden Organisationsband), Hallen, Stellplätze und Wege (Leitfaden Dienstgebäudebuch), das Einsatzhandwerk (Leitfaden Fachleitfaden) und die Zeichnung der Folierung (Organisationsband, Kapitel 12).

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Organisationsband der Organisation, Kapitel 4, 5 und 12 (Standorte, Ausstattung, Kennzeichnung); Dienstgebäudebuch und Pläne; Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `fahrzeuge "<Organisation>"`, `ding "<Funkrufname>"`, Bestände mit `zahl "<Wort>"`, Formen mit `formen "Fuhrparkdokument"` |
| **3 · Werte beschaffen** | jede technische Angabe aus Datenblatt oder Herstellerangabe, recherchiert, nie aus dem Gedächtnis |
| **4 · Schreiben** | Kapitel nach dem Aufbau (Abschnitt 2), je Fahrzeug die Felder in fester Reihenfolge (Abschnitt 5); Beladung wörtlich aus dem Organisationsband; jedes Fahrzeug gegen Tor und Stellplatz prüfen; als Entwurf im Chat, erst nach Freigabe ins Dokument |
| **5 · Abschließen** | Summen mit Organisationsband und Zahlenregister abgleichen, `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 9) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Fahrgestell, Aufbau und Hersteller, wo der Organisationsband nur den Typ nennt; Ergänzungen der Beladung; Besonderheiten |
| **Der Auftraggeber entscheidet** | die Freigabe; jede Änderung an Typ, Baujahr, Besatzung oder Beladung (sie beginnt im Organisationsband); ob Hersteller und Modell im Kanon stehen; ein Fahrzeug, das nicht in seinen Stellplatz passt |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für den Fuhrpark heißt das:** Die Fahrzeuge sind gepflegt, gut ausgestattet und passen
zu ihrer Aufgabe. Ein altes Fahrzeug ist ein gepflegtes altes Fahrzeug; es bleibt
regulär im Dienst, solange es seine Aufgabe erfüllt.

**Fachliche Richtigkeit bleibt:** Normen, Maße, Massen, Leistungen und Kennzahlen stimmen
mit der Wirklichkeit überein; jede technische Angabe hat eine Quelle.

**Reibung ist erlaubt, wenn sie einen Grund hat:** ein Fahrzeug, das knapp durch ein Tor
passt, eine Beschaffung, die auf sich warten lässt.

---

## 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Organisationsband**, Kapitel 4, 5 und 12 | Stellplatz, Typ, Baujahr, Besatzung, Schwerpunkt, typische Beladung, Funkrufname, Folierung |
| **Dienstgebäudebuch** und Pläne | Torbreiten, Stellplatzgrößen, Hallenhöhen — passt das Fahrzeug hinein? |
| **Datenblätter** und Herstellerangaben | alle technischen Werte |
| **Zahlenregister** | Bestandszahlen |

**Datenblätter sind Arbeitsmaterial.** Ihre Werte gehen in das Dokument ein, ihre Herkunft nicht: Orte, Wehren, Kennzeichen und Quellen aus den Datenblättern stehen nie im Kanon.

---

## 2 · Aufbau

| # | Kapitel | |
|---|---|---|
| 1 | **Zuschnitt** | Pflicht |
| 2 | **Übersicht** | Pflicht |
| 3 | **Fahrzeuge**, je Fahrzeug ein Abschnitt, nach Standort und Stellplatz | Pflicht |
| 4 | **Abrollbehälter** | wenn vorhanden |
| 5 | **Anhänger, Rollcontainer und Gerät** | wenn vorhanden |
| 6 | **Traditionsfahrzeuge** | wenn vorhanden |
| 7 ff. | **Nachbarorganisationen**, je Organisation ein Kapitel | wenn sie keinen eigenen Band haben |

---

## 3 · Kapitel 1 · Zuschnitt

**Er nennt:** was das Dokument enthält, was ausdrücklich woanders steht, die Verweise auf Organisationsband, Dienstgebäudebuch und Designdateien und die **„Zieht mit“-Zeile**.

---

## 4 · Kapitel 2 · Übersicht

**Eine Tabelle, je Fahrzeug eine Zeile:** Funkrufname · Typ · Baujahr · Fahrgestell · Aufbau · L × B × H · zulässige Gesamtmasse · Standort und Stellplatz.

**Die Summenzeile nennt, woraus sie besteht**, und stimmt mit Organisationsband und Zahlenregister überein.

---

## 5 · Kapitel 3 · Die Fahrzeuge

**Je Fahrzeug ein Abschnitt in fester Reihenfolge.** Ein Feld ohne Inhalt fällt weg.

| Feld | Inhalt |
|---|---|
| **Kopf** | Funkrufname · Typ · Baujahr · Stellplatz |
| **Fahrgestell und Motor** | Hersteller und Typ, Antrieb, Motor, Leistung, Drehmoment, Getriebe, Abgasnorm, Höchstgeschwindigkeit |
| **Maße und Massen** | L × B × H, Radstand, Bodenfreiheit, Wattiefe, Wendekreis, Leergewicht, zulässige Gesamtmasse |
| **Kabine** | Bauart, Besatzung, Atemschutzhalterungen |
| **Aufbau** | Hersteller, Bauweise, Geräteräume mit Lage, Dachbeladung |
| **Löschtechnik** | Pumpe, Tank, Schaum, Schnellangriff, Wasserwerfer |
| **Sondertechnik** | Leiter, Kran, Winde, Lichtmast, Stromerzeuger, Hakenlift |
| **Sondersignal und Warneinrichtungen** | Kennleuchten, Frontblitzer, Horn, Heckwarnanlage |
| **Beladung** | die typische Beladung, wörtlich aus dem Organisationsband, dazu die Einzelheiten |
| **Folierung** | Verweis auf die Designdateien (Organisationsband, Kapitel 12) |
| **Besonderheiten** | was dieses Fahrzeug von seinesgleichen unterscheidet |

**Die typische Beladung führt der Organisationsband.** Hier wird sie übernommen und ergänzt, nie verändert; eine Änderung beginnt dort.

**Jedes Fahrzeug wird gegen seinen Stellplatz geprüft:** Breite gegen Tor, Höhe gegen Tor und Halle, Länge gegen Stellplatz. Passt es knapp, steht das bei den Besonderheiten.

---

## 6 · Kapitel 4 bis 6 · Behälter, Anhänger, Gerät, Tradition

**Abrollbehälter:** je Behälter eine Zeile — Bezeichnung · Länge · Gesamtgewicht · Beladung.

**Anhänger, Rollcontainer und Gerät:** je Stück oder Modul eine Zeile — Bezeichnung · Anzahl · Lagerort · Inhalt; Summenzeile mit Bestandteilen.

**Traditionsfahrzeuge:** wie ein Fahrzeugabschnitt, dazu Geschichte in zwei Sätzen und wo es steht.

---

## 7 · Kapitel 7 ff. · Nachbarorganisationen

**Je Organisation ein Kapitel**, gegliedert wie Kapitel 2 und 3: eine Übersicht, dann je Fahrzeug ein Abschnitt. Dazu Standort mit Verweis auf seinen Eintrag im Gebäudeführer.

---

## 8 · Was nicht ins Fuhrparkdokument gehört

| Nicht hier | Sondern |
|---|---|
| Struktur, Personal, Abläufe | Organisationsband |
| Hallen, Tore, Wege | Dienstgebäudebuch und Pläne |
| Zeichnung der Folierung | Designdateien, Organisationsband Kapitel 12 |
| Einsatzhandwerk | Fachleitfaden |
| Bestandszahlen als führende Werte | Zahlenregister |
| Herkunft der Datenblätter | nirgends im Kanon |
| Ereignisse aus Geschichten | Chronik |

---

## 8a · In der Weltdatenbank

**Was die Weltdatenbank aus dem Fuhrparkdokument liest** (Leitfaden Worldbuilding,
Abschnitt 3a; Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Fahrzeug einer Organisation** | Überschrift `### Funkrufname · Typ · Baujahr · Stellplatz` | Fahrzeug mit fester Kennung, Funkrufname als Schlüssel, Stellplatz |
| **Fahrzeug einer Person** | `#### Name oder Typ · Typ · Baujahr · Stellplatz` unter der Überschrift der Halterin oder des Halters `### Vorname Nachname` | Fahrzeug, Halter |
| **Farbe** | im Datenblatt des Fahrzeugs; fehlt sie dort, gilt das Vollprofil der Halterin oder des Halters | Farbe des Fahrzeugs |

**Funkrufnamen und Typen** heißen in allen Bänden, Chroniken und Geschichten genau wie
hier, damit jede Nennung dem Fahrzeug zugeordnet wird. Fahrzeuge mit Eigennamen stehen
mit ihrer Gattung („sein Reisemobil Klaus“).

---

## 9 · Checkliste

- [ ] Steht der Zuschnitt mit „Zieht mit“-Zeile oben?
- [ ] Hat die Übersicht eine Summenzeile mit Bestandteilen, die mit Organisationsband und Zahlenregister übereinstimmt?
- [ ] Hat jedes Fahrzeug die zutreffenden Felder in fester Reihenfolge?
- [ ] Ist die typische Beladung wörtlich aus dem Organisationsband übernommen?
- [ ] Ist jedes Fahrzeug gegen Tor und Stellplatz geprüft?
- [ ] Hat jeder technische Wert eine Quelle, und steht keine Herkunft aus Datenblättern im Kanon?
- [ ] Haben Nachbarorganisationen ohne eigenen Band ein eigenes Kapitel?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Hat jedes Fahrzeug die Überschrift aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Heißen Funkrufnamen und Typen in den anderen Dokumenten genau wie hier?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig *(Entwurf)*

Das Fuhrparkdokument ist fertig, wenn jedes Kapitel freigegeben ist, jedes Fahrzeug
gegen seinen Stellplatz geprüft ist, die Summen mit Organisationsband und
Zahlenregister übereinstimmen, die Checkliste ganz erfüllt ist und die Selbstprüfung
der Weltdatenbank ohne Fehler läuft.
