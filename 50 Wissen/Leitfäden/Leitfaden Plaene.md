# Leitfaden Pläne

**Zweck dieses Dokuments:** festlegen, wie Pläne einer Welt gezeichnet, beschriftet,
geprüft und mit den Texten abgeglichen werden.

**Gegenstand:** alle maßstäblichen Zeichnungen — Übersichtskarten, Orts- und Stadtpläne,
Lagepläne, Geschossgrundrisse, möblierte Fassungen und Detailserien.

**Er regelt nicht:** Wappen und Fahrzeugdesigns. Sie gehören zu ihrem Buch — das Wappen
zum Gebietsband, das Fahrzeugdesign zum Organisationsband — und folgen deren Regeln.

**Die Grundregel steht im Leitfaden Worldbuilding: Bei Widerspruch zwischen Text und Plan
gilt der Plan.** Dieser Leitfaden sorgt dafür, dass der Plan das auch verdient.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; den Text, zu dem der Plan gehört (Gebäudebuch, Gebietsband); Regelbuch, Abschnitte 2 und 5 (vor dem Schreiben, Zahlen und Maße) |
| **2 · Rechnen** | in Metern anlegen, Möbel und Einbauten mit recherchierten realen Maßen, Flächen aus der Geometrie (Abschnitte 2 und 7) |
| **3 · Zeichnen** | als Skript, Maßstab, Palette, Nordpfeil, Maßstabsleiste, Türen mit Schwenkbogen, jedes Element mit Kommentar (Abschnitte 2 bis 6 und 10) |
| **4 · Prüfen** | rendern und ansehen; bei Grundrissen `--pruefen` ohne Befund (Abschnitt 9); Pläne untereinander abgleichen (Abschnitt 8); als Entwurf zeigen, erst nach Freigabe gilt der Plan (Ausnahme: Ausschnitte freigegebener Pläne, Abschnitt 11) |
| **5 · Abschließen** | Kommentare und `--liste` für die Datenbank (Abschnitt 11a), `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler und ohne Abweichung zwischen Plan und Buch, Checkliste (Abschnitt 12) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Zuschnitt, Raumaufteilung, Möblierung, Lage von Bäumen und Wegen, neue Farben für die Palette |
| **Der Auftraggeber entscheidet** | die Freigabe; jede Änderung, die einen freigegebenen Text mitzieht; jede neue Farbe in der Palette dieses Leitfadens |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Pläne heißt das:** Straßen haben Bäume, Plätze haben Grün, Höfe sind begrünt statt
zugepflastert, Ufer sind zugänglich, alte Bauten stehen noch, Gärten sind angelegt. Ein
Stadtplan zeigt eine Stadt, in der man gern unterwegs ist.

**Im Zweifel die grünere, erhaltenere Variante.**

**Fachliche Richtigkeit bleibt:** Maße, Durchgänge, Stellplätze und Erschließung
funktionieren wie in der Wirklichkeit.

**Reibung ist erlaubt, wenn sie einen Grund hat:** eine Baulücke oder Brache.

---

## 1 · Plangattungen

| Gattung | Zeigt | Wann |
|---|---|---|
| **Übersichtskarte** | Lage der Orte zueinander, Naturraum, Verbindungen | einmal je Ebene |
| **Orts- oder Stadtplan** | Teilgebiete, Straßen, wichtige Gebäude | je Ort |
| **Lageplan** | Grundstück, Zufahrt, Nebengebäude, Außenflächen | je Bauwerk mit eigenem Band |
| **Geschossgrundriss** | Räume, Maße, Türen, Fenster | je Geschoss |
| **Möblierte Fassung** | dasselbe Geschoss mit Einrichtung | bei jedem Bauwerk mit eigenem Band |
| **Detailserie** | Teilbereiche eines Bauwerks in größerem Maßstab | bei Bauwerken, die im Text ausführlich vorkommen |

---

## 2 · Maßstab

**Jeder Plan hat einen festen Maßstab, und er steht zweimal darin:**
- **als Kommentar im Quelltext**, mit der Umrechnung — etwa „1 m = 30 px"
- **sichtbar als Maßstabsleiste** mit Meterangabe

**Ohne Maßstab ist ein Plan eine Skizze.** Wer später etwas einzeichnen will, muss sonst
den Maßstab aus der Geometrie zurückrechnen.

### Standardmaßstäbe je Gattung

| Gattung | Maßstab | Umrechnung im Plan |
|---|---|---|
| **Geschossgrundriss und möblierte Fassung** | 1 : 50 | 1 m = 30 px |
| **Lageplan** | 1 : 200 | 1 m = 10 px |
| **Detailplan** | 1 : 100 bis 1 : 20 | nach Gegenstand, im Kommentar genannt |
| **Orts- oder Stadtplan** | 1 : 2.000 bis 1 : 5.000 | 1 px = 2 bis 5 m |
| **Übersichtskarte** | nach Fläche der Ebene | im Kommentar genannt |

**Innerhalb eines Projekts haben alle Pläne einer Gattung denselben Maßstab.** Nur so
lassen sich zwei Grundrisse nebeneinanderlegen und vergleichen.

**Vor dem Zeichnen wird gerechnet.** Räume werden in Metern angelegt und dann umgerechnet,
nicht frei geschätzt. **Möbel und Einbauten werden in realen Maßen gezeichnet** — die
Maße werden je Gegenstand recherchiert, nicht erinnert.

---

## 3 · Die Palette

**Jedes Projekt legt eine Farbpalette fest, und sie gilt für alle Pläne.** Ein Grundriss
verwendet dieselben Töne wie ein Stadtplan, nur weniger davon.

### Standardpalette

**Sie wird übernommen, sofern ein Projekt nicht bewusst eine eigene wählt.**

| Rolle | Farbe |
|---|---|
| Grün, Bäume, Wiesen | `#5f8a4a` |
| helles Grün, Freiflächen | `#8fa87a` |
| Dach, Ziegel dunkel | `#5a3521` |
| Dach, Ziegel hell | `#c07a52` |
| Wasser | `#2f6b9e` |
| Linien, Kontur dunkel | `#2a2622` |
| Schrift | `#1a1a1a` |
| Schrift, zweite Ebene | `#5a584f` |
| Schrift, dritte Ebene | `#7a766a` |
| Papier, Hintergrund | `#f4f1ea` |
| Weg, Sand, Pflaster | `#cbbfa2` |
| Bau, Boden, Erde | `#5c5442` |
| Akzent Rot | `#8a1216` |

