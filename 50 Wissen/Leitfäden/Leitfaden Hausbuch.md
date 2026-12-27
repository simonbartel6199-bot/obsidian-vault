# Leitfaden Hausbuch

**Zweck dieses Dokuments:** festlegen, wie ein Hausbuch und ein Wohnungsbuch aufgebaut
sind, wie tief jedes Kapitel geht und wie Text, Pläne und Profile zusammenpassen.

**Gegenstand:** das eigene Buch über ein Wohnhaus mit Grundstück (Teil A) oder über eine
Wohnung in einem fremden Gebäude (Teil B). Wann ein Gebäude ein eigenes Buch bekommt,
steht im **Leitfaden Dokumenttypen, Abschnitt 6**.

**Er regelt nicht:** öffentliche Bauwerke (Leitfaden Bauwerksbuch), Gebäude von
Organisationen (Leitfaden Dienstgebäudebuch), das Verzeichnis aller Bauwerke (Leitfaden
Gebäudeführer) und die Zeichnung selbst (Leitfaden Pläne).

**Bei Widerspruch zwischen Text und Plan gilt der Plan.**

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden, Teil A für ein Haus, Teil B für eine Wohnung; Leitfaden Dokumenttypen, Abschnitt 6 (wann ein eigenes Buch); die Vollprofile der Bewohner; Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `ding "<Adresse>"`, `wer "<Bewohner>"`, Formen mit `formen "Hausbuch"`; dazu Gebäudeführer, Gebietsband und Vorbildband |
| **3 · Plan zuerst** | Lageplan und Grundrisse entstehen vor oder mit dem Text (Leitfaden Pläne); möblierte Fassungen und Gartenzeichnung gehören dazu |
| **4 · Schreiben** | Kapitel für Kapitel nach dem Aufbau (Abschnitt 2 oder 10), Räume im Rundgang, jeder Gegenstand am möblierten Plan geprüft; Maße und Flächen auf Plausibilität rechnen; Stil, Bauweise und Epoche recherchieren, nie aus dem Gedächtnis; als Entwurf direkt ins Buch und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | Grundriss-Skript mit `--pruefen` ohne Befund, `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler und ohne Abweichung zwischen Plan und Buch, Checkliste (Abschnitt 18) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Räume, Einrichtung, Garten, Nebengebäude, Kanon-Grundsatz, Eigenheit des Hauses; Produkte nur, wo der Auftraggeber eines benannt hat |
| **Der Auftraggeber entscheidet** | die Freigabe jedes Kapitels; jedes konkrete Produkt; jeden Widerspruch zu Plan, Vollprofil oder Kanon |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Häuser heißt das:** Die alte Substanz ist erhalten, Sanierungen sind sorgfältig,
die Fassade ist gepflegt, der Garten angelegt. Wo modernisiert wurde, sieht man es an
Ausstattung und Einrichtung, nicht am Baukörper. Material und Handwerk statt Zweckbau.

**Sichtbeton kommt nicht vor.** Weder außen noch innen, weder als Stil noch als Rest
einer Sanierung.

**Im Zweifel die schönere Variante.**

**Fachliche Richtigkeit bleibt:** Maße, Durchgänge, Statik und Erschließung funktionieren
wie in der Wirklichkeit.

**Reibung ist erlaubt, wenn sie einen Grund hat:** ein Raum darf eng sein, eine Treppe
steil, ein Keller feucht.

---

## 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Pläne** — Lageplan, Grundrisse, möblierte Fassungen, Garten | alles Räumliche; sie entstehen **vor oder mit** dem Text |
| **Vollprofile der Bewohner** | wer hier wohnt, Ausstattung, Gewohnheiten |
| **Gebietsband** | Lage, Nachbarschaft, ortstypische Bauweise |
| **Gebäudeführer** | ob das Haus dort schon mit Eintrag und Stufe steht |
| **Vorbildband** | das reale Vorbild für Bauart und Anmutung |

**Der Plan entsteht vor oder mit dem Text, nicht danach.** Wer Räume beschreibt, bevor
sie gezeichnet sind, beschreibt etwas, das sich beim Zeichnen als unmöglich
herausstellt.

---

# Teil A · Hausbuch

## 2 · Umfang und Aufbau

**Richtwert: 15.000 bis 45.000 Zeichen**, gezählt mit Leerzeichen, ohne Überschriften.
Häuser mit vielen Räumen wie Villen und Höfe liegen darüber. Die Räume machen etwa die
Hälfte aus; ihr Umfang folgt der Zahl der Räume, nicht der Hausgröße.

**Die Spannen sind Richtwerte, keine Vorgabe.** Ein Kapitel, das seine Pflichtfragen
beantwortet, ist vollständig, auch wenn es darunter bleibt; es wird nicht gestreckt.

| # | Teil | Umfang in Zeichen | |
|---|---|---|---|
| — | **Kopf** — Steckbrief, Kanon-Grundsatz | 1.800–3.000 | Steckbrief Pflicht, Grundsatz optional |
| 1 | **Grundstück** | 1.500–4.700 | Pflicht |
| 2 | **Architektur** | 1.800–5.300 | Pflicht |
| 3 | **Grundriss und Flächenübersicht** | 1.800–7.000 | Pflicht |
| 4 | **Räume im Detail** | je Raum von einem Satz bis rund 2.500 | Pflicht |
| 5 | **Terrasse und Garten** | 1.500–7.200 | Pflicht |
| — | **Eigenheit des Hauses** | 250–700 | optional |

---

## 3 · Der Kopf

### Steckbrief — Pflicht, als Tabelle

| Feld | |
|---|---|
| **Lage** — Straße, Teilgebiet | Pflicht |
| **Wohnfläche** | Pflicht |
| **Geschosse** | Pflicht |
| **Zimmerzahl** | Pflicht |
| **Grundstücksfläche** | Pflicht |
| **Baujahr** | Pflicht |
| **Stil** | Pflicht |
| **Bewohner** | Pflicht |
| **Eigentum oder Miete** | Pflicht |

### Kanon-Grundsatz — optional

**Ein Satz, der festlegt, was an diesem Gebäude unantastbar ist.**

> **Kanon-Grundsatz:** Die Modernität des Hauses zeigt sich ausschließlich in Ausstattung
> und Einrichtung, nie am Baukörper selbst — die historische Bausubstanz bleibt
> unangetastet.

**Er schützt das Haus vor späteren Änderungen**, die gut gemeint sind und den Charakter
zerstören — eine Glasfront, ein Flachdachanbau, eine verputzte Backsteinfassade.

---

## 4 · Kapitel 1 · Grundstück

**Zweck: was wo liegt.**

**Etiketten in fester Reihenfolge:**

| Etikett | Inhalt |
|---|---|
| **Lage** | Straße, Stellung im Teilgebiet, Nachbarn, Besonderheit der Lage |
| **Zuschnitt** | Form, Maße, Grenzen nach Himmelsrichtung |
| **Vorgarten** | Zufahrt, Einfriedung, Weg zur Tür |
| **Nebengebäude** | Garage, Carport, Schuppen, Werkstatt — mit Stellplätzen |
| **Rückwärtiger Bereich** | Lage von Terrasse, Rasen, Pavillon, Beeten — **nur wo, nicht wie** |
| **Besonderheiten** | Steg, Zugang zum Wasser, Wegerecht, alter Baum |

**Das Grundstück sagt, was wo liegt. Wie es dort aussieht und wie man es nutzt, steht in
Kapitel 5.**

**Verweis auf den Lageplan**, mit Dateinamen.

---

## 5 · Kapitel 2 · Architektur

**Zweck: wie das Haus gebaut ist** — von außen nach innen, von unten nach oben.

| Etikett | Inhalt | |
|---|---|---|
| **Baukörper** | Grundform, Geschosse, Stellung zur Straße | Pflicht |
| **Fassade** | Material, Farbe, Gliederung | Pflicht |
| **Eingang** | Lage, Tür, Vordach, Stufen | Pflicht |
| **Fenster und Türen** | Form, Material, Besonderheiten | Pflicht |
| **Dach** | Form, Deckung, Gauben, Schornstein | Pflicht |
| **Anbauten** | Erker, Wintergarten, Garage am Haus | wo vorhanden |
| **Zustand** | gepflegt, saniert, sichtbare Spuren | Pflicht |
| **Baugeschichte** | Anbau, Aufstockung, Umnutzung | optional |

**Der Eingang gehört hierher**, weil hier das Haus gebaut wird — nicht zum Grundstück.

**Die Baugeschichte nur bei echten baulichen Veränderungen.** Ausgetauschte Fenster, eine
neue Tür oder neue Ziegel rechtfertigen das Etikett nicht; ein Anbau, eine Aufstockung
oder eine Umnutzung schon.

---

## 6 · Kapitel 3 · Grundriss und Flächenübersicht

**Drei Teile:**

### Flächentabelle je Geschoss

| Raum | Fläche | Himmelsrichtung |
|---|---|---|

- **Die Himmelsrichtung ist Pflichtspalte** — wohin die Fenster zeigen
- **Nebenflächen stehen in derselben Tabelle**, mit eigener Zwischensumme: Abstellflächen
  unter der Dachschräge, Keller, Dachboden. Sie zählen nicht zur Wohnfläche.
- **Die Flächen folgen aus dem Plan** und stimmen mit ihm überein

### Erschließung

**Welcher Raum wird von welchem aus erreicht** — Flure, Treppen, Durchgangszimmer.

**Durchgangszimmer werden ausdrücklich benannt.** Wer durch einen Raum muss, um in einen
anderen zu kommen, verändert, wie dieser Raum genutzt wird.

**Die Erschließung wird am Plan geprüft, bevor sie geschrieben wird.** Sie ist der Teil,
der zwischen Text und Zeichnung am ehesten auseinanderläuft.

### Verweis auf die Pläne

**Unmöbliert und möbliert, je Geschoss, mit Dateinamen.**

---

## 7 · Kapitel 4 · Räume im Detail

**Gliederung nach Geschoss, darin in der Reihenfolge des Rundgangs** — vom Eingang aus,
so wie man durch das Haus geht, nicht wie in der Tabelle.

### Je Raum

- **Raumname und Fläche** fett als Einstieg, die Fläche wie in der Tabelle
- **Fenster** mit Himmelsrichtung, **Türen** mit Ziel
- **Einrichtung** in der Reihenfolge, in der man sie beim Hereinkommen sieht
- **Wer den Raum wofür nutzt**

**Umfang je Raum nach seiner Einrichtung:** Ein leeres Treppenhaus bekommt eine Zeile,
ein Gäste-WC mit auffälliger Ausstattung einen Absatz, ein Wohnzimmer mit Geschichte
rund 2.500 Zeichen.

**Die Beschreibung passt zur möblierten Fassung.** Wer einen Gegenstand aufstellt, prüft
am Plan, ob dort Platz ist — unter einer Dachschräge steht kein Schrank, vor einer Tür
kein Regal.

### Gegenstände mit Modellangabe

**Sie stehen hier, wenn ein konkretes Produkt benannt wurde**, als eigene fette Zeile im
Raum. Wurde keines benannt, steht der Gegenstand ohne Modell.

**Persönliche Gegenstände stehen in beiden Büchern** — im Vollprofil der Person und hier.
**Das ist keine Doppelung, sondern zwei Ausschnitte:** Das Profil sagt, wem der
Gegenstand gehört und was er bedeutet; das Hausbuch sagt, **wo er steht**.

---

## 8 · Kapitel 5 · Terrasse und Garten

**Zweck: wie es draußen aussieht und wie man es nutzt.**

**Pflichtfragen:**
- Wie sind Terrasse und Sitzplätze möbliert?
- Was wächst wo — Rasen, Beete, Bäume, Hecken?
- Welche Nebengebäude stehen im Garten, und wozu?
- Wer kümmert sich um was?
- Wie wird der Garten über das Jahr genutzt?

**Die möblierte Gartenzeichnung ist Pflicht** — mit Verweis und Dateinamen.

**Der Garten ist angelegt und gepflegt**, nicht verwildert oder zugepflastert.

---

## 9 · Die Eigenheit des Hauses — optional

**Am Schluss, wenn es sie gibt:** ein Gegenstand, eine wiederkehrende Absurdität, etwas,
das die Bewohner erzählen.

**Nicht erfinden, um das Schema zu füllen.** Ein Haus ohne Eigenheit bekommt keinen
Abschnitt.

---

# Teil B · Wohnungsbuch

## 10 · Umfang und Aufbau

**Richtwert: 8.000 bis 20.000 Zeichen.**

**Eine Wohnung hat keine eigene Architektur.** Sie erbt sie vom Haus, und ihr Zuschnitt
folgt der Lage darin.

| # | Teil | Umfang in Zeichen | |
|---|---|---|---|
| — | **Kopf** — Steckbrief, Kanon-Grundsatz | 1.200–2.500 | Steckbrief Pflicht, Grundsatz optional |
| 1 | **Das Gebäude** | 500–1.500 | Pflicht |
| 2 | **Lage im Haus** | 800–2.500 | Pflicht |
| 3 | **Grundriss und Raumaufteilung** | 1.200–2.500 | Pflicht |
| 4 | **Räume im Detail** | je Raum von einem Satz bis rund 2.500 | Pflicht |
| 5 | **Gemeinschaftsflächen** | 1.500–4.000 | optional |
| — | **Eigenheit der Wohnung** | 250–700 | optional |

---

## 11 · Der Kopf

| Feld | |
|---|---|
| **Lage** — Straße, Teilgebiet | Pflicht |
| **Wohnfläche** | Pflicht |
| **Geschoss der Wohnung** | Pflicht |
| **Geschosse innerhalb der Wohnung** | optional — bei Maisonetten und Wohnungen über mehrere Ebenen |
| **Zimmerzahl** | Pflicht |
| **Baujahr des Hauses** | Pflicht |
| **Stil der Innenarchitektur** | optional — wenn sie selbst etwas erzählt, etwa Stuck, Dielen und hohe Decken in einem Gründerzeitbau |
| **Bewohner** | Pflicht |
| **Eigentum oder Miete** | Pflicht |

---

## 12 · Kapitel 1 · Das Gebäude

**Zwei bis drei Sätze**, mit **Verweis auf das Hausbuch** und dessen Pläne, falls es eines
gibt; sonst Bauart, Baujahr und Anmutung knapp.

**Was aus dem Haus kommt, wird nicht wiederholt**, sondern verlinkt: Fassade, Dach,
Bauzeit, Treppenhaus.

---

## 13 · Kapitel 2 · Lage im Haus

**Pflichtfragen:**
- In welchem Geschoss, auf welcher Seite, mit welcher Himmelsrichtung?
- Wie kommt man hin — Eingang, Treppenhaus, Aufzug?
- Wer wohnt darüber, darunter, nebenan?
- **Was gehört der Wohnung im Haus?** Kellerabteil, Dachbodenabteil, Stellplatz — je ein
  Satz, wo es liegt und was darin ist
- **Was teilt man mit allen?** Hof, Garten, Waschküche, Fahrradkeller — knapp

---

## 14 · Kapitel 3 · Grundriss und Raumaufteilung

**Wie im Hausbuch:** Flächentabelle mit Himmelsrichtung, Nebenflächen mit eigener
Zwischensumme, Erschließung mit ausdrücklich benannten Durchgangszimmern, Verweis auf die
Pläne unmöbliert und möbliert.

---

## 15 · Kapitel 4 · Räume im Detail

**Wie im Hausbuch**, mit Rundgang vom Wohnungseingang aus.

**Balkon, Loggia und Dachterrasse stehen hier**, als eigener Absatz wie ein Raum — mit
Fläche, Himmelsrichtung und Möblierung, und in der möblierten Fassung eingezeichnet. **Was
man allein nutzt, ist Teil der Wohnung.**

---

## 16 · Kapitel 5 · Gemeinschaftsflächen — optional

**Nur wenn Hof, Garten, Waschküche oder Dachterrasse tatsächlich genutzt werden und
Szenen tragen.** Sonst genügt der knappe Satz in Kapitel 2.

**Pflichtfragen, wenn das Kapitel entsteht:** Wie sieht die Fläche aus? Wer nutzt sie,
wann? Welche Regeln gibt es, geschrieben oder ungeschrieben? Wer kümmert sich?

**Die Regel dahinter:** Was man allein nutzt, ist Teil der Wohnung. Was man teilt, ist
Teil des Hauses — und bekommt nur dann mehr Platz, wenn dort etwas passiert.

---

## 17 · Was nicht ins Haus- oder Wohnungsbuch gehört

| Nicht hier | Sondern |
|---|---|
| Maße, Wandverläufe, Möbelstellung im Einzelnen | Pläne |
| wem ein Gegenstand gehört und was er bedeutet | Vollprofil |
| Geschichte und Innenleben der Bewohner | Vollprofil, Kurzprofil |
| reale Vorbilder | Vorbildband |
| Nachbarschaft über das Haus hinaus | Gebietsband, örtliches Netz |
| Ereignisse aus Geschichten | Chronik |

---

## 17a · In der Weltdatenbank

**Was die Weltdatenbank aus Haus- und Wohnungsbuch liest** (Leitfaden Worldbuilding,
Abschnitt 3a; Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Haus** | Überschrift `# Hausbuch <Adresse oder Name>` bzw. `# Wohnungsbuch …`; vor einem Komma steht der Name, unter dem das Haus in der Datenbank geführt wird | Haus, in dem die Räume liegen |
| **Flächen** | Flächentabelle in Kapitel 3, erste Spalte der Raum, zweite die Fläche als `11,2 m²` | Räume mit Fläche |
| **Räume** | in Kapitel 4 je Raum ein Absatz, beginnend mit `**Raum, 12,0 m².**`; zwei gleiche Räume als `**Abseite Nord und Abseite Süd, je 6,0 m².**`; Geschosse als `### Geschoss` | Räume mit Fläche, Geschoss und Beschreibung |
| **Einrichtung** | Möbel und Stücke, die zählen, fett im Raumabsatz | Einrichtung je Raum |
| **Plan** | Grundriss in `Plaene/<Name des Buchs>/`, Raumnamen wie im Buch (Leitfaden Pläne, 11a) | Abgleich Plan und Buch: Räume und Flächen |
| **Bewohner** | Personenzeile; der Wohnort als Adresse des Hauses | wohnt in |

