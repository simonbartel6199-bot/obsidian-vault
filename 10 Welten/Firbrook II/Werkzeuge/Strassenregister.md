---
dokumentart: arbeit
---
# Straßenregister Firbrook (Arbeitsregister)

**Zweck:** Arbeitsmittel für Claude, kein Kanon. Es soll Adressen nach der Karte bestimmen, ohne für jedes Gebäude das ganze Kartenskript (rund 7 Minuten) laufen zu lassen. Maßgeblich bleibt die Karte: Wo das Register und die Lage auf der Karte nicht übereinstimmen, gilt die Karte.

**Stand:** 21.12.2026, aus `Plaene/Stadtplan_Skript.py` (Hausnummern `_HN`, Straßenverläufe) und `Plaene/Stadtplan.svg` (Beschriftungen). Nach Änderungen an den Hausnummern der Karte: `python3 strassenregister_auffrischen.py` (übernimmt neue Zahlen an derselben Stelle, ordnet neue Nummern der nächsten Straße zu, meldet doppelte Adressen).

**In der Weltdatenbank** (Simon, 23.12.2026): `weltdb.py` lädt `Strassenregister.json` in die Tabellen `hausnummer`, `strassenverlauf` und `beschriftung`; `strassenregister.py` fragt die Datenbank ab. Nach `strassenregister_auffrischen.py` baut sich die Datenbank beim nächsten Aufruf neu. Teil 7 der Datenbankprüfung vergleicht die Adressen der Bände mit den Hausnummern der Karte.

## Dateien

| Datei | Inhalt |
|---|---|
| `Strassenregister.json` | 16.035 Hausnummern mit Lage (x, y in Metern) und zugeordneter Straße, Verläufe von 452 Straßen und Plätzen, Beschriftungen der Karte |
| `strassenregister.py` | Abfrage |
| `strassenregister_auffrischen.py` | Register an die aktuelle Karte angleichen (`--probe` nur zählen) |
| `Strassenregister.md` | diese Übersicht |

## Abfragen

```
python3 strassenregister.py adresse X Y        Straßen und Nummern an einem Punkt der Karte
python3 strassenregister.py nummer NAME N      wo Nummer N an der Straße NAME steht
python3 strassenregister.py strasse NAME       Nummernbereich und Verlauf
python3 strassenregister.py suche TEIL         Straßennamen suchen
```

Vorgehen für eine neue Adresse: Lage des Gebäudes auf der Karte bestimmen (`karte.py suche`), dann `adresse X Y`. Das Ergebnis mit `karte.py ausschnitt … --png` ansehen, bevor eine Adresse vorgeschlagen wird.

## Verfahren

1. Die Hausnummern stehen im Kartenskript nur mit Lage und Zahl, ohne Straßennamen. Sie sind wechselseitig vergeben (ungerade und gerade je Straßenseite), an Plätzen fortlaufend.
2. Je Straßenseite werden Ketten gebildet: von jeder 1 und 2 aus jeweils die nächste Nummer n+2 in Laufrichtung (höchstens 120 m Abstand).
3. Die Ketten werden an Namenswechseln geteilt und nach den Straßenverläufen des Kartenskripts benannt (Wohnstraßen, Ränder und Straßen der Viertel, Achsen, Rhiannonring, Aubry-Ring, Altstadtstraßen, Zunftgassen, Speicherufer, Gervaiskai, Idriskai). Wo das Skript keinen Verlauf mit Namen hat, entscheidet die nächste Beschriftung.
4. Die Abfrage `nummer` nennt neben der Zuordnung alle Nummern, die nur geometrisch passen (bis 60 m von der Straße). Bei Plätzen und an Kreuzungen ist das der verlässlichere Weg.

## Verlässlichkeit

- 15.164 von 16.035 Nummern sind einer Straße zugeordnet, 871 nicht.
- Abgleich mit den Adressen in den Bänden (145 Adressen): 83 stehen bis 30 m von ihrer Straße auf der Karte, 45 zwischen 30 und 60 m (große Grundstücke, zurückgesetzte Gebäude), 17 nicht (siehe unten).
- Schwach: Plätze (fortlaufende Nummern), Kreuzungen, die Dörfer (Straßen dort ohne Verlauf mit Namen; die Abfrage nennt die nächsten Beschriftungen), Achsen mit wenigen Stützpunkten im Skript.

## Abgleich mit den Bänden

Geprüft am 05.12.2026 mit Kartenausschnitten. Große Anlagen tragen ihre Nummer in der Mitte des Geländes, nicht an der Straße; das Register erfasst sie deshalb nicht immer.

**Passt (Nummer steht auf der Karte am Gebäude):** Am Betriebshof 2 (Bauhof) und 5 (Straßenbahn-Betriebshof), Ategnatastraße 31 (Leichtathletikstadion), Burgweg 2 (Burg, ST-34), Eisenbahnerweg 1 (Trainingszentrum, ST-64), Herluinstraße 109 (Tankstelle an der Südachse südlich von Gartenfeld), MacIlwraithstraße 1 (Arena, ST-35) und 5 (Freibad), Sveinssonstraße 7 (Schulzentrum, ST-27), Salzstraße 2 (Gasthaus an der Salzbrücke, rund 70 m östlich der Brücke). Ategnatastraße 43 im Stadtband ist keine Adresse, sondern eine Häuserzahl.

**Geklärt mit Simon am 05.12.2026 (in Bänden und Karte):** Kurhotel, Kurpark und Kuranlage heißen Kurstraße 1, 2 und 3 (statt Fionnánring 66, 68, 70); Pflegeheim Feldrainweg 27a (statt Aubry-Ring 310); Hof im Norden von Neelville Burggasse 11 (statt Schneisenweg 30); Vereinsheim der Kleingärten Tulpenstraße 78, die Nummer steht jetzt auf der Karte. Kurstraße, Burggasse und Feldrainweg haben im Register noch keinen vollständigen Verlauf; die Nummern sind von Hand zugeordnet.

## Straßen

Quelle: `skript` = Verlauf aus dem Kartenskript, `beschriftung` = Verlauf über die Beschriftung bestimmt.

