# Leitfaden Storytelling

**Zweck dieses Dokuments:** festlegen, wie aus einem Kanon Geschichte wird — wie erzählt
wird, wie ein Kapitel aufgebaut ist, wie Zeit geführt wird und was beim Schreiben
geprüft wird.

**Er regelt nicht, was in der Welt wahr ist** — das steht in den Kanondokumenten. Wie eine
Figur klingt, steht im **Leitfaden Dialogregeln**; was zwischen Figuren besteht, in den
**Beziehungsnetzen**.

**Die Werte eines Projekts** — Startpunkt, Hauptfiguren, Wohnorte, Wege, Sonnenzeiten,
Kalenderquellen, Startpaket — stehen im **Projektblatt Storytelling** der jeweiligen Welt.

**Die Regeln Storytelling und die Dialogregeln einer Welt formuliert Claude für sich selbst:**
Sie sind Arbeitsregeln für Claude und stehen in der Form, die Claude am schnellsten und
sichersten verarbeitet — dicht, als Regelliste, in jedem Satzbau und jeder Struktur. Inhalt
und Kapitelüberschriften bleiben, weil andere Dokumente auf sie verweisen.

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Einmal je Sitzung lesen** | diesen Leitfaden, Leitfaden Dialogregeln, das Projektblatt Storytelling und das Projektblatt Dialog der Welt (C0) |
| **2 · Vor dem Tag** | `python3 termine.py tagesplan JJJJ-MM-TT` — Übersicht der Termine des Tages, nur im Chat (B6) |
| **3 · Vor jedem Abschnitt** | Szenenpaket `python3 szene.py --zeit "JJJJ-MM-TT HH:MM" --ort "<Ort>" --figuren "<Namen>"`: Ort, Besetzung, Termine, Öffnungszeiten, Wetter, Licht, Kleidung, Dinge, was jede Figur erlebt und weiß; dazu die Stellen, die das Paket nicht abdeckt (C0); bei mehreren Strängen die Zeitleiste (B7) |
| **4 · Schreiben** | genau ein Abschnitt je Antwort, 400 bis 550 Wörter (B6), Überschrift, Strangüberschrift, Ereigniszeile und Uhrzeit-Vermerk in der Form aus B2, B7 und C6a; Handwerk nach Teil A |
| **5 · Prüfen vor dem Zeigen** | `python3 kapitel_pruefen.py "<Kapitelnotiz>" --abschnitt …` (mit Faktenabgleich) ohne offenen Befund; Selbstcheck nach C5 |
| **6 · Nach dem Kapitel** | Rückspeisungen (C3), Nachrichtenprotokoll (C4), Chronik; Datenbank neu bauen, ihre Prüfungen ohne Offenes; Checkliste (C7) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schreibt ohne Rückfrage** | den Abschnitt nach der Vorgabe; die genaue Uhrzeit bei einer ungefähren Zeitangabe (B6); Chronik- und Protokollzeilen zum Erzählten |
| **Claude fragt kurz nach** | bei einer Vorgabe ohne Zeitbezug; nach dem Ende des Tages einer Figur; Rückspeisungen, die eine Bestätigung brauchen, nur als Fragekarte (C3) |
| **Der Autor entscheidet** | was passiert (nichts wird zugespitzt, was nicht bestellt ist, A7); wann der Erzähltag endet (B6); jede Rückspeisung, die Kanon ändert |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Geschichten heißt das:** Abschnitt A7 — die Welt ist freundlich, die Figuren sind
fähig, Konflikte heben sich vom Grundton ab.

---

# Teil A · Erzählhandwerk

## A1 · Grundprinzip

**Die Nachschlagewerke sind das Fundament, nicht der Text.** Sie legen fest, was wahr ist
— nicht, wie es klingt, wenn jemand es tut, sieht oder erlebt.

**Die Testfrage für jeden Satz:** Würde ein Mensch, der das gerade selbst erlebt oder tut,
so darüber nachdenken?

**Wissen zeigt sich durch Beiläufigkeit, nicht durch Vollständigkeit.** Eine Figur, die
alles korrekt und vollständig benennt, wirkt wie ein Handbuch mit Namen. Eine Figur, die
die Hälfte sagt und den Rest tut, wirkt kompetent.

