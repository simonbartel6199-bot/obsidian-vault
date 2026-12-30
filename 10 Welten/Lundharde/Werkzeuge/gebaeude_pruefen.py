#!/usr/bin/env python3
"""Gebäudeprüfung (Simon, 27.12.2026): Grundrisse und Beschreibungen von Gebäuden und Räumen auf Plausibilität
und architektonische Richtigkeit prüfen. Läuft nur auf Abruf – wenn ein Gebäude gebaut wird oder Simon es will.
Ändert nichts; nach Leitfaden Pläne gilt bei Widerspruch der Plan.

Aufruf:
  python3 gebaeude_pruefen.py                       Liste der prüfbaren Gebäude
  python3 gebaeude_pruefen.py "Groppenstrasse_14"   ein Gebäude mit Plan (Ordner unter Plaene/)
  python3 gebaeude_pruefen.py "Rathaus"             ein Gebäude ohne Plan: nur Text (Gebäudeführer, Bücher)
  python3 gebaeude_pruefen.py alle [--bericht]      alles; mit --bericht nach „00 Inbox/Gebäudeprüfung <Name>.md“

Teile
  A  Grundriss (Skripte mit RAEUME): Türen – Zielraum liegt an der Wand, Außentür an der Außenwand, Aufschläge frei und
     ohne Zusammenstoß; Fenster an der Außenwand und nicht von hohen Möbeln verstellt; Treppen an einer Wand, nicht frei
     im Raum, Gegenstück im Geschoss darüber, Steigungsverhältnis; Möbel im Raum, ohne Überschneidung, nicht vor Türen
     (Prüfung des Plans selbst); jeder Raum von außen erreichbar; Nutzung (Aufenthaltsraum mit Fenster, Mindestbreite und
     -fläche); Nassräume übereinander.
     Kurstraße 5, Burg, Rennstrecke, Wirtschaftsgebäude: eigene Prüfung des Plans (--pruefen) plus Nutzung.
  B  Text (Gebäudeführer, Bauwerks-, Haus-, Wohnungs-, Dienstgebäudebücher): Maße gegen Fläche, Geschosse gegen
     Traufhöhe, Stil gegen Baujahr, Dinge, die es zum Baujahr noch nicht gab (ohne Hinweis auf späteren Einbau),
     Stufen gegen Höhe.
  C  Plan gegen Text: Raumflächen des Plans gegen die Raumtabellen der Bücher (Weltdatenbank, planraum/raum).

Normen nach Baujahr: Vor 1950 gelten keine heutigen Normen (Simon: historische Treppen ohne DIN); geprüft wird dann
nur, was baulich unmöglich ist. Ab 1950 zusätzlich LBauO RLP § 43 (lichte Höhe 2,40 m, Fenster ≥ 1/10 der Fläche)
und DIN 18065 (Steigung 14–20 cm, Auftritt 23–37 cm, Schrittmaß 59–65 cm).
Ergebnis: Fehler (baulich unmöglich oder widersprüchlich) und Hinweise (Norm, Nutzung, Stil) – Simon entscheidet."""
import os, re, sys, glob, json, subprocess, importlib.util, io, contextlib
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
PLAENE = os.path.join(WELT, "Plaene")
BAENDE = os.path.join(WELT, "Bände")
VAULT = os.path.dirname(os.path.dirname(WELT))
TOL = 0.05

# ------------------------------------------------------------------------------------------------ Hilfen
def lies(p):
    with open(p, encoding="utf-8") as f: return f.read()

def zahl(s): return float(s.replace(".", "").replace(",", ".")) if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s) else float(s.replace(",", "."))

def f2(v): return f"{v:.2f}".replace(".", ",")

JH = {"ersten": 1, "zweiten": 2}
def jahre(text):
    """(von, bis) aus „um 1880“, „1906–1908“, „18. Jahrhundert“, „frühes 17. Jahrhundert“; None, wenn nichts."""
    if not text: return None
    j = [int(x) for x in re.findall(r"(?<!\d)(1\d{3}|20[0-2]\d|9\d\d)(?!\d)", text)]
    m = re.search(r"(\d{1,2})\.\s*Jahrhundert", text)
    if m and not j:
        n = int(m[1]); a, b = (n - 1) * 100, n * 100 - 1
        if re.search(r"(?i)frühe", text): b = a + 40
        if re.search(r"(?i)späte|ende", text): a = b - 40
        return a, b
    if not j: return None
    return min(j), (max(j) if re.search(r"[–-]\s*\d{3,4}", text) else min(j))

