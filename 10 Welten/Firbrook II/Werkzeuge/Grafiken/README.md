---
typ: arbeitsdokument
tags: [werkzeuge, grafiken]
---
# Grafiken und Lesefassungen

Erzeugt Übersichtsgrafiken (SVG, HTML) und kurze **Lesefassungen** (Markdown) nach `10 Welten/Firbrook II/Grafiken/`. Sie sind kein Kanon und keine Quelle: maßgeblich bleiben die Bände und Erzählgrundlagen. Sie dienen als schneller Überblick vor dem Erzählen; die Lesefassungen sind kürzer als die Quellen.

| Skript | Quelle | Ausgabe | Stand |
|---|---|---|---|
| `stadtkalender.py` | `Erzählgrundlagen/Terminkalender.md` | `Grafiken/Stadtkalender/`, `Lesefassung_Stadtkalender.md` | bei jedem Lauf ganz neu gelesen |
| `persoenliche_kalender.py` | `Erzählgrundlagen/Persoenliche_Terminkalender.md` | `Grafiken/Persoenliche_Kalender/`, `Lesefassung_Persoenliche_Kalender.md` | Personenseiten und Lesefassung neu gelesen; Wochenrhythmus, Rennwochenenden, Monate, Begegnungen von Hand (BASIS) |
| `beziehungsnetz.py` | `Erzählgrundlagen/Privates_Netz_Firbrook.md`, Übersicht der Paare | `Grafiken/Beziehungsnetz/`, `Lesefassung_Beziehungsnetz.md` | Stufen und Richtung neu gelesen; Beschreibungen, Tragende Beziehungen und Nebenfiguren von Hand (BASIS, BASIS_HASH für Kap. 4–9) |
| `feuerwehr_organigramme.py` | Fachleitfaden Feuerwehr, Organisationsband Feuerwehr | `Grafiken/Feuerwehr/`, `Lesefassung_Feuerwehr.md` | fest |
| `funkkommunikation.py` | Fachleitfaden Feuerwehr | `Grafiken/Feuerwehr/Funkkommunikation.svg` | fest |

**Veraltet:** Weicht eine Quelle von den von Hand gesetzten Teilen ab, steht oben in HTML und Lesefassung „Veraltet“ mit den Abweichungen. Dann die Quelle lesen und die Hand-Teile im Skript nachziehen (nach Simons OK), bei `beziehungsnetz.py` danach BASIS_HASH neu setzen.

**Laufen:** `sh alle_grafiken.sh`; läuft am Ende von `Werkzeuge/alle_notizen.sh` mit und als GitHub Action `.github/workflows/grafiken.yml`, wenn sich eine Quelle oder ein Skript ändert.

**Herkunft:** grafische Vorlagen von ChatGPT (16.12.2026): `Firbrook_Terminkalender.py`, `Firbrook_Beziehungsnetz.py`, `Firbrook_Feuerwehr_Organigramme.py`, `Firbrook_Funkkommunikation.py` und `Werkzeuge/ChatGPT/persoenliche_terminkalender.py` (bleibt dort unverändert). Umgebaut von Claude, damit sie die Quellen bei jedem Lauf lesen. Die von Hand gesetzten Beschreibungen sind ChatGPTs Lesart und nicht gegen den Kanon geprüft.
