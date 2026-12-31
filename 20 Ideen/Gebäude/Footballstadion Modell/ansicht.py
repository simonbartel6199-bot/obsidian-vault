"""Baut alle vier Fassungen des Stadions: für jede die Pläne und eine eigene 3D-Ansicht in ihrem Ordner, dazu Footballstadion_3D.html, in der man zwischen allen vier umschalten kann.

Aufruf: python3 ansicht.py. Jede Fassung rechnet stadion.py in einem eigenen Lauf. Was in mehreren Fassungen gleich ist (Park, Bahnhof, Bäume, untere Reihen), steht nur einmal
in der Datei: Punkte in Millimetern als Unterschied zum vorigen Punkt, nach Bytes sortiert und mit gzip gepackt.
"""
import base64, gzip, hashlib, json, pickle, subprocess, sys, tempfile
from array import array
from pathlib import Path

HIER = Path(__file__).parent
FASSUNGEN = [("rund mit Dach", []), ("rund ohne Dach", ["--ohne-dach"]), ("oval mit Dach", ["--oval"]), ("oval ohne Dach", ["--oval", "--ohne-dach"])]
VORRAT, NUMMER, GEPACKT = [], {}, {}


def ablegen(roh):
    """Nummer des Pakets im Vorrat; gleiche Pakete werden nur einmal abgelegt."""
    k = hashlib.sha1(roh).digest()
    if k not in GEPACKT: GEPACKT[k] = base64.b64encode(gzip.compress(roh, 9, mtime=0)).decode()
    if k not in NUMMER: NUMMER[k] = len(VORRAT); VORRAT.append(GEPACKT[k])
    return NUMMER[k]


def ebenen(roh, n): return b"".join(roh[i::n] for i in range(n))


def folge(werte):
    """Ganze Zahlen als Unterschiede zum Vorgänger, mit dem Vorzeichen im letzten Bit, damit kleine Zahlen klein bleiben."""
    v = 0; o = array("I")
    for w in werte: d = w - v; v = w; o.append(d * 2 if d >= 0 else -2 * d - 1)
    return ebenen(o.tobytes(), 4)


def form(p, d):
    """Punkte (Millimeter) und Dreiecke einer Farbe."""
    nummer, ecken = {}, []
    for t in d:
        for i in t: ecken.append(nummer.setdefault(tuple(round(v * 1000) for v in p[i]), len(nummer)))
    q = list(nummer); return b"".join(folge([r[k] for r in q]) for k in range(3)), folge(ecken)


def auslagern(o):
    """Lange Zahlenlisten in Textform kommen in den Vorrat; an ihrer Stelle steht {"_": Nummer}."""
    if isinstance(o, dict): return {k: auslagern(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [auslagern(v) for v in o]
    if isinstance(o, str) and len(o) > 400: return {"_": ablegen(ebenen(base64.b64decode(o), 2))}
    return o


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as ordner:
        laeufe = [subprocess.Popen([sys.executable, str(HIER / "stadion.py"), *z, "--teil", f"{ordner}/{i}"]) for i, (_, z) in enumerate(FASSUNGEN)]
        if any([l.wait() for l in laeufe]): sys.exit("Eine Fassung ließ sich nicht bauen.")
        teile = [pickle.loads(Path(f"{ordner}/{i}").read_bytes()) for i in range(4)]
    for t in teile: t["netze"] = [[f, t["farben"][f], *form(p, d)] for f, (p, d) in t["teile"].items()]
    vorlage = (HIER / "ansicht_vorlage.html").read_text(encoding="utf-8")

    def seite(wahl, ziel, titel):
        VORRAT.clear(); NUMMER.clear(); liste = []
        for i in wahl:
            t = teile[i]; netze = [[f, c, ablegen(p), ablegen(e)] for f, c, p, e in t["netze"]]; name = FASSUNGEN[i][0]
            liste.append([name[0].upper() + name[1:], ablegen(json.dumps(dict(F=auslagern(t["daten"]), Z=t["zahlen"], netze=netze), separators=(",", ":"), ensure_ascii=False).encode())])
        text = vorlage.replace("@@TITEL@@", titel).replace("@@FASSUNGEN@@", json.dumps(liste, ensure_ascii=False)).replace("@@VORRAT@@", json.dumps(VORRAT, separators=(",", ":")))
        (HIER / ziel).write_text(text, encoding="utf-8"); print(f"{ziel}: {len(text) / 1e6:.1f} MB")

    seite(range(4), "Footballstadion_3D.html", "Footballstadion")
    for i, (name, _) in enumerate(FASSUNGEN): seite([i], f"{name}/Footballstadion {name} 3D.html", f"Footballstadion {name}")
