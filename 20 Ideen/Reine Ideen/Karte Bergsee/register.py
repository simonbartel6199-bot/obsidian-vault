"""Karte Bergsee: fragt Straßenregister und Hofregister ab.

  python3 register.py strasse "L 8"        Länge, Verlauf und Höfe einer Straße
  python3 register.py hof 7                alles zu einem Hof
  python3 register.py schlag 7/012         ein Feld mit Frucht, Größe und Weg
  python3 register.py punkt 15900 47700    was an einer Stelle der Karte liegt (x und y in Metern)
"""
import json, math, sys
from pathlib import Path

HIER = Path(__file__).parent; S = json.loads((HIER / "Strassenregister.json").read_text(encoding="utf-8"))["strassen"]; H = json.loads((HIER / "Hofregister.json").read_text(encoding="utf-8"))["hoefe"]


def abstand(x, y, linie):
    best = 1e9
    for (a, b), (c, d) in zip(linie, linie[1:]): u, v = c - a, d - b; l = u * u + v * v; t = max(0, min(1, ((x - a) * u + (y - b) * v) / l)) if l else 0; best = min(best, math.hypot(a + u * t - x, b + v * t - y))
    return best


def strasse(nr):
    s = S[nr]; print(nr, s.get("name", ""), "·", s["art"]); print(f"  {s['km']} km lang, {s['breite']} m breit, von {s['von']}" + (f" nach {s['nach']}" if "nach" in s else "")); l = s["verlauf"]; print(f"  Anfang {l[0][0]}, Ende {l[-1][-1]}"); h = [n for n, q in H.items() if q["strasse"] == nr]; h and print("  Höfe:", ", ".join(h)); w = sum(nr == q[4] for h in H.values() for q in h["schlaege"].values()); w and print("  Schläge direkt daran:", w)


def hof(nr):
    h = H[nr]; print(f"Hof {nr} · {h['art']} · x {h['x']}, y {h['y']}, {h['hoehe']} m"); print("  Land (ha):", h["ha"]); print("  Tiere:", h["tiere"]); print("  Ernte (t):", h["ernte_t"]); print("  Arbeitskräfte:", h["arbeitskraefte"]); print(f"  Zufahrt {h['zufahrt']} an {h['strasse']}; Kilometer: {h['km']}"); print("  Schläge:", len(h["schlaege"]))


def schlag(nr): h = nr.split("/")[0]; f = H[h]["schlaege"][nr]; print(f"Schlag {nr} · Hof {h} · {f[0]}, {f[1]} ha · Mitte x {f[2]}, y {f[3]} · liegt an {f[4] or 'keinem Weg (Alm)'}")


def punkt(x, y):
    for d, n in sorted((min(abstand(x, y, l) for l in s["verlauf"]), n) for n, s in S.items())[:4]: print(f"  {n} {S[n].get('name', '')}: {d:.0f} m")
    d, n = min((math.hypot(f[2] - x, f[3] - y), n) for h in H.values() for n, f in h["schlaege"].items()); print(f"  nächste Schlagmitte in {d:.0f} m:"); schlag(n)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ("strasse", "hof", "schlag"): globals()[a[0]](a[1])
    elif len(a) == 3 and a[0] == "punkt": punkt(float(a[1]), float(a[2]))
    else: print(__doc__)
