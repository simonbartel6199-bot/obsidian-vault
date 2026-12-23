#!/usr/bin/env python3
"""Wetter im Tal, Tag für Tag, aus dem Klima des Natur- und Klimabands. Deterministisch.

Aufrufe im Ordner Werkzeuge:
  python3 wetter.py chronik --bis "2026-12-20 17:45"
        schreibt ../Erzählgrundlagen/Wetterchronik_Firbrook.md (Teil unter der Kopfzeile): jeder Tag ab dem
        Beginn der Rechnung bis zum Tag der Zeit der Geschichte
  python3 wetter.py blatt --ab "2026-12-20 17:45" [--tage 7]
        druckt das vorgeschlagene Wetter der nächsten Tage (für sport.py, Tagesblatt)
  python3 wetter.py pruefen [--jahre 20]
        rechnet viele Winter und vergleicht mit dem Natur- und Klimaband (Neuschnee, Schneehöhe, Tage mit Schneedecke)

Gerechnet wird für die Stadt im Talboden (ca. 1.010 m) und das Vorland (ca. 860 m), ab dem 1. September vor der Zeit
der Geschichte, damit Schneedecke und Wetterlage eingeschwungen sind. Jeder Tag hat einen festen Zufallswert; was
schon gerechnet ist, ändert sich nicht, außer eine Festlegung greift ein.

Festlegungen aus der Geschichte (Tabelle „Aus der Geschichte“ im Kopf der Wetterchronik) gelten für ihren Tag; die
Tage danach rechnen von dort weiter (Schneedecke, Wetterlage). Formen, mehrere mit Semikolon:
  „Schnee“, „Regen“, „trocken“, „Nebel“, „Hochnebel“, „klar“, „sonnig“, „bewölkt“, „Föhn“, „Gewitter“, „Sturm“,
  „Neuschnee 20 cm“, „Schneehöhe 60 cm“, „−8 °C“ (Temperatur zur Uhrzeit der Zeile), „Höchstwert 2 °C“, „Tiefstwert −14 °C“."""
import os, re, sys, math, random, hashlib, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_gemeinsam as SG

HIER = os.path.dirname(os.path.abspath(__file__))
ERZ = os.path.join(HIER, "..", "Erzählgrundlagen")
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
MARKE = "<!-- ab hier erzeugt von Werkzeuge/wetter.py -->"

# Klima Tal (Natur- und Klimaband, Kapitel 1): Jahresmittel ca. 5,0 °C, Januar ca. −5,0 °C, Juli ca. 14,5 °C,
# ca. 1.400 mm; Vorland ca. 1,5 °C wärmer im Winter, ca. 1 °C im Sommer, ca. 1.150 mm.
def normal_t(tag):
    d = tag.timetuple().tm_yday
    return 5.6 - 9.75 * math.cos(2 * math.pi * (d - 17) / 365.25)

def nass_p(tag):
    """Wahrscheinlichkeit für einen nassen Tag: im Sommer mehr (Gewitter), im Herbst weniger (schönste Zeit)."""
    m = tag.month
    return {1: .42, 2: .40, 3: .44, 4: .46, 5: .50, 6: .55, 7: .55, 8: .54, 9: .26, 10: .26, 11: .42, 12: .44}[m]

def menge_mm(tag):
    m = tag.month
    return {1: 7.6, 2: 7.6, 3: 8.1, 4: 8.1, 5: 9.2, 6: 11.4, 7: 12.5, 8: 12.0, 9: 12.5, 10: 11.5, 11: 9.2, 12: 8.1}[m]

def rng(*teile):
    return random.Random(int(hashlib.sha256("|".join(map(str, teile)).encode()).hexdigest()[:12], 16))


def fest_lesen():
    out = {}
    for f in SG.festlegungen("Wetterchronik_Firbrook.md"):
        out.setdefault(f["datum"], []).append(f)
    return out