**Wer eine Farbe braucht, die es nicht gibt, nimmt sie in die Palette auf** — im
Leitfaden, nicht nur im einen Plan. Sonst hat man nach zehn Plänen wieder sechzig Farben.

**Große Pläne tragen die Palette als Kommentarblock oben im Quelltext** — Übersichtskarten,
Orts- und Stadtpläne, Lagepläne mit Umgebung, Detailserien. Grundrisse brauchen ihn
nicht.

---

## 4 · Beschriftung und Orientierung

| Element | Regel |
|---|---|
| **Nordpfeil** | **in jedem Plan**, auch im Grundriss einer Wohnung |
| **Maßstabsleiste** | in jedem Plan, sichtbar, mit Meterangabe |
| **Schriften** | zwei je Projekt — eine für Beschriftungen, eine für Titel |
| **Schriftgrößen** | drei Stufen je Plan: Titel, Raum oder Bereich, Detail |
| **Legende** | Pflicht, sobald **mehr als fünf** Farben oder Symbole Bedeutung tragen |

**Beschriftung steht neben dem, was sie benennt, nicht darauf.** Wo das nicht geht, wird
sie verschoben, verkleinert oder abgesetzt — aber nie so, dass sie Inhalt verdeckt oder
eine andere Beschriftung überlappt.

