---
typ: bericht
dokumentart: arbeit
tags: [chatgpt, kanonpruefung, firbrook]
---
# Unabhängige Kanonprüfung Firbrook – 2026-12-15

Ursprung: ChatGPT. Prüfstand: `2e2f92395e440e477acfc6402386731e41b058f2`. Thematische Erst-/Teilprüfung, keine Vollprüfung. Claude-Befunde nicht gelesen oder abgeglichen. Keine Kanonänderungen.

## Abdeckung
- Rahmenfestlegung und Ausnahmenregister: abgerufen; Regelwerk eingelesen
- Zahlenregister, Gesellschaftsstruktur, Stadtbuch: ausgewählte Bevölkerungs-, Haushalts-, Wirtschafts- und Summenangaben
- Themenband Wirtschaft und Handel, Land-, Alm- und Forstwirtschaft, Nahverkehr, Sehenswürdigkeiten und Tourismus: ausgewählte Zahlen und Querbezüge
- Organisationsband Rettungsdienst: ausgewählte Personal-, Dienst- und Fahrzeugangaben
- Geschichtsbuch und Ortsband Neelville: Gründung, ausgewählte historische Querbezüge
- Sieben Vollprofile: Geburtsdaten und ausgewählte Verwandtschafts-/historische Bezüge
Alle Quellen wurden am fixierten Commit abgerufen; bei den langen Bänden wurden nur ausgewählte Passagen inhaltlich ausgewertet. Keine mechanischen Python-Prüfskripte ausgeführt; keine externe Normenprüfung. Regelbuch und weitere Leitfäden nicht vollständig erschlossen. Andere Welten ausgeschlossen.

## Konsistente Stichproben
- Bevölkerung: 38.200 Stadt, 39.360 Tal (Stadtbuch 1, Gesellschaftsstruktur 1, Zahlenregister 1).
- Haushalte: 16.980; 38.200 / 16.980 = 2,25 (Gesellschaftsstruktur 1).
- Arbeitsplätze: 18.800 - 2.600 + 700 = 16.900; räumliche Begriffe siehe Befund 0002.
- Tourismus: 1.535 + 305 + 112 + 120 + 900 = 2.972 Betten, gerundet 3.000; 650.000 / 185.000 = 3,51 Nächte; Bettenauslastung bei 3.000 Betten und 365 Tagen ca. 59,4 % (Themenband Sehenswürdigkeiten und Tourismus 1, 11; Zahlenregister 6).
- Almen: 380 + 720 = 1.100 Rinder; 1.200 + 200 = 1.400 Schafe; 250 + 150 = 400 Ziegen; 20 Jungpferde zusätzlich (Themenband Land-, Alm- und Forstwirtschaft 4, 5, 7).
- Feuerwehr: 90 + 240 + 110 = 440 Einsätze (Zahlenregister 2).
- Rettungsdienst: gerundete Stellenbedarfe summieren sich auf 94, ca. 95; 125 Köpfe in Personalstruktur (Organisationsband Rettungsdienst 3, 6). Keine Bewertung arbeitsrechtlicher Rufbereitschaft.
- Sieben Vollprofile: angegebene Geburtsjahre und Alter stimmen am 15.12.2026 rechnerisch überein; Simon/Esme sind wechselseitig als Geschwister geführt. Fürstin Rhiannon 1420–1470 stimmt mit Rhiannons Vollprofil überein.

## Befunde
### FB-CGPT-0001 – Gewichtete Teilgebietsmediane sind kein Nachweis für das stadtweite Durchschnittsalter
Kategorie: Statistik · Schweregrad: mittel · Status: bestätigt

Zeile 45 berechnet korrekt 40,3 als gewichteten Schnitt der sechs Mediane, verwendet ihn aber als Vergleich zum Durchschnittsalter von rund 41. Aus Teilgruppenmedianen lässt sich weder der Gesamtmedian noch das arithmetische Mittel bestimmen. Der Altersaufbau bietet eine unabhängige Näherung.

Fundstellen:
- [Quelle 1](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L19-L45)
- [Quelle 2](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L47-L60)

Vorschlag: Gewichteten Medianvergleich als statistischen Nachweis streichen; gruppierte Altersverteilung zur Schätzung nutzen. Keine Änderung der Alterswerte erforderlich.

### FB-CGPT-0002 – Einpendler: Stadtgrenze, Talgrenze und Viertelgrenze werden vermischt
Kategorie: Wirtschaft / räumlicher Bezugsrahmen · Schweregrad: mittel · Status: unklar

700 Einpendler in die Stadt umfassen 300 aus den Ortsgemeinden und 400 von außerhalb des Tals. Später werden alle 700 als Einpendler ins Tal beschrieben. Für die Neustadt stehen 2.600 Arbeitsplätze 'von außen'; das ist plausibel, wenn damit außerhalb des Viertels gemeint ist, aber nicht wenn außerhalb der Stadt gemeint ist.

Fundstellen:
- [Quelle 1](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L77-L82)
- [Quelle 2](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Gesellschaftsstruktur.md#L196-L198)
- [Quelle 3](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L15-L22)
- [Quelle 4](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Themenband_Wirtschaft_und_Handel.md#L39-L44)

Vorschlag: Bezugsgrenzen explizit trennen. 400 externe Tal-Einpendler und 700 Stadt-Einpendler unterscheiden; Auspendler aus Stadt und Tal separat definieren. Neustadt-Formulierung präzisieren.

### FB-CGPT-0003 – Matugenas Witwenstatus zum Gründungszeitpunkt
Kategorie: Geschichte / Quellenpräzision · Schweregrad: gering · Status: unklar

Das Geschichtsbuch berichtet Verbannung und ausbleibende Rückkehr Cintugnatos', nicht seinen Tod. Der Ortsband nennt Matugena bei der Gründung um 50 v. Chr. Witwe; im eigenen Geschichtsabschnitt Frau des Verbannten. Kein bewiesener Widerspruch, aber der Tod ist in den geprüften Passagen nicht belegt.

Fundstellen:
- [Quelle 1](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Geschichtsbuch.md#L240-L246)
- [Quelle 2](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Ortsband_Neelville.md#L19-L20)
- [Quelle 3](https://github.com/simonbartel6199-bot/obsidian-vault/blob/2e2f92395e440e477acfc6402386731e41b058f2/10%20Welten/Firbrook/B%C3%A4nde/Ortsband_Neelville.md#L37-L41)

Vorschlag: Falls der Witwenstatus bewusst festgelegt wurde, Todesumstand bzw. Zeitpunkt referenzieren; andernfalls neutral 'Frau des verbannten Cintugnatos'.
## Ergebnis
Ein bestätigter methodischer Mangel, zwei Klärungsbefunde. Keine Aussage über die Fehlerfreiheit des nicht geprüften Bestandes. Keine Korrektur ohne Simon.
