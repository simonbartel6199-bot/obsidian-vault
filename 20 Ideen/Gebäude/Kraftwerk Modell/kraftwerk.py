"""Idee Kraftwerk: Lageplan, zwei Ansichten und 3D-Modell aus den Maßen in grossbauten.py (Karte Bergsee), mit dem Bauschmuck aus schmuck.py.

Die Maße stehen nur einmal, in der Funktion ewerk(). Aufruf: python3 kraftwerk.py
1 Einheit = 1 m. Im Lageplan liegt der Fluss oben, links ist Süden, der Blick geht von oben auf die Stadtseite unten. Alles ist Entwurf.
"""
import json, struct, sys
from pathlib import Path
import numpy as np

HIER = Path(__file__).resolve().parent; sys.path.insert(0, str(HIER.parent.parent / "Reine Ideen" / "Karte Bergsee")); sys.dont_write_bytecode = True
import shapely
import grossbauten as G
import innen, modell as modell_3d
from bauteile import KOERPER

L, B = 200, 120      # Grundstück
SCHRIFT = 'font-family="Helvetica,Arial,sans-serif" fill="#22262b"'


def svg(name, x0, y0, l, b, inhalt): (HIER / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {l} {b}" width="{l * 6}" height="{b * 6}">\n' + "\n".join(inhalt) + "\n</svg>\n", encoding="utf-8")
def text(x, y, t, g=3, a="middle", d=0): return f'<text x="{x}" y="{y}" font-size="{g}" text-anchor="{a}" {SCHRIFT} stroke="#fff" stroke-width=".7" stroke-linejoin="round" paint-order="stroke"' + (f' transform="rotate({d} {x} {y})"' if d else "") + f'>{t}</text>'
def mass(a, e, y, t): return f'<!-- Maß {t} --><path d="M{a},{y}H{e}M{a},{y - 1.2}v2.4M{e},{y - 1.2}v2.4" stroke="#22262b" stroke-width=".25" fill="none"/>' + text((a + e) / 2, y - 1, t, 2.6)
def hoehe(x, z, t, j=1): return f'<!-- Höhe {t} --><path d="M{x},{-z}h{4 * j}" stroke="#22262b" stroke-width=".25"/>' + text(x + 5 * j, -z + .9, t, 2.6, "start" if j > 0 else "end")


def flaechen(bau, blick):
    """Alle Flächen, die zum Betrachter zeigen, von hinten nach vorn. blick: Richtung zum Betrachter."""
    aus = []
    for p, f in bau.f:
        n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / (np.linalg.norm(n) + 1e-12)
        if n @ blick > .02: aus.append(((p @ blick).mean(), p, G._farbe(f, .86 + .16 * float(n @ blick))))
    return sorted(aus, key=lambda a: a[0])
def schmuckflaechen(blick, achse):
    """Der Bauschmuck für eine Ansicht: je Körper und Richtung eine Fläche, dazu ihre Tiefe."""
    aus = []
    for k in SCHMUCK:
        t = k["P"][k["T"]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); h = (n @ blick).round(1)
        for s in set(h[h > .15]): s_ = shapely.unary_union([shapely.Polygon(np.c_[achse * q[:, 0], -q[:, 2]]).buffer(.004, join_style=2) for q in t[h == s]]).simplify(.01); aus.append(((k["P"] @ blick).max() + .3, s_, G._farbe(modell_3d.F.get(k["f"], k["f"]), .86 + .16 * float(s))))
    return aus
def pfad(p): return "M" + "L".join(f"{round(float(x), 2)},{round(float(y), 2)}" for x, y in p) + "Z"


def lageplan(bau):
    o = ['<!-- Grund und Fluss --><path d="M-112,-86H112V72H-112Z" fill="#eef0e6"/><path d="M-112,-86H112V-62H-112Z" fill="#8db9d6"/>', f'<!-- Grundstück 200 x 120 m --><path d="M{-L / 2},{-B / 2}h{L}v{B}h{-L}Z" fill="#d9d4c6" stroke="#7a6a4c" stroke-width=".5"/>', '<!-- Uferweg auf dem Kai, 7 m breit --><path d="M-98,-55.5H98" stroke="#f1e6c8" stroke-width="7"/>', '<!-- 20 Stellplätze --><path fill="#fff" stroke="#8a8f94" stroke-width=".15" d="' + "".join(f"M{35 + 2.7 * i - 1.2:.1f},8h2.4v5h-2.4Z" for i in range(20)) + '"/>', '<!-- Bauten von oben --><g stroke="#2a2622" stroke-width=".12" stroke-linejoin="round">']
    o += [f'<path fill="{f}" d="{pfad(np.c_[p[:, 0], p[:, 1]])}"/>' for _, p, f in flaechen(bau, np.array((0, 0, 1.)))] + ["</g>"]
    o += [text(-37, 7.2, "Kesselhaus", 4), text(-71, -20.8, "Turbinenhalle am Fluss", 3), text(-37, 35.2, "Turbinenhalle zur Stadt", 3), text(-37, 51.2, "Nebenräume", 2.6), text(-37, -39.8, "Schauseite", 3), text(57, -25.8, "Halle der Büros", 2.8, d=-90), text(41, -18.8, "Zinnenbau", 2.8, d=-90), text(73, -18.8, "Walmdachbau", 2.8, d=-90), text(22, -6.8, "Glasgang", 2.6), text(62, 30.2, "Umspannwerk", 3), text(62, 43.7, "Umspanner", 2.6), text(-79, -59.3, "Kran", 2.6), text(40, -55.3, "Uferweg auf dem Kai", 3), text(0, -76.8, "Fluss", 5), text(-96, 65.2, "Kraftwerk, Lageplan (Entwurf)", 4.5, "start"), mass(-83, 9, 56.5, "92 m"), mass(33.5, 80.5, -50, "47 m"), '<!-- Norden --><path d="M92,65h12l-3,-1.8m3,1.8l-3,1.8" stroke="#22262b" stroke-width=".5" fill="none"/>' + text(98, 68.7, "etwa Norden", 2.6), '<!-- Maßstab --><path d="M80,-79h20M80,-80v2M100,-80v2" stroke="#22262b" stroke-width=".4"/>' + text(90, -79.3, "20 m", 2.8)]
    svg("Kraftwerk Lageplan", -112, -86, 224, 158, o)


def ansicht(bau, name, titel, j, marken, fluss):
    """j = -1: vom Fluss gesehen (Norden links), 1: von der Stadt (Norden rechts)."""
    o = ['<!-- Himmel und Boden --><path d="M-115,-74H115V2H-115Z" fill="#e6eef3"/>' + f'<path d="M-115,0H115V9H-115Z" fill="{"#8db9d6" if fluss else "#cfc8b6"}"/>' + (f'<path d="M-100,0H100V2.2H-100Z" fill="#a9a292"/>' if fluss else ""), '<!-- Bauten --><g stroke="#2a2622" stroke-width=".07" stroke-linejoin="round">']
    blick = np.array((0., j, 0)); alle = [(t, pfad(np.c_[j * p[:, 0], -p[:, 2]]), f, 0) for t, p, f in flaechen(bau, blick)] + [(t, "".join(pfad(r.coords[:-1]) for q in getattr(p, "geoms", [p]) for r in (q.exterior, *q.interiors)), f, 1) for t, p, f in schmuckflaechen(blick, j)]
    o += [f'<path fill="{f}" d="{d}"' + (' stroke-width=".03"' if s else "") + "/>" for _, d, f, s in sorted(alle, key=lambda a: a[0])] + ["</g>", text(-112, -68, titel, 4.5, "start")] + marken
    svg(name, -115, -74, 230, 83, o)


def modell(d):
    """glTF mit einem Material je Farbe, y nach oben."""
    j = dict(asset=dict(version="2.0", generator="kraftwerk.py"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); roh = b""
    for i, (f, t) in enumerate(d.items()):
        P, T = np.unique(t[:, ::-1][..., (0, 2, 1)].reshape(-1, 3).round(3).astype("<f4"), axis=0, return_inverse=True); T = T.reshape(-1).astype("<u4")      # ohne Normalen zeigt glTF die Flächen kantig
        for a, ziel in ((P, 34962), (T, 34963)): j["bufferViews"].append(dict(buffer=0, byteOffset=len(roh), byteLength=a.nbytes, target=ziel)); roh += a.tobytes()
        j["accessors"] += [dict(bufferView=2 * i, componentType=5126, count=len(P), type="VEC3", min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=2 * i + 1, componentType=5125, count=len(T), type="SCALAR")]
        j["materials"].append(dict(name=f, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round((int(f[k:k + 2], 16) / 255) ** 2.2, 4) for k in (1, 3, 5)] + [1], metallicFactor=0, roughnessFactor=.85))); j["meshes"].append(dict(name=f"Flächen {f}", primitives=[dict(attributes=dict(POSITION=2 * i), indices=2 * i + 1, material=i)])); j["nodes"].append(dict(name=f"Flächen {f}", mesh=i)); j["scenes"][0]["nodes"].append(i)
    j["buffers"] = [dict(byteLength=len(roh))]; k = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); k += b" " * (-len(k) % 4); (HIER / "Kraftwerk.glb").write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(k) + len(roh)) + struct.pack("<I4s", len(k), b"JSON") + k + struct.pack("<I4s", len(roh), b"BIN\0") + roh)