**Der Nordpfeil ist auch im Grundriss nötig**, weil Fenster, Licht und Himmelsrichtungen
im Text beschrieben werden und sonst nicht zu prüfen sind.

---

## 5 · Türen und Fenster

**Türen werden mit Schwenkbogen gezeichnet**: das Türblatt als Linie, der Schwenkbereich
als Viertelkreis in Aufschlagrichtung.

**Warum:** Der Bogen zeigt auf einen Blick, **in welche Richtung die Tür aufschlägt** und
**ob ein Möbel im Weg steht**. Eine bloße Lücke in der Wand zeigt beides nicht — und ist
von einem Zeichenfehler nicht zu unterscheiden.

**Durchgänge ohne Tür** bleiben als Lücke, mit Kommentar im Quelltext.

**Fenster** sind ein heller, farbig abgesetzter Streifen in der Wand, in der Farbe der
Palette.

**Jede Tür und jeder Durchgang bekommt einen Kommentar**, wohin er führt. Dann lässt sich
beim Überarbeiten prüfen, ob er gewollt ist.

---

## 6 · Geschosse und Dächer

**Was durch das Haus geht, liegt in allen Geschossen an derselben Stelle:** Treppen,
tragende Wände, Schornsteine, Schächte, Leitungsstränge.

**Die Pläne mehrerer Geschosse haben denselben Maßstab und denselben Nullpunkt**, damit
man sie übereinanderlegen kann.

**Dachschrägen werden eingezeichnet** — als gestrichelte Linie dort, wo die Raumhöhe unter
ein nutzbares Maß fällt, mit Angabe der Höhe im Kommentar.

**Warum das wichtig ist:** Unter einer Dachschräge steht kein Schrank, kein Hochbett,
kein Schlagzeug mit Becken. Wer möbliert, muss wissen, wo die Höhe endet — und die
Grundfläche allein sagt das nicht.

**Abstellflächen unter der Schräge** werden als eigene Fläche geführt und nicht zur
Wohnfläche gerechnet.

---

## 7 · Flächen

**Die Flächenangabe im Plan folgt aus den gezeichneten Maßen.** Sie wird berechnet, nicht
geschätzt oder übernommen.

**Sie stimmt mit der Flächentabelle im Gebäudebuch überein.** Beide stehen gegenseitig in
der „Zieht mit"-Liste.

**Ändert sich ein Raum**, wird die Fläche neu gerechnet — und mit ihr die Summe des
Geschosses und des Gebäudes.

---

## 8 · Pläne untereinander abgleichen

**Dasselbe Gebäude erscheint in mehreren Plänen** — im Stadtplan, im Lageplan, in den
Grundrissen. **In allen muss es übereinstimmen:**

| Merkmal | Muss gleich sein in |
|---|---|
| **Umriss und Ausrichtung** | Orts- oder Stadtplan, Lageplan, Grundriss |
| **Lage von Toren, Eingängen, Zufahrten** | Lageplan, Grundriss |
| **Zahl und Lage der Stellplätze** | Lageplan, Grundriss, Gebäudebuch, Organisationsband |
| **Himmelsrichtung** | alle, über den Nordpfeil |

**Ändert sich eines davon, laufen alle Pläne mit, in denen es vorkommt.** Das ist die
„Zieht mit"-Liste für Pläne und steht im jeweiligen Gebäudebuch.

**Bei Widerspruch zwischen zwei Plänen gilt der mit dem größeren Maßstab** — der
Grundriss vor dem Lageplan, der Lageplan vor dem Stadtplan.

---

## 9 · Möblierte und unmöblierte Fassung

**Beide Fassungen werden immer zusammen geändert.** Eine Wand, eine Tür, ein Fenster, das
in der einen Fassung verschoben wird, wird es auch in der anderen.

