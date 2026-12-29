"""Baut die Kleiderschrank-Seiten mit Bildprompts (Leitfaden Kleiderschrank HTMLs) und prüft sie gegen Schritt 9.
Aufruf: python3 bauen.py            alle Figuren
        python3 bauen.py josefine_moulin
Je Figur liegt hier eine Datei mit Körperbeschreibung, Frisuren und Karten; Kennungen und Titel der Stücke kommen aus
Garderobe/Kleiderschrank <Name> II.md. Ergebnis: Garderobe/Kleiderschrank <Name> II.html."""
import collections, glob, importlib, json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); sys.dont_write_bytecode = True
GARD = os.path.join(os.path.dirname(os.path.dirname(HIER)), "Garderobe")
MARKEN = r"Ralph Lauren|Polo-|Ryzon|Pissei|Le Col|Shimano|Specialized|Skechers|Laurent|Malte|Haix|Rescue Kübler|Kübler|Oakley|Rockbros|Wahoo|Valentino|Calvin|SHEIN|Peugeot|Opel|logo"
STEIGERND = r"extremely|massive|enormous|gigantic|impossibly|exaggeratedly|overly|excessively"
VERDECKT = r"beneath the sleeve|hidden|partly covered|concealed"

def bauen(modul):
    f = importlib.import_module(modul); fehler = []
    md = open(os.path.join(GARD, f"Kleiderschrank {f.NAME} II.md"), encoding="utf-8").read()
    stuecke = dict(re.findall(r"^\*\*(\d(?: · [IVX]+)? · [a-z]) · (.+?)\*\*", md, re.M))
    kleidung = [k for k in stuecke if k.startswith("8")]; frisuren = [k for k in stuecke if k.startswith("6")]
    karten, zahl = [], collections.Counter()
    for n, (g, ids, fr, persp, pose, details, outfit, szene, licht, bew) in enumerate(f.KARTEN, 1):
        for i in ids:
            if i not in stuecke: fehler.append(f"Karte {n}: {i} fehlt im Kleiderschrank")
        zahl.update(ids)
        text = " ".join([f.BASIS.replace("{P}", persp), f.FRISUREN[fr], *details])
        schluss = f"Photorealistic full-body {persp} photograph, {licht}, {bew}, sharp focus, editorial lifestyle photography, full body visible from head to feet."
        prompt = f"{text}\n\nOUTFIT: {outfit}\n\nSCENE: {szene}\n\n{schluss}"
        for muster, was in ((MARKEN, "Marke"), (STEIGERND, "steigerndes Wort"), (VERDECKT, "Verdecktes"), (r"[äöüßÄÖÜ]", "deutsches Zeichen")):
            for m in re.findall(muster, prompt, re.I if was != "deutsches Zeichen" else 0): fehler.append(f"Karte {n}: {was} „{m}“")
        karten.append({"nr": n, "gruppe": g, "stuecke": [{"id": i, "titel": titel(stuecke.get(i, i))} for i in ids], "prompt": prompt})
    soll = set(kleidung) - set(f.WEGGELASSEN)
    fehler += [f"ohne Karte: {k}" for k in sorted(soll - set(zahl))] + [f"doch verwendet: {k}" for k in set(zahl) & set(f.WEGGELASSEN)]
    def doppelt(was, werte): fehler.extend(f"{was} doppelt: {w}" for w, c in collections.Counter(werte).items() if c > 1)
    doppelt("Kombination", [tuple(k[1]) for k in f.KARTEN]); doppelt("erstes Stück", [k[1][0] for k in f.KARTEN])
    doppelt("Szene", [k[7] for k in f.KARTEN]); doppelt("Pose und Perspektive", [(k[4], k[3]) for k in f.KARTEN]); doppelt("Licht", [k[8] for k in f.KARTEN])
    fz = collections.Counter(k[2] for k in f.KARTEN)
    fehler += [f"Frisur fehlt: {x}" for x in frisuren if not fz[x]]
    fehler += [f"Perspektive: {k[3]}" for k in f.KARTEN if k[3] not in ("front view", "three-quarter front view")]
    s = open(os.path.join(HIER, "seite.html"), encoding="utf-8").read()
    js = lambda x: json.dumps(x, ensure_ascii=False, indent=1).replace("</", "<\\/")
    for a, b in (("NAME", f.NAME), ("KICKER", f.KICKER), ("GRUPPEN", js([{"name": a, "text": b} for a, b in f.GRUPPEN])), ("CARDS", js(karten)), ("HINWEISE", js(f.HINWEISE))):
        s = s.replace(f"%%{a}%%", b)
    ziel = os.path.join(GARD, f"Kleiderschrank {f.NAME} II.html")
    json.loads(re.search(r"const CARDS = (\[.*?\n\]);", s, re.S)[1])
    if not fehler: open(ziel, "w", encoding="utf-8").write(s)
    print(f"{f.NAME}: {len(karten)} Karten, {len(set(zahl) & set(kleidung))} von {len(kleidung)} Stücken, mehrfach {[k for k, c in zahl.items() if c > 1]}, Frisuren {dict(sorted(fz.items()))}, {len(fehler)} Fehler")
    for x in fehler: print("  FEHLER", x)
    return fehler

def titel(t):
    klein = " ".join("-".join(w[:1] + w[1:].lower() for w in teil.split("-")) for teil in t.split(" "))
    for a, b in (("Weiss", "Weiß"), ("schliesse", "schließe")): klein = klein.replace(a, b)
    return re.sub(r"(?<!^)\b(Mit|Lang|Gesmokt|Hochtailliert|Asymmetrisch|Dunkle|Dunkelbraun|Schwarz|Weiß|Rosa|Rot|Grün)\b", lambda m: m[0].lower(), klein)

if __name__ == "__main__":
    namen = sys.argv[1:] or [os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(HIER, "*.py"))) if not p.endswith("bauen.py")]
    sys.exit(1 if sum((bauen(n) for n in namen), []) else 0)
