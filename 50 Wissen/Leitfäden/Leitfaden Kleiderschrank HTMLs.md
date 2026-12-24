# Leitfaden Kleiderschrank-HTMLs

*Vom Kleiderschrank-Dokument zur fertigen Prompt-Sammlung mit Kopierfunktion*

Dieser Leitfaden beschreibt den Arbeitsablauf, um aus dem Kleiderschrank-Dokument einer Figur eine interaktive HTML-Datei mit allen Outfit-Prompts zu erzeugen — mit Kopier-Buttons, im Design-System des jeweiligen Projekts, vollständig und ohne doppelte Kombinationen. Er baut auf dem „Leitfaden Personenprompts" auf; die dortigen Regeln gelten für jede einzelne Karte. Wie jener Leitfaden ist auch dieser projektunabhängig formuliert und auf jede Sammlung wiederkehrender Figuren anwendbar.

---

## 0 · Kurzablauf *(Entwurf)*

| Schritt | Was |
|---|---|
| **1 · Lesen** | diesen Leitfaden; Leitfaden Personenprompts (gilt für jede Karte); den Kleiderschrank der Figur und ihr Vollprofil, Kapitel II |
| **2 · Inventar holen** | Stücke mit Kennung und Titel aus dem Kleiderschrank, wie die Datenbank ihn führt (Abschnitt 9a) |
| **3 · Planen** | komplett und modular trennen, paaren, Kartenzahl rechnen, Szenen, Frisuren, Schmuck und Schuhe verteilen (Schritte 2 bis 6) |
| **4 · Bauen** | Prompts per Skript als `cards.json`, Seite im Design-System des Projekts mit eingebettetem JSON und Kopierfunktion (Schritte 7 und 8) |
| **5 · Abschließen** | Validierung (Schritt 9), dann ausliefern |

**Wer entscheidet** (Regelbuch, Abschnitte 1 und 3):

| Wer | Was |
|---|---|
| **Claude berichtigt selbst und nennt es** | offensichtliche Schreib- und Rechenfehler; verschiebt das weitere Dinge, vorher Bescheid geben |
| **Claude schlägt vor, als Entwurf** | Paarung, Szenen, Verteilung der Frisuren; das Design-System, wenn es noch keines gibt |
| **Der Auftraggeber entscheidet** | jede fehlende Kategorie, die neu entstehen soll (neue Kanon-Entscheidung); die Freigabe der Seite |

---

## Grundsatz · Die Welt ist besser als die Realität *(Entwurf)*

**Der Grundsatz mit seinen drei Grenzen und der Prüffrage steht im Leitfaden
Worldbuilding, Abschnitt „Grundsatz“.** Er gilt auch im Bild.

**Für die Prompt-Sammlung heißt das:** helle, lebendige Szenen an gepflegten Orten, Figuren
mitten in ihrem Alltag. **Die Figur selbst wird nicht geschönt** — ihre Beschreibung
bleibt exakt die aus dem Profil.

---

## 1 · Schritt 1 — Quelle einlesen

- Den Kleiderschrank der Figur öffnen (`Garderobe/Kleiderschrank <Vorname Nachname>.md`, Leitfaden Kleiderschrank) und vollständig auswerten, nicht nur überfliegen.

- Alle im Dokument tatsächlich vorhandenen Kategorien erfassen. Welche das sind, hängt vom jeweiligen Projekt und der Figur ab — typisch sind etwa Kleider, Oberteile, Hosen/Röcke, Schuhe, Accessoires, Tätowierungen, Frisuren und eine Farbpalette; je nach Setting können weitere hinzukommen (z. B. traditionelle Trachtenkleidung) oder wegfallen.

- Fehlende Kategorien nicht auffüllen. Existiert z. B. keine Sportkleidung im Inventar, wird kein Sport-Abschnitt erfunden — das wäre eine neue Kanon-Entscheidung, die zuerst mit der Projektleitung abgestimmt werden muss. Stattdessen wird die Lücke im Leitfaden-Hinweis am Ende der HTML transparent benannt.