**Bei Widerspruch gilt der Plan.** Die Prüfung der Pläne meldet Räume, die nur im Plan
oder nur im Buch stehen, und Flächen, die abweichen.

---

## 18 · Checkliste

- [ ] Ist der Steckbrief eine Tabelle mit allen Pflichtfeldern?
- [ ] Sagt das Grundstück, was wo liegt, und der Garten, wie es aussieht?
- [ ] Steht der Eingang in der Architektur?
- [ ] Steht Baugeschichte nur bei echten baulichen Veränderungen?
- [ ] Hat die Flächentabelle die Spalte Himmelsrichtung?
- [ ] Sind Nebenflächen getrennt summiert?
- [ ] Stimmen die Flächen mit dem Plan überein?
- [ ] Ist die Erschließung am Plan geprüft, mit benannten Durchgangszimmern?
- [ ] Folgen die Räume dem Rundgang?
- [ ] Passt jeder beschriebene Gegenstand in die möblierte Fassung?
- [ ] Stehen Modelle nur dort, wo ein Produkt benannt wurde?
- [ ] Gibt es die möblierte Gartenzeichnung?
- [ ] Verweist das Wohnungsbuch auf das Hausbuch, statt es zu wiederholen?
- [ ] Stehen Balkone bei den Räumen, Kellerabteile in der Lage im Haus?
- [ ] Kommt kein Sichtbeton vor?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Beginnt jeder Raum in Kapitel 4 mit `**Raum, Fläche.**`, und heißt er wie im Plan?
- [ ] Ist die Datenbank neu gebaut, und meldet die Prüfung der Pläne keine Abweichung?

---

## Fertig

Das Haus- oder Wohnungsbuch ist fertig, wenn jedes Kapitel freigegeben ist, Plan und
Buch bei Räumen und Flächen übereinstimmen, die möblierten Fassungen ohne Befund geprüft
sind, die Checkliste ganz erfüllt ist und die Selbstprüfung der Weltdatenbank ohne
Fehler läuft.
