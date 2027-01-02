"""Karte Bergsee: Häuser in den dichten Blöcken, Viertel für Viertel. Gezeichnet sind Altstadt, Klosterviertel, Barockviertel, Südviertel, Theaterviertel, Bahnhofsviertel, Hafenviertel, Kurviertel und der Teil des Ostviertels am See.

Vorgabe (Simon, 01.01.2027, 22:53, 22:58 und 23:27): Die Altstadt wird „malerisch schön mit Fachwerk, aber nicht nur“, dazu Steinhäuser an Dom und Marktplatz und Renaissancegiebel an der Einkaufsstraße. Die Stadt bleibt flach: ein bis drei Geschosse weniger als üblich.
Im Klosterviertel stehen dicht am Kloster romanische Steinhäuser, weiter außen Häuser im Rundbogenstil des 19. Jahrhunderts (Simon, 01.01.2027, 22:53 und 22:58).
Im Barockviertel stehen barocke Bürgerhäuser mit Mansarddach in geraden Reihen, an den breiten Straßen dazwischen Palais („Barock ist klar“, Simon, 01.01.2027, 22:53).
Im Südviertel stehen Art-déco-Häuser mit flachen Dächern geschlossen um Höfe, an manchen Ecken mit Stufenturm (Simon, 01.01.2027, 22:53).
Im Theaterviertel stehen Beaux-Arts-Häuser aus hellem Stein in strengen Achsen, an Oper, Museum und breiten Straßen Palais mit Säulen, an manchen Ecken Häuser mit Kuppel (Simon, 01.01.2027, 22:58: „Ja. Das passt so.“).
Im Bahnhofsviertel stehen Mietshäuser der Gründerzeit, an Boulevards, Arenastraße und Passagenstraße Geschäftshäuser mit Läden, an manchen Ecken Häuser mit Türmchen („Das Bahnhofsviertel wird im Stile der Gründerzeit.“, Simon, 01.01.2027, 22:53).
Im Hafenviertel stehen helle Häuser der Belle Époque mit Mansarddach und Balkonen, an den Hauptstraßen Hotels und Kaufhäuser. Im Ostviertel am See stehen neugotische Villen und Reihenhäuser aus rotem Backstein (Simon, 01.01.2027, 22:53 und 22:58).
Im Kurviertel stehen weiße Villen im antiken Historismus mit Säulen, manche um einen Innenhof, alle frei in Gärten (Simon, 01.01.2027, 22:53 und 22:58).
An der Uferpromenade gibt es nur Läden, Lokale und kleine Pensionen (Simon, 01.01.2027, 22:25).
Alle Häuser sind dem Stil entsprechend reich verziert. Das steht in den Notizen und wird nicht gezeichnet (Simon, 02.01.2027, 08:20).
So entsteht ein Block: Die Häuser stehen mit der Front an der Gasse, Haus an Haus, ab und zu mit einer Hofeinfahrt. Hinten bleiben Höfe und Gärten. Gleiche Gassen, gleiches Ergebnis. Maße sind Vorschläge von Claude (Entwurf). 1 Einheit = 1 m.
"""
import numpy as np
from scipy.spatial import cKDTree
import verkehr as V, bloecke as BL

# je Viertel und Zone: Breite von bis, Tiefe von bis, Geschosse zur Auswahl, Anteil mit Hofeinfahrt daneben
MASSE = {"Altstadt": {0: ((6.2, 8.8), (10, 12.5), (2, 2, 2, 3, 3), .22), 1: ((9.5, 14.5), (11, 13), (2, 2, 3, 3, 3, 4), .26)},
         "Klosterviertel": {"romanisch": ((7, 10.5), (9.5, 12), (2, 2, 2, 3), .25), "rundbogen": ((12, 17), (11, 13.5), (2, 2, 2, 2, 3), 1)},
         "Barockviertel": {0: ((9.5, 14.5), (11, 13), (2, 3, 3, 3, 4), .2)},
         "Südviertel": {0: ((15, 21), (11.5, 13.5), (3, 3, 3, 4), .22)},
         "Theaterviertel": {0: ((16, 22), (12, 14), (3, 3, 4, 4), .2)},
         "Bahnhofsviertel": {0: ((16, 22), (12, 14), (3, 3, 4, 4), .22)},
         "Hafenviertel": {0: ((15, 21), (12, 14), (3, 3, 4, 4), .2)},
         "Ostviertel": {"villa": ((13, 17), (11, 14), (2, 2, 3), 1), "reihe": ((7.5, 10), (10.5, 12), (2, 2, 2, 3), .15)},
         "Kurviertel": {0: ((15, 20), (12.5, 15.5), (2, 2, 3), 1)}}
