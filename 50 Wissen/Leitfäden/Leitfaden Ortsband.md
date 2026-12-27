# Leitfaden Ortsband

**Zweck dieses Dokuments:** festlegen, wie tief jedes Kapitel eines Ortsbands geht, was
darin zwingend beantwortet sein muss und wie ein fertiger Absatz aussieht — und die
wiederkehrenden Muster so explizit machen, dass sie sich auf jeden neuen Ort und jede
neue Stadt übertragen lassen, ohne von vorne erfunden zu werden.

**Gegenstand:** der Band über einen Ort — Stadt, Dorf, Insel, Hafen, Siedlung — innerhalb
einer übergeordneten Einheit, und die **Stadt als oberste Ebene**. Kapitelfolge und Abgrenzung zu anderen Dokumenttypen stehen im
**Leitfaden Dokumenttypen, Abschnitt 3**.

**Er regelt nicht:** das Viertel einer Stadt (Leitfaden Viertelband), Gebäude und
Organisationen (eigene Leitfäden), Personen (Leitfaden Personen) und die Pläne
(Leitfaden Pläne).

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitt 3 (Kapitelfolge, Abgrenzung zu anderen Typen); Leitfaden Personen, Teil A (Personenzeile, Aufhänger); Regelbuch, Abschnitte 2 und 3 (vor dem Schreiben, Ablauf je Kapitel) |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `ding "<Ort>"`, `suche "<Ort>"`, Zahlen mit `zahl "<Wort>"`, Entfernungen mit `entfernung "<A>" "<B>"`, Formen mit `formen "Ortsband"`; dazu die Quellen aus Abschnitt 1 |
| **3 · Grundsatzentscheidungen vorlegen** | Größe, Politik und Ergänzungsdokumente (Teil A) als Vorschlag; ohne Einwohner, Fläche, Lage, Gliederung und Teil A beginnt kein Ortsband (Abschnitt 1) |
| **4 · Plan mitführen** | der Ortsplan entsteht parallel (Leitfaden Pläne); was der Plan nicht hergibt, steht nicht im Text |
| **5 · Schreiben** | Kapitel für Kapitel nach der Kapitelfolge (Abschnitt 2), je Kapitel Zweck, Umfang und Pflichtfragen, dazu die laufenden Regeln (Abschnitt 13); jedes Kapitel als Entwurf direkt in den Band und vollständig im Chat, Vermerk bis zur Freigabe |
| **6 · Abschließen** | Register nachziehen (Regelbuch 3.5), `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 14) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | alles Neue: Kapitelinhalte, Namen, Personen, Zahlen, die noch in keinem Register stehen; die Grundsatzentscheidungen aus Teil A; Auslagerungen in eigene Dokumente; neue Labels |
| **Der Auftraggeber entscheidet** | die Freigabe jedes Kapitels; Größe, Politik und Ergänzungsdokumente (Teil A), auch „dazwischen“ je Thema; ob Hersteller und Modell eines Fahrzeugs im Kanon stehen; jeden Widerspruch zum Kanon; jede schönere Variante, die bestehenden Kanon ändert; neue Labels in diesem Leitfaden |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Ortsbände heißt das:** Der Altbau wurde saniert statt abgerissen, die Bahnstrecke
wurde nie stillgelegt, der Platz wurde begrünt statt zugeparkt, das Handwerk gibt es
noch, die Fassade ist gestrichen, das Rathaus hat seinen Turm behalten. Die Erdgeschosse
sind belebt, die Betriebe in zweiter Generation, junge Leute bleiben oder kommen zurück.

**Im Zweifel die schönere Variante.**

**Fachliche Richtigkeit bleibt:** Normen, Technik, Abläufe und Fachsprache werden
korrekt abgebildet.

---

## Teil A · Grundsatzentscheidungen

**Einmal je Ort treffen, dann im Band oder im Hub der Welt festhalten.**

### A 1 · Die Größenentscheidung

**Bevor die Kapitelfolge feststeht, wird entschieden, welche Themen im Band bleiben
und welche eigene Dokumente bekommen.**

| Ort (Richtwerte, je Projekt anpassbar) | Was im Band bleibt |
|---|---|
| **kleiner Ort** — bis etwa 5.000–8.000 Einwohner, zusammenhängender Kern ohne eigenständige Viertel | Stadtleben, Menschen und Gesellschaft als eigene Kapitel |
| **dazwischen** | Einzelentscheidung je Thema |
| **Stadt** — ab etwa 15.000–20.000 Einwohnern **oder** mehr als zwei bis drei eigenständige Viertel mit eigenem Charakter | Stadtleben, Menschen und Gesellschaftsebenen in eigenen Dokumenten, im Band Zusammenfassung mit Verweis |

**Die Einwohnerzahl ist nur der erste Anhaltspunkt.** Was tatsächlich entscheidet, sind
die Zahl der Teilgebiete, die Zahl eigener Einrichtungen und die Rolle des Orts in den
Geschichten (Abschnitt 2).

**Die Menschen wandern früher als der Rest:** sobald die Personenliste zweistellig wird,
unabhängig von der Ortsgröße (Leitfaden Personen, P 1).

### A 2 · Die Politik als Sonderfall

**Ob das politische Kapitel ausgelagert wird, hängt nicht an der Einwohnerzahl, sondern
an der Zahl der gleichzeitig laufenden Konfliktachsen zwischen benannten Akteuren.**

- **Bis zwei, drei klar benennbare Achsen** — ein Dorf hat selten mehr — reicht das
  Abschlusskapitel im Band.
- **Mehr, oder brauchen die Achsen eigene Diagramme oder mehrseitige Tabellen** —
  eigener Politikband, nach dem Muster der Beziehungsnetze.

### A 3 · Ergänzungsdokumente — die allgemeine Faustregel

**Ein Thema bekommt ein eigenes Dokument, wenn es**
- eigene, wiederkehrende Personal- oder Objektlisten hat,
- regelmäßig für sich nachgeschlagen wird, oder
- so ausführlich ist, dass es den Band sprengen würde.

**Im Band bleibt dann eine kompakte Zusammenfassung mit ausdrücklichem Verweis.**
Auslagerung nimmt dem Band die Ausführung, nie den Wert (Abschnitt 3).

---

## 1 · Vor dem Schreiben

**Zu lesen, bevor die erste Zeile entsteht:**

| Quelle | Wofür |
|---|---|
| **Überblicksband der übergeordneten Ebene** | Naturraum, Geschichte, Verwaltungsrahmen |
| **Ortsraster** | Größe, Rolle und Verbindungen dieses Orts im Gefüge |
| **Ortsplan**, sofern gezeichnet | Gliederung, Straßenverlauf, Lage der Einrichtungen |
| **Namensregister** | vor jeder Personennennung |
| **Zahlenregister** | Einwohner, Entfernungen, Summen der Ebene |
| **Vorbildband** | das reale Vorbild für Bauweise und Ortsbild |
| **Bände der Nachbarorte** | Entfernungen, gemeinsame Einrichtungen, Rivalitäten |

**Was vorher feststehen muss:** Einwohnerzahl, Fläche, Lage, die Gliederung in
Teilgebiete und die Frage, was dieser Ort im Gefüge der Ebene ist — dazu die
Grundsatzentscheidungen aus Teil A. Ohne diese Angaben beginnt kein Ortsband.

**Der Plan entsteht parallel, nicht danach.** Wer die Gliederung beschreibt, bevor sie
gezeichnet ist, beschreibt etwas, das sich beim Zeichnen als unmöglich herausstellt.

---

## 2 · Umfang des ganzen Bandes

Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften.

| Ortsgröße | Richtwert |
|---|---|
| **kleiner Ort ohne eigene Viertel** | 20.000 bis 35.000 Zeichen |
| **Ort mit mehreren Teilgebieten oder Sonderthema** | 35.000 bis 55.000 Zeichen |
| **Hauptort mit Vierteln und eigener Verwaltung** | 55.000 bis 90.000 Zeichen |

**Die Spannen sind Richtwerte, keine Vorgabe.** Ein Kapitel, das seine Pflichtfragen beantwortet,
ist vollständig, auch wenn es unter der Untergrenze bleibt. Es wird nicht gestreckt, um sie
zu erreichen.

**Was den Umfang treibt**, ist nicht die Einwohnerzahl, sondern die Zahl der
Teilgebiete, die Zahl eigener Einrichtungen und die Rolle des Orts in den Geschichten.

**Ein Ort, in dem viel spielt, darf die Spanne überschreiten.** Ein Ort, der nur genannt
wird, bleibt darunter — dann prüfen, ob er statt eines Bandes ein Kapitel im
Überblicksband sein sollte.

### Die Kapitelfolge

**Vom Großen ins Kleine, dann ins Verknüpfte.**

| Kleiner Ort | Hauptort und Stadt |
|---|---|
| 1 · Überblick | Überblick |
| 2 · Geschichte | Geschichte |
| 3 · Struktur | Struktur |
| 4 · Infrastruktur und Versorgung | Infrastruktur und Versorgung |
| | Das Zentrum, falls es einen symbolischen Kern gibt |
| | Je Viertel, solange kein eigener Viertelband |
| | Umland |
| | Ortsweite Einrichtungen |
| 5 · Gefahrenabwehr | Gefahrenabwehr |
| 6 · Wovon man lebt | Wovon man lebt |
| 7 · Menschen | Menschen — meist nur Tabelle mit Verweis |
| | Textur |
| | Gesellschaftsebenen |
| 8 · Beziehungen zur übergeordneten Ebene | Beziehungen zur übergeordneten Ebene — entfällt bei der Stadt als oberster Ebene |
| | Politisches Geflecht — als Abschluss, oder Verweis auf den Politikband (A 2) |

**Die Zusatzkapitel des Hauptorts** stehen mit Umfang und Pflichtfrage in Abschnitt 11.

---

## 3 · Kapitel 1 · Überblick

**Zweck:** die Fakten, die man beim Nachschlagen zuerst sucht, und der Ort in wenigen
Sätzen.

**Umfang:** 1.700 bis 2.500 Zeichen im kleinen Ort, bis 5.000 im Hauptort.

**Der Steckbrief ist der Ankerpunkt des Bandes.** Eine kompakte Faktentabelle am Anfang,
auf die spätere Absätze verweisen, ohne die Zahlen zu wiederholen. Dasselbe gilt im
Kleinen für Kapitel, die eigene Kennzahlen haben — dort steht ein eigener kleiner
Steckbrief am Kapitelanfang.

### Die Felder des Steckbriefs

**P** Pflicht · **o** optional · **—** entfällt

| Feld | Kleiner Ort | Hauptort | Stadt als oberste Ebene |
|---|---|---|---|
| **Einwohner** | P | P | P |
| **Fläche** | P | P | P |
| **Lage** — im Naturraum, zur Ebene | P | P | P |
| **Grenzen** — woran das Gebiet endet | — | — | P |
| **Entfernungen mit Zweckspalte** | P | P | P |
| **Erste Erwähnung oder Gründung** | P | P | P |
| **Bauzeit** | o | o | P |
| **Gliederung** — Teilgebiete in einem Satz | P | P | P |
| **Anbindung** — Bahn, Straße, Fähre, Bus mit Takt | P | P | P |
| **Zuständigkeiten** — Verwaltung, Versorgung, Notfall | P | o | P |
| **Prägung in einem Satz** | P | P | P |
| **Dichte** | o | o | P |
| **Durchschnittsalter** | o | o | P |
| **Höhe über dem Meer** | o | o | P |
| **Anlageform** — Rundling, Raster, Grachtenort | o | o | P |
| **Wappen** | — | P | P |
| **Namensdeutung** | o | P | P |

**Das Wappen gehört zu diesem Band** und liegt als eigene Datei daneben. Es folgt den
Regeln der Heraldik, nicht denen des Leitfadens Pläne.

**In der Stadt als oberster Ebene ist alles Pflicht**, weil über ihr nichts steht, worauf
sie verweisen könnte. Was hier fehlt, fehlt der ganzen Welt. Die Felder des Viertelbands
stehen im **Leitfaden Viertelband**.

### Die Entfernungstabelle

**Immer mit Zweckspalte.** Nicht „wie weit ist es", sondern **wofür man dorthin fährt**:

| Ort | Entfernung | Wofür |
|---|---|---|
| Nachbarort | 14,5 km | Supermarkt, Bäcker, Ärzte, Apotheke |
| Hauptort | 17,9 km | Klinikum, weiterführende Schule |

**Sie kostet bei einem Vorort zwei Wörter und rettet bei einem abgelegenen Ort die halbe
Szene.**

### Auslagerung in der Stadt

**Auslagerung nimmt dem Steckbrief die Ausführung, nie den Wert.**

| Feld | Wandert bei Bedarf in | Im Steckbrief bleibt |
|---|---|---|
| Gliederung | die Viertelbände | Zahl und Namen der Viertel |
| Zuständigkeiten | Organisationsbände | wer zuständig ist, mit Verweis |
| Anbindung | Themenband Verkehr | Anschlussarten und Takt in Stichworten |
| Dichte, Durchschnittsalter | Gesellschaftsebenen | die Zahl |
| Erste Erwähnung, Bauzeit | Geschichtskapitel oder eigener Band | Jahr oder Zeitraum |

### Die Prägung in einem Satz

**Sie steht fett und allein** und ist der Satz, aus dem sich der Rest des Bandes erklärt:
Nähe zur größeren Stadt, Lage am Wasser, eine Industrie, eine Abgeschiedenheit.

**Musterabsatz:**

> **Die Nähe zur Kreisstadt ist die entscheidende Tatsache über diesen Ort.**
>
> **Was das bedeutet:** Bahn und Landstraße machen ihn zum Pendlerort — und zugleich
> nicht zur Schlafstadt. Wer hier wohnt, arbeitet meist drüben und kommt abends zurück;
> der alte Kern hat sein eigenes Leben behalten, weil dieselben Leute abends dort sind.

**Häufige Fehler:** Zahlen doppeln sich später im Band · die Prägung fehlt und der Ort
bleibt austauschbar · Entfernungen ohne Zweck oder ohne Bezugspunkt.

---

## 4 · Kapitel 2 · Geschichte

**Zweck:** warum der Ort da ist, wo er ist, und warum er so aussieht.

**Umfang:** 3.000 bis 4.500 Zeichen im kleinen Ort, bis 7.000 im Hauptort und in der Stadt.
**Was ihn treibt, ist die Zahl der Brüche**, nicht das Alter des Orts.

**Als eigenes Kapitel nur bei eigener Gründungs- oder Sondergeschichte** — planmäßige
Anlage, Katastrophe, Zuwanderung, Konfessionswechsel. Sonst zwei bis drei Sätze im
Überblick.

**Form:** datierte Abschnitte in zeitlicher Folge, das Jahr in der Zwischenüberschrift,
wenn es eines gibt. Keine Jahreszahlentabelle, kein durchlaufender Fließtext über
mehrere Epochen.

> ### 1683 — Der Brand
> ### 1687 — Die Gründung
> ### 19. Jahrhundert

**Nach jedem Bruch folgt ein Absatz „Was das bedeutet"**, der beantwortet: Was sieht man
heute noch davon? Ein Straßenverlauf, ein Gebäude, ein Name, eine Gewohnheit.

**Pflichtfragen:**
- Warum ist der Ort genau hier entstanden?
- Welche Brüche gab es, mit Jahr?
- Was ist von jedem Bruch heute noch sichtbar?

**Optional, wenn es sie gibt:** die Erzählung des Orts über sich selbst — die Version, die
die Leute im Kopf haben, auch wenn sie so nicht stimmt. **Für Szenen ist sie oft
wertvoller als die Aktenlage**, weil die Figuren die falsche Version erzählen.

---

## 5 · Kapitel 3 · Struktur

**Zweck:** wie der Ort räumlich gebaut ist.

**Umfang:** 3.000 bis 4.000 Zeichen für den Kern, je weiterem Teilgebiet 3.500 bis 6.500 Zeichen.

**Die sieben Gegenstände des Kapitels:**

| Gegenstand | Beantwortet |
|---|---|
| **Grundfigur** | Welche Form hat der Ort im Grundriss, und warum diese? |
| **Topografie** | Höhen, Gefälle, Wasser |
| **Bebauung** | Material, Stellung, Höhe, Alter der Häuser |
| **Erschließung** | Straßen, **Belag**, **Beleuchtung** |
| **Gliederung** | die Teilgebiete im Überblick |
| **Ränder** | woran der Ort aufhört, was die Grenze markiert |
| **Wer hier wohnt** | **nur im kleinen Ort** — im Hauptort steht es in den Gesellschaftsebenen |

**Belag und Beleuchtung sind Pflicht.** Sie kosten je einen Satz und entscheiden, ob eine
Szene bei Nacht oder Regen geschrieben werden kann, ohne dass jemand raten muss. **In
Städten mit eigenen Viertelbänden wandern sie dorthin**, weil sie sich je Viertel
unterscheiden.

**Der Vergleich macht das Kapitel.** Teilgebiete werden nicht nacheinander beschrieben,
sondern gegeneinander.

**Musterabsatz:**

> **Im alten Kern wohnt man an der Straße, im Außenteil an einer Gasse.** Dort stehen
> die Häuser dicht gereiht, Giebel an Giebel, mit vorgebauten Erkern, aus denen man
> sieht, wer vorbeigeht — und das ist ihr Zweck. Hier stehen sie einzeln in Gärten,
> größer und jünger, kein Fachwerk mehr, sondern Backstein.

**Häufige Fehler:** Architektur ohne Material und Höhe · Straßennamen ohne Verlauf ·
Beschreibungen, die der Plan nicht hergibt · Teilgebiete, die sich nicht unterscheiden.

---

## 6 · Kapitel 4 · Infrastruktur und Versorgung

**Zweck:** was der Ort selbst hat und wofür man wegfahren muss.

**Umfang:** 3.300 bis 4.500 Zeichen.

| Gegenstand | Kleiner Ort | Hauptort und Stadt |
|---|---|---|
| Verkehr mit Takt und Fahrzeit | hier | hier |
| Bildung, Gesundheit, Handel, Verwaltung | hier, knapp | in den ortsweiten Einrichtungen oder im Themenband, hier nur Verweis |
| **Ver- und Entsorgung** | **nur wenn auffällig** — Brunnen statt Leitung, Klärgrube, unzuverlässige Versorgung | hier |
| **„Was das bedeutet"** | **nur bei Abhängigkeit von außen** | **nur bei Abhängigkeit von außen** |

**Der Schlussabsatz benennt die Abhängigkeit, die aus der Lage folgt.** Ein Ort, der alles
selbst hat, bekommt ihn nicht — sonst füllt er sich mit einer Leerformel.

**Jede genannte Einrichtung bekommt ihre Leitung als Personenzeile** nach der
Personenformel (Abschnitt 13). Ohne Namen bleibt die Zeile eine Behauptung.

---

## 7 · Kapitel 5 · Gefahrenabwehr

**Zweck:** wer kommt, wenn etwas passiert, und wie schnell.

**Umfang:** 3.000 bis 4.000 Zeichen. Es trägt Personal, Fahrzeuge, Ausstattung und
Begründung zugleich.

**Pflichtfragen:**
- Welche Einheit sitzt hier, mit wie vielen Aktiven?
- Wer führt sie, wer vertritt, wer wartet das Gerät?
- Welche Fahrzeuge und welche Ausstattung, mit Typangabe?
- **Warum genau diese Ausstattung?**
- Wer kommt von auswärts dazu, nach wie vielen Minuten?
- Wann wird geübt?

**Der Begründungsabsatz ist Pflicht und das Herz des Kapitels.** Er leitet die Ausstattung
aus dem Ort selbst her: Wasser in der Nähe, Landstraße, Industrie, Abgeschiedenheit,
Anfahrtszeit der Nachbarn.

**Musterabsatz:**

> **Warum genau diese Ausstattung.** Der Ort liegt am Fluss im offenen Flachland an der
> Landstraße, ohne eigene Wasserrettung und ohne Wechsellader. Die Rollcontainer decken
> genau das ab, was daraus folgt: lange Schlauchstrecken bis zum nächsten Hydranten,
> Absicherung auf der Landstraße, Licht für nächtliche Einsätze auf freiem Feld.

**Typangaben folgen der Norm** (Abschnitt 13, reale Vorbilder). Ob Hersteller und Modell
im Kanon genannt werden, ist eine Einzelfallentscheidung.

### Der Vergleichsabschnitt — optional

**Er entsteht nur, wenn der Grund für die Ausstattung außerhalb des Orts liegt.**

| Lage | Vergleich |
|---|---|
| **Die Einheiten bauen aufeinander auf** — abgestimmte Ergänzung über die Ebene hinweg | sinnvoll, macht die Planung sichtbar |
| **Besondere Geografie** — Wasser, Berg, Insel, Abgeschiedenheit, Industrie | sinnvoll, erklärt die Ausstattung |
| **Mehrere etwa gleich große Orte ohne Besonderheit** | **überflüssig** — jeder Ort ist nach eigenem Bedarf ausgestattet |

**In Städten heißt derselbe Abschnitt Spezialisierung** und ist dort praktisch immer
anzugeben: Wenn eine Stadt mehrere Wachen unterhält, ist die Aufgabenteilung eine
Entscheidung, die außerhalb der einzelnen Wache getroffen wurde — Höhenrettung,
Gefahrgut, Wasser, Technische Hilfe.

### Das Gerätehaus

| Fall | Wo es beschrieben wird |
|---|---|
| **bis drei Stellplätze, keine eigenen Sozialräume** | hier, drei bis fünf Sätze — **auch wenn dort Szenen spielen** |
| **mehr Stellplätze, Sozial- oder Betriebsräume, eigener Dienstbetrieb** | eigenes Dienstgebäudebuch, hier nur Verweis |
| **jede Wache in einer Stadt** | eigenes Dienstgebäudebuch |

**Schauplatz zu sein ist kein Auslöser für ein eigenes Buch.** Eine Halle mit drei Toren
ist mit fünf Sätzen vollständig beschrieben. Das ist die einzige Ausnahme von der
Zwei-Satz-Grenze für Gebäude (Abschnitt 12).

**Was hier nicht hingehört:** die innere Struktur der Organisation, Dienstpläne,
Ausbildungswege. Das steht im Organisationsband, auf den dieses Kapitel verweist.

---

## 8 · Kapitel 6 · Wovon man lebt

**Zweck:** die wirtschaftliche Grundlage des Orts.

**Umfang:** 1.000 bis 2.100 Zeichen im kleinen Ort, bis 3.500 im Hauptort.

**Form:** ein Abschnitt je Erwerbszweig, nach Gewicht sortiert, Betriebe mit dem Baustein
aus dem Leitfaden Dokumenttypen. Am Ende der Absatz **„Was das bedeutet"**.

**Pflichtfragen:**
- Womit wird hier Geld verdient, und in welcher Rangfolge?
- Wie viele pendeln, wohin, und wie lange brauchen sie?
- Welche Betriebe sitzen hier, mit Größe und Leitung?
- Was war es früher, und was ist davon geblieben?

**Optional:** wer tagsüber im Ort ist und wer nicht. Ein Ort mit hoher Pendlerquote ist
zwischen sieben und siebzehn Uhr fast leer — wer dort eine Vormittagsszene schreibt, muss
das wissen.

**Kein Ort lebt von einer Sache allein.** Die Nebenstandbeine gehören dazu, auch wenn sie
klein sind: Werkstatt am Haus, Vermietung, Homeoffice, Saisonarbeit.

---

## 9 · Kapitel 7 · Menschen

**Zweck:** wer hier benannt ist, und was man mit ihnen anfangen kann.

**Umfang:** 1.400 bis 3.400 Zeichen. **Ab einer zweistelligen
Zahl benannter Personen** wandert das Kapitel in einen eigenen Personenband
(**Leitfaden Personen, Teil P**); hier bleibt die Tabelle mit Name, Alter, Rolle und
Teilgebiet und der Verweis mit Dateinamen.

**Gliederung wie im Personenband:** zuerst „Ortsweit" mit den Funktionsträgern, die für
den ganzen Ort stehen, dann die Bewohner nach Teilgebiet, je Teilgebiet die
Funktionsträger vorn. **Nie alphabetisch.** Beim Schreiben sucht man entweder ein Amt
oder jemanden aus einer bestimmten Ecke des Orts.

**Form und Aufhänger** folgen dem Leitfaden Personen, Teil A.

**Pflichtfragen:**
- Hat jede Person Name, Alter, Rolle und einen Aufhänger?
- Gibt es zu jeder bespielten Einrichtung jemanden?
- Stimmen Alters- und Geschlechterverteilung in der Gruppe?
- Ist jeder Name mit der Namensdatenbank vorgeschlagen und geprüft?

### Funktionsträger stehen in zwei Kapiteln

**Das ist keine Doppelung, sondern zwei Ausschnitte derselben Person.**

| | Menschenkapitel | Fachkapitel |
|---|---|---|
| **Frage** | Wer ist das, und was hat er mit dem Ort zu tun? | Wer hat dieses Amt, und was heißt das für den Betrieb? |
| **Enthält** | Name, Alter, Rolle, Wohnlage, Beruf, Verbindungen, Eigenheit | Name, Alter, Amt, Qualifikationen, Erreichbarkeit, Vertretung |
| **Enthält nicht** | Qualifikationen, Dienstzeiten, Ausrückverhalten | Wohnort und Privatleben |

**Die Ausnahme ist die Überschneidung:** Ein Merkmal wandert ins andere Kapitel, **wenn es
dort etwas erklärt**. Wer auswärts arbeitet, ist tagsüber nicht verfügbar — das gehört ins
Fachkapitel, weil es die Tagesalarmierung betrifft.

**Die Prüffrage lautet nicht „wo steht es schon", sondern: Beantwortet dieses Merkmal die
Frage dieses Kapitels?**

**Alter und Schreibweise kommen aus dem Namensregister.** Das Alter gilt zum Bezugsjahr
der Welt. Wo beides mehrfach steht — Menschen- und Fachkapitel, Tabelle hier und
Eintrag im Personenband —, laufen bei einer Änderung alle Stellen mit.

---

## 10 · Kapitel 8 · Beziehungen zur übergeordneten Ebene

**Zweck:** was dieser Ort mit der Ebene über ihm und mit seinen Nachbarn zu tun hat.
**Entfällt bei der Stadt als oberster Ebene**; ihre Beziehungen nach außen stehen dann
im Überblick und in den Viertelbänden.

**Umfang:** 1.100 bis 2.100 Zeichen im kleinen Ort, bis 2.700 im Hauptort.

**Form:** ein Abschnitt je Nachbarort, dann die Ebene. **Die Überschriften bewerten mit** —
„zu A: alles", „zu C: wenig", „zur Geest: am engsten". So sieht man schon am
Inhaltsverzeichnis, wohin der Ort gehört.

**Die Entfernung steht in der Überschrift nur, wenn sie die Beziehung erklärt.** Sonst
bleibt sie im Steckbrief.

**Pflichtfragen:**
- Wovon ist der Ort abhängig, und wer entscheidet darüber?
- **Worüber genau läuft jede Verbindung** — Straße, Amt, Verein, eine einzelne Person?
- Was bringt der Ort der Ebene, das niemand sonst bringt?
- Gibt es eine alte Rechnung mit jemandem — und wie stark soll sie ausgespielt werden?

**Verbindungen laufen oft über eine einzelne Person** — eine Pastorin, die zwei Gemeinden
hält, ein Fahrzeug, das zwei Orte versorgt. Das ist für Szenen brauchbarer als jede
Strukturbeschreibung.

**Optional am Schluss: „Die Sonderstellung"** — was diesen Ort im Gefüge einzigartig
macht. Sie ist das Gegenstück zur Prägung aus dem Überblick: Der Überblick sagt, was den
Ort ausmacht, der Schluss sagt, was er für die anderen bedeutet.

---

## 11 · Zusatzkapitel im Hauptort und in der Stadt

**Ab Hauptortgröße kommen hinzu**, an den Stellen, die die Kapitelfolge in Abschnitt 2
zeigt:

| Kapitel | Umfang | Beantwortet zwingend |
|---|---|---|
| **Das Zentrum** | 2.500 bis 4.000 Zeichen | Was ist der Mittelpunkt, wem gehört er tagsüber, wem abends? |
| **Je Viertel** | 5.500 bis 8.000 Zeichen, solange kein eigener Band | Prägung, Bebauung, Bewohner, Abgrenzung zum Nachbarviertel |
| **Umland** | 3.000 bis 8.000 Zeichen | Was gehört zum Ort, ohne in ihm zu liegen — Höfe, Weiler, Anlagen? |
| **Ortsweite Einrichtungen** | 4.500 bis 7.000 Zeichen | Was für den ganzen Ort da ist — Bildung, Gesundheit, Kultur, Verwaltung —, mit Leitung und Verweis |
| **Textur** | 8.000 bis 12.000 Zeichen | Wie klingt, riecht und schmeckt der Ort zu verschiedenen Tageszeiten, und welche Kleinode findet man nur, wenn man dort ist? |
| **Gesellschaftsebenen** | 3.000 bis 4.500 Zeichen | Wer gehört wozu, wo trifft man sich — Vereine, Stammtische, Gemeinden —, und wer redet mit wem nicht? |
| **Politisches Geflecht** | 2.500 bis 4.000 Zeichen | Welche Achsen laufen, wer sitzt wo, woran hängt es? |

**Das Zentrum gibt es nur, wenn es einen symbolischen Kern gibt.** Ein Ort ohne Mitte
bekommt kein erfundenes Zentrum.

**Das Texturkapitel ist das, was einen Hauptort lesbar macht**, und zugleich das, was am
ehesten vergessen wird. Es beschreibt keinen Ort, sondern den Aufenthalt darin.

**Das politische Kapitel wandert in einen eigenen Band**, sobald mehr als zwei bis drei
Konfliktachsen gleichzeitig laufen (A 2).

---

## 12 · Was nicht in den Ortsband gehört

| Nicht hier | Sondern |
|---|---|
| Gebäudebeschreibungen über zwei Sätze — außer dem kleinen Gerätehaus (Abschnitt 7) | Gebäudeführer oder Gebäudebuch |
| innere Struktur von Organisationen | Organisationsband |
| Personeneinträge ab zweistelliger Zahl | Personenband |
| ausformulierte Personenprofile | Kurzprofilband oder Vollprofil |
| Maße, Straßenverläufe im Detail | Ortsplan |
| Zahlen der ganzen Ebene | Themenband oder Zahlenregister |
| Ereignisse aus Geschichten | Chronik |
| reale Vorbilder | Vorbildband |

---

## 13 · Laufende Regeln

**Bei jeder Erweiterung anwenden, nicht nur beim ersten Schreiben.**

### Die Personenformel

**Macht aus einer Aufzählung eine Besetzungsliste.** Gilt für jede Personenzeile im
Band — Leitungen in Einrichtungen, Funktionsträger in Fachkapiteln, Tabellen:

> Vorname Nachname (Alter), Rolle — Aufhänger: Eigenheit, Reibung oder offene Frage.

**Der ausführliche Eintrag** mit zwei bis fünf Sätzen steht im Personenband
(Leitfaden Personen, P 4).

### Die festen Labels

**Wiederkehrende Absatzarten beginnen mit einem fett gesetzten Label, immer gleich
geschrieben:**

| Label | Wofür |
|---|---|
| **Was das bedeutet:** | Folge eines Bruchs, einer Lage, einer Abhängigkeit |
| **Warum genau diese Ausstattung.** | Begründungsabsatz der Gefahrenabwehr |
| **Konflikt:** / **Aktueller Streitpunkt:** | eine laufende Reibung |
| **POLITIK:** | politische Seite eines Themas außerhalb des politischen Kapitels |
| **Tradition:** | Brauch, Fest, Gewohnheit |
| **Running Gag:** | Hinweis auf einen wiederkehrenden Witz |
| **…-Fuhrpark:** | Fahrzeugliste einer Einheit oder eines Betriebs |

**Neue Labels werden hier eingetragen**, bevor sie im Band verwendet werden.

### Zahlen-Disziplin

**Eine einmal festgelegte Zahl wird überall identisch zitiert.** Zahlen stehen im
Steckbrief oder im Zahlenregister; der übrige Band verweist. Bei einer Änderung wird
aktiv nach allen weiteren Fundstellen gesucht — im Band und in den Nachbarbänden.

### Reibung statt zwingender Konflikt

**Viele Einrichtungen profitieren von einer Reibungsfläche** mit einem bereits
etablierten Akteur. Sie muss aber nicht zum ausgewachsenen Konflikt hochskaliert werden,
wenn die Einrichtung oder die Rahmenbedingungen das nicht hergeben. Reibung kann auch
minimal, unausgesprochen oder rein stimmungsmäßig bleiben.

**Die Prüffrage:** *Gibt es hier ein Interesse, das mit einem bereits etablierten Akteur
in Beziehung steht — und wenn ja, wie stark soll das ausgespielt werden?*

**Typische Muster, wo ein echter Konflikt passt:** Ressourcenkonkurrenz, Flächen- oder
Nutzungskonflikt, Zuständigkeitsstreit, Alt gegen Neu, Parallelstrukturen. Nicht jede
Einrichtung braucht eines davon.

### Reale Vorbilder

**Reale Vorbilder sind Werkzeug der Erstellung, nicht Teil des Kanontextes.** Sie dienen
etwa als Bildreferenz für ein Gebäude und stehen im Vorbildband — aber nicht im Band,
sofern nicht ausdrücklich als Kanon festgelegt ist, dass ein Ort ein reales Vorbild hat.

**Fachbegriffe sind davon ausgenommen** — Normen, Lizenzklassen, Baujahre werden immer
real verwendet. **Bei Fahrzeugtypen** ist es eine Einzelfallentscheidung, ob Hersteller
und Modell im Kanon genannt werden.

### Running Gags

**Running Gags dürfen präsent sein**, auch solche, die die Figuren nie bemerken und die
nur für die Leserschaft sichtbar sind — etwa Straßennamen oder beiläufige Namen von
Personen der Öffentlichkeit, die auf deren Rolle anspielen. Sie dürfen in jede Richtung
gehen, sollen aber ulkig bleiben und keiner Szene ihren Ernst nehmen. Für Personennamen
gilt der Leitfaden Personen, A 2.

### Typografie

**Eine begrenzte, konsequent verwendete Schriftpalette.** Vor Fertigstellung prüfen,
welche Sonderzeichen die gewählte Schrift abdeckt. **Eigennamen werden nie verändert,
nur weil eine Schrift eine Lücke hat** — lieber ein Zeichen in Ersatzschrift setzen.

### Arbeitsweise und Konsistenzpflege

- **Neue Inhalte zuerst als Entwurf vorschlagen**, nicht direkt festschreiben.
- **Kapitel einzeln durchgehen**, bestätigen oder überspringen.
- **Vor dem Festschreiben** aktiv nach betroffenen Zahlen und Namen im ganzen Band suchen.
- **Nach größeren Ergänzungen** einen eigenen Konsistenzdurchgang machen, nach Änderungen
  den automatischen Konsistenz-Check laufen lassen.
- **Gefundene Ungereimtheiten werden benannt, nicht automatisch repariert** — die
  Entscheidung liegt beim Autor. Offensichtliche Schreib- und Rechenfehler werden
  sofort berichtigt und genannt (Regelbuch 1.1).
- **Vor jeder Auslieferung** technisch prüfen: Links, Zeichen, Tabellen, Export.

---

## 13a · In der Weltdatenbank

**Was die Weltdatenbank aus dem Ortsband liest** (Leitfaden Worldbuilding, Abschnitt 3a;
Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Personen** | Personenzeile (Leitfaden Dokumenttypen, 1.2) im Kapitel der Menschen, gegliedert nach Teilgebieten; der Wohnort als Adresse `Straße Hausnummer` oder mit „wohnt in …“ | Personen mit Ort, Teilgebiet und Wohnung |
| **Teilgebiete** | je Teilgebiet eine eigene Überschrift mit seinem Namen | Teilgebiete, liegen im Ort |
| **Straßen und Plätze** | die Straßentabelle in Kapitel 3 mit der Spalte `Benannt nach` | Straßen und Plätze mit Namensgeber und anliegenden Bauwerken |
| **Betriebe** | Listenzeile `- **Name** — …` mit der Gattung im Namen (Bäckerei, Café, Gasthaus, Laden, Werkstatt …) unter der Überschrift ihrer Straße oder mit Adresse; wer ihn führt, steht fett im selben Eintrag oder hat ihn in der Rolle seiner Personenzeile; Angestellte mit ihrer Rolle (Aushilfe, Kellnerin, Auszubildender); der Ruhetag als „Ruhetag Montag“ oder „montags geschlossen“ | Betriebe mit Lage, Adresse, Ruhetag, wer führt und wer dort arbeitet |
| **Öffnungszeiten** | ein Satz mit dem Namen des Orts vor der Zeit: Wochentage („Montag bis Samstag“), Spanne („von 8 bis 18 Uhr“, „8–18 Uhr“), Zeitraum („im Advent“) | Öffnungszeiten; Abfrage, ob ein Ort zu einer Zeit offen ist |
| **Bauwerke** | Name oder Nummer wie im Gebäudeführer | Fundstellen am Bauwerk |

**Jede Nennung zählt als Fundstelle** unter der Überschrift, in der sie steht. Nach jedem
Kapitel wird die Datenbank neu gebaut; ihre Selbstprüfung meldet Adressen ohne Haus auf
dem Plan, doppelt angelegte Personen und Betriebe mit mehreren Führenden oder Adressen.

---

## 14 · Checkliste

**Grundsatzentscheidungen**
- [ ] Ist die Größenentscheidung getroffen: Welche Themen bleiben im Band, welche werden ausgelagert?
- [ ] Reicht für die Politik ein Abschlusskapitel, oder braucht die Zahl der Achsen einen eigenen Band?
- [ ] Ist die Kapitelfolge vom Großen ins Kleine ins Verknüpfte eingehalten?

**Inhalt**
- [ ] Stehen Einwohner, Fläche, Lage, Entfernungen und erste Erwähnung im Steckbrief?
- [ ] Hat die Entfernungstabelle ihre Zweckspalte?
- [ ] Gibt es die Prägung in einem Satz, fett und allein?
- [ ] Hat jedes Strukturkapitel Material, Stellung, Alter, Belag und Beleuchtung?
- [ ] Unterscheiden sich die Teilgebiete erkennbar voneinander?
- [ ] Deckt sich alles Räumliche mit dem Ortsplan?
- [ ] Hat jede Einrichtung eine Leitung mit Namen, nach der Personenformel?
- [ ] Steht „Was das bedeutet" überall dort, wo eine Abhängigkeit von außen besteht?
- [ ] Hat die Gefahrenabwehr ihren Begründungsabsatz?
- [ ] Ist beim Gerätehaus die Schwelle zum eigenen Gebäudebuch geprüft?
- [ ] Hat jede benannte Person einen Aufhänger, und ist ihr Name mit der Namensdatenbank vorgeschlagen und geprüft?
- [ ] Ist ab zweistelliger Personenzahl der Personenband angelegt, mit Tabelle und Verweis hier?

**Laufende Regeln**
- [ ] Sind die festen Labels gleich geschrieben verwendet?
- [ ] Ist Reibung dort eingesetzt, wo sie passt, aber nicht zwanghaft zum Konflikt hochgezogen?
- [ ] Sind Zahlen nur im Steckbrief genannt und sonst verwiesen, mit Abgleich über den ganzen Band?
- [ ] Sind reale Vorbilder Werkzeug geblieben und nicht in den Kanontext gerutscht?
- [ ] Beantwortet jedes Kapitel seine Pflichtfragen? Liegt ein Kapitel über seiner Spanne, gehört alles hinein?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Stehen Personen, Teilgebiete, Straßentabelle, Betriebe und Öffnungszeiten in der Form aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Ist die Datenbank nach dem Kapitel neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Der Ortsband ist fertig, wenn jedes Kapitel freigegeben ist, jedes Kapitel seine
Pflichtfragen beantwortet, die Register nachgezogen sind,
die Checkliste ganz erfüllt ist und die Selbstprüfung der Weltdatenbank ohne Fehler
läuft.
