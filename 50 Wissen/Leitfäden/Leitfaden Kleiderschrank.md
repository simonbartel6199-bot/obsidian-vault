# Leitfaden Kleiderschrank

**Zweck dieses Dokuments:** *(Entwurf)* festlegen, wie aus Bildmaterial einer Figur ihr
Kleiderschrank-Dokument entsteht — Stilbeschreibung, Farbpalette und das Inventar aller
Stücke.

**Gegenstand:** je Figur eine Markdown-Datei im Ordner `Garderobe/` der Welt.

**Er regelt nicht:** das Aussehen der Figur (Leitfaden Vollprofil, Kapitel II), Bildprompts
(Leitfaden Personenprompts) und die Prompt-Sammlung als Seite (Leitfaden
Kleiderschrank HTMLs).

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Vollprofil der Figur, Kapitel II (Stil, veränderliche Merkmale) |
| **2 · Sammeln und sortieren** | Bildmaterial des Auftraggebers zusammenziehen und aussortieren (Abschnitt 2, Schritte 01 und 02) |
| **3 · Beschreiben** | jedes Element einzeln in der festen Reihenfolge seines Kapitels, Marken nur mit sichtbarem Beleg (Schritte 03 und 04, Abschnitt 3) |
| **4 · Deuten** | Cluster, Gesamteindruck und Palette erst danach (Schritte 05 und 06) |
| **5 · Ablegen** | Datei in der Form aus Abschnitt 4 und 6a: `Garderobe/Kleiderschrank <Vorname Nachname>.md`, Kopf mit `figur: <Kennung>` und `dokumentart`; als Entwurf im Chat, erst nach Freigabe in den Vault |
| **6 · Abschließen** | `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 7) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Kategorien, Beschreibungen, Cluster, Gesamteindruck, Palette |
| **Der Auftraggeber entscheidet** | das Bildmaterial; die Freigabe; jedes Stück, das nicht im Bildmaterial steht |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt auch im Bild.

**Für den Kleiderschrank heißt das:** beschrieben wird, was die Bilder zeigen. Wertungen
stehen nur im Gesamteindruck (Abschnitt 3).

---

## 1 · Aufbau des Dokuments

*Ein Kleiderschrank-Dokument ist eine Markdown-Datei aus acht Teilen. Jeder Teil beantwortet genau eine Frage – wer sie vermischt, bekommt ein Dokument, das sich liest wie eine Einkaufsliste.*

**1 · Titelblock – „Um wen geht es?“**
Name als Titelzeile, darunter der Untertitel „Stilbeschreibung & Farbpalette“ und eine Reihe kleiner Farbpunkte mit Farbnamen. Die Punkte sind die Kurzfassung des ganzen Dokuments: zehn bis zwölf, exakt die Farben der späteren Palette.

**2 · Stilbeschreibung – „Was für ein Typ ist das?“**
Drei bis sechs thematische Cluster mit je einem kurzen Absatz, dazu ein abschließender Kasten „Gesamteindruck“. Hier wird interpretiert, nicht aufgezählt: Welche Gruppe bildet das Rückgrat, welche Stücke sind bewusste Ausreißer, was ist nur Beiwerk? Frisuren und Tattoos gehören dazu – sie definieren den Stil mit.

**3 · Farbpalette – „Woraus besteht der Schrank farblich?“**
Zehn bis zwölf Farben als Tabelle, jede mit Namen, Wert und Fundstelle. Darunter ein Kasten „Kernpalette“, der die Farben in Basis, Akzente und Herkunft sortiert. Ohne Fundstelle ist eine Farbe wertlos – erst die Zuordnung macht sie überprüfbar.

**4 · Schuhe – „Worauf steht der Look?“**
Jedes Paar einzeln, nach demselben Schema wie das Inventar: Kennung, Titel, Beschreibung, Markenzeile.

**5 · Accessoires – „Was ergänzt die Kleidung?“**
Schmuck, Taschen, Brillen, Uhren, Gürtel, Kopfbedeckungen. Jedes Stück einzeln, nach demselben Schema wie das Inventar.

**6 · Frisuren – „Wie wird das Haar getragen?“**
Jede Frisur mit Namen und Beschreibung: Länge, Technik, Scheitel, Detail. Das Kapitel beginnt immer mit dem Hinweis, dass die Frisuren *als Ergänzung zu offen getragenem Haar – keine davon ist verbindlich* gedacht sind.

**7 · Tattoos – „Was trägt die Person dauerhaft?“**
Jedes Tattoo mit Motiv, Stil, Farbigkeit und Platzierung. Ein Sleeve liegt fest auf einem ganzen Arm; kleinere Tattoos bekommen je eine benannte Stelle, die Stellen überlappen sich nicht.

**8 · Inventar im Detail – „Was genau ist drin?“**
Die Liste aller Kleidungsstücke, gruppiert nach Kategorien, mit je einer Beschreibung und einer Markenzeile. Dieser Teil ist – zusammen mit Teil 4 bis 7 – die Belegsammlung für alles, was vorher behauptet wurde.

> **Faustregel**
> Teil 2 und 3 dürfen nichts enthalten, was in Teil 4 bis 8 nicht belegt ist. Wenn in der Stilbeschreibung „mehrere nahtlose Sport-Sets“ steht, müssen im Inventar auch mehrere davon einzeln stehen.

---

## 2 · Schritt für Schritt

*Der Weg von einem Ordner voller Screenshots zur fertigen Datei – in sechs Schritten.*

**01 · Bildmaterial sammeln**
Alle Bilder an einem Ort zusammenziehen. Zwanzig bis fünfzig aussagekräftige Bilder reichen – mehr Material macht das Dokument nicht besser, nur länger.
*Ergebnis: ein Ordner, eine Bildmenge, eine Zahl für die Fußnote.*

**02 · Aussortieren**
Aussortiert werden Duplikate, Deko und Bilder ohne verwertbaren Inhalt. Frisuren, Tattoos, Schuhe und Accessoires bleiben drin – sie bekommen eigene Kapitel. Was aussortiert wird, zählt nicht mit, wird aber in der Fußnote erwähnt.
*Ergebnis: die tatsächliche Auswertungsmenge, z. B. „15 Kleidungsstücke, 4 Paar Schuhe, 6 Accessoires, 3 Frisuren und 2 Tattoos aus 30 Bildern“.*

**03 · Zuordnen & Kategorien bilden**
Zuerst kommt jedes Element in sein Kapitel: Kleidung, Schuhe, Accessoires, Frisuren oder Tattoos. Danach wird die Kleidung in vier bis sechs Kategorien sortiert. Die Kategorien ergeben sich aus dem Material, sie werden nicht vorher festgelegt.

Einige Zuordnungen stehen fest: Bodysuits gehören zu den Oberteilen, Motorradkleidung bildet eine eigene Kategorie. Sportbekleidung wird nach Sportart gruppiert – Lauf-, Rad-, Yogabekleidung –, wenn eine Sportart genug Stücke für eine eigene Kategorie liefert; sonst kommt sie gemeinsam unter Sportbekleidung. Entscheidend ist, wo ein Stück getragen wird, nicht wofür es gemacht ist: Leggings, die sichtbar im Alltag getragen werden, gehören zur Alltagskleidung.
*Ergebnis: die Gliederung aller Kapitel.*

**04 · Jedes Element einzeln beschreiben**
Jede Beschreibung folgt der festen Reihenfolge ihres Kapitels:

- Kleidung, Schuhe, Accessoires: Farbe → Schnitt → Material → Detail, dazu eine Markenzeile
- Frisuren: Länge → Technik → Scheitel → Detail
- Tattoos: Motiv → Stil → Farbigkeit → Platzierung

Erst wenn alle Einzelbeschreibungen stehen, wird interpretiert.
*Ergebnis: Teil 4 bis 8.*

**05 · Muster erkennen & Stil benennen**
Die Kategorie mit den meisten Stücken ist ein Anhaltspunkt für das Rückgrat, keine Regel: Funktionale oder situative Kleidung wie Rad- oder Motorradausrüstung bildet kein Rückgrat, auch wenn sie viele Stücke hat. Was herausfällt, sind die Kontrapunkte. Schuhe und Accessoires runden meist ab. Frisuren und Tattoos fließen ebenfalls ein – als eigener Cluster, als Kontrapunkt oder als Abrundung. Daraus entstehen die Cluster und der Gesamteindruck.
*Ergebnis: Teil 2.*

**06 · Farben ziehen & Datei schreiben**
Aus den Beschreibungen von Kleidung, Schuhen und Accessoires die Farben herausziehen, ähnliche Töne zu einer Farbe zusammenfassen, nach Häufigkeit ordnen und jeder Farbe ihre Fundstelle zuordnen. Zum Schluss alles in der Reihenfolge der acht Teile in die Markdown-Datei schreiben.
*Ergebnis: Teil 3, die Farbpunkte im Titelblock und die fertige Datei.*

---

## 3 · Schreibregeln

*Der Ton entscheidet, ob das Dokument wie eine Stilanalyse wirkt oder wie ein Kassenbon. Diese sieben Regeln tragen den gesamten Text.*

**Beschreiben statt bewerten**
„Bauchfreie Bralettes, High-Waist-Shorts und Leggings mit Scrunch-Naht“ – nicht „sehr sportlicher, schöner Look“. Wertungen sind nur im Gesamteindruck erlaubt, und auch dort sparsam.

**Marken nur, wenn sie erkannt werden**
Gilt für Kleidung, Schuhe und Accessoires. Eine Marke wird nur genannt, wenn Logo oder Schriftzug auf dem Bild zu sehen ist – mit Angabe, woran man es erkennt: „Marke: TEVEO (Schriftzug auf Bund sichtbar)“. Ist keine Marke erkennbar, bleibt die Markenzeile leer, ohne Vermerk. Nie raten. Frisuren und Tattoos haben keine Markenzeile.

**So genau wie möglich, so kompakt wie möglich**
Jede Beschreibung folgt der festen Reihenfolge ihres Kapitels (siehe Schritt 04). Sie darf so viele Sätze haben, wie das Stück braucht – aber kein Wort mehr.

- Kleidung: „Schwarz, hoher gerippter Bund, körpernahe Passform, nahtlose Verarbeitung.“
- Frisur: „Schulterlang, lockerer Fischgrätzopf, Seitenscheitel, einzelne gelöste Strähnen an der Stirn.“
- Tattoo: „Pfingstrosenranke, Fineline, schwarz-grau, linker Unterarm innen.“

**Farben brauchen eine Fundstelle**
Jede Farbe der Palette nennt das Stück, aus dem sie stammt – „Petrolgrün · ATHLETIC Leggings“. Kommt eine Farbe mehrfach vor, werden die Stücke aufgezählt: „Schwarz · Bike-Shorts, Sonnenbrille, Badeanzug“. Fundstellen kommen nur aus Kleidung, Schuhen und Accessoires. Ähnliche Töne werden zu einer Farbe zusammengefasst – „Cremeweiß · Leinenhemd, Boxy-Shirt, Ledersneaker“ statt je eine Zeile für Creme und Weiß. Der Palettenname ist dann der Name der Gruppe; im Eintrag selbst bleibt das genaue Farbwort stehen.

**Rückgrat und Ausreißer benennen**
Der Gesamteindruck folgt einer festen Formel: Was bildet das Rückgrat + was sind die Kontrapunkte + was rundet ab. In einem Satz, höchstens zwei. Das Rückgrat kommt aus der Kleidung; Frisuren und Tattoos können Kontrapunkt oder Abrundung sein.

**Feste Hinweise wortgleich übernehmen**
Der Hinweis im Frisurenkapitel steht in jedem Dokument im selben Wortlaut: *„als Ergänzung zu offen getragenem Haar – keine davon ist verbindlich“*. Er wird nicht umformuliert und nicht gekürzt.

**Transparenz in der Fußnote**
Am Ende steht, worauf das Dokument beruht: wie viele Bilder vorlagen, wie viele Elemente je Kapitel ausgewertet wurden und was bewusst nicht mitgezählt wurde.

---

## 4 · Form der Datei

*Das Ergebnis ist eine Markdown-Datei. Die Struktur trägt das Dokument, nicht das Layout.*

**Datei**
Eine einzelne `.md`-Datei in UTF-8, benannt nach dem Muster `Kleiderschrank <Vorname Nachname>.md` im Ordner `Garderobe/` (Abschnitt 6a). Kein HTML, keine eingebetteten Bilder, keine Links im Text.

**Überschriften**
Drei Ebenen, mehr nicht:

- `#` – die Titelzeile: `# Kleiderschrank Vorname Nachname`
- `##` – je Kapitel, mit arabischer Zahl: `## 4 · Schuhe`
- `###` – je Kategorie, mit römischer Zahl: `### I · Oberteile`