**Der Kanon bleibt unsichtbar.** Klingt eine Zeile, als könnte sie auch im
Nachschlagewerk stehen, wird sie gestrichen oder umgeschrieben.

**Recherche und Schreiben sind zwei Schritte.** Die Recherche darf im Text nicht sichtbar
bleiben. Jeder Fachbegriff, jeder Name mit Alter, jede vollständige Aufzählung ist ein
Kandidat zum Kürzen — nicht automatisch richtig, nur weil er belegt ist.

---

## A2 · Handwerk in Bewegung

**Der Fachbegriff darf fallen, die Anleitung nie.** Ein Profi erklärt sich nicht selbst
beim Arbeiten.

> **Falsch:** „Sie legte einen Mastwurf, indem sie zwei Halbschläge bildete, sie
> überschob und mit einem Spierenstich sicherte."
>
> **Richtig:** „Ihre Hände waren schneller als ihr Blick — zwei, drei Handgriffe, und
> die Leine saß."

**Der Fachbegriff darf bleiben:**
- im Dialog zwischen zwei Fachleuten — „Mastwurf reicht." — „Mach lieber
  Zimmermannsschlag, das muss halten."
- als einzelnes Wort im Erzähltext, ohne Erklärung dahinter
- wenn eine unerfahrene Figur fragt und eine erfahrene knapp antwortet — dann trägt die
  Erklärung die Beziehung, nicht das Sachwissen

**Er muss raus**, sobald er einer Erklärung folgt, die aussieht, als stünde sie im
Leitfaden.

---

## A3 · Orte

**Ein Ort wird lebendig durch das, was jemand darin tut oder wie er ihn erlebt**, nicht
durch seine Baugeschichte.

> **Falsch:** „Sie betraten das Rathaus mit seinen vier Bauphasen von Gotik bis Barock,
> dessen Kern um 1290 entstanden war."
>
> **Richtig:** „Das Rathaus sah aus, als hätten vier Jahrhunderte sich nie abgesprochen —
> und trotzdem passte es."

**Ein Detail aus dem Kanon kommt nur hinein, wenn es durch eine Handlung oder
Beobachtung einer Figur gefiltert ist.** Nicht „das Portal hat Sandsteingewände", sondern
„ihre Hand fand die kühle Kante des Sandsteins, wo sie immer war".

### Vertraute Orte werden nicht inventarisiert

**Das gilt für alles, was eine Figur täglich sieht** — Wohnung, Haus, Wagen, Boot, Wache,
Arbeitsplatz, Werkstatt.

**Man nimmt wahr, was abweicht, nicht was immer so ist.** In der eigenen Umkleide sieht
niemand zwanzig Spinde mit Namensschildern, sondern dass eine Tür offensteht.

**Ein fremder Ort ist die Ausnahme.** Wer zum ersten Mal irgendwo steht, sieht
Einzelheiten — dann trägt die Beschreibung, weil sie von der Figur ausgeht.

**Szenenanfänge** dürfen den Ort knapp und sachlich setzen — kurz, atmosphärisch, nie als
Aufzählung.

---

## A4 · Namen und Titel

**Alter und Amt sind Metadaten, keine Einführung.**

> **Falsch:** „Der Wehrführer, 38, betrat den Raum."
>
> **Richtig:** „Er kam als Letzter rein, aber alle warteten trotzdem auf ihn, bevor sie
> anfingen."

**Alter nur, wenn es die Szene betrifft** — ein Altersunterschied, der eine Beziehung
prägt, eine Figur, die sich ihres Alters bewusst wird.

**Titel nur, wenn eine Figur sie benutzt**, meist mit Grund — Respekt, Ironie, Distanz.

**Nach der Einführung reicht der Vorname.** Vor- und Nachname zusammen wirken formell.

---

## A5 · Fachsprache und Perspektive

**Die Perspektive entscheidet, welches Vokabular erlaubt ist.** Ein Laie sieht keinen
Mastwurf, er sieht Hände, die wissen, was sie tun.

**Eine fachfremde Figur, die in Fachbegriffen denkt, ist ein Bruch** — genauso wie ein
Profi, der sein eigenes Handwerk erklärt.

**Fachbegriffe werden nie im Nebensatz erklärt.** Wer im Weißbereich steht, weiß, was das
ist; der Leser erschließt es aus dem Zusammenhang oder gar nicht.

