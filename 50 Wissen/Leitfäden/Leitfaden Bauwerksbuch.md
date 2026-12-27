# Leitfaden Bauwerksbuch

**Zweck dieses Dokuments:** festlegen, wie das Buch über ein öffentliches Bauwerk
aufgebaut ist — und wo es bewusst frei bleibt.

**Gegenstand:** Kirche, Dom, Schloss, Rathaus, Museum, Theater, Bahnhof, Stadion, Halle,
Bad, Park mit Bauten — jedes Bauwerk, das öffentlich ist oder Publikum empfängt. Wann es
ein eigenes Buch bekommt, steht im **Leitfaden Dokumenttypen, Abschnitte 6.3 und 8.4**.

**Er regelt nicht:** Wohnhäuser (Leitfaden Hausbuch), Gebäude von Organisationen
(Leitfaden Dienstgebäudebuch), das Verzeichnis aller Bauwerke (Leitfaden
Gebäudeführer) und die Zeichnung selbst (Leitfaden Pläne).

**Bei Widerspruch zwischen Text und Plan gilt der Plan.**

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitte 6.3 und 8.4 (wann ein eigenes Buch); den Eintrag im Gebäudeführer mit Stufe G; bei bewohnten Teilen den Leitfaden Hausbuch; Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `ding "<Bauwerk>"`, `bauform "<Bauwerk>"`, Termine mit `termine JJJJ-MM-TT`, Formen mit `formen "Bauwerksbuch"`; dazu die Quellen aus Abschnitt 2 |
| **3 · Plan zuerst** | Grundriss und Detailserie entstehen vor oder mit dem Text (Leitfaden Pläne); die Maßkette muss die Gesamtmaße ergeben |
| **4 · Schreiben** | fester Rahmen und freie Mitte (Abschnitt 1), Maße aus dem Gebäudeführer, prächtig nach Baustil und Epoche; Maße und Flächen auf Plausibilität rechnen; Stil, Bauweise und Epoche recherchieren, nie aus dem Gedächtnis; als Entwurf direkt ins Buch und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler und ohne Abweichung zwischen Plan und Buch, Checkliste (Abschnitt 10) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | die Kapitel der freien Mitte, Ausstattung mit Herkunft, Nutzung, Bauetappen, der eigene Grundriss |
| **Der Auftraggeber entscheidet** | die Freigabe; jede Abweichung von den Maßen des Gebäudeführers; gerahmte Lücken für das Ausnahmenregister |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für öffentliche Bauwerke heißt das mehr als irgendwo sonst:** Die Türme stehen noch,
die Fenster sind original oder sorgfältig ersetzt, die Ausstattung ist vollständig, der
Garten ist wiederhergestellt, das Gebäude ist offen und wird genutzt. Wo andernorts
abgerissen, verkauft oder zugemauert wurde, wurde hier erhalten.

**Sichtbeton kommt nicht vor.**

**Im Zweifel die prächtigere Variante.**

**Fachliche Richtigkeit bleibt:** Bautypen, Konstruktion, Stilmerkmale und Liturgie,
Museumsbetrieb oder Spielbetrieb werden korrekt abgebildet.

**Reibung ist erlaubt, wenn sie einen Grund hat:** ein Kriegsschaden, eine umstrittene
Restaurierung, ein fehlender Turm.

---

## 1 · Kein Korsett

**Ein Schloss ist kein Dom, und ein Dom ist kein Stadion.** Das Bauwerksbuch hat deshalb
einen **festen Rahmen** und eine **freie Mitte**.

| Teil | |
|---|---|
| **Kopf** | fest |
| **Gesamteindruck** | fest, immer zuerst |
| **Grundriss und Maße** | fest, immer an zweiter Stelle |
| **Die Mitte** — Außenbau, Innenräume, Ausstattung, Außenanlagen | **frei nach Bauwerk** |
| **Nutzung heute** | fest, vorletztes Kapitel |
| **Der Bau in Etappen** | fest, immer zuletzt |

**Das Buch bekommt den Umfang, den das Bauwerk braucht.** Es gibt keinen Richtwert für
den ganzen Band — eine Dorfkirche kommt mit rund 25.000 Zeichen aus, ein Schloss mit
bewohnten Flügeln, Museum und Garten braucht mehr als das Zehnfache.

**Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften. Die Spannen sind Richtwerte,
keine Vorgabe.** Ein Kapitel, das seine Pflichtfragen beantwortet, ist vollständig, auch wenn
es darunter bleibt; es wird nicht gestreckt.

---

