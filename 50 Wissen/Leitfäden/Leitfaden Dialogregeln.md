# Leitfaden Dialogregeln

**Zweck dieses Dokuments:** festlegen, wie Figuren sprechen und schreiben — Dialekt,
Anrede, Stimme, Fachsprache, Gesprächsführung und wie all das im Text dargestellt wird.

**Er regelt nicht:** Perspektive, Erzählzeit, Kapitelaufbau und Zeitführung (**Leitfaden
Storytelling**), was zwischen Figuren besteht (**Beziehungsnetze**), und die Stimme einer
einzelnen Figur (**Vollprofil**, Kasten am Ende von Kapitel XV).

**Die Werte eines Projekts** — Sprachvarianten, Referenzsatz-Varianten, Anredetabelle,
Fachdomänen, öffentliche Medien — stehen im **Projektblatt Dialog** der jeweiligen Welt.

**Die Dialogregeln einer Welt formuliert Claude für sich selbst:** Sie sind Arbeitsregeln
für Claude und stehen in der Form, die Claude am schnellsten und sichersten verarbeitet —
dicht, als Regelliste, in jedem Satzbau und jeder Struktur. Inhalt und Kapitelüberschriften
bleiben, weil andere Dokumente auf sie verweisen.

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Einmal je Projekt** | Teil A festlegen und ins Projektblatt Dialog: Referenzsatz und Varianten, Sprachvarianten, Anredetabelle, Fachdomänen, öffentliche Medien; Stimmenkasten in jedem Vollprofil, Stimmenbuch (Checkliste „Einmal je Projekt“) |
| **2 · Vor jedem Dialog** | Stimme der Figur aus Vollprofil XV oder Stimmenbuch (`python3 weltdb.py alltag "<Name>" XV`); wer sich duzt und welche Spitznamen gelten (`wer "<Name>"`); was die Figur wissen kann (`weiss "<Name>"`, B1) |
| **3 · Schreiben** | Teil B Regel für Regel; Darstellung nach B7 |
| **4 · Prüfen** | Faktenabgleich (läuft in `kapitel_pruefen.py`) ohne offenen Befund zu Markern, Spitznamen, Anrede und Wissen; Checkliste „Je Szene“ |
| **5 · Nachtragen** | neue Spitznamen, Ortsbezeichnungen, Gags und Nachrichten dort, wo die Datenbank sie liest (B9) |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Referenzsatz-Varianten, Sprachmuster, Einträge im Stimmenbuch, neue Spitznamen und Gags |
| **Der Autor entscheidet** | Teil A eines Projekts; jede Änderung am Stimmenkasten eines Vollprofils |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt in jedem Kapitel und jedem Satz.

**Für Dialoge heißt das:** Die Leute reden freundlich miteinander, auch wenn sie sich
necken. Dialekt ist Farbe, nicht Makel. Wer etwas kann, redet sicher darüber. Streit
gibt es — aber der Ton bleibt menschlich.

---

# Teil A · Grundsatzentscheidungen

*Einmal je Projekt treffen; die Werte ins Projektblatt.*

## A1 · Perspektive und Erzählzeit

**Stehen im Leitfaden Storytelling, Abschnitt B1.** Für den Dialog folgt daraus:
Gedanken sind die Ausnahme und werden kursiv in Klammern gesetzt (B7).

---

## A2 · Regionalfärbung — das Referenzsatz-System

**Verschriftlichung: phonetisch.** Nicht angedeutet, nicht in Klammern erklärt — so
geschrieben, wie es klingt.

**Ein Referenzsatz gilt für alle Figuren des Projekts.** Jede Hauptfigur bekommt ihre
Variante, mit Angabe, was verändert ist:

| Figur | Variante | Was verändert ist |
|---|---|---|
| Figur A | „Ich weiß nicht, ob wir das heute noch schaffen." | nichts — Hochsprache |
| Figur B | „Ich weiß nich, ob wir dat heute noch schaffen." | Verbendung, Artikel |

**So sieht man auf einen Blick, wer wie klingt**, und kann jeden Dialogsatz dagegen
halten. Die Tabelle steht im Projektblatt, die Variante zusätzlich im Stimmenkasten
jedes Vollprofils.