| Straße | Quelle | ungerade | gerade | Nummern |
|---|---|---|---|---|
| Adrienstraße | skript | 1–33 | 2–36 | 35 |
| Am Betriebshof | skript | – | – | 0 |
| Am Güterbahnhof | skript | 1–53 | 2–24 | 39 |
| Ambigatosring | skript | 1–7 | 2–114 | 61 |
| Ankerweg | skript | 1–49 | 2–84 | 67 |
| Anwandgasse | skript | – | 2–4 | 2 |
| Apothekergasse | skript | 1–11 | 2–4 | 8 |
| Armbrustergasse | skript | 1–13 | 2–18 | 16 |
| Arnikaweg | skript | 1–23 | 2–10 | 17 |
| Asterngasse | skript | 1–7 | 2–8 | 8 |
| Ategnatastraße | skript | 1–37 | 4–18 | 25 |
| Atepomarosstraße | skript | 1–43 | 2–48 | 44 |
| Aubry-Ring | skript | 1–545 | 2–360 | 389 |
| Augentrostweg | skript | 1–11 | 2–10 | 11 |
| Badergasse | skript | 1–29 | 2–50 | 40 |
| Bahnweg | beschriftung | 1–15 | 2–22 | 19 |
| Baldrianweg | skript | 1–35 | 2–32 | 34 |
| Ballastgasse | skript | 1–31 | 2–30 | 31 |
| Barbenweg | skript | 1–105 | 2–140 | 121 |
| Barbiergasse | skript | 1–27 | 2–24 | 26 |
| Basaltgasse | skript | – | – | 0 |
| Beinwellweg | skript | 1–29 | 2–40 | 34 |
| Bellovesosstraße | skript | 1–51 | 2–62 | 54 |
| Besenbindergasse | skript | 1–9 | 2–4 | 7 |
| Beutlergasse | skript | 1–9 | 6–12 | 9 |
| Bildhauergasse | skript | 1–23 | 2–26 | 24 |
| Bildschnitzergasse | skript | 1–17 | 2–10 | 14 |
| Bjarnasonweg | beschriftung | 23–51 | 16–48 | 32 |
| Blandovikastraße | beschriftung | 1–33 | 2–42 | 38 |
| Bleichergasse | skript | 1–3 | 2–14 | 9 |
| Bláthnaidgasse | skript | 1–91 | 2–98 | 89 |
| Bognergasse | skript | 1–5 | – | 3 |
| Bohnenstraße | skript | 1–147 | 2–102 | 125 |
| Bojenweg | skript | 1–13 | 2–18 | 16 |
| Bootsmannsgasse | skript | 1–29 | 2–28 | 29 |
| Bordgasse | skript | 1–31 | 2–30 | 31 |
| Borretschweg | skript | 1–11 | 2–10 | 11 |
| Bortenwirkergasse | skript | 1–21 | 2–18 | 20 |
| Brandgasse | beschriftung | 1–15 | 2–16 | 16 |
| Branntweinbrennergasse | skript | 1–51 | 2–52 | 52 |
| Brauergasse | skript | 1–5 | 2–6 | 6 |
| Brillenmachergasse | skript | 1–15 | 2–24 | 20 |
| Bruchsteingasse | skript | 1–11 | 2–8 | 10 |
| Brunnenbauergasse | skript | 1–13 | 2–14 | 14 |
| Buchbindergasse | skript | 1–13 | 2–16 | 15 |
| Buchdruckergasse | skript | 1–7 | 2–24 | 16 |
| Buchweizenweg | skript | 1–21 | 2–32 | 27 |
| Burgweg | skript | – | – | 0 |
| Bäckergasse | skript | 1–25 | 2–22 | 24 |
| Böttchergasse | skript | 1–17 | 2–32 | 25 |
| Bürstenbindergasse | skript | 1–25 | 2–20 | 23 |
| Cammiagasse | skript | 7–63 | 2–44 | 51 |
| Cathal Street | beschriftung | 1–7 | 2–8 | 8 |
| Cingetorixstraße | skript | 1–37 | 2–66 | 52 |
| Crespinstraße | skript | 1–85 | 2–90 | 88 |
| Crowtherweg | skript | 1–13 | 2–16 | 15 |
| Dachdeckergasse | skript | 1–25 | 2–22 | 24 |
| Dagodubnosstraße | beschriftung | 1–19 | 2–20 | 20 |
| Dahlienweg | skript | 1–75 | 2–84 | 80 |
| De-la-Haye-Straße | beschriftung | 1–17 | 2–20 | 19 |
| Declanstraße | skript | 1–73 | 2–82 | 78 |
| Dinkelweg | skript | 1–49 | 2–46 | 48 |
| Diviciacosstraße | skript | 1–83 | 26–74 | 67 |
| Drechslergasse | skript | 1–19 | 2–14 | 17 |
| Dreschflegelweg | skript | 1–27 | 2–38 | 32 |
| Dunnestraße | skript | 1–67 | 2–50 | 59 |
| Eannaplatz | beschriftung | 1–3 | – | 2 |
| Eddastraße | skript | 13–111 | 2–102 | 101 |
| Eggenweg | skript | 1–3 | 2–8 | 6 |
| Eibischweg | skript | 1–31 | 2–38 | 35 |
| Eisenbahnerweg | beschriftung | 1–1 | – | 1 |
| Emmergasse | skript | 1–5 | 2–6 | 6 |
| Endiviengasse | skript | 1–17 | 2–12 | 15 |
| Engelwurzweg | skript | 1–21 | 2–28 | 22 |
| Erbsenstraße | skript | 1–27 | – | 14 |
| Erdbeerstraße | skript | 1–159 | 2–184 | 172 |
| Essigbrauergasse | skript | 1–7 | 2–18 | 13 |
| Esunertosplatz | beschriftung | – | 2–4 | 2 |
| Feilenhauergasse | skript | 1–21 | 2–22 | 22 |
| Feldrainweg | skript | 1–39 | 2–24 | 31 |
| Fenchelweg | skript | 1–31 | 2–40 | 36 |
| Filzergasse | skript | 1–33 | 2–34 | 34 |
| Fionnánring | skript | 1–97 | – | 36 |
| Flachsweg | skript | 1–21 | 2–20 | 21 |
| Flickschustergasse | skript | 1–15 | 2–14 | 15 |
| Flintweg | skript | 1–9 | 2–14 | 12 |
| Floßgasse | skript | 1–5 | 2–10 | 8 |
| Forellenstraße | skript | 1–143 | 2–110 | 95 |
| Frachtgasse | skript | 1–33 | 2–28 | 31 |
| Furchengasse | skript | 1–1 | 2–4 | 3 |
| Fährgasse | skript | 1–31 | 2–32 | 32 |
| Färbergasse | skript | 1–23 | 2–26 | 25 |
| Gaillardstraße | skript | 1–41 | 2–46 | 44 |
| Garbenweg | skript | 1–47 | 2–46 | 47 |
| Gebhardtring | skript | 1–49 | 2–4 | 27 |
| Geigenbauergasse | skript | 1–9 | 2–12 | 11 |
| Gelbgießergasse | skript | 1–13 | 2–20 | 17 |
| Gerbergasse | skript | 1–19 | 2–20 | 20 |
| Gerstenweg | skript | 1–25 | 2–34 | 30 |
| Gervaiskai | skript | 1–525 | 2–452 | 139 |
| Gespannweg | skript | 1–27 | 2–4 | 6 |
| Gewürzkrämergasse | skript | 1–15 | 2–12 | 14 |
| Ghislainestraße | skript | 1–61 | 2–22 | 42 |
| Ginsterweg | skript | 1–33 | 2–40 | 37 |
| Glasergasse | skript | 1–17 | 2–22 | 20 |
| Glasmalergasse | skript | 1–23 | 2–20 | 22 |
| Glockengießergasse | skript | 1–37 | 2–30 | 34 |
| Glück-auf-Weg | beschriftung | – | – | 0 |
| Gobannitiosstraße | skript | 1–75 | 2–64 | 70 |
| Goldschmiedgasse | skript | 1–7 | 2–36 | 22 |
| Granitgasse | skript | 1–1 | 2–6 | 4 |
| Greenwoodstraße | skript | 1–141 | 2–116 | 129 |
| Groppenstraße | skript | 29–95 | 2–88 | 78 |
| Grummetweg | skript | 1–7 | 2–12 | 10 |
| Gráinnestraße | skript | 1–65 | 2–56 | 61 |
| Gurkenstraße | skript | 1–29 | 2–36 | 33 |
| Gärtnergasse | beschriftung | 1–9 | 2–8 | 9 |
| Gärtnerring | skript | 1–409 | 26–28 | 205 |
| Gürtlergasse | skript | – | 2–14 | 7 |
| Hafengasse | skript | 1–31 | 2–28 | 30 |
| Hafergasse | skript | – | 2–4 | 2 |
| Hafnergasse | skript | – | – | 0 |
| Hammergasse | skript | 1–5 | 2–6 | 6 |
| Handschuhmachergasse | skript | 1–25 | 2–22 | 24 |
| Hanfweg | skript | 1–5 | 2–4 | 5 |
| Hannostraße | skript | 1–65 | 2–88 | 77 |
| Harnischmachergasse | skript | 1–11 | 2–8 | 10 |
| Haselweg | skript | 1–19 | 2–14 | 17 |
| Haworthstraße | skript | – | – | 0 |
| Hechtstraße | skript | 1–105 | 2–102 | 103 |
| Heideweg | skript | 1–33 | 2–38 | 36 |
| Herluinstraße | skript | 1–467 | 2–372 | 141 |
| Heugasse | skript | 1–5 | – | 3 |
| Himbeerstraße | skript | 1–65 | 2–92 | 78 |
| Hirseweg | skript | 1–7 | 2–14 | 11 |
| Hirtenweg | skript | 1–23 | 4–36 | 29 |
| Hofstattweg | skript | 1–21 | 2–12 | 17 |
| Holunderweg | skript | 1–7 | 2–12 | 10 |
| Holzschuhmachergasse | skript | 1–7 | 2–6 | 7 |
| Hosenmachergasse | skript | 1–7 | 2–8 | 8 |
| Hufenweg | skript | 1–11 | 2–8 | 10 |
| Hufschmiedgasse | skript | 1–15 | 2–12 | 14 |
| Hutmachergasse | skript | 1–11 | 2–30 | 21 |
| Hürdengasse | skript | 1–1 | 2–4 | 3 |
| Iantumaragasse | skript | 1–83 | 2–86 | 85 |
| Iantumarosstraße | skript | 1–51 | 8–76 | 61 |
| Idriskai | skript | 1–159 | 2–442 | 160 |
| Ignacestraße | skript | 1–89 | 2–72 | 80 |
| Ilbertstraße | skript | 1–51 | 2–60 | 55 |
| Isabeaustraße | skript | 1–55 | 2–56 | 40 |
| Islastraße | skript | 3–3 | 12–46 | 19 |
| Isobelgasse | skript | 1–75 | 2–72 | 74 |
| Ithelweg | skript | 1–47 | 2–48 | 48 |
| Jochgasse | skript | 1–5 | – | 3 |
| Johannisbeerweg | skript | 1–27 | 2–54 | 41 |
| Johanniskrautweg | skript | 1–21 | 2–34 | 28 |
| Kahnweg | skript | 1–29 | 2–34 | 32 |
| Kaigasse | skript | 1–31 | 2–28 | 30 |
| Kalkbrennergasse | skript | 1–21 | 2–22 | 22 |
| Kalkgasse | skript | 1–1 | 2–2 | 2 |
| Kalkofengasse | skript | 1–1 | 2–4 | 3 |
| Kamillenweg | skript | 1–5 | 2–14 | 10 |
| Kammmachergasse | skript | 1–11 | 6–18 | 13 |
| Kannengießergasse | skript | 1–13 | 2–14 | 14 |
| Kartenmachergasse | skript | 1–29 | 2–48 | 39 |
| Kartoffelstraße | skript | 1–147 | 2–124 | 136 |
| Kerbelgasse | skript | 1–9 | 2–12 | 11 |
| Kerzenziehergasse | skript | 1–5 | 2–2 | 4 |
| Kescherweg | skript | 1–43 | 2–26 | 35 |
| Kesselflickergasse | skript | 1–21 | 2–22 | 22 |
| Kiebitzweg | skript | 1–19 | 2–16 | 18 |
| Kielstraße | skript | 1–131 | 2–104 | 105 |
| Kieselweg | skript | 1–17 | 2–22 | 20 |
| Kincaidstraße | skript | 1–41 | 2–72 | 39 |
| Kleegasse | skript | 1–5 | 2–2 | 4 |
| Knopfmachergasse | skript | 1–19 | 2–16 | 18 |
| Kohlrabiweg | skript | – | 2–28 | 14 |
| Kohlstraße | skript | 1–73 | 2–92 | 83 |
| Korbmachergasse | skript | 1–19 | 2–12 | 16 |
| Kornblumenweg | skript | 1–33 | 2–50 | 42 |
| Kranbalkengasse | skript | 1–29 | 2–32 | 31 |
| Krangasse | skript | 1–29 | 2–32 | 31 |
| Krautgasse | skript | 1–1 | 2–6 | 4 |
| Kressegasse | skript | 1–5 | 2–2 | 4 |
| Krämergasse | skript | 1–5 | 2–6 | 6 |
| Kupferschmiedgasse | skript | 1–27 | – | 14 |
| Kuttlergasse | skript | 1–11 | 2–14 | 13 |
| Käsergasse | beschriftung | – | – | 0 |
| Köhlergasse | skript | 1–15 | 2–12 | 14 |
| Küfergasse | skript | 1–25 | 8–20 | 20 |
| Kürbisweg | skript | 1–79 | 2–82 | 81 |
| Kürschnergasse | skript | 1–17 | 2–16 | 17 |
| Lachsstraße | skript | 1–105 | 2–100 | 103 |
| Ladegasse | skript | 1–487 | 2–438 | 32 |
| Lagergasse | skript | 1–27 | 2–30 | 29 |
| Lagerhausstraße | skript | 1–5 | 2–6 | 6 |
| Lamontstraße | skript | 1–55 | 2–60 | 58 |
| Landfriedenstraße | skript | 1–41 | 2–28 | 34 |
| Lastkahngasse | skript | 1–27 | 2–30 | 29 |
| Laternenmachergasse | skript | 1–23 | 2–28 | 26 |
| Lauchgasse | skript | 1–29 | 2–8 | 19 |
| Lautenmachergasse | skript | 1–19 | 2–18 | 19 |
| Lavendelweg | skript | 1–11 | 2–8 | 10 |
| Lebzeltergasse | skript | 1–23 | 2–26 | 25 |
| Leinewebergasse | skript | 1–29 | 2–24 | 27 |
| Leinpfad | skript | 1–95 | 2–30 | 63 |
| Lemairestraße | skript | 1–65 | 2–22 | 44 |
| Lerchenweg | skript | 5–47 | 2–52 | 46 |
| Lesesteinweg | skript | 1–27 | 2–32 | 30 |
| Liebstöckelweg | skript | 1–37 | 2–26 | 32 |
| Linsenweg | skript | 1–13 | 2–22 | 16 |
| Litumaraplatz | beschriftung | – | – | 0 |
| Lohgerbergasse | skript | 1–15 | 2–10 | 13 |
| Lotsengasse | skript | 1–31 | 2–32 | 32 |
| Ludgerstraße | skript | 1–59 | 2–72 | 66 |
| Lupinenweg | skript | 1–49 | 2–54 | 51 |
| Luzernegasse | skript | 1–9 | 2–6 | 7 |
| Lämmerweg | skript | 1–45 | 2–22 | 34 |
| Ländestraße | skript | 1–25 | 2–50 | 38 |
| MacAulaystraße | skript | 1–61 | 2–46 | 54 |
| MacIlwraithstraße | skript | – | – | 0 |
| MacIverstraße | skript | 1–61 | 2–62 | 62 |
| MacLachlanstraße | skript | 1–61 | 2–70 | 66 |
| MacNicolstraße | skript | 1–63 | 2–54 | 59 |
| MacPhailstraße | skript | 1–45 | 2–32 | 39 |
| MacRorystraße | skript | 1–51 | 2–64 | 58 |
| Main Street | beschriftung | – | 2–2 | 1 |
| Mairistraße | skript | 1–33 | 2–42 | 38 |
| Malergasse | skript | 1–87 | 2–70 | 62 |
| Maletstraße | skript | – | – | 0 |
| Mallisastraße | skript | 1–29 | 2–42 | 34 |
| Malvenweg | skript | 1–7 | 2–60 | 8 |
| Mangoldweg | skript | 1–21 | 2–26 | 24 |
| Maschenweg | skript | 1–47 | 2–52 | 50 |
| Mastweg | skript | 1–25 | 2–24 | 24 |
| Mauerkronenweg | skript | 1–19 | 2–16 | 17 |
| Maurergasse | skript | 1–11 | 2–12 | 12 |
| Maxwellstraße | skript | 1–63 | 2–40 | 52 |
| McQueenstraße | skript | 1–49 | 12–46 | 43 |
| Meißelweg | skript | 1–29 | 2–50 | 40 |
| Melissenweg | skript | 1–35 | 2–32 | 34 |
| Melonengasse | skript | 1–7 | – | 4 |
| Merfynstraße | skript | 1–63 | 2–90 | 77 |
| Messerschmiedgasse | skript | 1–15 | 2–14 | 14 |
| Metsiedergasse | skript | 1–3 | 2–4 | 4 |
| Metzgergasse | skript | 1–25 | 2–24 | 25 |
| Minzweg | skript | 1–15 | 2–8 | 12 |
| Mohnweg | skript | 1–19 | 2–32 | 26 |
| Morvengasse | beschriftung | 1–33 | 2–36 | 35 |
| Morvenstraße | skript | 1–27 | 2–20 | 24 |
| Mostynstraße | skript | – | 2–8 | 4 |
| Mädesüßweg | skript | 1–13 | 2–18 | 16 |
| Mälzergasse | skript | 1–31 | 2–38 | 35 |
| Möhrenstraße | skript | 1–143 | 2–154 | 149 |
| Mönchsufer | skript | – | 2–84 | 42 |
| Mörtelweg | skript | 1–35 | 2–18 | 27 |
| Mühlsteinweg | skript | 1–3 | 2–6 | 5 |
| Müllergasse | skript | 1–7 | 2–8 | 8 |
| Nachenweg | skript | 1–31 | 2–30 | 31 |
| Nadlergasse | skript | 1–9 | 2–6 | 8 |
| Nagelschmiedgasse | skript | 1–3 | 2–6 | 5 |
| Netzmacherinnenstraße | skript | 1–105 | 2–120 | 110 |
| Nualastraße | skript | 1–19 | 2–6 | 13 |
| Néelring | beschriftung | 1–21 | 2–20 | 21 |
| Ochsenweg | skript | 3–23 | 2–38 | 29 |
| Odermennigweg | skript | 1–53 | 2–42 | 48 |
| Ogilvystraße | skript | 1–51 | 2–70 | 61 |
| Orgelbauergasse | skript | 1–15 | 2–14 | 15 |
| Paddelweg | skript | 1–21 | 2–34 | 27 |
| Pantoffelmachergasse | skript | 1–19 | 2–24 | 22 |
| Pantulfstraße | skript | 1–531 | 2–472 | 54 |
| Papiermachergasse | skript | 1–13 | 2–12 | 13 |
| Pastetenbäckergasse | skript | 1–95 | 2–86 | 91 |
| Pastinakenweg | skript | 1–49 | 2–60 | 55 |
| Pegelgasse | skript | 1–29 | 2–30 | 30 |
| Pembertonweg | skript | 1–13 | 2–8 | 11 |
| Pergamentergasse | skript | 1–11 | 2–16 | 14 |
| Perlenstickergasse | skript | 1–11 | 2–18 | 15 |
| Peverelstraße | skript | 1–71 | 2–28 | 45 |
| Pfahlgasse | skript | 1–17 | 2–12 | 15 |
| Pfeifenmachergasse | skript | 1–7 | 2–6 | 7 |
| Pfeilmachergasse | skript | 1–13 | 2–10 | 12 |
| Pferchweg | skript | 1–13 | 2–16 | 15 |
| Pfingstrosenweg | skript | 1–33 | 2–36 | 35 |
| Pflasterergasse | skript | 1–17 | 2–18 | 18 |
| Pfluggasse | skript | 1–1 | 2–2 | 2 |
| Pilgerstraße | skript | 1–35 | 2–56 | 46 |
| Plattenweg | skript | 1–33 | 2–34 | 34 |
| Plattnergasse | skript | 1–19 | 2–22 | 21 |
| Pollergasse | skript | 1–29 | 2–28 | 29 |
| Posamentierergasse | skript | 1–23 | 2–22 | 23 |
| Prahmgasse | skript | 1–15 | 2–42 | 20 |
| Proinsiasplatz | beschriftung | – | – | 0 |
| Quaderweg | skript | 1–11 | 2–16 | 14 |
| Quendelgasse | skript | 1–3 | 2–4 | 4 |
| Quittengasse | skript | 469–469 | – | 1 |
| Rabengasse | beschriftung | – | 2–16 | 8 |
| Radieschengasse | skript | 1–3 | – | 2 |
| Rautenweg | skript | 1–13 | 2–54 | 16 |
| Renkenstraße | skript | 1–41 | 2–70 | 56 |
| Rettichgasse | skript | 1–17 | 2–18 | 18 |
| Reusenweg | skript | 1–25 | – | 13 |
| Rhabarberweg | skript | 1–29 | 2–50 | 40 |
| Rhiannonplatz | beschriftung | – | – | 0 |
| Rhiannonring | skript | 1–249 | 2–2 | 126 |
| Riemergasse | skript | 1–9 | 2–8 | 9 |
| Riganastraße | skript | 1–53 | 2–24 | 39 |
| Ringelblumenweg | skript | 1–31 | 2–40 | 36 |
| Ritterspornweg | skript | 1–37 | 2–32 | 35 |
| Roggengasse | skript | 1–1 | 2–2 | 2 |
| Rosenstraße | skript | 1–153 | 2–146 | 150 |
| Rosmarinweg | skript | 1–33 | 2–44 | 39 |
| Rote-Bete-Weg | skript | 1–55 | 12–72 | 59 |
| Rotgerbergasse | skript | 1–53 | 2–46 | 49 |
| Rotgießergasse | skript | 1–21 | 2–22 | 22 |
| Rotkohlstraße | skript | 1–31 | 2–34 | 33 |
| Rowntreestraße | skript | 1–51 | 2–62 | 57 |
| Ruderweg | skript | 1–127 | 2–132 | 126 |
| Räucherweg | skript | 1–101 | 2–100 | 101 |
| Rübengasse | skript | 1–3 | 2–4 | 4 |
| Saiblingstraße | skript | 1–85 | 2–84 | 85 |
| Salbeiweg | skript | 1–47 | 2–34 | 41 |
| Salzsiedergasse | skript | 1–19 | 2–20 | 20 |
| Salzstraße | skript | 1–51 | 2–66 | 59 |
| Sandsteinweg | skript | 1–35 | 2–40 | 38 |
| Sattlergasse | skript | 9–11 | 4–12 | 7 |
| Saubohnenweg | skript | 1–23 | 2–48 | 36 |
| Schafbrückengasse | skript | 1–7 | – | 4 |
| Schafgarbenweg | skript | 1–29 | 2–28 | 28 |
| Schafweideweg | skript | 1–41 | 2–30 | 35 |
| Schellenweg | skript | 1–29 | 2–38 | 34 |
| Schergasse | skript | 1–3 | 2–4 | 4 |
| Scheunenweg | skript | 1–27 | 2–54 | 41 |
| Schiefergasse | skript | 1–5 | – | 3 |
| Schifferstraße | skript | 1–41 | 2–104 | 70 |
| Schindelmachergasse | skript | 1–7 | 2–12 | 10 |
| Schlackenweg | skript | 1–31 | 2–18 | 25 |
| Schlehenweg | skript | 1–15 | 2–20 | 18 |
| Schleienweg | skript | – | 2–22 | 11 |
| Schleusengasse | skript | 1–19 | 2–22 | 21 |
| Schlossergasse | skript | 1–11 | 2–8 | 10 |
| Schneidergasse | skript | 1–13 | 2–14 | 14 |
| Schneisenweg | beschriftung | – | – | 0 |
| Schollengasse | skript | 1–3 | – | 2 |
| Schreibergasse | skript | 1–15 | 2–20 | 18 |
| Schustergasse | skript | 1–11 | 2–4 | 8 |
| Schutengasse | skript | – | 2–418 | 7 |
| Schwertfegergasse | skript | 1–5 | 2–8 | 7 |
| Segelweg | skript | 1–13 | 2–24 | 19 |
| Segomarastraße | skript | 5–41 | 6–44 | 39 |
| Seidenstickergasse | skript | 1–11 | 2–14 | 13 |
| Seifensiedergasse | skript | 1–35 | 2–30 | 33 |
| Seilergasse | skript | 1–13 | 2–10 | 12 |
| Sellerieweg | skript | 1–81 | 2–84 | 83 |
| Senfgasse | skript | 1–15 | 2–20 | 18 |
| Senfmachergasse | skript | 1–5 | 2–4 | 5 |
| Senovirastraße | skript | 1–49 | 2–42 | 46 |
| Senovirosstraße | skript | 1–61 | 2–70 | 66 |
| Sensengasse | skript | 1–1 | – | 1 |
| Seonagstraße | skript | 1–69 | 2–88 | 79 |
| Sichelweg | skript | 1–3 | 2–4 | 4 |
| Siebmachergasse | skript | 1–15 | 2–18 | 17 |
| Siegelschneidergasse | skript | 1–3 | 2–2 | 3 |
| Sigríðgasse | beschriftung | 1–11 | 2–14 | 13 |
| Silberschmiedgasse | skript | 1–15 | 2–20 | 18 |
| Smertulastraße | skript | 1–65 | 2–52 | 59 |
| Sonnenblumenstraße | skript | 1–541 | 4–478 | 111 |
| Spargelstraße | skript | 1–47 | 2–150 | 99 |
| Speicherufer | skript | 1–241 | 2–134 | 184 |
| Spenglergasse | skript | 1–13 | 2–16 | 15 |
| Spiegelmachergasse | skript | 1–23 | 2–26 | 25 |
| Spinatstraße | skript | 1–55 | 2–10 | 33 |
| Spitzwegerichweg | skript | 1–19 | 2–20 | 20 |
| Sporergasse | skript | 1–11 | 2–12 | 12 |
| Stachelbeerweg | skript | 1–57 | 2–54 | 56 |
| Stakengasse | skript | 1–13 | 2–12 | 13 |
| Stallgasse | skript | 1–1 | – | 1 |
| Steggasse | skript | 1–33 | 2–34 | 34 |
| Steinbruchweg | skript | 1–21 | 2–14 | 18 |
| Steinmetzweg | skript | 1–11 | 2–18 | 15 |
| Steinschneidergasse | skript | 1–15 | 2–14 | 15 |
| Steinwallgasse | beschriftung | 1–21 | 2–24 | 23 |
| Stellmachergasse | skript | 1–15 | 2–24 | 20 |
| Stellnetzweg | skript | 1–77 | 2–70 | 74 |
| Stoppelgasse | skript | – | – | 0 |
| Strumpfwirkergasse | skript | 1–13 | 2–14 | 14 |
| Sveinssonstraße | skript | 1–85 | 2–114 | 99 |
| Sweeneystraße | skript | 3–37 | 2–54 | 45 |
| Säcklergasse | skript | 1–23 | 2–24 | 24 |
| Taschnergasse | skript | 1–15 | 2–18 | 17 |
| Taugasse | skript | 1–31 | 2–32 | 32 |
| Tennenweg | skript | 1–3 | – | 2 |
| Thibodeaustraße | beschriftung | 1–3 | 2–414 | 36 |
| Thymianweg | skript | 1–5 | 2–4 | 5 |
| Tischlergasse | skript | 1–9 | 2–12 | 11 |
| Togirixstraße | skript | 1–53 | 2–80 | 66 |
| Tomatenweg | skript | 1–91 | 2–102 | 97 |
| Totenmattenstraße | skript | 1–43 | 2–38 | 41 |
| Treibnetzstraße | skript | 11–101 | 2–76 | 84 |
| Treidelstraße | skript | 1–121 | 2–198 | 160 |
| Trockenmauerweg | skript | 1–15 | 2–8 | 12 |
| Tränkegasse | skript | 1–3 | 2–4 | 4 |
| Tuchmachergasse | skript | 1–25 | 2–18 | 22 |
| Tuchscherergasse | skript | 1–11 | 2–12 | 12 |
| Tulpenstraße | skript | 1–127 | 14–76 | 96 |
| Turoldgasse | beschriftung | 1–11 | – | 6 |
| Töpfergasse | skript | 1–9 | – | 5 |
| Ufergasse | skript | 1–31 | 2–32 | 32 |
| Uhrmachergasse | skript | 1–13 | 2–12 | 13 |
| Ulfsring | skript | 1–237 | – | 119 |
| Untertorstraße | skript | 1–37 | 2–32 | 35 |
| Urquhartstraße | skript | 1–99 | 2–60 | 80 |
| Vergoldergasse | skript | 1–13 | 2–14 | 14 |
| Vliesweg | skript | 1–25 | 2–20 | 23 |
| Wachsziehergasse | skript | 1–73 | 2–52 | 63 |
| Wachtelweg | skript | 1–31 | 2–44 | 35 |
| Wagnergasse | skript | 1–13 | 2–10 | 12 |
| Walkergasse | skript | 1–29 | 2–32 | 31 |
| Wallgarten | beschriftung | – | – | 0 |
| Wappenstickergasse | skript | 1–9 | 2–12 | 11 |
| Webergasse | skript | 1–23 | 2–24 | 24 |
| Weidegattergasse | skript | 1–3 | 2–2 | 3 |
| Weißdorngasse | skript | 1–1 | 2–6 | 4 |
| Weißgerbergasse | skript | 1–17 | 2–16 | 17 |
| Wermutweg | skript | 1–13 | 2–18 | 16 |
| Wetzsteinweg | skript | 1–13 | 2–6 | 10 |
| Wickengasse | skript | 1–1 | – | 1 |
| Widdergasse | skript | 1–65 | 2–64 | 6 |
| Wiesenknopfweg | skript | 1–9 | 2–4 | 7 |
| Windengasse | skript | 1–29 | 2–26 | 28 |
| Wirsingstraße | skript | 1–75 | 2–86 | 81 |
| Wollkämmergasse | skript | – | 2–10 | 5 |
| Wollwebergasse | skript | 1–27 | 2–30 | 29 |
| Wollweg | skript | 1–47 | 2–38 | 43 |
| Wurstmachergasse | skript | 1–25 | 2–28 | 27 |
| Ysopweg | skript | 1–19 | 2–16 | 18 |
| Zieglergasse | skript | 1–3 | 2–12 | 8 |
| Zillengasse | skript | 1–29 | 2–28 | 29 |
| Zimmermanngasse | skript | 1–21 | 2–44 | 33 |
| Zinngießergasse | skript | 1–11 | 2–16 | 14 |
| Zirkelschmiedgasse | skript | 1–23 | 2–22 | 23 |
| Zucchiniweg | skript | 1–27 | 2–8 | 18 |
| Zuckerbäckergasse | skript | 1–25 | 2–26 | 26 |
| Zunftgasse | skript | 1–63 | 2–78 | 70 |
| Zwiebelweg | skript | 1–67 | 2–72 | 66 |
| Ährenweg | skript | 1–39 | 2–40 | 40 |
| Äschenweg | skript | 21–71 | 2–44 | 48 |
| Étiennestraße | skript | 1–91 | 2–120 | 106 |
| Ó-Ceallaigh-Straße | skript | – | 2–48 | 24 |
| Ó-Floinn-Straße | skript | 1–3 | 2–10 | 7 |
| Ó-Riain-Straße | skript | 1–65 | 2–36 | 50 |
| Ölsiedergasse | skript | 1–53 | 2–50 | 52 |