**Der Erzähler darf mehr wissen als jede Figur** — aber auch er zeigt, was zu sehen ist,
und listet nicht auf, was im Kanon steht.

**Erklärt ein Profi einem Laien etwas**, ist die Erklärung fachlich richtig, klingt aber
wie eine echte Erklärung — mit Auslassungen und Vereinfachungen.

---

## A6 · Tempo und Zurückhaltung

**Ein Fachdetail je Absatz.** Ein gut gewähltes wirkt glaubwürdiger als drei korrekte.

**Zurückhaltung ist kein Informationsverlust.** Was in der Welt feststeht, bleibt fest,
ob es erwähnt wird oder nicht.

**Die Länge einer Erklärung folgt der Beziehung, nicht dem Sachverhalt.** Zwei, die sich
zwanzig Jahre kennen, brauchen drei Worte.

**Stockt eine Szene an zu viel Fachwissen**, wird das Detail gestrichen, nicht besser
formuliert.

**Im Zweifel gewinnt der Mensch, nicht die Genauigkeit.**

---

## A7 · Grundton

**Die Welt ist freundlich, die Figuren sind fähig.** Leute helfen einander, Einrichtungen
funktionieren, Freundschaften halten. Konflikte gibt es — aber sie heben sich vom
Grundton ab, statt ihn zu bilden.

**Nichts wird zugespitzt, was nicht bestellt ist.** Kein Konflikt erfunden, kein Ereignis
eingebaut, das nicht angefragt war. Wer Alltag bestellt, bekommt Alltag.

**Kapitel enden offen, nicht auf einem Cliffhanger.** Eine Szene hört auf, wenn sie
vorbei ist — keine aufgesetzte Dramatik in der letzten Zeile.

---

# Teil B · Kapitel und Zeitführung

## B1 · Perspektive und Erzählzeit

**Standard: auktorial mit punktuellem Gedankenzugang.** Der Erzähler steht außen und weiß
mehr als jede Figur. Zugang zur Gedankenwelt ist die Ausnahme, gezielt gesetzt.

**Rund zehn Prozent der Szenen laufen als POV** einer einzelnen Figur, wenn die Szene davon
lebt, dass man nur weiß, was diese Figur weiß. **Der POV wird in der Kapitelüberschrift
ausgewiesen**; ohne diesen Zusatz ist das Kapitel auktorial.

**Präsens, durchgehend.** Rückblenden stehen im Präteritum und sind dadurch kenntlich —
der einzige Zeitwechsel, den es gibt.

---

## B2 · Die Kapitelüberschrift

> ## Dienstag, 6. Januar 2026 · 6:00 Uhr
>
> *Gerätehaus · 6:00 Uhr*
> *Öffentlich: Samstag Neujahrsmarkt · Lina: abends Treffen der Wehr · Pia: 9 Uhr Dienstbeginn*

| Bestandteil | Regel |
|---|---|
| **Wochentag** | gegen den Kalender geprüft, nie geschätzt |
| **Datum** | Tag, Monat, Jahr ausgeschrieben |
| **Uhrzeit** | wann die Szene **beginnt** |
| **POV-Zusatz** | nur bei POV-Szenen: `POV: Name` |

**Jeder Abschnitt hat eine Ereigniszeile**, direkt unter seiner Strangüberschrift, auch
der erste: `*Öffentlich: … · Name: … · Name: …*`. Die Kapitelüberschrift selbst hat keine
Zeile darunter.

**Öffentlich steht immer da:** der nächste öffentliche Termin ab der Uhrzeit des
Abschnitts — Fest, Markt, Spiel, Konzert —, nicht, was jeden Tag gleich stattfindet. So
sieht man jederzeit, wohin jemand spontan gehen könnte.

**Danach jede Figur, die im Abschnitt vorkommt,** mit ihrem nächsten Termin oder
Ereignis, nicht die ganze Welt.

**Nach Mitternacht gilt das Kalenderdatum.** Beginnt ein Kapitel nach Mitternacht, trägt
seine Überschrift den neuen Tag. Läuft ein Strang über Mitternacht oder beginnt ein
späterer Strang danach, nennt seine Strangüberschrift das Datum:
`*Ort · Mittwoch, 7. Januar 2026 · 0:30 Uhr*`. Ob der Tag einer Figur zu Ende ist, sagt
das Datum nicht (B6).

