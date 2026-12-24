# Leitfaden Register und Chroniken

**Zweck dieses Dokuments:** festlegen, wie Register, offene Punkte, Kalender und
Chroniken aufgebaut sind und wie in sie eingetragen wird.

**Gegenstand:** alle Dokumente, die nicht die Welt beschreiben, sondern sie ordnen — das
Zahlenregister, das Terminregister, das Ausnahmenregister, das Dokumentverzeichnis, das
Kennungsregister, die Vorhabenliste, der Vorbildband, die offenen Punkte, Kalender und
Jahrbücher, Chroniken und Protokolle. Welche davon Pflicht sind, steht im **Leitfaden
Worldbuilding, Abschnitt 6**.

**Er regelt nicht:** das Namensregister (**Leitfaden Namensregister**) und den
Gebäudeführer samt Sammelliste (**Leitfaden Gebäudeführer**).

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Worldbuilding, Abschnitt 6 (welche Register Pflicht sind); den Kopf des Registers, in das eingetragen wird |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `zahl "<Wort>"`, `termine JJJJ-MM-TT`, `geschichte "<Name>"`, `suche "<Wort>"`; vor jedem Eintrag prüfen, ob es ihn schon gibt |
| **3 · Eintragen** | eine Zeile in der Form aus Abschnitt 6a, Spaltenköpfe und Reihenfolge unverändert; Chroniken nur mit dem, was im Text steht (Abschnitt 6) |
| **4 · Abschließen** | `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 7) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | neue Einträge in Zahlen-, Termin- und Ausnahmenregister; neue Register oder Chroniken mit ihrer Lesestelle |
| **Claude trägt ohne Rückfrage ein** | Chronik- und Protokollzeilen zu bereits freigegebenem Text; Streichen von Erledigtem in den offenen Punkten |
| **Der Auftraggeber entscheidet** | jede Ausnahme (Ausnahmenregister); jede Zahl, die eine Zahl in einem Band ändert; jede Formel eines Termins |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Register und Chroniken heißt das:** Der Kalender ist voll — Feste, Märkte,
Konzerte, Vereinsabende, Saisonwechsel. Die Chronik hält fest, was gelingt, nicht nur,
was schiefgeht.

---

## 1 · Eintragsregeln im Kopf

**Jedes Register trägt seine Eintragsregeln als Kurzfassung im Kopf**, mit Verweis auf
diesen Leitfaden.

**Der Grund:** Wer einträgt, soll nicht woanders nachschlagen müssen, wie sich ein Eintrag
zusammensetzt. Nach dem Leitfaden Regelwerke ist das erlaubt, weil es eine erkennbare
Kurzfassung ist — sie enthält nichts, was hier fehlt.

**Der Kopf enthält:** einen Zweckabsatz · das Aufnahmekriterium · die Felder eines
Eintrags · die Arten, falls es welche gibt · den Verweis auf diesen Leitfaden.

---

## 2 · Sammelnde Register

**Aufbau:** Kopf mit Eintragsregeln · Gliederung nach der Suchlogik · eine Zeile je
Eintrag · keine Begründungen.

**Die Gliederung folgt der Frage, mit der man hineingeht.**

| Register | Gegliedert nach | Je Eintrag |
|---|---|---|
| **Zahlenregister** | Sachgebiet | Wert · Einheit · Fundstelle im führenden Dokument |
| **Terminregister** | Abschnitt 5 | Termin · Rahmen (Art und Formel oder Datum) · Ort · Ausrichter · Fundstelle |
| **Ausnahmenregister** | Art der Ausnahme | Element · Dokument · verletzte Regel · Grund · Datum der Entscheidung |
| **Dokumentverzeichnis** | Gruppe und Ebene | Dateiname · was es regelt · was nicht |
| **Kennungsregister** | Organisation | Kennung · Fahrzeug oder Objekt · Standort |

**Ein Register erklärt nicht, es verweist.** Sobald es anfängt zu begründen, wird es zum
zweiten Fachdokument und driftet ab. Ausgenommen ist das Ausnahmenregister, in dem der
Grund der Inhalt ist.

**Eintrag vor Verwendung**, wo es sinnvoll ist — beim Kennungsregister wie beim
Namensregister.

**Kein Register führt Historie.** Ausgenommen das Ausnahmenregister, weil dort die
datierte Entscheidung der Inhalt ist.

---

## 3 · Speisende Register

**Aufbau:** Kopf · Einträge nach Vorhaben oder Element · Reihenfolge oder Stand.

| Register | Je Eintrag |
|---|---|
| **Vorhabenliste** | was · wo erwähnt · Auslöser, falls schon bekannt · Reihenfolge |
| **Vorbildband** | Element · reales Vorbild · was übernommen wird · was nicht |

**Sie dürfen unfertig sein.** Ein Eintrag darf aus einem Stichwort bestehen, solange
erkennbar ist, worum es geht.

**Erledigtes verschwindet aus der Vorhabenliste**, sobald es ein Dokument hat. **Ein
Vorbild bleibt**, weil das nächste Gebäude daneben dazu passen muss.

---

## 4 · Offene Punkte

**Die Arbeitsliste der Welt**, kein Register im engeren Sinn.

1. **Reihenfolge der Arbeit** — was als Nächstes ansteht
2. **Offene Punkte nach Ebene oder Gegenstand**
3. **Vorgemerkt** — was kommen soll, aber noch nicht dran ist

**Erledigtes wird gestrichen, nicht abgehakt.** Wer Erledigtes stehen lässt, liest beim
nächsten Mal eine Liste, die zur Hälfte aus Vergangenheit besteht.

**Nur wo die Entscheidung später gebraucht wird**, wandert sie — ins Ausnahmenregister,
wenn sie eine Regel bricht, oder in die Chronik, wenn sie ein Ereignis ist.

---

## 5 · Terminregister, Kalender und Jahrbuch

**Aufbau:**
1. **Laufende Termine** — was wöchentlich, monatlich oder in Dienstplänen wiederkehrt
2. **Der Jahreslauf** — in Monatsfolge

### Die vier Terminarten

| Art | Wann | Angabe |
|---|---|---|
| **formelbasiert** | **der Normalfall** | Wochentag im Monat — „1. Samstag im März" |
| **fest** | Termine mit immer gleichem Datum | Tag und Monat — „24. Dezember" |
| **beweglich** | Kirchenjahr und davon abhängige Feste | Bezug — „Samstag vor Pfingsten" |
| **lose angekündigt** | bewusst ohne festen Tag | Zeitraum — „irgendwann im Frühsommer" |

**Die Formel ist der Normalfall.** Sie hält Termine für jedes Jahr berechenbar, statt dass
sie jedes Jahr neu gesetzt werden müssen.

**Je Termin:** was · Art · Formel oder Datum · wo · wer richtet aus · wer kommt hin.

**Die Beschreibung des Festes oder Ortes steht nicht hier**, sondern im Gebiets-, Themen-
oder Gebäudeband. Ein Fest, das einen eigenen Abschnitt verdient, bekommt ihn dort.

**Der Kalender ist ein Arbeitsmittel für Szenen.** Er beantwortet, was an einem
beliebigen Datum in dieser Welt gerade läuft.

---

## 6 · Chroniken und Protokolle

**Sie führen, was in Geschichten geschehen ist** (Leitfaden Worldbuilding, Abschnitt 12).
Der Grundkanon bleibt davon unberührt.

**Aufbau: streng nach Datum**, neueste Einträge zuletzt, nie nach Thema sortiert.

**Je Eintrag:** Datum und Uhrzeit, wo nötig · was geschehen ist · wer beteiligt war ·
**welche Dokumente es berührt**.

**Die Zeile mit den berührten Dokumenten ist Pflicht.** Sie ist die einzige Verbindung
zurück in den Grundkanon.

**Eigene Chroniken je Art**, wenn die Welt sie braucht — Ereignisse, Nachrichtenverkehr,
Einsätze, Presse. Jede trägt im Kopf ihre eigene Feldtabelle, etwa beim
Nachrichtenprotokoll:

| Feld | |
|---|---|
| **Zeit** | wann gesendet, nicht wann gelesen |
| **Absender** | wer sendet |
| **Empfänger** | Einzelverbindung oder Gruppe |
| **Wo** | der Kanal |
| **Inhalt** | eine Zeile, gekürzt — nicht der volle Wortlaut |

**Eingetragen wird nur, was im Text steht.** Keine erfundene Zwischenkommunikation.

**Fehler werden berichtigt, Entwicklungen nachgetragen.** Ein Eintrag, der dem erzählten
Text oder dem Kanon widerspricht, wird an seiner Stelle berichtigt. Was sich in der
Geschichte später anders darstellt, bekommt einen neuen Eintrag mit neuem Datum. Im
Story-Chat bereits Geschriebenes wird nicht geändert.

**Chroniken entstehen im Story-Chat** und werden dort fortgeschrieben.

---

## 6a · In der Weltdatenbank

**Jedes Register und jede Chronik wird von der Weltdatenbank gelesen** (Leitfaden
Worldbuilding, Abschnitt 3a). Gelesen werden die Tabellenzeilen unter der Kopfzeile;
deshalb sind Spaltenköpfe und Reihenfolge verbindlich. Eine Zeile, die nicht in diese Form
passt, kennt die Datenbank nicht.

| Dokument | Form | wird in der Datenbank zu |
|---|---|---|
| **Zahlenregister** | Abschnitte `##` und `###`; Tabelle `\| Gegenstand \| Wert \| Einheit \| Fundstelle \|`; die Kürzel der Fundstellen stehen oben in der Zeile `**Abkürzungen der Fundstellen:**` als `Kürzel = Band · …` | Zahlen mit Wert, Einheit und Band; die Prüfung meldet Kürzel ohne Eintrag in der Abkürzungszeile und verschiedene Zahlen zum selben Gegenstand |
| **Ausnahmenregister** | Abschnitte `##`; Tabelle `\| Element \| Dokument \| verletzte Regel \| Grund \| Datum \|` | Ausnahmen; ein Befund, den eine Zeile deckt, wird bei den Prüfungen als gedeckt gezeigt |
| **Ortsnamenregister** | Name fett in der ersten Spalte; Lage auf dem Plan als `x 3.931 · y 12.420` (Meter) | Namen und Lage für Orte ohne eigenen Punkt auf dem Plan |
| **Haltestellenregister** | Tabelle `\| Haltestelle \| Linien \| Stadtteil \| Lage auf der Karte \| benannt nach \|`, Name fett, Lage wie im Ortsnamenregister | Haltestellen mit Linien und Lage; daraus Fahrten und Fußwege |
| **Terminregister** | Tabelle `\| Termin \| Rahmen \| Ort \| Ausrichter \| Fundstelle \|` | Termine, Feste und Bräuche |
| **Kalender** | je Termin eine Zeile `**Regel — was** · wo · wer richtet aus · Art · wer kommt hin` | Termine je Tag, gerechnet aus der Regel |
| **Chronik** | `\| Datum \| Uhrzeit \| Strang \| Was geschehen ist \| Wer beteiligt war \| Berührte Dokumente \| Kapitel \|` | Geschehen mit Zeit, Ort und Beteiligten; daraus, wer wann wo war und was wer weiß |
| **Nachrichtenprotokoll** | `\| Datum \| Uhrzeit \| Absender \| Empfänger \| Weg \| Inhalt \| Kapitel \|` | Nachrichten mit Absender und Empfänger |
| **Einsatzchronik** | `\| Datum \| Alarm \| Stichwort \| Einsatzort \| Alarmiert \| Verlauf \| Ende \| Berührte Dokumente \| Kapitel \|`; alarmierte Fahrzeuge mit Funkrufnamen in Klammern | Einsätze mit Fahrzeugen und Einsatzkräften |
| **Wetterchronik** | oben die Festlegungen aus der Geschichte `\| Datum \| Uhrzeit \| Ort \| Was feststeht \| Kapitel \|`; darunter der vom Werkzeug erzeugte Teil, der nie von Hand geändert wird | Wetter je Tag und die festgelegten Momente |
| **Sportchronik** | `\| Datum \| Uhrzeit \| Spiel oder Rennen \| Was feststeht \| Kapitel \|` | Spiele und Rennen der Geschichte |

