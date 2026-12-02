# Regelbuch

*Arbeitsregeln für den Aufbau einer großen, erfundenen Stadt mit vielen zusammenhängenden Dokumenten. Neutrale Fassung: ohne Orts-, Projekt- und Personennamen.*

Das Regelbuch gilt für jede Sitzung. Es wird vor jedem Arbeitsschritt gelesen und nach jeder Entscheidung und jeder Dateiänderung sofort ergänzt.

**Das Regelbuch ist anpassbar.** Regeln werden geändert, wenn die Arbeit es braucht — gemeinsam entschieden, nie allein.

---

## 1 · Zusammenarbeit

1. **Erst Vorschlag, der Auftraggeber entscheidet.** Nichts wird allein festgelegt, auch keine „kleinen“ Korrekturen an Kanon-Texten. Bis zur Entscheidung steht der Vorschlag als Entwurf im Dokument (3.4).
2. **Offene Punkte zu einem Kapitel werden sofort geklärt.** Was nur ein einzelnes Kapitel betrifft, wird im Chat mit einem Vorschlag entschieden und sofort ins Kapitel eingetragen. Die Vorhabenliste nimmt nur Punkte auf, die Pläne, Legenden oder mehrere Dokumente betreffen oder in ein späteres, noch nicht geschriebenes Kapitel gehören.
3. **Entscheidungen werden sofort festgehalten**: im Projektgedächtnis (laufende Entscheidungen) und im Arbeitsstand-Dokument (Protokoll).
4. **Ansprache und Sprache:** Der Auftraggeber wird geduzt. Sätze müssen sich gut lesen und dürfen nicht nach Formular klingen.
5. **Entwürfe werden immer vollständig in den Chat geschrieben**, nicht nur als Datei geschickt, damit der Auftraggeber sie direkt freigeben oder anpassen kann.

## 2 · Vor dem Schreiben

1. **Vor jedem Vorschlag wird geprüft, ob es schon anders festgelegt ist:** Gebäudeführer, Baujahre-Register, Gebäudeliste, Geschichte, Ausnahmenregister, Liste offener Gebäudenamen, Vorbildband, Gestaltungskatalog, Zahlenregister, die übrigen Register und die Pläne.
2. **Vor dem Schreiben werden neu gelesen:** der passende Detail-Leitfaden, alle betroffenen Kanon-Dokumente und die Grundriss-Skripte. Es wird nie aus der Erinnerung geschrieben.
3. **Vor jedem Entwurf steht eine Zusammenfassung**, was es für das Kapitel schon gibt.
4. **Beispiele aus den Leitfäden** sind nur Hinweise auf Kategorien und werden nie übernommen.
5. **Alle Kapitel eines Bandes haben dieselbe Form**, die der Leitfaden des Bandtyps vorgibt. Andere Bände werden nur für Zahlen und Querverbindungen gelesen, nicht als Vorlage für die Gliederung. Vergleichswerte anderer Stadtteile werden vollständig im Register nachgeschlagen.
6. **Der Umfang jedes Kapitels richtet sich ausschließlich nach dem Leitfaden des Bandtyps**, nie nach der Länge desselben Kapitels in anderen Bänden. Gezählt werden die nicht leeren Zeilen des Kapitels.

## 3 · Ablauf je Kapitel

1. **Daten sammeln und am Plan messen.**
2. **Entwurf vollständig im Chat zeigen.** Er folgt dem Schema des Leitfadens: Pflichtfelder und Pflichtfragen vollständig, Kanon beachtet, Karte beachtet.
3. **Der Entwurf endet mit den Anpassungen,** in zwei Absätzen:
   - Setzungen und Zahlen: was gesetzt, gemessen oder geändert wurde.
   - Berichtigungen und Verweise: was am bestehenden Text berichtigt wurde und ob und welche Verneinungen entfernt wurden.

   Darunter steht die Frage, ob es so passt. Beide Absätze kommen auch in den Protokolleintrag des Kapitels.
4. **Alles wird sofort als Entwurf in das zuständige Dokument eingetragen**, damit nichts verloren geht. Entwürfe tragen den Vermerk *(Entwurf)*, ungeklärte Punkte den Vermerk *(offen)*. Nach der Freigabe („Ja“, „Passt“) wird der Vermerk entfernt. Das gilt für alle Dokumente — Kanon, Register, Arbeitsdokumente und Regelwerke. Ein Dokument ist erst fertig, wenn darin nichts mehr *(Entwurf)* oder *(offen)* ist; bis dahin bleibt es „in Arbeit“ *(Entwurf)*.
5. **Danach werden die Register nachgezogen** (Zahlen, Orts- und Personennamen, Historische Figuren, Geschichte, Gestaltungskatalog, Gebäudeführer, Vorhabenliste, Arbeitsstand).
6. **Jedes Kapitel wird nach dem Schreiben gegengelesen,** bevor es gemeldet wird. Das Kapitel und der bisherige Band werden geprüft:
   - Personen und Alter gegen das Namensregister und die Historischen Figuren
   - Zahlen gegen das Zahlenregister und den Plan
   - Aussagen gegen Gebäudeführer, Geschichte, Stadtband und die Nachbarbände
   - Verweise und Kapitel 1
   - Stil (überflüssige Verneinungen, Treffphrasen, Glocken) und innere Logik des Textes

   Gefundene Fehler werden sofort behoben und mit Backup im Protokolleintrag vermerkt. Jede Änderung wird offengelegt.