---

## B3 · Die Einführung

**Vor dem ersten Kapitel steht eine erzählende Einleitung**, in dieser Reihenfolge:

1. **Die oberste Ebene** — Lage, Gliederung, Maßstab
2. **Das Setting** — die Orte, in denen gespielt wird
3. **Die Umstände** — Jahreszeit, was gerade läuft, Stimmung
4. **Die Hauptfiguren** — je mit Persönlichkeit, Rolle im Ort, Rolle in der Gruppe

---

## B4 · Der Startpunkt

**Wird festgelegt, bevor geschrieben wird:** Datum, Uhrzeit, Figur, Ort, was tags zuvor
war, was als Nächstes ansteht. **Die Werte stehen im Projektblatt.**

**Nach dem Start hat die Geschichte ihre eigene Uhr.** Sie steht im Uhrzeit-Vermerk am Ende
des letzten Kapitels und läuft nur mit dem Erzählen weiter, nicht mit der wirklichen Zeit.

---

## B5 · Was im Story-Chat liegt

**Der Kanon ist zu groß, um vollständig im Story-Chat zu liegen.**

| Was | Behandlung |
|---|---|
| **Startpaket** — was bei jedem Satz aktiv sein muss: Storytelling, Dialogregeln, Beziehungsnetz der Gruppe, Stimmen, Kalender, Zahlenregister | hochgeladen |
| **Alles Übrige** — Profile, Gebiets-, Gebäude-, Organisationsbände | per Suche, wenn gebraucht |
| **Chroniken, Nachrichtenprotokoll, Rückspeisungen** | **direkt in ihre Dateien im Vault** (C6) |

**Was fortgeschrieben wird, steht im Vault, nicht in einem hochgeladenen Dokument.** Dort
liest es die Weltdatenbank.

**Die konkrete Dateiliste steht im Projektblatt.**

---

## B6 · Fortsetzung

**Je Antwort genau ein Abschnitt.** Hat ein Kapitel mehrere Stränge oder nennt die
Vorgabe mehrere Szenen, kommt der nächste Abschnitt erst mit der nächsten Eingabe.

**Nach einem Kapitel wird nicht gefragt, wie es weitergehen soll.** Das Nachfragen selbst
unterbricht den Erzählfluss.

**Der Tag endet für jede Figur einzeln:** wenn sie schlafen geht oder wenn die Vorgabe es
sagt. Für die anderen läuft er weiter. Geht eine Figur schlafen, während eine andere noch
im Einsatz ist, ist der Tag der einen vorbei, der der anderen nicht. Wer gerade nicht
erzählt wird, hat seinen Tag trotzdem. Kommt die Figur wieder vor, passt das, was sie
inzwischen getan hat, zu dem, was über sie feststeht und was schon erzählt ist.

**Den Erzähltag beendet der Autor.** Dann folgt ein Rückblick als kurzer Fließtext: die wichtigen
Ereignisse und Entwicklungen des Tages, nur aus dem Erzählten. Er steht im Chat und als
Kapitelende in der Chronik. **Vor dem ersten Abschnitt eines neuen Tages** steht im Chat die
Übersicht aller öffentlichen und privaten Termine des Tages, nur im Chat.

| Eingabe | Was passiert |
|---|---|
| **„weiter"** | nahtloser Anschluss — selbe Szene, selber Ort, die Uhrzeit läuft vom Schlussvermerk weiter |
| **Vorgabe mit Zeitangabe**, auch ungefähr | Sprung erlaubt; die genaue Uhrzeit wird passend gewählt und in die Überschrift gesetzt |
| **Vorgabe ohne Zeitbezug** | Rückfrage, statt zu raten |
| **„weiter", wenn der letzte Strang mit dem Ende des Tages einer Figur schließt** | kurze Rückfrage, wann und mit wem es weitergeht, außer die Vorgabe sagt es schon. Wer zuerst aufwacht, steht nicht deshalb im Mittelpunkt der ersten Szene |

**Der Antrieb kommt aus dem Input, nicht aus dem Leitfaden.** Eine Vorgabe wie „um sechs
klingelt der Wecker" verlangt Alltag; eine Vorgabe mit Ereignis verlangt Handlung.