# Stile: früheste und späteste Bauzeit (Revivals frühestens ab dem 19. Jahrhundert)
STILE = [
    (r"romani", 950, 1250), (r"gotisch|gotik", 1140, 1550), (r"weserrenaissance", 1520, 1630), (r"renaissance", 1450, 1650),
    (r"barock", 1580, 1780), (r"rokoko", 1720, 1790), (r"klassizis", 1750, 1860), (r"biedermeier", 1815, 1850),
    (r"neogot|neugot", 1820, 1930), (r"neorenaiss", 1840, 1914), (r"neobarock", 1850, 1914), (r"neoroman", 1830, 1914),
    (r"historis", 1830, 1914), (r"gründerzeit", 1865, 1914), (r"belle [ée]poque", 1871, 1914), (r"jugendstil|art nouveau", 1890, 1918),
    (r"art d[ée]co", 1918, 1945), (r"bauhaus|neues bauen", 1919, 1940), (r"heimatstil|heimatschutz", 1900, 1950),
    (r"nachkriegsmoderne", 1945, 1975), (r"brutalis", 1950, 1985), (r"postmodern", 1975, 2005),
]
NEO = r"(?i)\bneo|\bneu(?:gotisch|romanisch|barock)|im stil de[rs]|nach (?:dem )?(?:muster|vorbild)|zitiert|historisierend|anklänge"

# Dinge mit frühestem Jahr; ohne Hinweis auf späteren Einbau im selben Satz verdächtig
ANACHRON = [
    (r"Stahlbeton|Eisenbeton", 1890), (r"\bAufzug|Fahrstuhl|Lift\b", 1870), (r"elektrisch|\bStrom\b|Elektrik|Glühbirne|Steckdose", 1885),
    (r"Zentralheizung|Heizkörper|Radiator", 1870), (r"Isolierglas|Doppelverglasung|Thermopane", 1950), (r"Kunststofffenster", 1960),
    (r"Stahlskelett", 1885), (r"Fußbodenheizung", 1965), (r"Photovoltaik|Solaranlage|Solarzellen", 1980), (r"Wärmepumpe", 1970),
    (r"Wasserklosett|Spülklosett|\bWC\b", 1860), (r"Gasbeleuchtung|Gaslaterne|Gaslicht", 1810), (r"Telefon", 1880),
    (r"Rigips|Gipskarton", 1950), (r"Styropor|Wärmedämmverbund", 1960), (r"Glasfassade|Vorhangfassade", 1920),
]
SPAETER = r"(?i)später|nachträglich|nachgerüstet|eingebaut|umgebaut|saniert|renoviert|modernisiert|erneuert|heute|inzwischen|seit (?:den |dem )?(?:1[89]|20)\d\d|in den (?:1[89]|20)\d0er|ersetzt|ergänzt|kam .* dazu|erst \d{4}|umgerüstet"

AUFENTHALT = r"(?i)zimmer|stube|salon|bibliothek|kammer\b|wohn|schlaf|ess(?:raum|ecke)?\b|küche|atelier|büro|kontor|studio|gästezimmer|kinder|arbeits|musik|lese"
KEIN_AUFENTHALT = r"(?i)abstell|vorrat|speis|keller|heizung|technik|wasch|hauswirtschaft|ankleide|bad\b|dusch|wc|toilette|flur|diele|gang|treppe|lager|garage|schuppen|boden(?:raum)?$|kniestock|vorraum|windfang|garderobe|loggia|veranda|balkon|terrasse|kammerl|weinkeller|spülküche|dienstbotentreppe"
NASS = r"(?i)\bbad|dusch|wc|toilette|waschk|waschraum|hauswirtschaft|küche"
FLURE = r"(?i)flur|diele|gang\b|treppenhaus|vorraum|windfang|halle|vestibül|galerie"
NEBENRAUM = r"(?i)abseite|kniestock|spitzboden|dachboden|treppenloch|luftraum"
URSPRUNG = r"(?i)ursprünglich|original|aus der bauzeit|seit dem bau|von anfang an|beim bau|erbaut mit|gebaut mit|errichtet mit|damals"
HOCH = r"(?i)schrank|regal|buffet|vitrine|sekretär|kühl|standuhr|kachelofen|ofen\b|spind|bücherwand|anrichte"
NIEDRIG = r"(?i)unterschrank|spülen|nacht|schuh|kommode|schränkchen|hocker|sideboard|lowboard|truhe"

class Bericht:
    def __init__(s, titel): s.titel, s.fehler, s.hinweise, s.info = titel, [], [], []
    def F(s, t): s.fehler.append(t)
    def H(s, t): s.hinweise.append(t)
    def text(s, md=False):
        z = [f"## {s.titel}" if md else f"== {s.titel} =="]
        if s.info: z += [f"*{x}*" if md else x for x in s.info]
        z += [f"**Fehler ({len(s.fehler)})**" if md else f"Fehler ({len(s.fehler)})"] + [f"- {x}" for x in s.fehler]
        z += [f"**Hinweise ({len(s.hinweise)})**" if md else f"Hinweise ({len(s.hinweise)})"] + [f"- {x}" for x in s.hinweise]
        return "\n".join(z)

# ------------------------------------------------------------------------------------------------ Bücher
def buch_von(ordner):
    for vor in ("Hausbuch_", "Wohnungsbuch_", "Bauwerksbuch_", "Dienstgebaeudebuch_"):
        p = os.path.join(BAENDE, vor + ordner + ".md")
        if os.path.exists(p): return p
    return None

def steckbrief(buch):
    """Baujahr und Stil aus der Steckbrieftabelle eines Haus- oder Wohnungsbuchs."""
    if not buch: return None, ""
    t = lies(buch)
    bj = re.search(r"^\|\s*\*\*Baujahr[^|]*\*\*\s*\|([^|]*)\|", t, re.M)
    st = re.search(r"^\|\s*\*\*Stil\*\*\s*\|([^|]*)\|", t, re.M)
    return jahre(bj[1]) if bj else None, (st[1].strip() if st else "")