if __name__ == "__main__":
    bau, d = G.dreiecke("ewerk"); lageplan(bau); innen.baue(); SCHMUCK = [k for k in KOERPER if k["g"].startswith("Schmuck")]; d = dict(d)
    for k in SCHMUCK: f = modell_3d.F.get(k["f"], k["f"]); d.setdefault(f, []); d[f] = [*d[f], *k["P"][k["T"]]]
    d = {f: np.asarray(t, float) for f, t in d.items()}
    ansicht(bau, "Kraftwerk Ansicht Fluss", "Kraftwerk, Ansicht vom Fluss (Entwurf)", -1, [hoehe(84, 61, "Schornsteine 61 m"), hoehe(86, 34, "Kesselhaus 34 m"), hoehe(86, 22.4, "Halle 22,4 m"), hoehe(-82, 22.5, "First 22,5 m", -1), text(37, 6, "Schauseite nach Charlottenburg", 3), text(-57, 6, "Büros nach Cottbus", 3)], True)
    ansicht(bau, "Kraftwerk Ansicht Stadt", "Kraftwerk, Ansicht von der Stadt (Entwurf)", 1, [hoehe(-84, 61, "Schornsteine 61 m", -1), hoehe(-86, 19.6, "Halle 19,6 m", -1), hoehe(-86, 10, "Nebenräume 10 m", -1), text(-37, 6, "Turbinenhalle und Nebenräume", 3), text(62, 6, "Umspannwerk", 3)], False)
    modell(d); a = np.concatenate([t.reshape(-1, 3) for t in d.values()]); print(len(a) // 3, "Dreiecke, Ausdehnung", a.min(0).round(1), a.max(0).round(1))