def tag_rechnen(tag, zustand, fest):
    r = rng("wetter", tag.isoformat())
    # Wetterlage: nass oder trocken, mit Erhaltungsneigung
    p = nass_p(tag)
    p = min(0.9, p + 0.22) if zustand["nass"] else max(0.08, p - 0.18)
    nass = r.random() < p
    # Temperaturabweichung, träge (Großwetterlage)
    zustand["abw"] = 0.78 * zustand["abw"] + r.gauss(0, 2.1)
    foehn = (tag.month in (3, 4, 10, 11, 12, 1, 2)) and not nass and r.random() < 0.018
    sturm = tag.month in (3, 4, 10, 11) and nass and r.random() < 0.06
    gewitter = tag.month in (6, 7, 8) and r.random() < 0.28
    if gewitter: nass = nass or r.random() < 0.8
    wolken = "bedeckt" if nass else r.choices(["klar", "heiter", "wolkig", "bedeckt"], [4, 3, 2, 1.2])[0]
    tm = normal_t(tag) + zustand["abw"] + (7 if foehn else 0)
    spanne = {"klar": 11, "heiter": 9.5, "wolkig": 7, "bedeckt": 4.5}[wolken]
    winter = tag.month in (11, 12, 1, 2, 3)
    if winter and wolken in ("klar", "heiter") and not foehn: tm -= 0.8; spanne += 1.0   # Kaltluftsee
    if zustand["schnee"] > 20 and not foehn: spanne = min(spanne, 9.0)   # Schneedecke dämpft den Tagesgang
    if zustand["schnee"] > 20 and wolken in ("klar", "heiter"): tm -= 1.0
    tmax = tm + spanne / 2; tmin = tm - spanne / 2
    # Klare, windstille Winternächte über Schnee: Ausstrahlung, die Kälte sammelt sich im Kessel (Band: −15 bis −25 °C)
    klar_nacht = winter and not foehn and wolken in ("klar", "heiter") and zustand["schnee"] > 10
    zustand["klar_folge"] = zustand.get("klar_folge", 0) + 1 if klar_nacht else 0
    if klar_nacht:
        tmin -= (3.0 if wolken == "klar" else 1.5) + 1.5 * min(zustand["klar_folge"] - 1, 3) + r.random() * 3.0
        tmax += 1.0   # die Mittagssonne über der Inversion; das Tagesmittel bleibt beim Band
    mm = round(r.expovariate(1 / (menge_mm(tag) * 0.83)), 1) if nass else 0.0
    if gewitter and nass and tag.month in (6, 7, 8): mm = round(mm * 1.3, 1)
    neuschnee = 0
    art = "trocken"
    if mm < 1.0: mm = 0.0   # unter 1 mm zählt nicht als nasser Tag
    if mm > 0:
        if tm < -0.5 or (tm < 1.5 and r.random() < 0.6): art = "Schnee"; neuschnee = round(mm * (2.0 if tm < -4 else 1.7))
        elif tm < 2.5: art = "Schneeregen"; neuschnee = round(mm * 0.3)
        else: art = "Regen"
    nebel = winter and not nass and not foehn and wolken in ("klar", "heiter") and r.random() < 0.55 or \
        (tag.month in (9, 10) and not nass and r.random() < 0.35)
    nebel_bis = (f"{10 + r.randrange(3)}:{r.choice(['00', '30'])}" if winter else f"{9 + r.randrange(2)}:00") if nebel else ""
    if foehn: wind = "Föhn aus Süd"
    elif sturm: wind = "Sturm aus West"
    elif nass and mm > 0: wind = "mäßig aus West"
    elif winter: wind = "windstill"
    elif tag.month in (6, 7, 8): wind = "Talwind am Nachmittag"
    elif tag.month in (9, 10): wind = "ruhig, am Nachmittag leichter Talwind"
    else: wind = "schwach aus West"
    d = dict(tag=tag, art=art, wolken=wolken, tmin=tmin, tmax=tmax, mm=mm, neu=neuschnee, nebel=nebel_bis,
             foehn=foehn, sturm=sturm, gewitter=gewitter and nass and art == "Regen", wind=wind, fest=[])
    # Festlegungen
    temps = []   # Temperaturen zu einer Uhrzeit: alle zusammen erfüllen, nicht nur die letzte
    for f in fest.get(tag, []):
        d["fest"].append(f)
        for teil in [t.strip() for t in re.split(r";|\n", f["was"]) if t.strip()]:
            tl = teil.lower().replace("−", "-")
            zahl = re.search(r"(-?\d+(?:,\d+)?)\s*(cm|°)", tl)
            wert = float(zahl[1].replace(",", ".")) if zahl else None
            if tl.startswith("neuschnee") and wert is not None: d["neu"] = int(wert); d["art"] = "Schnee"; d["mm"] = max(d["mm"], wert)
            elif tl.startswith("schneehöhe") and wert is not None: zustand["fest_hoehe"] = wert
            elif tl.startswith("höchstwert") and wert is not None: d["tmin"] += wert - d["tmax"]; d["tmax"] = wert
            elif tl.startswith("tiefstwert") and wert is not None: d["tmax"] += wert - d["tmin"]; d["tmin"] = wert
            elif "°" in tl and wert is not None:
                h = (f["uhrzeit"].hour + f["uhrzeit"].minute / 60) if f["uhrzeit"] else 14
                temps.append((tagesgang_anteil(tag, h), wert))
            elif "schneeregen" in tl: d["art"] = "Schneeregen"; d["mm"] = d["mm"] or 4.0; d["neu"] = d["neu"] or 1
            elif "schnee" in tl: d["art"] = "Schnee"; d["mm"] = d["mm"] or 6.0; d["neu"] = d["neu"] or 6; d["wolken"] = "bedeckt"
            elif "regen" in tl or "gewitter" in tl:
                d["art"] = "Regen"; d["mm"] = d["mm"] or 6.0; d["neu"] = 0; d["wolken"] = "bedeckt"; d["gewitter"] = "gewitter" in tl
            elif "trocken" in tl: d["art"] = "trocken"; d["mm"] = 0.0; d["neu"] = 0
            elif "hochnebel" in tl or "nebel" in tl: d["nebel"] = d["nebel"] or "11:00"; d["art"] = d["art"] if d["mm"] else "trocken"
            elif "klar" in tl or "sonnig" in tl: d["wolken"] = "klar"; d["art"] = "trocken"; d["mm"] = 0.0; d["neu"] = 0
            elif "bewölkt" in tl or "bedeckt" in tl: d["wolken"] = "bedeckt"
            elif "föhn" in tl: d["foehn"] = True; d["wind"] = "Föhn aus Süd"; d["nebel"] = ""
            elif "sturm" in tl: d["sturm"] = True; d["wind"] = "Sturm aus West"
    if temps:
        a = [x for x, _ in temps]
        if len(temps) >= 2 and max(a) - min(a) >= 0.15:
            # Tiefstwert und Spanne so, dass alle festgelegten Temperaturen getroffen werden (kleinste Quadrate)
            n = len(temps); sa = sum(a); sw = sum(w for _, w in temps); saa = sum(x * x for x in a); saw = sum(x * w for x, w in temps)
            spanne = max(1.0, (n * saw - sa * sw) / (n * saa - sa * sa))
            tmin = (sw - spanne * sa) / n
            d["tmin"], d["tmax"] = tmin, tmin + spanne
        else:
            ist = sum(d["tmin"] + (d["tmax"] - d["tmin"]) * x for x in a) / len(a); soll = sum(w for _, w in temps) / len(temps)
            d["tmin"] += soll - ist; d["tmax"] += soll - ist
    zustand["nass"] = d["mm"] > 0.2
    # Schneedecke Stadt: Setzen, Schmelze nach Gradtagen, Regen auf Schnee
    s = zustand["schnee"]
    tmittel = (d["tmin"] + d["tmax"]) / 2
    s = s * 0.97 + d["neu"]
    schmelze = max(0, d["tmax"] - 0.5) * (0.9 if d["wolken"] in ("klar", "heiter") else 0.6) + (d["mm"] * 0.25 if d["art"] == "Regen" else 0)
    if d["foehn"]: schmelze *= 1.8
    s = max(0.0, s - schmelze * 1.2)
    if "fest_hoehe" in zustand: s = zustand.pop("fest_hoehe")
    zustand["schnee"] = s
    # Vorland: halb so viel Neuschnee, wärmer, schmilzt schneller
    v = zustand["schnee_v"] * 0.975 + d["neu"] * (0.5 if tmittel < 0.5 else 0.3)
    v = max(0.0, v - max(0, d["tmax"] + 1.2 - 0.5) * 0.9 * (1.8 if d["foehn"] else 1.0))
    zustand["schnee_v"] = v
    d["hoehe"] = round(s); d["hoehe_v"] = round(v)
    return d