## Nummernketten ohne Straße

Ketten ab drei Nummern, die keiner Straße zugeordnet werden konnten. Teils fehlt der Verlauf im Register, teils fehlt der Name auf der Karte. Jede Kette vor einem Vorschlag mit Kartenausschnitt prüfen.

| Gebiet | Anfang (x, y) | Nummern | Anzahl | nächste Beschriftung |
|---|---|---|---|---|
| Candlewick | 20169, 12309 | 1–9 | 5 | Fenwick Square (64 m) |
| Candlewick | 20190, 12295 | 2–10 | 5 | Fenwick Square (44 m) |
| Candlewick | 20259, 12303 | 2–16 | 8 | Fenwick Square (26 m) |
| Candlewick | 20273, 12294 | 1–5 | 3 | Main Street (36 m) |
| Candlewick | 20289, 12327 | 1–27 | 14 | Main Street (23 m) |
| Neelville | 13173, 22461 | 1–11 | 6 | Rabengasse (69 m) |
| Neelville | 13217, 22458 | 2–22 | 11 | Rabengasse (88 m) |
| Neelville | 13262, 22561 | 1–17 | 9 | Matugenaplatz (69 m) |
| Neelville | 13288, 22414 | 1–9 | 5 | Néelring (39 m) |
| Neelville | 13303, 22438 | 2–12 | 6 | Néelring (11 m) |
| Neelville | 13385, 22461 | 2–92 | 46 | Néelring (79 m) |
| Neelville | 13400, 22521 | 2–22 | 11 | Eyvindgasse (72 m) |
| Neelville | 13465, 22499 | 1–11 | 6 | Eyvindgasse (27 m) |
| Neelville | 13466, 22471 | 1–71 | 36 | Eyvindgasse (54 m) |
| Glenhaven | 16937, 10092 | 2–12 | 6 | Esunertosplatz (84 m) |
| Glenhaven | 16962, 10111 | 1–11 | 6 | Esunertosplatz (94 m) |
| Glenhaven | 17018, 10056 | 1–5 | 3 | Esunertosplatz (56 m) |
| Glenhaven | 17042, 9896 | 2–30 | 15 | Esunertosplatz (138 m) |
| Glenhaven | 17089, 9868 | 1–29 | 15 | Steinwallgasse (171 m) |
| Glenhaven | 17163, 9897 | 2–30 | 15 | Steinwallgasse (94 m) |
| Glenhaven | 17188, 9894 | 1–33 | 17 | Steinwallgasse (80 m) |
| Glenhaven | 17255, 9917 | 2–26 | 13 | Steinwallgasse (47 m) |
| Glenhaven | 17279, 9915 | 1–35 | 18 | Steinwallgasse (63 m) |
| Stadt | 9738, 9431 | 66–70 | 3 | Fionnánring (343 m) |
| Stadt | 9922, 10839 | 84–90 | 4 | Sveinssonstraße (246 m) |
| Stadt | 10144, 11318 | 15–77 | 32 | Sveinssonstraße (386 m) |
| Stadt | 10288, 11029 | 37–55 | 10 | Sveinssonstraße (169 m) |
| Stadt | 10313, 11359 | 76–114 | 20 | Sveinssonstraße (457 m) |
| Stadt | 10451, 9320 | 43–61 | 10 | Fionnánring (467 m) |
| Stadt | 10688, 11681 | 57–71 | 8 | Gärtnerring (490 m) |
| Stadt | 10697, 10260 | 2–14 | 7 | Mönchsufer (135 m) |
| Stadt | 10745, 10170 | 5–25 | 11 | Mönchsufer (236 m) |
| Stadt | 10782, 10447 | 1–23 | 12 | Aubry-Ring (152 m) |
| Stadt | 10887, 11616 | 1–5 | 3 | Gärtnerring (604 m) |
| Stadt | 11172, 11548 | 1–35 | 18 | FitzHamonstraße (467 m) |
| Stadt | 11206, 10452 | 1–5 | 3 | Rhiannonring (225 m) |
| Stadt | 11216, 9859 | 27–37 | 6 | Haworthstraße (344 m) |
| Stadt | 11244, 10880 | 1–51 | 26 | Wallgarten (199 m) |
| Stadt | 11312, 11305 | 1–11 | 6 | Wallgarten (246 m) |
| Stadt | 11320, 10768 | 1–13 | 7 | Rhiannonring (176 m) |
| Stadt | 11421, 12632 | 63–69 | 4 | De-la-Haye-Straße (236 m) |
| Stadt | 11440, 12607 | 44–52 | 5 | De-la-Haye-Straße (226 m) |
| Stadt | 11449, 9739 | 62–70 | 5 | Haworthstraße (313 m) |
| Stadt | 11489, 12869 | 2–10 | 5 | De-la-Haye-Straße (241 m) |
| Stadt | 11493, 12632 | 2–46 | 23 | De-la-Haye-Straße (167 m) |
| Stadt | 11507, 12633 | 1–39 | 20 | De-la-Haye-Straße (154 m) |
| Stadt | 11523, 12633 | 43–61 | 10 | De-la-Haye-Straße (139 m) |
| Stadt | 11555, 10624 | 2–20 | 10 | Rhiannonring (182 m) |
| Stadt | 11577, 10750 | 21–33 | 7 | Zunftgasse (148 m) |
| Stadt | 11611, 10105 | 21–25 | 3 | Haworthstraße (122 m) |
| Stadt | 11619, 12608 | 14–30 | 9 | De-la-Haye-Straße (88 m) |
| Stadt | 11628, 9251 | 20–24 | 3 | Islastraße (174 m) |
| Stadt | 11652, 12112 | 36–50 | 8 | Gervaiskai (147 m) |
| Stadt | 11661, 9855 | 19–23 | 3 | Haworthstraße (248 m) |
| Stadt | 11689, 9843 | 36–44 | 5 | Haworthstraße (275 m) |
| Stadt | 11813, 12027 | 93–123 | 16 | Aubry-Ring (34 m) |
| Stadt | 11815, 12633 | 1–25 | 13 | Lagerhausstraße (135 m) |
| Stadt | 11821, 12854 | 14–20 | 4 | Thibodeaustraße (62 m) |
| Stadt | 11834, 11129 | 2–8 | 4 | Rhiannonplatz (250 m) |
| Stadt | 11847, 10840 | 2–6 | 3 | Rhiannonplatz (72 m) |
| Stadt | 11850, 8969 | 9–17 | 5 | Islastraße (314 m) |
| Stadt | 11850, 12790 | 22–30 | 5 | Thibodeaustraße (87 m) |
| Stadt | 11880, 12040 | 65–87 | 12 | Idriskai (14 m) |
| Stadt | 11888, 12034 | 64–86 | 12 | Idriskai (4 m) |
| Stadt | 11928, 10737 | 5–11 | 4 | Rhiannonplatz (153 m) |
| Stadt | 11966, 12045 | 72–102 | 16 | Idriskai (77 m) |
| Stadt | 12004, 10168 | 4–10 | 4 | Mostynstraße (175 m) |
| Stadt | 12086, 10958 | 1–15 | 8 | Speicherufer (128 m) |
| Stadt | 12094, 11007 | 36–50 | 8 | Speicherufer (178 m) |
| Stadt | 12104, 10967 | 4–16 | 7 | Speicherufer (142 m) |
| Stadt | 12182, 10194 | 1–9 | 5 | Mostynstraße (35 m) |
| Stadt | 12257, 11248 | 1–5 | 3 | Ölsiedergasse (178 m) |
| Stadt | 12363, 10503 | 15–19 | 3 | Litumaraplatz (118 m) |
| Stadt | 12369, 12223 | 2–14 | 7 | Herluinstraße (342 m) |
| Stadt | 12416, 10613 | 9–13 | 3 | Iantumaragasse (110 m) |
| Stadt | 12642, 8958 | 2–10 | 5 | MacIlwraithstraße (287 m) |
| Stadt | 12645, 11710 | 1–13 | 7 | Rhiannonring (585 m) |
| Stadt | 12674, 11764 | 2–16 | 8 | Rhiannonring (643 m) |
| Stadt | 12985, 11045 | 4–8 | 3 | Rhiannonring (426 m) |
| Stadt | 13122, 12733 | 3–9 | 4 | Isabeaustraße (64 m) |
| Stadt | 13135, 12010 | 18–22 | 3 | Ó-Floinn-Straße (270 m) |
| Stadt | 13343, 11665 | 24–36 | 7 | Ó-Floinn-Straße (229 m) |
| Stadt | 13402, 10271 | 2–12 | 6 | Nualastraße (78 m) |
| Stadt | 13514, 9371 | 35–39 | 3 | Burgweg (122 m) |
| Stadt | 13637, 12574 | 40–46 | 4 | Bjarnasonweg (295 m) |
| Stadt | 13879, 11262 | 20–26 | 4 | Dónalsplatz (316 m) |

**Nachtrag 05.12.2026:** MacCorquodalestraße (die drei Straßen um das Schulzentrum, ca. 0,86 km, Nummern 1–51 ungerade, 41 = Jugendzentrum) und Netzgasse (südlich der weißen Kirche nach Westen, ca. 0,45 km) auf der Karte beschriftet und hier nachgetragen; Verlauf aus der Karte gemessen. Netzgasse: Zuordnung der Nummern 27–35 und 57–67 unsicher (Nachbarketten). Schulzentrum als Ganzes: Sveinssonstraße 7 (Nummer mitten auf dem Gelände).