## 2 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Pläne** — Grundriss, Detailserie, Lageplan | alles Räumliche; sie entstehen vor oder mit dem Text |
| **Vorbildband** | Bauart, Stil, Epoche — **nicht der Grundriss des Vorbilds** |
| **Gebietsband** | Lage, Umgebung, Bedeutung im Ort |
| **Gebäudeführer** | der Eintrag mit Stufe G — **er führt die baulichen Fakten**, dieses Buch vertieft sie |
| **Organisationsband und Themenband** | Träger und Betrieb, falls vorhanden |

**Das Vorbild liefert die Bauart, nicht den Bauplan.** Übernommen wird, was zum Bautyp
gehört; der Grundriss wird selbst entworfen.

---

## 3 · Der Kopf

**Pflichtbestandteile:**

| Teil | Inhalt |
|---|---|
| **Bauwerksnummer** | wie im Gebäudeführer |
| **Grundriss** | Dateiname, Zahl der Ebenen, Maßstab |
| **Detailpläne** | Tabelle mit Nummer, Bereich, Dateiname — bei Detailserien |
| **Maßkette** | die Längen der Abschnitte, die sich zur Gesamtlänge und -breite addieren |
| **Steckbrief** | Baujahr, Stil, Standort, Träger, Nutzung — als Tabelle |

**Maße und Maßkette übernimmt das Buch aus dem Gebäudeführer**, der sie führt. Weichen sie
ab, ist es ein Fehler.

**Die Maßkette ist Pflicht**, weil sie den Plan prüfbar macht: Westbau plus Langhaus plus
Vierung plus Chor muss die Gesamtlänge ergeben. Stimmt die Summe nicht, stimmt der Plan
nicht.

---

## 4 · Gesamteindruck

**Umfang:** 1.200 bis 5.500 Zeichen.

**Was man zuerst sieht** — aus der Ferne, beim Näherkommen, am Eingang. Wirkung,
Silhouette, Farbe, Material, Lage in der Umgebung.

**Kein Fachvokabular in diesem Kapitel.** Es beschreibt, was jemand sieht, der zum ersten
Mal davorsteht.

---

## 5 · Grundriss und Maße

**Umfang:** 2.500 bis 4.000 Zeichen, ohne Koordinatentabellen.

**Pflichtfragen:**
- Welcher Bautyp — und was davon gehört zum Typ, was ist eigen?
- Wie ist das Bauwerk gegliedert?
- Welche Maße hat es — Länge, Breite, Höhen?
- Wie liegt es zur Himmelsrichtung, und warum?

**Verweis auf Grundriss und Detailserie**, mit Dateinamen.

---

## 6 · Die freie Mitte

**Sie folgt dem Bauwerk.** Ihre Kapitel ergeben sich aus dem, was es hat.

**Die Mitte greift den Gebäudeführer auf und geht tiefer.** Dort stehen Material, Maße und
Aufbau; hier steht, woher, warum, wie im Einzelnen und was es bedeutet.

**Die Reihenfolge ist trotzdem fest in ihrer Logik:** von außen nach innen, vom Ganzen
zum Einzelnen, vom Gebäude zu seinen Außenanlagen.

| Bauwerk | Mögliche Kapitel der Mitte |
|---|---|
| **Kirche, Dom** | Hauptfassade · übrige Fassaden · Dach und Türme · Innenraum als Rundgang · Fenster · Ausstattung · Kreuzgang und Hof |
| **Schloss** | Anlage · Flügel · Türme · Tor und Einfahrt · Hof · Anbauten · Innenräume · Garten · Anleger |
| **Rathaus** | Fassade · Turm · Sitzungssaal · Amtsräume · Ratskeller |
| **Stadion, Halle** | Außenansicht · Zugänge und Kassen · Ränge · Spielfläche · Katakomben · Gastronomie |
| **Museum** | Fassade · Eingang · Rundgang durch die Säle · Depot · Café |

**Die Tabelle ist ein Beispiel, keine Vorgabe.**

### Regeln für die Mitte

**Ein eigenes Kapitel entsteht, wo ein Bauteil selbst ein Gegenstand ist.** Die Fenster
einer gotischen Kirche sind einer; die Fenster eines Rathauses nicht.

**Innenräume werden als Rundgang beschrieben**, in der Reihenfolge, in der man hindurchgeht.

**Bei Publikumsgebäuden gehört der Besucherweg dazu:** Zugänge, Kassen, Sitzreihen oder
Ränge, Gastronomie, Toiletten, wo man steht, wenn es voll ist.

**Bewohnte oder privat genutzte Teile** — eine Wohnung im Schloss, das Pfarrhaus am Dom —
folgen innerhalb ihres Kapitels den Regeln des **Leitfadens Hausbuch** für Räume, mit
Rundgang und möblierter Fassung.

**Ausstattung mit Herkunft.** Wer etwas geschaffen, gestiftet oder hierher gebracht hat,
gehört dazu, wo es bekannt ist.

