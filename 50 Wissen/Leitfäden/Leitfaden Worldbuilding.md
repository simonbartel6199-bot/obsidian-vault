# Leitfaden Worldbuilding

**Zweck dieses Dokuments:** festlegen, wie eine erfundene Welt aufgebaut, gegliedert
und konsistent gehalten wird — unabhängig davon, welche Welt es ist. Er beantwortet:
Welche Dokumente braucht eine Welt, was steht in welchem, in welcher Reihenfolge
entsteht das alles, und wie verhindert man Widersprüche.

**Er regelt nicht:** den Aufbau einzelner Dokumenttypen im Detail (eigener Leitfaden),
das Schreiben von Geschichten (eigener Leitfaden) und die Form von Regelwerken
(Leitfaden Regelwerke).

**Er ist projektunabhängig.** Beispiele darin sind abstrahiert und nennen keine Namen
aus bestehenden Projekten.

---

## 0a · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Neue Welt: festlegen** | die sechs Entscheidungen (Abschnitt 1) schriftlich in der Rahmenfestlegung; Ordner, Rahmenfestlegung, Ausnahmenregister, Vorbildband und Register anlegen |
| **2 · Datenbank vor dem ersten Band** | Werkzeuge und Namensdatenbank einrichten (Abschnitt 3a; Leitfaden Weltdatenbank, Abschnitt 8) |
| **3 · Aufbauen** | in der Reihenfolge aus Abschnitt 5; je Dokument den Typ im Leitfaden Dokumenttypen finden und seinen Detailleitfaden befolgen |
| **4 · Jede Festlegung** | die vier Fragen aus Abschnitt 0 mit der Datenbank beantworten; Konsistenz sichern nach Abschnitt 11 |
| **5 · Geschichten** | Anschluss nach Abschnitt 12 und Leitfaden Storytelling |
| **6 · Prüfen** | Checkliste beim Aufbau (Abschnitt 14), `python3 weltdb.py selbst` ohne Fehler |

**Wer entscheidet — für alle Leitfäden** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | alles, was die Welt festlegt: Inhalte, Namen, Zahlen, Gliederungen; jeder Entwurf vollständig im Chat |
| **Der Auftraggeber entscheidet** | die Freigabe; jeden Widerspruch (Abschnitt 11); jede schönere Variante, die bestehenden Kanon ändert (Grundsatz, Grenze 1); jede Änderung an einem Leitfaden |

**Der Kanon der Welt gehört dem Auftraggeber.** Claude schlägt vor, prüft und liefert
Werkzeuge; Inhalte der Welt werden nicht eigenmächtig ausgebaut.

---

## Grundsatz · Die Welt ist besser als die Realität

**Dieser Grundsatz steht gleich hinter der Konsistenz und gilt in jedem Dokument, in
jedem Kapitel, in jedem Satz.**

**Die Welt darf und soll bunter, schöner, erhaltener, sauberer, verschnörkelter,
ausführlicher, pompöser, detailreicher, fröhlicher, optimistischer, jünger,
progressiver, weiblicher, grüner, historischer und intakter sein als die Realität.**

**Sie ist kein Abbild.** Sie ist eine Welt, in der die guten Entscheidungen getroffen
wurden: Der Altbau wurde saniert statt abgerissen, die Bahnstrecke wurde nie
stillgelegt, der Platz wurde begrünt statt zugeparkt, das Handwerk gibt es noch, die
Fassade ist gestrichen, das Rathaus hat seinen Turm behalten.

**Im Zweifel die schönere Variante.** Wo zwei Fassungen gleich plausibel sind, wird die
gewählt, die reicher, erhaltener und freundlicher ist. Das ist keine Beschönigung,
sondern die Grundentscheidung des Projekts.

**Was das konkret heißt:**

| Statt | Besser |
|---|---|
| Leerstand, Verfall, geschlossene Läden als Normalzustand | belebte Erdgeschosse, Betriebe in zweiter Generation |
| abgerissen, überbaut, zugeschüttet | erhalten, saniert, umgenutzt |
| Zweckbau, Beton, Asphalt | Material, Handwerk, Zierrat, gepflegtes Grün |
| Verwaltung als Hindernis | Verwaltung, die funktioniert und Leute, die ihre Arbeit können |
| Männer in allen Führungsrollen, Frauen am Rand | Frauen selbstverständlich in Leitung, Technik, Handwerk und Einsatz |
| überaltert, wegziehend, resigniert | junge Leute, die bleiben oder zurückkommen |
| stillgelegt, eingestellt, wegrationalisiert | Strecke fährt, Schule offen, Laden da |
| grau in grau | Farbe, Licht, Jahreszeiten, Feste |

**Die drei Grenzen dieses Grundsatzes:**

1. **Konsistenz geht vor — aber nichts ist in Stein.** Schöner heißt nie widersprüchlich.
   Fällt später eine hübschere Variante ein, wird sie nicht stillschweigend eingebaut und
   auch nicht reflexhaft verworfen, sondern **geprüft**: Was zieht sie nach sich, welche
   Dokumente, Pläne und Zahlen müssten mitlaufen, und **lohnt der Aufwand das Ergebnis?**
   Die Antwort darf Ja sein. Sie wird vorgelegt und entschieden, nicht nebenbei
   getroffen; wird geändert, läuft die ganze Kaskade mit.
2. **Fachliche Richtigkeit bleibt.** Normen, Technik, Abläufe und Fachsprache werden
   korrekt abgebildet. Schöner heißt nicht falsch.
3. **Konflikt und Reibung bleiben erlaubt.** Eine freundliche Welt ist keine
   konfliktfreie. Es gibt Streit, alte Rechnungen, Sorgen und Trauer — sie sind nur nicht
   der Grundton, sondern das, was sich im Grundton abhebt.

**Die Prüffrage nach jedem Kapitel:** Habe ich hier aus Gewohnheit die graue Variante
geschrieben, obwohl die schönere genauso plausibel gewesen wäre?

---

## 0 · Konsistenz als Leitmotiv

**Die Kernfrage:** Wie baut man eine Welt, in der alles mit allem verknüpft ist und
trotzdem nichts einander widerspricht?

**Drei Sorten von Widersprüchen, drei Gegenmittel:**

| Sorte | Beispiel | Gegenmittel |
|---|---|---|
| **Eigenschaft ändert sich** | eine Amtsperson ist erst weiblich, dann männlich; ein Tisch erst rund, dann eckig | Jede Eigenschaft hat genau ein zuständiges Dokument. Wer sie braucht, liest sie dort, statt sie neu zu erfinden. |
| **Detail passt nicht zur Struktur** | man sitzt draußen, obwohl das Gebäude an einer Gasse ohne Gehweg liegt | **Der Plan gilt.** Vor jeder Beschreibung wird geprüft, was räumlich möglich ist. |
| **Zahl stimmt nicht mehr** | ein Bestand wächst, aber eine Übersicht nennt den alten Wert | zentrale Register und die Pflicht, beim Ändern alle mitlaufenden Dokumente anzupassen |