**Titelblock**
Unter der Titelzeile der Untertitel **Stilbeschreibung & Farbpalette** fett, darunter die Palette als Reihe von `●` mit Farbnamen, getrennt durch `·`. Markdown stellt keine Farbe dar – die Werte stehen in der Palettentabelle.

**Einleitungssatz**
Auf jede Kapitelüberschrift folgt ein kursiver Einleitungssatz, dann der Inhalt.

**Einträge**
Kennungszeile fett, darunter die Beschreibung, darunter – falls vorhanden – die Markenzeile. Die drei stehen direkt untereinander; Kennungs- und Beschreibungszeile enden mit zwei Leerzeichen, damit jeder Renderer sie umbricht. Dasselbe gilt für die Cluster der Stilbeschreibung.

**Tabellen**
Zwei Tabellen kommen vor: die Farbpalette mit den Spalten Farbe (fett, Versalien), Wert (Hex) und Fundstelle (kursiv), und die Platzierungsübersicht der Tattoos mit den Spalten Stelle und Tattoo.

**Kästen**
Faustregel, Gesamteindruck und Kernpalette stehen als Zitatblock (`>`) mit fetter erster Zeile.

**Trennlinien**
Zwischen zwei Kapiteln steht eine Trennlinie (`---`), innerhalb eines Kapitels keine.

