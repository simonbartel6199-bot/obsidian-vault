"""Karte Bergsee: Was in den Baublöcken liegt. Parkblöcke, Gartenblöcke, kleine Plätze, Marktplätze, Einfamilienhäuser, Wohnhöfe und die Uferzeile.

Vorgabe (Simon, 01.01.2027, 22:25): Kleine Parks nehmen einen ganzen Block ein und werden von der Gasse umrahmt; dazu kleine Plätze und kleine Gartenblöcke; jedes Viertel bekommt einen Marktplatz; Mühlenviertel und äußeres Ostviertel bekommen freistehende Einfamilienhäuser mit großen Gärten und ein paar Höfe nur zum Wohnen; am Uferboulevard stehen höchstens Läden, Restaurants, Cafés, Bars und kleine Pensionen.
Welche Blöcke das sind, sucht das Skript: immer den passenden Block, der am weitesten vom nächsten Grün weg ist. Gleiche Straßen, gleiches Ergebnis. Zahlen und Maße sind Vorschläge von Claude (Entwurf). 1 Einheit = 1 m.
"""
import numpy as np
from scipy.spatial import cKDTree
import verkehr as V

# je Viertel und Zone: Parkblöcke, kleine Plätze, Gartenblöcke
ANZAHL = {"Altstadt": {0: (5, 6, 7), 1: (6, 4, 7)}, "Hafenviertel": {0: (3, 2, 3)}, "Bahnhofsviertel": {0: (6, 4, 6)}, "Theaterviertel": {0: (3, 2, 4)}, "Barockviertel": {0: (4, 3, 5)}, "Südviertel": {0: (3, 1, 3)}, "Klosterviertel": {0: (2, 0, 3)}, "Mühlenviertel": {0: (3, 0, 3)}, "Kurviertel": {0: (1, 0, 2)}, "Ostviertel": {0: (4, 0, 5), 1: (3, 0, 3)}, "Westviertel": {0: (1, 0, 0)}}
GROESSE = dict(park=(.28, 1.6), platz=(.05, .3), garten=(.18, 1.1))      # ha
EINZEL = {"Mühlenviertel": 0, "Ostviertel": 1}      # Viertel und Zone mit Einfamilienhäusern
HOEFE = {"Mühlenviertel": 5, "Ostviertel": 5}      # Höfe ohne Landwirtschaft, nur zum Wohnen
BREIT = 28      # übliche Breite eines Grundstücks an der Straße
EW_HAUS, EW_HOF = 3, 8      # Bewohner je Einfamilienhaus und je Hof mit drei Wohnungen
ZEILE = {"Altstadt": dict(nr="B 6", x=(19010, 19340), breite=(6.6, 8.8), tief=14, gasse=1.6, geschosse=5, hoehe=2.9)}      # Häuser wie in der Edinburgher Old Town (Simon, 22:58): schmale hohe Steinhäuser beidseits des Boulevards, alle paar Häuser ein Durchgang (Close)
UFERZEILE = 30      # so tief ist die Häuserzeile an der Uferpromenade
NAMEN = dict(park="Parkblock", platz="Kleiner Platz", garten="Gartenblock")
FARBE = dict(park="#9fcb7c", garten="#bcd58d", platz="#f7ecd2", einzel="#cfdcae", hof="#c3d39b")