**Die vier Fragen vor jeder Festlegung:**

1. Steht das schon irgendwo? Dann gilt, was dort steht.
2. Ist es räumlich, zeitlich und fachlich möglich?
3. Welche anderen Dokumente ändern sich mit?
4. Wo gehört es hin, damit es beim nächsten Mal gefunden wird?

**Der Merksatz:** Eine Welt wird nicht dadurch konsistent, dass man sich alles merkt,
sondern dadurch, dass jede Information **eine einzige Adresse** hat. Alles, was zweimal
ausformuliert steht, driftet auseinander.

**Die Detailfalle:** Widersprüche entstehen fast nie bei den großen Dingen. Es sind die
Nebensachen, die kippen, weil sie beim Schreiben spontan entstehen und niemand sie für
festlegungswürdig hält — die Form eines Tisches, das Angebot einer Theke, die Seite, auf
der eine Tür liegt. Diese Details müssen im Moment ihres Entstehens zurück in den Kanon.

**Der zweite Grundsatz steht oben unter „Die Welt ist besser als die Realität" und
gilt neben diesem hier.**

**Der Grundsatz über allem:** **Ausgearbeitet wird, was gebraucht wird.** Nicht, was
vollständig wäre. Dieser Satz kehrt in mehreren Abschnitten wieder; dort steht jeweils
nur, was er für den Gegenstand bedeutet.

**Was Konsistenz nicht heißt:** dass alles vorher festgelegt sein muss. Eine Welt darf
wachsen. Sie darf sich nur nicht widersprechen. Neues kommt dazu, Bestehendes bleibt.

---

## 1 · Was ein Projekt zuerst festlegt

Sechs Entscheidungen stehen vor dem ersten Dokument und werden schriftlich festgehalten.
Sie später zu ändern ist teuer, weil sie jedes Dokument berühren.

| Entscheidung | Was sie bestimmt |
|---|---|
| **Zweck** | Nachschlagewerk, Spielwelt oder Bühne für Geschichten — bestimmt, wie viel Innenleben Personen brauchen |
| **Umfang** | Zahl der Orte, Gesamtbevölkerung, Zahl benannter Personen — daraus folgt die Zahl der Dokumente |
| **Zeitpunkt** | Jahr, Jahreszeit, ob die Welt mitläuft oder stillsteht — ohne das gibt es keine Altersangaben und keine Termine |
| **Genauigkeitsgrad** | Wie nah an der Realität? Werden Normen, Vorschriften und Technik korrekt abgebildet oder nur angedeutet? |
| **Verortung** | frei erfunden oder in der realen Welt verankert, und wie genau |
| **Was offen bleibt** | welche Lücken absichtlich sind (Abschnitt 13) |

---

## 1a · Die Welt wächst

**Die Startfestlegung ist ein Rahmen, keine Inventarliste.** Sie legt nicht fest, welche
Themen es je geben wird. Wer das versucht, erfindet Dokumente auf Vorrat und übersieht
trotzdem die, die später wichtig werden.

**Vier Auslöser für ein neues Themengebiet, gleichwertig — einer genügt:**

| Auslöser | Was darunter fällt |
|---|---|
| **Thematischer Schwerpunkt** | Ein Thema prägt die Welt, auch ohne Beteiligte |
| **Was der Schauplatz mitbringt** | Küste und Fluss bringen Hochwasser, Berge Lawinen, Industrie Gefahrgut |
| **Idee des Autors** | braucht keine Begründung, nur einen Platz in der Struktur |
| **Figuren und ihre Wege** | siehe unten |

**Figuren sind der beweglichste Auslöser.** Die Welt steht meist schon rund, wenn die
Figuren hineinkommen, und von den meisten ist am Anfang nur ein oder zwei Dinge
festgelegt. Alles Weitere entsteht beim Schreiben. Daraus folgt:

- **Eine Figur entwickelt sich in ein Thema hinein.** Wird eine Hauptfigur unterwegs zur
  Angehörigen einer Behörde, braucht diese Behörde dieselbe Tiefe wie jede andere schon
  ausgearbeitete. Das ist der erwartbare Verlauf, kein Sonderfall.
- **Auch Nebenfiguren lösen aus.** Wer an einem Ort arbeitet, den Hauptfiguren
  regelmäßig aufsuchen, macht diesen Ort zum wiederkehrenden Schauplatz.
- **Der Auslöser ist die Wiederkehr, nicht der Rang der Figur.** Was zweimal vorkommt,
  kommt ein drittes Mal.

**Die Folgepflicht des Schauplatzes:** Was an einem Ort realistisch passieren kann, muss
vorher so weit ausgearbeitet sein, dass es stimmig passieren **könnte**. Die Prüffrage
lautet nicht „kommt es vor", sondern: **Was kann hier passieren, und wer wäre beteiligt?**

**Ideen vor dem Start** kommen auf die Vorhabenliste mit Reihenfolge, nicht sofort in
Dokumente. Ausgearbeitet wird, wenn ein Auslöser greift.

**Gleichtiefe:** Ein neu ausgearbeitetes Thema bekommt dieselbe Tiefe wie vergleichbare
Themen, die es schon gibt. Alles andere erzeugt ein Tiefengefälle, das beim Lesen
auffällt.

**Strukturvorsorge**, damit Nachträge andocken statt umzubauen: zentrale Register statt
verteilter Listen, ein tragfähiges Namensschema für Dokumente, Verweise statt Kopien,
Sammellisten für alles, was im Text erwähnt wird und später ein eigenes Dokument braucht.

**Die Nachtragskaskade:** Entsteht eine neue Dokumentenfamilie, wird im selben Zug
geprüft, welche bestehenden Dokumente eine Zeile dazu brauchen — Register, Übersichten,
Arbeitgeberlisten, Verwaltungsabschnitte, Ortsbände. **Diese Prüfung gehört zur
Erstellung, nicht auf eine Liste für später.**

**Die einzige Grenze:** Ein Thema wird nicht tiefer ausgearbeitet, als es in der Welt
trägt. Taucht es nach dem Ausarbeiten in keinem anderen Dokument auf, war der Auslöser
keiner.

---

## 2 · Ebenen und Skalentiefe

**Fünf Ebenen**, von oben nach unten: übergeordnete Einheit, Hauptort, Nebenort,
Sonderort, Bauwerk, Raum.

**Für jeden Ort wird ausdrücklich entschieden, wie tief er ausgearbeitet wird.** Die
Entscheidung wird festgehalten, nicht jedes Mal neu getroffen.

**Skalentiefe hängt an Auslösern und Zahlen gleichwertig. Eines von beiden genügt:**