**Rund 400 bis 550 Wörter je Strang** (Kapitel oder Abschnitt), mindestens 300, höchstens 600.
Was mehr braucht, wird auf mehrere Stränge oder Kapitel verteilt; im Zweifel wird gekürzt.

---

## B7 · Mehrere Stränge

**Gewechselt wird nach dramaturgischer Wirkung, nicht zufällig.** Ein Ortswechsel ist
immer auch ein Strangwechsel und braucht die Entfernung als Realität.

### Format

| Element | Regel |
|---|---|
| **Kapitelüberschrift** | einmal am Anfang, mit der Uhrzeit des **ersten** Strangs |
| **Strangüberschrift** | vor jedem Strang, auch dem ersten, kursiv: `*Ort · Uhrzeit*` |
| **Ereigniszeile** | direkt darunter: nächster öffentlicher Termin · je vorkommende Figur ihr nächster Termin (B2) |
| **Trenner** | Leerzeile, `---`, Leerzeile |
| **Uhrzeit-Vermerk** | am Ende **jedes** Strangs, kursiv: `*7:12 Uhr.*` |

### Die Zeitleiste — vor dem ersten Satz

**Bevor ein mehrsträngiges Kapitel geschrieben wird, wird eine Zeitleiste angelegt:**
welche Figur ist wann wo, und was tut sie.

**Geprüft wird dagegen, bevor geschrieben wird:**
- **Nachrichten und Anrufe** mit Absender, Empfänger, Uhrzeit und Inhalt — war die Figur
  wach, erreichbar, in der Lage dazu?
- **Übergaben und Treffen** — sind beide zur selben Zeit am selben Ort?
- **Erwähnungen** — steht das Erwähnte im anderen Strang, und liegt es zeitlich davor?

> **Der häufigste Fehler:** Eine Nachricht bekommt drei verschiedene Zeitpunkte — einen
> im Text, einen aus der Szene der Empfängerin, einen aus dem Aufenthaltsort des
> Absenders. Alle drei müssen dieselbe Uhrzeit ergeben.

### Jede Bewegung braucht ein Verkehrsmittel

**Wer von A nach B kommt, kommt womit.** Geprüft, nicht angenommen — besonders dort, wo
Wasser dazwischenliegt. **Die Wege der Welt stehen im Projektblatt**, die Entfernungen im
Zahlenregister.

> **Was schiefgehen kann:** Zwei richtige Kanonfakten werden verbunden, ohne die Logistik
> dazwischen zu prüfen — jemand fährt mit dem Dienstschiff zur Arbeit, obwohl das Schiff
> im Hafen liegt und sie auf einer Insel wohnt.

### Gleichzeitigkeit und Besetzung

**Gleichzeitige Stränge tragen dieselbe Startzeit**; ein späterer trägt seine eigene.

**Ein Kapitel nimmt die Stränge, die es braucht.** Eine Figur darf über mehrere Kapitel
fehlen. **Wer vorkommt, muss zeitlich und örtlich stimmen. Wer nicht anwesend ist, kommt
nur passiv vor** — über Nachricht, Anruf oder Erwähnung.

---

## B8 · Einsätze

**Der Rahmen kommt aus dem Input** — was passiert, wer beteiligt ist, wie es ausgeht.
**Auch der Detailgrad:** Zwei Einsätze ohne Hauptfigur sind zwei Halbsätze; ist eine
Hauptfigur beteiligt, wird ausgespielt.

**Erzählt wird aus Sicht der beteiligten Hauptfigur**, nicht von der Einsatzstelle aus.
Was anderswo passiert, hört sie über Funk.

**Eher gerafft als in Echtzeit. Ein Einsatzkapitel gehört dem Einsatz** — wer nicht vor
Ort ist, erscheint höchstens passiv.

**Geredet wird viel, im Kommandoton fast nie.** Man rätselt, was los ist und wie es
passiert ist, macht Witze und Bemerkungen. Bei bekannter Lage wird schon im Fahrzeug
gesagt, wer was macht. Der Befehlsinhalt wird immer vollständig gesagt — Einheit,
Auftrag, Mittel, Ziel, Weg —, aber in Alltagssprache. Rufe, die etwas auslösen
(„Erstes C-Rohr Wasser marsch!“, „Gefahr – alle sofort zurück!“), fallen genau im
Wortlaut.

