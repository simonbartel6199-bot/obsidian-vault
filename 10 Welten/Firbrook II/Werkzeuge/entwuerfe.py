#!/usr/bin/env python3
"""Entwürfe im Blick (Simon, 25.12.2026).

Projektregel: Alles kommt als Entwurf in die Dokumente; nach Simons Bestätigung werden die Vermerke „Entwurf“ und „offen“
entfernt. Dieses Werkzeug hält die offenen Vermerke sichtbar und nimmt sie auf Freigabe heraus.

  python3 entwuerfe.py liste                    Übersicht nach „00 Inbox/Entwürfe Firbrook II.md“ (dokumentart arbeit)
  python3 entwuerfe.py freigeben <Datei> [--abschnitt "Überschrift"] [--probe]
                                                nimmt *(Entwurf)* und *(… offen)* aus der Datei bzw. aus dem Abschnitt
                                                (bis zur nächsten Überschrift gleicher oder höherer Ebene)

Gezählt werden *(Entwurf)*, (Entwurf), *(offen)* und *(… offen)* in Bänden, Erzählgrundlagen, Plänen (auch Skripten) und
Garderobe; nicht in Zeilen, die die Kennzeichnung erklären („Kennzeichnung“, „bedeutet“, „steht für“), und nicht in
Stichworten, Werkzeugen, Arbeitsdokumenten und Geschichten.
"""
import datetime, glob, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.normpath(os.path.join(HIER, ".."))
VAULT = os.path.normpath(os.path.join(WELT, "..", ".."))
ORDNER = ("Bände", "Erzählgrundlagen", "Plaene", "Garderobe")
VERMERK = re.compile(r"\s?\*?\((?:Entwurf|offen|[^()\n]{1,40}? offen)\)\*?")
ERKLAERT = re.compile(r"Kennzeichnung|bedeutet|steht für|heißt hier|Vermerk", re.I)
ZIEL = os.path.join(VAULT, "00 Inbox", "Entwürfe Firbrook II.md")


def dateien():
    for o in ORDNER:
        for p in sorted(glob.glob(os.path.join(WELT, o, "**", "*"), recursive=True)):
            if p.endswith((".md", ".py")) and os.path.isfile(p): yield p


def funde():
    out = []
    for p in dateien():
        kopf = ""
        try: zeilen = open(p, encoding="utf-8").read().split("\n")
        except Exception: continue
        py = p.endswith(".py")
        for i, z in enumerate(zeilen, 1):
            h = None if py else re.match(r"^#{1,6}\s+(.+)", z)
            if h: kopf = h[1].strip()
            if py and not z.lstrip().startswith("#"): continue   # in Skripten nur Kommentarzeilen: dort steht, was offen ist
            if VERMERK.search(z) and not ERKLAERT.search(z):
                art = "Entwurf" if "Entwurf" in z else "offen"
                out.append((os.path.relpath(p, WELT), kopf, i, art, re.sub(r"\s+", " ", z.strip())[:160]))
    return out


def liste():
    f = funde()
    je = {}
    for d, k, i, a, t in f: je.setdefault(d, []).append((k, i, a, t))
    heute = datetime.date.today().isoformat()
    z = ["---", "dokumentart: arbeit", "---", "# Entwürfe Firbrook II", "",
         f"*Erzeugt am {heute} von `Werkzeuge/entwuerfe.py liste` (auch automatisch nach jedem Push). Arbeitsliste, kein Kanon. "
         f"Freigeben: Simon sagt im Chat, was bestätigt ist; dann `entwuerfe.py freigeben <Datei> --abschnitt \"…\"`.*", "",
         f"**{sum(1 for x in f if x[3] == 'Entwurf')} Entwürfe, {sum(1 for x in f if x[3] == 'offen')} offene Punkte in {len(je)} Dateien.**", ""]
    for d in sorted(je, key=lambda x: (-len(je[x]), x)):
        z.append(f"## {d} ({len(je[d])})"); z.append("")
        z.append("| Abschnitt | Zeile | Art | Stelle |"); z.append("|---|---|---|---|")
        for k, i, a, t in je[d]:
            z.append(f"| {k.replace('|', '/')} | {i} | {a} | {t.replace('|', '/')} |")
        z.append("")
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    alt = open(ZIEL, encoding="utf-8").read() if os.path.exists(ZIEL) else ""
    neu = "\n".join(z) + "\n"
    if re.sub(r"Erzeugt am \S+", "", alt) != re.sub(r"Erzeugt am \S+", "", neu):
        with open(ZIEL, "w", encoding="utf-8") as fh: fh.write(neu)
    return len(f), len(je)


def freigeben(datei, abschnitt=None, probe=False):
    p = datei if os.path.isabs(datei) else next((x for x in (os.path.join(WELT, datei), os.path.join(WELT, "Bände", datei),
                                                              os.path.join(WELT, "Bände", datei + ".md")) if os.path.exists(x)), None)
    if not p: raise SystemExit(f"Datei nicht gefunden: {datei}")
    zeilen = open(p, encoding="utf-8").read().split("\n")
    von, bis = 0, len(zeilen)
    if abschnitt:
        try: von = next(i for i, z in enumerate(zeilen) if re.match(r"^#{1,6}\s+" + re.escape(abschnitt) + r"\s*$", z))
        except StopIteration: raise SystemExit(f"Abschnitt nicht gefunden: {abschnitt}")
        ebene = len(re.match(r"^(#+)", zeilen[von])[1])
        bis = next((i for i in range(von + 1, len(zeilen)) if re.match(r"^#{1,%d}\s" % ebene, zeilen[i])), len(zeilen))
    n = 0
    for i in range(von, bis):
        if VERMERK.search(zeilen[i]) and not ERKLAERT.search(zeilen[i]):
            neu = VERMERK.sub("", zeilen[i]).rstrip()
            if probe: print(f"{i + 1}: {zeilen[i].strip()[:120]}\n   → {neu.strip()[:120]}")
            zeilen[i] = neu; n += 1
    if not probe and n:
        with open(p, "w", encoding="utf-8") as fh: fh.write("\n".join(zeilen))
    return n


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "liste":
        n, d = liste(); print(f"{n} Vermerke in {d} Dateien → 00 Inbox/Entwürfe Firbrook II.md")
    elif len(a) >= 2 and a[0] == "freigeben":
        ab = a[a.index("--abschnitt") + 1] if "--abschnitt" in a else None
        n = freigeben(a[1], ab, "--probe" in a)
        print(f"{n} Vermerke {'würden entfernt' if '--probe' in a else 'entfernt'}")
    else:
        print(__doc__)