| Auslöser | Orientierungszahl |
|---|---|
| mehr als drei eigenständige Teilgebiete | — |
| die Personenliste wird zweistellig | — |
| eigener Verwaltungsapparat | — |
| ein Dokument ist beim Lesen nicht mehr überschaubar | — |
| — | unterhalb einer Kleinstadt: ein Ortsband mit Kapiteln |
| — | ab mittlerer Stadtgröße: Alltag, Menschen und Gesellschaft je eigenes Dokument |

**Zahlen sind Orientierung, keine Schwelle.** Eine historische Stadt mit derselben
Einwohnerzahl wie ein heutiger Vorort ist etwas völlig anderes, und manche Schauplätze
haben gar keine Einwohner im üblichen Sinn.

**Detailtiefe folgt der Rolle, nicht der Größe.** Ein kleiner Ort, in dem viel spielt,
bekommt mehr als eine größere Stadt, in der nichts passiert.

---

## 3 · Die Dokumentlandkarte

**Der Aufbau folgt der Ebene, nicht dem Thema.** Jede Ebene hat einen Pflichtkern und
optionale Bände, die erst bei einem Auslöser entstehen.

| Ebene | Pflichtkern | Kommt hinzu bei Auslöser |
|---|---|---|
| **Projekt** | Rahmenfestlegung · Regelwerke · sechs sammelnde Register · zwei speisende Register (Abschnitt 6) · Weltdatenbank mit Kennungsregister (Abschnitt 3a) | — |
| **Übergeordnete Einheit** | Überblicksband: Naturraum, Geschichte, Struktur, Verwaltung · Verzeichnis aller Orte | Themenbände (Wirtschaft, Verkehr, Bildung, Gesundheit, Medien, Kultur, Vereine, Natur, Überlieferung) · Netz aus Politik und Wirtschaft · Reiseführer |
| **Hauptort** | Ortsband: Geschichte, Struktur, Teilgebiete, Verwaltung, Infrastruktur · Ortsplan | Alltagsband · Personenband · Gesellschaftsstruktur · Beziehungsnetz · Jahreskalender · Ortsführer |
| **Nebenort** | ein Ortsband mit Kapiteln · Ortsplan | Auslagerung einzelner Kapitel bei Auslöser |
| **Sonderort** | eigener Band, wenn er in kein Ortsband passt · Plan | — |
| **Organisation** | ein Band je Organisation: Struktur, Personal, Ausstattung, Abläufe · Standortpläne | Fachleitfaden, wenn Abläufe in Szenen vorkommen · Dienstbücher je Standort · Verteilungstabellen |
| **Bauwerk** | Eintrag im Bauwerksverzeichnis der Ebene | eigener Band bei Wohnorten von Hauptfiguren oder wenn der Eintrag das Verzeichnis sprengt · Lageplan, Grundrisse, **möblierte Fassung** |
| **Person** | Zeile im Personenband | Kurzprofil, Vollprofil, Zusatzdokumente (Abschnitt 8) |

**Fünf Regeln:**

**1. Der Pflichtkern ist klein.** Eine Welt ist arbeitsfähig mit Rahmenfestlegung,
Registern, einem Überblicksband und je einem Ortsband mit Plan.

**2. Von oben nach unten, aber die oberste Ebene zuletzt.** Geschichte und
Verwaltungsrahmen entstehen vorab, weil die Ortsbände darauf verweisen. Der übrige
Überblicksband wird am Schluss geschrieben.

**3. Was mehrere Orte betrifft, wird einmal oben geführt.** Die Ortsbände verweisen mit
einer Zeile darauf. Personen mit überörtlicher Rolle stehen ebenfalls oben.

**4. Ein Dokument, ein Gegenstand.** Wird ein Band zum Sammelbecken, ist das der
Auslöser zum Teilen. Die Teilung folgt der Frage „wer sucht das hier", nicht der
Dateigröße.

**5. Jeder Band nennt oben, was er regelt und was nicht**, und verweist auf die
Nachbarbände.

### Namensschema — Empfehlung

| Art | Muster |
|---|---|
| Ortsband | `<Typ>_<Ortsname>.md` |
| Themenband einer Ebene | `<Thema>_<Ebene>.md` |
| Organisation | `<Organisation>_<Standort>.md` |
| Bauwerk | `<Bauwerk>.md`, Pläne `<Bauwerk>_<Planart>.svg` |
| Person | `Personenprofil_<Name>.md`, `Kurzprofile_<Gruppe>.md` |
| Register und Regelwerke | `<Register>.md` · `Leitfaden <Gegenstand>.md` |

**Zweck ist die Sortierung:** Gleichartiges landet in der Dateiliste nebeneinander. Das
Schema ist eine Empfehlung, wird innerhalb eines Projekts aber durchgehalten.

---

## 3a · Die Weltdatenbank

**Jede Welt hat eine Weltdatenbank.** Mit ihr wird gesucht, gezählt, verknüpft und
geprüft. Die Dokumente bleiben Prosa und Kanon; die Datenbank wird aus ihnen erzeugt,
nie von Hand gepflegt, und ist selbst kein Kanon.

**Wo sie liegt:** im Ordner `Werkzeuge/` der Welt, zusammen mit ihren Erzeugern und
Prüfungen: die Datenbankdatei `welt.db` (im Vault, aber nicht versioniert, weil sie bei
jedem Bau neu entsteht), das Werkzeug `weltdb.py`, das Kennungsregister `welt_ids.json`
und die Anleitung `README.md`. Sie baut sich neu, sobald eine Quelle neuer ist.

**Weg der Daten:**

> Kanondokumente, Register und Erzählgrundlagen → Erzeuger (je Art ein Skript) →
> Stichwortnotizen und Datendateien → Weltdatenbank → erzeugte Register, Prüfungen,
> Szenen und Kapitel

| Regel | Inhalt |
|---|---|
| **Eine Lesart je Art** | Jede Art wird an genau einer Stelle aus den Dokumenten gelesen, Personen in einem Erzeuger, Bauwerke in einem anderen. Wer eine Art anders lesen will, ändert ihren Erzeuger, nicht die Datenbank. |
| **Feste Kennungen** | Jedes Ding bekommt eine Kennung aus Weltkürzel, Art und Nummer, etwa `XX-P-00001` für eine Person. Sie wird nie geändert, gelöscht oder neu vergeben und steht nur in der Datenbank, im Kennungsregister und in den Stichwortnotizen, nie in einem Band. Ausgenommen sind die Nummern des Bauwerksverzeichnisses, die der Gebäudeführer selbst trägt. |
| **Dokumentart** | Jedes Dokument trägt die Eigenschaft `dokumentart` (Regelbuch 4.10); die Datenbank führt jedes Dokument mit seiner Art. |
| **Schreibweisen** | Die Datenbank liest feste Schreibweisen: Personenzeile, Überschriften mit Nummer, Tabellen mit festen Spaltenköpfen, Adressen, Raum- und Flächenzeilen. Jeder Detailleitfaden nennt im Abschnitt „In der Weltdatenbank“, welche Formen sein Typ einhält. Sie sind verbindlich. Braucht ein Dokument eine neue Form, wird zuerst der Erzeuger erweitert, dann geschrieben. |
| **Erzeugte Register** | Was aus der Datenbank entsteht (Namensregister, Übersichten, Lesefassungen), wird nie von Hand geändert. Geändert wird die Quelle, dann wird neu erzeugt. |

