# Leitfaden Dienstgebäudebuch

**Zweck dieses Dokuments:** festlegen, wie das Buch über das Gebäude einer Organisation
aufgebaut ist, wie ein Raum beschrieben wird und wie es mit Organisationsband,
Gebäudeführer und Plänen zusammenhängt.

**Gegenstand:** Wache, Revier, Rettungswache, Betriebshof, Depot, Leitstelle — jedes
Gebäude, in dem eine Organisation arbeitet. Wann es ein eigenes Buch bekommt, steht im
**Leitfaden Dokumenttypen, Abschnitt 6.4** und im **Leitfaden Ortsband, Abschnitt 7** (Gefahrenabwehr, Das Gerätehaus).

**Er regelt nicht:** die Organisation selbst (Leitfaden Organisationsband), öffentliche
Bauwerke (Leitfaden Bauwerksbuch), Wohnhäuser (Leitfaden Hausbuch) und die Zeichnung
(Leitfaden Pläne).

**Das Buch trägt Gebäude und Betrieb darin.** Struktur, Personal und Ausstattung der
Organisation stehen im Organisationsband, auch wenn sie hier sitzen.

**Bei Widerspruch zwischen Text und Plan gilt der Plan.**

---

## 0 · Kurzablauf

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Dokumenttypen, Abschnitt 6.4 und Leitfaden Ortsband, Abschnitt 7 (wann ein eigenes Buch); den Organisationsband; die Projektfassung des Fachleitfadens; Regelbuch, Abschnitte 2 und 3 |
| **2 · Fragen, was es gibt** | in der Weltdatenbank: `ding "<Gebäude>"`, `fahrzeuge "<Organisation>"`, Formen mit `formen "Dienstgebäudebuch"`; dazu Pläne und Gebäudeführer |
| **3 · Plan zuerst** | Stellplätze, Tore und Wege sind gerechnet, bevor ein Fahrzeug darin beschrieben wird (Abschnitt 1) |
| **4 · Schreiben** | Kopf, dann die Abschnitte 1 bis 5 (Abschnitt 2), je Raum die sieben Etiketten; Außenarchitektur grob oder selbst nach dem Zuschnitt (Abschnitt 3); Maße und Flächen auf Plausibilität rechnen; Stil, Bauweise und Epoche recherchieren, nie aus dem Gedächtnis; als Entwurf direkt ins Buch und vollständig im Chat, Vermerk bis zur Freigabe |
| **5 · Abschließen** | Stellplätze mit Organisationsband und Fuhrparkdokument abgleichen, `sh alle_notizen.sh`, `python3 weltdb.py selbst` ohne Fehler und ohne Abweichung zwischen Plan und Buch, Checkliste (Abschnitt 10) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Räume, Ausstattung, Wanddeko, Alarmweg, Parkplätze, Hof |
| **Der Auftraggeber entscheidet** | die Freigabe; jede Änderung der Stellplatzbelegung (sie läuft in Organisationsband und Fuhrparkdokument mit); jedes Fahrzeug, das nicht in seinen Stellplatz passt |

---

## Grundsatz · Die Welt ist besser als die Realität

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Dienstgebäude heißt das:** Die Wache ist sauber, die Technik funktioniert, die
Räume sind hell, die Küche ist gut ausgestattet, der Hof ist aufgeräumt. Wer in einem
alten Gebäude arbeitet, arbeitet in einem gepflegten alten Gebäude. Umkleiden gibt es für
alle, getrennt und ausreichend groß.

**Sichtbeton kommt nicht vor** — auch nicht in Hallen, Werkstätten oder Treppenhäusern.

**Im Zweifel die schönere Variante.**

**Fachliche Richtigkeit bleibt:** Hallenmaße, Torbreiten, Schwarz-Weiß-Trennung,
Leitstellentechnik und Alarmwege funktionieren wie in der Wirklichkeit.

**Reibung ist erlaubt, wenn sie einen Grund hat:** ein Provisorium, eine zu enge Halle,
ein Anbau aus Not.

---

## 1 · Vor dem Schreiben

| Quelle | Wofür |
|---|---|
| **Pläne** — Lageplan, Grundrisse je Geschoss, Hallenpläne | alles Räumliche; sie entstehen vor oder mit dem Text |
| **Organisationsband** | wer hier sitzt, welche Fahrzeuge, welche Dienstformen |
| **Gebäudeführer** | ob das Gebäude dort mit Außenarchitektur geführt wird |
| **Fachleitfaden** | Anforderungen des Betriebs — Alarmwege, Hygiene, Technik |

**Der Plan entsteht vor oder mit dem Text.** Bei einer Wache gilt das doppelt: Stellplätze,
Tore und Wege müssen gerechnet sein, bevor ein Fahrzeug darin beschrieben wird.

---

## 2 · Umfang und Aufbau

