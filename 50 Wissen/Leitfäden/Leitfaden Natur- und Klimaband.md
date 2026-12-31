# Leitfaden Natur- und Klimaband

**Zweck dieses Dokuments:** festlegen, wie der Band über Klima, Landschaft, Pflanzen,
Tiere, Gestein, Boden und Schutzgebiete einer Ebene vorbereitet, gegliedert, geschrieben
und gemessen wird.

**Gegenstand:** ein Natur- und Klimaband je Karte. Er ist ein Themenband nach Sachbereich
(`Leitfaden Dokumenttypen.md`, Abschnitt 8.1). Wo dieser Leitfaden etwas anderes sagt als
`Leitfaden Themenband.md`, gilt für den Natur- und Klimaband dieser.

**Er regelt nicht:** Themenbände anderer Sachgebiete (`Leitfaden Themenband.md`), das
Zeichnen der Karten (`Leitfaden Plaene.md`), die Vergabe von Namen
(`Leitfaden Namensregister.md`) und das Wetter einzelner Tage (Chronik der Welt).

**Grundlage für deutsches Recht:** Bundesnaturschutzgesetz, vor allem §§ 23 bis 30;
Qualitätskriterien und -standards für deutsche Nationalparke, Fassung 2.0 (2021); Kriterien
für die Anerkennung und Überprüfung von Biosphärenreservaten der UNESCO in Deutschland (2025).