**Die Sprachvarianten der Welt** — Hochsprache, Dialekte, Nachbarsprachen, historische
Einsprengsel — werden je Projekt mit Verbreitung und Darstellung im Text festgelegt.

**Nebenfiguren dürfen breiter sprechen als Hauptfiguren.** Wer nur in einer Szene
vorkommt, darf einen ganzen Dialektsatz sagen; Hauptfiguren bleiben bei ihren Markern.

> **Dialektmarker ersetzen Wörter — sie verdrehen keine Satzstellung.**
>
> „nich" statt „nicht", „dat" statt „das". Aus „ob du rechnen kannst" wird nicht „ob du
> kannst rechnen".

### A2a · Grammatikprüfung jedes Dialogsatzes

**Jeder Dialogsatz wird geprüft, ob er grammatikalisch steht und inhaltlich Sinn
ergibt.** Das gilt auch für den Erzähltext.

| Fehlertyp | Beispiel |
|---|---|
| **verdrehte Satzstellung** | „ob du kannst rechnen" |
| **Tempusbruch** | „Die Luft ist kühl und roch nach nichts" — Präteritum im Präsenstext |
| **unsinniger Bildbruch** | „als die ersten sechs Uhr durchs Fenster fallen" |
| **Sachfehler im Nebensatz** | eine Stadt an den falschen Fluss gelegt |

---

## A3 · Anrede — an Nähe gebunden, nicht an Kategorie

**Du oder Sie folgt der Nähe zwischen zwei Menschen**, nicht ihrem Rang oder Amt.

**Dieselbe Nebenfigur kann von zwei Hauptfiguren unterschiedlich angeredet werden**,
wenn sie unterschiedlich nah dran sind. Das ist kein Fehler, sondern der Zweck der Regel.

**Die Anredetabelle der Welt** — wer wen wie anredet, in Gruppen, Organisationen, Familien,
im Amt — steht im Projektblatt.

---

## A4 · Figurenstimme

**Jede Hauptfigur hat ihre Stimme im Vollprofil**, im Kasten am Ende von Kapitel XV:
Sprachmuster, Referenzsatz-Variante, Beispielsätze, schriftliche Nachrichten.

**Vor jedem Dialog die Prüffrage:** *Könnte das nur diese eine Person sagen?* Wenn nein —
Stimmenbuch oder Profil aufschlagen.

**Sprachmarker wandern nicht zwischen Figuren.** Ein Wort, eine Floskel, ein Tick gehört
einer Figur allein. Niemand antwortet ihr damit, keine andere benutzt ihn.

### Das Stimmenbuch

**Die Kompaktfassung der Stimmen aller Hauptfiguren für den Story-Chat**, damit nicht
jedes Profil einzeln durchsucht werden muss.

**Das Vollprofil führt, das Stimmenbuch spiegelt.** Ändert sich der Kasten im Profil,
läuft das Stimmenbuch mit.

**Je Figur:** Kerndaten als kleine Tabelle · Sprachmuster · Referenzsatz-Variante ·
Beispielsätze mit Situation · schriftliche Nachrichten. **Am Ende:** Anrede untereinander
und Verweis auf die Profile.

**Wiederkehrende Nebenfiguren**, die oft sprechen, dürfen einen eigenen Eintrag bekommen
— kürzer, aus ihrem Kurzprofil.

---

# Teil B · Laufende Prüfregeln

*Bei jeder Szene anwenden.*

## B1 · Wer was wissen kann

**Eine Figur spricht nie über etwas, bei dem sie nicht war, ohne plausible Quelle.**

> **Formel:** War sie dabei? Wenn nicht — wurde es ihr erzählt, hat sie es
> mitbekommen, ist es plausibel öffentliches Wissen? Kann keine Frage mit Ja beantwortet
> werden, weiß sie nichts davon.

**Öffentliches Wissen ist, was in den Medien der Welt lief.** Welche das sind, steht im
Projektblatt. **Was im eigenen Ort passiert, weiß man; was im Nachbarort passiert,
erfährt man über jemanden.**