7. **Vor jeder Änderung an einer Datei wird eine Sicherung angelegt.** Im Ordner `Backup/` liegt je Datei genau eine Sicherung, der Stand vor der letzten Änderung (`Backup/<Datei>_vorher`); sie wird bei jeder Änderung überschrieben. Die Karte liegt im Projekt nur als Skript `Plaene/Stadtplan_Skript.py`, das sie jederzeit vollständig und 1:1 neu erzeugt; die SVG selbst bekommt der Auftraggeber nach jedem Kartenschritt als Datei, weil sie für den Projektspeicher zu groß wird. Sicherungen der SVG liegen nur in den ZIP-Ablagen. Ältere Stände liegen in den ZIP-Ablagen beim Auftraggeber. Erreicht der Projektspeicher 95 %, gehen alle Sicherungen als ZIP an den Auftraggeber und werden im Projekt gelöscht.

## 4 · Dokumentarten

1. **Kanon:** die verbindlichen Dokumente (Gebäudeführer, Ortsnamenregister, Geschichte, Stadtband, Pläne, fertige Bände).
2. **Register:** sammelnde und speisende Dokumente (Zahlen, Namen, Orte, Baujahre, Termine, Ausnahmen, Historische Figuren).
3. **Arbeitsdokumente:** Sammellisten, Bedarfsprüfungen, Konzepte, Verteilungen, der Vorbildband und der Gestaltungskatalog. Sie sind nur für die Zusammenarbeit da.
4. **Kanon verweist nur auf Kanon.** Arbeitsdokumente stehen in keiner Verweiszeile. Ein Verweis steht nur, wenn es ein Kanonziel gibt.
5. **Ausnahmen vom Kanon** stehen im Ausnahmenregister, einem Mittelding zwischen Arbeits- und Kanondokument. Workflow-Entscheidungen stehen nur im Regelbuch, nicht im Ausnahmenregister.
6. **Nicht alles gehört in den Gebäudeführer.** Parks, Wiesen, Friedhöfe und Bäder ohne Bauwerkswert bekommen keinen Eintrag (Aufnahmekriterium im Leitfaden Gebäudeführer).
7. **Keine Meta-Aussagen zur Entstehung** („eigener Entwurf“, „kein Vorbild“).
8. **Verweise auf fehlende Gebäudeführer-Einträge:** Entweder es gibt einen Eintrag, dann wird verwiesen, oder es gibt keinen, dann steht nichts davon da. „ohne Gebäudeführer-Eintrag“ wird nicht geschrieben. Verweise auf Ortsnamenregister, Objektplan und Kapitel bleiben. Ausnahme: „noch kein Eintrag“, wenn der Eintrag kommt.
9. **Reale Inhalte:** In Arbeitsdokumenten stehen reale Vorbilder, Orte und Bauwerke zur Orientierung. Im Kanon stehen sie nur, wenn der Auftraggeber es ausdrücklich festlegt; sonst ist der Kanon eigenständig. Das gilt vor allem für den Gebäudeführer. Fachbegriffe, Normen und reale Hersteller bleiben davon unberührt (Leitfaden Worldbuilding 10).

## 5 · Zahlen und Maße

