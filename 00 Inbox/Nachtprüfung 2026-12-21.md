---
typ: bericht
dokumentart: arbeit
tags: [bericht, nachtpruefung]
---
# Nachtprüfung 2026-12-21

*Ganzer Kanon aller Welten, automatisch in der Nacht geprüft. 5 Befunde offen, **5 neu**, 0 seit der letzten Nacht erledigt; 72 weitere sind durch das Ausnahmenregister gedeckt. Geändert wird nichts – Korrekturen nur nach deinem OK.*

> [!warning] Nicht alle Prüfungen liefen

> - Firbrook fuhrpark Fuhrparkdokument_MacPherson_Hof.md: teilweise ausgewertet – keine Übersicht mit Spalte Funkrufname: Abgleich Übersicht ↔ Abschnitt nicht möglich
> - Firbrook fuhrpark Fuhrparkdokument_Privatfahrzeuge.md: nicht ausgewertet – keine Übersicht mit Spalte Funkrufname und keine Abschnitte „### Funkrufname · Typ · Baujahr · Stellplatz“ erkannt; das Dokument folgt nicht dem Schema der Einsatzfahrzeuge
> - Firbrook fuhrpark Fuhrparkdokument_Stadtwerke.md: teilweise ausgewertet – keine Übersicht mit Spalte Funkrufname: Abgleich Übersicht ↔ Abschnitt nicht möglich

## Inhaltlich (Claude)