---

## B2 · Keine Erklärung für die Leserschaft

**Figuren erklären sich nichts, was beide längst wissen.** Kollegen erklären einander
keine Fahrzeugkennungen, Nachbarn keine Ortsgeschichte, Familienmitglieder keine
Verwandtschaft.

---

## B3 · Subtext statt Aussprechen

**Was im Beziehungsnetz als unausgesprochen gilt, bleibt es auch im Dialog.**

---

## B4 · Fachsprache

**Der Umgangston bleibt locker, die Fachbegriffe sind korrekt.**

**Fachlich mitreden kann nur, wer die Domäne hat** — durch Beruf, Ausbildung oder
Ehrenamt. **Wer keine hat, kennt Begriffe aus dem Umfeld, benutzt sie aber nicht
selbstverständlich und ordnet sie nicht ein.** Wer keinen Dienst macht, kennt keine
Kennungen.

**Wer dieselbe Domäne anderswo ausübt, redet auf Augenhöhe mit** — über seine eigene
Organisation. Typbezeichnungen sind überregional gleich, Aufbauten und Abläufe im Detail
nicht.

**Die Hierarchie ist nicht starr:** Erfahrene handeln oft ohne ausdrückliche Anweisung.

**Welche Figur welche Domäne hat und welche Domänen es in der Welt gibt**, steht im
Projektblatt. **Das Fachliche selbst steht im Fachleitfaden.**

---

## B5 · Rhythmus und Gesprächsführung

**Gespräche fühlen sich natürlich und realistisch an.** Das ist die Grundregel, der alles
andere untergeordnet ist — auch die Eindeutigkeit.

**Natürliche Satzlängen.** Wer davon abweicht, tut es sichtbar und begründet — die eine
antwortet knapper als alle anderen, der andere redet länger, wenn es technisch wird.

**Redebegleitsätze nur, wenn nötig.** Bei zwei Personen fast nie, bei mehr häufiger —
**nie so, dass es den Lesefluss stört.** Lieber eine Zeile ohne Zuordnung als jede
Replik mit „sagt sie" beschwert.

---

## B6 · Schriftliche Kommunikation

**Eine eigene Stilebene, getrennt vom gesprochenen Dialog.** Wer Dialekt spricht,
schreibt deshalb nicht im Dialekt.

**Nachrichten werden geschrieben, wie sie getippt werden** — Emojis, Satzzeichen,
Kleinschreibung, Nachrichten in Raten, ein Link ohne Kommentar. **Nicht geglättet, nicht
zusammengefasst.**

**Wie die Einzelnen schreiben, steht im Stimmenkasten** der Profile und im Stimmenbuch;
**was in welcher Gruppe geschrieben wird**, im privaten Beziehungsnetz.

---

## B7 · Darstellung im Text

| Element | Form | Beispiel |
|---|---|---|
| **Dialog** | deutsche Anführungszeichen | „Reihenfolge ist richtig." |
| **Funk** | kursiv und eingerückt, **Funkanrede am Anfang** | > *Angriffstrupp für Einsatzleitung — Feuer aus im ersten OG.* |
| **Gedanken** | kursiv in Klammern | *(Das wird heute nichts mehr.)* |
| **Nachrichten** | kursiv, wie getippt | *Prüfe das gleich, meld mich in 20 Min.* |
| **Ortsüberschrift** | kursiv | *Ort · 6:00 Uhr* |
| **Uhrzeit-Vermerk** | kursiv | *7:12 Uhr.* |

**Funk erkennt man an der Anrede.** Sie steht am Anfang, unabhängig vom Ton — dadurch ist
ohne Erklärung klar, dass es Funk ist. Ablauf, Buchstabiertafel und Vorrangstufen stehen
im Fachleitfaden.

---

## B8 · Running Gags

**Kein Zufallsprodukt.** Die etablierten stehen im privaten Beziehungsnetz — mit Ursprung,
Beteiligten und Formeln. **Neue werden dort nachgetragen**, nicht nur im Kapitel belassen.

---

## B9 · In der Weltdatenbank