**Die möblierte Fassung wird beim Schreiben benutzt** und veraltet deshalb am
schnellsten. Wer im Text einen Gegenstand aufstellt, prüft am Plan, ob dort Platz ist,
und trägt ihn nach.

**Möbel stehen nicht in Schwenkbögen, nicht vor Fenstern ohne Grund und nicht unter
Dachschrägen, die zu niedrig sind.**

**Durchgänge werden freigehalten** — mindestens so breit, dass ein Mensch hindurchpasst,
und in Durchgangszimmern entlang des tatsächlichen Wegs.

**Jedes Grundriss-Skript hat eine Prüfung `--pruefen`.** Sie rechnet die Regeln dieses
Abschnitts an der möblierten Fassung nach und meldet jeden Verstoß:

- Möbel ganz im Raum, nicht in Schwenkbögen, nicht in Schornstein, Kamin, Treppe,
  Treppenauge oder Schacht
- Durchgang vor jeder Tür frei
- keine hohen Möbel vor Fenstern, keine Möbel unter zu niedrigen Dachschrägen
- keine Überschneidungen zwischen Möbeln
- je Raum ein freier Weg von mindestens **0,75 m** zwischen allen Türen, auch Außen- und
  Balkontüren, und zu den Bettseiten

**Die möblierte Fassung gilt erst, wenn `--pruefen` keinen Befund meldet.**

---

## 10 · Zeichnen, Prüfen, Überarbeiten

**Jeder Bereich bekommt einen Kommentar im Quelltext** — Raum, Gebäudeteil, Außenfläche,
Symbol. Ohne Kommentare lässt sich ein Plan nachträglich kaum ändern.

**Nach jeder Änderung wird gerendert und angesehen.** Überlappende Beschriftungen, Möbel
in Türen, unerreichbare Räume und verdeckte Inhalte findet man nur im Bild, nicht im
Quelltext.

**Artefakte werden nicht vererbt.** Wird ein Plan überarbeitet oder kopiert, werden
Altlasten geprüft statt übernommen — Türen ins Nichts, doppelte Beschriftungen, Linien
ohne Bedeutung. Sonst wandern sie durch alle Folgepläne.

**Was bei der Prüfung auffällt, wird gemeldet**, auch wenn es mit der laufenden Änderung
nichts zu tun hat.

---

## 11 · Detailserien

**Freigabe:** Ein Ausschnitt aus einem Plan, der schon freigegeben ist, braucht keine eigene Freigabe, solange er nichts Neues zeigt; gemeldet werden nur Widersprüche. Alles, was Räume, Wände oder Möbel neu festlegt, braucht die Freigabe des Auftraggebers: Grundrisse, möblierte Fassungen und die Gesamtkarte, auch wenn sie „Detailplan“ heißen.

**Mehrere Pläne eines einzigen Bauwerks bekommen einen Übersichtsplan**, in dem die
Ausschnitte der Detailpläne markiert und nummeriert sind.

**Dateinamen tragen die Nummer und den Bereich:** `<Bauwerk>_Detail_<Nr>_<Bereich>.svg`.

**Alle Pläne einer Serie haben denselben Maßstab**, außer wo ein Bereich ausdrücklich
größer gezeigt werden muss — dann steht der abweichende Maßstab im Kommentar und an der
Leiste.

---

## 11a · In der Weltdatenbank

**Die Weltdatenbank liest die Pläne über ihre Skripte und Quelltexte.** Der Plan bleibt
maßgeblich; was die Datenbank daraus liest, ist eine Abschrift. Bei Widerspruch zwischen
Plan und Band gilt der Plan (Abschnitt 8).

