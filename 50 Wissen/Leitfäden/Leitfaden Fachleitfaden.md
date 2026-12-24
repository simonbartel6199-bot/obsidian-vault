# Leitfaden Fachleitfaden

**Zweck dieses Dokuments:** festlegen, wie ein Fachleitfaden entsteht — für jedes
Fachgebiet, das in Geschichten mit Handwerk, Abläufen und Fachsprache vorkommt.

**Gegenstand:** Fachleitfäden wie Feuerwehr, Rettungsdienst, Polizei, Medizin und
Pflege, Seefahrt, Luftfahrt, Justiz. Sie machen reale Vorschriften fürs Schreiben
greifbar, ohne dass man erst Hunderte Seiten lesen und selbst zusammensetzen muss, was
wo zusammengehört.

**Er regelt nicht:** wer in einer Welt antritt, mit welchen Fahrzeugen und in welcher
Struktur (**Leitfaden Organisationsband**), wie Einsätze erzählt werden (**Leitfaden
Storytelling**, B8) und wie Fachleute sprechen (**Leitfaden Dialogregeln**, B4).

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; die Vorschriften des Fachgebiets im Wortlaut, recherchiert und nie aus dem Gedächtnis; beim Projekt zusätzlich den neutralen Fachleitfaden |
| **2 · Ablegen** | neutral als `Fachleitfaden_<Fachgebiet>.md` im Wissensordner des Fachgebiets, die Projektfassung als `Fachleitfaden_<Fachgebiet>_<Projekt>.md` in den Bänden der Welt (Abschnitt 1) |
| **3 · Schreiben** | Vorschriften oben (Abschnitt 2), Kapitel nach dem Muster (Abschnitt 3), Text nach den Regeln (Abschnitt 4); als Entwurf im Chat, erst nach Freigabe in die Datei |
| **4 · Projektfassung** | aus dem neutralen Text die Welt einweben (Abschnitt 5); kein fachlicher Satz ändert sich |
| **5 · Abschließen** | `dokumentart: leitfaden` im Kopf, Begriffe wie in der Datenbank, `python3 weltdb.py selbst` ohne Fehler, Checkliste (Abschnitt 7) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Auswahl und Verdichtung des Stoffs, Beispiele, die Festlegungen der Ebene in der Projektfassung (etwa Alarmstufen) |
| **Der Auftraggeber entscheidet** | die Freigabe; jede Festlegung der Ebene, die die Vorschrift offenlässt; jede Kennzeichnung einer Verdichtung für Erzählungen |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Fachleitfäden gilt die zweite Grenze besonders streng: Fachliche Richtigkeit
bleibt.** Ein Fachleitfaden beschönigt kein Verfahren und erfindet keine Regel. Schöner
wird die Welt, in der die Verfahren angewendet werden — nicht die Verfahren selbst.

---

## 1 · Zwei Fassungen

| Fassung | Inhalt | Wandert mit |
|---|---|---|
| **Neutraler Fachleitfaden** | das Fachliche, mit neutralen Beispielen, ohne Namen und Orte einer Welt | **in jedes Projekt** |
| **Projektfassung** | derselbe Leitfaden, **erweitert um die Welt** — ihre Namen, Orte, Stufen, Einrichtungen und Beispiele | bleibt beim Projekt |

**Die Projektfassung ersetzt nichts, sie erweitert.** Der fachliche Kern ist wortgleich;
die Welt ist an den passenden Stellen eingewoben — ein Beispiel mit den eigenen Orten,
ein Kasten, was das für diese Welt heißt, eine Tabelle mit den eigenen Alarmstufen.

**Der neutrale Leitfaden führt.** Ändert sich ein fachlicher Inhalt, wird er dort
geändert und läuft in alle Projektfassungen mit.

**Dateinamen:** `Fachleitfaden_<Fachgebiet>.md` und
`Fachleitfaden_<Fachgebiet>_<Projekt>.md`.

---

## 2 · Quellen

**Die Vorschriften stehen ganz oben**, mit Kurzbezeichnung und Titel — etwa „DV 100
(Führung und Leitung im Einsatz)".

