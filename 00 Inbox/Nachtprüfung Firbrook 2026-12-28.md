---
typ: bericht
dokumentart: arbeit
abarbeiten: true
tags: [bericht, nachtpruefung]
---
# Nachtprüfung Firbrook 2026-12-28

*Ganzer Kanon der Welt Firbrook, automatisch in der Nacht geprüft. 2 Befunde offen, **2 neu**, 0 seit der letzten Nacht erledigt; 61 weitere sind durch das Ausnahmenregister gedeckt. Geändert wird nichts – Korrekturen nur nach deinem OK.*

*Erledigte Punkte abhaken. Sind alle abgehakt, verschwindet der Bericht von selbst; bleibt etwas offen, kommt es in den nächsten Bericht.*

> [!warning] Nicht alle Prüfungen liefen

> - Firbrook fuhrpark Fuhrparkdokument_MacPherson_Hof.md: teilweise ausgewertet – keine Übersicht mit Spalte Funkrufname: Abgleich Übersicht ↔ Abschnitt nicht möglich
> - Firbrook fuhrpark Fuhrparkdokument_Privatfahrzeuge.md: nicht ausgewertet – keine Übersicht mit Spalte Funkrufname und keine Abschnitte „### Funkrufname · Typ · Baujahr · Stellplatz“ erkannt; das Dokument folgt nicht dem Schema der Einsatzfahrzeuge
> - Firbrook fuhrpark Fuhrparkdokument_Stadtwerke.md: teilweise ausgewertet – keine Übersicht mit Spalte Funkrufname: Abgleich Übersicht ↔ Abschnitt nicht möglich

## Inhaltlich (Claude)

