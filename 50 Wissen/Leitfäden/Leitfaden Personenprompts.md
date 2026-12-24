# Leitfaden Personenprompts

**Zweck dieses Dokuments:** festlegen, wie Bildprompts für die wiederkehrenden Figuren
eines Projekts aufgebaut werden, damit jede Figur bei jedem neuen Prompt exakt gleich
beschrieben wird — unabhängig davon, wer den Prompt schreibt oder wann er entsteht.

**Ziel:** Konsistenz über hunderte Prompts hinweg, ohne dass die Beschreibung driftet —
und zugleich klar unterscheidbare Figuren.

**Er setzt voraus:** Vollprofile mit vollständiger Körperbeschreibung (**Leitfaden
Vollprofil**, Kapitel II) und Kleiderschrank-Dokumente mit Frisuren und Inventar
(**Leitfaden Kleiderschrank**).

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Vollprofil der Figur, Kapitel II (Körperbeschreibung, veränderliche Merkmale); Kleiderschrank der Figur (Frisuren, Inventar) |
| **2 · Figur und Stücke bestimmen** | über ihre Kennungen aus der Weltdatenbank (`wer "<Name>"`, Kleiderschrank wie die Datenbank ihn führt; Abschnitt 11a) |
| **3 · Zusammensetzen** | die sechs Bausteine in fester Reihenfolge (Abschnitte 1 bis 7), auf Englisch (Abschnitt 8), Vorlage aus Abschnitt 10 |
| **4 · Prüfen** | Checkliste (Abschnitt 12), vor allem Sichtbarkeit und keine verstärkenden Adjektive |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude setzt zusammen** | jeden Prompt nach den Bausteinen; Szene und Licht |
| **Der Auftraggeber entscheidet** | jede Änderung an Körperbeschreibung, Tattoo-Motiven und -Positionen und festen Accessoires — sie läuft über das Profil (Kanon-Sperre, Abschnitt 9) |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt auch im Bild.

**Für Bildprompts heißt das:** helle, lebendige Szenen, gepflegte und erhaltene Orte,
Figuren, die etwas tun und dabei gut aussehen. **Sichtbeton kommt auch im Hintergrund
nicht vor.**

**Die Grenze:** Die Figur selbst wird **nicht** geschönt. Ihre Beschreibung bleibt exakt
die aus dem Profil (Baustein 1).

---

## 1 · Grundprinzip

**Ein Personenprompt besteht immer aus sechs Bausteinen, immer in dieser Reihenfolge:**

1. **Körperbeschreibung** — unveränderlich
2. **Frisur** — austauschbar, aus dem Frisurenkapitel des Kleiderschranks
3. **Sichtbare Details** — Tattoos, Piercings, zusätzlicher Schmuck, nur wenn tatsächlich
   sichtbar
4. **OUTFIT** — wörtlich aus dem Kleiderschrank-Dokument
5. **SCENE** — einmalig, dynamisch, an den Alltag der Figur gebunden
6. **Abschlusszeile** — Fotostil, Licht, Perspektive

**Die Bausteine 1 bis 3 bilden einen einzigen Fließtext** ohne Zwischenüberschriften.
**Baustein 4 und 5** stehen als eigene, mit `OUTFIT:` und `SCENE:` eingeleitete Absätze
darunter. **Baustein 6** schließt den Prompt ab.

---

## 2 · Baustein 1 · Körperbeschreibung

**Quelle: die vollständige Körperbeschreibung im Vollprofil der Figur**, Kapitel II. Das
Profil ist die **einzige** Quelle — es gibt keine präzisierte Zwischenfassung. Wird eine
Beschreibung genauer gefasst, wird das Profil selbst aktualisiert, nicht ein zusätzliches
Dokument danebengelegt.

**Regel: Der Absatz wird wortwörtlich und unverändert in jeden Prompt derselben Figur
übernommen** — nur ins Englische übersetzt, ohne Kürzung oder Umformulierung. Er ist
unantastbar, bis eine Korrektur am Profil bestätigt und dort eingepflegt ist; danach wird
die Änderung rückwirkend in alle bestehenden Prompts übertragen.

### Veränderliche Merkmale