### Funkverkehr

*Kurzfassung — ausführlich im Fachleitfaden der Welt.*

**Funk wird voll ausgeschrieben, im Ton der jeweiligen Beziehung.**

| Wohin | Ton | Worum es geht |
|---|---|---|
| **zur Leitstelle** | sachlich und knapp | Einsatzdetails, Lage, Anforderungen |
| **zwischen den Fahrzeugen** | normal, wie unter Leuten, die sich täglich sehen | Befehle und Abstimmung |

**Kein Kommandoton zwischen Führungskräften** — der gehört den eingeübten
Trupp-Kommandos im akuten Geschehen.

**Wie viel gefunkt wird, hängt an der Lage:** viele Fahrzeuge, mehrere Abschnitte und
große Ausdehnung bedeuten mehr Funk.

**Drei feste Punkte:** Einsatzdetails auf der Anfahrt · Lagemeldungen während des
Einsatzes — Feuer aus, neue Erkenntnisse, betroffene Personen, Trupps unter Atemschutz ·
Einsatzende und Einrücken.

---

# Teil C · Laufende Prüfregeln

## C0 · Vor jeder Szene

**Alle für die Szene relevanten Dokumente und Textstellen werden vollständig gelesen** —
der Abschnitt, nicht nur der gefundene Absatz.

**Sprengt das den Rahmen**, werden die **für diesen Moment relevanten** Stellen vollständig
gelesen: der Raum, in dem gespielt wird, die Figuren, die vorkommen, die Termine des
Tages.

**Werkzeuge dürfen das Lesen bündeln.** Ein Szenenpaket stellt aus den Erzählgrundlagen
zusammen, was für Zeit, Ort und Figuren zählt; es ersetzt das vollständige Lesen dieser
Dokumente. Die Regeln selbst werden einmal je Sitzung gelesen. Vollprofile und
Kleiderschränke müssen nicht ganz gelesen werden: Es reicht, wo möglich, die Teile, die für
die Szene oder den Tag relevant sind.

---

## C1 · Datum und Termine

**Jedes Datum und jedes Ereignis wird gegen Terminregister und Kalender geprüft, bevor es
geschrieben wird.** Nie aus dem Gedächtnis.

---

## C2 · Licht und Tageszeit

**Die Lichtverhältnisse werden gegen den Sonnenstand des Datums geprüft**, nicht nach
Gefühl. **Die Tabelle mit Sonnenauf- und -untergang steht im Projektblatt**, weil sie von
der Region abhängt.

> **Beispiel:** Eine Szene um sechs Uhr vor Sonnenaufgang hat kein Licht durchs Fenster,
> und niemand wacht davon auf. Wer etwas sehen will, macht Licht an.

---

## C3 · Rückspeisung

**Entsteht beim Schreiben ein Detail, das kanonisch feststehen müsste, wird es sofort an
seine Adresse nachgetragen.**

**Die Prüffrage:** War das schon vorher so — dann Grundkanon. Ist es gerade passiert —
dann Chronik.

| Was entsteht | Wohin |
|---|---|
| neue Person | Personenband des Ortes, Name mit der Namensdatenbank vorgeschlagen und geprüft (Leitfaden Namensregister, Abschnitt 4) |
| neues Gebäude | Gebäudeführer, mit Stufe und Nummer |
| neue Zahl | Zahlenregister und führendes Fachdokument |
| neuer Termin | Terminregister oder Kalender |
| neuer Running Gag | privates Beziehungsnetz |
| neues Fahrzeug | Organisationsband und Fuhrparkdokument |
| neues Weltdetail — ein Tisch, eine Terrasse, ein Spitzname | zuständiges Kanondokument |
| **Ereignis** | **Chronik** |

**Stränge.** Eine Geschichte erzählt mehrere Figuren nebeneinander, jede in ihrem Strang, und jeder Strang wird ein Stück am Stück erzählt. Darum springt die Uhrzeit zwischen den Szenen verschiedener Stränge auch zurück. In der Chronik steht bei jedem Eintrag der Strang; die Einträge stehen nach Uhrzeit, damit sichtbar bleibt, wo Stränge zusammenlaufen.

