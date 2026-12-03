---
typ: wuerfeltabelle
dokumentart: arbeit
tabelle:
art:
sperre: 5
welt: "[[Firbrook]]"
tags: [wuerfeltabelle]
---
# Neue Würfeltabelle

*Wofür die Tabelle da ist:* 

```yaml
eintraege: []
# Ein Eintrag je Zeile, z. B.:
#   - {text: "…", gewicht: 1}
#   - {text: "… {figur} …", gewicht: 2, saison: [winter], tageszeit: [abend, nacht]}
#
# art:      impuls | alltag | wetter | einsatz | lage | beliebig (leer = impuls)
# sperre:   so viele letzte Ergebnisse sind gesperrt (0 = Wiederholung erlaubt)
# Filter:   saison, monat, wochentag, tageszeit (morgen/tag/abend/nacht), wetter, viertel, ort_typ, tags
# Platzhalter: {figur}, {figur:organisation=…;alter=20-40;viertel=…}, {ort}, {straße}, {bauwerk},
#              {ort:typ=platz;viertel=…}, {tabelle:Name}, {zahl:1-6}
# art einsatz: {stichwort: "B 3", gewicht: 10, beispiele: ["…"], text: "…"}  – nur gelistete Stichworte werden gewürfelt;
#              {text: "Fehlalarm", gewicht: …} gewichtet Fehlalarme
# Werte mit ? : # oder , in Anführungszeichen setzen.
```
