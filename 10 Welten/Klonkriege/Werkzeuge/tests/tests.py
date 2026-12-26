#!/usr/bin/env python3
"""Werkzeugtests: feste Abfragen gegen eine kleine erfundene Testwelt und eingebaute Fehler, die gemeldet werden müssen.
  python3 tests/tests.py [Fall] [--neu]    --neu übernimmt das Ergebnis als erwartet
Die Testwelt entsteht in einem Arbeitsordner außerhalb des Vaults; am Vault ändert der Test nichts.
Rückgabe 0, wenn alles gleich ist, sonst 1."""
import difflib, os, re, subprocess, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__)); WDB = os.path.join(os.path.dirname(HIER), "weltdb.py")
K = '---\ntyp: {t}\ndokumentart: kanon\nwelt: "[[Klonkriege]]"\n{x}---\n# {n}\n\n'
Q = "\n## Quellen\n- [Test](https://example.org)\n"


def person(n, x, st, bez): return K.format(t="figur", n=n, x=x) + "> [!info] Steckbrief\n" + "".join(f"> **{a}:** {b}\n" for a, b in st) + "\n## Beziehungen\n" + bez + Q


WELT = {
    "Klonkriege.md": '---\ntyp: welt\ndokumentart: kanon\n---\n# Klonkriege\n[[Testa Eins]] · [[Testo Zwei]] · [[Testbund]] · [[Testplanet (Fakten)]] · [[Testkreuzer]] · [[Teststation]] · [[Testbund (Fakten)]] · [[Testaner]] · [[Kriegschronik]]\n',
    "Völker/Testaner.md": K.format(t="volk", n="Testaner", x='aliases: ["Testanerin"]\nheimat: "[[Testplanet (Fakten)]]"\n') + "| Merkmal | Angabe |\n|---|---|\n| Heimat | [[Testplanet (Fakten)]] |\n" + Q,
    "Kriegschronik.md": K.format(t="zeitleiste", n="Kriegschronik", x="") + "## 20 VSY\nEin Satz.\n\n- **Schlacht von Testplanet:** Falke siegt.\n- **Fest danach:** Alle feiern.\n" + Q,
    "Charaktere/Testbund/Testa Eins.md": person("Testa Eins", 'aliases: ["Falke"]\nfraktion:\n  - "[[Testbund]]"\ngruppe: Testbund\nspezies: "Testanerin (Klon)"\nheimat: "[[Testplanet (Fakten)]]"\nstatus: "tot 19 VSY"\n',
        [("Geboren", "40 VSY"), ("Gestorben", "19 VSY"), ("Schüler", "[[Testo Zwei]]")], "- [[Testo Zwei]]: Schüler\n"),
    "Charaktere/Testbund/Testo Zwei.md": person("Testo Zwei", 'fraktion: ["[[Testbund (Fakten)]]"]\ngruppe: Testbund\nstatus: "überlebt den Krieg"\n', [("Geboren", "20 VSY")], "- [[Testa Eins]]: Meisterin\n"),
    "Gruppen/Testbund.md": K.format(t="fraktion", n="Testbund", x="") + "| Merkmal | Angabe |\n|---|---|\n| Führung | Testa Eins |\n| Sitz | [[Testplanet (Fakten)]] |\n\n- **Schlacht von Testplanet (20 VSY):** kämpft mit.\n\nWie sie leben, steht in [[Testbund (Fakten)]].\n" + Q,
    "Personen/Testbund (Fakten).md": K.format(t="fraktion", n="Testbund", x="") + "## Wie sie leben\nIm Test.\n" + Q,
    "Planeten/Mid Rim/Testplanet (Fakten).md": K.format(t="ort", n="Testplanet", x='region: "Mid Rim"\n') + "| Merkmal | Angabe |\n|---|---|\n| Region | Mid Rim |\n\n## In den Klonkriegen\n- **Schlacht (20 VSY):** Falke siegt.\n" + Q,
    "Raumschiffe/Kreuzer/Testkreuzer.md": K.format(t="objekt", n="Testkreuzer", x='laenge: "100 m"\n') + "| Merkmal | Angabe |\n|---|---|\n| Seite | [[Testbund]] |\n| Länge | 100 m |\n" + Q,
    "Raumschiffe/Raumstationen/Teststation.md": K.format(t="objekt", n="Teststation", x="") + "| Merkmal | Angabe |\n|---|---|\n| Ort | über [[Testplanet (Fakten)]] |\n" + Q,
}