## 2 · Schritt 2 — Inventar kategorisieren

Jedes Kleidungsstück in eine von zwei Gruppen einsortieren:

- **Komplette Outfits: **Kleider, Overalls/Jumpsuits, Trachten- oder Festtagskleidung u. Ä. — alles, was ohne weiteres Unterteil für sich allein steht. Diese ergeben je eine Karte.

- **Modulare Teile: **Oberteile (z. B. Tops, Bodys) und Unterteile (Hosen, ggf. Röcke). Diese müssen kombiniert werden.

## 3 · Schritt 3 — Paarungslogik für modulare Teile

- Anzahl Oberteile durch Anzahl Unterteile teilen.

- Geht es nicht glatt auf: Unterteile dürfen mehrfach verwendet werden — aber keine exakte Ober-/Unterteil-Kombination darf zweimal vorkommen. Jedes Oberteil wird genau einmal verplant; die Unterteile verteilen sich so gleichmäßig wie möglich darüber.

- Beispiel: 9 Oberteile (6 Tops + 3 Bodys) ÷ 3 Hosen = genau 3 Oberteile pro Hose, keine Kombination doppelt.

- Ergebnis dieses Schritts ist eine feste Zuordnungstabelle Oberteil → Unterteil, die vor dem Schreiben der Prompts steht.

## 4 · Schritt 4 — Kartenanzahl berechnen

Gesamtzahl Karten = Anzahl komplette Outfits + Anzahl modulare Oberteile (nicht Unterteile, da diese mehrfach auftauchen können).

Vor dem Weiterarbeiten kurz gegenrechnen: Jedes einzelne Kleidungsstück aus dem Inventar muss am Ende in genau einer Karte auftauchen (Ausnahme: Unterteile, die laut Schritt 3 mehrfach verwendet werden dürfen).

## 5 · Schritt 5 — Szenen entwickeln

Pro Karte eine Szene nach den Regeln aus dem Leitfaden Personenprompts, Baustein 5, zusätzlich für das gesamte Set:

- Keine Szene doppelt über alle Karten hinweg (nicht nur innerhalb einer Gruppe).

- Immer aktiv und an den Alltag gebunden — Beruf, bekannte Orte aus den Projektunterlagen, Tageszeit passend zum Outfit (z. B. Festtagskleidung → Fest/Feier, Arbeitskleidung → Laden/Werkstatt, private Oberteile/Bodys → Zuhause, abends).

- Pose dynamisch und alltagsnah wählen (Stehen, Sitzen, Gehen, Knien, Lehnen, in Bewegung) — die Perspektive bleibt dabei auf von vorne bis Dreiviertelansicht begrenzt, keine Seiten- oder Rückenansicht. Die Pose richtet sich nach der Szene, nicht umgekehrt.

- Blick geht nicht in die Kamera — die Figur ist in eine Handlung vertieft (schaut auf ein Objekt, zur Seite, im Gespräch, in Bewegung), damit die Szene nicht gestellt oder steif wirkt.

- **Es darf nicht wie ein Foto wirken.** Knien, auf dem Boden sitzen, auf einem Stuhl, gelehnt, gebeugt, mitten in einer Bewegung — Haltung und Blick sind dynamisch.

- Dezente Teilverdeckung durch natürliche Elemente der Szene (eigene Hand, Handtasche, gehaltenes Objekt) ist erlaubt und sogar erwünscht, solange kein Kleidungsstück dadurch als Ganzes unkenntlich wird. Faustregel: Schnitt und Gesamteindruck jedes Teils müssen erkennbar bleiben — eine Hand vor der Hüfte oder ein Taschengriff vor dem Rocksaum ist kein Problem, ein komplett verdecktes Oberteil schon.