# ------------------------------------------------------------------------------------------------ A: Grundrisse
def lade(pfad):
    spec = importlib.util.spec_from_file_location("plan_" + re.sub(r"\W", "_", os.path.basename(pfad)), pfad)
    m = importlib.util.module_from_spec(spec)
    alt = sys.argv; sys.argv = [pfad]
    try:
        with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m)
    finally: sys.argv = alt
    return m

def hoehen(doc):
    """Geschosshöhen aus dem Docstring („Erdgeschoss 2,8 m hoch“, „Obergeschoss 2,6 m“)."""
    h = {}
    for m in re.finditer(r"(Keller|Souterrain|Erdgeschoss|Obergeschoss|Dachgeschoss|Hochparterre|Mansarde)\w*\s+(?:je\s+)?(\d,\d+|\d)\s*m(?:\s+(?:lichte?\s+)?(?:hoch|Höhe))", doc or ""):
        h[m[1]] = zahl(m[2])
    return h

def kante(r, wand, von, l):
    """Strecke auf der Wand eines Raums: (achse, wert, a, b) – achse 'y' für N/S, 'x' für W/O."""
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    if wand == "N": return ("y", y, x + von, x + von + l)
    if wand == "S": return ("y", y + h, x + von, x + von + l)
    if wand == "W": return ("x", x, y + von, y + von + l)
    return ("x", x + b, y + von, y + von + l)

def kanten(r):
    x, y, b, h = r["x"], r["y"], r["b"], r["h"]
    return [("y", y, x, x + b, "N"), ("y", y + h, x, x + b, "S"), ("x", x, y, y + h, "W"), ("x", x + b, y, y + h, "O")]

def an_kante(k, r2, dicke):
    """Liegt die Strecke k an einer Kante von r2 (auf der anderen Seite einer Wand bis zur Dicke)?"""
    ax, w, a, b = k
    for ax2, w2, a2, b2, _ in kanten(r2):
        if ax2 == ax and abs(w2 - w) <= dicke + TOL and a >= a2 - TOL and b <= b2 + TOL: return True
    return False

def aussen(k, haus):
    ax, w, a, b = k
    ib, ih = haus["ib"], haus["ih"]
    return (ax == "y" and (abs(w) <= TOL or abs(w - ih) <= TOL)) or (ax == "x" and (abs(w) <= TOL or abs(w - ib) <= TOL))

def ueberlapp(p, q, tol=0.02):
    return p[0] < q[0] + q[2] - tol and q[0] < p[0] + p[2] - tol and p[1] < q[1] + q[3] - tol and q[1] < p[1] + p[3] - tol

def rect(r): return (r["x"], r["y"], r["b"], r["h"])

def treppen(r):
    out = [(n, (x, y, b, h)) for n, x, y, b, h, *_ in r["moebel"] if re.match(r"(?i)treppe|leiter|stiege", n)]
    if re.match(r"(?i)treppe|treppenloch", r["name"]): out.append((r["name"], rect(r)))
    return out

def steigung(hoehe, lauf, alt, wo, B, wendel=False):
    """Steigungsverhältnis aus Geschosshöhe und Lauflänge (gerader Lauf, Antritt bis Austritt)."""
    if not hoehe or lauf <= 0.3 or wendel: return
    best = None
    for n in range(4, 30):
        s = hoehe / n; a = lauf / (n - 1)
        if best is None or abs(2 * s + a - 0.63) < abs(2 * best[0] + best[1] - 0.63): best = (s, a, n)
    s, a, n = best
    txt = f"{wo}: {n} Steigungen à {f2(s * 100)} cm, Auftritt {f2(a * 100)} cm (Höhe {f2(hoehe)} m, Lauf {f2(lauf)} m)"
    if s > 0.27 or a < 0.15: B.F(txt + " – so steil ist keine Treppe begehbar")
    elif not alt and (s > 0.20 or s < 0.14 or a < 0.23 or a > 0.37 or not 0.59 <= 2 * s + a <= 0.65):
        B.H(txt + " – außerhalb DIN 18065")
    elif alt and s > 0.22: B.H(txt + " – steile alte Treppe (ohne DIN, nur zur Kenntnis)")
    else: B.info.append(txt)