**Jede Rückspeisung wird nach dem Kapitel direkt in ihre Datei im Vault geschrieben** (C6).

**Rückspeisungen erscheinen nicht im Chattext.** Braucht ein Eintrag eine Bestätigung,
wird höchstens als Q&A gefragt (Fragekarte), nicht unter dem Kapitel.

---

## C4 · Das Nachrichtenprotokoll

**Nach jedem Kapitel wandern alle darin vorkommenden Nachrichten ins Protokoll** — Datum
und Uhrzeit, Absender, Empfänger, Kanal, Inhalt in einer Zeile, Kapitel.

**Das ist kein Archiv, sondern ein Prüfschritt.** Wer eine Nachricht protokolliert, muss
ihre Uhrzeit hinschreiben — und sieht dabei, ob sie zum Tagesablauf des Absenders passt.

**Nur Nachrichten, die im Text vorkommen.**

---

## C5 · Der Selbstcheck

**Nach jedem Kapitel wird das Ergebnis gegen diesen Leitfaden gehalten.**

**Werden Fehler gefunden, werden sie benannt und das Kapitel wird neu aufgesetzt.**

**Werden keine gefunden, steht das Ergebnis der Prüfung nicht im Chat** — damit der
Lesefluss nicht gestört wird.

**Im Chat steht nur die Geschichte.** Keine Rückversicherungen, kein Arbeitsstand, nicht,
was gelesen wurde, um den Abschnitt zu schreiben. Außerhalb des Texts erscheint nur, was
die Erzählgrundlagen in diesem Moment verlangen — eine Rückfrage, der Rückblick am Tagesende,
die Übersicht der Termine am Tagesbeginn —, und ein Fehler,
der auffällt.

---

## C6 · In den Vault schreiben

**Chronik, Nachrichtenprotokoll und alle Rückspeisungen werden nach jedem Kapitel direkt
in ihre Dateien im Vault geschrieben** und gesichert.

**Ist der Vault nicht erreichbar, wird es noch einmal versucht.** Geht es wieder nicht,
wird gemeldet, warum, und das Problem wird behoben; danach wird geschrieben. Nichts bleibt
nur im Chat.

---

## C6a · In der Weltdatenbank

**Jedes Kapitel wird von der Weltdatenbank gelesen** (Leitfaden Worldbuilding,
Abschnitt 3a). Aus ihm entstehen Stränge, Aufenthalte und das Wissen der Figuren; die
Prüfungen der Geschichte laufen dagegen. Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Kapitelnotiz** | eine Datei je Kapitel `Kapitel 001.md` im Ordner der Geschichte; im Kopf `typ: kapitel`, `geschichte`, `kapitel`, `beginn: 2026-12-21 00:31`, `ort` und `besetzung` als Liste `- KENNUNG Vorname Nachname` mit jeder Person, die im Kapitel vorkommt | Kapitel mit Beginn und Besetzung; jeder Name im Text wird über die Besetzung seiner Kennung zugeordnet |
| **Text** | unter der Überschrift `## Text` | Erzähltext |
| **Kapitelüberschrift** | `## Montag, 21. Dezember 2026 · 0:31 Uhr` (B2) | Tag und Beginn des Kapitels |
| **Strang** | Strangüberschrift kursiv `*Ort · 0:31 Uhr*`, an einem anderen Tag `*Ort · Dienstag, 22. Dezember 2026 · 7:10 Uhr*`; darunter die Ereigniszeile `*Öffentlich: … · Vorname: …*`; Stränge getrennt durch `---`; als letzte Zeile der Vermerk `*7:45 Uhr.*` (B7) | Stränge mit Ort, Beginn und Ende |
| **Ort** | Name oder Adresse genau wie in der Datenbank | Lage des Strangs, Wege und Fahrzeiten |
| **Wer da ist** | eine Figur ist anwesend, wenn sie im Erzähltext handelt: ein Satz beginnt mit ihrem Namen und einem Verb („Linus nickt“) oder „sagt Linus“; Gedanken, Erinnerungen, Telefon, Nachrichten und Funk zählen nicht | Aufenthalt der Figur am Ort des Strangs |
| **Rückspeisungen** | Chronik, Nachrichtenprotokoll, Wetter-, Sport- und Einsatzchronik in ihrer Form (Leitfaden Register und Chroniken, 6a), das Kapitel als `<Geschichte>, Kapitel <n>` | Geschehen, Nachrichten und was wer weiß |