**Was sie führt:**

| Bereich | Dinge und Tabellen | Quelle |
|---|---|---|
| **Personen** | Personen mit Alter, Rolle, Ort, Familie und Mitgliedschaften · Namensvorrat und Vergabe der Namen | Personenzeilen aller Bände, Profile, Namensdatenbank |
| **Orte** | Gebiete, Teilgebiete, Höfe, Straßen und Plätze, Adressen · Natur: Gipfel, Pässe, Gewässer, Wälder, Schutzgebiete | Orts-, Viertel- und Themenbände, Ortsnamenregister |
| **Bauwerke** | Bauwerke mit Bauform · Räume mit Flächen | Gebäudeführer, Gebäudebücher, Grundrisse |
| **Organisationen** | Organisationen, Betriebe, Vereine, Mitglieder, Fahrzeuge, Einsätze | Organisations- und Themenbände, Fuhrparkdokumente |
| **Zeit** | Zeitleiste, Ereignisse, Epochen, Feste und Bräuche, Termine je Tag, Öffnungszeiten, Wetter, Spiele und Rennen | Geschichte, Terminregister und Kalender, Bände, Chroniken |
| **Pläne** | Hausnummern, Straßenverläufe, Lagen, Zonen der Themenkarten, Räume und Maße der Grundrisse | Pläne und ihre Skripte |
| **Netze** | Verbindungen, Spitznamen, wiederkehrende Gags | Beziehungsnetze |
| **Erzählen** | Geschehen, Nachrichten, Stränge, Aufenthalte, Kleidung, Profile der Hauptfiguren | Chronik, Nachrichtenprotokoll, Kapitel, Kleiderschränke, Vollprofile |
| **Prüfen** | Abschnitte mit Volltextsuche, Fundstellen, Zahlen, Ausnahmen, Dokumente mit Dokumentart | alle Dokumente, Zahlen- und Ausnahmenregister |
| **Regeln** | Leitfäden mit Abschnitten und Volltextsuche, den Formen aus ihren Abschnitten „In der Weltdatenbank“ und den Fragen ihrer Checklisten, getrennt von den Abschnitten der Welt | Leitfäden des Vaults |

**Gearbeitet wird mit der Datenbank.** Ob ein Name, eine Zahl, eine Adresse oder ein
Termin schon vergeben ist, wer zu einer Organisation gehört und wo etwas steht, wird mit
ihr abgefragt (Ding, Name, Volltextsuche), nicht aus dem Gedächtnis und nicht durch
Blättern. Nach jeder Änderung an einem Dokument wird sie neu gebaut, und ihre
Selbstprüfung läuft: Fehler werden behoben, Hinweise geprüft.

**Eine neue Welt bekommt ihre Datenbank vor dem ersten Band:** Weltkürzel für die
Kennungen festlegen, die Werkzeuge einer bestehenden Welt mit Datenbank in den eigenen
Ordner `Werkzeuge/` übernehmen und auf die eigenen Dokumente umstellen, die eigene
Namensdatenbank anlegen (Leitfaden Namensregister). Jeder neue Dokumenttyp bekommt mit
seinem ersten Band seinen Erzeuger.

---

## 4 · Abgrenzung: was steht wo

**Jede Information hat ein zuständiges Dokument.** Alle anderen verweisen darauf.

**Die Zuständigkeitsfrage lautet:** Wer ändert es, wenn es sich ändert? Dort gehört es
hin.

### Typische Grenzlinien

| Paar | Die Grenze |
|---|---|
| **Ortsband ↔ Alltagsband** | Struktur gegen Gebrauch: was es gibt, gegen wie man damit lebt |
| **Ortsband ↔ Personenband** | Ämter und Einrichtungen gegen die Menschen, die sie besetzen |
| **Personenband ↔ Vollprofil** | Zeile mit Rolle gegen Innenleben, Alltag und Geschichte |
| **Bauwerksverzeichnis ↔ Bauwerksband** | Kurzbeschreibung mit Nutzung gegen Raumfolge mit Maßen |
| **Organisation ↔ Standortbuch** | Struktur, Personal, Ausstattung gegen Gebäude und Betriebsablauf vor Ort |
| **Themenband ↔ Ortsband** | was mehrere Orte betrifft, gegen das rein Örtliche |
| **Text ↔ Plan** | Lage, Maße und Anordnung im Plan, der Rest im Text |
| **Kanon ↔ Regelwerk** | wie die Welt ist, gegen wie gearbeitet wird |

**Vier Regeln:**

**1. Kurzfassungen sind erlaubt, Kopien nicht.** Eine Zusammenfassung mit Verweis, ohne
eine Einzelheit, die in der Quelle fehlt.

**2. Nach oben ziehen, nach unten verweisen.**

**3. Die Grenze steht im Dokument**, im Zweckabsatz, mit Namen der Nachbarbände.

**4. Bei Überschneidung entscheidet der Zugriff:** Es gewinnt das Dokument, in dem
jemand zuerst nachsieht, der die Information beim Arbeiten braucht.

### Zahlen und Namen

**Das Fachdokument führt die Zahl.** Dort steht sie im Zusammenhang, mit Herleitung und
Stand. Wer sie ändert, ändert sie dort zuerst.

**Das Zahlenregister ist der schnelle Zugriff** — eine Zeile je Zahl, ohne Erklärung,
damit man beim Schreiben einer Szene nicht acht Dokumente laden muss.

**Aufgenommen wird, was mindestens eines dieser Merkmale hat:**

| Merkmal | Beispiele |
|---|---|
| kommt in mehreren Dokumenten vor | Bevölkerungszahlen, Personalstärken, Bestände |
| wird mitten in einer Szene gebraucht | Entfernungen, Fahrzeiten, Öffnungszeiten, Höhen und Maße bekannter Bauwerke |
| ist eine Summe aus Einzelwerten | Gesamtbestände, Bevölkerung der Ebene, Beschäftigtenzahlen |

**Das Register wird sofort mitgeändert, immer.** Eine Änderung ist nicht fertig, solange
das Register den alten Wert nennt.

**Bei Widerspruch gilt das Fachdokument.** Der Widerspruch ist trotzdem ein Fehler und
wird gemeldet.

**Für Namen gilt das Muster umgekehrt:** Das Namensregister führt **allein**, weil es
keine Herleitung gibt — ein Name ist vergeben oder frei. Erst eintragen, dann verwenden.

---