1. **Die Karte ist die Referenz.** Alle Dokumente beruhen auf der Karte und beziehen sich auf sie: Zahlen, Lagen, Richtungen, Höhen und alles, was die Karte zeigt. Weicht ein Text von der Karte ab, wird der Text berichtigt, nicht die Karte; soll sich die Karte ändern, wird das gemeinsam entschieden *(Entwurf)*. **Der Plan gilt für alle Zahlen.** Was die Pläne zeigen oder messbar ergeben, gilt, auch gegen Legende, Gestaltungskatalog, Gebäudeführer und Kapitel 1. Abweichungen werden ohne Rückfrage im Kapitel angepasst und in allen Kanon-Dokumenten nachgezogen (auch Einwohner). Jede Änderung wird offengelegt. Die Legende im Plan wird beim nächsten Planschritt angeglichen.
2. **Messbares wird gemessen** und danach im Text korrigiert, ohne Rückfrage.
3. **Messpunkt:** Entfernungen „vom Turm“ oder „vom Platz“ gelten ab dem Mittelpunkt des Platzes, nicht ab dem Ortsteilmittelpunkt.
4. **Nicht eindeutige Maße:** Ist ein Maß nicht eindeutig (zum Beispiel ein Hektar Unterschied zwischen Legende und Messung), stehen beide Werte mit „ca.“ davor.
5. **Fahrgeschwindigkeiten** gelten für alle Fahrzeitrechnungen und werden nicht neu festgelegt:

   | Verkehrsmittel | Geschwindigkeit | je Minute |
   |---|---|---|
   | Stadtbus (einschließlich Halten) | rund 20 km/h | 0,33 km |
   | Expressbus (einschließlich Halten) | rund 30 km/h | 0,5 km |
   | Straßenbahn | 24,7 km/h (rund 25 km/h) | 0,41 km |
   | U-Bahn | | 0,42 km |
   | Ringbahn | | 0,6 km |
   | S-Bahn (wie die Ringbahn, 36 km/h) | 36 km/h | 0,6 km |
   | Fußweg | 5 km/h | |

   Die Werte sind Richtwerte für den Normalfall. Bei entsprechenden Straßenverhältnissen (zum Beispiel enge historische Gassen, Steigungen, Staus, Kopfsteinpflaster, eigene Bahntrassen) müssen sie angepasst werden; die Anpassung wird in der Rechnung genannt.

   Einsatzfahrten der Feuerwehr richten sich nach dem Feuerwehr-Dokument.
6. **S-Bahn-Stationen:** In den Stadtteilbänden steht bei S-Bahn-Stationen nur die Zeit vom Hauptbahnhof zur Station. Alle Stationen mit Zeiten stehen im Zahlenregister, die Fahrpläne mit allen Halten im ÖPNV-Band.
7. **Wachen:** Feuerwehr-, Rettungs- und Polizeiwachen sind über die Stadt verteilt und decken sie praktisch vollständig ab (alle Straßen unter 12 Minuten Fahrzeit). Die Stadtteilbände nennen zuständige und nächste Wachen, prüfen aber nicht je Stadtteil nach, ob eine eigene Wache nötig wäre.
8. **Praxen:** 20 Beschäftigte je 1.000 Einwohner.
9. **Verortung:** Innerhalb der Welt stehen genaue Entfernungen (Luftlinie, im Plan gemessen). Zu realen Städten stehen nur ungefähre Fahrzeiten mit Zweck.

## 6 · Namen

1. **Namen von Orten, Bauwerken, Einrichtungen, Stationen und Personen setzt der Assistent nie selbst.** Er macht Vorschläge, realistisch und mit Geschichte oder echter Anziehung, mit Herleitung, und wartet auf die Entscheidung. In Entwürfen steht bis dahin die Gattung („die Fachklinik“), nicht ein Name.
2. **Namen erst ins Namensregister, dann verwenden.** Wer benannt werden kann und sollte, wird benannt. Für die Hauptfiguren der späteren Erzählung gilt „erst am Schluss“.
3. **Vorbildnamen bleiben im Kanon,** bis die Orte und Gebäude ihre eigenen Namen haben (Stadtteil-Arbeitsnamen, Gebäude mit Arbeitsnamen). Erlaubt ist nur der Zusatz „(Arbeitsname)“. Offene Gebäudenamen führt eine eigene Liste.
4. **Beschriftungen in Plänen** behalten die Arbeitsnamen bis zum nächsten Planschritt. Texte und Register werden sofort umbenannt.
5. **Namensherkunft** stammt nur aus dem Kanon. Auf frühere Arbeitsnamen wird nicht hingewiesen.
6. **Straßennamen** werden erst vergeben, wenn alle Namen der Geschichte feststehen. Bis dahin gibt es keine vergebenen Straßennamen. Ein Name, den ein Kapitel nennt, darf stehen bleiben, muss aber als **vorgemerkt** im Ortsnamenregister stehen (Herkunft, Plan-Lage, „tragende Straße, Stufe 1“).
7. **Haltestellen** bekommen Namen erst mit den Straßennamen. Bis zum ÖPNV-Band werden sie nur erwähnt, wenn sie Zugang zu einer Einrichtung, einem Gebäude oder einem Platz geben.
8. **Patrone** gibt es nur für katholische Kirchen. Pfarrerinnen gehören zu evangelischen Kirchen.
9. **Betriebe** werden nicht einzeln benannt. Ein Betrieb bekommt einen Namen nur, wenn dort eine benannte Person arbeitet oder wohnt. Er braucht dann eine feste Adresse (Gebäude oder Hof im Plan, im Gebäudeführer oder Ortsnamenregister verankert).
10. **Inhaber** werden weitgehend vermieden, sofern der Laden nicht inhabergeführt ist oder der Inhaber eine Rolle spielt. Inhabernamen stehen erst im Menschenkapitel.