def _zu(p): return np.vstack([p, p[:1]])
def _in(p, q): from karte import innen; q = np.atleast_2d(q); return innen(_zu(p), q[:, 0], q[:, 1])
def _rand(p, q): return cKDTree(V.gleich(_zu(p), 1)).query(np.atleast_2d(q))[0]
def _rahmen(c, r): s = np.array([-r[1], r[0]]); return lambda u, v: c + r * u + s * v
def _eck(f, u, v, l, b): return np.array([f(u + i * l / 2, v + j * b / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def _rund(f, u, v, a, b, n=28): w = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.array([f(u + a * np.cos(x), v + b * np.sin(x)) for x in w])


def _halb(p, n, d):
    """Der Teil des Rings p mit p @ n <= d."""
    a = p @ n - d; aus = []
    for i in range(len(p)):
        j = (i + 1) % len(p)
        if a[i] <= 0: aus.append(p[i])
        if (a[i] < 0 < a[j]) or (a[j] < 0 < a[i]): aus.append(p[i] + (p[j] - p[i]) * a[i] / (a[i] - a[j]))
    return np.array(aus)


def _weg(p, f, l, b, laengs):
    """Gerader Weg durch die Mitte, von Gasse zu Gasse."""
    t = np.arange(-l / 2 - 3, l / 2 + 3, 1.); q = np.array([f(x, 0) if laengs else f(0, x) for x in t]); d = np.flatnonzero(_in(p, q)); return q[[max(0, d[0] - 2), min(len(q) - 1, d[-1] + 2)]] if len(d) > 4 else None


def _baeume(p, rng, n, sperr, ab=5, abstand=8):
    a, b = p.min(0), p.max(0); q = rng.uniform(a, b, (n, 2)); q = q[_in(p, q)]; q = q[_rand(p, q) > ab] if len(q) else q; aus = []
    for x in q:
        if sperr(x) and all(np.hypot(*(x - y)) > abstand for y in aus): aus.append(x)
    return aus


def _reihe(p, innen_, schritt):
    """Bäume rings am Rand des Blocks, innen_ Meter von der Gasse."""
    import gassen as GA
    B = GA.Bild((*np.floor(p.min(0)) - 4, *np.ceil(p.max(0)) + 4), 1); m = B.flaeche(p); from scipy import ndimage as nd; r = B.ringe(nd.distance_transform_edt(m) > innen_)
    return [x for q in r if len(q) > 12 for x in V.gleich(_zu(q), schritt)[:-1]]


def _gruen(p, art, g, rng):
    """Wege, Wasser, Beete und Bäume eines Park- oder Gartenblocks oder Platzes."""
    import gassen as GA
    c, r, l, b = GA._kasten(p); f = _rahmen(c, r); s = np.array([-r[1], r[0]])
    if not _in(p, c)[0]: c = p.mean(0); f = _rahmen(c, r)
    if art == "platz": g["baum"] += _reihe(p, 5, 9); g["wasser"].append(_rund(f, 0, 0, 2.6, 2.6, 16)); return
    for i in (True, False):
        if (w := _weg(p, f, l if i else b, 0, i)) is not None: g["wege"].append((3.5 if art == "park" else 2.5, w))
    uv = lambda x: ((x - c) @ r, (x - c) @ s)
    if art == "park":
        g["wege"].append((3, _zu(_rund(f, 0, 0, 11, 11)))); g["wasser"].append(_rund(f, 0, 0, 4, 4, 18)); g["baum"] += _reihe(p, 5, 9); teich = l * b > 5500 and min(l, b) > 48 and (t := _rund(f, l * .27, b * .24, min(13, l * .13), min(7, b * .11))) is not None and _in(p, t).all() and _rand(p, t).min() > 9
        if teich: g["wasser"].append(t)
        for i in (-1, 1):
            e = _rund(f, i * 19, -8, 5, 2.4, 14)
            if _in(p, e).all() and _rand(p, e).min() > 8: g["beete"].append(e)
        g["baum"] += _baeume(p, rng, int(l * b / 45), lambda x: min(map(abs, uv(x))) > 5 and np.hypot(*uv(x)) > 15 and not (teich and np.hypot(*(x - t.mean(0))) < 17), 11)
    else:      # Gartenblock: Beete in Reihen, dazwischen Obstbäume, ringsum eine Hecke
        for u in np.arange(-l / 2 + 9, l / 2 - 5, 11):
            for v in np.arange(-b / 2 + 9, b / 2 - 5, 15):
                e = _eck(f, u, v, 6, 10)
                if min(abs(u) - 3, abs(v) - 5) < 2.2 or not _in(p, e).all() or _rand(p, e).min() < 3.5: continue
                if rng.random() < .68: g["beete"].append(e)
                else: g["baum"].append(f(u, v))


def _grundstuecke(p, rng):
    """Teilt einen Block in Grundstücke an der Straße und stellt auf jedes ein freistehendes Haus."""
    import gassen as GA
    c, r, l, b = GA._kasten(p); s = np.array([-r[1], r[0]]); n = max(1, int(round(l / (BREIT + rng.uniform(-2, 3))))); k = np.linspace(-l / 2, l / 2, n + 1); k[1:-1] += rng.uniform(-2.5, 2.5, n - 1); aus = []
    for seite in ((-1, 1) if b > 46 else (1,)):
        h = p if b <= 46 else _halb(p, -s * seite, -(c @ s) * seite)
        for u0, u1 in zip(k, k[1:]):
            if len(h) < 3 or len(t := _halb(h, -r, -(c @ r) - u0)) < 3 or len(t := _halb(t, r, c @ r + u1)) < 3 or GA._fl(t) < 320: continue
            haus = None; L, T = rng.uniform(11, 15), rng.uniform(9, 11); x = ((t - c) @ r); um = (x.min() + x.max()) / 2
            for du in (0, -4, 4, -8, 8):
                for gr in (1, .85):
                    q = c + r * (um + du); lage, *_ = GA._schnitt(t, q, s)
                    if not len(lage): continue
                    vorn = lage.max() if seite > 0 else lage.min(); m = q + s * (vorn - seite * (7.5 + T * gr / 2)); e = _eck(_rahmen(m, r), 0, 0, L * gr, T * gr)
                    if _in(t, e).all() and _rand(t, e).min() > 2.4: haus = dict(m=m, l=L * gr, b=T * gr, w=float(np.arctan2(r[1], r[0])), h=float(rng.choice((4.5, 5.5, 6))), p=e); break
                if haus: break
            aus.append(dict(p=t, haus=haus, ha=GA._fl(t) / 1e4))
    return aus


def _hof(p):
    """Ein Wohnhof: Wohnhaus, zwei Flügel und Scheune um einen Hof, nur zum Wohnen."""
    import gassen as GA
    c, r, l, b = GA._kasten(p); f = _rahmen(c, r); w = float(np.arctan2(r[1], r[0])); teile = []
    for u, v, L, T, h in ((0, -18, 26, 11, 7), (-19, 2, 10, 24, 5), (19, 2, 10, 24, 5), (0, 22, 30, 11, 6)): teile.append(dict(m=f(u, v), l=max(L, T), b=min(L, T), w=w if L > T else w + np.pi / 2, h=h, p=_eck(f, u, v, L, T)))
    return teile if all(_in(p, t["p"]).all() and _rand(p, t["p"]).min() > 5 for t in teile) else None


def _zeile(z, e, W, rng):
    """Häuserzeile an beiden Seiten eines Boulevards. Jedes Haus steht mit der Front an der Blockkante und ganz im Block."""
    w = W[z["nr"]]; p = V.gleich(w["p"], .5); p = p[(p[:, 0] > z["x"][0]) & (p[:, 0] < z["x"][1])]; L = V.strecke(p); an = lambda t: np.array([np.interp(t, L, p[:, i]) for i in (0, 1)])
    for seite in (-1, 1):
        t, reihe, bis = 1., 0, int(rng.integers(2, 5))
        while t < L[-1] - 7:
            b = float(rng.uniform(*z["breite"])); m = an(t + b / 2); r = an(t + b) - an(t); r = r / np.hypot(*r); s = np.array([-r[1], r[0]]) * seite; haus = None
            for q in e["bloecke"]:
                if np.hypot(*(q["m"] - m)) > 160: continue
                d = np.arange(w["breite"] / 2, w["breite"] / 2 + 22, .5); da = np.flatnonzero(_in(q["p"], m + s * d[:, None]))
                if not len(da): continue
                for vor in (.4, 1.4, 2.4, 3.4):
                    c = m + s * (d[da[0]] + vor + z["tief"] / 2); k = _eck(_rahmen(c, r), 0, 0, b, z["tief"])
                    if _in(q["p"], k).all(): haus = dict(m=c, p=k, block=q); break
                if haus: break
            if not haus: t += 2; reihe = 0; continue
            g = int(rng.choice((4, 5, 5, 5, 6))); giebel = rng.random() < .4; haus["block"]["nutz"] = "zeile"; x = s if giebel else r
            e["zeile"].append(dict(m=haus["m"], p=haus["p"], l=z["tief"] if giebel else b, b=b if giebel else z["tief"], w=float(np.arctan2(x[1], x[0])), h=round(g * z["hoehe"] + 1, 1), g=g, breit=b)); t += b; reihe += 1
            if reihe == bis: t += z["gasse"]; reihe, bis = 0, int(rng.integers(2, 5))


def nutzen(s, e):
    """Legt für jeden Block fest, was darin liegt, und zeichnet Grün, Grundstücke, Höfe und Uferzeile."""
    import gassen as GA
    n = e["name"]; rng = np.random.default_rng(GA.PLAN[n]["start"] + 100); B = s["bau"]["plaetze"]; g = e["gruen"] = dict(wege=[], wasser=[], beete=[], baum=[]); e["grund"], e["hof"], e["ufer"], e["zeile"] = [], [], [], []; W = {w["nr"]: w for w in s["wege"]}; ufer = cKDTree(V.gleich(W["B 11"]["p"], 3))
    # ringsum Gasse: kein Nachbar-Bauplatz, kein Bach, Fluss oder Gleis am Blockrand
    fremd = cKDTree(np.vstack([V.gleich(_zu(q["grund"]), 2) for q in B if not q["frei"]])); weit = cKDTree(np.vstack([V.gleich(p, 3) for p in s["baeche"][:-1]] + [V.gleich(w["p"], 3) for w in s["gleise"]])); fluss = cKDTree(V.gleich(s["fluss"], 4))
    for b in e["bloecke"]:
        q = V.gleich(_zu(b["p"]), 3); b["nutz"] = "haus"; b["m"] = b["p"].mean(0); b["uferweg"] = float(ufer.query(q)[0].min()); b["umrahmt"] = fremd.query(q)[0].min() > 4 and weit.query(q)[0].min() > 24 and fluss.query(q)[0].min() > 36 and b["uferweg"] > 30
    if n in ZEILE: _zeile(ZEILE[n], e, W, rng)
    gruen = [V.gleich(_zu(q["grund"]), 15) for q in B if q["art"] == "gruen"] + [V.gleich(_zu(np.asarray(s["kloster"]["park"])), 15)]; offen = [np.asarray(q["p"]).mean(0)[None] for q in s["plaetze"] + e["plaetze"]] + [q["mitte"][None] for q in B if q["art"] == "platz"]; garten = list(gruen)
    for zone, (np_, nq, ng) in ANZAHL[n].items():
        for art, zahl, da in (("park", np_, gruen), ("platz", nq, offen), ("garten", ng, garten)):
            lo, hi = GROESSE[art]; hi = 2.6 if n == "Westviertel" else hi      # dort sind alle Blöcke groß
            for _ in range(zahl):
                wahl = [b for b in e["bloecke"] if b["nutz"] == "haus" and b["zone"] == zone and b["umrahmt"] and lo <= b["ha"] <= hi and _in(b["p"], b["m"])[0] and _rand(b["p"], b["m"])[0] > (9 if art == "platz" else 15)]
                if not wahl: break
                t = cKDTree(np.vstack(da)); d = np.array([min(t.query(b["m"])[0], 420) for b in wahl]); gr = np.array([b["ha"] for b in wahl]); b = wahl[int(np.argmax(d * (1 if art != "platz" else (.3 - gr) + .6) * (np.minimum(gr, .7) + .5 if art == "park" else 1)))]; b["nutz"] = art; da.append(b["m"][None])
                if art != "platz": (garten if art == "park" else []).append(b["m"][None])
                _gruen(b["p"], art, g, rng)
    if n in EINZEL:
        wahl = [b for b in e["bloecke"] if b["zone"] == EINZEL[n] and b["nutz"] == "haus" and .5 < b["ha"] < 2.4]; da = []
        for _ in range(HOEFE[n]):
            kand = [b for b in wahl if b["nutz"] == "haus" and _hof(b["p"])]
            if not kand: break
            b = max(kand, key=lambda b: min([np.hypot(*(b["m"] - x)) for x in da] or [1e3 - b["m"][1] / 1e3])); b["nutz"] = "hof"; da.append(b["m"]); t = _hof(b["p"]); e["hof"].append(dict(p=b["p"], haus=t, m=b["m"])); c, r, l, br = GA._kasten(b["p"]); g["baum"] += [x for u in np.arange(-l / 2 + 8, l / 2 - 5, 11) for v in np.arange(-br / 2 + 8, br / 2 - 5, 11) for x in [_rahmen(c, r)(u, v)] if (abs(u) > 34 or abs(v) > 38) and _in(b["p"], x)[0] and _rand(b["p"], x)[0] > 5]
        for b in e["bloecke"]:
            if b["zone"] == EINZEL[n] and b["nutz"] == "haus":
                b["nutz"] = "einzel"; t = _grundstuecke(b["p"], rng); e["grund"] += t
                for q in t: g["baum"] += _baeume(q["p"], rng, 7, lambda x: q["haus"] is None or np.hypot(*(x - q["haus"]["m"])) > 12, 3, 9)[:2]
    # Uferzeile: die ersten 30 m hinter der Uferpromenade
    for b in e["bloecke"]:
        b["uferrand"] = 0.
        if b["uferweg"] > 34 or b["nutz"] not in ("haus", "einzel", "zeile"): continue
        R = GA.Bild((*np.floor(b["p"].min(0)) - 2, *np.ceil(b["p"].max(0)) + 2), 1); m = R.flaeche(b["p"]); d = ufer.query(np.c_[R.X.ravel(), R.Y.ravel()])[0].reshape(m.shape); z = m & (d < max(b["uferweg"], 22) + UFERZEILE); from scipy import ndimage as nd
        if z.sum() < 200: continue
        tief = GA.PLAN[n]["zonen"][b["zone"]][6][1]; rand = m & (nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] <= tief); b["uferrand"] = float(b["rand"] * (rand & z).sum() / max(1, rand.sum())); from karte import duenn; e["ufer"] += [duenn(q, .6)[:-1] for q in R.ringe(z, 1) if GA._fl(q) > 200]
    g["baum"] = np.array(g["baum"]) if g["baum"] else np.zeros((0, 2))


def pruefen(e):
    """Stehen Häuser auf ihrem Grundstück, liegt Grün in seinem Block, hat das Viertel einen Marktplatz?"""
    f = []
    if e["name"] != "Altstadt" and not any("Marktplatz" in q["name"] for q in e["plaetze"]): f.append("kein Marktplatz")
    ohne = sum(q["haus"] is None for q in e["grund"])
    if e["grund"] and ohne > .2 * len(e["grund"]): f.append(("Grundstücke ohne Haus", ohne, len(e["grund"])))
    soll = [sum(z[i] for z in ANZAHL[e["name"]].values()) for i in range(3)]; ist = [sum(b["nutz"] == a for b in e["bloecke"]) for a in ("park", "platz", "garten")]
    if ist[0] < 1 or ist[2] < min(1, soll[2]) or sum(ist) < .6 * sum(soll): f.append(("zu wenig Grün", ist, soll))
    for b in e["bloecke"]:
        if b["nutz"] in ("park", "garten", "platz") and not b["umrahmt"]: f.append(("Grün nicht umrahmt", b["m"].round().tolist()))
    return f


def werte(e):
    n = {a: [b["ha"] for b in e["bloecke"] if b["nutz"] == a] for a in ("park", "garten", "platz")}; return dict({a: dict(anzahl=len(h), ha=round(float(sum(h)), 1)) for a, h in n.items()}, einzelhaeuser=sum(q["haus"] is not None for q in e["grund"]), grundstueck_m2=int(round(np.median([q["ha"] for q in e["grund"]]) * 1e4, -1)) if e["grund"] else 0, hoefe=len(e["hof"]), uferzeile_ha=round(float(sum(_f(p) for p in e["ufer"])) / 1e4, 1))
def _f(p): import gassen as GA; return GA._fl(p)


def zeichen(e):
    """Zeilen für die Zeichenerklärung des Viertelblatts: Farbe, Dicke, Text."""
    n = {b["nutz"] for b in e["bloecke"]}; return [(f, 26, t) for a, f, t in (("park", FARBE["park"], "Parkblock"), ("garten", FARBE["garten"], "Gartenblock"), ("platz", FARBE["platz"], "Kleiner Platz"), ("einzel", FARBE["einzel"], "Einfamilienhäuser mit Garten"), ("hof", FARBE["hof"], "Hof nur zum Wohnen")) if a in n] + ([("#8f8b84", 26, "Häuser wie in der Edinburgher Old Town")] if e["zeile"] else []) + ([("#f0b46a", 26, "Uferzeile: Läden, Lokale, kleine Pensionen")] if e["ufer"] else [])


def wahr(s, _pf):
    import haeuser as HA
    o = ['<g id="blocknutzung" stroke-linejoin="round">']; w = o.append
    for e in s["gassen"].values():
        g = e["gruen"]
        for b in e["bloecke"]:
            if b["nutz"] in NAMEN: w(f'<!-- {NAMEN[b["nutz"]]}, {b["ha"]:.2f} ha, {e["name"]} (Entwurf) --><path fill="{FARBE[b["nutz"]]}" stroke="{"#4d7f39" if b["nutz"] != "platz" else "#a08a62"}" stroke-width="1.2" d="{_pf(b["p"], True)}"/>')
        if e["grund"]: w("".join(f'<path fill="{FARBE["einzel"]}" d="{_pf(b["p"], True)}"/>' for b in e["bloecke"] if b["nutz"] == "einzel"))
        if e["grund"]: w(f'<!-- {len(e["grund"])} Grundstücke mit Einfamilienhäusern, {e["name"]} (Entwurf) --><path fill="{FARBE["einzel"]}" stroke="#7c9160" stroke-width=".7" d="{"".join(_pf(q["p"], True) for q in e["grund"])}"/>')
        for q in e["hof"]: w(f'<!-- Wohnhof ohne Landwirtschaft, {e["name"]} (Entwurf) --><path fill="{FARBE["hof"]}" stroke="#6f8a50" stroke-width="1.4" d="{_pf(q["p"], True)}"/>')
        if e["ufer"]: w(f'<!-- Uferzeile: Läden, Restaurants, Cafés, Bars und kleine Pensionen, {e["name"]} (Entwurf) --><path fill="#f0b46a" stroke="#9a6224" stroke-width="1" d="{"".join(_pf(p, True) for p in e["ufer"])}"/>')
        if g["beete"]: w(f'<path fill="#8fae5a" stroke="#6b8a3c" stroke-width=".4" d="{"".join(_pf(p, True, .05) for p in g["beete"])}"/>')
        for b, p in g["wege"]: w(f'<path fill="none" stroke="#f3ead2" stroke-width="{b}" d="{_pf(p)}"/>')
        if g["wasser"]: w(f'<path fill="#7fb2d6" d="{"".join(_pf(p, True) for p in g["wasser"])}"/>')
        h = [q["haus"] for q in e["grund"] if q["haus"]] + [t for q in e["hof"] for t in q["haus"]]
        if e["zeile"]: w(f'<!-- {len(e["zeile"])} schmale Steinhäuser wie in der Edinburgher Old Town, 4 bis 6 Geschosse, {e["name"]} (Wunsch von Simon, Entwurf) --><path fill="#8f8b84" stroke="#2f2c29" stroke-width=".6" d="{"".join(_pf(t["p"], True, .05) for t in e["zeile"])}"/>')
        w(HA.wahr(e, _pf))
        if h: w(f'<!-- Häuser --><path fill="#a8543c" stroke="#4a241a" stroke-width=".5" d="{"".join(_pf(t["p"], True, .05) for t in h)}"/>')
        if len(g["baum"]): w('<path fill="none" stroke="#4f7d3b" stroke-width="5" stroke-linecap="round" d="' + "".join(f"M{x:.0f},{y:.0f}h.1" for x, y in g["baum"]) + '"/>')
    w("</g>"); return "\n".join(o)


def staende(s):
    """Marktstände auf den Marktplätzen: kleine Kästen in Reihen, nur für die 3D-Ansicht."""
    aus = []
    for e in s["gassen"].values():
        for q in e["plaetze"]:
            if "Marktplatz" not in q["name"]: continue
            p = q["p"]; c = p.mean(0); r = p[1] - p[0]; l = np.hypot(*r); r = r / l; b = np.hypot(*(p[2] - p[1])); f = _rahmen(c, r)
            for i, u in enumerate(np.arange(-l / 2 + 12, l / 2 - 10, 9)):
                for j, v in enumerate((-b * .28, b * .28)): m = f(u, v); aus.append([round(float(m[0]), 1), round(float(m[1]), 1), 5, 3.2, round(float(np.arctan2(r[1], r[0])), 3), 3, ("#c8574a", "#e8d9a8", "#4f86b0")[(i + j) % 3]])
    return aus


def ansicht(s, _pf):
    """Für die 3D-Ansicht: Flächen, Wege und Häuser mit Satteldach (x, y, Länge, Breite, Drehung, Traufhöhe)."""
    fl, wege, haus, stein = [], [], [], []; sam = {}
    roh = lambda t: [round(float(t["m"][0]), 1), round(float(t["m"][1]), 1), round(float(t["l"]), 1), round(float(t["b"]), 1), round(float(t["w"]), 2), t["h"]]
    for e in s["gassen"].values():
        if e["bauten"]: sam.setdefault("#b9b585", []).extend(_pf(b["p"], True, .5) for b in e["bloecke"] if b["nutz"] in ("haus", "zeile"))
        for b in e["bloecke"]:
            if b["nutz"] not in ("haus", "zeile"): sam.setdefault({"park": "#7fae5e", "garten": "#98b866", "platz": "#eadcbb", "einzel": "#a6bd7c", "hof": "#98b070"}[b["nutz"]], []).append(_pf(b["p"], True, .5))
        for c, l in (("#d9a25e", e["ufer"]), ("#6c8f43", e["gruen"]["beete"]), ("#6fa0c4", e["gruen"]["wasser"])): sam.setdefault(c, []).extend(_pf(p, True, .3) for p in l)
        for b, p in e["gruen"]["wege"]: wege.append(["#e6d8b6", b, _pf(p)])
        for t in [q["haus"] for q in e["grund"] if q["haus"]] + [t for q in e["hof"] for t in q["haus"]]: haus += roh(t)
        for t in e["zeile"]: stein += roh(t)
    return dict(flaechen=[[c, "".join(d)] for c, d in sam.items() if d], wege=wege, haus=haus, stein=stein)