class Welt:
    def __init__(self, d):
        self.w = os.path.join(d, "Welt"); os.makedirs(os.path.join(self.w, "Werkzeuge"))
        for p, t in WELT.items(): self.schreib(p, t)

    def schreib(self, p, t):
        p = os.path.join(self.w, p); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f: f.write(t)

    def ersetze(self, p, a, b):
        t = open(os.path.join(self.w, p), encoding="utf-8").read(); assert a in t, (p, a); self.schreib(p, t.replace(a, b))

    def __call__(self, *a):
        u = dict(os.environ, KLONKRIEGE_WELT=self.w, PYTHONDONTWRITEBYTECODE="1"); u.pop("KLONKRIEGE_WELTDB", None)
        r = subprocess.run([sys.executable, WDB, *a], capture_output=True, text=True, env=u)
        return f"$ {' '.join(a)}\n" + re.sub(r"\d{4}-\d\d-\d\d", "DATUM", r.stdout + r.stderr[-600:])


def abfragen(w):
    return "".join(w(*a) for a in (["ding", "Falke"], ["ding", "Schlacht von Testplanet"], ["mitglieder", "Testbund"], ["verbindung", "Testa Eins", "Testo Zwei"], ["liste", "station"],
                                   ["liste", "planet", "--region", "Mid"], ["zeitleiste", "--von", "22", "--bis", "19"], ["chronik"], ["chronik", "Fest"], ["ding", "Testaner"], ["lebt", "19"], ["lebt", "19", "Testbund"], ["lebt", "30"], ["name", "Testo Drei"],
                                   ["suche", "siegt"], ["dokumentart"], ["pruefen"], ["selbst"]))


def fehler(w):
    w("bauen")
    w.ersetze("Charaktere/Testbund/Testa Eins.md", 'status: "tot 19 VSY"', 'status: "tot 21 VSY"')
    w.ersetze("Charaktere/Testbund/Testo Zwei.md", "Meisterin", "Meisterin, kennt [[Niemand]]")
    w.ersetze("Raumschiffe/Kreuzer/Testkreuzer.md", "| Länge | 100 m |", "| Länge | 120 m |")
    w.ersetze("Gruppen/Testbund.md", "(20 VSY)", "(21 VSY)")
    w.ersetze("Raumschiffe/Raumstationen/Teststation.md", "dokumentart: kanon\n", "")
    w.ersetze("Kriegschronik.md", "## 20 VSY", "## 21 VSY"); w.ersetze("Charaktere/Testbund/Testa Eins.md", "Testanerin (Klon)", "Fremde")
    w.schreib("Lore/Ohne Lesestelle.md", K.format(t="lore", n="Ohne Lesestelle", x=""))
    return w("pruefen") + w("selbst")


def kennungen(w):
    a = w("wer", "Testkreuzer") + w("wer", "Testo Zwei")
    os.remove(os.path.join(w.w, "Raumschiffe/Kreuzer/Testkreuzer.md")); a += "Notiz gelöscht\n" + w("wer", "Testkreuzer")
    w.schreib("Raumschiffe/Kreuzer/Anderer.md", WELT["Raumschiffe/Kreuzer/Testkreuzer.md"].replace("Testkreuzer", "Anderer")); a += "neue Notiz\n" + w("wer", "Anderer")
    w.schreib("Raumschiffe/Kreuzer/Testkreuzer.md", WELT["Raumschiffe/Kreuzer/Testkreuzer.md"]); a += "Notiz wieder da\n" + w("wer", "Testkreuzer")
    c = "Charaktere/Testbund/"; a += w("umbenennen", "person", "Testo Zwei", "Testo Neu")
    os.rename(os.path.join(w.w, c + "Testo Zwei.md"), os.path.join(w.w, c + "Testo Neu.md")); return a + w("bauen") + w("wer", "Testo Neu")


def leer(w):
    for p in WELT:
        if p != "Klonkriege.md": os.remove(os.path.join(w.w, p))
    w.schreib("Klonkriege.md", "---\ntyp: welt\ndokumentart: kanon\n---\n# Klonkriege\n"); return w("bauen") + w("stand").split("gebaut")[0]


FAELLE = [("abfragen", abfragen), ("fehler", fehler), ("kennungen", kennungen), ("leer", leer)]

if __name__ == "__main__":
    neu = "--neu" in sys.argv; wort = next((a for a in sys.argv[1:] if not a.startswith("-")), ""); schlecht = 0
    for n, f in FAELLE:
        if wort not in n: continue
        with tempfile.TemporaryDirectory() as d: ist = f(Welt(d))
        p = os.path.join(HIER, "erwartet", n + ".txt")
        if neu:
            with open(p, "w", encoding="utf-8") as g: g.write(ist)
            print("geschrieben", n); continue
        if not os.path.exists(p): print("ohne Erwartung:", n); schlecht = 1; continue
        soll = open(p, encoding="utf-8").read()
        if ist == soll: print("gleich     ", n)
        else:
            schlecht = 1; print("ABWEICHUNG ", n)
            if wort: print("\n".join(difflib.unified_diff(soll.split("\n"), ist.split("\n"), "erwartet", "jetzt", lineterm="", n=0)))
    sys.exit(schlecht)
