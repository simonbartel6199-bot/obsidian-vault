#!/usr/bin/env python3
"""Wege auf dem Straßennetz des Stadtplans (Firbrook).

Liest `../Plaene/Stadtplan.svg` (1 Einheit = 1 m): alle Linienpfade, deren Kommentar eine Straße, Gasse, einen Weg,
eine Brücke oder einen Platz nennt (Gleise und Bahnen nicht). Daraus zwei Netze:
- **Auto**: nur befahrbare Straßen, Tempo nach Straßenart im Alltag (Höchstgeschwindigkeit, innerorts höchstens 50);
- **zu Fuß**: alle Straßen und Wege mit Stegen, Durchgängen und Treppen, 4,8 km/h.
Ein Ort wird an den nächsten Netzpunkt angebunden (Anschluss zu Fuß gerechnet). Kürzester Weg nach Zeit (Dijkstra).
Das Netz wird zwischengespeichert in `wege_netz.json` (nicht in git), neu gebaut, wenn sich der Stadtplan ändert.

Auslegung des Werkzeugs (kein Kanon): die Tempi in TEMPO_AUTO; Lücken im Netz unter 12 m gelten als verbunden.

  python3 wege.py "<A>" "<B>" [--fuss]      Namen wie in der Weltdatenbank oder "x,y"
"""
import os, re, json, math, heapq, sys

HIER = os.path.dirname(os.path.abspath(__file__))
KARTE = os.path.join(HIER, "..", "Plaene", "Stadtplan.svg")
CACHE = os.path.join(HIER, "wege_netz.json")
RASTER, FANG, FUSS_KMH = 5.0, 12.0, 4.8

TEMPO_AUTO = [  # (Muster im Kommentar, km/h; 0 = nicht befahrbar)
    (r"autobahn", 100), (r"bundesstra|landstra|passstra", 80), (r"kreisstra", 70),
    (r"umgehung|ring\b|-ring", 50), (r"hauptstra", 50),
    (r"uferstra|randstra|erschließungsstra|betriebsstra|dorfstra|querstra", 40),
    (r"wohnstra", 30), (r"brücke", 30), (r"stra(ß|ss)e", 40),
    (r"zufahrt|garagenhof", 15), (r"gasse", 15), (r"platz", 15),
    (r"feldweg|wirtschaftsweg|forstweg|almweg", 20),
    (r"weg|steg|durchgang|treppe|pfad|stiege", 0),
]
TEMPO_EINSATZ = [  # Einsatzfahrt mit Sonderrechten (wie Plugin Kartenwerk, karte.py)
    (r"autobahn", 100), (r"bundesstra|landstra|passstra", 70), (r"kreisstra", 60), (r"umgehung|ring\b|-ring", 50),
    (r"hauptstra", 45), (r"uferstra|randstra|erschließungsstra|betriebsstra|dorfstra|querstra", 40), (r"wohnstra", 30),
    (r"brücke", 30), (r"stra(ß|ss)e", 35), (r"zufahrt|garagenhof", 15), (r"gasse", 15), (r"platz", 15),
    (r"feldweg|wirtschaftsweg|forstweg|almweg", 20), (r"weg|steg|durchgang|treppe|pfad|stiege", 0),
]
STRASSENWORT = re.compile(r"stra(ß|ss)e|gasse|weg|zufahrt|durchgang|brücke|steg|platz|garagenhof|treppe|pfad|stiege|ring", re.I)
BAHN = re.compile(r"straßenbahn|strassenbahn|gleis|eisenbahn|seilbahn|bahnstrecke|piste|leitplanke|randstein|barriere", re.I)
PFAD = re.compile(r'<path d="([^"]*)"([^>]*)/>\s*<!--(.*?)-->', re.S)
PUNKT = re.compile(r"([MLml])\s*([-\d.]+)[ ,]([-\d.]+)")


def _tempo(komm, tabelle=None):
    k = komm.lower()
    for muster, kmh in (tabelle or TEMPO_AUTO):
        if re.search(muster, k): return kmh
    return 0