## 7 · Begriffe

1. Die Einheiten der Stadt heißen **Stadtteile**, die Ebene darunter **Ortsteile**. „Viertel“ steht nur noch in Namen (zum Beispiel Sternviertel) und als Bruchteil oder Zeitangabe.
2. Der Dokumenttyp heißt **Stadtteilband** (Dateien `Stadtteilband_*.md`, Leitfaden Stadtteilband, Checkliste Stadtteil, Karte `04_stadtteilplan`).
3. Kapitel 14 der Bände heißt „Verhältnis zu den Nachbarstadtteilen“.
4. **Callout-Labels:** Konflikt · Aktueller Streitpunkt · Tradition · Fuhrpark · Was daraus folgt · Was das bedeutet · Überlieferung.

## 8 · Stil

1. **Keine überflüssigen Verneinungen,** Festlegungen werden positiv formuliert. Es steht nichts, was nicht ist: Eine Aussage, die das Gegenteil schon festlegt, braucht keine Verneinung daneben. Eine charakteristische Tatsache bleibt auch dann, wenn sie verneinend gebaut ist („Kein Block gleicht dem anderen“ ist eine Eigenart, keine Verneinung).
2. **Entwürfe vermeiden Verneinungen von vornherein.**
3. **Jeder Stadtteil bekommt seinen eigenen Satz.** Sätze aus anderen Stadtteilen werden nicht übernommen. Nicht jedem Ort wird eine Redensart gegeben, nur wo sie prägnant ist.

## 9 · Aufbau der Stadtteilbände

1. **Kapitelfolge:** Jeder Band hat **14 Kapitel**. Das optionale Kapitel „Was sich gerade ändert“ entfällt in allen Bänden, weil Kapitel 11 „Wer hier wohnt“ den Wandel führt („Früher und Heute“, „Was sich verändert hat“). Das Kapitel „Verhältnis zu den Nachbarstadtteilen“ rückt dadurch auf Nr. 14.
2. **Platzhalter:** Kapitel 8 (Gefahrenabwehr) wird mit den Organisationsbänden gefüllt und bleibt bis dahin Platzhalter. Kapitel 14 bleibt in allen Bänden Platzhalter, bis alle Stadtteile fertig sind. Dann werden die Beziehungen gemeinsam aufgebaut und in die Bände nachgezogen.
3. **Zeilenspannen je Kapitel** (nicht leere Zeilen, nach dem Leitfaden):

   | Kapitel | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
   | Zeilen | 25–40 | 30–60 | 50–90 | 20–40 | 20–40 | 25–45 | 25–45 | 30–60 | 30–60 | 25–50 | 30–50 | 30–55 | 25–45 | 20–40 |

4. **Kapitel 9** setzt auf Konsistenz und Konstanz, nicht auf Fluktuation. Es beantwortet nicht, welche Betriebe ständig wechseln.
5. **Kapitel 13 (Menschen):**
   - Höchstens **20 benannte Personen** je Stadtteil, jede mit mindestens einer kleinen Verbindung.
   - Das Kapitel zeigt Menschen, die den Alltag und den Stadtteil prägen, nicht möglichst viele Läden.
   - Leitungen größerer Einrichtungen gehören nicht hinein. Museum, Bahnhofsmission und Klinik dürfen eine Person ohne Leitung haben.
   - Die Personen kommen nach der Recherche direkt in den Entwurf.
   - Die Verweiszeilen im Menschenkapitel sind Vormerkungen für das örtliche Beziehungsnetz.

## 10 · Was es nicht gibt

1. **Kein Personenband.** Die Figuren werden nur im jeweiligen Stadtteilband nachgeschlagen. Ein eigenes Dokument würde den Ablauf bremsen.
2. **Keine Gesellschaftsstruktur je Stadtteil.** Die Zahlen stehen im Stadtteilband und im Zahlenregister. Ein allgemeines Dokument für die ganze Stadt entsteht, wenn es Sinn macht.
3. **Das örtliche Beziehungsnetz entsteht erst ganz am Schluss,** stadtweit, primär mit Entscheidungsträgern und kirchlichen Organisationen, daneben kleinere Querverbindungen von Bürgern quer durch die Stadt.
4. **Bauwerksbücher** gibt es nur für die vorgemerkten Bauwerke und erst nach allen Stadtteilen.
5. Alle Ausnahmen dieser Art stehen im Ausnahmenregister.