---

## 7 · Nutzung heute

**Pflicht, vorletztes Kapitel.** Man betritt ein öffentliches Gebäude meistens, um etwas
darin zu tun.

**Umfang:** 1.400 bis 12.000 Zeichen.

**Pflichtfragen:**
- Wofür wird das Bauwerk heute genutzt — Gottesdienst, Museum, Verwaltung, Spielbetrieb,
  Veranstaltungen, Wohnen?
- Wann ist es offen, wann nicht?
- Wer arbeitet dort, und wer leitet es? **Verweis auf den Organisationsband**, falls es
  einen gibt.
- Welche Führungen, Termine, Feste gibt es? **Verweis auf das Terminregister.**
- Was ist öffentlich, was nicht?

**Nach dem Grundsatz ist es genutzt und offen.** Ein verschlossenes, leerstehendes
Baudenkmal ist die graue Variante und braucht einen Anlass.

---

## 8 · Der Bau in Etappen

**Pflicht, immer zuletzt.** Man sucht beim Nachschlagen den heutigen Zustand, nicht die
Chronologie.

**Umfang:** 2.500 bis 5.000 Zeichen.

**Form:** datierte Abschnitte, nach jedem Bruch ein Absatz **„Was das bedeutet"** — was man
heute davon sieht.

**Pflichtfragen:**
- Wann begonnen, von wem, womit finanziert?
- Welche Bauphasen, welche Stilwechsel?
- Welche Zerstörungen, Umbauten, Restaurierungen?
- Was ist von welcher Phase heute sichtbar?

**Gerahmte Lücken gehören hierher**, wenn es sie gibt — etwa ungeklärte Bauherren. Sie
stehen zusätzlich im Ausnahmenregister.

---

## 9 · Was nicht ins Bauwerksbuch gehört

| Nicht hier | Sondern |
|---|---|
| Maße, Wandverläufe, Möbelstellung im Einzelnen | Pläne |
| Personal und Struktur des Betreibers | Organisationsband |
| Termine im Einzelnen | Terminregister |
| die Bedeutung des Bauwerks für Ort oder Viertel | Gebietsband, Viertelband |
| reale Vorbilder | Vorbildband |
| Ereignisse aus Geschichten | Chronik |

---

## 9a · In der Weltdatenbank

**Was die Weltdatenbank aus dem Bauwerksbuch liest** (Leitfaden Worldbuilding, Abschnitt 3a;
Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Bauwerk** | Name und Nummer wie im Gebäudeführer | Fundstellen am Bauwerk |
| **Räume** | aus den Grundrissen (Leitfaden Pläne, 11a), Planordner wie der Name des Buchs; die Raumtabelle im Text führt dieselben Raumnamen | Räume mit Flächen; die Prüfung vergleicht Plan und Buch |
| **Maße** | Teilbereiche als `Vorhalle 19,2 × 9,1 m` | Maße der Teilbereiche |
| **Personen** | Personenzeile (Leitfaden Dokumenttypen, 1.2) | Personen mit Rolle und Bauwerk |
| **Öffnungszeiten** | ein Satz mit dem Namen des Orts vor der Zeit: Wochentage, Spanne, Zeitraum | Öffnungszeiten |

---

## 10 · Checkliste

- [ ] Hat der Kopf Bauwerksnummer, Grundriss mit Maßstab, Detailplantabelle, Maßkette und Steckbrief?
- [ ] Ergibt die Maßkette die Gesamtmaße?
- [ ] Steht der Gesamteindruck zuerst und kommt ohne Fachvokabular aus?
- [ ] Folgt die Mitte dem Bauwerk, von außen nach innen?
- [ ] Hat jedes Bauteil ein eigenes Kapitel, das selbst ein Gegenstand ist — und nur das?
- [ ] Sind die Innenräume als Rundgang beschrieben?
- [ ] Ist bei Publikumsgebäuden der Besucherweg beschrieben?
- [ ] Folgen bewohnte Teile den Regeln des Hausbuchs?
- [ ] Steht „Nutzung heute" als vorletztes Kapitel, mit Verweisen?
- [ ] Steht der Bau in Etappen zuletzt?
- [ ] Ist der Grundriss selbst entworfen und nicht vom Vorbild übernommen?
- [ ] Kommt kein Sichtbeton vor?
- [ ] Ist überall die prächtigere plausible Variante gewählt worden?
- [ ] Stehen Räume, Maße, Personen und Öffnungszeiten in der Form aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Das Bauwerksbuch ist fertig, wenn jedes Kapitel freigegeben ist, die Maßkette aufgeht,
Plan und Buch übereinstimmen, die Checkliste ganz erfüllt ist und die Selbstprüfung der
Weltdatenbank ohne Fehler läuft.