**Was die Weltdatenbank für Dialoge führt** (Leitfaden Worldbuilding, Abschnitt 3a); der
Faktenabgleich prüft jede Szene dagegen. Die Formen sind verbindlich.

| Gegenstand | Wo und wie | Prüfung |
|---|---|---|
| **Referenzsatz und Marker** | Varianten im Projektblatt Dialog der Welt; je Hauptfigur in Kapitel XV des Vollprofils die Stichworte „Referenzsatz“ (Satz nach `—`) und „Sprachmuster“ (Leitfaden Vollprofil, 18a); die Marker der Regionalfärbung stehen als Liste im Projektblatt, die Datenbank übernimmt sie | Marker im Mund einer Figur, die sie nicht spricht |
| **Anrede und Spitznamen** | Spitznamen im privaten Netz (Leitfaden Privates Netz, 8a), wer sich duzt, folgt aus Netz, Familie und gemeinsamer Organisation | Spitzname im falschen Mund, „Sie“ unter Leuten, die sich duzen |
| **Ortsbezeichnungen** | Tabelle im Projektblatt Dialog: erste Spalte der Ort als Link, zweite der Name fett mit Artikel (`**der Acker**`) | Ortsnamen im Gespräch werden dem Ort zugeordnet |
| **Wer was wissen kann** | aus Chronik und Nachrichtenprotokoll: wer dabei war, wer eine Nachricht bekam (B1) | Wissen, das eine Figur zu der Zeit noch nicht haben kann |
| **Schriftliche Kommunikation** | jede Nachricht im Nachrichtenprotokoll mit Absender, Empfänger und Uhrzeit (B6) | Nachrichten, die zu Zeit und Ort der Figuren nicht passen |
| **Running Gags** | in den Netzen im Kapitel der Späße (B8) | wann ein Gag zuletzt vorkam |
| **Fachsprache** | Funkrufnamen, Dienstgrade und Fahrzeugtypen wie in Fuhrparkdokument und Organisationsband (B4) | Zuordnung im Funkverkehr |

---

## C · Checklisten

### Einmal je Projekt

- [ ] Referenzsatz festgelegt, Varianten aller Hauptfiguren im Projektblatt?
- [ ] Sprachvarianten der Welt mit Darstellung im Text festgelegt?
- [ ] Anredetabelle im Projektblatt?
- [ ] Fachdomänen und wer sie hat im Projektblatt?
- [ ] Öffentliche Medien im Projektblatt?
- [ ] Stimmenkasten in jedem Vollprofil, Stimmenbuch angelegt?

### Je Szene

- [ ] Weiß jede Figur nur, was sie wissen kann?
- [ ] Keine Erklärung von beiderseits Bekanntem?
- [ ] Unausgesprochenes bleibt unausgesprochen?
- [ ] Redet nur fachlich mit, wer die Domäne hat?
- [ ] Ton locker, Begriff korrekt?
- [ ] Dialekt phonetisch, Hauptfiguren nur mit ihren Markern?
- [ ] Dialektmarker nur als Wortersatz — Satzstellung unverändert?
- [ ] Jeder Dialogsatz grammatikalisch geprüft, auch auf Tempus?
- [ ] Könnte jede Zeile nur diese eine Figur sagen?
- [ ] Sprachmarker bei der Figur geblieben, der sie gehören?
- [ ] Anrede nach Nähe geprüft?
- [ ] Redebegleitsätze nur, wo nötig?
- [ ] Funk kursiv eingerückt mit Anrede, Gedanken kursiv in Klammern?
- [ ] Nachrichten wie getippt, im eigenen Stil?
- [ ] Neue Running Gags ins Beziehungsnetz nachgetragen?
- [ ] Stehen neue Spitznamen, Ortsbezeichnungen, Gags und Nachrichten dort, wo die Datenbank sie liest (B9)?

---

## Fertig *(Entwurf)*

Ein Dialog ist fertig, wenn jede Zeile nur diese eine Figur sagen könnte, der
Faktenabgleich nichts Offenes meldet und die Checkliste „Je Szene“ ganz erfüllt ist.