def pruefe_raeume(ordner, skript, B, baujahr):
    m = lade(skript)
    alt = not baujahr or baujahr[1] < 1950
    R = m.RAEUME; H = m.HAEUSER; WAND = getattr(m, "WAND", 0.4)
    hh = hoehen(m.__doc__)
    B.info.append(f"Plan {os.path.relpath(skript, WELT)} · {len(R)} Räume · Baujahr {baujahr[0] if baujahr else '?'}"
                  + (" (keine heutigen Normen)" if alt else " (LBauO/DIN)"))
    namen = defaultdict(list)
    for r in R: namen[r["name"]].append(r)
    def ziel_von(r, ziel):
        kand = namen.get(ziel) or [x for n, l in namen.items() for x in l if n.lower().startswith(ziel.lower())]
        gleich = [x for x in kand if x["haus"] == r["haus"] and x["geschoss"] == r["geschoss"]]
        return gleich or kand
    # eigene Prüfung des Skripts
    if hasattr(m, "pruefe"):
        for r in R:
            for x in m.pruefe(r): B.F(f"{r['haus']}/{r['geschoss']}/{r['name']}: {x}")
    kanten_graph = defaultdict(set)
    for r in R:
        wo = f"{r['geschoss']}/{r['name']}" if len(H) == 1 else f"{r['haus']}/{r['geschoss']}/{r['name']}"
        haus = H[r["haus"]]; dicke = haus.get("wand", WAND)
        knoten = (r["haus"], r["geschoss"], r["name"])
        # Türen
        aufschlag = []
        for wand, von, ziel in r["tueren"]:
            k = kante(r, wand, von, 0.9)
            if ziel == "außen" or ziel.startswith("außen"):
                kanten_graph[knoten].add("außen"); kanten_graph["außen"].add(knoten)
                if not aussen(k, haus):
                    nach = [x["name"] for x in R if x is not r and x["haus"] == r["haus"] and x["geschoss"] == r["geschoss"] and an_kante(k, x, dicke)]
                    B.H(f"{wo}: Tür nach außen ({wand}) liegt nicht an der Außenwand" + (f", sondern führt in {', '.join(nach)}" if nach else ""))
            else:
                z = ziel_von(r, ziel)
                if not z:
                    B.H(f"{wo}: Tür nach „{ziel}“ führt aus dem Plan hinaus (Raum nicht gezeichnet)")
                    kanten_graph[knoten].add("außen"); kanten_graph["außen"].add(knoten); continue
                for x in z:
                    kanten_graph[knoten].add((x["haus"], x["geschoss"], x["name"])); kanten_graph[(x["haus"], x["geschoss"], x["name"])].add(knoten)
                gleich = [x for x in z if x["haus"] == r["haus"] and x["geschoss"] == r["geschoss"]]
                if gleich and not any(an_kante(k, x, dicke) for x in gleich):
                    B.F(f"{wo}: Tür ({wand}, ab {f2(von)} m) nach {ziel} – {ziel} liegt nicht an dieser Wand")
            # Treppenlauf vor der Tür (27.12.2026): auf keiner Seite darf ein Lauf die Öffnung zustellen; Anfang und Ende des Laufs an der Tür sind erlaubt
            ax, w, a, b = k
            for x in R:
                if x["haus"] != r["haus"] or x["geschoss"] != r["geschoss"] or (x is not r and not an_kante(k, x, dicke)): continue
                for tn, (tx, ty, tb, th) in treppen(x):
                    if tn == x["name"]: continue
                    laengs = (tb if ax == "y" else th) >= (th if ax == "y" else tb)   # Lauf parallel zur Wand der Tür
                    ov = min(b, tx + tb) - max(a, tx) if ax == "y" else min(b, ty + th) - max(a, ty)
                    ab = min(abs(ty - w), abs(ty + th - w)) if ax == "y" else min(abs(tx - w), abs(tx + tb - w))
                    unter = getattr(m, "TUER_UNTER_TREPPE", ())   # bewusst unter dem hohen Ende des Laufs
                    if any((q["haus"], q["geschoss"], q["name"]) in unter for q in (r, x)): continue
                    if laengs and ov > 0.35 and ab < 0.6: B.H(f"{wo}: Tür nach {ziel} – davor läuft in {x['name']} die Treppe ({tn}), frei bleiben {f2(max(0, 0.9 - ov))} m")
            if hasattr(m, "tuer_rechteck") and not re.search(FLURE, r["name"]): aufschlag.append((ziel, m.tuer_rechteck(r, wand, von)))
        for i in range(len(aufschlag)):
            for j in range(i + 1, len(aufschlag)):
                p, q = aufschlag[i][1], aufschlag[j][1]
                if max(0, min(p[0] + p[2], q[0] + q[2]) - max(p[0], q[0])) * max(0, min(p[1] + p[3], q[1] + q[3]) - max(p[1], q[1])) > 0.3:
                    B.H(f"{wo}: Türaufschläge nach {aufschlag[i][0]} und {aufschlag[j][0]} schlagen gegeneinander")
        # Fenster
        for wand, von, l in r["fenster"]:
            k = kante(r, wand, von, l)
            if not aussen(k, haus):
                nach = [x["name"] for x in R if x is not r and x["haus"] == r["haus"] and x["geschoss"] == r["geschoss"] and an_kante(k, x, dicke)]
                nach = [x for x in nach if not re.search(NEBENRAUM, x)]
                if nach: B.H(f"{wo}: Fenster ({wand}) geht in {', '.join(nach)}, nicht ins Freie")
                elif not nach and not re.search(r"(?i)gaube|dach", r["geschoss"]) and not any(an_kante(k, x, dicke) for x in R if x is not r and x["haus"] == r["haus"] and x["geschoss"] == r["geschoss"]): B.H(f"{wo}: Fenster ({wand}) liegt nicht an der Außenwand")
            ax, w, a, b = k
            for n, x, y, bb, hh_, *_ in r["moebel"]:
                if not re.search(HOCH, n) or re.search(NIEDRIG, n) or n.startswith("Decke:"): continue
                if ax == "y": nah = (abs(y - w) < 0.2 or abs(y + hh_ - w) < 0.2); ov = min(b, x + bb) - max(a, x)
                else: nah = (abs(x - w) < 0.2 or abs(x + bb - w) < 0.2); ov = min(b, y + hh_) - max(a, y)
                if nah and ov > 0.25: B.H(f"{wo}: {n} steht vor dem Fenster ({wand}) – Flügel geht nicht auf")
        # Treppen
        for n, q in treppen(r):
            if n == r["name"]: continue
            x, y, bb, hh_ = q
            an_wand = min(abs(x - r["x"]), abs(y - r["y"]), abs(r["x"] + r["b"] - x - bb), abs(r["y"] + r["h"] - y - hh_)) <= 0.15
            if not an_wand and not re.search(r"(?i)wendel|spindel|frei", n): B.F(f"{wo}: {n} steht frei mitten im Raum, an keiner Wand")
        # Nutzung
        fl = r["b"] * r["h"]
        if re.search(AUFENTHALT, r["name"]) and not re.search(KEIN_AUFENTHALT, r["name"]) and not r.get("neben"):
            if not r["fenster"] and not re.search(r"(?i)dach", r["geschoss"]): B.H(f"{wo}: Aufenthaltsraum ohne Fenster")
            if min(r["b"], r["h"]) < 2.0: B.H(f"{wo}: nur {f2(min(r['b'], r['h']))} m breit – eng für einen Aufenthaltsraum")
            if re.search(r"(?i)schlaf|kinder|gäste", r["name"]) and fl < 6: B.H(f"{wo}: {f2(fl)} m² – sehr klein für ein Schlafzimmer")
            if not alt and r["fenster"]:
                glas = sum(l for _, _, l in r["fenster"]) * 1.3
                if glas < fl / 10: B.H(f"{wo}: Fenster rund {f2(glas)} m² < 1/10 der Fläche ({f2(fl / 10)} m², LBauO § 43)")
    # Treppen zwischen den Geschossen, Steigung
    for hn, haus in H.items():
        gs = list(haus["geschosse"])
        for g1, g2 in zip(gs, gs[1:]):
            t1 = [(r, n, q) for r in R if r["haus"] == hn and r["geschoss"] == g1 for n, q in treppen(r)]
            t2 = [(r, n, q) for r in R if r["haus"] == hn and r["geschoss"] == g2 for n, q in treppen(r)]
            paare = [(a, b) for a in t1 for b in t2 if ueberlapp(a[2], b[2], -0.05)]
            if not paare: B.F(f"{hn}: keine Treppe verbindet {g1} und {g2} (kein Treppenlauf, der übereinanderliegt)"); continue
            for (r1, n1, q1), (r2, n2, q2) in paare:
                a = (r1["haus"], r1["geschoss"], r1["name"]); b = (r2["haus"], r2["geschoss"], r2["name"])
                kanten_graph[a].add(b); kanten_graph[b].add(a)
            r1, n1, q1 = paare[0][0]
            h = next((v for k, v in hh.items() if g1.startswith(k)), None)
            if n1 != r1["name"]: steigung(h, max(q1[2], q1[3]), alt, f"{hn}/{g1}: {n1}", B, wendel=bool(re.search(r"(?i)wendel|spindel", n1)))
        # Nassräume übereinander
        for g1, g2 in zip(gs, gs[1:]):
            unten = [r for r in R if r["haus"] == hn and r["geschoss"] == g1 and re.search(NASS, r["name"])]
            rohre = [(x, y, b, h) for q in R if q["haus"] == hn and q["geschoss"] == g1 for n, x, y, b, h, *_ in q["moebel"] if re.match(r"(?i)fallrohr", n)]
            for r in R:
                if any(ueberlapp(rect(r), (x - 0.3, y - 0.3, b + 0.6, h + 0.6), 0) for x, y, b, h in rohre): continue   # verkleidetes Fallrohr eingezeichnet
                if r["haus"] == hn and r["geschoss"] == g2 and re.search(NASS, r["name"]) and unten and not any(ueberlapp(rect(r), rect(u), -0.5) for u in unten):
                    B.H(f"{hn}/{g2}/{r['name']}: kein Nassraum darunter – Fallrohr läuft durch einen Wohnraum")
    # Treppenlöcher und Treppenräume ohne Türen hängen an den Räumen, die sie berühren
    for r in R:
        if re.match(r"(?i)treppe|treppenloch", r["name"]) and not r["tueren"]:
            for x in R:
                if x is not r and x["haus"] == r["haus"] and x["geschoss"] == r["geschoss"] and ueberlapp(rect(r), rect(x), -0.45):
                    a, b = (r["haus"], r["geschoss"], r["name"]), (x["haus"], x["geschoss"], x["name"])
                    kanten_graph[a].add(b); kanten_graph[b].add(a)
    for hn, haus in H.items():
        g0 = list(haus["geschosse"])[0]
        if not re.search(r"(?i)erd|keller|souterrain|parterre|proberaum|esszimmer", g0):
            for r in R:
                if r["haus"] == hn and r["geschoss"] == g0 and (treppen(r) or re.search(r"(?i)treppe", r["name"])):
                    k = (hn, g0, r["name"]); kanten_graph[k].add("außen"); kanten_graph["außen"].add(k)
    # Erreichbarkeit
    gesehen, stapel = {"außen"}, ["außen"]
    while stapel:
        for n in kanten_graph[stapel.pop()]:
            if n not in gesehen: gesehen.add(n); stapel.append(n)
    for r in R:
        k = (r["haus"], r["geschoss"], r["name"])
        if re.match(r"(?i)abseite", r["name"]) and min(r["b"], r["h"]) <= 0.8: continue   # schmaler Hohlraum hinter dem Kniestock, geschlossen
        if k not in gesehen and not re.match(r"(?i)treppenloch|luftraum", r["name"]):
            t = f"{r['haus']}/{r['geschoss']}/{r['name']}: von außen nicht erreichbar (keine Tür- oder Treppenverbindung)"
            (B.H if re.search(NEBENRAUM, r["name"]) or r.get("neben") else B.F)(t + (" – Luke?" if re.search(NEBENRAUM, r["name"]) else ""))