| Plan | Form | wird in der Datenbank zu |
|---|---|---|
| **Orts- oder Stadtplan** | jedes Element mit Bedeutung trägt direkt dahinter einen Kommentar: `<!-- ST-07 Name … -->` mit der Nummer aus dem Bauwerksverzeichnis oder `<!-- Name: … -->`; Gebäude mit Adresse nennen sie im Kommentar als `Straße Hausnummer`; Beschriftungen schreiben den Namen genau wie der Kanon | Lage jedes Dings in Metern, Entfernungen und Wege |
| **Hausnummern** | werden vom Kartenskript gezeichnet und als Beschriftung ausgegeben; die Zuordnung zur Straße führt das Straßenregister der Welt (Datendatei in `Werkzeuge/`). Eine Nummer wird im Kartenskript geändert, nicht nur im Register | Hausnummern mit Straße und Lage; die Prüfung vergleicht die Adressen der Bände mit dem Plan |
| **Straßenverläufe** | im Straßenregister je Straße als Linienzug | Straßen mit Verlauf; daraus Lage an der Straße |
| **Themenkarten** | Flächen in der Farbe ihrer Klasse; in der Legende folgt auf jedes Farbfeld sein Text | Zonen mit Klasse; Abfrage, in welcher Zone ein Ort liegt |
| **Geschossgrundrisse** | ein Skript je Bauwerk in `Plaene/<Bauwerk>/`, Ordner wie der Name des Buchs; mit `--liste` gibt es je Raum eine Zeile `Gebäude  Geschoss  Raum  15.1 m²  Wohnfläche  15.1 m²`, Nebenflächen mit `(Nebenfläche)`; Raumnamen wie im Buch | Räume mit Flächen; die Prüfung vergleicht sie mit Kapitel 3 und 4 des Buchs |
| **Detailserien** | Maßangaben als `Vorhalle 19,2 × 9,1 m` | Maße der Teilbereiche |

**Ein neuer Plan** bekommt mit seinem ersten Stand seine Lesestelle in der Datenbank;
danach wird die Datenbank neu gebaut, und die Prüfung der Pläne läuft.

---

## 12 · Checkliste

- [ ] Steht der Maßstab als Kommentar und als sichtbare Leiste im Plan?
- [ ] Entspricht er dem Standardmaßstab der Gattung?
- [ ] Wurde vor dem Zeichnen in Metern gerechnet, mit recherchierten Möbelmaßen?
- [ ] Sind nur Farben der Projektpalette verwendet?
- [ ] Hat ein großer Plan den Palettenkommentar oben?
- [ ] Gibt es einen Nordpfeil?
- [ ] Gibt es eine Legende, wenn mehr als fünf Farben oder Symbole Bedeutung tragen?
- [ ] Überlappt oder verdeckt keine Beschriftung etwas?
- [ ] Haben alle Türen einen Schwenkbogen, und hat jede einen Kommentar?
- [ ] Liegen Treppen und tragende Wände in allen Geschossen an derselben Stelle?
- [ ] Sind Dachschrägen eingezeichnet?
- [ ] Folgen die Flächen aus der Geometrie und stimmen mit dem Gebäudebuch überein?
- [ ] Stimmt das Gebäude mit Stadtplan und Lageplan überein?
- [ ] Wurden möblierte und unmöblierte Fassung gemeinsam geändert?
- [ ] Meldet `--pruefen` keinen Befund?
- [ ] Wurde nach der Änderung gerendert und angesehen?
- [ ] Wurden Artefakte geprüft statt übernommen?
- [ ] Ist überall die grünere, erhaltenere Variante gewählt worden?
- [ ] Hat jedes Element mit Bedeutung seinen Kommentar, und gibt jedes Grundrissskript mit `--liste` seine Räume aus?
- [ ] Ist die Datenbank neu gebaut, und läuft die Prüfung der Pläne ohne Fehler?

---

## Fertig

Ein Plan ist fertig, wenn er freigegeben ist, gerendert und angesehen wurde, bei
Grundrissen `--pruefen` keinen Befund meldet, er mit den anderen Plänen und dem Text
übereinstimmt, die Checkliste ganz erfüllt ist und die Selbstprüfung der Weltdatenbank
ohne Fehler läuft.