**Stand:** *(Entwurf)* bis zur Freigabe.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Regelbuch, Abschnitte 2, 3 und 5; Rahmenfestlegung, Vorbildband, Ausnahmenregister, Ortsnamenregister |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `suche "<Berg, Gewässer, Tier>"`, `zahl "<Wort>"`, `ding "<Name>"` |
| **3 · Festlegen** | Gebiet, Zonen, Vorbilder, Herkunft der Arten, Lage auf der Erde und Recht (Abschnitt 1) |
| **4 · Karte vorbereiten** | Gelände steht fest, Ebenen für Lebensräume, Gestein und Schutz sind gezeichnet, vorläufige Zahlen gemessen (Abschnitt 1) |
| **5 · Schreiben** | Klima (3), jede Zone (4), Gestein und Boden (5), Schutzgebiete (6), Was quer liegt (7); je Kapitel oder Zone ein Entwurf |
| **6 · Messen** | Kapitel 4 aus der fertigen Karte (8), danach Kapitel 1 bis 3 auf die gemessenen Zahlen bringen |
| **7 · Abschließen** | Register nachziehen, `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (11) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | Schreib- und Rechenfehler; Zahlen und Lagen im Text, die von der Karte abweichen |
| **Claude schlägt vor, als Entwurf** | Zonen, Klimawerte, Arten und ihre Verteilung, Gesteinsaufbau, Schutzgebiete, Reibungen |
| **Der Auftraggeber entscheidet** | die Freigabe jedes Kapitels, Gebiet und Zonen, reale Vorbilder, Namen, den Schutzanteil, jede Ausnahme von der Wirklichkeit, jede Änderung an einer freigegebenen Karte |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Natur und Klima heißt das:** Auen dürfen überfluten, Moore sind nass, Hecken und
alte Bäume stehen noch, seltene Tiere sind zurück, Schutzgebiete sind groß und zugänglich.
Im Zweifel die artenreichere Variante.

**Fachliche Richtigkeit bleibt:** Temperatur, Niederschlag, Höhenstufen, Gestein, Boden
und Pflanzen passen zueinander wie in der Wirklichkeit.

**Reibung ist erlaubt, wenn sie einen Grund hat:** ein Tier gegen Weidevieh, Hochwasser
gegen eine Straße, Besucher gegen Ruhe.

---

## 1 · Vor dem ersten Satz

**Sechs Festlegungen stehen, bevor Kapitel 1 begonnen wird.** Fehlt eine, wird sie mit
einem Vorschlag vorgelegt.

| Festlegung | Regel |
|---|---|
| **Gebiet** | eine Grenze, die sich auf der Karte messen lässt, in der Regel das ganze Kartenblatt mit Maßen in km |
| **Zonen** | zwei bis fünf Landschaften, die sich in Höhe, Klima oder Untergrund unterscheiden; Reihenfolge von unten nach oben, im Flachland von der Küste ins Land |
| **Vorbilder** | je Zone ein reales Vorbild oder die ausdrückliche Entscheidung, dass sie keines hat |
| **Herkunft der Arten** | die Region, aus der Pflanzen und Tiere stammen; eine Mischung aus mehreren Regionen wird ausdrücklich entschieden |
| **Lage auf der Erde** | Breite, Länge und Zeitzone aus der Rahmenfestlegung |
| **Recht** | welches Naturschutzrecht gilt, aus der Rahmenfestlegung |

**Eine Teilzone** entsteht, wenn ein Gebiet zu einer Zone gehört, aber beim Klima oder bei
den Lebensräumen eigene Werte braucht. Sie steht mit `↳` direkt unter ihrer Zone und
bekommt eigene Tabellenzeilen und einen eigenen Abschnitt in Kapitel 2.

**Höhenstufen einer Zone** bekommen in den Tabellen eigene Zeilen, sobald die Zone über die
Waldgrenze reicht. Sie bekommen keinen eigenen Abschnitt.

*Beispiel:* Ein Talboden und ein tieferes, trockeneres Vorland sind Zone und Teilzone. Wald,
Almen und Fels eines Gebirges sind Höhenstufen. *Gegenbeispiel:* Ein einzelner Wald oder ein
Moor ist keine Zone, sondern ein Lebensraum.

**Reale Vorbilder stehen nur im Vorbildband.** Ein Vorbild liefert Gestalt und Artenliste,
keine Namen und keine Höhenlage. Gehört die Karte zu keiner Welt, stehen Vorbilder und
Quellen im Band selbst und ziehen beim Übernehmen in eine Welt in deren Vorbildband um.

### Was die Karte können muss

| Ebene | Wann |
|---|---|
| **Gelände:** Höhenraster, Gewässer, Orts- und Gebietsgrenzen | immer, freigegeben vor Schritt 4 |
| **Lebensräume oder Flächennutzung** | immer |
| **Gestein** | immer |
| **Schutzgebiete** | immer |
| **Boden** | sobald Boden eigene Flächen bekommt (Abschnitt 5) |
| **Gefahren:** Lawinen, Hochwasser, Sturmflut | sobald der Band Lage oder Fläche einer Gefahr nennt |

- **Alle Ebenen liegen auf demselben Raster** und werden vom Kartenskript erzeugt.
- **Jede Ebene neben der Hauptkarte wird eine eigene Datei** mit Legende.
- **Eine neue Ebene verändert die freigegebenen Karten nicht.** Geprüft wird das durch
  Vergleich der erzeugten Dateien vorher und nachher.
- **Was der Text zählt oder verortet, steht in der Karte.** Werden 25 Quellen genannt, sind
  25 Quellen eingezeichnet.

---

## 2 · Aufbau, Kopf und Umfang

**Vier Kapitel, in dieser Reihenfolge, mit diesen Namen:**

| # | Kapitel | Abschnitte |
|---|---|---|
| 1 | **Klima** | Grundtyp · Wind und Regenseite · Temperatur und Niederschlag je Zone · Jahreszeiten · Schnee und Frost · Sonderlagen · Folgen und Verweise |
| 2 | **Natur** | je Zone und Teilzone ein Abschnitt (2.1, 2.2 …) · Gestein und Boden · Schutzgebiete |
| 3 | **Was quer liegt** | vier feste Absätze (Abschnitt 7) |
| 4 | **Zahlen** | Messregeln · Tabellen je Thema · Nachmessung |

**Der Kopf ersetzt das Überblickskapitel des Themenbands.** Er enthält in dieser Reihenfolge:

1. **Gebiet** mit Maßen und dem Satz, was jenseits der Grenze gilt
2. **Steckbrief** als Tabelle: Fläche, tiefster und höchster Punkt, Klima in einem Halbsatz, größter Lebensraum, größtes Gewässer, geschützter Anteil
3. **Zonentabelle** mit den Spalten Zone und „Was dazugehört“
4. **Zweck** und **Er regelt nicht**, mit Verweis auf die Nachbarbände
5. **Kennzeichnung:** *(Entwurf)* und *(offen)*
6. **Kapiteltabelle**

**Die Zonen stehen in jedem Kapitel und jeder Tabelle in derselben Reihenfolge.**

**Umfang** in Zeichen mit Leerzeichen, ohne Überschriften. Die Spannen sind Richtwerte
(Regelbuch, Abschnitt 2.6).

| Teil | Umfang |
|---|---|
| **Klima** | 4.500 bis 9.000 |
| **eine Zone** | 1.300 bis 9.000 |
| **Gestein und Boden** | 4.000 bis 6.000 |
| **Schutzgebiete** | 1.000 bis 8.000 |
| **Was quer liegt** | 1.500 bis 6.000 |
| **Zahlen** | 5.500 bis 12.500 |
| **ganzer Band** | 28.000 bis 65.000 |

---

## 3 · Kapitel 1 · Klima

**Grundtyp.** Zwei Absätze: das Klima in einem Satz mit typischen Sommer- und Winterwerten,
dann, was die Unterschiede zwischen den Zonen bestimmt (Höhe, Lage, Wasser, Entfernung zum Meer).

**Wind und Regenseite.** Hauptwindrichtung, die Regenstufen in der Reihenfolge, in der die
Luft sie trifft, besondere Winde (Fallwind, Seewind, Talwind) und der Wind im Jahreslauf.

**Temperatur und Niederschlag je Zone.** Eine Tabelle:
`| Zone | Höhe (Median) | Jahresmittel | Januar | Juli | Niederschlag je Jahr |`

**So entstehen die Werte:**

- **Ausgangspunkt ist ein Wert, der im Kanon schon steht**, sonst eine Messreihe vom realen
  Vorbild in ähnlicher Höhe.
- **Umgerechnet wird nach der mittleren Höhe jeder Zone**, mit 0,5 bis 0,7 °C je 100 m. Der
  gewählte Wert steht im Grundtyp.
- **Jede Abweichung von der Höhenregel wird im Text begründet.** *Beispiel:* Der Talboden ist
  im Januar kaum wärmer als der Hang 400 m darüber, weil sich dort Kaltluft sammelt.
- **Der Niederschlag folgt der Hauptwindrichtung:** Die Seite im Wind ist nasser als die im
  Windschatten.
- **Waldgrenze, Schneegrenze und Klimatabelle passen zusammen.** Dauereis steht nur dort, wo
  das Jahresmittel deutlich unter 0 °C liegt.
- **Gesetzte Werte tragen „ca.“**

**Jahreszeiten.** Je Jahreszeit ein Listenpunkt mit Beginn und Ende als Monat, je Zone.

**Schnee und Frost.** Eine Tabelle `| Zone | Tage mit Schneedecke | Frosttage |`, darunter
Neuschnee je Winter, größte Schneehöhe und Verwehungen. Fällt in keiner Zone regelmäßig
Schnee, wird daraus ein Satz unter „Jahreszeiten“.

**Sonderlagen.** Je Lage ein Absatz mit fettem Namen. Aufgenommen wird, was Landschaft und
Klima hergeben:

| Landschaft | zu prüfen |
|---|---|
| **überall** | Hochwasser, Gewitter, Nebel, Trockenheit |
| **Gebirge** | Lawinen, Fallwind, Schneegrenze, Gletscher |
| **Küste** | Sturmflut, Tide, Seenebel, Sturm |
| **großer See** | Eis, Seewind, Wellen, Schwankung des Wasserstands |
| **Wald, Heide, Moor** | Windwurf, Brand |

**Pflichtfragen je Sonderlage:** Wann im Jahr? Wo, mit Zone und Höhe? Wie schnell kommt und
geht sie? Bis wohin reicht sie? Welche Orte und Wege erreicht sie?

**Lage auf der Erde und Sonne** gehört zu den Sonderlagen: Breite und Länge, Zeitzone,
Tageslänge und höchster Sonnenstand am 21. Dezember, Sonnenstunden an einem genannten Platz
im Dezember, März und Juni. Tageslänge und Sonnenstand werden berechnet, die Sonnenstunden
mit den Bergen aus der Karte.

**Folgen und Verweise.** Ein Satz, der auf die Bände verweist, die mit dem Wetter arbeiten.

---

## 4 · Kapitel 2 · Je Zone ein Abschnitt

**Jede Zone hat dieselben sieben Teile in dieser Reihenfolge:**

| # | Teil | Inhalt |
|---|---|---|
| 1 | **Einleitung**, fett begonnen | Lage im Blatt, Fläche, Höhe mit Median; was man zuerst sieht, wenn man ankommt; was diese Zone von den anderen unterscheidet |
| 2 | **Tabelle der Lebensräume** | `\| Lebensraum \| Fläche \| Wo \|`, der größte zuerst oder von unten nach oben |
| 3 | **Je Lebensraum ein Absatz** mit fettem Namen | Aussehen, Pflanzen, Tiere, benannte Orte darin |
| 4 | **Größeres Wild** | `\| Art \| Lebensraum in der Zone \|`, danach ein Satz, welche Arten einer anderen Zone vorbehalten sind |
| 5 | **Jahreslauf** | die vier Jahreszeiten: Blüte, Zug, Brunft, Farbe, Ruhe |
| 6 | **Geschützt und zurückgekehrt** | welche Arten wieder da sind |
| 7 | **Angrenzend** und **Außerhalb des Kartenblatts** | wie die Zone in ihre Nachbarn übergeht |

**Pflichtfragen:**

- Welche Lebensräume gibt es, wie groß sind sie, wo liegen sie?
- Was wächst und was lebt in jedem davon, und zwar mit Artnamen?
- Was sieht, hört und riecht man in jeder Jahreszeit?
- Was ist hier anders als in der Nachbarzone?

**Regeln für die Arten:**

- **Arten tragen ihre echten deutschen Namen.** „Vögel“ und „Wildblumen“ genügen nicht.
- **Jede Art wird vor dem Eintragen recherchiert:** Lebensraum, Höhe, Jahreszeit. Lebt sie in
  der gewählten Region nicht, braucht sie eine Entscheidung und eine Zeile im Ausnahmenregister.
- **Eine Art steht unter einem Namen.** *Gegenbeispiel:* Pika und Pfeifhase in derselben Liste,
  obwohl beides dieselbe Art ist.
- **Tiere stehen nur in Lebensräumen, die die Tabelle nennt.** Wo ein Fischotter jagt, gibt
  es ein Gewässer mit Fischen.
- **Wandernde Arten** stehen in jeder Zone mit der Jahreszeit, in der sie dort sind.
- **Auch Orte sind Lebensraum.** Stadt, Dorf und Höfe bekommen einen Absatz für Gärten,
  Parks und Gebäude, sobald es sie auf der Karte gibt.

**Bekannte Tiere** sind erlaubt: einzelne Tiere, die im Ort jeder kennt, je ein Listenpunkt
mit Ort und Eigenheit. Personen darin müssen im Kanon stehen.

**Benannte Wälder, Wiesen und Gewässer** kommen aus dem Ortsnamenregister. Fehlt der Name,
steht die Gattung mit der Lage („der See im Nordwesten“).

---

## 5 · Kapitel 2 · Gestein und Boden

**Steht nach der letzten Zone.** Bekommt der Boden eine eigene Karte, werden daraus zwei
Abschnitte, erst Gestein, dann Boden.

**Reihenfolge:**

1. **Aufbau in einem Absatz:** welche Schichten es gibt, von unten nach oben oder quer über
   das Blatt, und wie sie entstanden sind
2. **Tabelle** `| Zone | Gestein | Fläche | Wo |`; Festgestein und Lockergestein (Schotter,
   Moräne, Ton, Torf, Sand) sind beide enthalten
3. **Je Zone ein Absatz:** was das Gestein formt und welcher Boden darauf liegt, mit
   Bodentyp und dem, was darauf wächst
4. **Waldboden**, wenn es Wald gibt
5. **Bausteine:** welches Gestein an den Häusern zu sehen ist

**Pflichtfragen:**

- Warum sind die Berge, Hügel oder Ebenen dort, wo sie sind?
- Wo tritt Wasser aus, und welche Schicht staut es?
- Worauf stehen die Orte, und was folgt daraus für Baugrund und Wasser?
- Welcher Boden trägt Acker, Weide und Wald?

**Gestein, Boden und Pflanzen passen zusammen.** Pflanzen, die Kalk brauchen, stehen auf
Kalk; Moor steht auf undurchlässigem Grund oder in nassen Senken. Kapitel 2 wird nach
diesem Abschnitt noch einmal dagegen gelesen.

**Das Gestein im Bauwerk passt zur Karte.** Nennt der Gebäudeführer einen Baustein, den das
Gebiet nicht hat, wird das gemeldet.

---

## 6 · Kapitel 2 · Schutzgebiete

**Letzter Abschnitt von Kapitel 2. Reihenfolge:**

1. **Einleitung:** welches Recht gilt, geschützte Fläche und Anteil, was ausgenommen ist
2. **Tabelle** `| Zone | Schutzgebiet | Fläche | Wo |` mit einer Zeile „ohne Schutz“ je Zone
3. **Je Kategorie ein Absatz**, der mit dem fetten Namen und Punkt beginnt
   (`**Nationalpark.**`): was sie schützt, was dort erlaubt ist, wie sie gegliedert ist
4. **Naturdenkmale:** einzelne Bäume, Wasserfälle, Höhlen und Felsen mit Art, Alter und Ort
5. **Ohne Schutz** und **Schutzanteil** je Zone
6. **Außerhalb des Kartenblatts**

**Aufgenommen werden nur Kategorien, die es im geltenden Recht gibt.** Nach deutschem Recht:

| Kategorie | Worauf zu achten ist |
|---|---|
| **Nationalpark** | mindestens 10.000 ha; spätestens 30 Jahre nach der Gründung mindestens 75 % ohne Eingriffe |
| **Naturschutzgebiet** | die wertvollsten Einzelflächen; betreten in der Regel nur auf Wegen |
| **Landschaftsschutzgebiet** | schützt das Bild der Landschaft; bewirtschaftet wird weiter |
| **Biosphärenreservat** | mindestens 30.000 ha; Kernzone mindestens 3 %, Pflegezone mindestens 10 %, beide zusammen mindestens 20 %, Entwicklungszone mindestens 50 % |
| **Natura 2000** | FFH- und Vogelschutzgebiete, mit den Arten, für die sie ausgewiesen sind |
| **Gesetzlich geschützte Biotope** | gelten ohne eigene Verordnung (§ 30 BNatSchG) |
| **Naturdenkmal, geschützter Landschaftsbestandteil** | einzelne Gebilde, Hecken, Baumgruppen |

**Jede Mindestzahl wird vor dem Schreiben an der Quelle geprüft**, weil sich Recht und
Kriterien ändern. Reicht ein Schutzgebiet über den Blattrand, wird der Anteil für das ganze
Gebiet erfüllt, und der Band sagt, dass es draußen weitergeht.

**Zwei Arten von Schutz werden getrennt gezählt.** Nationalpark, Naturschutzgebiet,
Landschaftsschutzgebiet und „ohne Schutz“ schließen sich in der Karte aus und ergeben
zusammen die Blattfläche. Natura 2000 und Biosphärenreservat liegen darüber und werden
nicht mitaddiert.

**Verwaltung, Namen der Behörden und Verordnungen** gehören in die Verwaltungsbände.

---

## 7 · Kapitel 3 · Was quer liegt

**Vier Absätze, in dieser Reihenfolge, mit diesen fetten Anfängen:**

| Absatz | Inhalt |
|---|---|
| **Was sich durch alle Zonen zieht.** | der Faden, der die Zonen verbindet, fast immer das Wasser von der Quelle bis zum Blattrand |
| **Was Natur und Schutz mit den Menschen teilen.** | Straßen, Bahnen, Hütten, Höfe und Orte in oder an Schutzgebieten |
| **Was in andere Sachgebiete gehört.** | je Sachgebiet ein Listenpunkt mit den Zahlen, die es von hier braucht: Forst, Landwirtschaft, Wasserbau, Verkehr, Gefahrenabwehr |
| **Wo es reibt.** | je Reibung ein Listenpunkt: wer gegen wen und an welchem Ort |

**Jede Reibung hat ihren Anlass in einer Festlegung dieses Bandes.** *Beispiel:* Wolf gegen
Weidevieh auf den beweideten Almen, wenn Kapitel 2 dort beides nennt. *Gegenbeispiel:* Streit
um einen Steinbruch, den die Karte nicht hat.

**Gibt es noch keine Orte, Straßen oder Betriebe**, nennt der zweite Absatz, was die
Landschaft für sie vorgibt: wo Platz ist, wo gebaut werden kann, wo kein Weg hindurchführt.

---

## 8 · Kapitel 4 · Zahlen

**Kapitel 4 führt alle Flächen, Höhen und Längen des Bandes.** Kapitel 1 bis 3 übernehmen
sie gerundet mit „ca.“. Klimawerte führt Kapitel 1.

**Die Karte ist die Referenz.** Weicht ein Text ab, wird der Text berichtigt, auch in
anderen Bänden (Regelbuch, Abschnitt 5.1).

### Messregeln

**Sie stehen im Band vor der ersten Tabelle und beantworten:**

- **Karte und Stand:** welches Skript, welche Rasterweite, welche Fläche eine Zelle zählt
- **Grenze:** wie Zellen am Rand zählen. Liegen die Zellmitten auf dem Blattrand, zählen sie
  halb und in den Ecken ein Viertel
- **Reihenfolge der Klassen:** Jede Zelle zählt in jedem Thema genau einmal, in der Klasse,
  die die Karte zuoberst zeigt
- **Linien und Punkte:** Flüsse, Bäche und Wege werden als Länge gemessen und nehmen keine
  Zelle ein; Quellen, Wasserfälle, Gipfel und Hütten zählen als Punkte
- **Höhen und Hänge:** woraus sie stammen; höchster und tiefster Punkt mit Koordinate im Blatt
- **Zonen:** wie sie im Skript abgegrenzt sind
- **Kleine Flecken:** ab welcher Größe ein Stück eigens zählt
- **Zählregeln:** ab wann etwas ein See, ein Wasserfall oder ein Auwald ist

### Tabellen

| Abschnitt | Pflicht |
|---|---|
| **Zonen und Höhen:** Fläche, Anteil, tiefster und höchster Punkt, Median, Hang | ja |
| **Lebensräume oder Flächennutzung** je Zone | ja |
| **Gestein** je Zone | ja |
| **Schutzgebiete** je Zone | ja |
| **Wasser:** Seen, Flüsse mit Länge und Breite, Quellen | ja, wenn es Gewässer gibt |
| **Boden** je Zone | mit eigener Bodenkarte |
| **Wald** nach Höhe, Waldgrenze | wenn der Wald über mehrere Höhenstufen reicht |
| **Besonderheiten:** Gipfel, Gefahrenflächen, Wege, Hütten | wenn sie im Band vorkommen |

**Jede Flächentabelle hat eine Spalte „zusammen“.** Ihre Klassen ergeben die Blattfläche;
Abweichungen kommen nur vom Runden.

**Alle Zahlen gibt das Kartenskript aus**, in einem Messblock oder einer Datei. Von Hand
wird keine Fläche geschätzt.

**Nachmessung.** Der letzte Abschnitt nennt die Prüfsummen und den Satz, dass die Karte gilt.
Nach jeder Änderung an der Karte wird neu gemessen, und Kapitel 1 bis 4 laufen mit.

---

## 9 · Was nicht in den Natur- und Klimaband gehört

| Nicht hier | Sondern |
|---|---|
| Höfe, Almen als Betriebe, Holz und Jagd | Höfebuch oder Themenband Land- und Forstwirtschaft |
| Straßen, Bahn, Brücken, Wasserversorgung | Themenbände Verkehr und Infrastruktur |
| Einsätze bei Hochwasser, Lawine, Sturm und Brand | Organisationsbände der Gefahrenabwehr |
| Hütten, Türme und Ruinen als Bauwerke | Gebäudeführer |
| Herkunft und Bedeutung von Namen | Ortsnamenregister |
| Entstehung der Orte und frühere Katastrophen | Geschichte |
| das Wetter eines bestimmten Tages | Chronik |
| reale Vorbilder und Quellen | Vorbildband |
| Zahlen und Lagen für andere Bände | bleiben hier; die anderen Bände verweisen |

**Ein Gebietsband mit eigenem Klimaabschnitt** behält eine Kurzfassung mit Verweis hierher.

---

## 10 · In der Weltdatenbank

**Die Formen sind verbindlich, weil die Erzeuger sie lesen** (`Leitfaden Dokumenttypen.md`,
Abschnitt 1.7).

| Gegenstand | Form | wird zu |
|---|---|---|
| **Zonen** | `### 2.n Name`, darunter fett begonnene Absätze | Notiz je Zone mit Kurztext und Stichworten |
| **Schutzgebiete** | im Abschnitt Schutzgebiete ein Absatz `**Name.** …`; Teilgebiete als `- **Name** (ca. … km², Lage)` | Notiz je Schutzgebiet |
| **Naturdenkmale** | Name fett, dazu Art, Alter und Ort im selben Satz | Notiz Naturdenkmale |
| **Berge, Gewässer, Wälder, Wiesen** | Name genau wie im Ortsnamenregister | Notiz je Name mit Fundstellen |
| **Klimawerte** | Tabellen aus Abschnitt 3 | Vorgabe für das Wetterwerkzeug der Welt |