**Was im Profil als veränderlich markiert ist — Haarlänge, Bart, Bräune, Gewicht,
Fingernägel —, wird der Szene angepasst:** Jahreszeit, Zeitpunkt in der Geschichte,
Anlass.

**Es bleibt an seiner Stelle in der Reihenfolge** und wird so knapp umformuliert, wie es
der Zustand verlangt. **Alle übrigen Merkmale bleiben wortwörtlich.**

### Warum immer die vollständige Beschreibung

**Ein Bildgenerator füllt jede Lücke mit dem statistisch wahrscheinlichsten Ergebnis** —
meist einem Durchschnittsgesicht, einer Durchschnittsfigur. Wird die Beschreibung
zusammengefasst oder auf griffige Adjektive reduziert, verschwinden genau die Details,
die eine Figur von einer anderen unterscheiden: Volumenverteilung, Lage einzelner
Leberflecken, Kieferlinie, das Verhältnis von Ober- zu Unterkörper.

**Bei mehreren Figuren zeigt sich das besonders deutlich:** Ohne vollständige
Beschreibung nähern sich unterschiedliche Personen im Bild zunehmend an, weil der
Generator auf ähnliche, antrainierte Muster zurückfällt.

**Der Zweck ist Wiedererkennbarkeit und Vielfalt zugleich.** Daraus folgen drei feste
Regeln:

- **Die vollständige Beschreibung steht immer im Prompt** — unabhängig davon, was das
  Outfit zeigt. Die Sichtbarkeitsregel aus Baustein 3 gilt nur für zusätzliche Details.
- **Die Reihenfolge wird nie verändert**, um ein Merkmal weiter nach vorn zu rücken.
- **Einzelne Sätze werden nie aus stilistischen Gründen gekürzt**, auch nicht, wenn der
  Prompt dadurch lesbarer würde.

### Feste Reihenfolge innerhalb des Absatzes

1. Alter, Körpergröße, Grundsilhouette
2. Schultern und Hals
3. Brust — Form, Volumenverteilung, Unterbrustkontur, Symmetrie, Brustkorb
4. Taille — Breite, Übergang zum Becken
5. Bauch — Ober- und Unterbauch, Haltungsabhängigkeit
6. Becken, Hüfte, Gesäß — Volumen, Projektion, Außenlinie
7. Oberschenkel, Knie, Unterschenkel, Waden
8. Arme, Hände, Armbanduhr — fester Bestandteil, immer erwähnt, wenn die Figur eine trägt
9. Haut — Ton, Textur, Leberflecken mit Lage
10. Gesicht — Form, Wangen, Kiefer, Kinn, Leberflecken im Gesicht
11. Augen — Farbe, Größe, Irisstruktur —, Augenbrauen, Nase, Mund
12. Brille — falls Teil der Figur
13. Haarfarbe, -struktur, -dichte — keine Frisur, die folgt als eigener Baustein

**Warum diese Reihenfolge feststeht:** Bildgeneratoren gewichten frühe Wörter stärker.
Körperbau vor Gesicht vor Haar entspricht der Priorität beim Beschreiben — Silhouette
zuerst, Details zuletzt — und hält alle Prompts einer Figur vergleichbar.

### Übertreibungen vermeiden, ohne Proportionen zu verändern

**Maße, Proportionen und Volumenverteilungen bleiben exakt wie beschrieben.** Vermieden
wird nur eine verstärkende Wortwahl, die über die Quelle hinausgeht.

- **Vermeiden:** „extremely", „massive", „enormous", „gigantic", „impossibly",
  „exaggeratedly", „overly", „excessively" — Generatoren überinterpretieren sie und blähen
  Proportionen zusätzlich auf.
- **Verwenden:** die nüchternen Adjektive der Quelle — „full", „heavy", „voluminous",
  „pronounced", „broad", „soft", „rounded".
- **Maße bleiben Fakten:** „185 cm", „deutlich breiter als die Taille" werden unverändert
  übernommen.
- **Im Zweifel** das Wort, das der deutschen Ausgangsformulierung am nächsten kommt, nicht
  das stärkste englische Synonym.

---

## 3 · Baustein 2 · Frisur