def pruefe_skript(skripte, B):
    """Pläne mit eigener Prüfung (Kurstraße, Burg, Rennstrecke, Wirtschaftsgebäude): deren --pruefen übernehmen."""
    for s in skripte:
        if not re.search(r"from lib import|import lib\b|--pruefen", lies(s)): B.info.append(f"{os.path.basename(s)}: ohne eigene Prüfung"); continue
        # nur Skripte mit --pruefen (über lib.py oder selbst); die übrigen würden ihre Zeichnung neu schreiben
        p = subprocess.run([sys.executable, s, "--pruefen"], capture_output=True, text=True, cwd=os.path.dirname(s), timeout=600)
        z = [x.strip() for x in (p.stdout + p.stderr).splitlines() if x.strip() and not re.match(r"^\d+ Befunde?$|^0 Befunde|^Prüfung|^Geprüft", x.strip())]
        for x in z: B.F(f"{os.path.basename(s)}: {x}")
    B.info.append(f"Eigene Prüfung der Pläne: {', '.join(os.path.basename(s) for s in skripte)}")

def pruefe_kurstrasse(skript, B, baujahr):
    m = lade(skript)
    alt = not baujahr or baujahr[1] < 1950
    ge = m.GESCHOSSE; stufen = sorted(ge)
    for g1, g2 in zip(stufen, stufen[1:]):
        h = ge[g2][1] - ge[g1][1]
        if not 2.3 <= h <= 5.5: B.F(f"Geschosshöhe {ge[g1][0]} → {ge[g2][0]} = {f2(h)} m")
    box = {}
    for r in m.RAEUME:
        b = box.setdefault(r[0], [99, 99, -99, -99])
        b[0], b[1], b[2], b[3] = min(b[0], r[2]), min(b[1], r[3]), max(b[2], r[4]), max(b[3], r[5])
    for r in m.RAEUME:
        g, n, x0, z0, x1, z1, art = r[:7]
        wo = f"{ge[g][0]}/{n}"; X0, Z0, X, Z = box[g]
        if art == "w" and re.search(AUFENTHALT, n) and not re.search(KEIN_AUFENTHALT, n):
            if not (x0 - X0 <= 0.6 or z0 - Z0 <= 0.6 or X - x1 <= 0.6 or Z - z1 <= 0.6 or "turm" in r[8] or "bow" in r[8]):
                B.H(f"{wo}: Aufenthaltsraum ohne Außenwand – kein Fenster möglich")
            if min(x1 - x0, z1 - z0) < 2.0: B.H(f"{wo}: nur {f2(min(x1 - x0, z1 - z0))} m breit")
    B.info.append(f"Plan {os.path.relpath(skript, WELT)} · {len(m.RAEUME)} Räume · Baujahr {baujahr[0] if baujahr else '?'}"
                  + (" (keine heutigen Normen)" if alt else ""))