## 5 · Reihenfolge des Aufbaus

**Nichts wird benannt, was noch keinen Platz hat.** Eine Person braucht Wohnung und
Tätigkeit, ein Betrieb ein Gebäude, ein Gebäude eine Straße, eine Straße einen Ort.

| Stufe | Was entsteht | Warum hier |
|---|---|---|
| **1 · Rahmen** | Rahmenfestlegung, Regelwerke, leere Register, Vorbildband, Vorhabenliste | alles Weitere richtet sich danach |
| **2 · Naturraum und Geschichte** | Lage, Landschaft, Klima, Zeitachse | bestimmt, wo Orte liegen können und warum sie entstanden |
| **3 · Ortsraster** | welche Orte, wie groß, welche Rolle, wie verbunden | verhindert, dass der erste Ort alles an sich zieht |
| **4 · Orte, groß nach klein** | Ortsbände mit Struktur, Teilgebieten, Infrastruktur, dazu Pläne | der größte Ort setzt den Maßstab |
| **5 · Bauwerke** | Verzeichnis je Ort, eigene Bände für die wichtigen | füllen die Pläne und liefern Adressen |
| **6 · Organisationen** | Verwaltung, Behörden, Betriebe, Vereine, Einrichtungen | liefern Struktur und Stellen, bevor es Personal gibt |
| **7 · Menschen** | Personenbände, Kurzprofile, Vollprofile, Beziehungen | jede Person bekommt Ort, Tätigkeit und Umfeld, die es schon gibt |
| **8 · Themenbände** | Wirtschaft, Verkehr, Bildung, Gesundheit, Kultur, Überlieferung | fassen zusammen, was in den Orten steht |
| **9 · Überblicksband** | der große Band der obersten Ebene | zuletzt, weil er alles überspannt |
| **10 · Story-Rüstzeug** | Kalender, Netze, Stimmen, Schreibregeln | erst sinnvoll, wenn die Welt steht |

**Organisation vor Menschen.** Ohne Aufbau, Dienststellen und Hierarchie lässt sich
keine Rolle vergeben. Paralleles Arbeiten ist möglich, aber die Struktur steht zuerst.

**Zwei Ausnahmen:** Geschichte und Verwaltungsrahmen der obersten Ebene entstehen vorab,
obwohl ihr Band zuletzt geschrieben wird. Und was eine Hauptfigur braucht, wird
vorgezogen — die Reihenfolge ist ein Bauplan, kein Verbot.

**Der Rückgriff nach unten:** Jede Stufe darf Dinge auf tieferen Stufen erzeugen, sobald
sie erwähnt werden. Sie wandern auf die Vorhabenliste und werden dort ausgearbeitet,
nicht sofort.

---

## 6 · Zentrale Register

**Register sind die einzige Struktur, die ein neues Themengebiet ohne Umbau aufnimmt.**

**Zwei Sorten:**

| Sorte | Richtung | Register |
|---|---|---|
| **Sammelnd** | Die Welt füllt das Register; es bildet ab, was entstanden ist, und dient der Prüfung | Namen · Zahlen · Termine · Ausnahmen · Dokumentverzeichnis · Kennungen |
| **Speisend** | Das Register füllt die Welt; es hält bereit, woraus gebaut wird | Vorbildband · Vorhabenliste |

### Sammelnde Register

| Register | Inhalt | Führt |
|---|---|---|
| **Namensregister** | alle vergebenen Vor- und Nachnamen mit Zähler, nach Jahrgangsgruppen und Herkunftsart | allein; erzeugt aus der Namensdatenbank |
| **Zahlenregister** | Zahlen nach den Merkmalen aus Abschnitt 4, eine Zeile ohne Erklärung | zitiert das Fachdokument |
| **Terminregister** | Feste, Märkte, Sitzungen, Saisonwechsel, wiederkehrende Abläufe | allein |
| **Ausnahmenregister** | bewusste Regelverstöße mit Dokument, Regel, Grund, Datum | allein |
| **Dokumentverzeichnis** | alle Bände mit einer Zeile: was regelt er, was nicht | allein |
| **Kennungsregister** *(optional)* | Fahrzeug-, Funk- oder Objektnummern, sofern systematisch vergeben | allein |

**Das Terminregister ist Pflicht, sobald die Welt ein Datum hat** — dann hat sie Termine.

**Das Dokumentverzeichnis wird am häufigsten vergessen und ist das wichtigste.** Ab etwa
dreißig Dokumenten weiß niemand mehr auswendig, wo etwas steht; dann entstehen
Doppelungen, weil das zuständige Dokument nicht gefunden wurde.

**Fünf Regeln für sammelnde Register:**

1. **Ein Register erklärt nicht, es verweist.** Eine Zeile, ein Wert, eine Fundstelle.
2. **Eintrag vor Verwendung.**
3. **Register werden gelesen, nicht erinnert** — auch dann, wenn man sicher ist. Gelesen
   wird über die Weltdatenbank (Abschnitt 3a).
4. **Kein Register führt Historie.** Ausgenommen das Ausnahmenregister, in dem die
   datierte Entscheidung der Inhalt ist.
5. **Die Datenbank liest jedes Register.** Es hält die Form seines Leitfadens ein; ein
   erzeugtes Register wird nicht von Hand geändert, sondern neu erzeugt.

### Speisende Register

**Der Vorbildband** hält zu jedem gestalteten Element das reale Vorbild fest: Viertel,
Straßenzüge, Bauwerke, Einrichtungen, Baustile, Materialien, Epochen, ortstypische
Details.

| Angabe | Zweck |
|---|---|
| **Element in der Welt** | worum es geht |
| **Reales Vorbild** | Ort, Bauwerk, Stil, Epoche |
| **Was übernommen wird** | Baustil und typische Merkmale, Maßstab, Proportion, Material, Anmutung, Details |
| **Was nicht übernommen wird** | **der individuelle Grundriss**, Geschichte, Namen, Nutzung, reale Personen |

**Zum Grundriss:** Übernommen wird nur, was **zum Bautyp gehört** und deshalb bei allen
Bauten dieser Art gleich ist. Alles darüber hinaus wird selbst entworfen. **Das Vorbild
liefert die Bauart, nicht den Bauplan.** Prüffrage beim Zeichnen: Ließe sich der eigene
Plan über den des Vorbilds legen und würde weitgehend passen? Dann ist er zu nah.

**Der Vorbildband ist die einzige Stelle, an der reale Vorbilder genannt werden.** Im
Kanon steht die Welt, nicht ihre Entstehung. Er wird vor dem ersten Bauwerk begonnen und
wächst mit jedem Element mit.

**Die Vorhabenliste** sammelt Ideen und Erwähntes, das noch kein Dokument hat, mit
Reihenfolge.

**Drei Regeln für speisende Register:**