**Richtwert: 30.000 bis 60.000 Zeichen** für eine Wache mit mehreren Gebäudeteilen. Ein kleines
Dienstgebäude kommt mit einem Drittel aus.

**Gezählt werden Zeichen mit Leerzeichen, ohne Überschriften. Die Spannen sind Richtwerte,
keine Vorgabe.** Ein Kapitel, das seine Pflichtfragen beantwortet, ist vollständig, auch wenn
es darunter bleibt; es wird nicht gestreckt.

| # | Teil | |
|---|---|---|
| — | **Kopf** — Zuschnitt, Steckbrief, Planliste | Pflicht |
| 1 | **Wo das Personal parkt** | Pflicht |
| 2 | **Der Alarmweg** | Pflicht bei Einsatzgebäuden |
| 3 | **Gebäudeteil für Gebäudeteil** | Pflicht |
| 4 | **Der Hof** | Pflicht |
| 5 | **Was hier anders ist als anderswo** | optional |

---

## 3 · Der Kopf

### Zuschnitt

**Ein kurzer Absatz, der sagt, was in diesem Buch steht und was im Gebäudeführer.**

**Die Architektur richtet sich danach, ob das Gebäude bemerkenswert ist:**

| Gebäude | Gebäudeführer | Dienstgebäudebuch |
|---|---|---|
| **architektonisch bemerkenswert** — historisches Gebäude, besondere Bauform | Stufe G: führt die Außenarchitektur mit allen baulichen Fakten | umschreibt sie **grob**, mit Verweis, und führt die **gesamte Innenarchitektur** |
| **Zweckbau** | kein Eintrag, das Aufnahmekriterium ist nicht erfüllt | beschreibt die Außenarchitektur **selbst, in wenigen Sätzen** |

**Die Innenarchitektur steht immer hier**, weil Architektur und Nutzung innen zu eng
verzahnt sind, um sie zu trennen.

### Steckbrief — als Tabelle

| Feld | |
|---|---|
| **Lage** | Pflicht |
| **Baujahr**, Anbauten mit Jahr | Pflicht |
| **Gebäudeteile** mit Maßen | Pflicht |
| **Wer hier Dienst tut**, mit Verweis auf den Organisationsband | Pflicht |
| **Stellplätze** gesamt | Pflicht |
| **Gebäudeführer-Nummer** | wenn vorhanden |

### Planliste

**Alle Pläne mit Dateinamen** — Lageplan, Grundrisse je Geschoss, Hallen und Anbauten.

---

## 4 · Abschnitt 1 · Wo das Personal parkt

**Der erste Abschnitt**, weil jede Szene mit dem Ankommen beginnt.

**Pflichtfragen:** Wo parken die Kräfte im Dienst, wo die Freiwilligen bei Alarm, wo
Besucher? Wie kommt man von dort ins Gebäude? Was passiert, wenn es voll ist?

---

## 5 · Abschnitt 2 · Der Alarmweg

**Pflicht bei Einsatzgebäuden** — Feuerwache, Rettungswache, Revier.

**Pflichtfragen:**
- Welchen Weg nehmen die Kräfte vom Aufenthaltsraum, vom Schlafraum, von der Werkstatt
  zur Halle?
- Wo wird umgezogen, und in welcher Reihenfolge — Schwarz und Weiß getrennt?
- Welchen Weg nehmen Freiwillige, die von außen kommen?
- Wie lange dauert es bis zum Ausrücken?

**Der Alarmweg ist die Szene, die in jedem Wachbuch am häufigsten gebraucht wird** — und
die, bei der ein falscher Plan am meisten auffällt.

---

## 6 · Abschnitt 3 · Gebäudeteil für Gebäudeteil

**Gegliedert nach Gebäudeteil, darin nach Geschoss**, in der Reihenfolge, in der man sie
betritt.

**Die Überschrift trägt Lage und Maße:**

> ### Integrierte Leitstelle (Achsen 1–4, 16 × 13 m)

### Die sieben Raumetiketten

**Verbindlich, in dieser Reihenfolge.** Ein Etikett ohne Inhalt fällt weg — eine
Umkleide braucht keine Wanddeko.

| Etikett | Inhalt |
|---|---|
| **Böden** | Belag, Aufbau, Besonderheit — Doppelboden, Hallenboden, rutschhemmend |
| **Decken** | Höhe, abgehängt oder offen, Schallschutz, Beleuchtung |
| **Stützen** | wo, wie viele, oder keine |
| **Türen** | Lage, Art, Zugangssicherung, wohin sie führen |
| **Fenster** | Lage, Himmelsrichtung, Schutz, Ausblick |
| **Ausstattung** | Arbeitsplätze, Technik, Möbel, Geräte |
| **Wanddeko** | was an den Wänden hängt — Karten, Fotos, Wappen, Erinnerungsstücke |