- Keine zwei Karten mit identischer Pose-Perspektive-Kombination.

- Sonderregeln beachten (z. B. kein Helm bei Motorrad-/Rad-/ Reitkleidung), falls das Inventar entsprechende Stücke enthält.

## 6 · Schritt 6 — Frisuren, Schmuck und Schuhe verteilen

- **Frisuren: **Jede katalogisierte Frisur muss über das Set mindestens einmal vorkommen. Bei mehr Karten als Frisuren möglichst gleichmäßig wiederholen, nicht einzelne Frisuren bevorzugen.

- **Schuhe und Schmuck: **Es gibt keine Pflicht, dass jedes Paar Schuhe oder jedes Schmuckstück im Set vorkommt — anders als bei Kleidung (Schritt 2–4). Sie werden dort eingesetzt, wo sie zur Szene passen und laut Sichtbarkeitsprinzip (siehe Personenprompt-Leitfaden, Baustein 3) tatsächlich sichtbar wären. Kein Schmuckstück wird in eine Szene gezwungen, in der es nicht zu sehen wäre.

- **Tattoos und Piercings: **Pro Karte einzeln prüfen, ob Ärmel, Ausschnitt und Haltung sie zeigen würden. **Was verdeckt ist, kommt im Prompt nicht vor — auch nicht als verborgen erwähnt.**

## 7 · Schritt 7 — Prompt-Text je Karte zusammensetzen

Jede Karte bekommt einen vollständigen Prompt nach dem Aufbau aus dem Leitfaden Personenprompts (Basis-Körperbeschreibung + Frisur + sichtbare Details + OUTFIT + SCENE + Abschlusszeile). Die Basis-Körperbeschreibung ist bei allen Karten einer Figur identisch, nur Frisur, sichtbare Details, OUTFIT, SCENE und die Lichtbeschreibung in der Abschlusszeile ändern sich.

Praktisch: Diesen Schritt als kleines Python-Skript umsetzen (Basis-Text + Frisur-Wörterbuch + Karten-Liste mit Outfit/Szene/Frisur-ID), das am Ende eine cards.json erzeugt. Das verhindert Tippfehler und macht Änderungen an der Basis-Beschreibung an einer einzigen Stelle möglich.

## 8 · Schritt 8 — HTML-Struktur und Design

Farbpalette und Optik: immer das etablierte Design-System des jeweiligen Projekts verwenden, unabhängig von der einzelnen Figur — alle Kleiderschrank-HTMLs eines Projekts sollen optisch aus einem Guss wirken. Existiert noch keine solche Palette, wird sie einmalig festgelegt und ab dann für alle weiteren HTMLs desselben Projekts wiederverwendet, statt pro Datei neu zu entscheiden. Beispielhafter Aufbau einer solchen Palette (Feldstein-/Kalkstein-Töne):

| **Variable** | **Hex** | **Verwendung** |
| --- | --- | --- |
| --papier | #F6EFE1 | Seitenhintergrund |
| --papier2 | #F1E8D6 | Kartenhintergrund / Buttons |
| --tinte | #3B2F22 | Fließtext, Copy-Button |
| --kalk | #B08D57 | Akzent, aktive Zustände |
| --linie | #C4B49A | Trennlinien, Rahmen |

**Aufbau der Seite:**

- Kopfbereich mit Kicker-Zeile (Ort/Kontext), kursivem Titel, kurzer Erklärung.

