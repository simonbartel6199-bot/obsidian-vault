#!/usr/bin/env python3
"""Neue Person in einem Schritt (Simon, 25.12.2026). Nur für Personen, die Simon freigegeben hat (Leitfaden Personen:
erst Entwurf im Chat, nach Freigabe in den Band).

  python3 person.py neu "Vorname Nachname" --alter 44 --rolle "Bootsverleih am Kai" \\
          --ort Gartenfeld --teilgebiet "Im Kanalviertel" --text "verleiht …" [--betrieb "Bootsverleih Kai"] [--probe]

Was geschieht:
  1. Name prüfen (namen.py pruefen, Bezugsjahr aus welt_jahr.json); passt er nicht, bricht der Befehl ab (--trotzdem übergeht das).
  2. Eintrag „**Name (Alter), Rolle** — Text“ im Buch der Menschen (Firbrook oder Dörfer, je nach Ort) unter
     „## Ort“ / „### Teilgebiet“, vor der Zeile „*Kleine Geschäfte ohne eigene Personen …*“ oder am Ende des Teilgebiets.
  3. Mit --betrieb: im Viertel- oder Ortsband die Zeile „**Betrieb**, …“ um „; **Name**, Alter“ ergänzt (wenn dort noch
     niemand steht).
  4. menschen.py schreiben: Zeile in der Personentabelle des Bands, Zählzeilen (Summe, Frauen/Männer, Teilgebiet).
  5. Ohne --probe danach alle_notizen.sh (Stichworte, Namensregister, Kennung) und die Selbstprüfung der Datenbank.
"""
import os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HIER, "..", "Bände")
import json
BEZUGSJAHR = json.load(open(os.path.join(HIER, "welt_jahr.json"), encoding="utf-8"))["bezugsjahr"]   # jahreswechsel.py setzt es


def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d


def lies(p):
    with open(p, encoding="utf-8") as f: return f.read()


def schreib(p, t):
    with open(p, "w", encoding="utf-8") as f: f.write(t)


def buchdatei(ort):
    for d in ("Buch_der_Menschen_Firbrook.md", "Buch_der_Menschen_Doerfer.md"):
        if re.search(r"^## " + re.escape(ort) + r"\s*$", lies(os.path.join(B, d)), re.M): return d
    return None


def eintragen(text, ort, tg, zeile):
    z = text.split("\n")
    try: a = next(i for i, x in enumerate(z) if x.strip() == f"## {ort}")
    except StopIteration: raise SystemExit(f"Abschnitt „## {ort}“ nicht gefunden")
    ende = next((i for i in range(a + 1, len(z)) if z[i].startswith("## ")), len(z))
    try: t = next(i for i in range(a + 1, ende) if z[i].strip() == f"### {tg}")
    except StopIteration: raise SystemExit(f"Teilgebiet „### {tg}“ unter {ort} nicht gefunden")
    t_ende = next((i for i in range(t + 1, ende) if z[i].startswith("### ") or z[i].startswith("## ")), ende)
    ziel = next((i for i in range(t + 1, t_ende) if z[i].startswith("*Kleine Geschäfte")), None)
    if ziel is None:   # hinter den letzten Personeneintrag des Teilgebiets
        pers = [i for i in range(t + 1, t_ende) if re.match(r"^\*\*.+? \(\d+\), .+?\*\*\s+—", z[i])]
        ziel = (pers[-1] + 1) if pers else t + 1
        z[ziel:ziel] = ["", zeile]
    else:
        z[ziel:ziel] = [zeile, ""]
    return "\n".join(z)


def main(a):
    if not a or a[0] != "neu" or len(a) < 2: print(__doc__); return 1
    name = a[1]; alter = int(opt(a, "--alter", "0")); rolle = opt(a, "--rolle"); ort = opt(a, "--ort")
    tg = opt(a, "--teilgebiet"); text = opt(a, "--text"); betrieb = opt(a, "--betrieb")
    if not (alter and rolle and ort and tg and text): print("Es fehlen --alter, --rolle, --ort, --teilgebiet oder --text."); return 1
    r = subprocess.run([sys.executable, "namen.py", "pruefen", name, "--jahr", str(BEZUGSJAHR - alter)], cwd=HIER,
                       capture_output=True, text=True).stdout.strip()
    print(f"Name: {r}")
    if r != "passt" and "--trotzdem" not in a: print("Abgebrochen (Name). Mit --trotzdem eintragen, wenn Simon es so will."); return 2
    d = buchdatei(ort)
    if not d: print(f"Kein Buch der Menschen mit „## {ort}“."); return 1
    p = os.path.join(B, d); t = lies(p)
    if f"**{name} (" in t: print(f"{name} steht schon im {d}."); return 1
    zeile = f"**{name} ({alter}), {rolle}** — {text.strip()}"
    schreib(p, eintragen(t, ort, tg, zeile)); print(f"eingetragen: {d}, {ort} / {tg}")
    if betrieb:
        for pre in ("Viertelband_", "Ortsband_"):
            bp = os.path.join(B, pre + ort.replace("ü", "ue").replace("ö", "oe").replace("ä", "ae") + ".md")
            if not os.path.exists(bp): continue
            bt = lies(bp)
            m = re.search(r"^(\s*-\s+\*\*" + re.escape(betrieb) + r"\*\*[^\n]*)$", bt, re.M)
            if not m: print(f"Betrieb „{betrieb}“ im {os.path.basename(bp)} nicht als Listenpunkt gefunden – bitte von Hand"); break
            if re.search(r"; \*\*[^*]+\*\*, \d+", m[1]): print("Am Betrieb steht schon eine Person – nicht geändert"); break
            schreib(bp, bt.replace(m[1], m[1].rstrip() + f"; **{name}**, {alter}", 1)); print(f"Betrieb ergänzt: {os.path.basename(bp)}")
            break
    print(subprocess.run([sys.executable, "menschen.py", "schreiben"], cwd=HIER, capture_output=True, text=True).stdout.strip())
    if "--probe" in a: return 0
    subprocess.run(["sh", "alle_notizen.sh"], cwd=HIER, capture_output=True)
    sp = subprocess.run([sys.executable, "weltdb.py", "selbst"], cwd=HIER, capture_output=True, text=True).stdout
    print(next((z for z in sp.split("\n") if "Fehler, " in z), ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