ATRIUM = ((21, 26), (18, 22), .3)      # Breite, Tiefe und Anteil der Villen mit Innenhof im Kurviertel
VORGARTEN = 5      # so weit stehen die Villen im Kurviertel hinter der Straße
HOTEL = ((26, 34), (14.5, 17), .5)      # Breite, Tiefe und Anteil der Hotels und Kaufhäuser an den Hauptstraßen im Hafenviertel
UFERHAUS = (2, 2, 3)      # Geschosse an der Uferpromenade
TUERMCHEN = .4      # Anteil der langen Blockseiten an breiten Straßen im Bahnhofsviertel, an deren Anfang ein Eckhaus mit Türmchen steht
SAEULEN = ((25, 33), (14.5, 17), .12, .6)      # Breite, Tiefe, Anteil der Beaux-Arts-Palais an breiten Straßen und nahe Oper, Museum, Schauspielhaus, Bibliothek und Amphitheater
KUPPEL = .45      # Anteil der langen Blockseiten im Theaterviertel, an deren Anfang ein Eckhaus mit Kuppel steht
PALAIS = ((20, 27), (13.5, 15.5), .16)      # Breite, Tiefe und Anteil der Palais an Hauptstraßen und Boulevards im Barockviertel
ECKTURM = .4      # Anteil der langen Blockseiten im Südviertel, an deren Anfang ein Haus mit Stufenturm steht
ABSTAND = (24, 48)      # Gartenabstand neben den freistehenden Häusern im Rundbogenstil
# Stil: Name, Dachfarbe auf der Karte, Anteil mit Giebel zur Straße
STIL = [("Fachwerk", "#a84e36", .5), ("Gotisches Steinhaus", "#77736e", .7), ("Renaissancehaus", "#cf8a3f", .85), ("Verputztes Bürgerhaus", "#c4725a", .25), ("Romanisches Steinhaus", "#8a6a4a", .6), ("Haus im Rundbogenstil", "#d98a5c", .35), ("Barockes Bürgerhaus", "#b8604a", 0), ("Barockpalais", "#5d6e88", 0), ("Art-déco-Haus", "#5f9f98", 0), ("Art-déco-Eckhaus mit Stufenturm", "#d6a53c", 0), ("Beaux-Arts-Haus", "#a8906a", 0), ("Beaux-Arts-Palais mit Säulen", "#8c5a7c", 0), ("Beaux-Arts-Eckhaus mit Kuppel", "#3f8f86", 0), ("Mietshaus der Gründerzeit", "#a9636d", 0), ("Geschäftshaus der Gründerzeit mit Läden", "#d48f4c", 0), ("Gründerzeit-Eckhaus mit Türmchen", "#56699c", 0), ("Haus der Belle Époque", "#c98792", 0), ("Hotel oder Kaufhaus der Belle Époque", "#7a4f86", 0), ("Laden, Lokal oder Pension am Ufer", "#e0a04a", .3), ("Neugotische Villa", "#8f2f2a", .5), ("Neugotisches Reihenhaus", "#c8664a", .6), ("Neugotisches Haus am Ufer", "#e0a04a", .6), ("Antike Villa mit Säulenvorbau", "#d39a5a", 0), ("Antike Villa mit Innenhof", "#a8505c", 0), ("Antikes Haus am Ufer", "#5f8f9e", 0)]
HOF, NAH_PLATZ, NAH_EINKAUF, NAH_KLOSTER, ETAGE = "#d5d3a6", 22, 20, 115, 2.9      # Farbe der Höfe; so nah an Dom und Markt stehen Steinhäuser, so nah an der Einkaufsstraße Renaissancehäuser, so nah am Kloster romanische Häuser


def _frei(a, b):
    """Stehen zwei Häuser frei voneinander? Trennachsen der beiden Rechtecke."""
    for p in (a, b):
        for i in (0, 1):
            e = p[i + 1] - p[i]; n = np.array([-e[1], e[0]]) / np.hypot(*e); u, v = a @ n, b @ n
            if u.max() <= v.min() + .06 or v.max() <= u.min() + .06: return True
    return False


def _merk(o):
    """Ein Hindernis mit Mitte und Reichweite, damit nur nahe Häuser genau geprüft werden."""
    (x0, y0), (x1, y1) = o.min(0), o.max(0); return o, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 16, (y1 - y0) / 2 + 16