- **Widerspruch** · [[Stadtbuch#Am Rand]] (Z. 466) ↔ [[Gesellschaftsstruktur]] (Z. 126, 294), [[Viertelband_Gartenfeld]] (Z. 489): Stadtbuch neu „Was knapp ist. Wohnungen in Gartenfeld; wer eine sucht, steht auf einer Liste.“ – Gesellschaftsstruktur: Gartenfeld ist „der einzige [Stadtteil], in dem man eine Mietwohnung findet“, „Wer neu kommt, findet in Gartenfeld fast immer eine Wohnung“ – es gilt der Fachband Gesellschaftsstruktur.
- **Fehler** · [[Buch_der_Menschen_Firbrook#Gartenfeld]] (Z. 494), [[Oertliches_Netz_Gartenfeld#Kanal 9]] (Z. 168) ↔ [[Themenband_Kultur_und_Medien#12 · Das Lokalfernsehen]] (Z. 325), [[Viertelband_Gartenfeld]] (Z. 435): Kanal 9 ist nach „Am Güterbahnhof 6“ umgezogen, zwei Stellen nennen noch „Kanal 9 an der Lagerhausstraße“ bzw. „ihr Sender an der Lagerhausstraße“ – es gilt der Fachband Kultur und Medien.
- **Widerspruch** · [[Themenband_Kultur_und_Medien#9 · Die Tageszeitung]] (Z. 195) ↔ ebd. (Z. 198), [[Themenband_Infrastruktur]] (Z. 168, 171), [[Ortsband_Glenhaven]] (Z. 19): neu „auf der Anfahrt beliefert der Wagen zuerst Glenhaven“; der Herald kommt aber „nachts mit dem Lkw über die Bundesstraße“ von Süden, Glenhaven liegt im Osten an der Landstraße – auf der Anfahrt kommt der Wagen zuerst an Neelville und der Stadt vorbei. Es gelten Infrastruktur und Z. 198; Z. 195 klären (z. B. als Umweg).
- **Widerspruch** · [[Tagesblatt_Firbrook#Termine]] (Z. 60) ↔ [[Persoenliche_Terminkalender#2 · Esme Bartel]] (Z. 91), [[Spielplaene#2.1 · Rahmen]] (Z. 220): Tagesblatt setzt für Sa 26.12.2026 „Esme Bartel: Spiel der zweiten Mannschaft … (Samstag, 18 Uhr)“; Kalender und Spielpläne: „spielfrei von Weihnachten bis Anfang Februar“ – es gelten Spielpläne und Kalender (Regel in termine.py fehlt).
- **Fehler** · [[Tagesblatt_Firbrook#Termine]] (Z. 54) ↔ [[Terminkalender]] (Z. 579): für Do 24.12.2026 „Simon Bartel: Glühweinstand (… unter der Woche ab 17 Uhr)“, der Weihnachtsmarkt ist am 24.12. aber nur „10–14 Uhr — letzter Tag“ – es gilt der Terminkalender.
- **Rückfrage** · [[Tagesblatt_Firbrook#Termine]] (Z. 54, 57, 60): Wochentermine laufen auch an Heiligabend und den Weihnachtstagen weiter (Esmes Laden am 25.12. 8–18 Uhr, Boutique Maëlle, Tristans Homeoffice, Wochenmarkt am 26.12., Esmes Training und Cilians Bandprobe am 24.12. abends); weder Persönliche Terminkalender noch Vollprofile regeln die Feiertage – sollen diese Termine an den Feiertagen ausfallen?
- **Widerspruch** · [[Wetterchronik_Firbrook]] (Z. 130, 134, 139; Tiefstwert der Chronik −12 °C, Z. 94, 126) und [[Tagesblatt_Firbrook#Wetter]] (Z. 18, „Di 22.12.2026 | klar | −8 °C“, windstill, rund 1 m Schnee) ↔ [[Natur-und-Klimaband#Klima]] (Z. 36): „in klaren Nächten fällt die Temperatur auf −15 bis −25 °C“ – klare, windstille Nächte bleiben in der Chronik viel zu mild; es gilt der Natur- und Klimaband (wetter.py).
- **Fehler** · [[Wetterchronik_Firbrook]] (Z. 36, 59, 70, 98): Tage mit „Regen“ bzw. „Schneeregen“ und zugleich „0 mm“ Niederschlag (z. B. „Mo 07.09.2026 | Regen | … | 0 mm“) – Widerspruch in derselben Zeile.
- **Rückfrage** · [[Wetterchronik_Firbrook]] (Z. 30–90) ↔ [[Natur-und-Klimaband#Jahreszeiten]] (Z. 68): alle 61 Tage September/Oktober „mäßig aus West“, im September 19 Regentage; der Klimaband nennt den Herbst „oft die schönste Zeit des Jahres: klar, ruhig, mit Nebel am Morgen“ – soll wetter.py nachgerechnet werden? Es gilt der Klimaband.
- **Fehler** · [[Gebaeudefuehrer#Abschluss Teil 1]] (Z. 4460): „Stufe B: 14 … zusammen 68 Einträge“, Teil 1 hat aber 69 ST-Überschriften (15 × Stufe B, u. a. ST-68) – die Summe war schon vor ST-69 um eins zu niedrig; richtig wäre B 15, zusammen 69.
- **Rückfrage** · [[Buch_der_kleinen_Vereine#Lager 9]] (Z. 364) ↔ [[Themenband_Kultur_und_Medien#5 · Musik]] (Z. 106), [[Zahlenregister]]: „rund 100 Konzerte im Jahr, freitags Konzerte, samstags Clubnacht“ – nur freitags ergibt höchstens rund 52 Abende; KuM und Zahlenregister (350 Konzerte) rechnen mit rund 100 im Lager 9. Auch samstags Konzerte, oder mehrere Bands je Abend gezählt?
- **Rückfrage** · [[Buch_der_Menschen_Firbrook#Am Hauptplatz]] (Z. 47), [[Viertelband_Neustadt]] (Z. 312, 401), [[Themenband_Wirtschaft_und_Handel]] (Z. 75) ↔ [[Gebaeudefuehrer#ST-02 · Die Häuser am Hauptplatz · E]] (Z. 74, 87, 107): neue Dachbar Zum Kuppelblick mit „Terrasse auf Hauptplatz 6“; der Gebäudeführer beschreibt alle Häuser am Platz „giebelständig“, „Dachneigung 55–60°“, ohne Dachterrasse unter „Ausnahmen vom Muster“ – Gebäudeführer ergänzen oder Ausnahme?
- **Rückfrage** · [[Stadtbuch#Am Rand]] (Z. 464) ↔ [[Themenband_Weihnachten_und_Advent]] (Z. 579–580): Stadtbuch neu „Saisonkräfte, die im Advent zu sechst in einer Ferienwohnung wohnen“; Fachband: „Ferienwohnungen gibt es wenige“, die rund 700 Saisonkräfte wohnen „in Zimmern bei Familien, in den Pensionen der Herluinstraße und im Gästehaus des Klosters“ – es gilt der Fachband, außer das Stadtbuch meint bewusst eine Ausnahme.
- **Rückfrage** · [[Terminkalender]] (Z. 573) ↔ [[Buch_der_kleinen_Vereine#Lager 9]] (Z. 365): Laute Nacht „Samstag vor Heiligabend“ bzw. „am letzten Samstag im Advent“ – fällt Heiligabend auf einen Samstag (2033, 2039), sind das verschiedene Tage; es gilt das Vereinsbuch.
- **Rückfrage** · [[Themenband_Kultur_und_Medien#5 · Musik]] (Z. 109) ↔ [[Themenband_Weihnachten_und_Advent]] (Z. 445, 447): das Lied der Stadt „gesungen zum Schluss der Christmetten“ (allgemein), der Weihnachtsband nennt nur Kathedrale und St. Dónal, obwohl auch im Kloster Christmette ist – auch im Kloster?
- **Widerspruch** · [[Persoenliche_Terminkalender#6 · Rhiannon MacPherson]] (Z. 182) ↔ [[Vollprofil_Rhiannon_MacPherson#XIV · Typischer Alltag]] (Z. 212): Stand des Hofs auf dem Weihnachtsmarkt nur „an den Adventswochenenden, samstags 11 bis 22 Uhr und sonntags 11 bis 20 Uhr“ ↔ „jeden Tag ab 11 Uhr offen“ – es gilt das Vollprofil (Kapitel 001, Z. 338, folgt ihm).
- **Fehler** · [[Regeln_Storytelling_Firbrook#9 · Kapitelüberschrift]] (Z. 103) ↔ [[Themenband_Weihnachten_und_Advent]] (Z. 392), ebd. (Z. 115): Musterbeispiel für Di 15.12.2026 „18 Uhr Adventsfenster: Neustadt, Rathaus“, Fenster 15 ist aber „Gartenfeld, Kanalviertel | Bríd Daly“; dazu „Freya: abends Übungsabend der Wehr“, obwohl nach Z. 115 nur Figuren mit Persönlichem Terminkalender eine Zeile bekommen (Freya hat keinen) – es gelten Themenband und Z. 115.
- **Widerspruch** · [[Regeln_Storytelling_Firbrook#11 · Fortsetzung]] (Z. 126) ↔ [[Regeln_Storytelling_Firbrook#17 · Selbstcheck]] (Z. 258–259): „Je Antwort genau ein Abschnitt (ein Strang)“ ↔ „Nach jedem Kapitel, bevor es gezeigt wird: kapitel_pruefen.py …“ – ein Kapitel aus mehreren Strängen wird so nie als Ganzes vor dem Zeigen geprüft. Was gilt?
- **Widerspruch** · [[Regeln_Storytelling_Firbrook#11 · Fortsetzung]] (Z. 134–135) ↔ [[Regeln_Storytelling_Firbrook#18 · Prüfliste]] (Z. 282): Kapitel 11 verlangt bei Vorgabe ohne Zeitbezug „Rückfrage statt raten“, die Prüfliste fragt „Anschluss oder Sprung nach der Vorgabe, ohne Nachfrage?“ – es gilt Kapitel 11, Prüfliste anpassen.
- **Fehler** · [[Oertliches_Netz_Kirchacker]], [[Oertliches_Netz_Unterstadt]], [[Oertliches_Netz_Klosterbrunn]], [[Oertliches_Netz_Neustadt]] (je Z. 5): Kopfzeile „Viertel: Viertelband Kirchacker (Ost)“ usw. trägt noch den alten Bandtitel mit Klammerzusatz; im Örtlichen Netz Fischerwiek schon auf „Viertelband Fischerwiek“ berichtigt – es gelten die neuen Titel.
- **Rückfrage** · [[Kapitel 001]] (Z. 34, 59, 86, 131, 168, 209, 246, 271, 304; Entwurf) ↔ [[Themenband_Weihnachten_und_Advent]] (Z. 366), [[Projektblatt_Storytelling_Firbrook]] (Z. 143): jede Ereigniszeile nennt als nächsten öffentlichen Termin „18 Uhr Adventsfenster: Kirchacker, Bjarnasonweg“; am 21.12. ist aber vorher der Laternenzug zum Sonnenfeuer „bei Einbruch der Dunkelheit“ (Dämmerungsende 17:04), den die Einführung (Z. 19) selbst ankündigt – fehlt der Laternenzug in den Ereigniszeilen (szene.py)?
- **Rückfrage** · [[Kapitel 001]] (Z. 65; Entwurf) ↔ [[Fuhrparkdokument_Feuerwehr#Stadtwehr, Hauptwache]] (Z. 24–26): „Der Platz des HLF daneben ist leer“ am TLF – HLF 20 steht in Halle 2, TLF 20/40 in Halle 4, dazwischen die DLK; die Plätze liegen nicht nebeneinander. Es gilt das Fuhrparkdokument.
- **Rückfrage** · [[Kapitel 001]] (Z. 308–330; Entwurf) ↔ [[Hausbuch_MacPherson_Hof]] (Z. 282, 290, 318, 330, 332): Heu für die Rinder vom Heuboden, Rinder an der Raufe auf der Winterweide, Tränke zugefroren; laut Hausbuch Rundballen aus dem Heulager zum Laufstall, Heuboden nur Kleinballen für Schafe und Ziegen, Rinder im Winter am Futtertisch, „Zwei Tränken, die im Winter beheizt sind“ – es gilt das Hausbuch.
- **Rückfrage** · [[Starterfelder#Kapitel 2]] (Z. 62) ↔ ebd. (Z. 45–58): Zeile „Neulinge 2027: Augustin Chadwick (3) … Yuna Böhm (33)“ nennt in Klammern die Startnummern, in den Tabellen darüber steht in Klammern das Alter („Augustin Chadwick (16)“) – gleiche Schreibweise für zwei Dinge; die Prüfskripte lesen das als fünf Altersangaben (alter_widerspruch). Vorschlag „(#3)“ o. Ä. oder Ausnahme.

Gelesen (Diffs seit 7a925d7 und die geänderten Abschnitte): Ausnahmenregister; Gebäudeführer, Stadtbuch, Geschichtsbuch, Bauwerksbuch Burg, Buch der Menschen Firbrook, Buch der kleinen Vereine, Namensregister, Zahlenregister, Starterfelder, Terminregister, die fünf umbenannten Viertelbände (Neustadt, Unterstadt, Klosterbrunn, Kirchacker, Fischerwiek) und Gartenfeld, Ortsband Glenhaven, Themenbände (Kultur und Medien, Wirtschaft und Handel, Gesundheitsversorgung, Nahverkehr, Weihnachten und Advent, Vereine und Sport, Behörden, Bildung, Infrastruktur u. a.), Organisationsbände Stadtwerke, Rennstrecke, Bergwacht, Fachleitfaden Feuerwehr, Vollprofile und Kurzprofile, Haus- und Wohnungsbücher, Örtliches Netz Fischerwiek, Vereinsbuch Handball; Erzählgrundlagen: Chronik, Einsatz-, Sport-, Motorsport- und Wetterchronik, Tagesblatt, Terminkalender, Persönliche Terminkalender, Privates Netz (beide), Regeln Storytelling, Dialogregeln, beide Projektblätter; Lesefassungen der Kalender; Geschichte „Advent im Tal“ (Einführung, Kapitel 001, Entwurf). Ohne Befund nachgerechnet: Wochentage, Ligatabellen und Spielverläufe, Zählzeilen der Viertel im Buch der Menschen, neue Adressen (Lager 9, Am Güterbahnhof 4/6, Lagerhausstraße 5). Nicht gemeldet: „Nord“, „Ost“, „West“, „Nordwest“ als Verwaltungsnamen und „Altstadt“ als Alltagsname (jeweils Viertelband Z. 19).

## Neu seit der letzten Nacht

### Widerspruch (5)

- **Firbrook** · Person mit verschiedenen Altersangaben: person: Jaro Proulx · angaben: 16: Buch_der_Menschen_Doerfer, Ortsband_Neelville, Starterfelder, Vereinsbuch_Motorsport, Mathieu, Jaro Proulx.md (Eigenschaft alter) · 8: Starterfelder
- **Firbrook** · Person mit verschiedenen Altersangaben: person: Augustin Chadwick · angaben: 16: Starterfelder, Vereinsbuch_Motorsport, Augustin Chadwick.md (Eigenschaft alter) · 3: Starterfelder
- **Firbrook** · Person mit verschiedenen Altersangaben: person: Yuna Böhm · angaben: 16: Starterfelder, Yuna Böhm.md (Eigenschaft alter) · 33: Starterfelder
- **Firbrook** · Person mit verschiedenen Altersangaben: person: Nara Jacobi · angaben: 15: Starterfelder, Nara Jacobi.md (Eigenschaft alter) · 44: Starterfelder
- **Firbrook** · Person mit verschiedenen Altersangaben: person: Enzo Hall · angaben: 16: Starterfelder, Enzo Hall.md (Eigenschaft alter) · 45: Starterfelder

## Gesamtstand

| Welt | Prüfung | Art | Anzahl |
|---|---|---|---|
| Firbrook | Person mit verschiedenen Altersangaben | Widerspruch | 5 |

## Alle Befunde

> [!note]- Firbrook · Person mit verschiedenen Altersangaben (5)
> - person: Jaro Proulx · angaben: 16: Buch_der_Menschen_Doerfer, Ortsband_Neelville, Starterfelder, Vereinsbuch_Motorsport, Mathieu, Jaro Proulx.md (Eigenschaft alter) · 8: Starterfelder
> - person: Augustin Chadwick · angaben: 16: Starterfelder, Vereinsbuch_Motorsport, Augustin Chadwick.md (Eigenschaft alter) · 3: Starterfelder
> - person: Yuna Böhm · angaben: 16: Starterfelder, Yuna Böhm.md (Eigenschaft alter) · 33: Starterfelder
> - person: Nara Jacobi · angaben: 15: Starterfelder, Nara Jacobi.md (Eigenschaft alter) · 44: Starterfelder
> - person: Enzo Hall · angaben: 16: Starterfelder, Enzo Hall.md (Eigenschaft alter) · 45: Starterfelder

## Durch das Ausnahmenregister gedeckt (72)

Diese Befunde der Prüfskripte stehen als bewusste Ausnahme im Ausnahmenregister und zählen nicht als offen.

> [!note]- Gedeckte Befunde (72)
> - Firbrook · Nummer bei mehreren Notizen: nummer: ST-37 · notizen: Polizeiinspektion, Polizeiinspektion (Unterstadt) ← *Organisationen tragen die Gebäudenummer ihres Hauses; mehrere Organisationen in einem Haus führen dieselbe Nummer: **ST-37** Polizeiinspektion, **ST-27** Agatha-MacCorquodale-Schulen, **ST-30** Abtei St. Johannes und Isla-Hochschule (07.12.2026)*
> - Firbrook · Nummer bei mehreren Notizen: nummer: ST-27 · notizen: Agatha-MacCorquodale-Schulen, Schulzentrum der Agatha-MacCorquodale-Schulen (Fischerwiek) ← *Organisationen tragen die Gebäudenummer ihres Hauses; mehrere Organisationen in einem Haus führen dieselbe Nummer: **ST-37** Polizeiinspektion, **ST-27** Agatha-MacCorquodale-Schulen, **ST-30** Abtei St. Johannes und Isla-Hochschule (07.12.2026)*
> - Firbrook · Nummer bei mehreren Notizen: nummer: ST-30 · notizen: Isla-Hochschule, Abtei St. Johannes, Kloster (Klosterbrunn) ← *Organisationen tragen die Gebäudenummer ihres Hauses; mehrere Organisationen in einem Haus führen dieselbe Nummer: **ST-37** Polizeiinspektion, **ST-27** Agatha-MacCorquodale-Schulen, **ST-30** Abtei St. Johannes und Isla-Hochschule (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Firbrook, Fir Brook ← *Firbrook, Fir Brook: Stadt **Firbrook** und Bach **Fir Brook**, beide gälisch *Allt a' Ghiuthais* (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Das Hochwasser (1372), Das Hochwasser (1927) ← *Das Hochwasser (1372), Das Hochwasser (1927), Der Lawinenwinter (1951), Der Lawinenwinter (1999): gleichartige Ereignisse mit gleichem Namen, getrennt durch das Jahr (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Der Lawinenwinter (1951), Der Lawinenwinter (1999) ← *Das Hochwasser (1372), Das Hochwasser (1927), Der Lawinenwinter (1951), Der Lawinenwinter (1999): gleichartige Ereignisse mit gleichem Namen, getrennt durch das Jahr (07.12.2026)*
> - Firbrook · Notizen, die sich nur in der Schreibweise unterscheiden: Hausbuch_Blandovikastrasse_4, Hausbuch_Blandovikastrasse_3 ← *Notizen Hausbuch_Blandovikastrasse_3 und Hausbuch_Blandovikastrasse_4: zwei Häuser derselben Straße, nur die Hausnummer verschieden (17.12.2026)*
> - Firbrook · seltener typ-Wert: typ: welt · anzahl: 1 · notizen: Firbrook ← *Seltener typ-Wert bei Einzelstücken: welt (Firbrook), gebirge (Silverpeaks), arbeitsdokument (Gestaltungskatalog) (17.12.2026)*
> - Firbrook · seltener typ-Wert: typ: gebirge · anzahl: 1 · notizen: Silverpeaks ← *Seltener typ-Wert bei Einzelstücken: welt (Firbrook), gebirge (Silverpeaks), arbeitsdokument (Gestaltungskatalog) (17.12.2026)*
> - Firbrook · seltener typ-Wert: typ: arbeitsdokument · anzahl: 1 · notizen: Arbeitsdokumente/Gestaltungskatalog ← *Seltener typ-Wert bei Einzelstücken: welt (Firbrook), gebirge (Silverpeaks), arbeitsdokument (Gestaltungskatalog) (17.12.2026)*
> - Firbrook · Alias zugleich Name oder Alias einer anderen Notiz: alias: feuerwehr · notizen: Freiwillige Feuerwehr der Stadt, 50 Wissen/Feuerwehr/Feuerwehr ← *A-Dienst der Feuerwehr ohne Vertretung auf dem Papier (24.11.2026)*
> - Firbrook · Zähler im Namensregister weicht ab: name: Ronja · art: vor · register: 1 · gezaehlt: 2 ← *Ronja Albrecht, Studienfreundin von Maëlle Thibodeau, lebt außerhalb des Tals: Ronja (vor) und Albrecht (nach) zählen sie nicht mit und stehen je auf (1) (16.12.2026)*
> - Firbrook · Zähler im Namensregister weicht ab: name: Albrecht · art: nach · register: 1 · gezaehlt: 2 ← *Ronja Albrecht, Studienfreundin von Maëlle Thibodeau, lebt außerhalb des Tals: Ronja (vor) und Albrecht (nach) zählen sie nicht mit und stehen je auf (1) (16.12.2026)*
> - Firbrook · Name über der Obergrenze: name: Thibodeau · gezaehlt: 7 ← *Thibodeau (nach): sieben Vergaben, davon vier in der Familie von Maëlle Thibodeau (16.12.2026)*
> - Firbrook · Name über der Obergrenze: name: Bartel · gezaehlt: 6 ← *Isabel Bartel und Isabelle Bertrand, ähnliche Vornamen im selben Teilgebiet (Am Aubry-Ring: Versorgungszentrum und Pflegeheim) (13.12.2026)*
> - Firbrook · Name über der Obergrenze: name: MacPherson · gezaehlt: 6 ← *MacPherson (nach): sechs Vergaben, alle in der Familie des MacPherson-Hofs (16.12.2026)*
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
> - Firbrook · derselbe Satz in mehreren Bänden: satz: Zum Markt. Mittwochs und samstags fährt die Familie Stand und Ware vor 7 Uhr auf den Hauptplatz, wenn Lieferverkehr in die Altstadt noch dar… · baende: Vollprofil_Cilian_MacPherson, Vollprofil_Rhiannon_MacPherson ← *Derselbe Satz in mehreren Bänden: gleiche Sätze zu Familie und Hof (Großeltern, Mutter in der Käserei, gemeinsames Mittagessen, Markt) in den Vollprofilen der Geschwister Rhiannon und Cilian MacPherson (16.12.2026)*
> - Star Wars · seltener typ-Wert: typ: zeitleiste · anzahl: 1 · notizen: Zeitleiste Star Wars ← *Seltener typ-Wert bei Einzelstücken: welt (Star Wars), zeitleiste (Zeitleiste Star Wars), plotstrang (Suche nach dem Holocron), lore (Regel der Zwei) (17.12.2026)*
> - Star Wars · seltener typ-Wert: typ: welt · anzahl: 1 · notizen: Star Wars ← *Seltener typ-Wert bei Einzelstücken: welt (Star Wars), zeitleiste (Zeitleiste Star Wars), plotstrang (Suche nach dem Holocron), lore (Regel der Zwei) (17.12.2026)*
> - Star Wars · seltener typ-Wert: typ: plotstrang · anzahl: 1 · notizen: Handlung/Suche nach dem Holocron ← *Seltener typ-Wert bei Einzelstücken: welt (Star Wars), zeitleiste (Zeitleiste Star Wars), plotstrang (Suche nach dem Holocron), lore (Regel der Zwei) (17.12.2026)*
> - Star Wars · seltener typ-Wert: typ: lore · anzahl: 1 · notizen: Lore/Regel der Zwei ← *Seltener typ-Wert bei Einzelstücken: welt (Star Wars), zeitleiste (Zeitleiste Star Wars), plotstrang (Suche nach dem Holocron), lore (Regel der Zwei) (17.12.2026)*

## Umfang von Formprüfung und Quellenabgleich

So viele Stellen wurden angesehen. Steht dort 0, wurde nichts geprüft; das heißt nicht, dass alles stimmt.

| Welt | Prüfung | Stellen |
|---|---|---|
| Firbrook | Tabellenzeile mit falscher Spaltenzahl | 15248 |
| Firbrook | Codeblock nicht geschlossen | 52 |
| Firbrook | Abschnittsnummer doppelt | 989 |
| Firbrook | Kennung fehlt im Gebäudeführer | 2122 |
| Firbrook | Fundstelle im Bauwerksbuch fehlt | 61 |
| Firbrook | Stichwortnotiz ohne Quelle | 2059 |
| Firbrook | Quelle der Stichwortnotiz gibt es nicht | 3786 |
| Firbrook | Zahl der Stichwortnotiz steht in keiner Quelle | 695 |
| Firbrook | Wohnort und Hausbuch passen nicht zusammen | 7 |
| Star Wars | Tabellenzeile mit falscher Spaltenzahl | 12 |
| Star Wars | Codeblock nicht geschlossen | 0 |
| Star Wars | Abschnittsnummer doppelt | 0 |
| Star Wars | Kennung fehlt im Gebäudeführer | 0 |
| Star Wars | Fundstelle im Bauwerksbuch fehlt | 0 |
| Star Wars | Stichwortnotiz ohne Quelle | 0 |
| Star Wars | Quelle der Stichwortnotiz gibt es nicht | 0 |
| Star Wars | Zahl der Stichwortnotiz steht in keiner Quelle | 0 |
| Star Wars | Wohnort und Hausbuch passen nicht zusammen | 0 |

## Seit der letzten Nacht geändert

- 10 Welten/Firbrook/Bände/Ausnahmenregister.md (+5 / −4)
- 10 Welten/Firbrook/Bände/Bauwerksbuch_Burg.md (+4 / −4)
- 10 Welten/Firbrook/Bände/Buch_der_Menschen_Firbrook.md (+23 / −7)
- 10 Welten/Firbrook/Bände/Buch_der_kleinen_Vereine.md (+15 / −0)
- 10 Welten/Firbrook/Bände/Fachleitfaden_Feuerwehr_Firbrook.md (+1 / −0)
- 10 Welten/Firbrook/Bände/Gebaeudefuehrer.md (+99 / −4)
- 10 Welten/Firbrook/Bände/Geschichtsbuch.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Hausbuch_Groppenstrasse_14.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Hausbuch_Moenchsufer_54.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Kurzprofile_Freundeskreis_Justine_Maelle.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Kurzprofile_Freundeskreis_Simon_Esme.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Kurzprofile_Freundeskreis_Tristan_Rhiannon_Cilian.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Namensregister_neutral.md (+16 / −16)
- 10 Welten/Firbrook/Bände/Oertliches_Netz_Fischerwiek.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Organisationsband_Bergwacht.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Organisationsband_Rennstrecke.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Organisationsband_Stadtwerke.md (+3 / −3)
- 10 Welten/Firbrook/Bände/Ortsband_Glenhaven.md (+4 / −2)
- 10 Welten/Firbrook/Bände/Stadtbuch.md (+10 / −0)
- 10 Welten/Firbrook/Bände/Starterfelder.md (+2 / −0)
- 10 Welten/Firbrook/Bände/Terminregister.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Themenband_Behoerden.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Themenband_Bildung.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Gesundheitsversorgung.md (+8 / −8)
- 10 Welten/Firbrook/Bände/Themenband_Infrastruktur.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Kultur_und_Medien.md (+7 / −5)
- 10 Welten/Firbrook/Bände/Themenband_Land_Alm_und_Forstwirtschaft.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Nahverkehr.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Themenband_Sehenswuerdigkeiten_und_Tourismus.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Vereine_und_Sport.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Themenband_Weihnachten_und_Advent.md (+3 / −1)
- 10 Welten/Firbrook/Bände/Themenband_Wirtschaft_und_Handel.md (+13 / −9)
- 10 Welten/Firbrook/Bände/Vereinsbuch_Handball.md (+1 / −1)
- 10 Welten/Firbrook/Bände/Viertelband_Gartenfeld.md (+27 / −3)
- 10 Welten/Firbrook/Bände/Vollprofil_Esme_Bartel.md (+5 / −5)
- 10 Welten/Firbrook/Bände/Vollprofil_Justine_Charbonneau.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Vollprofil_Maelle_Thibodeau.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Vollprofil_Simon_Bartel.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Vollprofil_Tristan_Gallant.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Wohnungsbuch_Zunftgasse_14.md (+2 / −2)
- 10 Welten/Firbrook/Bände/Zahlenregister.md (+2 / −2)
- 10 Welten/Firbrook/Erzählgrundlagen/Chronik_Firbrook.md (+12 / −0)
- 10 Welten/Firbrook/Erzählgrundlagen/Dialogregeln_Firbrook.md (+67 / −117)
- 10 Welten/Firbrook/Erzählgrundlagen/Einsatzchronik_Firbrook.md (+4 / −0)
- 10 Welten/Firbrook/Erzählgrundlagen/Motorsportchronik_Firbrook.md (+9 / −3)
- 10 Welten/Firbrook/Erzählgrundlagen/Persoenliche_Terminkalender.md (+47 / −47)
- 10 Welten/Firbrook/Erzählgrundlagen/Privates_Netz_Firbrook.md (+8 / −8)
- 10 Welten/Firbrook/Erzählgrundlagen/Privates_Netz_Firbrook_Umfeld.md (+5 / −4)
- 10 Welten/Firbrook/Erzählgrundlagen/Projektblatt_Dialog_Firbrook.md (+33 / −33)
- 10 Welten/Firbrook/Erzählgrundlagen/Projektblatt_Storytelling_Firbrook.md (+46 / −25)
- 10 Welten/Firbrook/Erzählgrundlagen/Regeln_Storytelling_Firbrook.md (+165 / −231)
- 10 Welten/Firbrook/Erzählgrundlagen/Sportchronik_Firbrook.md (+213 / −62)
- 10 Welten/Firbrook/Erzählgrundlagen/Tagesblatt_Firbrook.md (+79 / −0)
- 10 Welten/Firbrook/Erzählgrundlagen/Terminkalender.md (+9 / −1)
- 10 Welten/Firbrook/Erzählgrundlagen/Wetterchronik_Firbrook.md (+141 / −0)
- 10 Welten/Firbrook/Firbrook.md (+4 / −4)
- 10 Welten/Firbrook/Geschichten/Advent im Tal/Einführung.md (+21 / −0)
- 10 Welten/Firbrook/Geschichten/Advent im Tal/Kapitel 001.md (+344 / −0)
- 10 Welten/Firbrook/Grafiken/Lesefassung_Persoenliche_Kalender.md (+7 / −2)
- 10 Welten/Firbrook/Grafiken/Lesefassung_Stadtkalender.md (+5 / −1)
