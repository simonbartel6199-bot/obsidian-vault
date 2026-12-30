#!/usr/bin/env python3
"""Sonne an der Küste der Lundharde: Dämmerung, Auf- und Untergang, für jeden Tag gerechnet.

  python3 sonne.py tag 2026-12-21     Zeiten an diesem Tag
  python3 sonne.py tabelle            Tabelle für das Projektblatt Storytelling, Kapitel 5

Lage: 54,4° N, 10,3° O. Das ist ein Rechenwert des Werkzeugs *(Entwurf)*, kein Kanon: Die Rahmenfestlegung sagt nur „an der Ostsee“.
Zeiten in MEZ, im Sommer MESZ. Freier Horizont; anders als in Firbrook stehen keine Berge vor der Sonne."""
import datetime as dt, math, sys

BREITE, LAENGE = 54.4, 10.3
ORTE = {"Küste und Lundsee": None}


def sommerzeit(tag):
    def letzter_so(j, m):
        d = dt.date(j, m, 31); return d - dt.timedelta(days=(d.weekday() + 1) % 7)
    return letzter_so(tag.year, 3) <= tag < letzter_so(tag.year, 10)


def tagesgang(tag):
    """Beginn der bürgerlichen Dämmerung, Aufgang, Untergang, Ende der Dämmerung."""
    g = 2 * math.pi / 365 * (tag.timetuple().tm_yday - 1)
    dek = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    zgl = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    phi = math.radians(BREITE); out = {}
    for name, h in (("daemmerung", -6.0), ("aufgang", -0.833)):
        x = (math.sin(math.radians(h)) - math.sin(phi) * math.sin(dek)) / (math.cos(phi) * math.cos(dek))
        ha = math.degrees(math.acos(max(-1, min(1, x)))) * 4
        mittag = 720 - zgl + (15 - LAENGE) * 4 + (60 if sommerzeit(tag) else 0)
        out[name + "_von"] = mittag - ha; out[name + "_bis"] = mittag + ha
    f = lambda t: f"{int(round(t)) // 60}:{int(round(t)) % 60:02d}"
    return dict(daemmerung=f(out["daemmerung_von"]), aufgang=f(out["aufgang_von"]), untergang=f(out["aufgang_bis"]),
                daemmerung_ende=f(out["daemmerung_bis"]), _min=out)


def zeiten(ort, tag):
    """(Aufgang, Untergang); der Ort spielt an der Küste keine Rolle."""
    g = tagesgang(tag); return g["aufgang"], g["untergang"]


def zeile(tag):
    a, b = zeiten(None, tag); return f"{a}–{b}"


def tabelle(jahr=2026):
    MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
    z = ["| Datum | Zeit | Dämmerung ab | Sonnenaufgang | Sonnenuntergang | Dämmerung bis | Tageslänge |", "|---|---|---|---|---|---|---|"]
    for m in range(1, 13):
        for t in (1, 15):
            d = dt.date(jahr, m, t); g = tagesgang(d); l = int(round(g["_min"]["aufgang_bis"] - g["_min"]["aufgang_von"]))
            z.append(f"| {t}. {MON[m - 1]} | {'MESZ' if sommerzeit(d) else 'MEZ'} | {g['daemmerung']} | {g['aufgang']} | {g['untergang']} | {g['daemmerung_ende']} | {l // 60}:{l % 60:02d} h |")
    return z


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "tag":
        g = tagesgang(dt.date.fromisoformat(a[1])); print(" · ".join(f"{k} {v}" for k, v in g.items() if k != "_min"))
    elif a and a[0] == "tabelle": print("\n".join(tabelle()))
    else: print(__doc__)