**Immer ein eigener, einzelner Satz direkt nach Haarfarbe und -struktur:**

> „Her hair is a low, loose ponytail, the crown combed smooth and lightly teased at the
> root for volume, the length falling in a soft wave."

**Quelle: das Frisurenkapitel im Kleiderschrank-Dokument.** Jede katalogisierte Frisur hat
eine feste englische Formulierung, die wortgleich wiederverwendet wird.

**Regel für Prompt-Sets:** Innerhalb eines zusammenhängenden Sets kommt jede katalogisierte
Frisur mindestens einmal vor. Mehrfachverwendung ist erlaubt, wenn es mehr Prompts als
Frisuren gibt.

---

## 4 · Baustein 3 · Sichtbare Details

**Kernregel: Ein Detail wird nur beschrieben, wenn es unter den gegebenen Bedingungen —
Perspektive, Outfit und Haltung — tatsächlich sichtbar wäre.** Alles andere wird ersatzlos
weggelassen.

**Was von Kleidung verdeckt ist, kommt im Prompt nicht vor — in keiner Form.** Kein
„beneath the sleeve", kein „hidden under", kein „partly covered". Ein Tattoo unter dem
Ärmel oder ein Piercing unter dem Bund steht nicht verborgen im Prompt, sondern gar
nicht. **Jede Erwähnung lädt den Generator ein, es sichtbar zu machen.**

**Prüffragen vor jedem Prompt:**
- **Perspektive:** Ein Tattoo auf dem Schulterblatt ist in der Vorderansicht nie sichtbar.
- **Ärmel und Ausschnitt:** Ein Oberarm-Tattoo ist bei ärmellosen Trägern sichtbar, bei
  weiten Puffärmeln nicht.
- **Bedeckung:** Ein Fußkettchen ist in Overknee-Stiefeln unsichtbar. Ein
  Bauchnabelpiercing taucht in keinem Prompt auf, wenn kein Outfit die Bauchmitte freilegt
  — das ist korrekt.
- **Im Zweifel weglassen.** Ein nicht erwähntes Detail fällt nicht auf, ein falsch
  platziertes schon.

**Diese Details stehen als kurze Zusatzsätze** am Ende des Fließtexts, damit sie je Prompt
unabhängig ein- und ausgeblendet werden können.

---

## 5 · Baustein 4 · OUTFIT

**Eingeleitet mit `OUTFIT:` auf eigener Zeile.**

**Quelle: der Wortlaut aus dem Inventar des Kleiderschrank-Dokuments** — Farbe, Schnitt,
Ausschnitt, Ärmel, Material, charakteristische Details werden möglichst unverändert
übernommen und nur übersetzt.

- **Keine Marken und Logos**, auch wenn das Inventar einen vermuteten Markennamen nennt.
- **Mehrteilige Outfits in einem zusammenhängenden Satz.**
- **Schuhe und sichtbarer Schmuck** gehören hierher, wenn sie für die Szene relevant sind.

---

## 6 · Baustein 5 · SCENE

**Eingeleitet mit `SCENE:` auf eigener Zeile.**

- **Immer aktiv, nie davorstehend.** Die Figur tut etwas — arbeitet, trägt, gießt, näht,
  reicht etwas weiter, kniet, sitzt, greift nach etwas.
- **Es darf nicht wie ein Foto wirken.** Kein Posieren, kein Blick in die Kamera. Die
  Figur ist in ihre Handlung vertieft — schaut auf ein Objekt, zur Seite, auf ihr
  Gegenüber.
- **Haltung und Blick sind dynamisch.** Knien, auf dem Boden sitzen, auf einem Stuhl,
  auf der Treppe, an etwas gelehnt, gebeugt, in Bewegung — mitten in einer Bewegung, nicht
  an ihrem Ende.
- **Immer an den Alltag der Figur gebunden.** Beruf, Wohnort und bekannte Orte aus den
  Projektunterlagen liefern den Rahmen.
- **Jede Szene kommt innerhalb eines Sets nur einmal vor.** Ort, Tätigkeit und Haltung
  dürfen sich nicht mit einer bereits verwendeten decken.