def _bauen():
    s = open(KARTE, encoding="utf-8", errors="replace").read()
    kanten = {"auto": {}, "fuss": {}, "einsatz": {}}; gesehen = set()
    for m in PFAD.finditer(s):
        d, attr, komm = m[1], m[2], m[3].strip()
        if 'fill="none"' not in attr or not STRASSENWORT.search(komm) or BAHN.search(komm): continue
        p = [(float(x), float(y)) for _, x, y in PUNKT.findall(d)]
        sig = (d[:80], len(p))
        if len(p) < 2 or sig in gesehen: continue
        gesehen.add(sig)
        dicht = []
        for (x1, y1), (x2, y2) in zip(p, p[1:]):
            L = math.hypot(x2 - x1, y2 - y1); n = max(1, int(L // 20))
            dicht += [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(n)]
        dicht.append(p[-1])
        v = _tempo(komm); ve = _tempo(komm, TEMPO_EINSATZ)
        for a, b in zip(dicht, dicht[1:]):
            ka, kb = (round(a[0] / RASTER), round(a[1] / RASTER)), (round(b[0] / RASTER), round(b[1] / RASTER))
            if ka == kb: continue
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            for netz, kmh in (("fuss", FUSS_KMH), ("auto", v), ("einsatz", ve)):
                if kmh <= 0: continue
                k = (min(ka, kb), max(ka, kb)); t = L / (kmh / 3.6)
                if k not in kanten[netz] or kanten[netz][k][1] > t: kanten[netz][k] = (L, t)
    # Lücken unter FANG m schließen (Kreuzungen ohne gemeinsamen Punkt)
    for netz, kmh in (("fuss", FUSS_KMH), ("auto", 15), ("einsatz", 15)):
        knoten = {k for e in kanten[netz] for k in e}
        zelle = {}
        r = int(math.ceil(FANG / RASTER))
        for k in knoten: zelle.setdefault((k[0] // r, k[1] // r), []).append(k)
        for k in knoten:
            cx, cy = k[0] // r, k[1] // r
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in zelle.get((cx + dx, cy + dy), ()):
                        if j <= k: continue
                        L = math.hypot((j[0] - k[0]) * RASTER, (j[1] - k[1]) * RASTER)
                        if L <= FANG and (k, j) not in kanten[netz]: kanten[netz][(k, j)] = (L, L / (kmh / 3.6))
    return {n: [[a[0], a[1], b[0], b[1], L, t] for (a, b), (L, t) in e.items()] for n, e in kanten.items()}


_NETZ = {}


def netz(art):
    if art in _NETZ: return _NETZ[art]
    stand = os.path.getmtime(KARTE) if os.path.exists(KARTE) else None
    roh = None
    if os.path.exists(CACHE):
        try:
            c = json.load(open(CACHE, encoding="utf-8"))
            if c.get("stand") == stand and "einsatz" in c["netz"]: roh = c["netz"]
        except Exception:
            pass
    if roh is None:
        if stand is None: return None
        roh = _bauen()
        json.dump({"stand": stand, "netz": roh}, open(CACHE, "w", encoding="utf-8"))
    for n, liste in roh.items():
        nb = {}
        for ax, ay, bx, by, L, t in liste:
            a, b = (ax, ay), (bx, by)
            nb.setdefault(a, []).append((b, L, t)); nb.setdefault(b, []).append((a, L, t))
        zellen = {}
        for k in nb: zellen.setdefault((k[0] // 40, k[1] // 40), []).append(k)
        _NETZ[n] = (nb, zellen)
    return _NETZ.get(art)


def _naechster(art, xy):
    nb, zellen = netz(art)
    cx, cy = int(xy[0] / RASTER) // 40, int(xy[1] / RASTER) // 40
    for r in range(0, 60):
        kand = [k for dx in range(-r, r + 1) for dy in range(-r, r + 1) if max(abs(dx), abs(dy)) == r
                for k in zellen.get((cx + dx, cy + dy), ())]
        if kand:
            k = min(kand, key=lambda k: math.hypot(k[0] * RASTER - xy[0], k[1] * RASTER - xy[1]))
            return k, math.hypot(k[0] * RASTER - xy[0], k[1] * RASTER - xy[1])
    return None, None


def weg(a, b, art="auto"):
    """Kürzester Weg (nach Zeit) zwischen zwei Punkten (x, y) in Metern: {weg_m, min, luft_m, anschluss_m} oder None.
    art: "auto" (Tempo nach Straßenart) oder "fuss" (4,8 km/h, auch Wege und Treppen)."""
    if netz(art) is None: return None
    nb, _ = netz(art)
    sa, da = _naechster(art, a); sb, db = _naechster(art, b)
    if sa is None or sb is None: return None
    dist = {sa: (0.0, 0.0)}; hp = [(0.0, 0.0, sa)]; fertig = set()
    while hp:
        t, L, k = heapq.heappop(hp)
        if k in fertig: continue
        fertig.add(k)
        if k == sb: break
        for j, l, tt in nb.get(k, ()):
            if j in fertig: continue
            nt = t + tt
            if j not in dist or dist[j][0] > nt: dist[j] = (nt, L + l); heapq.heappush(hp, (nt, L + l, j))
    if sb not in dist: return None
    t, L = dist[sb]; an = da + db
    t += an / (FUSS_KMH / 3.6)
    return {"weg_m": round(L + an), "min": round(t / 60, 1), "luft_m": round(math.dist(a, b)), "anschluss_m": round(an)}


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    sys.path.insert(0, HIER); import weltdb
    def pt(x):
        m = re.fullmatch(r"\s*([-\d.]+)\s*,\s*([-\d.]+)\s*", x)
        return (float(m[1]), float(m[2])) if m else weltdb.lage(x)
    pa, pb = pt(a[0]), pt(a[1])
    if not pa or not pb: sys.exit("Ort ohne Lage auf dem Stadtplan")
    for art in (("fuss",) if "--fuss" in a else ("auto", "fuss")):
        w = weg(pa, pb, art)
        print(f"{'mit dem Auto' if art == 'auto' else 'zu Fuß'}: " + (f"{w['weg_m'] / 1000:.1f} km, {w['min']:.0f} min (Luftlinie {w['luft_m']} m, Anschluss ans Netz {w['anschluss_m']} m)" if w else "keine Verbindung im Netz"))