_GANG = {}
def tagesgang_anteil(tag, h):
    """Anteil 0…1 zwischen Tiefst- und Höchstwert zur Uhrzeit h (Stunden, MEZ/MESZ). Am kältesten ist es, wenn die Sonne
    am Hauptplatz über die Grate kommt, am wärmsten etwa 2½ Stunden nach dem Sonnenhöchststand, spätestens eine Viertelstunde
    bevor sie hinter den Graten verschwindet; dazwischen steigt und fällt die Temperatur in Kosinusbögen."""
    if tag not in _GANG:
        import sonne
        st = lambda t: int(t.split(":")[0]) + int(t.split(":")[1]) / 60
        g = sonne.tagesgang(tag)["_min"]
        mittag = (g["aufgang_von"] + g["aufgang_bis"]) / 120
        a, b = sonne.zeiten("Hauptplatz", tag)
        tmin_h = st(a) if a else g["aufgang_von"] / 60 + 1
        tmax_h = mittag + 2.5
        if b: tmax_h = min(tmax_h, st(b) - 0.25)
        if tmax_h <= tmin_h + 1: tmax_h = tmin_h + 1
        _GANG[tag] = (tmin_h, tmax_h)
    tmin_h, tmax_h = _GANG[tag]
    if tmin_h <= h <= tmax_h:
        return (1 - math.cos(math.pi * (h - tmin_h) / (tmax_h - tmin_h))) / 2
    lang = 24 - (tmax_h - tmin_h)
    return (1 + math.cos(math.pi * ((h - tmax_h) % 24) / lang)) / 2