**Fußnote**
Nach der letzten Trennlinie ein kursiver Absatz mit den Angaben aus der Schreibregel „Transparenz in der Fußnote“.

> **Bewusst weglassen**
> Keine Fotos, keine Preise, keine Links, keine Logos – und keine Schrift- oder Farbvorgaben: Wie die Datei aussieht, entscheidet der Renderer. Das Dokument beschreibt einen Stil – es verkauft ihn nicht.

**Optional · späterer PDF-Satz**
Wird aus der Datei später ein A4-PDF gesetzt, gelten diese Vorgaben: Basisfarben Papier `#F4E9D8`, Kasten `#F8F2E7`, Tinte `#352C22`, Rost `#9C5F32`, Wein `#6E1F2B`, Linie `#C9B48C`, bei Bedarf pro Person angepasst; zwei bis drei individuell gewählte Schriften für Überschriften, Fließtext und optional Zwischentitel; A4 hoch und randlos mit 5 mm Innenabstand, Blocksatz mit zentrierten Titeln; Satz als HTML mit CSS, gerendert per Chromium. Für die Markdown-Fassung ist davon nichts nötig.

---

## 5 · Vorlage · Teil 1–2

*Zum Ausfüllen. Die Notizen hier sind die Rohfassung – der endgültige Text entsteht daraus in der Datei.*