**Die Wanddeko ist mehr als Schmuck.** Eine alte Kreiskarte, das Foto vom
Jahrhunderthochwasser, das Wappen der Partnerwehr — daraus besteht die Geschichte einer
Wache, und daran bleibt beim Schreiben der Blick hängen.

### Hallen

**Je Halle zusätzlich:** Tore mit Breite und Richtung, Stellplätze mit Nummer und
Fahrzeug, Durchfahrten, Lagerflächen.

**Die Stellplatzbelegung steht hier und im Organisationsband** — bewusst doppelt, weil
sie verschiedene Fragen beantwortet: hier **wie man hinkommt**, dort **welches Fahrzeug
wo steht**. **Bei Widerspruch entscheidet der Plan**; beide stehen gegenseitig in der
„Zieht mit"-Liste.

### Maße

**Maße stehen im Plan.** Im Text nur, wo sie für den Betrieb zählen — Hallenlängen,
Torbreiten, Stellplatzzahl, Raumgröße in der Überschrift.

---

## 7 · Abschnitt 4 · Der Hof

**Pflichtfragen:** Wie groß, wie befestigt? Wo stehen Fahrzeuge draußen, wo wird geübt,
wo gewaschen, wo getankt? Wie fährt man ein und aus?

---

## 8 · Abschnitt 5 · Was hier anders ist als anderswo — optional

**Eigenheiten, Provisorien, Umbauten, die nicht ins Raster passen.** Ein Anbau aus
Platznot, eine Halle, die zu kurz ist, ein Raum, der zweimal umgewidmet wurde.

---

## 9 · Was nicht ins Dienstgebäudebuch gehört

| Nicht hier | Sondern |
|---|---|
| Struktur, Personal, Dienstformen der Organisation | Organisationsband |
| Fahrzeugtechnik, Maße, Leistungsdaten | Fuhrparkdokument |
| Außenarchitektur eines bemerkenswerten Gebäudes im Detail | Gebäudeführer |
| Einsatzabläufe, Befehlsketten | Fachleitfaden |
| Maße und Wandverläufe im Einzelnen | Pläne |
| Ereignisse aus Geschichten | Chronik |

---

## 9a · In der Weltdatenbank

**Was die Weltdatenbank aus dem Dienstgebäudebuch liest** (Leitfaden Worldbuilding, Abschnitt 3a;
Leitfaden Dokumenttypen, Abschnitt 1.7). Die Formen sind verbindlich.

| Gegenstand | Form | wird in der Datenbank zu |
|---|---|---|
| **Bauwerk** | Name und Nummer wie im Gebäudeführer | Fundstellen am Bauwerk |
| **Räume** | aus den Grundrissen (Leitfaden Pläne, 11a), Planordner wie der Name des Buchs; die Raumtabelle im Text führt dieselben Raumnamen | Räume mit Flächen; die Prüfung vergleicht Plan und Buch |
| **Maße** | Teilbereiche als `Vorhalle 19,2 × 9,1 m` | Maße der Teilbereiche |
| **Personen** | Personenzeile (Leitfaden Dokumenttypen, 1.2) | Personen mit Rolle und Bauwerk |
| **Öffnungszeiten** | ein Satz mit dem Namen des Orts vor der Zeit: Wochentage, Spanne, Zeitraum | Öffnungszeiten |

**Fahrzeuge** stehen im Fuhrparkdokument; das Buch nennt die Stellplätze so, wie das
Fuhrparkdokument sie führt.

---

## 10 · Checkliste

- [ ] Sagt der Zuschnitt, ob die Außenarchitektur hier oder im Gebäudeführer steht?
- [ ] Ist der Steckbrief eine Tabelle, mit Verweis auf den Organisationsband?
- [ ] Sind alle Pläne mit Dateinamen gelistet?
- [ ] Steht „Wo das Personal parkt" am Anfang?
- [ ] Ist bei Einsatzgebäuden der Alarmweg beschrieben, samt Umziehen?
- [ ] Trägt jede Raumüberschrift Lage und Maße?
- [ ] Hat jeder Raum die zutreffenden der sieben Etiketten, in fester Reihenfolge?
- [ ] Hat jede Halle Tore, Stellplätze und Belegung?
- [ ] Stimmt die Stellplatzbelegung mit Organisationsband und Plan überein?
- [ ] Kommt kein Sichtbeton vor?
- [ ] Ist überall die schönere plausible Variante gewählt worden?
- [ ] Stehen Räume, Maße, Personen und Stellplätze in der Form aus dem Abschnitt „In der Weltdatenbank“?
- [ ] Ist die Datenbank neu gebaut, und läuft ihre Selbstprüfung ohne Fehler?

---

## Fertig

Das Dienstgebäudebuch ist fertig, wenn jeder Teil freigegeben ist, Plan, Buch,
Organisationsband und Fuhrparkdokument bei den Stellplätzen übereinstimmen, die
Checkliste ganz erfüllt ist und die Selbstprüfung der Weltdatenbank ohne Fehler läuft.