**Zahlen, Fristen, Stundenumfänge und Wortlaute werden exakt aus der Vorschrift
übernommen.** Kein Runden, kein Schätzen. Wer nachrechnet, wie lange ein Werdegang
gedauert hat, muss sich darauf verlassen können.

**Wortlautfeste Kommandos und Formeln bleiben wörtlich** — Kommandosprache,
Funkformeln, Buchstabiertafeln. Alles andere wird in eigene Worte gefasst und
verdichtet.

**Der Fachleitfaden ist eine Arbeitsfassung, keine Abschrift.** Er bündelt, was fürs
Schreiben gebraucht wird, und führt zusammen, was in den Vorschriften verstreut steht.

**Was die Vorschrift nicht regelt, sondern jede Ebene selbst festlegt**, wird als solches
gekennzeichnet — etwa Alarmstufen neben den Führungsstufen der Vorschrift. In der
neutralen Fassung steht dann ein Muster, in der Projektfassung die Festlegung der Welt.

---

## 3 · Das Kapitelmuster

**Abgeleitet aus dem ersten Fachleitfaden.** Die Reihenfolge ist bindend, die Kapitel
richten sich nach dem Fachgebiet — was es nicht gibt, entfällt, was hinzukommt, wird
eingefügt.

| # | Kapitel | Feuerwehr | Anderswo |
|---|---|---|---|
| 1 | **Ausbildungswege** | Truppmann bis Leiter einer Feuerwehr | Laufbahnen, Qualifikationen, Weiterbildungen |
| 2 | **Die Grundlogik des Handelns** | Führungsvorgang | Behandlungskreislauf, Ermittlungsablauf |
| 3 | **Stufen und Zuständigkeiten** | Führungs- und Alarmstufen | Eskalationsstufen, Dringlichkeit, Instanzen |
| 4 | **Ketten nach oben und unten** | Befehlsketten, Befehlsschemata | Anordnung, Meldung, Übergabe |
| 5 | **Abläufe auf unterster Ebene** | Handlungsketten im Trupp | eingeübte Routinen am Einsatzort oder Patienten |
| 6 | **Kommunikation** | Funkdisziplin, Buchstabiertafel, Vorrangstufen | Funk, Übergabeformate, Dokumentation |
| 7 | **Handwerk** | Knoten, Schläuche, Leitern, Rettungsgeräte | Grundhandgriffe des Fachs |
| 8 | **Sondergebiete** | Atemschutz, ABC | was eigene Regeln hat |
| 9 | **Glossar** | Begriffe aus DV 100 und FwDV | Fachbegriffe mit knapper Erklärung |
| 10 | **Kurzübersicht: wer führt und trägt was** | Trupp bis Kreis | Rollen und Verantwortungen auf einen Blick |

---

## 4 · Regeln für den Text

**Jedes Kapitel beginnt mit dem Grundsatz**, dann folgen Tabellen und Abläufe, am Ende
ein Absatz, **wofür das in Geschichten nützlich ist** — neutral in der neutralen Fassung,
mit Namen in der Projektfassung.

**Beispiele sind konkret, aber neutral.** Ein ausgefülltes Befehlsformular, ein
Funkgespräch, ein Übergabeprotokoll — mit Platzhaltern wie „Löschzug 1", „Kreisstadt",
„Altstadt", nicht mit Orten einer Welt.

**Die Praxis steht neben der Norm.** Wo in der Wirklichkeit anders gehandelt wird als
im Buch — unter Zeitdruck, im Hauptamt, unter Kollegen —, steht das dabei. **Die
Information bleibt fest, der Ton nicht.**

**Für Erzählungen darf verdichtet werden**, wenn es gekennzeichnet ist — etwa „Kommen"
nur beim ersten und letzten Wort statt bei jeder Zeile.

**Kein Absatz ohne Nutzen fürs Schreiben.** Was keine Szene je braucht, bleibt in der
Vorschrift.

---

## 5 · Die Projektfassung