# ------------------------------------------------------------------------------------------------ B: Text
def abschnitte(text):
    teile, kopf, akt = [], "Anfang", []
    for z in text.split("\n"):
        if re.match(r"^#{2,4} ", z):
            if akt: teile.append((kopf, "\n".join(akt)))
            kopf, akt = z.lstrip("# ").strip(), []
        else: akt.append(z)
    if akt: teile.append((kopf, "\n".join(akt)))
    return teile

def saetze(t): return [s for s in re.split(r"(?<=[.!?])\s+|\n", t) if s.strip()]

def pruefe_text(name, text, B, baujahr=None, stil=""):
    for kopf, t in abschnitte(text):
        wo = f"{name} · {kopf}"
        bj = baujahr
        m = re.search(r"^\*(?:Baujahre?|Bauzeit)\s+([^·*]+)", t, re.M)
        if m: bj = jahre(m[1]) or bj
        ks = re.search(r"^\*[^*][^\n]*·\s*([^·*\n]+)", t, re.M)
        st = (ks[1] if ks else "") or stil
        # T1 Maße gegen Fläche
        for s in saetze(t):
            mm = re.search(r"(\d+(?:,\d+)?)\s*[×x]\s*(\d+(?:,\d+)?)\s*(?:m|Meter)\b(?![²2])", s)
            ff = re.search(r"(\d+(?:\.\d{3})*(?:,\d+)?)\s*(?:m²|qm|Quadratmeter)", s)
            if mm and ff and mm.start() < ff.start() and ff.start() - mm.end() < 80:
                a, b, f = zahl(mm[1]), zahl(mm[2]), zahl(ff[1])
                if f and abs(a * b - f) / f > 0.1 and not re.search(r"(?i)zusammen|insgesamt|je |jede|davon|rund|etwa|gut|knapp|wohnfläche|nutzfläche", s[mm.end():ff.start()]):
                    B.H(f"{wo}: {mm[0]} ergibt {f2(a * b)} m², genannt {ff[1]} m² – „{s.strip()[:110]}“")
        # T2 Geschosse gegen Traufhöhe
        for s in saetze(t):
          g = re.search(r"(?i)\b(\d|zwei|drei|vier|fünf|sechs)\s*(?:Voll)?geschoss", s)
          th = re.search(r"(?i)Traufe?(?:höhe)?\D{0,20}(\d+(?:,\d+)?)\s*m", s)
          if g and th and not re.search(r"(?i)turm|schaft|flügel|anbau|halle", s[min(g.start(), th.start()):max(g.end(), th.end())]):
            n = {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6}.get(g[1].lower(), None) or int(g[1]); h = zahl(th[1])
            if not 2.4 * n <= h <= 5.0 * n + 1: B.H(f"{wo}: {n} Geschosse bei {th[1]} m Traufhöhe – {f2(h / n)} m je Geschoss")
        # T3 Stil gegen Baujahr
        if bj and st:
            for rx, von, bis in STILE:
                if re.search(r"(?i)" + rx, st):
                    revival = re.search(NEO, st)
                    if bj[1] < von - 20 or (bj[0] > bis + 30 and not revival and not re.search(r"(?i)neo|neu", rx)):
                        B.H(f"{wo}: Stil „{st.strip()[:60]}“ passt nicht zur Bauzeit {bj[0]}" + (f"–{bj[1]}" if bj[1] != bj[0] else "")
                            + f" (Epoche etwa {von}–{bis})")
                    break
        # T4 Anachronismen
        if bj:
            for s in saetze(t):
                if re.search(SPAETER, s) or not re.search(URSPRUNG, s): continue
                for rx, ab in ANACHRON:
                    w = re.search(r"(?i)" + rx, s)
                    if w and bj[1] < ab - 10 and not re.search(r"(?i)\b(?:19|20)\d\d\b", s):
                        B.H(f"{wo}: „{w[0]}“ bei Bauzeit bis {bj[1]} (gibt es erst ab etwa {ab}), als ursprünglich beschrieben – „{s.strip()[:110]}“")
        # T5 Stufen gegen Höhe
        for s in saetze(t):
            st_ = re.search(r"(\d+)\s*Stufen", s); hh = re.search(r"(\d+(?:,\d+)?)\s*(?:m|Meter)\s*(?:hoch|Höhe|höher|empor|hinauf)", s)
            if st_ and hh:
                n, h = int(st_[1]), zahl(hh[1])
                if n and not 0.10 <= h / n <= 0.28: B.H(f"{wo}: {n} Stufen auf {hh[1]} m – {f2(h / n * 100)} cm je Stufe")