def rechnen(bis_tag, start=None):
    start = start or dt.date(bis_tag.year if bis_tag.month >= 9 else bis_tag.year - 1, 9, 1)
    fest = fest_lesen(); zustand = dict(nass=False, abw=0.0, schnee=0.0, schnee_v=0.0); out = []
    t = start
    while t <= bis_tag:
        out.append(tag_rechnen(t, zustand, fest)); t += dt.timedelta(days=1)
    return out


def wetterwort(d):
    if d["art"] == "Schnee": w = "Schneefall" if d["neu"] < 15 else "starker Schneefall"
    elif d["art"] == "Schneeregen": w = "Schneeregen"
    elif d["art"] == "Regen": w = "Gewitter" if d["gewitter"] else ("Regen" if d["mm"] < 15 else "kräftiger Regen")
    else: w = {"klar": "klar", "heiter": "heiter", "wolkig": "wolkig", "bedeckt": "bedeckt, trocken"}[d["wolken"]]
    if d["foehn"]: w = "Föhn, " + w
    return w


def grad(x):
    x = round(x)
    return f"{x + 0:.0f} °C".replace("-", "−")


def zeile(d):
    bes = []
    if d["nebel"]: bes.append(f"Nebel im Kessel bis {d['nebel']} Uhr")
    if d["sturm"]: bes.append("Sturm")
    if d["fest"]: bes.append("aus der Geschichte: " + "; ".join(f["was"] for f in d["fest"]))
    nied = f"{d['mm']:.0f} mm".replace(".", ",") if d["mm"] > 0.2 else "–"
    neu = f"{d['neu']} cm" if d["neu"] else "–"
    return (f"| {WT[d['tag'].weekday()]} {d['tag'].strftime('%d.%m.%Y')} | {wetterwort(d)} | {grad(d['tmin'])} / {grad(d['tmax'])} | "
            f"{nied} | {neu} | {d['hoehe']} cm / {d['hoehe_v']} cm | {d['wind']} | {'; '.join(bes)} |")