**Titelblock**
Name · Untertitel · zehn bis zwölf Farbpunkte mit Namen (identisch mit der Palette)

**Datei**
Dateiname: `Kleiderschrank ……….md`

**Grunddaten**
Bilder gesamt: ……
Davon ausgewertet: Kleidung …… · Schuhe …… · Accessoires …… · Frisuren …… · Tattoos ……
Nicht mitgezählt: Duplikate, Deko, Bilder ohne verwertbaren Inhalt ……

**Stilbeschreibung · Cluster**
Drei bis sechs Cluster. Je Cluster: Überschrift, dann ein bis zwei Sätze nach dem Muster „Was ist da + in welchen Farben + welche Schnitte/Materialien + welche Wirkung“. Frisuren und Tattoos mit einbeziehen.

**Gesamteindruck**
Rückgrat + Kontrapunkte + Abrundung, in einem Satz.

---

## 6 · Vorlage · Teil 3–8

*Farbpalette und Einträge. Die Palette wird zuletzt gefüllt – sie ergibt sich aus den Einzelbeschreibungen.*

**Farbpalette**
Zehn bis zwölf Zeilen, nach Häufigkeit geordnet, Fundstellen nur aus Kleidung, Schuhen und Accessoires.

| Farbe | Wert | Fundstelle |
|---|---|---|
| **FARBNAME** | #RRGGBB | *Stück, Stück* |