# ------------------------------------------------------------------------------------------------ C: Plan gegen Text
def pruefe_flaechen(ordner, B):
    try:
        sys.path.insert(0, HIER); import weltdb
        db = weltdb.verbindung()
    except Exception as e:
        B.info.append(f"Weltdatenbank nicht lesbar ({e}) – Teil C übersprungen"); return
    try:
        d = json.load(open(os.path.join(HIER, "planraeume.json"), encoding="utf-8"))["raeume"]
    except Exception: return
    plan = [r for r in d if r.get("haus") == ordner and r.get("band")]
    if not plan: return
    band = plan[0]["band"]
    def rn(t): return re.sub(r"\s+mit\s+.*$|\s*\(.*\)$|,.*$", "", t or "").strip().lower()
    buch = defaultdict(list)
    for i, n, q in db.execute("select d.id, d.name, e.wert from ding d join eigenschaft e on e.id=d.id where d.art='raum' and e.schluessel='quelle' and e.wert like ?", (band + "#%",)):
        f = db.execute("select wert from eigenschaft where id=? and schluessel='flaeche'", (i,)).fetchone()
        if f and re.fullmatch(r"[\d.,]+", f[0]): buch[rn(n)].append(zahl(f[0]))
    n = 0
    for r in plan:
        k = rn(r["raum"])
        if r["raum"] in ("Treppenloch", "Luftraum") or k not in buch: continue
        fb = buch[k]; fp = r.get("flaeche") or 0; fw = r.get("wohnflaeche") or 0
        if len(fb) == 1 and fp and abs(fb[0] - fp) / fp > 0.1 and not (fw and abs(fb[0] - fw) / fw <= 0.1):
            n += 1; B.H(f"{r.get('gebaeude') or ''}{'/' if r.get('gebaeude') else ''}{r['geschoss']}/{r['raum']}: Plan {f2(fp)} m², {band} {f2(fb[0])} m²")
    B.info.append(f"Plan gegen {band}: {len(plan)} Planräume, {sum(1 for r in plan if rn(r['raum']) in buch)} im Buch mit Fläche gefunden")