1. **Sie werden vor dem Bauen gelesen**, nicht danach.
2. **Sie dürfen Material enthalten, das nie in der Welt landet.**
3. **Sie altern anders:** Ein Vorbild bleibt gültig, auch wenn das Bauwerk fertig ist.
   Ein Vorhaben verschwindet, sobald es ein Dokument hat.

---

## 7 · Zahlen- und Summendisziplin

**Jede Zahl zieht andere nach sich.**

| Geänderte Zahl | Zieht mit |
|---|---|
| **Personalstärke einer Organisation** | Gesamtzahl · Arbeitgeberliste des Ortes und deren Summe · Kurzbeschreibung im Ortsband · Zahlenregister · jede Rechnung, die mit der Stärke begründet wurde |
| **Bestand an Gerät oder Fahrzeugen** | Bestandstabelle · Summenzeile · Verteilung über Standorte · Stellplätze · Plan · Erwähnungen in anderen Orten |
| **Bevölkerungszahl eines Ortes** | Summe der Ebene · Anteile und Verteilungen · alles, was mit der Größe begründet wurde |
| **Fläche oder Maß eines Raumes** | Flächentabelle · Gesamtfläche · Plan · möblierte Fassung · jede Einrichtung, die hineinpassen muss |

**Die Kette steht im Fachdokument.** Jedes Dokument, dessen Zahlen anderswo auftauchen,
führt eine Zeile **„Zieht mit:"** mit den betroffenen Dateien.

**Fünf Regeln:**

1. **Summen werden gerechnet, nie fortgeschrieben.**
2. **Jede Summenzeile nennt, woraus sie besteht.**
3. **Der Suchlauf nach dem alten Wert ist Pflicht** — im gesamten Bestand, ausgeschrieben
   und in Ziffern. Das ist die einzige Methode, die unbedachten Fundstellen findet.
4. **Abgeleitete Zahlen brauchen ihr Modell.** Ändert sich die Grundlage, ist sofort
   sichtbar, dass nachgerechnet werden muss.
5. **Rundung bleibt Rundung.** Exakt ist, was gezählt wird: Personal, Bestände, Plätze,
   Maße, Kennungen. Gerundet wird, was ohnehin geschätzt ist. Die Rundungsstufe bleibt
   innerhalb einer Tabelle gleich.

### Plausibilität

**Zahlen müssen tragen, nicht nur stimmen.** Wer Personal, Bestände oder Kapazitäten
festlegt, prüft an einem Modell, ob der Alltag damit funktioniert: Wie viele sind
gleichzeitig verfügbar, wie viele Plätze gibt es tatsächlich, was passiert bei Ausfall.

**Das Modell wird mit seinen Annahmen aufgeschrieben.**

**Ein Modell ohne Ausfallreserve ist kein Modell.** Urlaub, Krankheit und Ausbildung gibt
es in jeder Welt.

---

## 8 · Menschen in der Welt

**Drei Tiefenstufen, jede Person hat genau eine:**

| Stufe | Umfang | Wer |
|---|---|---|
| **Nennung** | Name, Alter, Rolle, Ort — eine Zeile | die große Mehrheit |
| **Kurzprofil** | Absatz mit Aussehen, Wesen, Umfeld | Figuren, die selbst handeln oder sprechen und wiederkommen |
| **Vollprofil** | eigenes Dokument mit Alltag, Geschichte, Beziehungen, Besitz | Hauptfiguren |

**Der Auslöser für ein Kurzprofil ist die Bühne, nicht die Zählung.** Wer nur in Listen,
Einteilungen oder Aufzählungen erscheint, bleibt eine Nennung, egal wie oft. Aufstieg ist
der Normalfall, Abstieg gibt es nicht.

**Jede wiederkehrende Person bringt eine Eigenschaft mit**, die sie unterscheidbar macht
und die sich in einer Szene benutzen lässt — ein Handwerk, eine Zuständigkeit, eine
Marotte, eine Herkunft, eine Verbindung. Das passt in eine halbe Zeile und ist der
Unterschied zwischen einem Namen und einer Person.

**Jede benannte Person hat drei Dinge:** einen Ort, eine Tätigkeit, mindestens eine Verbindung. Der Ort ist die Wohnung oder das Viertel; ohne festen Wohnort der Ort ihrer Organisation, ihres Vereins oder Betriebs, bei Leuten von außerhalb „außerhalb des Tals“ (Leitfaden Personen).

### Namen oder Funktion

**Eine unbenannte Rolle reicht, solange die Person austauschbar ist.** „Die Bedienung",
„jemand aus dem Lager" sind vollwertige Bestandteile einer Szene.

**Ein Name entsteht, wenn eine dieser Bedingungen zutrifft:**

| Bedingung | Beispiel |
|---|---|
| **Die Figur wird wiedererkannt** | beim nächsten Mal soll dieselbe Person dastehen |
| **Die Figur trägt etwas bei** | sie weiß etwas, kennt jemanden, verweigert etwas, verändert die Lage |
| **Die Rolle ist in der Welt von Gewicht** | Leitung, Zuständigkeit, Amt |

**Trifft keine zu, bleibt es bei der Funktionsbezeichnung** — auch dauerhaft. Der
Übergang geschieht im Nachhinein; die frühere Erwähnung bleibt, wie sie war.

**Die Prüffrage:** Würde jemand in der Welt nach dieser Person fragen?

### Einrichtungen und Personen

| Art | Braucht jemanden? |
|---|---|
| **Kulisse** — wird erwähnt, aber nicht bespielt | nein, der Name der Einrichtung genügt |
| **Schauplatz** — hier wird gesprochen, gewartet, gearbeitet, gestritten | ja, sofern die Rolle nicht austauschbar ist |
| **Einrichtung mit Wirkung nach außen** — Verwaltung, Bildung, Versorgung, Organisation, großer Arbeitgeber | ja, die Leitung wird benannt |

### Wie viele Personen ein Ort bekommt

**Eine Mindestzahl, nach oben offen.** Die Mindestzahl deckt ab, was ein Ort zum
Funktionieren braucht: Leitung, die wichtigsten Einrichtungen, die Organisationen vor Ort.

**Die tatsächliche Zahl hängt an drei Dingen, nicht an der Bevölkerungszahl:**

| Faktor | Wirkung |
|---|---|
| **Einrichtungen** | jede bespielte Einrichtung braucht jemanden dahinter |
| **Gesellschaftliches Leben** | wo Vereine, Feste und Treffpunkte sind, begegnet man Menschen |
| **Rolle in den Geschichten** | wo gespielt wird, wird bevölkert |

**Ein kleiner Ort mit vielen Einrichtungen bekommt mehr benannte Personen als ein
größerer mit wenigen.**

### Verteilung und Zeit

**Drei Verteilungen werden beim Anlegen geprüft**, weil sie sich sonst unbemerkt
verschieben: **Alter** (eine Welt besteht nicht aus einer Altersgruppe), **Geschlecht**
(je Gruppe geprüft, nicht im Gesamtbestand) und **Orte und Tätigkeiten** (keine Häufung
gleicher Berufe an einer Stelle).

