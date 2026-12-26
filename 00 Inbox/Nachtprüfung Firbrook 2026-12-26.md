---
typ: bericht
dokumentart: arbeit
abarbeiten: true
tags: [bericht, nachtpruefung]
---
# Nachtprüfung Firbrook 2026-12-26

*Stand 26.12.2026, abends. Die Liste fasst die Berichte Nachtprüfung 2026-12-24, Nachtprüfung 2026-12-25 und Nachtprüfung 2026-12-26 mit einem Zwischenlauf vom Abend zusammen. Für den Zwischenlauf liefen die Skripte über den ganzen Kanon, inhaltlich gelesen wurden alle Änderungen an Firbrook seit heute Morgen. Jeder ältere Befund ist gegen den aktuellen Stand nachgeprüft, die Zeilenangaben gelten für diesen Stand. Es gilt nur für **Firbrook**; die anderen Welten bekommen eine eigene Prüfung. Am Kanon wurde nichts geändert. Der Stand der Nachtprüfung (`stand.json`) bleibt unverändert, damit die nächste Nacht wie gewohnt vergleicht.*

*Erledigte Punkte abhaken. Sind alle abgehakt, verschwindet der Bericht von selbst; bleibt etwas offen, kommt es in den nächsten Bericht.*

## Auf einen Blick

| Lauf | Skriptbefunde offen | gedeckt (Ausnahmenregister) | inhaltliche Befunde |
|---|---|---|---|
| Nacht 24.12. | 29 | 66 | 4 |
| Nacht 25.12. | 35 | 66 | 23 |
| Nacht 26.12. | 2 | 66 | 22 |
| **Zwischenlauf 26.12. abends, nur Firbrook** | **0** | **62** | **11 neu** |

**Offen sind jetzt 0 Skriptbefunde und 50 inhaltliche Punkte.** Davon sind 11 neu seit heute Morgen (Abschnitt 1), 39 stammen aus den drei Nächten und bestehen weiter (Abschnitt 2). Erledigt oder hinfällig sind 10 Punkte (Abschnitt 4).