# ------------------------------------------------------------------------------------------------ Ablauf
def plangebaeude():
    out = {}
    for d in sorted(glob.glob(os.path.join(PLAENE, "*"))):
        if not os.path.isdir(d): continue
        sk = [p for p in glob.glob(os.path.join(d, "*.py")) + glob.glob(os.path.join(d, "Skripte", "d*.py")) if re.search(r"Grundriss|Wirtschaftsgebaeude|/d\d\d\.py$", p)]
        if sk: out[os.path.basename(d)] = sorted(sk)
    return out

def gf_bauwerke():
    t = lies(os.path.join(BAENDE, "Gebaeudefuehrer_der_Lundharde.md")).split("\n")
    kopf = [(n, z) for n, z in enumerate(t) if re.match(r"^### ", z)]
    ende = [n for n, z in enumerate(t) if re.match(r"^#{2,3} ", z)] + [len(t)]
    return {re.sub(r"^### (?:[A-Z]+-[\dA-Z-]+ · )?", "", z).strip(): "\n".join(t[n:next(e for e in ende if e > n)]) for n, z in kopf}

def pruefe_gebaeude(ordner, skripte):
    B = Bericht(ordner.replace("_", " ").replace("strasse", "straße"))
    buch = buch_von(ordner)
    bj, stil = steckbrief(buch)
    raeume = [s for s in skripte if "RAEUME = [" in lies(s) and "def R(haus" in lies(s)]
    andere = [s for s in skripte if s not in raeume]
    for s in raeume:
        try: pruefe_raeume(ordner, s, B, bj)
        except Exception as e: B.F(f"{os.path.basename(s)}: Plan nicht lesbar ({type(e).__name__}: {e})")
    for s in [s for s in andere if "Kurstrasse_5_Grundrisse" in s]:
        pruefe_kurstrasse(s, B, bj)
    if andere: pruefe_skript(andere, B)
    if buch: pruefe_text(os.path.basename(buch)[:-3], lies(buch), B, bj, stil)
    pruefe_flaechen(ordner, B)
    return B

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    pg = plangebaeude()
    if not a:
        print("Mit Plan:", ", ".join(pg)); print("Ohne Plan: jedes Bauwerk des Gebäudeführers und jedes Bauwerks-/Dienstgebäudebuch"); return
    ziel = a[0]; berichte = []
    if ziel == "alle":
        for o, s in pg.items(): berichte.append(pruefe_gebaeude(o, s))
        mitplan = {buch_von(o) for o in pg}
        for b in sorted(glob.glob(os.path.join(BAENDE, "Bauwerksbuch_*.md")) + glob.glob(os.path.join(BAENDE, "Dienstgebaeudebuch_*.md"))):
            if b in mitplan: continue
            B = Bericht(os.path.basename(b)[:-3].replace("_", " ")); pruefe_text(os.path.basename(b)[:-3], lies(b), B); berichte.append(B)
        B = Bericht("Gebäudeführer")
        pruefe_text("Gebäudeführer", lies(os.path.join(BAENDE, "Gebaeudefuehrer_der_Lundharde.md")), B); berichte.append(B)
    elif ziel in pg: berichte.append(pruefe_gebaeude(ziel, pg[ziel]))
    else:
        b = buch_von(ziel.replace(" ", "_"))
        B = Bericht(ziel)
        if b: pruefe_text(os.path.basename(b)[:-3], lies(b), B)
        gf = {k: v for k, v in gf_bauwerke().items() if ziel.lower() in k.lower()}
        for k, v in gf.items(): pruefe_text(f"Gebäudeführer · {k}", v, B)
        if not b and not gf: print(f"„{ziel}“ nicht gefunden."); return
        berichte.append(B)
    if "--bericht" in sys.argv:
        name = "alle" if ziel == "alle" else berichte[0].titel
        p = os.path.join(VAULT, "00 Inbox", f"Gebäudeprüfung {name}.md")
        kopf = ("# Gebäudeprüfung " + name + "\n\n*Erzeugt von Werkzeuge/gebaeude_pruefen.py. Ändert nichts; bei Widerspruch gilt der Plan. "
                "Fehler: baulich unmöglich oder widersprüchlich. Hinweise: Norm, Nutzung, Stil – Simon entscheidet.*\n\n")
        with open(p, "w", encoding="utf-8") as f: f.write(kopf + "\n\n".join(b.text(md=True) for b in berichte) + "\n")
        print(p)
    for b in berichte:
        print(b.text()); print()
    print(f"Summe: {sum(len(b.fehler) for b in berichte)} Fehler, {sum(len(b.hinweise) for b in berichte)} Hinweise")

if __name__ == "__main__":
    main()