> **Kernpalette**
> Welche Farben bilden die Basis, welche sind Akzente, woher kommen die Ausreißer?

**Kennungen**
Kapitel tragen arabische Zahlen, Kategorien römische Zahlen, Einträge Kleinbuchstaben innerhalb ihrer Kategorie:

- mit Kategorien: **8 · I · a**, **8 · I · b**, **8 · II · a**
- ohne Kategorien: **6 · a**, **6 · b**

**Eintragsschema · Kleidung, Schuhe, Accessoires**
Für jedes Stück ein Eintrag nach diesem Muster – gruppiert nach Kategorie.

```
**8 · I · a · BEZEICHNUNG DES STÜCKS**
Farbe, Schnitt, Material, Detail – so genau und kompakt wie möglich.
Marke: … (woran erkennbar)
```

Die Markenzeile entfällt ganz, wenn keine Marke erkannt wird.

**Eintragsschema · Frisuren**
Das Kapitel beginnt mit dem Pflichthinweis: *„als Ergänzung zu offen getragenem Haar – keine davon ist verbindlich“*.

```
**6 · a · NAME DER FRISUR**
Länge, Technik, Scheitel, Detail.
```

**Eintragsschema · Tattoos**

```
**7 · a · MOTIV**
Motiv, Stil, Farbigkeit, Platzierung.
```

Dazu die Platzierungsübersicht als Tabelle: Sleeve → Arm links / Arm rechts · jede weitere Stelle namentlich, jede nur einmal.

---

## 6a · In der Weltdatenbank

**Jeder Kleiderschrank einer Welt wird von der Weltdatenbank gelesen** (Leitfaden
Worldbuilding, Abschnitt 3a). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Datei** | `Garderobe/Kleiderschrank <Vorname Nachname>.md` im Ordner der Welt; im Kopf `figur: KENNUNG` der Person und `dokumentart: kanon` | Kleiderschrank der Person |
| **Gliederung** | Kapitel `## n · Kapitel`, Gruppen darin `### I · Gruppe` | Kategorie jedes Stücks |
| **Stück** | je Stück eine fette Zeile mit Kennung und Titel `**4 · a · LAUFSCHUH SCHWARZ**`, in der nächsten Zeile die Beschreibung | Kleidungsstück mit Kennung, Kategorie und Beschreibung; Wärme geschätzt (luftig, mittel, warm) aus Titel und erstem Satz |
| **Nicht als Stück** | Stilbeschreibung, Farbpalette, Frisuren und Tattoos | gelesen nur als Text |

**In Szenen** prüft der Faktenabgleich jedes genannte Stück und seine Farbe gegen den
Kleiderschrank der Figur, und ob es zu Wetter und Anlass passt (Leitfaden Storytelling,
C6a).

---

## 7 · Checkliste

