"""Erzeugt schriften.js: Umrisse frei lizenzierter Schriften (SIL Open Font License) für die Lackierungen.

Die Umrisse werden mitgeliefert statt einer Schriftdatei, damit jede Lackierung auf jedem Gerät gleich aussieht.
Aufruf: python3 schriften.py <Ordner mit entpackten @fontsource-Paketen>   (braucht fonttools und brotli)
"""
import json, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

# Kürzel: (Paket, Schnitt)
WAHL = {"fett": ("archivo-black", 400), "eng": ("anton", 400), "schreib": ("lobster", 400), "pinsel": ("kaushan-script", 400), "stift": ("permanent-marker", 400),
        "renn": ("racing-sans-one", 400), "slab": ("alfa-slab-one", 400), "rund": ("rubik", 900), "tech": ("audiowide", 400), "block": ("russo-one", 400),
        "passt": ("passion-one", 700), "schmal": ("saira-extra-condensed", 700), "bungee": ("bungee", 400), "college": ("graduate", 400), "oleo": ("oleo-script", 700)}
ZEICHEN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,'&!-/:+$’ÜÁ°"


class Stift(BasePen):
    def __init__(self, g, s):
        super().__init__(g); self.t = []; self.s = s; self.p = (0, 0)
    def z(self, *pts):
        aus = []
        for x, y in pts:
            q = (round(x * self.s), round(-y * self.s)); aus.append(f"{q[0]-self.p[0]} {q[1]-self.p[1]}")
        self.p = q
        return " ".join(aus).replace(" -", "-")
    def _moveTo(self, p): self.t.append("m" + self.z(p)); self.anfang = self.p
    def _lineTo(self, p): self.t.append("l" + self.z(p))
    def _curveToOne(self, a, b, c): self.t.append("c" + self.z(a, b, c))
    def _qCurveToOne(self, a, b): self.t.append("q" + self.z(a, b))
    def _closePath(self): self.t.append("z"); self.p = self.anfang


def main(ordner):
    aus = {}
    for kurz, (paket, schnitt) in WAHL.items():
        f = TTFont(next(Path(ordner).rglob(f"{paket}-latin-{schnitt}-normal.woff2"))); gs = f.getGlyphSet(); cm = f.getBestCmap()
        s = 400 / f["head"].unitsPerEm; g = {}
        for b in ZEICHEN:
            if ord(b) not in cm: continue
            n = cm[ord(b)]; st = Stift(gs, s); gs[n].draw(st); g[b] = [round(gs[n].width * s), "".join(st.t)]
        aus[kurz] = g
    ziel = Path(__file__).parent / "schriften.js"
    ziel.write_text("// Erzeugt von schriften.py: Umrisse freier Schriften (SIL Open Font License), 400 Einheiten je Geviert. Zeichen: [Breite, Pfad]\nconst SCHRIFTEN=" + json.dumps(aus, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print({k: len(json.dumps(v)) for k, v in aus.items()}, ziel.stat().st_size)


main(sys.argv[1])
