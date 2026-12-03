---
typ: pruefbericht
dokumentart: arbeit
welt: "[[Firbrook]]"
datum: 2026-12-03
tags: [pruefbericht, gesamt, verlinkung, konsistenz, namen, fuhrpark, karte]
---
# Gesamtprüfung Firbrook (2026-12-03)

Geprüft mit: Weltenpflege (Konsistenz, Verlinkung), Namenswerk (Registerstand), Fuhrparkprüfung (Feuerwehr, Rettungsdienst), Kartenwerk (Stadtplan ↔ Notizen), Personen-IDs (Register). Grundlage: Repository-Stand nach Commit 85ef229, Weltjahr 2026. Nichts davon ist umgesetzt.

## Überblick

| Bereich | Fehler / Widerspruch | Rückfrage | Hinweis / Werkzeug |
|---|---|---|---|
| Konsistenz | 0 (Alter, Geburtsjahre, Zeitspannen sauber) | – | 3 Alias-Kollisionen |
| Verlinkung | 3 tote Links (bekannt) | – | 129 Waisen, 1.155 sichere unverlinkte Nennungen |
| Namen | 24 Zähler zu niedrig | 85 Namen ohne Registereintrag | 164 Zähler zu hoch (meist historische Personen ohne Notiz) |
| Fuhrpark Feuerwehr | 1 (Norm HLF 20) | 3 | 1 |
| Fuhrpark Rettungsdienst | 0 | – | 1 |
| Karte | 0 | 4 | 26 Ensembles und Orte außerhalb des Blatts (gewollt) |

## 1 · Fehler und Widersprüche

1. **[[Fuhrparkdokument_Feuerwehr]] 1/46-1 HLF 20:** Aufbau „nach DIN 14530-11“; das ist die Norm des LF 20, für das HLF 20 gilt DIN 14530-27.
2. **Namensregister, 24 Zähler zu niedrig:** Namen werden öfter verwendet, als das Register zählt (u. a. Anna 0/2, Brunel 0/2, Marga 1/2, Claire 1/2, Yara 1/2, Gregor 1/2, MacAulay 1/2, Ferreira 2/3; dazu je 1× Eva, Bela, Christa, Franz, Paul, Ben, Nick, Roman, Kai, Claude, Peter, Martin, Ömer, Jan, Niko, Lennox). Jede Stelle vor der Korrektur nachlesen.

## 2 · Unplausibel

1. **[[Fuhrparkdokument_Feuerwehr]] 2/49-1 LF 20, Baujahr 1984, Mercedes-Benz SK 1625:** Die Bezeichnung LF 20 gibt es erst seit der Normreihe DIN 14530 ab etwa 2007 (1984: LF 16/12 oder LF 16-TS); die Baureihe SK kam erst Ende der 1980er (1984: NG). Bitte mit Firecrawl gegenprüfen, bevor geändert wird.

## 3 · Rückfragen

1. **1/46-1 HLF 20 mit Staffelkabine 1/5:** Normtyp ist Gruppe 1/8. Gewollt (enge Altstadt)? Dann Ausnahmenregister.
2. **1/44-1 LF 10:** nur 2 Atemschutzgeräte genannt, Mindestbeladung 4. Liegen weitere im Geräteraum oder ist es so gewollt?
3. **Namen ohne Registereintrag (85):** zum größten Teil Scherznamen (Zufall, Schweiß, Tisch, Steifen, Bier u. a.), historische Personen mit Beinamen (der Jüngere, Breitschulter) und Normannen-Namen (Peverel, Malet, Picot …), dazu deutsche Vornamen (Christian, Dirk, Rainer, Kurt, Gerd, Tim, Frank, Axel u. a.) und Sveinsson, Talbot. Sollen Scherznamen und historische Namen ins Register oder bewusst außerhalb bleiben (dann als Regel im Leitfaden)?
4. **164 Zähler zu hoch:** meist historische Personen aus den Vereinsbüchern und Bänden ohne eigene Personennotiz (z. B. Ronald Baird, Seumas Gunn, Rekordhalter Eishockey). Das Register ist hier vermutlich richtig, es fehlen die Notizen: soll das Personenskript historische Personen aus den Vereinsbüchern erfassen?
5. **Karte, Nummern ohne Beschriftung:** Feuerwache (ST-42), Wache Nordwest (ST-53), Rettungswache (ST-55), Stadtverwaltung (ST-62) tragen im Stadtplan keine Kennnummer. Nachtragen im Kartenskript?

## 4 · Dopplungen

1. **Alias-Kollisionen:** „Stadtverwaltung“, „Polizeiinspektion“, „Kloster“ zeigen je auf Organisation und Gebäude; „Pilgerstraße“ und „Diviciacosstraße“ je auf Straße und Ensemble (ST-04, ST-05); „Allt a' Ghiuthais“ auf Firbrook und den Fluss Fir Brook. Vorschlag: in den Generatoren kurze Sammelaliase nur einer Notiz geben (Organisation bzw. Straße).
2. **Doppelte Personennotizen:** keine mehr (Côté, Nair, Ehrhardt heute bereinigt); kein voller Name doppelt (Grundsatz 8 erfüllt).

## 5 · Verlinkung

- **Tote Links (3):** Kilbrannan Rovers (2), IK Skarvik (1): Notizen folgen mit dem Ligenband.
- **Waisen (129):** Feste und Bräuche 49, Personen heute 41, Bauwerke 29, historische Personen 6, Orte 4. Ursache systematisch: Die Generatoren verlinken Feste nicht vom Ort bzw. Terminregister zurück, Personen nicht von Organisation oder Viertel. Vorschlag: Rückverweise in den Skripten ergänzen statt einzeln.
- **Unverlinkte Nennungen (1.155 sicher):** am häufigsten Vorland (52), Unterstadt (44), Glenhaven (38), Ategnatastraße (33), Firwater (31), Salzpass (28), Mühlkanal (27). Vorschlag: Generatoren verlinken bekannte Orts- und Straßennamen im Fließtext automatisch.

## 6 · Sonstiges

- „Christoph Silverpeak“ (RTH) steht in der Übersicht des [[Fuhrparkdokument_Rettungsdienst]] ohne eigenen Abschnitt (Fremdbetreiber DRF; vermutlich gewollt).
- Doppelte Nummern ST-27, ST-30, ST-37: Organisation und Gebäude gleich nummeriert (gewollt); ST-30 von Hochschule und Abtei gemeinsam genutzt (bekannt).
- ID-Register: drei verwaiste IDs nach der Bereinigung, sonst unauffällig.

## Vorschläge zum Umsetzen

- [ ] 1. HLF 20: Normangabe auf DIN 14530-27
- [ ] 2. LF 20 von 1984: Bezeichnung und Fahrgestell nach Recherche angleichen
- [ ] 3. HLF 20 Staffel und LF 10 Atemschutz: Entscheidung Simon, ggf. Ausnahmenregister
- [ ] 4. Namensregister: 24 Zähler erhöhen (nach Nachlesen)
- [ ] 5. Regel für Scherznamen und historische Namen im Register festlegen
- [ ] 6. Personenskript: historische Personen aus den Vereinsbüchern erfassen
- [ ] 7. Generatoren: Sammelaliase entflechten, Rückverweise für Feste und Personen, Fließtext-Verlinkung, verwaiste Notizen aufräumen, Titel „Dr.“ beim Abgleich
- [ ] 8. Kartenskript: Kennnummern ST-42, ST-53, ST-55, ST-62 beschriften