KOPF = ["| Datum | Wetter | Tiefst- / Höchstwert Stadt | Niederschlag | Neuschnee | Schneehöhe Stadt / Vorland | Wind | Besonderes |",
        "|---|---|---|---|---|---|---|---|"]


def chronik(bis):
    bis = SG.zeitpunkt_lesen(bis) if isinstance(bis, str) else bis
    tage = rechnen(bis.date())
    teil = [f"*Stand: alle Tage bis {WT[bis.weekday()]} {bis.strftime('%d.%m.%Y')}; gerechnet ab dem {tage[0]['tag'].strftime('%d.%m.%Y')}.*\n",
            "*Vorland: ein bis zwei Grad wärmer, halb so viel Neuschnee; Gebirge: je 100 m Höhe ca. 0,6 °C kälter.*\n"] + KOPF
    teil += [zeile(d) for d in tage]
    f = os.path.join(ERZ, "Wetterchronik_Firbrook.md")
    kopf = open(f, encoding="utf-8").read().split(MARKE)[0]
    open(f, "w", encoding="utf-8").write(kopf.rstrip("\n") + "\n\n" + MARKE + "\n\n" + "\n".join(teil) + "\n")
    print("geschrieben:", os.path.relpath(f, HIER))


def blatt(ab, tage=7):
    ab = SG.zeitpunkt_lesen(ab) if isinstance(ab, str) else ab
    alle = rechnen(ab.date() + dt.timedelta(days=tage))
    return KOPF + [zeile(d) for d in alle if d["tag"] >= ab.date()]


def pruefen(jahre=20):
    """Vergleich mit dem Natur- und Klimaband über viele Winter."""
    neu = []; maxh = []; maxv = []; tage = []; frost = []; tm = {1: [], 7: []}; mm = []
    for j in range(2030, 2030 + jahre):
        r = rechnen(dt.date(j + 1, 8, 31), start=dt.date(j, 9, 1))
        neu.append(sum(d["neu"] for d in r)); maxh.append(max(d["hoehe"] for d in r)); maxv.append(max(d["hoehe_v"] for d in r))
        tage.append(sum(1 for d in r if d["hoehe"] >= 1)); frost.append(sum(1 for d in r if d["tmin"] < 0))
        mm.append(sum(d["mm"] for d in r))
        for d in r:
            if d["tag"].month in tm: tm[d["tag"].month].append((d["tmin"] + d["tmax"]) / 2)
    mw = lambda x: sum(x) / len(x)
    print(f"Neuschnee je Winter: {mw(neu):.0f} cm (Band: ca. 500–600)")
    print(f"größte Schneehöhe: {mw(maxh):.0f} cm (Band: ca. 120–140)")
    print(f"Tage mit Schneedecke: {mw(tage):.0f} (Band: ca. 140)")
    print(f"Frosttage: {mw(frost):.0f} (Band: ca. 165)")
    print(f"Niederschlag je Jahr: {mw(mm):.0f} mm (Band: ca. 1.400)")
    print(f"Vorland größte Schneehöhe: {mw(maxv):.0f} cm (Band: selten über ca. 60)")
    print(f"Mittel Januar {mw(tm[1]):.1f} °C (Band: ca. −5,0), Juli {mw(tm[7]):.1f} °C (Band: ca. 14,5)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "chronik" and a[1] == "--bis": chronik(a[2])
    elif len(a) >= 3 and a[0] == "blatt" and a[1] == "--ab":
        print("\n".join(blatt(a[2], int(a[4]) if len(a) >= 5 and a[3] == "--tage" else 7)))
    elif a and a[0] == "pruefen": pruefen(int(a[2]) if len(a) >= 3 else 20)
    else: print(__doc__)