def _seiten(p):
    """Zerlegt den Rand eines Blocks an den Ecken in Seiten, je als Punkte im Abstand von einem halben Meter."""
    q = V.gleich(BL._zu(p), .5)[:-1]; n = len(q); k = 8; a = q - np.roll(q, k, 0); b = np.roll(q, -k, 0) - q; w = np.abs((np.degrees(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))); ecken = []
    for i in np.argsort(-w):
        if w[i] < 32 or len(ecken) > 9: break
        if all(min(abs(i - j), n - abs(i - j)) > 14 for j in ecken): ecken.append(int(i))
    ecken = sorted(ecken) or [0]; aus = []
    for i, j in zip(ecken, ecken[1:] + [ecken[0] + n]): aus.append(q[np.arange(i, j + 1) % n])
    return sorted(aus, key=len, reverse=True)


def _haus(q, t, b, tief, dreh, im, da, luft=0, zurueck=0):
    """Ein Haus mit der Front von t bis t + b auf der Seite q, oder None, wenn es dort nicht hinpasst. luft ist der Mindestabstand zum nächsten Haus, zurueck die Tiefe des Vorgartens."""
    i, j = int(round(t * 2)), int(round((t + b) * 2))
    if j >= len(q): return None
    r = q[j] - q[i]; l = np.hypot(*r)
    if l < b * .9: return None
    r = r / l; s = np.array([-r[1], r[0]]) * dreh; vor = max(0, float(((q[i:j + 1] - q[i]) @ s).max())) + .15
    if vor > 2.2: return None
    vor += zurueck
    for f in (1, .85, .72):
        m = (q[i] + q[j]) / 2 + s * (vor + tief * f / 2); p = BL._eck(BL._rahmen(m, r), 0, 0, l - .04, tief * f); innen = p + (m - p) * .02; um = BL._eck(BL._rahmen(m, r), 0, 0, l + 2 * luft, tief * f + 2 * luft) if luft else p
        if im(innen) and all(_frei(um, o) for o, x, y, a, c in da if abs(x - m[0]) < a and abs(y - m[1]) < c): return dict(m=m, p=p, r=r, s=s, front=(q[i] + q[j]) / 2, breit=l - .04, tief=tief * f)
    return None


def KLOSTER(s):
    """Klosterplatz, Kirche, Klausur und Wirtschaftshof: Was nah daran liegt, ist romanisch."""
    return [s["kloster"][k] for k in ("kirche", "klausur", "hof")] + [q["p"] for q in s["plaetze"] if q["name"] == "Klosterplatz"]


def BACH(s): return [b["p"] if isinstance(b, dict) else b for b in s["baeche"]]