**In einer neuen Welt** werden Zonen, Schutzgebiete und Lagen einmal in die Listen von
`natur_notizen.py` eingetragen. Ändern sich Klimawerte, wird das Wetterwerkzeug angeglichen.

---

## 11 · Checkliste

- [ ] Standen alle sechs Festlegungen aus Abschnitt 1 vor Kapitel 1?
- [ ] Hat der Kopf alle sechs Teile, auch den Steckbrief?
- [ ] Hat der Band genau die vier Kapitel in fester Reihenfolge?
- [ ] Stehen die Zonen in jeder Tabelle in derselben Reihenfolge?
- [ ] Folgen die Temperaturen der Höhe, und ist jede Abweichung begründet?
- [ ] Beantwortet jede Sonderlage ihre Pflichtfragen?
- [ ] Hat jede Zone alle sieben Teile?
- [ ] Ist jede Art recherchiert und jede Ausnahme eingetragen?
- [ ] Passen Gestein, Boden und Pflanzen in jeder Zone zusammen?
- [ ] Sind die Mindestzahlen der Schutzgebiete an der Quelle geprüft?
- [ ] Hat Kapitel 3 seine vier Absätze, und hat jede Reibung einen Anlass im Band?
- [ ] Ergeben die Klassen jeder Flächentabelle die Blattfläche?
- [ ] Stimmen die Zahlen in Kapitel 1 bis 3 gerundet mit Kapitel 4 überein?
- [ ] Ist alles, was der Text zählt, in der Karte eingezeichnet?
- [ ] Stehen reale Vorbilder nur im Vorbildband?
- [ ] Stehen Zonen, Schutzgebiete und Naturdenkmale in der Form aus Abschnitt 10?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Der Natur- und Klimaband ist fertig, wenn jedes Kapitel freigegeben ist, nichts mehr
*(Entwurf)* oder *(offen)* ist, alle Zahlen aus der Karte stammen, die Checkliste ganz
erfüllt ist und die Selbstprüfung der Weltdatenbank ohne Fehler läuft.
