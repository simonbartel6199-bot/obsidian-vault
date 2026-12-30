#!/usr/bin/env python3
"""Auf den Plänen der Lundharde nachsehen und messen. Liest nur.

  python3 plan.py liste                          alle Pläne mit Maßstab
  python3 plan.py orte <Plan>                    Beschriftungen des Plans mit ihrer Stelle
  python3 plan.py messen <Plan> "<A>" "<B>"      Luftlinie zwischen zwei Beschriftungen oder Punkten „x,y“, dazu Gehzeit
<Plan> ist ein Teil des Dateinamens (Nesborg_Stadtplan). Gemessen wird von Beschriftung zu Beschriftung: Der Text steht neben
dem Gebäude, der Wert ist deshalb auf einige zehn Meter genau."""
import glob, math, os, re, sys
import xml.etree.ElementTree as ET
from quellen import WELT

PL = os.path.join(WELT, "Plaene")


def massstab(p):
    m = re.search(r"^MASSSTAB = ([\d.e-]+)", open(p[:-4] + ".py", encoding="utf-8").read(), re.M); return float(m[1]) if m else None


def plan(teil):
    da = [p for p in sorted(glob.glob(os.path.join(PL, "*", "*.svg"))) if teil.lower() in os.path.basename(p).lower()]
    if len(da) != 1: sys.exit("Plan nicht eindeutig: " + (", ".join(os.path.basename(p)[:-4] for p in da) or "keiner"))
    return da[0]


def texte(p):
    out = []
    def lauf(e, dx, dy):
        m = re.fullmatch(r"\s*translate\(([-\d.]+)[ ,]+([-\d.]+)\)\s*", e.get("transform", ""))
        if m: dx += float(m[1]); dy += float(m[2])
        if e.tag.endswith("}text") and e.get("x"):
            t = "".join(e.itertext()).strip()
            if re.search(r"[A-Za-zÄÖÜäöü]{3}", t): out.append((t, float(e.get("x")) + dx, float(e.get("y")) + dy))
        for c in e: lauf(c, dx, dy)
    lauf(ET.parse(p).getroot(), 0.0, 0.0); return out


def punkt(p, s):
    m = re.fullmatch(r"\s*([-\d.]+)\s*,\s*([-\d.]+)\s*", s)
    if m: return s, float(m[1]), float(m[2])
    T = texte(p); da = [t for t in T if t[0].lower() == s.lower()] or [t for t in T if s.lower() in t[0].lower()]
    if not da: sys.exit(f"Nicht auf dem Plan beschriftet: {s}")
    if len(da) > 1: print(f"„{s}“ steht {len(da)}-mal auf dem Plan; genommen: {da[0][0]} bei {da[0][1]:.0f},{da[0][2]:.0f}")
    return da[0]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["liste"]:
        for p in sorted(glob.glob(os.path.join(PL, "*", "*.svg"))):
            m = massstab(p); print(f"{os.path.relpath(p, PL)[:-4]}: " + (f"1 Einheit = {1 / m:.2f} m" if m else "nicht maßstäblich"))
    elif len(a) == 2 and a[0] == "orte":
        for t, x, y in texte(plan(a[1])): print(f"{x:7.0f},{y:<7.0f} {t}")
    elif len(a) == 4 and a[0] == "messen":
        p = plan(a[1]); m = massstab(p)
        if not m: sys.exit("Dieser Plan ist nicht maßstäblich.")
        A, B = punkt(p, a[2]), punkt(p, a[3]); d = math.hypot(A[1] - B[1], A[2] - B[2]) / m
        print(f"{A[0]} → {B[0]}: {d:.0f} m Luftlinie; zu Fuß mindestens {d / 80:.0f} min" + (f", Luftlinie {d / 1000:.1f} km" if d > 2000 else ""))
    else: print(__doc__)