def anlegen(s, e, start):
    """Füllt die Ränder aller Wohnblöcke eines Viertels mit Häusern."""
    import gassen as GA
    n = e["name"]; rng = np.random.default_rng(start); e["bauten"] = []
    if n not in MASSE: return
    B = [q for q in s["bau"]["plaetze"] if not q["frei"]]; dom = [np.asarray(q["p"]) for q in s["plaetze"] if q["name"] == "Domplatz"] + [q["grund"] for q in B if q["name"] in ("Marktplatz", "Domgarten")]; stein = cKDTree(np.vstack([V.gleich(BL._zu(p), 2) for p in dom])); kauf = cKDTree(V.gleich(s["bau"]["einkauf"], 2)); ufer = cKDTree(V.gleich(next(w for w in s["wege"] if w["nr"] == "B 11")["p"], 3)); boul = cKDTree(np.vstack([V.gleich(w["p"], 3) for w in s["wege"] if w["art"] == "boulevard"]))
    alt = n == "Altstadt"; K = s["kloster"]; kloster = cKDTree(np.vstack([V.gleich(BL._zu(np.asarray(p)), 3) for p in KLOSTER(s)])); barock, deco = n == "Barockviertel", n == "Südviertel"; beaux = n == "Theaterviertel"; gruender = n == "Bahnhofsviertel"; belle, ost = n == "Hafenviertel", n == "Ostviertel"; kur = n == "Kurviertel"; neu_ = beaux or gruender or belle or ost or kur; reihe = alt or barock or deco or neu_
    kultur = cKDTree(np.vstack([V.gleich(BL._zu(q["grund"]), 3) for q in B if q["name"] in ("Oper", "Großes Museum", "Schauspielhaus", "Stadtbibliothek und Volkshochschule", "Römisches Amphitheater")]))
    park = cKDTree(np.vstack([V.gleich(BL._zu(next(q["grund"] for q in B if q["name"] == "Stadtpark")), 2)] + [V.gleich(np.asarray(p), 2) for p in BACH(s)]) if barock else np.vstack([V.gleich(np.asarray(p), 2) for p in BACH(s)]) if deco or neu_ else V.gleich(BL._zu(np.asarray(K["park"])), 2)); breit = cKDTree(np.vstack([V.gleich(np.asarray(w["p"])[:, :2], 3) for w in s["wege"] if w["art"] == "boulevard"] + [V.gleich(np.asarray(w["p"])[:, :2], 3) for w in e["wege"] if w["art"] == "haupt"]))
    am_ufer = lambda h: bool(ufer.query(h["m"])[0] < BL.UFERZEILE + 22)
    hotel = cKDTree(np.vstack([V.gleich(np.asarray(w["p"])[:, :2], 2) for w in e["wege"] if w["name"] in ("Hafenstraße", "Stadionstraße", "Seehotelstraße", "Kaufhausstraße")])) if belle else None
    laden = [(cKDTree(V.gleich(np.asarray(w["p"])[:, :2], 2)), w.get("breite", w.get("b")) / 2 + 7) for w in s["wege"] + e["wege"] if w["art"] == "boulevard" or w.get("name") in ("Arenastraße", "Passagenstraße")] if gruender else []      # an diesen Straßen stehen Geschäftshäuser
    for b in e["bloecke"]:
        if b["nutz"] not in ("haus", "zeile"): continue
        rom = not reihe and np.min(kloster.query(b["p"])[0]) < NAH_KLOSTER; (b0, b1), (t0, t1), ge, hof = MASSE[n]["villa" if ost else b["zone"] if reihe else "romanisch" if rom else "rundbogen"]; p = b["p"]; luft = 7 if not (reihe or rom) else 0; dreh = 1 if (p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)).sum() > 0 else -1; schmal = GA._kasten(p)[3]; im = (lambda x: BL._in(p, x).all() and BL._in(p, x + (x.mean(0) - x) * .04).all()) if neu_ else lambda x: BL._in(p, x).all()
        da = [_merk(o) for o in [q["p"] for q in e["zeile"] if np.hypot(*(q["m"] - b["m"])) < 160] + [q["grund"] for q in B if np.hypot(*(q["mitte"] - b["m"])) < 320]]; neu = []
        tief = min(t1, max(6.5, schmal * (.42 if schmal > 24 else .8)))
        for q in _seiten(p):
            L = (len(q) - 1) / 2; t = 0.
            if ost:      # Villen in Ufernähe und an den Boulevards, sonst Reihenhäuser
                villa = ufer.query(b["m"])[0] < 190 or boul.query(q[len(q) // 2])[0] < 45; (b0, b1), (t0, t1), ge, hof = MASSE[n]["villa" if villa else "reihe"]; luft = 4 if villa else 0; tief = t1
            if kur: luft = 4
            while t < L - b0 * .7:
                br = float(rng.uniform(b0, b1)); rest = L - t
                if rest < br + b0 * .8: br = rest - .5 if rest < b1 * 1.25 else rest / 2
                if not alt and park.query(q[min(len(q) - 1, int((t + br / 2) * 2))])[0] < (16 if barock or deco or neu_ else 7): t += 2; continue      # zu Klosterpark, Stadtpark und Bach hin liegen die Gärten
                if barock and rest > 34 and rng.random() < PALAIS[2] and breit.query(q[int((t + 12) * 2)])[0] < 27:
                    pb = float(rng.uniform(*PALAIS[0])); h = _haus(q, t, pb, min(schmal * .42, float(rng.uniform(*PALAIS[1]))), dreh, im, da)
                    if h: h["palais"] = True; t += round(pb * 2) / 2; da.append(_merk(h["p"])); neu.append(h); continue
                kuppel = beaux and t < 1 and L > 45 and breit.query(q[0])[0] < 27 and rng.random() < KUPPEL
                if beaux and not kuppel and rest > 42 and rng.random() < SAEULEN[3 if kultur.query(q[int((t + 14) * 2)])[0] < 40 else 2] and (breit.query(q[int((t + 14) * 2)])[0] < 27 or kultur.query(q[int((t + 14) * 2)])[0] < 40):
                    pb = float(rng.uniform(*SAEULEN[0])); h = _haus(q, t, pb, min(schmal * .42, float(rng.uniform(*SAEULEN[1]))), dreh, im, da)
                    if h: h["palais"] = True; t += round(pb * 2) / 2; da.append(_merk(h["p"])); neu.append(h); continue
                if belle and rest > 44 and hotel.query(q[int((t + 15) * 2)])[0] < 14 and rng.random() < HOTEL[2]:
                    pb = float(rng.uniform(*HOTEL[0])); h = _haus(q, t, pb, min(schmal * .42, float(rng.uniform(*HOTEL[1]))), dreh, im, da)
                    if h: h["palais"] = True; t += round(pb * 2) / 2; da.append(_merk(h["p"])); neu.append(h); continue
                if kur and rest > 30 and schmal > 44 and rng.random() < ATRIUM[2]:
                    pb = float(rng.uniform(*ATRIUM[0])); h = _haus(q, t, pb, float(rng.uniform(*ATRIUM[1])), dreh, im, da, luft, VORGARTEN)
                    if h and h["tief"] > 16: h["palais"] = True; t += round(pb * 2) / 2 + float(rng.uniform(8, 18)); da.append(_merk(h["p"])); neu.append(h); continue
                if gruender: kuppel = t < 1 and L > 45 and breit.query(q[0])[0] < 27 and rng.random() < TUERMCHEN
                turm = deco and t < 1 and L > 45 and rng.random() < ECKTURM
                h = _haus(q, t, br, min(tief, float(rng.uniform(t0, t1))), dreh, im, da, luft, VORGARTEN * kur)
                if h is None and br > b0: h = _haus(q, t, b0, min(tief, t0), dreh, im, da, luft, VORGARTEN * kur); br = b0
                if h is None: t += 1; continue
                h["turm"] = turm or kuppel; h["ge"] = ge; h["villa"] = ost and villa
                t += round(br * 2) / 2; da.append(_merk(h["p"])); neu.append(h)
                if rng.random() < hof: t += float(rng.uniform(13, 28)) if ost and not luft else 3.5 if not luft else float(rng.uniform(*((9, 20) if ost else (8, 18) if kur else ABSTAND)))
        for h in neu:
            f = h["front"] + h["s"] * -4; d = stein.query(f)[0]; st = (24 if am_ufer(h) else 23 if h.get("palais") else 22) if kur else (7 if h.get("palais") else 6) if barock else (11 if h.get("palais") else 12 if h["turm"] else 10) if beaux else (15 if h["turm"] else 14 if any(k.query(h["front"])[0] < w for k, w in laden) else 13) if gruender else ((18 if am_ufer(h) else 17 if h.get("palais") else 16) if belle else 21 if am_ufer(h) else 19 if h["villa"] else 20) if belle or ost else (9 if h["turm"] else 8) if deco else (4 if rom else 5) if not alt else 1 if d < NAH_PLATZ else 2 if kauf.query(f)[0] < NAH_EINKAUF else 3 if rng.random() < (.12 if b["zone"] == 0 else .62 if boul.query(f)[0] < 45 else .38) else 0
            g = int(rng.choice((3, 3, 3, 4) if st in (1, 2) else (3,) if st == 7 else (4,) if st in (9, 12, 15) else (3,) if st == 11 else (4,) if st == 17 else (2,) if st == 23 else UFERHAUS if st in (18, 21, 24) else h.get("ge", ge))); giebel = h["breit"] < (12.5 if alt else 14) and rng.random() < STIL[st][2]; x = h["s"] if giebel else h["r"] * dreh; l, br = (h["tief"], h["breit"]) if giebel else (h["breit"], h["tief"])
            e["bauten"].append(dict(m=h["m"], p=h["p"], l=l, b=br, w=float(np.arctan2(x[1], x[0])), h=round(g * ETAGE + .6, 1), g=g, stil=st, giebel=bool(giebel), zone=b["zone"], ufer=am_ufer(h), breit=h["breit"], tief=h["tief"], vorn=h["s"], block=b))
        # Bäume in den Höfen
        if neu:
            nah = [h["p"] for h in neu]; kreis = cKDTree(np.vstack([V.gleich(BL._zu(x), 1.5) for x, *_ in da])); x = [v for v in BL._baeume(p, rng, int(b["ha"] * 60), lambda v: kreis.query(v)[0] > 4.5 and not any(BL._in(a, v)[0] for a in nah), 5, 9)][:5 if not luft and not rom else 16]
            if x: e["gruen"]["baum"] = np.vstack([e["gruen"]["baum"], x]) if len(e["gruen"]["baum"]) else np.array(x)


def pruefen(s, e):
    """Kein Haus auf einem anderen, auf einem Bauplatz oder außerhalb seines Blocks."""
    H = e["bauten"]; fehler = []
    if not H: return fehler
    M = np.array([h["m"] for h in H]); t = cKDTree(M)
    for i, j in t.query_pairs(22):
        if not _frei(H[i]["p"], H[j]["p"]): fehler.append(("Häuser überlappen", M[i].round().tolist()))
    for q in [q["grund"] for q in s["bau"]["plaetze"] if not q["frei"]] + [z["p"] for z in e["zeile"]]:
        for i in t.query_ball_point(q.mean(0), 340):
            if not _frei(H[i]["p"], q): fehler.append(("Haus auf Bauplatz", M[i].round().tolist()))
    for h in H:
        if not BL._in(h["block"]["p"], h["p"] + (h["m"] - h["p"]) * .05).all(): fehler.append(("Haus ragt aus dem Block", h["m"].round().tolist()))
    return fehler


def zonen(e, i): return [h for h in e["bauten"] if h["zone"] == i]


def wahr(e, _pf):
    """Häuser nach Stil in der Dachfarbe, dazu der First."""
    o = []
    for st, (name, farbe, _) in enumerate(STIL):
        H = [h for h in e["bauten"] if h["stil"] == st]
        if H: o.append(f'<!-- {len(H)} Häuser: {name}, {e["name"]} (Entwurf) --><path fill="{farbe}" stroke="#3a211a" stroke-width=".45" d="{"".join(_pf(h["p"], True, .05) for h in H)}"/>')
    if (H := [h for h in e["bauten"] if h["stil"] == 23]): o.append(f'<!-- {len(H)} Innenhöfe der Villen --><path fill="{HOF}" stroke="#3a211a" stroke-width=".45" d="{"".join(_pf(h["m"] + (h["p"] - h["m"]) * .36, True, .05) for h in H)}"/>')
    f = lambda h: np.array([h["m"] + k * h["l"] / 2 * np.array([np.cos(h["w"]), np.sin(h["w"])]) for k in (-1, 1)])
    if e["bauten"]: o.append(f'<!-- Dachfirste --><path fill="none" stroke="#3a211a" stroke-opacity=".55" stroke-width=".4" d="{"".join(_pf(f(h)) for h in e["bauten"] if h["stil"] != 23)}"/>')
    return "".join(o)


def zeichen(e): return [(f, 26, n) for i, (n, f, _) in enumerate(STIL) if any(h["stil"] == i for h in e["bauten"])]


def ansicht(s):
    """Für die 3D-Ansicht: x, y, Länge am First, Breite, Drehung, Traufhöhe, Geschosse, Stil (+100 = Giebel zur Straße, +200 und +400 = Seite am Anfang oder Ende steht frei). Die Straße liegt am Anfang der Länge, wenn der Giebel vorn ist, sonst am Anfang der Breite."""
    aus = []
    for e in s["gassen"].values():
        if not e["bauten"]: continue
        nah = cKDTree([h["m"] for h in e["bauten"]])
        for h in e["bauten"]:
            r = np.array([np.cos(h["w"]), np.sin(h["w"])]); q, l = (np.array([-r[1], r[0]]), h["b"]) if h["giebel"] else (r, h["l"])
            frei = [not any(BL._in(e["bauten"][j]["p"], h["m"] + k * q * (l / 2 + 4))[0] for j in nah.query_ball_point(h["m"] + k * q * (l / 2 + 4), 11)) for k in (-1, 1)]; aus += [round(float(h["m"][0]), 1), round(float(h["m"][1]), 1), round(h["l"], 1), round(h["b"], 1), round(h["w"], 2), h["h"], h["g"], h["stil"] + 100 * h["giebel"] + 200 * frei[0] + 400 * frei[1]]
    return aus


def werte(e):
    H = e["bauten"]; return dict(haeuser=len(H), stile={n: sum(h["stil"] == i for h in H) for i, (n, *_) in enumerate(STIL) if any(h["stil"] == i for h in H)}, geschosse=round(float(np.mean([h["g"] for h in H])), 2), grundflaeche_ha=round(sum(h["l"] * h["b"] for h in H) / 1e4, 1)) if H else {}