- [ ] **Widerspruch** · [[Kapitel 001]] (Z. 119) ↔ [[Organisationsband_Feuerwehr#Woran man Funktionen erkennt]] (Z. 845, 848) / [[Fachleitfaden_Feuerwehr_Firbrook]] (Z. 1572): Céline führt den Zimmerbrand „in der Einsatzleiterweste“; die Wehr führt aber mit Kollern („Rot | Zugführer und C-Dienst“), Westen tragen nur A-Dienst, Fachberater und Einsatzabschnittsleiter – es gilt der Fachband: roter Koller.
- [ ] **Widerspruch** · [[Kapitel 001]] (Z. 404–414) / [[Chronik_Firbrook]] (Z. 38) ↔ [[Vollprofil_Rhiannon_MacPherson#X · Lieblingsorte und Hobbys]] (Z. 151) / [[Privates_Netz_Firbrook#Rhiannon ↔ Cilian]] (Z. 137): Bei Heaven Shall Burn aus dem Traktorradio „heben die Kühe alle gleichzeitig den Kopf“, und die Geschwister staunen, dass der andere Metal hört („Seit wann hört sie die?“); laut Vollprofil hört Rhiannon auf dem Traktor so laut, „dass die Rinder sich daran gewöhnt haben“, laut Privatem Netz hören beide Metal und nur „wie viel es dem anderen bedeutet“ weiß keiner – es gelten Vollprofil und Privates Netz; Kühe und Chronikzeile („Cilian [merkt], dass sie Metal laut hört“) anpassen oder die Szene als gewollt festhalten.
- [ ] **Rückfrage** · [[Kapitel 001]] (Z. 38) / [[Chronik_Firbrook]] (Z. 26) ↔ [[Vollprofil_Simon_Bartel#XIV · Typischer Alltag]] (Z. 277) / [[Organisationsband_Feuerwehr]] (Z. 340): Simon wird am Dienstag um 12:23 in der „Mittagspause vom Ring“ in Kirchacker alarmiert und fährt mit; laut Vollprofil und Personaltabelle ist er dienstags tagsüber am Ring und für Alarme nicht erreichbar (Esme sagt es im Kapitel selbst, Z. 463/467) – gewollte Ausnahme (dann Halbsatz im Vollprofil oder Ausnahmenregister) oder Szene anpassen?
- [ ] **Fehler** · [[Chronik_Firbrook]] (Z. 6) / [[Nachrichtenprotokoll_Firbrook]] (Z. 6): Die Kennzeichnungszeile ist ein Satzrest („**Kennzeichnung:** bis zur Bestätigung, *(offen)* für Ungeklärtes.“), *(Entwurf)* wurde gestrichen, obwohl Z. 43–44 der Chronik und Z. 35–39 des Nachrichtenprotokolls *(Entwurf)* tragen – Zeile wie in den Bänden wiederherstellen („*(Entwurf)* bis zur Bestätigung …“).
- [ ] **Fehler** · Werkzeug namen.py ↔ [[Namensregister_neutral]] (Z. 541): Das Skript meldet „Namensregister nicht auf dem Stand“ (Skriptbefund und Werkzeugtest testfall_datenbank), obwohl sich nur das Datum „Stand 27.12.2026“ → „Stand 28.12.2026“ unterscheidet; Zähler und Namen sind gleich – Werkzeugfehler: `stand()` sollte das Tagesdatum beim Vergleich ausnehmen, sonst schlägt die Prüfung jeden Tag an, an dem `alle_notizen.sh` nicht lief.
- [ ] **Rückfrage** · [[Tagesblatt_Firbrook]] (Z. 13) / [[Sportchronik_Firbrook]] (Z. 33) ↔ [[Kapitel 001]] (letzte Zeile „*14:44 Uhr.*“) / [[Nachrichtenprotokoll_Firbrook]] (Z. 39, 14:44): Die Zeit der Geschichte steht auf 14:41, weil sport.py nur den letzten Chronikeintrag liest; das Kapitel endet um 14:44 – Chronikzeile auf 14:44 erweitern oder so lassen?
- [ ] **Rückfrage** · [[Kapitel 001]] (Z. 366) ↔ [[Natur-und-Klimaband]] (Z. 100): Am MacPherson-Hof ist „die Sonne schon seit elf“ hinter dem Grat, während sie im Tal mittags durch die Engstelle im Süden scheint (Hauptplatz ca. 9:55–14:15); für den Hof gibt es keine eigene Angabe – ist der frühe Bergschatten dort gewollt?

Gelesen: Ausnahmenregister ganz; Diffs aller 44 geänderten Dokumente seit der letzten Nacht (Bände, Arbeitsdokumente, Erzählgrundlagen, Kanonchronik, Grafiken); Kapitel 001 von „Advent im Tal“ (neu, Stränge 1–8) ganz, mit Unteragent gegen Hausbücher, Fuhrpark, Vollprofile, Privates Netz, Klimaband, Terminkalender und Feuerwehrbände gegengeprüft und Befunde nachgeprüft. Stimmig: Jules Vincent statt Heledd Monaghan überall nachgezogen (Register, Zähler); Verteilungen Fischerwiek 57, Unterstadt 73, Klosterbrunn 66, Kirchacker 68 rechnen; MacPherson-Hof Obergeschoss 150,0 m² mit Gang; Naturkundemuseum (ST-71, 45.000 Besucher, Arbeitsplätze 230); Bahn seit 1874; Tag der offenen Tür der Polizei (Kapitel 8, Terminregister); Notfallseelsorge Barnabas Maguire; Marktmobil; Barre Motorsport in der Firestone GT Series.

## Neu seit der letzten Nacht

### Fehler (1)

- [ ] Namensregister nicht auf dem Stand der Namensdatenbank: Namensregister nicht auf dem Stand der Namensdatenbank (2 Zeilen abweichend; von Hand geändert oder `alle_notizen.sh` nicht gelaufen; `python3 namen.py schreiben` schreibt es neu) %%fp:d2ee89412601%%

### Hinweis (1)

- [ ] Werkzeugtests: Ergebnis weicht vom erwarteten ab: testfall_datenbank: ABWEICHUNG (python3 tests/tests.py testfall_datenbank zeigt die Zeilen) %%fp:265049b2e5ad%%

## Gesamtstand

| Welt | Prüfung | Art | Anzahl |
|---|---|---|---|
| Firbrook | Namensregister nicht auf dem Stand der Namensdatenbank | Fehler | 1 |
| Firbrook | Werkzeugtests: Ergebnis weicht vom erwarteten ab | Hinweis | 1 |

## Alle Befunde

> [!note]- Firbrook · Namensregister nicht auf dem Stand der Namensdatenbank (1)
> - Namensregister nicht auf dem Stand der Namensdatenbank (2 Zeilen abweichend; von Hand geändert oder `alle_notizen.sh` nicht gelaufen; `python3 namen.py schreiben` schreibt es neu)

> [!note]- Firbrook · Werkzeugtests: Ergebnis weicht vom erwarteten ab (1)
> - testfall_datenbank: ABWEICHUNG (python3 tests/tests.py testfall_datenbank zeigt die Zeilen)

## Durch das Ausnahmenregister gedeckt (61)

Diese Befunde der Prüfskripte stehen als bewusste Ausnahme im Ausnahmenregister und zählen nicht als offen.

> [!note]- Gedeckte Befunde (61)
> - Firbrook · Nummer bei mehreren Notizen: nummer: ST-37 · notizen: Polizeiinspektion, Polizeiinspektion (Unterstadt) ← *Organisationen tragen die Gebäudenummer ihres Hauses; mehrere Organisationen in einem Haus führen dieselbe Nummer: **ST-37** Polizeiinspektion, **ST-27** Agatha-MacCorquodale-Schulen, **ST-30** Abtei St. Johannes und Isla-Hochschule (07.12.2026)*
> - Firbrook · Nummer bei mehreren Notizen: nummer: ST-27 · notizen: Agatha-MacCorquodale-Schulen, Schulzentrum der Agatha-MacCorquodale-Schulen (Fischerwiek) ← *Organisationen tragen die Gebäudenummer ihres Hauses; mehrere Organisationen in einem Haus führen dieselbe Nummer: **ST-37** Polizeiinspektion, **ST-27** Agatha-MacCorquodale-Schulen, **ST-30** Abtei St. Johannes und Isla-Hochschule (07.12.2026)*
> - Firbrook · Nummer bei mehreren Notizen: nummer: ST-30 · notizen: Isla-Hochschule, Abtei St. Johannes, Kloster (Klosterbrunn) ← *Organisationen tragen die Gebäudenummer ihres Hauses; mehrere Organisationen in einem Haus führen dieselbe Nummer: **ST-37** Polizeiinspektion, **ST-27** Agatha-MacCorquodale-Schulen, **ST-30** Abtei St. Johannes und Isla-Hochschule (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Firbrook, Fir Brook ← *Firbrook, Fir Brook: Stadt **Firbrook** und Bach **Fir Brook**, beide gälisch *Allt a' Ghiuthais* (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Das Hochwasser (1372), Das Hochwasser (1927) ← *Das Hochwasser (1372), Das Hochwasser (1927), Der Lawinenwinter (1951), Der Lawinenwinter (1999): gleichartige Ereignisse mit gleichem Namen, getrennt durch das Jahr (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Der Lawinenwinter (1951), Der Lawinenwinter (1999) ← *Das Hochwasser (1372), Das Hochwasser (1927), Der Lawinenwinter (1951), Der Lawinenwinter (1999): gleichartige Ereignisse mit gleichem Namen, getrennt durch das Jahr (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Hausbuch_Blandovikastrasse_4, Hausbuch_Blandovikastrasse_3 ← *Notizen Hausbuch_Blandovikastrasse_3 und Hausbuch_Blandovikastrasse_4: zwei Häuser derselben Straße, nur die Hausnummer verschieden (17.12.2026)*
> - Firbrook · seltener typ-Wert: typ: welt · anzahl: 1 · notizen: Firbrook ← *Seltener typ-Wert bei Einzelstücken: welt (Firbrook), gebirge (Silverpeaks), arbeitsdokument (Gestaltungskatalog) (17.12.2026)*
> - Firbrook · seltener typ-Wert: typ: gebirge · anzahl: 1 · notizen: Silverpeaks ← *Seltener typ-Wert bei Einzelstücken: welt (Firbrook), gebirge (Silverpeaks), arbeitsdokument (Gestaltungskatalog) (17.12.2026)*
> - Firbrook · Alias zugleich Name oder Alias einer anderen Notiz: alias: feuerwehr · notizen: Freiwillige Feuerwehr der Stadt, 50 Wissen/Feuerwehr/Feuerwehr ← *A-Dienst der Feuerwehr ohne Vertretung auf dem Papier (24.11.2026)*
> - Firbrook · Fuhrparkdokument: stufe: Rückfrage · fahrzeug: 1/44-1 · befund: nur 2 Atemschutzgeräte genannt, Mindestbeladung LF 10: 4 (weitere im Geräteraum?) · dokument: Fuhrparkdokument_Feuerwehr ← *LF 10 (1/44-1) mit zwei Pressluftatmern in der Kabine (03.12.2026)*
> - Firbrook · Fuhrparkdokument: stufe: Rückfrage · fahrzeug: 1/46-1 · befund: Besatzung 1/5, Normtyp HLF 20 sieht 1/8 vor (bewusst? dann Ausnahmenregister) · dokument: Fuhrparkdokument_Feuerwehr ← ***HLF 20 (1/46-1) mit Staffelkabine, Besatzung 1/5 – GEKLÄRT, GEWOLLT** (**03.12.2026**)*
> - Firbrook · Fuhrparkdokument: stufe: Hinweis · fahrzeug: „Christoph Silverpeak“ · befund: in der Übersicht, aber ohne eigenen Abschnitt · dokument: Fuhrparkdokument_Rettungsdienst ← ***RTH „Christoph Silverpeak“ ohne Kennung n/nn-n** (07.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: · Die erste Wehranlage: Vindoros macht aus dem alten Fluchtplatz mit Wall auf der Kuppe einen Sitz mit Palisade und Torbau, von dem aus er d… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: · Die Halle aus Stein: Nach dem Erbstreit an der Andekamsbrücke behält Toutorix den Zoll und baut die erste Halle aus Stein auf der Kuppe.… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 540 · Der Kornspeicher: Fürstin Litumara lässt neben der Halle den Kornspeicher mit den drei Schlüsseln bauen; im Winter davor brennt auf … · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 857 und 1049: Nach dem Tod des Dumnorix in der Schlucht zieht Litaviccos in die Halle; 1049 fällt sie an die Normannen.… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - um 1060: Tancrède le Roux verlässt die alte Halle und zieht in den Turm im Tal; die Kuppe bleibt fast hundert Jahre leer.… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - um 1150 · Die Steinburg: Fürst Onfroi, ein Urenkel des Tancrède, baut Bergfried, Ringmauer, Torbau, Palas und Kapelle.… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Erhalten sind der romanische Sockel des Bergfrieds bis 14 m, die innere Ringmauer und der Palas als Kern von Wohnturm 1; die Kapelle dieser … · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - um 1290–1320 · Das Haus des Eporedorix: Fürst Nertomaros lässt den Bergfried in warmgelbem Sandstein aufstocken und nach dem Landfrieden d… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Die großen Rittergeschlechter müssen nun einen Teil des Jahres auf der Burg wohnen, unter den Augen des Fürsten.… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1312–1316 · Der Säumerkrieg: Kastellan Turlough hält die Burg im Winter 1315 gegen Angus und die Säumer, ohne dass Blut auf den Mauern fli… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1420–1470 · Rhiannon: Baumeister Glyn, Sohn eines Steinmetzen aus dem Kessel, legt für sie den Zwinger mit Rondellen und Schalentürmen geg… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Die Wohntürme werden mit Fachwerk und Erkern aufgestockt, die Gänge gebaut, im Zwinger Kapelle, Festsaal und Burgvogtei, in der Vorburg Sche… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1632 · Der Freikauf: Kastellanin Olwen öffnet für Fürstin Elen die Schatzkammer, zählt das Silber für den Freikauf der Stadt und schreibt … · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1927 · Stiftung und Museum: Kastellan Gordon MacQuarrie bringt die Familie dazu, die Stiftung der Burgherren zu gründen, und richtet das M… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - Heute: Burgherr ist Alwyn von Eporedor (1962), Vorsitzender der Stiftung, der in der längsten Nacht das Sonnenfeuer entzündet; an Silveste… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Ihre Tochter Bethan (1992) soll die Burg einmal übernehmen und lebt wieder in der Burgvogtei; ihr Sohn Ieuan (1996) lebt in der Stadt.… · baende: Bauwerksbuch_Burg, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Mai 1248 · Grundstein: Am Tag der Übertragung des heiligen Nikolaus legen Bischof Camulogenos und Iantumara den Grundstein; Baumeister Vepot… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Cattavo, der erste Steinmetz der Hütte, ein Mann aus der Unterstadt, haut ihre Würfelkapitelle und setzt sein Zeichen in jede Säule.… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - um 1290 · Die ersten Fenster: Uxela, Tochter eines Glasers, malt die ersten Chorfenster und führt danach vierzig Jahre lang die Glaswerkst… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1336 · Der Chor: Bischof Cormac weiht Chor, Umgang und Kapellenkranz; über dem Grab der Iantumara in der Krypta brennen hundert Kerzen.… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Für die Maria am Mittelpfosten soll eine junge Mutter aus der Unterstadt Modell gestanden haben; im Tal heißt die Figur „die Maria aus der U… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1420–1462 · Langhaus und Querhaus: Dombaumeister Maredudd vollendet sie mit dem Geld der Fürstin Rhiannon; 1470 kommt ihr Grabmal ins Lang… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1517 · Der Brand: In der Christnacht brennt der Dachstuhl über dem Langhaus; Glöckner Huw läutet Sturm, bis alle draußen sind.… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1520 · Das neue Geläut: Glockengießer Madoc gießt im Hof hinter dem Chor aus dem geschmolzenen Erz das neue Geläut, darunter die Nikolausg… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1618–1626 · Die Kuppel: Baumeister Lorcan ersetzt die gerissene Vierung durch Kuppel, Tambour und Strebetürme und gibt der Westwand ihre g… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1715–1748 · Barock: Bischof Aled lässt Mittelschiff, Querhaus, Vierung und Chor barock ausstatten; Meister der Stuckateure und Vergolder i… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1887 · Der Mädchenchor: Eirlys MacGillivray, Lehrerin an der Klosterschule, gründet den Mädchenchor des Doms, den ersten im Tal.… · baende: Bauwerksbuch_Kathedrale, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: An der Stirnwand zwischen den Türen steht das Standbild der Isla, 1923 zur Gründung gegossen: Bronze, lebensgroß, auf einem Sockel aus honig… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Sie ist als junge Lehrerin dargestellt, in schlichtem Kleid mit Schultertuch, in der Linken ein aufgeschlagenes Buch, an der Rechten ein Mäd… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Bruder Ithel, der Bibliothekar, ist in dieser Nacht bei den Büchern geblieben; er rettet sie aus den Trümmern, unter ihnen die Chronik des M… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Aus dieser Zeit stammen Torbau, Kapitelsaal und die Kerne von Ostflügel und Abtshaus; der Torbau ist der älteste Bau.… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - um 1230 · Das Refektorium: Abt Serlo baut es im neuen, hohen Stil, frühgotisch, als ersten Bau dieser Art im Tal.… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Den neuen Stil bringt Bruder Fergan aus der Unterstadt mit, der erste keltische Bruder, der im Kloster etwas zu sagen hat.… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Baumeister ist Meister Barthélemy, der mit den Mönchen aus dem Westen kommt und bis zu seinem Tod bleibt; er liegt im Kreuzgang begraben.… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1597: Abt Ignace rettet die Hebamme Morven vor dem Hexengericht; gedrängt hat ihn Bruder Colmán der Jüngere, der Krankenbruder im Spital.… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: - 1817 · Die Klosterstube: Abt Declan gibt jeden Mittag Suppe und Brot aus, für jeden, der kommt.… · baende: Bauwerksbuch_Kloster, Gebaeudefuehrer ← *Derselbe Satz in mehreren Bänden: Zeitleisten und Absätze der Bauwerksbücher Burg, Kathedrale und Kloster, wörtlich im Gebäudeführer (08.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Gliederung: Steckbrief · 1 Grundstück · 2 Architektur · 3 Grundriss und Flächenübersicht · 4 Räume im Detail · 5 Terrasse und Garten · Eigen… · baende: Hausbuch_Blandovikastrasse_3, Hausbuch_Blandovikastrasse_4, Hausbuch_Moenchsufer_54 ← *Satzanfang „Gliederung: Steckbrief · 1 Grundstück · 2 Architektur …“: gleiche Gliederungszeile in den Haus- und Wohnungsbüchern (17.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Die Wechselwirkung führen das Privates_Netz_Firbrook|Privates Netz Firbrook, das Privates_Netz_Firbrook_Umfeld|Privates Netz Firbrook · Umfe… · baende: Kurzprofile_Freundeskreis_Simon_Esme, Kurzprofile_Freundeskreis_Tristan_Rhiannon_Cilian ← *Satzanfang „Die Wechselwirkung führen …“: gleicher Verweissatz auf die Netze bei jeder Person in allen Kurzprofilbänden (18.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Aufbau. Kapitel 2 führt die Verbindungen innerhalb der Teilgebiete, Kapitel 3 die Verbindungen quer durch das Dorf, Kapitel 4 die nach außen… · baende: Oertliches_Netz_Candlewick, Oertliches_Netz_Glenhaven, Oertliches_Netz_Neelville ← *Satzanfang „Aufbau. Kapitel 2 führt die Verbindungen innerhalb der Teilgebiete …“: gleicher Aufbausatz in allen Örtlichen Netzen (13.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Schule, Wiekmarkt, Ärzte außerhalb der Rollenden Praxis, Apotheke, Krankenhaus und die Ämter, soweit sie nicht in der Sprechstunde erledigt … · baende: Ortsband_Glenhaven, Ortsband_Neelville ← *Satzanfänge „Schule, Wiekmarkt, Ärzte außerhalb der Rollenden Praxis, Apotheke, Krankenhaus und die Ämter, soweit sie …“ und „Sie rückt grundsätzlich allein aus; braucht sie mehr Kräfte, mehr Material oder ein Sonderfahrzeug, …“: gleiche Sätze in Ortsband Glenhaven und Neelville (07.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Sie rückt grundsätzlich allein aus; braucht sie mehr Kräfte, mehr Material oder ein Sonderfahrzeug, alarmiert die Leitstelle die Stadt mit (… · baende: Ortsband_Glenhaven, Ortsband_Neelville ← *Satzanfänge „Schule, Wiekmarkt, Ärzte außerhalb der Rollenden Praxis, Apotheke, Krankenhaus und die Ämter, soweit sie …“ und „Sie rückt grundsätzlich allein aus; braucht sie mehr Kräfte, mehr Material oder ein Sonderfahrzeug, …“: gleiche Sätze in Ortsband Glenhaven und Neelville (07.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: An Spieltagen kehrt sich das um: Am Abend kommen Tausende, und die Arena braucht jede helfende Hand aus der Unterstadt.… · baende: Themenband_Wirtschaft_und_Handel, Viertelband_Unterstadt ← *Satzanfang „An Spieltagen kehrt sich das um“: gleicher Satz zur Arena im Themenband und im Viertelband (17.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: --- Die Geschichte der ganzen Stadt steht im Geschichtsbuch und im Stadtbuch; hier steht, was sie an dieser Stelle gebaut hat.… · baende: Viertelband_Fischerwiek, Viertelband_Gartenfeld, Viertelband_Kirchacker, Viertelband_Klosterbrunn, Viertelband_Neustadt, Viertelband_Unterstadt ← *Satzanfang „Die Geschichte der ganzen Stadt steht im Geschichtsbuch und im Stadtbuch; hier steht, was sie an die …“: gleicher Einleitungssatz in allen Viertelbänden (07.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Was fehlt, und wohin man dafür geht. - Einkaufen: der Wocheneinkauf im Wiekmarkt in der Fischerwiek, dem einzigen Supermarkt der Stadt, mit … · baende: Viertelband_Kirchacker, Viertelband_Unterstadt ← *Satzanfang „Was fehlt, und wohin man dafür geht.“: gleiche Zeile in Viertelband Unterstadt und Kirchacker (07.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Am liebsten steht sie in der Käserei, aber wie alle auf dem Hof packt sie an, wo es gerade fehlt.… · baende: Vollprofil_Cilian_MacPherson, Vollprofil_Rhiannon_MacPherson ← *Derselbe Satz in mehreren Bänden: gleiche Sätze zu Familie und Hof (Großeltern, Mutter in der Käserei, gemeinsames Mittagessen, Markt) in den Vollprofilen der Geschwister Rhiannon und Cilian MacPherson (16.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Großvater: Peadar MacPherson (86). Alisons Vater; hat den Hof an Alison und Dónal übergeben und lebt mit seiner Frau in Wohnhaus 2.… · baende: Vollprofil_Cilian_MacPherson, Vollprofil_Rhiannon_MacPherson ← *Derselbe Satz in mehreren Bänden: gleiche Sätze zu Familie und Hof (Großeltern, Mutter in der Käserei, gemeinsames Mittagessen, Markt) in den Vollprofilen der Geschwister Rhiannon und Cilian MacPherson (16.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Großmutter: Nuala MacPherson (84). Alisons Mutter; spinnt die Wolle der Schafe, strickt daraus, was die Familie im Winter trägt, und ist in … · baende: Vollprofil_Cilian_MacPherson, Vollprofil_Rhiannon_MacPherson ← *Derselbe Satz in mehreren Bänden: gleiche Sätze zu Familie und Hof (Großeltern, Mutter in der Käserei, gemeinsames Mittagessen, Markt) in den Vollprofilen der Geschwister Rhiannon und Cilian MacPherson (16.12.2026)*
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Die Familie heute. Gegessen wird mittags zusammen in der großen Küche des Wohnhauses, alle sechs an einem Tisch.… · baende: Vollprofil_Cilian_MacPherson, Vollprofil_Rhiannon_MacPherson ← *Derselbe Satz in mehreren Bänden: gleiche Sätze zu Familie und Hof (Großeltern, Mutter in der Käserei, gemeinsames Mittagessen, Markt) in den Vollprofilen der Geschwister Rhiannon und Cilian MacPherson (16.12.2026)*

## Umfang von Formprüfung und Quellenabgleich

So viele Stellen wurden angesehen. Steht dort 0, wurde nichts geprüft; das heißt nicht, dass alles stimmt.

| Welt | Prüfung | Stellen |
|---|---|---|
| Firbrook | Tabellenzeile mit falscher Spaltenzahl | 15899 |
| Firbrook | Codeblock nicht geschlossen | 52 |
| Firbrook | Abschnittsnummer doppelt | 1048 |
| Firbrook | Kennung fehlt im Gebäudeführer | 2158 |
| Firbrook | Fundstelle im Bauwerksbuch fehlt | 61 |
| Firbrook | Stichwortnotiz ohne Quelle | 2110 |
| Firbrook | Quelle der Stichwortnotiz gibt es nicht | 3896 |
| Firbrook | Zahl der Stichwortnotiz steht in keiner Quelle | 706 |
| Firbrook | Wohnort und Hausbuch passen nicht zusammen | 8 |
| Firbrook | Fuhrpark: Angabe weicht von der Herstellerangabe ab | 58 |
| Firbrook | Fuhrpark: Angabe noch ohne recherchierte Herstellerangabe | 647 |

## Seit der letzten Nacht geändert

- 10 Welten/Firbrook/Arbeitsdokumente/Gestaltungskatalog.md (+8 / −8)
- 10 Welten/Firbrook/Arbeitsdokumente/Stadtband.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Ausnahmenregister.md (+2 / −1)
- 10 Welten/Firbrook/Bände/Bauwerksbuch_Rennstrecke.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Buch_der_Menschen_Firbrook.md (+6 / −6)
- 10 Welten/Firbrook/Bände/Fuhrparkdokument_Privatfahrzeuge.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Gebaeudefuehrer.md (+3 / −3)
- 10 Welten/Firbrook/Bände/Gesellschaftsstruktur.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Hausbuch_Blandovikastrasse_3.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Hausbuch_Groppenstrasse_14.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Hausbuch_MacPherson_Hof.md (+10 / −9)
- 10 Welten/Firbrook/Bände/Namensregister_neutral.md (+8 / −8)
- 10 Welten/Firbrook/Bände/Organisationsband_Feuerwehr.md (+3 / −3)
- 10 Welten/Firbrook/Bände/Organisationsband_Polizei.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Organisationsband_Rennstrecke.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Organisationsband_Stadtwerke.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Ortsband_Neelville.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Starterfelder.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Kultur_und_Medien.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Nahverkehr.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Sehenswuerdigkeiten_und_Tourismus.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Viertelband_Fischerwiek.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Viertelband_Gartenfeld.md (+6 / −6)
- 10 Welten/Firbrook/Bände/Viertelband_Kirchacker.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Viertelband_Klosterbrunn.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Viertelband_Unterstadt.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Vollprofil_Esme_Bartel.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Vollprofil_Rhiannon_MacPherson.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Vollprofil_Simon_Bartel.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Vollprofil_Tristan_Gallant.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Zahlenregister.md (+2 / −2)
- 10 Welten/Firbrook/Erzählgrundlagen/Chronik_Firbrook.md (+20 / −43)
- 10 Welten/Firbrook/Erzählgrundlagen/Einsatzchronik_Firbrook.md (+1 / −2)
- 10 Welten/Firbrook/Erzählgrundlagen/Nachrichtenprotokoll_Firbrook.md (+20 / −13)
- 10 Welten/Firbrook/Erzählgrundlagen/Privates_Netz_Firbrook.md (+2 / −2)
- 10 Welten/Firbrook/Erzählgrundlagen/Running_Gags_Firbrook.md (+2 / −4)
- 10 Welten/Firbrook/Erzählgrundlagen/Sportchronik_Firbrook.md (+1 / −1)
- 10 Welten/Firbrook/Erzählgrundlagen/Tagesblatt_Firbrook.md (+8 / −7)
- 10 Welten/Firbrook/Erzählgrundlagen/Wetterchronik_Firbrook.md (+3 / −6)
- 10 Welten/Firbrook/Erzählgrundlagen/Wochenraster_Firbrook.md (+3 / −3)
- 10 Welten/Firbrook/Geschichten/Advent im Tal/Einführung.md (+4 / −4)
- 10 Welten/Firbrook/Geschichten/Advent im Tal/Kapitel 001.md (+310 / −1066)
- 10 Welten/Firbrook/Grafiken/Lesefassung_Persoenliche_Kalender.md (+0 / −16)
- 10 Welten/Firbrook/Kanonchronik Firbrook.md (+21 / −0)