**Geführt wird das Geburtsjahr, nicht das Alter.** Hat die Welt einen Kalender,
verschiebt sich jedes Alter mit dem Jahreswechsel.

**Beziehungen stehen in eigenen Dokumenten, getrennt nach Art:** berufliche und
öffentliche Netze auf der einen Seite, private Netze der Hauptfiguren auf der anderen.
Ein einzelnes Netz mit allem darin wird unlesbar.

---

## 9 · Bauwerke und Pläne

**Bei Widerspruch gilt der Plan** (Abschnitt 0).

### Plangattungen

| Gattung | Zeigt | Wann |
|---|---|---|
| **Übersichtskarte** | Lage der Orte zueinander, Naturraum, Verbindungen | einmal je Ebene |
| **Ortsplan** | Teilgebiete, Straßen, wichtige Gebäude | je Ort |
| **Lageplan** | Grundstück, Zufahrt, Nebengebäude, Außenflächen | je Bauwerk mit eigenem Band |
| **Geschossgrundriss** | Räume, Maße, Türen, Fenster | je Geschoss |
| **Möblierte Fassung** | dasselbe Geschoss mit Einrichtung | **bei jedem Bauwerk mit eigenem Band** |
| **Detailplan** | Einzelbereich in größerem Maßstab | bei Bauwerken, die im Text ausführlich vorkommen |

**Sieben Regeln:**

1. **Vor dem Zeichnen wird gerechnet** — Flächen, Durchgangsbreiten, Stellplätze,
   Möbelmaße. Was auf dem Papier nicht passt, passt in der Welt nicht.
2. **Der Maßstab steht im Plan** und wird beim Ändern mitgeprüft.
3. **Nach jeder Planänderung wird gerendert und angesehen.** Überlappende Beschriftung,
   Möbel in Türen und unerreichbare Räume findet man nur im Bild.
4. **Erschließung wird geprüft, nicht angenommen** — Weg hinein, Platz zum Türöffnen,
   Durchgangsbreite.
5. **Text und Plan werden zusammen geändert.**
6. **Die möblierte Fassung zieht mit.** Sie wird beim Schreiben benutzt und veraltet
   deshalb am schnellsten.
7. **Artefakte werden nicht vererbt.** Bei Überarbeitungen werden Altlasten geprüft statt
   übernommen, sonst wandern sie durch alle Folgepläne.

**In den Plan gehören** Lage, Maße, Anordnung, Türen und Fenster, Möbelstellung.
**In den Text gehören** Zustand, Material, Alter, Geräusche, Gerüche, Nutzung, was
auffällt.

**Maße werden im Text nur genannt, wenn sie eine Rolle spielen** — jede Wiederholung ist
eine Fundstelle, die veralten kann.

---

## 10 · Realität als Quelle

**Was es in der Realität gibt, wird nachgeschlagen, nicht erinnert.** Ein falsches Detail
beschädigt in einer auf Genauigkeit gebauten Welt den ganzen Rest.

**Die Recherchepflicht gilt für:**

| Sorte | Beispiele |
|---|---|
| **Technik und Ausstattung** | Modelle, Leistungsdaten, Maße, Beladung |
| **Regeln und Normen** | Vorschriften, Verfahren, Ausbildungswege, Zuständigkeiten |
| **Bau und Gestalt** | Stilmerkmale, Bauweisen, Materialien, typische Details |

**Fachsprache wird korrekt verwendet oder gar nicht.** Ein falsch benutzter Fachbegriff
täuscht Sicherheit vor.

**Normen als Gerüst, nicht als Zwang.** Reale Regelwerke liefern Aufbau, Begriffe und
Abläufe. Abweichungen sind erlaubt, wenn sie begründet sind und im Ausnahmenregister
stehen.

**Marken, Hersteller und Organisationen werden real benannt.** Dazu drei Grenzen:

- **keine realen Personen**
- **keine erfundenen Behauptungen über reale Organisationen**
- **örtliche Einheiten realer Organisationen sind erfunden** — der Verband ist echt, die
  Ortsgruppe gehört in die Welt

**Realismus ist ein Mittel.** Wo Genauigkeit die Welt trägt, wird genau gearbeitet. Wo
sie nur Aufwand ist, genügt eine plausible Angabe. Prüffrage: Merkt jemand den
Unterschied, und ändert er etwas?

---

## 11 · Konsistenz sichern

### Vor dem Schreiben

**Gelesen wird vor dem Schreiben, nicht während.** Wer erst schreibt und dann prüft,
schreibt sich in Widersprüche hinein.

**Gelesen wird vollständig**, was den Gegenstand betrifft: nicht der gefundene Absatz,
sondern der Abschnitt, in dem er steht. Die halbe Fundstelle ist die häufigste
Fehlerquelle.

**Immer geprüft werden:** das zuständige Fachdokument, die betroffenen Register, der
Plan bei Räumen, die Dokumente aus der „Zieht mit"-Liste. **Gesucht wird mit der
Weltdatenbank** (Abschnitt 3a): Ding, Name und Volltext.

### Danach

| Schritt | Prüfung |
|---|---|
| **Gegen den Leitfaden** | Hält sich das Ergebnis an die Regeln des Typs? |
| **Suchlauf nach dem alten Wert** | Steht die alte Zahl, der alte Name, die alte Angabe noch irgendwo? Gesucht wird mit der Volltextsuche der Datenbank. |
| **Verknüpfungsprüfung** | Sind alle Dokumente der Kette angepasst? |
| **Sichtprüfung** | Bei Plänen: gerendert und angesehen |
| **Datenbankprüfung** | Datenbank neu gebaut, Selbstprüfung ohne Fehler, Hinweise geprüft |

**Gemeldet wird nur, was die Prüfung gefunden hat.**

### Bei Widersprüchen

**Melden, nicht nebenbei entscheiden.** Beide Seiten benennen, Vorschlag machen,
entscheiden lassen. Offensichtliche Schreib- und Rechenfehler werden jederzeit ohne Zustimmung
berichtigt und die Berichtigung genannt. Verschiebt die Berichtigung weitere Dinge,
wird der Auftraggeber vorher über die Änderung informiert; berichtigt wird trotzdem,
denn ein Fehler bleibt ein Fehler.

**Ein aufgelöster Widerspruch wird geschlossen, nicht dokumentiert.** Bleibt er bewusst
bestehen, gehört er ins Ausnahmenregister.

**Wer einen Widerspruch findet, meldet ihn sofort**, auch wenn er mit der laufenden
Aufgabe nichts zu tun hat.

### Übergabe zwischen Sitzungen

**Festgehalten wird:** was entschieden wurde, was offen blieb, was als Nächstes ansteht,
welche Dokumente geändert wurden.