**Sie entsteht aus dem neutralen Leitfaden**, nicht umgekehrt: den neutralen Text
nehmen, die Welt einweben.

**Eingewoben wird:**
- **Festlegungen der Ebene**, die die Vorschrift offenlässt — Alarmstufen,
  Führungseinrichtungen, Rufnamen
- **Beispiele mit eigenen Orten und Namen**, an der Stelle der neutralen
- **Kästen, was das für diese Welt heißt** — mit Verweisen auf Organisationsbände und
  Register
- **Die Kurzübersicht mit den Einrichtungen der Welt**

**Ein Kopfabsatz sagt, dass es eine Projektfassung ist**, auf welchem neutralen Leitfaden
sie beruht und dass der fachliche Kern wortgleich ist.

**Beim Einweben gilt:** Keine fachliche Aussage wird verändert. Wer beide Fassungen
nebeneinanderlegt, findet Unterschiede nur dort, wo die Welt dazukommt.

---

## 6 · Verhältnis zu anderen Leitfäden

| Leitfaden | Was er vom Fachleitfaden übernimmt |
|---|---|
| **Organisationsband** | nichts Fachliches — er beschreibt die Aufstellung und verweist fürs Handwerk hierher |
| **Storytelling** | eine Kurzfassung zum Funk mit Verweis, B8 |
| **Dialogregeln** | die Regel, wer fachlich mitreden kann, B4 |
| **Projektblätter** | den Verweis auf die zuständige Projektfassung |

**Kurzfassungen in anderen Leitfäden sind erlaubt**, wenn sie als solche erkennbar sind
und auf den Fachleitfaden verweisen — sie sparen Wege.

---

## 6a · In der Weltdatenbank

**Die Projektfassung** trägt im Kopf `dokumentart: leitfaden` und wird von der
Weltdatenbank als Leitfaden geführt, nicht als Kanon. Adressen, Namen und Lagen in ihren
Beispielen prüft die Datenbank nicht gegen Plan und Register.

**Begriffe wie in der Datenbank:** Funkrufnamen, Fahrzeugtypen, Dienstgrade, Funktionen
und Stichworte schreibt die Projektfassung genau wie Fuhrparkdokument, Organisationsband
und Chroniken, damit Szenen und Chroniken sie zuordnen.

**Prüfungen:** Regeln der Projektfassung, deren Verstoß an den Daten erkennbar ist (etwa
eine Rolle ohne die nötige Ausbildung oder ein Einsatz ohne passendes Fahrzeug), bekommen
eine Prüfung in der Datenbank, und die Projektfassung nennt sie.

---

## 7 · Checkliste

- [ ] Stehen die Vorschriften mit Kurzbezeichnung und Titel oben?
- [ ] Sind Zahlen, Fristen und Wortlaute exakt übernommen?
- [ ] Ist gekennzeichnet, was die Vorschrift regelt und was jede Ebene selbst festlegt?
- [ ] Folgt der Aufbau dem Kapitelmuster?
- [ ] Hat jedes Kapitel seinen Absatz, wofür es in Geschichten nützlich ist?
- [ ] Sind alle Beispiele der neutralen Fassung ohne Namen und Orte einer Welt?
- [ ] Steht die Praxis neben der Norm, wo sie abweicht?
- [ ] Ist der fachliche Kern der Projektfassung wortgleich mit der neutralen?
- [ ] Sagt der Kopf der Projektfassung, worauf sie beruht?
- [ ] Trägt die Projektfassung `dokumentart: leitfaden` im Kopf?
- [ ] Schreibt sie Funkrufnamen, Typen, Dienstgrade und Stichworte wie die Datenbank?

---

## Fertig *(Entwurf)*

Ein Fachleitfaden ist fertig, wenn er freigegeben ist, jede Zahl und jeder Wortlaut
mit der Vorschrift übereinstimmt, die Projektfassung im fachlichen Kern wortgleich mit
der neutralen ist, die Checkliste ganz erfüllt ist und die Selbstprüfung der
Weltdatenbank ohne Fehler läuft.
