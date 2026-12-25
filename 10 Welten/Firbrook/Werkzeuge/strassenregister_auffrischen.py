#!/usr/bin/env python3
"""Straßenregister an die aktuelle Karte angleichen (Arbeitswerkzeug für Claude, kein Kanon).

  python3 strassenregister_auffrischen.py [--probe]

Liest die Hausnummern aus ../Plaene/Stadtplan.svg (Beschriftungen mit font-size 3.2) und gleicht sie mit
Strassenregister.json ab:
- Nummer an derselben Stelle (± 1 m): Straße bleibt, die Zahl kommt aus der Karte (z. B. umnummerierte Ringe).
- Nummer neu auf der Karte: Straße nach dem nächsten Straßenverlauf des Registers (höchstens 60 m), sonst „?“.
- Nummer nicht mehr auf der Karte: fällt weg.
- Nachträge außerhalb der Nummernketten (Spital der Nuala, Eisenbahnerweg 1 usw.) bleiben, außer die Karte hat an
  derselben Stelle selbst eine Nummer.
Danach meldet das Skript doppelte Adressen (Straße und Nummer mehrfach)."""
import json, math, os, re, sys, datetime as dt

HIER = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(HIER, "Strassenregister.json")
SVG = os.path.join(HIER, "..", "Plaene", "Stadtplan.svg")


def seg_abstand(px, py, verlauf):
    best = 1e9
    for teil in verlauf:
        for (ax, ay), (bx, by) in zip(teil[:-1], teil[1:]):
            dx, dy = bx - ax, by - ay; ll = dx * dx + dy * dy or 1e-9
            t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / ll))
            best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best


def main(probe):
    d = json.load(open(REG, encoding="utf-8"))
    svg = open(SVG, encoding="utf-8").read()
    karte = [(round(float(x)), int(y) - 1, n) for x, y, n in
             re.findall(r'<text x="([\d.]+)" y="(\d+)" font-size="3.2"[^>]*>([^<]+)</text>', svg)]
    alt = {}
    for v in d["hausnummern"]: alt.setdefault((round(v[0]), round(v[1])), []).append(v)
    nah = lambda k: [v for dx in (-1, 0, 1) for dy in (-1, 0, 1) for v in alt.get((k[0] + dx, k[1] + dy), [])]
    neu_liste = []; z = dict(gleich=0, geaendert=0, neu=0, offen=0)
    for x, y, n in karte:
        c = nah((x, y))
        if c:
            v = next((v for v in c if v[2] == n and v[3] not in (None, "?")), next((v for v in c if v[2] == n), c[0]))   # Eintrag mit Straße zuerst (Ategnatastraße 31 stand doppelt, einmal ohne Straße; 25.12.2026)
            z["gleich" if v[2] == n else "geaendert"] += 1
            neu_liste.append([x, y, n, v[3]])
        else:
            kand = sorted((seg_abstand(x, y, s["verlauf"]), name) for name, s in d["strassen"].items() if s.get("verlauf"))
            name = kand[0][1] if kand and kand[0][0] <= 60 else "?"
            z["neu"] += 1; z["offen"] += name == "?"
            neu_liste.append([x, y, n, name])
    belegt = {(v[0], v[1]) for v in neu_liste}
    nah_neu = lambda v: any((round(v[0]) + dx, round(v[1]) + dy) in belegt for dx in (-1, 0, 1) for dy in (-1, 0, 1))
    nach = [v for v in d["hausnummern"] if not nah_neu(v)
            and any(str(v[3]) in str(t) and str(v[2]) in str(t) for t in ([d["nachtraege"]] if isinstance(d["nachtraege"], str) else d["nachtraege"]))]
    schon = {(v[3], v[2]) for v in neu_liste}
    nach = [v for v in nach if (v[3], v[2]) not in schon]   # steht die Adresse jetzt selbst auf der Karte, fällt der Nachtrag weg
    neu_liste += nach
    weg = len(d["hausnummern"]) - z["gleich"] - z["geaendert"] - len(nach)
    zaehl = {}
    for v in neu_liste: zaehl.setdefault((v[3], v[2]), []).append(v)
    doppelt = {k: v for k, v in zaehl.items() if len(v) > 1 and k[0] not in ("?", None)}
    print(f"Karte {len(karte)} · gleich {z['gleich']} · neue Zahl {z['geaendert']} · neu {z['neu']} (ohne Straße {z['offen']}) · "
          f"Nachträge {len(nach)} · weggefallen ca. {weg} · doppelte Adressen {len(doppelt)}")
    for k, v in list(doppelt.items())[:15]: print("  doppelt:", k[0], k[1], [(p[0], p[1]) for p in v])
    if probe: return
    d["hausnummern"] = neu_liste
    d["stand"] = dt.date.today().isoformat()
    json.dump(d, open(REG, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("geschrieben:", REG)


if __name__ == "__main__":
    main("--probe" in sys.argv)