- Sprungmarken-Leiste (sticky), eine Schaltfläche pro Gruppe (z. B. „Kleider", „Oberteile & Hosen", ggf. „Sportkleidung" — die tatsächlichen Gruppennamen richten sich nach der Kategorisierung aus Schritt 2).

- Je Gruppe: Überschrift, kurze Erklärung der Paarungslogik, dann die Karten.

- Jede Karte: Nummer, Titel (Inventarnummer + Bezeichnung), Button „Prompt kopieren", ausklappbarer Bereich „Prompt anzeigen" mit dem vollständigen Text.

- Abschließender Hinweis-Kasten für fehlende Kategorien (siehe Schritt 1) oder sonstige Einschränkungen.

**Technische Umsetzung:**

- Karten-Daten als JSON in eine JavaScript-Konstante einbetten (const CARDS = [...]) statt einzelne HTML-Blöcke von Hand zu schreiben — das schließt Escaping-Fehler bei Anführungszeichen/Sonderzeichen aus und hält die Datei wartbar.

- Kopierfunktion über navigator.clipboard.writeText, mit Fallback auf ein unsichtbares Textfeld + document.execCommand('copy') für Browser ohne Clipboard-API.

- Kein localStorage/sessionStorage verwenden — die Seite muss ohne gespeicherten Zustand funktionieren.

- Karten und Sprungmarken per JavaScript aus den JSON-Daten rendern, nicht statisch im HTML duplizieren.

## 9 · Schritt 9 — Validierung vor Auslieferung

Vor dem Ausliefern der Datei:

☐  Jedes Kleidungsstück aus dem Inventar kommt genau einmal vor (Unterteile ausgenommen, siehe Schritt 3)

☐  Keine Ober-/Unterteil-Kombination kommt zweimal vor

☐  Keine Szene kommt zweimal vor (gruppenübergreifend geprüft)

☐  Perspektive jeder Karte liegt zwischen von vorne und Dreiviertelansicht

☐  Keine Karte wirkt gestellt / blickt in die Kamera

☐  Dezente Verdeckungen (Hand, Tasche, Objekt) machen kein Kleidungsstück vollständig unkenntlich

☐  Jede Karte zeigt eine andere Pose-Perspektive-Kombination

☐  Jede katalogisierte Frisur kommt mindestens einmal vor

☐  Kein Schmuck-/Tattoo-Detail in einer Szene, in der es laut Outfit/Perspektive nicht sichtbar wäre

☐  Fehlende Inventar-Kategorien sind im Hinweis-Kasten benannt, nicht stillschweigend erfunden

☐  Eingebettetes JSON lässt sich fehlerfrei parsen (python3 -c "import json,re; ..." oder gleichwertige Prüfung vor Auslieferung)

☐  Kopier-Button funktioniert für jede Karte einzeln getestet (mindestens stichprobenartig)

☐  Seite folgt der etablierten Projekt-Farbpalette und dem bestehenden Layout-Muster

---

## 9a · In der Weltdatenbank

**Die Seite liest die Weltdatenbank nicht; ihr Inventar kommt aus ihr.** Komplette und
modulare Stücke werden mit Kennung und Titel aus dem Kleiderschrank der Figur genommen,
wie die Datenbank ihn führt (Leitfaden Kleiderschrank, 6a), damit Karten, Prompts und
Szenen dieselben Stücke meinen.

---

## 10 · Ablaufübersicht (Kurzfassung)

1. Kleiderschrank der Figur vollständig auswerten

2. Inventar in „komplett" und „modular" einsortieren

3. Modulare Ober-/Unterteile paaren (keine Kombination doppelt)

4. Kartenanzahl bestimmen

5. Pro Karte eine einmalige, dynamische Szene entwickeln (Pose alltagsnah, Perspektive vorne bis Dreiviertel, kein Blick in die Kamera)

6. Frisuren vollständig verteilen, Schmuck/Schuhe nur wo sichtbar

7. Prompt-Texte nach dem Personenprompt-Leitfaden erzeugen (Skript)

8. HTML im Design-System des Projekts mit eingebettetem JSON und Kopierfunktion bauen

9. Gegen die Checkliste prüfen, dann ausliefern

---

## Fertig *(Entwurf)*

Die Seite ist fertig, wenn jedes Stück in genau einer Karte steht, keine Kombination und
keine Szene doppelt ist und die Validierung aus Schritt 9 ganz erfüllt ist.