**Für alle Chroniken gilt:** das Datum als `Mo 21.12.2026`, die Uhrzeit als `0:31`, das
Kapitel als `<Geschichte>, Kapitel <n>`. Die Beteiligten werden über die Besetzung des
Kapitels zugeordnet; deshalb stehen sie mit dem Namen, den die Besetzung führt. Ein
Vermerk *(Entwurf)* am Ende einer Zeile bleibt stehen und wird in der Datenbank als
Stand Entwurf geführt.

**Ein neues Register oder eine neue Chronik** bekommt vor dem ersten Eintrag ihre
Lesestelle in der Datenbank.

---

## 7 · Checkliste

- [ ] Trägt das Register seine Eintragsregeln als Kurzfassung im Kopf, mit Verweis?
- [ ] Folgt die Gliederung der Frage, mit der man hineingeht?
- [ ] Hat jeder Eintrag die Felder seines Registers?
- [ ] Enthält es Begründungen, die nicht hineingehören?
- [ ] Ist Erledigtes aus den offenen Punkten gestrichen?
- [ ] Hat jeder Termin eine der vier Arten, und ist die Formel der Normalfall?
- [ ] Nennt jeder Chronikeintrag Datum, Beteiligte und berührte Dokumente?
- [ ] Steht in der Chronik nur, was im Text steht?
- [ ] Halten Spaltenköpfe, Datum, Uhrzeit und Kapitel die Form aus 6a ein?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig *(Entwurf)*

Ein Eintrag ist fertig, wenn er die Felder und die Form seines Registers hat, nichts
begründet, was nicht hineingehört, und die Selbstprüfung der Weltdatenbank ohne Fehler
läuft.
