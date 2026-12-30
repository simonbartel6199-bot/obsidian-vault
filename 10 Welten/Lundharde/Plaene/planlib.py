"""Gemeinsame Zeichenbefehle der Lundharde-Pläne (wie lib.py bei Burg und Rennstrecke in Firbrook).

Die Planskripte liegen neben ihrer SVG und zeichnen nur mit diesen Befehlen; hier steht nichts über die Welt.
Kein Zufall, keine Uhrzeit: jeder Lauf erzeugt dieselbe Zeichnung. Nur Python 3, keine Zusatzpakete.

  p = Plan(__file__, "0 0 1000 1120", 1000, 1120, massstab=0.12)
  p.flaeche([(x, y), …], fill=…)      geschlossene Fläche      p.linienzug([(x, y), …], stroke=…)   offener Zug
  p.flaechen([[…], […]], fill=…)      mehrere Teilflächen oder Flächen mit Loch
  p.pfad("M… C…", fill=…)             freie Form mit Kurven
  p.rechteck(x, y, b, h, fill=…)      p.kreis(x, y, r, …)      p.linie(x1, y1, x2, y2, …)
  p.text(x, y, "Text", font_size=…)   p.zeichen("polygon", …)  jedes andere SVG-Element
  with p.gruppe(transform=…):         alles darin steht in einer Gruppe
  p.fertig()                          schreibt die SVG neben das Skript

Eigenschaften heißen wie in SVG, mit Unterstrich statt Bindestrich (stroke_width, text_anchor); class_ steht für class.
`massstab` sind Zeichnungseinheiten je Meter; p.m(12) rechnet zwölf Meter in Einheiten um. None: nicht maßstäblich.
"""
import os
from contextlib import contextmanager
from xml.sax.saxutils import escape, quoteattr


def z(v):
    """Zahl oder Text so, wie sie in der Zeichnung stehen."""
    return str(v)


def zug(punkte, zu=False):
    return "M" + " L".join(f"{z(x)},{z(y)}" for x, y in punkte) + (" Z" if zu else "")


class Plan:
    def __init__(self, skript, viewbox, breite=None, hoehe=None, massstab=None, **eig):
        self.ziel = os.path.splitext(os.path.abspath(skript))[0] + ".svg"
        self.massstab, self.tiefe, self.o = massstab, 0, []
        kopf = dict(xmlns="http://www.w3.org/2000/svg", viewBox=viewbox)
        if breite is not None: kopf["width"] = breite
        if hoehe is not None: kopf["height"] = hoehe
        self.o.append("<svg" + self._eig({**kopf, **eig}) + ">")

    @staticmethod
    def _eig(eig):
        return "".join(f" {k.rstrip('_') if k == 'class_' else k.replace('_', '-')}={quoteattr(z(v))}"
                       for k, v in eig.items() if v is not None)

    def m(self, meter):
        return round(meter * self.massstab, 1)

    def zeichen(self, art, inhalt=None, **eig):
        kopf = "  " * self.tiefe + f"<{art}" + self._eig(eig)
        self.o.append(kopf + ("/>" if inhalt is None else f">{escape(inhalt)}</{art}>"))

    @contextmanager
    def gruppe(self, art="g", **eig):
        self.o.append("  " * self.tiefe + f"<{art}" + self._eig(eig) + ">"); self.tiefe += 1
        yield
        self.tiefe -= 1; self.o.append("  " * self.tiefe + f"</{art}>")

    def ebene(self, name):
        """Kommentar in der SVG: ab hier beginnt diese Ebene."""
        self.o.append("  " * self.tiefe + f"<!-- {name.replace('--', '–')} -->")

    def flaeche(self, punkte, **eig): self.zeichen("path", d=zug(punkte, True), **eig)
    def linienzug(self, punkte, **eig): self.zeichen("path", d=zug(punkte), **eig)
    def flaechen(self, teile, **eig): self.zeichen("path", d=" ".join(zug(t, True) for t in teile), **eig)
    def linienzuege(self, teile, **eig): self.zeichen("path", d=" ".join(zug(t) for t in teile), **eig)
    def pfad(self, d, **eig): self.zeichen("path", d=d, **eig)
    def rechteck(self, x, y, b, h, **eig): self.zeichen("rect", x=x, y=y, width=b, height=h, **eig)
    def kreis(self, x, y, r, **eig): self.zeichen("circle", cx=x, cy=y, r=r, **eig)
    def linie(self, x1, y1, x2, y2, **eig): self.zeichen("line", x1=x1, y1=y1, x2=x2, y2=y2, **eig)
    def text(self, x, y, inhalt, **eig): self.zeichen("text", inhalt, x=x, y=y, **eig)

    def fertig(self):
        with open(self.ziel, "w", encoding="utf-8") as f:
            f.write("\n".join(self.o + ["</svg>"]) + "\n")
        print(self.ziel)