**Das Übergabedokument beschreibt den Stand, nicht den Verlauf**, und wird beim nächsten
Mal ersetzt, nicht ergänzt.

---

## 12 · Anschluss an Geschichten

**Der Kanon muss liefern, was beim Schreiben gebraucht wird** — ohne dass man mitten im
Satz nachschlagen oder erfinden muss.

| Gebraucht wird | Steht in |
|---|---|
| **Wer ist wann wo** | Kalender, Dienst- und Öffnungszeiten, Tagesabläufe der Hauptfiguren |
| **Wie kommt man hin** | Wege, Entfernungen, Fahrzeiten, Verkehrsmittel |
| **Wie sieht und klingt es dort** | Ortsband, Bauwerksband, Plan |
| **Wer kennt wen und wie** | Beziehungsnetze |
| **Wie spricht wer** | Stimmen und Sprechweisen der wiederkehrenden Figuren |
| **Was ist üblich** | Alltagsband: Gewohnheiten, Abläufe, Gebräuche |

**Fehlt eines davon, entsteht es vor der Szene, nicht darin.**

### Drei Zeitschichten

| Schicht | Inhalt | Ändert sich |
|---|---|---|
| **Grundkanon** | die Welt im Ausgangszustand | so selten wie möglich |
| **Chronik** | was in einer Geschichte geschehen ist, mit Datum | wächst mit jeder Szene |
| **Mitschriften im Story-Chat** | Ereignis- und Nachrichtenchroniken, die beim Schreiben entstehen | laufend |

**Der Grundkanon bleibt stabil, damit er wiederverwendbar ist.** Eine zweite Geschichte
beginnt wieder beim Ausgangszustand.

**Dauerhafte Veränderungen durch Szenen gehen nur in die Chronik.** Brennt ein Gebäude
ab, stirbt jemand, schließt ein Betrieb, bleibt der Grundkanon unverändert und die
Chronik hält den neuen Zustand mit Datum fest.

**Beim Lesen gilt immer beides zusammen**, und **jeder Chronikeintrag nennt die
betroffenen Dokumente**, damit die Verbindung in beide Richtungen sichtbar ist.

### Rückspeisepflicht

**Alles, was beim Schreiben entsteht, kommt sofort zurück in den Kanon** — an die
zuständige Adresse, nicht in eine Story-Notiz.

**Die Prüffrage entscheidet die Adresse:** War das schon vorher so, oder ist es gerade
passiert? Weltdetails gehen in den Grundkanon, Ereignisse in die Chronik.

**Vor jeder Szene lesen, nach jeder Szene nachtragen.** Das ist der Kreislauf, von dem
eine Welt lebt.

### Laden

**Ein festes Startpaket für den Ort, in dem gespielt wird**, alles Weitere nach Bedarf.
Die Chroniken entstehen im Story-Chat und werden dort mitgeführt.

---

## 13 · Was bewusst offen bleibt

**Eine Lücke ist kein Mangel, solange sie gewollt und aufgeschrieben ist.**

| Sorte | Beispiel | Behandlung |
|---|---|---|
| **Gerahmtes Mysterium** | etwas, das in der Welt selbst niemand weiß | als offen dokumentiert, **nie aufgelöst** |
| **Bewusst Ungenanntes** | etwas, das es gibt, aber niemand benennen würde | wird nicht umschrieben und nicht erschlossen |
| **Noch nicht gebaut** | etwas, das kommen wird, aber keinen Auslöser hatte | steht auf der Vorhabenliste |

**Der Unterschied zum echten Loch:** Eine gewollte Lücke ist aufgeschrieben. Was nirgends
steht, wurde vergessen und wird beim nächsten Durchgang als Fehler gemeldet.

**Gerahmte Mysterien brauchen einen Rahmen** — eine ausgelassene Stelle, eine fehlende
Akte, eine Frage, die mehrfach gestellt und nie beantwortet wird. Ohne ihn wirkt es nicht
geheimnisvoll, sondern unfertig.

**Die Auflösungssperre gilt auch für Umwege.** Wer Hinweise setzt, aus denen sich die
Antwort ergibt, hat das Mysterium aufgelöst, nur umständlicher.

---

## 14 · Checkliste beim Aufbau einer Welt

**Vor dem ersten Dokument**

- [ ] Sind die sechs Startentscheidungen festgehalten?
- [ ] Stehen Regelwerke, sechs sammelnde und zwei speisende Register bereit?
- [ ] Ist das Namensschema für Dokumente festgelegt?
- [ ] Ist die Weltdatenbank angelegt, mit Weltkürzel, Kennungsregister und Namensdatenbank?

**Bei jedem neuen Dokument**

- [ ] Nennt es im Zweckabsatz, was es regelt und was nicht?
- [ ] Ist es im Dokumentverzeichnis eingetragen?
- [ ] Gibt es ein Dokument, das dasselbe schon regelt?
- [ ] Hat es eine „Zieht mit"-Liste, falls seine Zahlen anderswo auftauchen?
- [ ] Trägt es die Eigenschaft `dokumentart`?
- [ ] Hält es die Schreibweisen seines Typs ein, und liest die Datenbank es (neu gebaut, Selbstprüfung ohne Fehler)?

**Bei jedem neuen Themengebiet**

- [ ] Greift einer der vier Auslöser?
- [ ] Hat es dieselbe Tiefe wie vergleichbare Themen?
- [ ] Ist die Nachtragskaskade durchlaufen?

**Bei jeder Person**

- [ ] Braucht sie überhaupt einen Namen, oder genügt die Funktion?
- [ ] Hat sie Ort, Tätigkeit und eine Verbindung?
- [ ] Ist der Name mit der Namensdatenbank vorgeschlagen und geprüft?
- [ ] Stimmen Alters- und Geschlechterverteilung in ihrer Gruppe?

**Bei jeder Zahl**

- [ ] Gehört sie ins Zahlenregister?
- [ ] Ist die Kaskade abgearbeitet und die Summe neu gerechnet?
- [ ] Wurde nach dem alten Wert im gesamten Bestand gesucht?
- [ ] Trägt sie im Modell, Ausfälle eingerechnet?

**Bei jedem Plan**

- [ ] Vor dem Zeichnen gerechnet?
- [ ] Nach dem Zeichnen gerendert und angesehen?
- [ ] Erschließung geprüft?
- [ ] Text und möblierte Fassung mitgezogen?

**Nach jeder Szene**

- [ ] Sind neue Weltdetails im Grundkanon?
- [ ] Sind Ereignisse in der Chronik, mit betroffenen Dokumenten?

---

## Fertig

Eine Welt ist arbeitsfähig, wenn die sechs Entscheidungen festgehalten sind, Pflichtkern
und Pflichtregister stehen, ihre Datenbank gebaut ist und ohne Fehler prüft und die
Checkliste beim Aufbau (Abschnitt 14) erfüllt ist.