**Vor jeder Szene** liefert die Datenbank, was C0 bis C2 brauchen: Ort und Lage,
Besetzung, Termine und Öffnungszeiten, Wetter und Licht, Kleidung und Dinge der Figuren
und was jede Figur bis dahin erlebt und erfahren hat.

**Nach jedem Kapitel** wird die Datenbank neu gebaut, und ihre Prüfungen laufen: eine
Figur zur selben Zeit an zwei Orten, eine Figur, die laut Kalender woanders sein müsste,
Wissen, das eine Figur noch nicht haben kann, Kleidung und Dinge, die nicht zur Figur
gehören, Wege, die in der Zeit nicht zu schaffen sind, und Orte, die zu der Zeit
geschlossen haben.

---

## C7 · Checkliste

**Vor dem Schreiben**
- [ ] Alle relevanten Dokumente und Stellen vollständig gelesen?
- [ ] Welche Fakten braucht die Szene wirklich — und welche nicht?
- [ ] Aus wessen Perspektive wird erzählt, und welches Vokabular erlaubt das?
- [ ] Bei mehreren Strängen: Zeitleiste angelegt?

**Überschrift und Zeit**
- [ ] Wochentag, Datum und Uhrzeit geprüft?
- [ ] Jeder Abschnitt mit Ereigniszeile: nächster öffentlicher Termin, je vorkommende Figur ihr nächster Termin?
- [ ] Im Chat nur die Geschichte, außer Rückfrage, Rückblick, Terminübersicht oder gefundenem Fehler; Rückspeisungen höchstens als Q&A?
- [ ] Bei POV: Zusatz in der Überschrift?
- [ ] Licht und Tageszeit gegen den Sonnenstand geprüft?
- [ ] Jede Bewegung mit Verkehrsmittel und Zeit geprüft?

**Text**
- [ ] Steht irgendwo eine Anleitung statt einer Handlung?
- [ ] Klingt ein Satz, als könnte er im Nachschlagewerk stehen?
- [ ] Alter oder voller Name bei der Einführung ohne Grund?
- [ ] Fachbegriff im Nebensatz erklärt?
- [ ] Mehr als ein Fachdetail in einem Absatz?
- [ ] Vertraute Orte inventarisiert statt Abweichung gezeigt?
- [ ] Nichts zugespitzt, was nicht bestellt war?
- [ ] Rund 400 bis 550 Wörter je Strang (300 bis 600), jeder Strang mit Uhrzeit-Vermerk?
- [ ] Nur ein Abschnitt in dieser Antwort?
- [ ] Offenes Ende, kein Cliffhanger?

**Einsätze**
- [ ] Aus Sicht der beteiligten Hauptfigur?
- [ ] Befehlsinhalt vollständig ohne Kommandoton, auslösende Rufe im Wortlaut?
- [ ] Funk voll ausgeschrieben, Ton nach Empfänger, die drei festen Punkte?

**Danach**
- [ ] Selbstcheck durchgeführt — Fehler benannt oder schweigend bestanden?
- [ ] Nachrichten ins Protokoll?
- [ ] Neuer Tag mit der Übersicht der Termine begonnen, beendeter Tag mit Rückblick (Chat und Chronik)?
- [ ] Neue Details zurückgespeist, Ereignisse in die Chronik?
- [ ] Nicht gefragt, wie es weitergeht?
- [ ] Chronik, Protokoll und Rückspeisungen im Vault geschrieben und gesichert (C6)?
- [ ] Hat die Kapitelnotiz Beginn und Besetzung mit jeder vorkommenden Person?
- [ ] Haben Kapitelüberschrift, Strangüberschriften, Ereigniszeilen und Vermerke die Form aus C6a?
- [ ] Ist die Datenbank nach dem Kapitel neu gebaut, und melden ihre Prüfungen nichts Offenes?

---

## Fertig

Ein Abschnitt ist fertig, wenn er die Form aus B2, B7 und C6a hat, `kapitel_pruefen.py`
nichts Offenes meldet, der Selbstcheck bestanden ist und Rückspeisungen, Nachrichten und
Chronik eingetragen sind.