> [!warning] Nicht vollständig geprüft
> - Fuhrparkdokument_Privatfahrzeuge wird nicht ausgewertet. Das Dokument folgt nicht dem Schema der Einsatzfahrzeuge (Übersicht mit Funkrufname, Abschnitte „### Funkrufname · Typ · Baujahr · Stellplatz“).
> - Fuhrparkdokument_MacPherson_Hof und Fuhrparkdokument_Stadtwerke werden nur teilweise ausgewertet: Die Übersicht hat keine Spalte Funkrufname.

## 1 · Neu seit heute Morgen

*Grundlage: die Änderungen seit dem Commit der Nachtprüfung (7d5dce42), vor allem die Runde aus der Blockkirche, die Überarbeitung von Tristan, Rhiannon, Cilian und Senara und die Bonneville T40.*

- [ ] **Fehler** · [[Buch_der_Menschen_Firbrook#Klosterbrunn]]: In der Verteilungszeile Z. 1102 stimmt die Summe nicht. Mit Darach Feldmann wurde aus „dreizehn“ „vierzehn“, die Summe stieg aber von 61 auf 63 statt auf 62 (12 + 14 + 12 + 13 + 11 = 62).
- [ ] **Fehler / Rückfrage** · [[Buch_der_Menschen_Doerfer#Glenhaven]] ↔ [[Ortsband_Glenhaven]]: Die Verteilung Z. 150 nennt 21 + 17 + 16 = 54 Personen (30 Frauen, 24 Männer). Gezählt sind es 19 + 16 + 15 = 50, in den Personenabsätzen ebenso wie in der Tabelle im Ortsband (Z. 266–316). Holly Brennan wohnt laut Kurzprofil Z. 389 „in den Hintergassen“, steht aber in keiner der beiden Personenlisten. **Rückfrage:** Holly aufnehmen? Die Zählzeile ist in jedem Fall zu berichtigen.
- [ ] **Widerspruch** · [[Vollprofil_Tristan_Gallant#XIV · Typischer Alltag]] ↔ [[Vollprofil_Tristan_Gallant#III · Persönlichkeit]]: Der Alltag ist nicht an die neue Persönlichkeit angepasst. Laut Z. 239 und Z. 188 geht er nach der Messe „manchmal auf ein Passbier in eine der Lodges“. Dagegen sitzen laut Z. 117 „die meisten bei ihm auf der Veranda“, und Z. 280 nennt als Abneigung „ein leeres Haus am Sonntagabend“. Nach Z. 233 verbringt er die Abende allein mit Kochen und Gitarre, während Holly und Mélodie „abends oft auf Tristans Veranda“ sind (Kurzprofile Z. 422, 612). Z. 131 sagt noch „Ruhe, Zeit und Taten“, Z. 59 „laut, warm“. Es gilt die neue Persönlichkeit: Kapitel XIV sowie Z. 131 und Z. 188 nachziehen.
- [ ] **Widerspruch** · [[Kurzprofile_Freundeskreis_Tristan_Rhiannon_Cilian#Mélodie Sousa]] ↔ [[Hausbuch_Blandovikastrasse_3#5 · Terrasse und Garten]]: Laut Kurzprofil steht der Pizzaofen auf der Veranda (Z. 626, Z. 633). Laut Hausbuch steht er am Platz an der Hintertür (Z. 163/165, ebenso Vollprofil Tristan Z. 207). Auf der Veranda steht nur der Gasgrill. Es gelten Hausbuch und Vollprofil.
- [ ] **Fehler** · [[Dialogregeln_Firbrook#8 · Nachrichten und Schriftliches]]: Z. 95 sagt „Tristan lange, sorgfältige Nachrichten“. Laut Privatem Netz und Stimmenbuch schreibt Tristan jetzt kurz, mit vielen Ausrufezeichen und Emojis, oder schickt gleich Sprachnachrichten. Es gelten Stimmenbuch und Privates Netz.
- [ ] **Rückfrage** · [[Kurzprofile_Freundeskreis_Tristan_Rhiannon_Cilian#Síomha Wells]] ↔ [[Themenband_Kultur_und_Medien#2 · Museen]]: Ein „Naturkundemuseum“ gibt es im Kanon nicht (Museumstabelle Z. 35–42). Im Kurzprofil ist die Stelle *(offen)* (Z. 456), im Buch der Menschen Dörfer Z. 89 und im Ortsband Glenhaven Z. 301 steht sie ohne Vermerk. Welches Haus ist gemeint, oder bekommt die Angabe auch dort den Vermerk *(offen)*?
- [ ] **Fehler** · [[Persoenliche_Terminkalender#9 · Geburtstage]]: Die sechs neuen Freunde fehlen in der Geburtstagsliste: Holly 9.3., Mélodie 17.2., Síomha 21.6., Darach 8.8., Naomi 4.11., Chinedu 12.12. Die übrigen Freunde aus demselben Band stehen darin.
- [ ] **Rückfrage** · [[Persoenliche_Terminkalender#6 · Rhiannon MacPherson]] ↔ [[Vollprofil_Rhiannon_MacPherson#XIV · Typischer Alltag]]: Z. 185 (und Cilian Z. 197) liest sich, als bleibe sie meistens auf dem Hof. Das Vollprofil sagt: „Meistens steht sie mit am Stand, nicht immer.“ Rhiannons Eintrag nennt außerdem nur Alison und nicht Cilian. Es gilt das Vollprofil.
- [ ] **Fehler** · [[Kleiderschrank Cilian MacPherson]]: Kapitel 9 (Motorradausrüstung) ist neu, aber Stilbeschreibung (Z. 19–36), Farbpalette und die Zählung in der Grundlagenzeile sind nicht nachgezogen.
- [ ] **Rückfrage** · [[Kurzprofile_Freundeskreis_Tristan_Rhiannon_Cilian#Holly Brennan]] ↔ [[Vollprofil_Tristan_Gallant]]: Holly (*1992) leitete laut Z. 426 „bis zu ihrer Ausbildung“ eine Messdienergruppe, „in der der zwölfjährige Tristan“ war. Tristan (*2.10.1999) war erst ab Oktober 2011 zwölf, Holly da 19½. Begann ihre Ausbildung erst danach?
- [ ] **Fehler (Arbeitsdokument)** · [[Wochenraster_Firbrook]]: Am Fr 01.01.2027 (Neujahr, Z. 89–96) trägt das Raster normale Arbeit ein. Die Persönlichen Terminkalender nehmen aber nur den 24. bis 26.12. aus. Falls Neujahr frei ist, fehlt die Ausnahme dort und in `werwo.py`.

## 2 · Weiter offen aus den drei Nächten

### Simon: Wechsel von der Praxis an den Ring

- [ ] **Widerspruch** · [[Kapitel 001]] / [[Chronik_Firbrook]] / [[Einführung]] ↔ [[Vollprofil_Simon_Bartel#IV · Beruf]] / [[Fuhrparkdokument_Privatfahrzeuge#2 · Übersicht]]: Die Geschichte zeigt Simon noch als Notfallsanitäter der Praxis, mit Rollender Praxis und Volvo, und Justine mit dem Enyaq (Kapitel 001 Z. 75, 430, 827; Einführung Z. 22; Chronik Z. 26, 38). Dagegen stehen Vollprofil Z. 72/74 und Z. 251 sowie Fuhrparkdokument Z. 30/85. Das Ausnahmenregister 8 deckt nur die Fahrzeit. **Rückfrage:** Kapitel 1 anpassen oder als Ausnahme eintragen?
- [ ] **Widerspruch** · [[Themenband_Gesundheitsversorgung#3 · Das Medizinische Versorgungszentrum]]: Z. 139 sagt noch „Simon Bartel, Notfallsanitäter in der Praxis von Dr. Côté“. Es gilt das Vollprofil Z. 74: Er hörte Ende September 2026 auf.
- [ ] **Widerspruch** · [[Kurzprofile_Familie_Bartel#Gérald Bartel]] / [[Privates_Netz_Firbrook_Umfeld#2 · Simon Bartel]]: Hier steht „fast jeden Mittag“ (Kurzprofile Z. 57, Z. 123) und „jeden Mittag“ (Umfeld Z. 62). Vollprofil Z. 104 und Buch der Menschen Z. 1390 sagen „montags“. Es gilt „montags“.
- [ ] **Fehler** · [[Stimmenbuch_Firbrook]]: Z. 191 und Z. 208 nennen „Simons Kollegin“, es muss „Simons frühere Kollegin“ heißen (Kurzprofile Praxis Z. 109, 157).
- [ ] **Rückfrage** · [[Vollprofil_Simon_Bartel#IV · Beruf]]: Laut Z. 76 fährt er „seit dem Ende der Ausbildung“ mittwochs RTW. In der Praxiszeit fuhr die Rollende Praxis aber mittwochs nach Candlewick (Terminkalender Z. 702). Gilt „mittwochs“ erst seit Oktober 2026?
- [ ] **Rückfrage** · [[Themenband_Kirchen_und_Glaube]] ↔ [[Persoenliche_Terminkalender#1 · Simon Bartel]]: Die Band der Freien evangelischen Gemeinde probt donnerstags (Themenband Z. 254, 295), Simon sitzt dort am Schlagzeug (Vollprofil Z. 182). In seinen Terminen (Z. 30–45) und im Vollprofil Z. 265 steht keine Probe. Probt er mit?

### Motorsport

- [ ] **Widerspruch** · [[Gebaeudefuehrer#ST-44 Rennstrecke]] / [[Organisationsband_Rennstrecke#Steckbrief]]: Der Gebäudeführer nennt in Z. 3957 noch die „GT World Challenge“, ebenso die Stichwortnotizen „Rennen auf der Rennstrecke“ Z. 21 und „Rennstrecke mit ihren Bauten (Tal)“ Z. 22. Der Organisationsband nennt in Z. 28 die Firestone GT Series nicht unter den Rennen des Clubs. Es gelten Rennkalender und Vereinsbuch.
- [ ] **Fehler** · [[Rennkalender#2 · Kalender 2027]]: Z. 81 sagt beim Saisonfinale „beide Serien nacheinander“. Es fahren drei Serien.
- [ ] **Rückfrage** · [[Vereinsbuch_Motorsport]] ↔ [[Starterfelder#8 · Firestone GT Series]]: Sioned Keating (#72, Starterfelder Z. 308) fehlt bei Barre Motorsport. Die zwei Ferrari selbst stehen schon im Vereinsbuch (Z. 208). Außerdem fehlen zehn Teams (Starterfelder Z. 295–318: Tolmie, Stonehaven GT, Beynon, Écurie Legrand, Altenhafen Motorsport, Farquharson, Glenrowan GT, Protheroe, Squadra Bellini, MacVicar), obwohl Starterfelder Z. 27 auf das Vereinsbuch verweist. Anlegen oder Z. 27 einschränken?
- [ ] **Widerspruch** · [[Fuhrparkdokument_Privatfahrzeuge#4 · Rennwagen]]: Z. 14, 42 und 186 sprechen von „den beiden Rennwagen“, also Audi #87 und BMW #9. Die Corvette Z06 GT3.R ab 2027 fehlt (Vollprofil Simon Z. 229, Vereinsbuch Z. 303).

### Fuhrpark und Fahrzeuge

- [ ] **Fehler** · [[Fuhrparkdokument_Privatfahrzeuge#2 · Übersicht]]: Z. 42 sagt „Dreizehn Fahrzeuge: acht Autos … ein Motorrad im Aufbau“. Die Tabelle Z. 26–40 hat jetzt 15 Fahrzeuge: 9 Autos, 3 Reisemobile und Camper, den Kaffeewagen und 2 Motorräder (neu ist die T40).
- [ ] **Fehler** · [[Fuhrparkdokument_Privatfahrzeuge#4 · Rennwagen]]: Z. 186 verweist mit „Anzug und Helm die Vollprofile, Kapitel XII“ auf die falsche Stelle. Beides steht jetzt in den Kleiderschränken.
- [ ] **Fehler** · [[Fuhrparkdokument_Privatfahrzeuge#1 · Zuschnitt]]: In Z. 16 muss es „der Defender, den Cilian am meisten fährt“ heißen, nicht „den Defender“.
- [ ] **Rückfrage** · [[Fuhrparkdokument_Privatfahrzeuge#Simon Bartel]] / [[Hausbuch_Moenchsufer_54]]: Beim Charger, einem V8-Benziner, steht eine Wallbox (Fuhrpark Z. 55, Hausbuch Z. 50). Ist das ein Rest vom Volvo?
- [ ] **Rückfrage** · [[Vollprofil_Rhiannon_MacPherson#XIII · Fortbewegung]]: Den „Hofwagen“ aus Z. 203 und Z. 213 gibt es im Fuhrparkdokument MacPherson-Hof nicht, dort steht nur das Marktmobil (Z. 36, 135). Ist das Marktmobil gemeint?
- [ ] **Rückfrage** · [[Kurzprofile_Umfeld_Senara_OHalloran#Mághnus O'Halloran]]: Laut Z. 101 fährt Mághnus „den Audi RS 5 der Familie“. Laut Hausbuch Kurstraße 5 Z. 44 fahren die Eltern die beiden Elektrowagen, laut Vollprofil Senara Z. 198 und Fuhrpark Z. 40 fährt Senara den RS 5 im Winter. Dass der Wagen den Eltern gehört, sagen alle Stellen gleich. Offen ist, wer ihn im Alltag fährt.

### Wochenraster, Tagesblatt und Termine

- [ ] **Fehler (Arbeitsdokument)** · [[Wochenraster_Firbrook]]: Termine mit fester Anfangszeit fehlen weiter, wahrscheinlich liest `werwo.py` das Format nicht. Am So 27.12. (Z. 26–35) fehlen Gottesdienst, Kindergottesdienst, langer Tisch und Tristans Messe, am Mi 30.12. Senaras Yoga, am Do 31.12. Senaras Chor und Maëlles Lauftreff. Es gelten die Persönlichen Terminkalender (Z. 42, 44, 93, 95, 142, 170, 214, 216).
- [ ] **Fehler (Arbeitsdokument)** · [[Wochenraster_Firbrook]]: Texte sind abgeschnitten, „Cuprenne“ in Z. 57, 76 und 87 und „bei ih“ in Z. 63. Bei Esme fehlt am Di 29.12. (Z. 58) die Lieferung ab 6 Uhr (Terminkalender Z. 85).
- [ ] **Rückfrage** · [[Wochenraster_Firbrook]] ↔ [[Tagesblatt_Firbrook]]: Das Wochenraster beginnt jetzt am Sa 26.12. (Z. 11), das Tagesblatt nennt in Z. 13 weiter „Zeit der Geschichte: Di 22.12.2026, 08:10 Uhr“. Welcher Stand gilt?
- [ ] **Fehler** · [[Tagesblatt_Firbrook#Termine]]: Z. 52 kennt die Ausnahme „außer am 2. Mittwoch“ bei der Probe nicht. Z. 60 führt noch die gestrichene Vorbereitung des Kindergottesdienstes am Samstag.
- [ ] **Widerspruch** · [[Kurzprofile_Umfeld_Senara_OHalloran#Mághnus O'Halloran]]: Z. 62 sagt „dienstags zwei Stunden“, der Persönliche Terminkalender Z. 212 „9 bis 12 Uhr“.

### Personen und Netze

- [ ] **Fehler** · Frédérique MacRae hat auch Justine tätowiert. Das ist an vier Stellen nicht nachgezogen: [[Privates_Netz_Firbrook]] Z. 210, [[Privates_Netz_Firbrook_Umfeld]] Z. 236 sowie [[Kurzprofile_Freundeskreis_Simon_Esme]] Z. 18 und Z. 40. Es gilt das Vollprofil Justine Z. 123.
- [ ] **Widerspruch** · [[Kurzprofile_Umfeld_Senara_OHalloran#Shauna Molloy]]: Laut Z. 511 fährt Shaunas Vater noch hinaus. Laut Buch der kleinen Vereine Z. 400/522 und Buch der Menschen Z. 538 fischt Knud Ingwersen als Einziger. Es gelten Buch der kleinen Vereine und Buch der Menschen.
- [ ] **Fehler** · [[Kurzprofile_Umfeld_Senara_OHalloran]]: Die Netzverweise in Z. 92, 170, 253, 326, 397 und 466 zeigen auf `Privates_Netz_Firbrook` statt auf `Privates_Netz_Firbrook_Umfeld`.
- [ ] **Rückfrage** · [[Kurzprofile_Umfeld_Senara_OHalloran#Séarlas O'Halloran]]: Mághnus ist laut Z. 18 und Z. 38 die vierte Generation, Séarlas laut Z. 204 die dritte. Die Standuhr hat aber laut Z. 96 vor ihm „Séarlas … und davor Cahir“ aufgezogen, und Z. 314 sagt „seit drei Generationen“. Fehlt Séarlas' Vater?
- [ ] **Rückfrage** · [[Kurzprofile_Umfeld_Senara_OHalloran#Gaëtan Renaud]] ↔ [[Themenband_Nahverkehr]]: Gaëtan Renaud und Gaétan Lapointe haben fast denselben Namen und dieselbe Eigenheit, sie erkennen etwas „am Klang“ (Z. 575 ↔ Z. 67). Ändern oder ins Ausnahmenregister?
- [ ] **Rückfrage** · [[Kurzprofile_Umfeld_Senara_OHalloran#Justin Bannerman]] ↔ [[Vollprofil_Justine_Charbonneau]]: Justin und Justine sind sich zu ähnlich (Namensregister, Grundsatz 4). Gewollt oder umbenennen?
- [ ] **Fehler** · [[Namensregister_neutral]]: Maura (Z. 87) und Cahir (Z. 224) stehen ohne Zähler, O'Halloran auf (4). Ausnahmenregister 1 betrifft nur das Prüfskript und deckt das nicht. Sollen Personen der Geschichte hier mitzählen?
- [ ] **Rückfrage** · [[Vollprofil_Senara_OHalloran#II · Aussehen und Stil]]: Laut Z. 34 reichen die Haare „fast bis zur Taille“, laut Kleiderschrank Z. 131 „über schulterlang“.

### Buch der Menschen und Viertel

- [ ] **Dopplung** · [[Buch_der_Menschen_Firbrook#Kurviertel]]: Senara, Mághnus, Bronagh und Justin stehen nach der Überschrift „Leise Verbindungen“ (Z. 1052) in Z. 1056–1064 statt in der Personenliste des Kurviertels.
- [ ] **Fehler** · [[Viertelband_Klosterbrunn#13 · Menschen]]: Z. 648 nennt weiter „61 Benannte“, im Kurviertel „dreizehn“ und „14 Inhaber“. Die Tabelle hat im Kurviertel 17 Personen (Z. 621–637). Dazu passt der neue Fehler im Buch der Menschen in Abschnitt 1.
- [ ] **Widerspruch (teilweise)** · [[Viertelband_Klosterbrunn]] ↔ [[Hausbuch_Kurstrasse_5]]: Kurstraße 5 steht in der Adressliste (Z. 447). Die Kurstraße führt aber laut Z. 158 nur „hinter dem Kurhotel zum Nordtor des Kurparks“, während das Hausbuch die Villa ans Westende des Kurviertels legt (Z. 6, 22, 38). Den Straßenverlauf nachziehen.
- [ ] **Rückfrage** · [[Buch_der_Menschen_Firbrook#Die Familien der Burg]]: Ieuan steht in Z. 1184 unter Unterstadt, wohnt aber in der Sveinssonstraße 15 in der Fischerwiek (Viertelband Fischerwiek Z. 314/350). Dort fehlt er in Tabelle und Verteilung (Z. 541). Ist das gewollt?
- [ ] **Rückfrage** · [[Buch_der_Menschen_Firbrook#Kirchacker]]: Laut Z. 1504 sind es Una Wallaces „Arkaden“ am Stadion. Diese Arkaden stammen aber von Leopold Malet (Gebäudeführer Z. 3591/3598), ihr Bau ist das Trainingszentrum.

### Bauten und Rechnungen

- [ ] **Fehler** · [[Hausbuch_Kurstrasse_5]]: Die Flächensummen stimmen nicht mit den Einzelwerten überein.
  - Remise: 4 × 22,8 = 91,2, angegeben 91,0 (Z. 158).
  - Souterrain: 335,6, angegeben 335,7 (Z. 89).
  - Mansarde: 177,9, angegeben 177,8 (Z. 140).
  - Wintergarten: 7 × 5 m = 35 m², angegeben „rund 34 m²“ (Z. 23, 146, 303).
- [ ] **Fehler** · [[Hausbuch_Kurstrasse_5#Obergeschoss]]: Laut Z. 359 steigt man an der Dienstbotentreppe im Norden „in den Gästeflur“ aus. Die Tür des Gästeflurs geht aber nach Osten zur Treppe (Z. 379), nach Norden liegt nur die Wäsche (Z. 381). Gästebad 1 liegt laut Z. 383 „gegenüber“, nach Z. 379 und Z. 401 aber über Eck. Es gelten die Türangaben.
- [ ] **Rückfrage** · [[Hausbuch_Kurstrasse_5#1 · Grundstück]]: Die Außentreppe der Remise steht an der „Nordgiebelseite“ (Z. 44, 162). Die Tore gehen aber nebeneinander zum Vorplatz, die Giebel lägen also im Osten und Westen.
- [ ] **Rückfrage** · [[Organisationsband_Bergbahnen#9 · Abläufe]] / [[Themenband_Nahverkehr#6 · Die Seilbahn]]: Der Winterbetrieb läuft „bis Ostern“, die Revision ist „die letzten zwei Wochen im April“ (Bergbahnen Z. 286/287, Nahverkehr Z. 303–307). Bei spätem Ostern überschneidet sich beides. Ist die Revision fest, oder rückt sie mit Ostern?
- [ ] **Rückfrage** · [[Gebaeudefuehrer#ST-70 · Studio am Kurpark]]: Z. 2885 sagt „1905 … gegenüber dem neuen Kurhotel“, das Kurhotel wurde aber 1903–1906 gebaut (Z. 2794). Ebenso steht es im Viertelband Klosterbrunn Z. 413.

## 3 · Skriptbefunde

Für Firbrook sind derzeit keine offen. Beide Befunde vom Morgen sind erledigt: das Namensregister ist wieder auf dem Stand der Namensdatenbank, und der Werkzeugtest `testfall_datenbank` läuft durch. 62 Befunde deckt das Ausnahmenregister.

## 4 · Erledigt oder hinfällig

- Zähler `Stichworte/Personen` in [[Firbrook]] (24.12.): stimmt jetzt, 1600 Notizen.
- Kapitel 001: „Himmel klar und blass“ gegen den Nebel im Kessel (24.12.). Die Stelle ist umgeschrieben.
- Vollprofil Simon: Gibson gegen Schlagzeug in der Band der Freien evangelischen Gemeinde (25.12.).
- Vollprofil Simon: DW-Doppelfußmaschine (25.12.). Die Stelle ist entfallen.
- Burg: 36 gegen 35 Stufen (25.12.). Es stehen überall 35.
- Burg: Koordinate der Haspel (25.12.). Die alte Angabe ist entfallen.
- Hausbuch Kurstraße 5: Enfilade „jeweils mit Flügeltüren“ und Schränke in der Ankleide (25.12.).
- Senara: was sie von November bis zum ersten Schnee fährt (25.12.). Die Winterregel für den Shelby ist neu gefasst.
- Bauwerksbuch Burg 3.19, Treppe der Burgvogtei ins Dachgeschoss (25.12.): **kein Befund**. Die zweiläufige Treppe steht auch im Obergeschoss (Z. 2086–2087), und der Plan zeichnet den Austritt im Dachgeschoss.
- Skriptbefunde vom 24. und 25.12. (Datenbankprüfung, Plan gegen Buch, Lawinenstriche, Adressen) sowie die beiden vom 26.12. morgens: Sie werden nicht mehr gemeldet.

## 5 · Gelesen

- **Nächte 24. bis 26.12.:** siehe die drei Tagesberichte.
- **Abends:** alle seit dem Morgen geänderten Firbrook-Dokumente.
  - Kurzprofile Freundeskreis Tristan, Rhiannon, Cilian (Runde aus der Blockkirche).
  - Vollprofile Tristan, Rhiannon, Cilian, Senara und Simon.
  - Buch der Menschen Stadt und Dörfer, Fuhrparkdokument Privatfahrzeuge, Kurzprofile Umfeld Senara, Namensregister.
  - Örtliches Netz und Ortsband Glenhaven, Themenbände Kirchen sowie Land, Alm und Forstwirtschaft, Viertelband Klosterbrunn.
  - Persönliche Terminkalender, Privates Netz und Umfeld, Stimmenbuch, Wochenraster, Kleiderschrank Cilian, Firbrook.md, Kanonchronik.
- **Nachgeprüft:** alle älteren Befunde gegen den aktuellen Stand.