*Vor dem Abspeichern durchgehen. Wenn ein Punkt nicht erfüllt ist, fehlt dem Dokument entweder ein Beleg oder eine Aussage.*

**Vollständigkeit**

- [ ] Jedes Element in Teil 4 bis 8 hat Kennung, Titel und Beschreibung; Kleidung, Schuhe und Accessoires zusätzlich eine Markenzeile, sofern eine Marke erkannt wurde.
- [ ] Die Kennung folgt dem Schema Kapitel · Kategorie · Eintrag.
- [ ] Jedes Stück steht als fette Zeile mit Kennung und Titel, die Beschreibung darunter, und der Kopf nennt die Kennung der Figur (Abschnitt 6a).
- [ ] Jede Kategorie enthält mindestens zwei Einträge – sonst gehört das Stück in eine andere Gruppe.
- [ ] Jede Farbe der Palette taucht mit ihrer Fundstelle in Teil 4, 5 oder 8 auf.
- [ ] Die Farbpunkte im Titelblock entsprechen der Palette.
- [ ] Das Frisurenkapitel beginnt mit dem Pflichthinweis im genauen Wortlaut.
- [ ] Der Sleeve liegt auf einem ganzen Arm, die übrigen Tattoo-Stellen überschneiden sich nicht.
- [ ] Die Fußnote nennt Bildzahl, ausgewertete Elemente je Kapitel und Ausschlüsse.

**Form**

- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?
- [ ] Die Datei ist reines Markdown: kein HTML, keine Bilder, keine Links.
- [ ] Überschriften nur in drei Ebenen, Kapitel arabisch, Kategorien römisch.
- [ ] Palette und Tattoo-Platzierung als Tabelle; Faustregel, Gesamteindruck und Kernpalette als Zitatblock.
- [ ] Kennungs- und Beschreibungszeilen enden mit zwei Leerzeichen, Kapitel sind durch `---` getrennt.

**Stimmigkeit**

- [ ] Jede Behauptung der Stilbeschreibung ist durch Einträge in Teil 4 bis 8 gedeckt.
- [ ] Der Gesamteindruck nennt Rückgrat, Kontrapunkte und Abrundung; das Rückgrat kommt aus der Kleidung, nicht aus situativer Funktionskleidung.
- [ ] Frisuren und Tattoos sind in der Stilbeschreibung berücksichtigt.
- [ ] Ähnliche Farbtöne sind zu einer Farbe zusammengefasst; die Einträge behalten ihr genaues Farbwort.
- [ ] Sportbekleidung ist nach Tragekontext zugeordnet, nicht pauschal.
- [ ] Keine Marke ohne sichtbaren Beleg.
- [ ] Keine Wertungen außerhalb des Gesamteindrucks.

**Typische Fehler** (keine Prüffragen, sondern Warnungen)

- Aufzählung statt Analyse – die Stilbeschreibung wiederholt nur die Einträge.
- Erfundene Marken – ein Schnitt sieht nach einer Marke aus, das Logo fehlt aber.
- Vermerke statt leerer Markenzeile – „kein Logo erkennbar“ hat im Dokument nichts zu suchen.
- Zu viele Farben – über zwölf Zeilen wird die Palette beliebig; ähnliche Töne zusammenfassen.
- Fehlende Ausreißer – wenn alles zum Rückgrat gehört, wurde zu grob geclustert.
- Falsch aussortiert – Frisuren, Tattoos, Schuhe oder Accessoires weggelassen statt in ihren Kapiteln erfasst.

> **Zum Schluss**
> Ein gutes Kleiderschrank-Dokument liest sich in fünf Minuten und lässt sich in zehn Minuten überprüfen. Alles, was länger dauert, gehört gekürzt.

---

## Fertig *(Entwurf)*

Ein Kleiderschrank ist fertig, wenn er freigegeben ist, jede Behauptung der
Stilbeschreibung im Inventar belegt ist, die Checkliste ganz erfüllt ist und die
Selbstprüfung der Weltdatenbank ohne Fehler läuft.
