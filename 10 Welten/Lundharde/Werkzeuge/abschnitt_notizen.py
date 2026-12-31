#!/usr/bin/env python3
"""Alle übrigen Stichwortnotizen der Lundharde: Orte und Viertel, Organisationen, Vereine, Höfe, Straßen, Natur, Feste, Ereignisse, Sagen.

Ersetzt die Firbrook-Skripte teilorte/organisationen/strassen/natur/einzelorte/ereignisse/feste/orte/geschichte_notizen.py: Die Bände der
Lundharde sind einheitlich gegliedert, deshalb genügt eine Tabelle, welcher Abschnitt welche Notiz ergibt (hier und in quellen.py).
Jedes Stichwort steht wörtlich im Band. Aufruf: python3 abschnitt_notizen.py
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quellen import *
from bauwerke_notizen import erster_satz

T = baende(); J = lambda x: json.dumps(x, ensure_ascii=False)
PERS = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8"))
NAMEN = sorted({p["name"] for p in PERS}); BW = json.load(open(os.path.join(HIER, "bauwerke.json"), encoding="utf-8"))
belegt = {n.lower() for n in NAMEN} | {n.lower() for n in BW.values()} | {b.lower() for b in T}
zahl = collections.Counter()


def abschnitt(band, anfang, genau=False):
    """(Überschrift, Ebene, Zeilen) des ersten Abschnitts, dessen Überschrift so beginnt; None: der ganze Band.
    Findet sich keiner, zählt die Kapitelnummer nicht mit („7 · Kaiviertel“, „1 · Überblick“ statt „I · Überblick“)."""
    z = T[band].split("\n")
    if anfang is None: return None, 1, z
    ohne = lambda s: re.sub(r"^(?:\d+|[IVX]+) · ", "", s)
    for f in (lambda s: s, ohne):
        for i, l in enumerate(z):
            m = re.match(r"^(#{1,4}) (.*)", l)
            if m and (f(sauber(m[2])) == f(anfang) if genau else f(sauber(m[2])).startswith(f(anfang))):
                j = i + 1
                while j < len(z) and not (re.match(r"^#{1,4} ", z[j]) and len(z[j].split(" ")[0]) <= len(m[1])): j += 1
                return sauber(m[2]), len(m[1]), z[i + 1:j]
    print("FEHLER Abschnitt fehlt:", band, anfang); return None, 0, []


def stichworte(zeilen, n=14):
    """Je Zwischenüberschrift der erste Satz; ohne Zwischenüberschriften je Absatz der erste Satz."""
    out = []; label = None; hat = any(re.match(r"^#{2,4} ", l) for l in zeilen)
    for l in zeilen:
        m = re.match(r"^#{2,4} (.*)", l)
        if m: label = re.sub(r"^(?:[IVX]+|\d+[a-z]?)[.]? ?· ?", "", sauber(m[1])); continue
        if not l.strip() or l.startswith(("|", "---", "![", ">", "```", "# ")) or re.match(r"^dokumentart|^tags|^[^.]{3,30}: \[\[", l): continue
        s = erster_satz(re.sub(r"^(?:[-*] |\d+\. )", "", l))
        if len(s) < 4: continue
        if label: out.append(f"{label}: {s}"); label = None
        elif not hat or not out: out.append(s)
    return out[:n]


def schreibe(ordner, typ, name, kurz, stw, verb, fund, alias=(), **feld):
    name = eindeutig(name.replace("/", "-"))
    if name.lower() in belegt and typ not in ("organisation",): name = f"{name} ({typ.capitalize()})"
    if name.lower() in belegt: name = f"{name} ({typ.capitalize()})"
    belegt.add(name.lower())
    d = os.path.join(STICH, ordner); os.makedirs(d, exist_ok=True); pfad = os.path.join(d, name.replace("/", "-") + ".md")
    if os.path.exists(pfad) and "handgepflegt" in lies(pfad).split("---")[1]: return name
    fm = ["---", f"typ: {typ}", "dokumentart: abgeleitet", 'welt: "[[Lundharde]]"', "aliases: " + J([a for a in dict.fromkeys(alias) if a and a != name])]
    fm += [f"{k}: {J(v) if isinstance(v, (list, str)) else v}" for k, v in feld.items() if v]
    fm += ["quelle: " + J(list(dict.fromkeys(f.split("#")[0] for f in fund))), f"tags: [lundharde, stichwort, {typ.replace(' ', '-')}, entwurf]", "---"]
    v = [x for x in dict.fromkeys(verb) if x and x != name]
    z = [f"# {name}", "", "*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*", "", "## Kurz", kurz, "",
         "## Stichworte"] + ["- " + s for s in stw] + ["", "## Verbunden mit", "- " + " · ".join(f"[[{x}]]" for x in v), "", "## Fundstellen"] + [f"- [[{f}]]" for f in dict.fromkeys(fund)]
    with open(pfad, "w", encoding="utf-8") as f: f.write("\n".join(fm + z) + "\n")
    zahl[ordner] += 1
    return name


def personen_in(band, kopf=None, n=60):
    return [x for x in dict.fromkeys(p["name"] for p in PERS if p["band"] == band and (kopf is None or any(sauber(h) == kopf for h in p["kopf"])))][:n]


# Orte und Viertel
STB = {"Reetum": "Stadtbuch_Reetum", "Nesborg": "Stadtbuch_Nesborg"}
for s, vs in STAEDTE.items():
    h, _, z = abschnitt(STB[s], "I · Überblick"); stw = stichworte(abschnitt(STB[s], None)[2], 20)
    st = [f"{sauber(a)}: {sauber(b)}" for a, b in re.findall(r"^\| \*\*([^*|]+)\*\* \| (.+?) \|$", "\n".join(z), re.M)]
    schreibe("Orte", "stadt", s, st[0] if st else stw[0], st[1:9] + stw[1:], [viertel(s, v) for v in vs] + [f"Feuerwehr {s}"], [f"{STB[s]}#{h}"], liegt_in="[[Lundharde]]")
    for v in vs:
        h, e, z = abschnitt(STB[s], "Kurpark" if False else v, True) if v != "Kurpark und Landzunge" else abschnitt("Buch_der_Menschen_Nesborg", v)
        b = STB[s] if v != "Kurpark und Landzunge" else "Buch_der_Menschen_Nesborg"
        bm = next(k for k, o in MENSCHEN.items() if o == s); kap = next((sauber(p["kopf"][1]) for p in PERS if p["band"] == bm and len(p["kopf"]) > 1 and sauber(p["kopf"][1]) == v), None)
        sw = stichworte(z)
        schreibe("Orte", "viertel", viertel(s, v), sw[0] if sw else v, sw[1:], [s] + [BW[k] for k in BW if False], [f"{b}#{h}"] + ([f"{bm}#{kap}"] if kap else []),
                 alias=[v] if v not in DOPPELT else [], liegt_in=f"[[{s}]]")
for o, b in DOERFER.items():
    h, _, z = abschnitt(b, None); sw = stichworte(z, 22); tab = [f"{sauber(a)}: {sauber(c)}" for a, c in re.findall(r"^\| \*\*([^*|]+)\*\* \| (.+?) \|$", "\n".join(z), re.M)][:6]
    schreibe("Orte", "gemeinde" if o != "Norderhavn" else "hafen", o, (tab or sw)[0], tab[1:] + sw, [f"Feuerwehr {o}"] if f"Feuerwehr {o}" in ORGANISATIONEN else [], [b], liegt_in="[[Lundharde]]")

# Straßen und Plätze der Viertel („### Die Straßen des …“): jede fett gesetzte Straße
str_ = collections.OrderedDict()
for s, vs in STAEDTE.items():
    z = T[STB[s]].split("\n"); v = kv = None
    for l in z:
        if l.startswith("## "): kv = next((x for x in vs if re.sub(r"^\d+ · ", "", l[3:].strip()) == x), None); kh = sauber(l[3:])   # Viertel als Kapitel („## 7 · Kaiviertel“)
        if l.startswith("#"): tab = bool(kv) and l.strip() == "### Die Straßen"
        c = [x.strip() for x in l.strip().strip("|").split("|")] if tab and l.startswith("|") else []            # Straßentabelle „Straße | Lage | Benannt nach“
        if len(c) >= 3 and c[0] != "Straße" and not c[0].startswith("-"):
            n = c[0].removesuffix(f" ({s})"); str_.setdefault((s, n), []).append((kv, kh, f"{n} — {c[1]}, benannt nach {c[2]}")); continue
        m = re.match(r"^### Die Straßen (?:der|des|von) (.+)", l)
        if l.startswith("#"): v = next((x for x in vs if m and (x in m[1] or x + "s" == m[1])), None); h = sauber(l.lstrip("# ")); continue
        if not v: continue
        for m in re.finditer(r"\*\*([A-ZÄÖÜ][^*]{3,40})\*\*", l):
            n = m[1].strip(" .,:")
            if not re.search(r"(straße|gasse|gang|weg|wall|grube|ufer|platz|damm|steig|twiete|allee|markt|brücke|kai|hof)$", n, re.I) or re.match(r"(Fünf|Vier|Drei|Neun|Acht|Zwei|Sechs|Sieben|Eine?|Der|Die|Kein)\b", n): continue
            str_.setdefault((s, n), []).append((v, h, l))
# Straßen der Dörfer („### Die Straßen“ im Dorfbuch, bisher Langby): dieselben Regeln, ohne Viertel
for o, b in DOERFER.items():
    an = False
    for l in T[b].split("\n"):
        if l.startswith("#"): an = l.strip() == "### Die Straßen"; continue
        if not an: continue
        z = [c.strip() for c in l.strip().strip("|").split("|")] if l.startswith("|") else []  # Straßentabelle „Straße | Lage | Benannt nach“
        if len(z) >= 3 and re.fullmatch(r"[A-ZÄÖÜ].{2,40}(?:straße|Straße|gasse|weg|damm|platz)", z[0]): str_.setdefault((o, z[0]), []).append((None, "Die Straßen", f"{z[0]} — {z[1]}")); continue
        for m in re.finditer(r"\*\*([A-ZÄÖÜ][^*]{3,40}(?:straße|Straße|gasse))\*\*", l): str_.setdefault((o, m[1]), []).append((None, "Die Straßen", l))
dop = {n for n, c in collections.Counter(n for _, n in str_).items() if c > 1}
for (s, n), st in str_.items():
    sw = list(dict.fromkeys(erster_satz(re.sub(r"^(?:[-*] |\d+\. )", "", l)) for _, _, l in st)); vv = list(dict.fromkeys(viertel(s, v) for v, _, _ in st if v))
    schreibe("Straßen und Plätze", "straße", f"{n} ({s})" if n in dop else n, sw[0], sw[1:], vv + [s], [f"{STB[s] if s in STB else DOERFER[s]}#{h}" for _, h, _ in st], alias=[n], liegt_in=f"[[{vv[0] if vv else s}]]")

# Organisationen
for o, (b, k) in ORGANISATIONEN.items():
    h, _, z = abschnitt(b, k); sw = stichworte(z)
    if b == "Rettungsdienst_der_Lundharde": sw = [sauber(s).rstrip(".") for l in z if l.strip() and not l.startswith(("|", "#", "*(", "---")) for s in re.split(r"(?<=[a-zäöüß0-9]\.) (?=[A-ZÄÖÜ])", l)]
    leute = [eindeutig(p["name"]) for p in PERS if p["art"] in ("prosa", "text") and o in organisation_von(p["band"], p["kopf"])]
    ort = next((x for x in ORTE if x in o), "Lundharde")
    schreibe("Organisationen", "organisation", o, sw[0] if sw else o, sw[1:], [ort] + list(dict.fromkeys(leute))[:60], [f"{b}#{h}" if h else b], liegt_in=f"[[{ort}]]")

# Vereine: je Verein ein Abschnitt „### Name“ mit Steckbrief (Feld | Angabe) im Vereinsbuch
ort = None; name = None; verein = collections.OrderedDict()
for l in T["Vereinsbuch_der_Lundharde"].split("\n"):
    if l.startswith("## "): h2 = sauber(l[3:]); ort = next((o for o in ORTE if o in h2), "Lundharde" if "Kreisweite" in h2 else None); name = None; continue
    if l.startswith("### "): name = sauber(l[4:]) if ort else None; continue
    if l.startswith("#### "): name = None; continue
    if name: verein.setdefault((name, ort), []).append(l)
for (n, o), z in verein.items():
    feld = dict(re.findall(r"^\| \*\*(.+?)\*\* \| (.+?) \|$", "\n".join(z), re.M))
    if not feld: continue
    txt = "\n".join(z)
    sw = [erster_satz(x) for l in z if l and l[0] not in "|-#" for x in re.split(r"(?<=\.)\s+(?=\*\*|[A-ZÄÖÜ])", l) if len(x) > 3 and "[[" not in x]
    sw = sw[:1] + [f"{a}: {sauber(b)}" for a, b in feld.items() if "(offen)" not in b] + [sauber(l[2:]) for l in z if l.startswith("- **")][:1] + sw[1:]
    schreibe("Vereine", "verein", n, sw[0] if sw else n, sw[1:12], [o] + [eindeutig(x) for x in NAMEN if x in txt], [f"Vereinsbuch_der_Lundharde#{n}"], liegt_in=f"[[{o}]]")

# Höfe
for l in T["Hoefebuch_der_Lundharde"].split("\n"):
    m = re.match(r"^### (Hof (\d+) · (.+))", l)
    if not m: continue
    h, _, z = abschnitt("Hoefebuch_der_Lundharde", sauber(m[1]), True); txt = "\n".join(z)
    feld = dict(re.findall(r"^\| \*\*(.+?)\*\* \| (.+?) \|$", txt, re.M)); feld.pop("Karte", None); lage = next((l for l in z if l and l[0] not in "|-#*"), "")
    sw = [f"Lage: {feld.get('Betrieb', '')}. {erster_satz(lage)}"] + [f"{a}: {sauber(b)}" for a, b in feld.items() if a != "Betrieb"]
    if not feld: sw = [f"{a}: {erster_satz(b)}" for a, b in re.findall(r"^\*\*([^*\n]{3,40}?)\.\*\* (.+)", txt, re.M)]   # Höfe ohne Tabelle
    leute = [eindeutig(n) for n in NAMEN if n in txt]
    schreibe("Höfe", "hof", m[3].strip(), f"Hof {m[2]}" + (" · " + sw[0].split(": ", 1)[1] if sw else ""), sw[1:], leute + [o for o in ORTE if re.search(rf"\b{o}\b", txt)][:3], [f"Hoefebuch_der_Lundharde#{h}"], alias=[f"Hof {m[2]}"])

# Natur
NW = "Natur_und_Wetter_der_Lundharde"
NATUR = [("naturraum", "III · Die Naturräume"), ("gewässer", "IV · Gewässer"), ("tier", "V · Tiere und Pflanzen")]
for typ, kap in NATUR:
    h, _, z = abschnitt(NW, kap); 
    for x in [sauber(l[4:]) for l in z if l.startswith("### ")]:
        if typ == "gewässer" and not re.search(r"Lehne|Bardau|Nordau|Kreisflüsse|Netz", x) or x.startswith(("Zwei ", "Süß ")): continue
        _, _, zz = abschnitt(NW, x, True); sw = stichworte(zz)
        n = re.sub(r"^(?:Der|Die|Das) (?=[A-ZÄÖÜ])", "", re.split(r" — ", x)[0])
        schreibe("Natur und Landschaft", typ, n, sw[0] if sw else x, sw[1:], [o for o in ORTE if any(o in l for l in zz)], [f"{NW}#{x}"])

# Feste: „**Regel — Titel** · Ort; …“ in Jahrbüchern und Kreisterminkalender
fest = collections.OrderedDict()
for b in TERMINE:
    h = h2 = None
    for l in T[b].split("\n"):
        if l.startswith("#"):
            h = sauber(l.lstrip("# ")); h2 = h if l.startswith("## ") else h2; continue
        m = re.match(r"^\*\*(.+?) — (.+?)\*\*(.*)", l)
        if m and "Laufende Termine" in (h2 or ""): continue   # Wochenmarkt, Proben, Ratssitzungen: kein Fest
        if m and not re.search(r"Seit|Übungs|Jahreshauptversammlung", m[1] + m[2]):
            ort = {"Jahrbuch_Reetum": "Reetum", "Jahrbuch_Nesborg": "Nesborg"}.get(b) or next((o for o in ORTE if o in h), None)
            fest.setdefault((sauber(m[2]), ort), []).append((m[1], m[3].strip(" ·"), b, h))
dop = {n for n, c in collections.Counter(n for n, _ in fest).items() if c > 1}
for (n, ort), st in fest.items():
    if len(n) > 70: continue
    sw = [erster_satz(r) for _, r, _, _ in st if r]
    schreibe("Feste und Termine", "fest", f"{n} ({ort})" if n in dop and ort else n, " · ".join(dict.fromkeys(w for w, *_ in st)), sw, [ort] if ort else [], [f"{b}#{h}" for *_, b, h in st], wann=st[0][0])

# Ereignisse: Eckdaten des Zahlenregisters und die datierten Kapitel der Stadtbücher
h, _, z = abschnitt("Zahlenregister_der_Lundharde", "7 · Historische Eckdaten")
for e, j in re.findall(r"^\| ([^|]+?) \| ([\d–]+) \| Jahre? \|", "\n".join(z), re.M):
    e = sauber(e); jj = int(j[:4]); sw = []; fund = [f"Zahlenregister_der_Lundharde#{h}"]
    for b in ("Stadtbuch_Reetum", "Stadtbuch_Nesborg", "Landbuch_der_Lundharde"):
        for l in T[b].split("\n"):
            if re.match(rf"^### .*\b{jj}\b", l):
                x = sauber(l[4:])
                if not re.search(r"Brand|Domhof|Kreisstadt|Ende der Selbst|Kreisbildung|Frederikskoog|Stadtrecht|Bistum", x): continue
                sw += stichworte(abschnitt(b, x, True)[2], 6); fund.append(f"{b}#{x}")
    schreibe("Ereignisse", "ereignis", f"{re.split(r'[;,(]', e)[0].strip()} ({j})", f"{j} · {e}", list(dict.fromkeys(sw)), [o for o in ORTE if re.search(rf"\b{o}", e)] or ["Lundharde"], fund, zeit=j)

# Sagen
for l in T["Sagen_und_Geschichten_der_Lundharde"].split("\n"):
    m = re.match(r"^## (\d+ · (.+))", l)
    if m: 
        x = sauber(m[1]); z = abschnitt("Sagen_und_Geschichten_der_Lundharde", x, True)[2]; feld = dict(re.findall(r"^\| \*\*(.+?)\*\* \| (.+?) \|$", "\n".join(z), re.M))
        if "Ort" not in feld: continue   # Überblick, Was quer liegt
        sw = [f"{a}: {sauber(b)}" for a, b in (("Kern", feld.get("Kern", "")), ("Ort", feld["Ort"]), ("Wie ernst", feld.get("Wie ernst", "")))] + [erster_satz(l) for l in z if l and l[0] not in "|-#*"][:4]
        schreibe("Sagen", "sage", sauber(m[2]), sw[0] if sw else x, sw[1:], ["Lundharde"], [f"Sagen_und_Geschichten_der_Lundharde#{x}"])
print(dict(zahl))