- **Haltung variieren** — über ein Set hinweg bewusst zwischen Stehen, Sitzen, Knien,
  Boden, Stuhl und Bewegung wechseln, nicht nur zwischen Orten.
- **Uhrzeit und Licht** müssen nicht in die Szene; meist reicht die Abschlusszeile.

---

## 7 · Baustein 6 · Abschlusszeile

**Fester Satzbau, angepasst an Licht und Bewegung:**

> „Photorealistic full-body front view photograph, [Lichtbeschreibung], candid and in
> motion / candid and relaxed, sharp focus, editorial lifestyle photography, full body
> visible from head to feet."

**„Full-body front view" und „full body visible from head to feet" sichern die
Sichtbarkeit der ganzen Person, von den Füßen bis zu den Haaren** — sie legen nicht die
Pose fest. Die Figur darf knien, sitzen oder sich wegdrehen; im Bild ist sie trotzdem
vollständig zu sehen.

**Bei Porträts entsprechend angepasst** — „close-up head-and-shoulders portrait … head and
shoulders visible".

**Lichtbeschreibung variieren**, passend zu Tages- und Jahreszeit: morgendliches Licht,
Golden Hour, bedecktes Tageslicht, warmes Lampenlicht, kühles Morgenlicht am Fenster.

---

## 8 · Sprache und Perspektive

- **Alle Bildprompts werden auf Englisch geschrieben**, unabhängig von der Sprache der
  übrigen Dokumente.
- **Die Perspektive wird immer genannt** und zieht sich durch den ganzen Prompt: Baustein 1
  beginnt mit „Full-body front view …" oder „close-up … portrait", Baustein 6 wiederholt
  sie. Wechselt die Perspektive, wird Baustein 1 entsprechend eingeleitet; der Inhalt
  bleibt in derselben Reihenfolge.

---

## 9 · Sonderregeln

- **Motorrad-, Rad- oder Reitkleidung:** grundsätzlich ohne Helm.
- **Keine realen, öffentlich bekannten Personen** als Vorbild oder Vergleich.
- **Keine Markenlogos oder -namen.**
- **Kanon-Sperre:** Körperbeschreibung, Tattoo-Motive und -Positionen sowie feste
  Accessoires gelten als bestätigter Kanon. Änderungen laufen über das Profil, nicht über
  einzelne Prompts.
- **Nebenfiguren** bekommen selten Prompts. **Wenn doch, dient die Beschreibung, die sie
  haben**, als Baustein 1 — aus Kurzprofil oder Personenband, in derselben Reihenfolge,
  soweit vorhanden.

---

## 10 · Vorlage

```
[KÖRPERBESCHREIBUNG — wortwörtlich, veränderliche Merkmale der Szene angepasst]
[FRISUR-SATZ]
[SICHTBARE DETAILS — nur wenn zutreffend]

OUTFIT: [vollständige Outfit-Beschreibung]

SCENE: [einmalige, aktive Szene]

[ABSCHLUSSZEILE]
```

---

## 11 · Beispielprompt

**Vollständig ausformuliert, Ganzkörperbild, Szene am Marktstand:**

> Full-body front view photorealistic photograph of a 25-year-old woman, 185 cm tall,
> tall and long-limbed with a softly rounded build throughout — the silhouette lives off
> the contrast between a comparatively narrower upper torso, a clearly defined waist, and
> noticeably more voluminous middle and lower body regions. Broad, softly rounded
> shoulders with no visible muscle definition; a relatively long, softly contoured neck. A
> full, heavy, softly rounded bust with an elongated, downward-weighted shape rather than a
> compact, high-sitting one; most of its volume in the middle and lower part of each
> breast; the breasts sit relatively close together and extend noticeably beyond the sides
> of the ribcage, with a pronounced underbust contour; a broad, proportionally long
> ribcage. A waist that is clearly the narrowest part of the torso, soft rather than
> sharply cinched, flowing continuously into the pelvis. A softly contoured stomach:
> comparatively flat upper abdomen when upright, with a somewhat stronger natural curve in
> the lower abdomen. A pelvis distinctly broader than the waist, with round, pronounced
> hips; a very voluminous, broad-based, softly rounded seat with a clear backward
> projection, its fullness extending sideways over the hips so that an almost continuous
> soft outer line runs from waist over hip to upper thigh. Long, strong, evenly soft
> thighs with their volume concentrated in the upper and middle section, tapering
> gradually towards soft, not-bony knees; comparatively slimmer lower legs with a natural
> roundness and no pronounced muscle definition, calves even rather than muscular. Arms
> long for her height, with softly rounded upper arms, noticeably slimmer forearms and
> wrists, and long-proportioned hands; a metal wristwatch. Fair skin with a natural, not
> perfectly even texture and scattered small moles across arms, shoulders, back and torso.
> Her face is oval to slightly round with soft, gently contoured features; softly rounded
> cheeks, a soft jawline, a small rounded chin, several small moles across the cheeks.
> Relatively large, light blue to grey-blue eyes with visible iris structure,
> medium-width naturally shaped eyebrows, a narrow straight nose, a softly contoured mouth
> with medium-full lips. Distinctive thin-rimmed glasses with a slightly rounded
> rectangular frame. Medium-to-dark brown hair with warm chestnut and reddish-brown tones,
> thick and voluminous. Her hair is a high ponytail, the sides braided into loose,
> cornrow-like twists, the length falling in large, loose waves. A fine-line black floral
> tattoo of trailing blossoms and grasses with scattered star motifs is visible along the
> outer side of her left upper arm.
>
> OUTFIT: A wine-red dress with a small multicoloured floral print, a bardot neckline
> with short sleeves, a fitted bodice, and a wide, swinging petticoat skirt in 1950s
> style.
>
> SCENE: Standing behind her market stall on a Saturday morning, handing a wrapped
> bouquet across the table to a customer, other bunches of flowers arranged in buckets
> beside her.
>
> Photorealistic full-body front view photograph, bright midday sunlight, candid and in
> motion, sharp focus, editorial lifestyle photography, full body visible from head to
> feet.

**Zu beachten:** „full, heavy, softly rounded", „voluminous, broad-based" und
„pronounced" beschreiben exakt dieselben Proportionen wie die Quelle — nichts verstärkt,
nichts abgeschwächt. Kein einziges steigerndes Adjektiv kommt vor.

## 11a · In der Weltdatenbank

**Prompts liest die Weltdatenbank nicht; ihre Grundlagen kommen aus ihr.** Die Figur wird
über ihre Kennung bestimmt, die Körperbeschreibung aus Kapitel II ihres Vollprofils, das
Outfit aus den Stücken ihres Kleiderschranks mit Kennung und Titel, so wie die Datenbank
sie führt. So beschreibt jeder Prompt dieselben Stücke, die auch in den Szenen stehen.

---

## 12 · Checkliste vor Auslieferung

- [ ] Körperbeschreibung aus dem aktuellen Vollprofil, unverändert übernommen?
- [ ] Vollständig — keine Kürzung, keine Umsortierung, keine weggelassene Region?
- [ ] Veränderliche Merkmale der Szene angepasst, alle anderen wortwörtlich?
- [ ] Keine verstärkenden Adjektive, Maße und Proportionen unverändert?
- [ ] Frisur katalogisiert und wortgleich?
- [ ] Jedes Detail bei dieser Perspektive, diesem Outfit und dieser Haltung tatsächlich sichtbar?
- [ ] Kein verdecktes Tattoo, Piercing oder Schmuckstück erwähnt — auch nicht als verborgen?
- [ ] OUTFIT im Wortlaut des Inventars?
- [ ] Sind Figur und Stücke über ihre Kennungen aus der Datenbank bestimmt?
- [ ] Keine Markennamen oder Logos?
- [ ] SCENE aktiv, an den Alltag gebunden, im Set einmalig?
- [ ] Haltung und Blick dynamisch, kein Posieren, kein Blick in die Kamera?
- [ ] Perspektive am Anfang und Ende gleich?
- [ ] Abschlusszeile mit Licht und Bewegungszustand?
- [ ] Vollständig auf Englisch?

---

## Fertig *(Entwurf)*

Ein Prompt ist fertig, wenn er alle sechs Bausteine in fester Reihenfolge hat, nur
Sichtbares nennt und die Checkliste ganz erfüllt.
