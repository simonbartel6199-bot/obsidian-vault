#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Firbrook II: Beziehungsnetz der Hauptfiguren als interaktive Seite, SVG und Lesefassung. Python 3, Standardbibliothek.

Nichts über die Figuren steht in diesem Skript. Es liest bei jedem Lauf neu:
  Erzählgrundlagen/Privates_Netz_Firbrook   Personen (1), Orte (3), Paare mit Stufe und Text (4), Konstellationen und Band (5).
                                            Das ist immer der heutige Stand und maßgeblich.
  Arbeitsdokumente/Beziehungsverlauf        eine Tabellenzeile je Veränderung. Daraus rechnet das Skript frühere Stände zurück.
Kommt eine Hauptfigur dazu, ein Paar, ein Ort oder eine neue Stufe, ändert sich die Grafik beim nächsten Lauf von selbst.

  python3 beziehungsnetz.py                 zeichnen (Grafiken/Beziehungsnetz/, Lesefassung_Beziehungsnetz)
  python3 beziehungsnetz.py --ziel ORDNER   in einen anderen Ordner zeichnen
  python3 beziehungsnetz.py pruefen         nur prüfen, nichts schreiben
  python3 beziehungsnetz.py aendern A B STUFE --am JJJJ-MM-TT --ausloeser "…" [--stimmung "…"] [--richtung beide|hin|her] [--text "…"]
        ändert das Private Netz und trägt die Veränderung in den Verlauf ein, danach wird gezeichnet.
        STUFE: tragend, vorhanden, lose, fremd (dieselbe Stufe nochmals, wenn sich nur Stimmung oder Richtung ändert)
        --richtung hin: von A nach B, her: von B nach A · --text ersetzt den Satz, der im Netz zum Paar steht
        Neue tragende Paare bekommen die Absätze des Leitfadens als *(offen)*. Aus tragend heraus nur von Hand (Text ginge verloren).

Mitlesen (beziehungsfragen.py; Chronik und Kapitel): fragt, ob sich etwas verändert hat, und trägt die Antwort ein.
  python3 beziehungsnetz.py fragen          angekreuzte Antworten eintragen, Chronik und Kapitel durchsuchen, offene Fragen zeigen
                                            (Arbeitsdokumente/Beziehungsfragen; läuft nach jedem Push in pflege.py)
  python3 beziehungsnetz.py antworten A B nein|stimmung|STUFE [--am …] [--stimmung "…"] [--richtung …] [--text "…"]
                                            Simons Antwort aus dem Chat; Datum und Auslöser kommen aus der Frage
  python3 beziehungsnetz.py vormerken A B --am JJJJ-MM-TT --grund "…" [--stufe STUFE] [--kapitel "Titel, Kapitel 3"] [--stimmung …] [--text …]
                                            was beim Lesen auffällt und keines der Zeichen trifft, kommt als Frage dazu
"""
import argparse, datetime, html, itertools, json, math, re, sys
from pathlib import Path

WELT = Path(__file__).resolve().parents[2]
STUFEN = ["tragend", "vorhanden", "lose", "fremd"]
PFEIL = {"beide": "↔", "hin": "→", "her": "←"}
UMKEHR = {"↔": "↔", "→": "←", "←": "→"}
MITTE = (200, 235)
FREMD = " kennen sich noch nicht."


class Fehler(Exception): pass


def datei(ordner, stamm):
    """Die Notiz mit oder ohne Namenszusatz „ II“ (ii_namen.py nimmt ihn während der Läufe weg)."""
    for name in (f"{stamm} II.md", f"{stamm}.md"):
        if (WELT / ordner / name).exists(): return WELT / ordner / name
    sys.exit(f"Beziehungsnetz: {ordner}/{stamm} fehlt")


def netzdatei(): return datei("Erzählgrundlagen", "Privates_Netz_Firbrook")
def chronikdatei(): return datei("Erzählgrundlagen", "Chronik_Firbrook")
def verlaufdatei(): return datei("Arbeitsdokumente", "Beziehungsverlauf")


def klar(t):
    """Text ohne Links und Auszeichnung."""
    t = re.sub(r"\[\[(?:[^\]|]*?\\?\|)?([^\]|]*)\]\]", r"\1", t)
    return re.sub(r"\*\*|\*", "", t).strip()


def zellen(z): return [klar(c) for c in re.split(r"(?<!\\)\|", z.strip().strip("|"))]


def tabelle(text):
    """Die Zeilen aller Tabellen, ohne Kopf und Trennlinie."""
    z = text.split("\n"); out = []
    for i, l in enumerate(z):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|$", l): continue
        if i + 1 < len(z) and re.match(r"^\|[\s:|-]+\|$", z[i + 1]): continue
        out.append(zellen(l))
    return out


def teile(text, tiefe):
    """{Überschrift: Inhalt} für alle Überschriften genau dieser Tiefe."""
    raute = "#" * tiefe; out = {}
    for blk in re.split(rf"\n(?={raute} )", "\n" + text)[1:]:
        kopf, _, rest = blk.partition("\n")
        out[kopf[tiefe + 1:].strip()] = re.split(rf"\n(?=#{{1,{tiefe}}} )", rest)[0]
    return out


def abschnitt(alle, wort): return next((v for k, v in alle.items() if wort in k), "")


class Netz:
    klar = staticmethod(klar)

    def __init__(self):
        t = netzdatei().read_text(encoding="utf-8"); kap = teile(t, 2); self.warnung = []
        self.personen = []
        for c in tabelle(abschnitt(kap, "Kerngruppe")):
            m = re.match(r"(\S+) (.+?)(?: \((\d+)\))?$", c[0])
            if m: self.personen.append({"vor": m[1], "nach": m[2], "alter": m[3] or "", "rolle": c[1] if len(c) > 1 else ""})
        self.vor = [p["vor"] for p in self.personen]
        if len(set(self.vor)) != len(self.vor): sys.exit("Beziehungsnetz: zwei Hauptfiguren mit gleichem Vornamen")
        self.paare = {}
        kap4 = teile(abschnitt(kap, "Die Paare"), 3)
        for stufe, wort in zip(STUFEN, ("Tragend", "Vorhanden", "Lose", "fremd")):
            blk = abschnitt(kap4, wort)
            for l in blk.split("\n"):
                m = re.match(r"^\| (\S+) (↔|→|←) (\S+) \| *(?:\w+ *\| *)?(.*?) *\|$", l) or \
                    re.match(r"^- \*\*(\S+) (↔|→|←) (\S+)\*\*\s*[—–-]\s*(.*)$", l)
                if m: self._paar(m[1], m[3], stufe, m[2], klar(m[4])); continue
                m = re.match(r"^- (\S+) und (\S+) kennen sich", l)
                if m and stufe == "fremd": self._paar(m[1], m[2], stufe, "↔", "kennen sich noch nicht")
            for kopf, rest in teile(blk, 4).items():
                m = re.match(r"(\S+) [↔→←] (\S+)", kopf)
                p = self.paare.get(frozenset(m.groups())) if m else None
                if p: p["mehr"] = [[a, klar(b)] for a, b in re.findall(r"^\*\*(.+?)\.?\*\*\s*(.+)$", rest, re.M)]
        for a, b in itertools.combinations(self.vor, 2):
            if frozenset((a, b)) not in self.paare:
                self.warnung.append(f"{a} und {b}: Paar fehlt im Privaten Netz, Abschnitt 4")
                self._paar(a, b, "fremd", "↔", "noch nicht eingetragen")
        self.gruppen = []
        for c in tabelle(abschnitt(kap, "zusammenhält")):
            if len(c) > 2: self._gruppe("Orte", c[0], c[1], c[2])
        for kopf, rest in teile(abschnitt(kap, "Konstellationen"), 3).items():
            zeilen = tabelle(rest)
            if zeilen:
                self._gruppe("Vorhaben", klar(kopf), ", ".join(z[0] for z in zeilen), " · ".join(f"{z[0]}: {z[1]}" for z in zeilen))
            elif ":" in kopf:
                name, _, wer = kopf.rpartition(":")
                self._gruppe("Konstellationen", f"{klar(name)}: {klar(wer)}", wer, klar(rest.strip().split("\n")[0]))
        self._verlauf()

    def _paar(self, a, b, stufe, pfeil, text):
        k = frozenset((a, b))
        if a not in self.vor or b not in self.vor: self.warnung.append(f"{a} und {b}: keine Hauptfigur aus Abschnitt 1"); return
        if k in self.paare: self.warnung.append(f"{a} und {b}: steht doppelt in Abschnitt 4"); return
        self.paare[k] = {"a": a, "b": b, "stufe": stufe, "pfeil": pfeil, "text": text, "mehr": [], "verlauf": []}

    def _gruppe(self, art, name, wer, text):
        mit = [i for i, v in enumerate(self.vor) if re.search(rf"(?<!\w){re.escape(v)}(?!\w)", wer)]
        if mit: self.gruppen.append({"art": art, "name": name, "mit": mit, "text": text})

    def _verlauf(self):
        for c in tabelle(verlaufdatei().read_text(encoding="utf-8")):
            m = re.match(r"(\S+) ↔ (\S+)$", c[1]) if len(c) >= 6 else None
            p = self.paare.get(frozenset(m.groups())) if m else None
            try: tag = datetime.date.fromisoformat(c[0]).isoformat()
            except ValueError: tag = ""
            vor, nach = (self._stand(c[2]), self._stand(c[3])) if len(c) >= 6 else (None, None)
            if not (p and tag and vor and nach):
                self.warnung.append("Verlauf, Zeile nicht lesbar: " + " | ".join(c)); continue
            if m[1] != p["a"]: vor[1], nach[1] = UMKEHR[vor[1]], UMKEHR[nach[1]]
            p["verlauf"].append({"am": tag, "vor": vor, "nach": nach, "stimmung": c[4].strip("–- "), "warum": c[5]})
        for p in self.paare.values():
            v = p["verlauf"]; v.sort(key=lambda e: e["am"])
            wer = f'{p["a"]} und {p["b"]}'
            for x, y in zip(v, v[1:]):
                if x["nach"] != y["vor"]: self.warnung.append(f'{wer}: Verlauf vom {tagtext(y["am"])} schließt nicht an den vorigen Stand an')
            if v and v[-1]["nach"] != [p["stufe"], p["pfeil"]]:
                self.warnung.append(f'{wer}: Verlauf endet bei „{" ".join(v[-1]["nach"])}“, im Privaten Netz steht „{p["stufe"]} {p["pfeil"]}“')

    @staticmethod
    def _stand(t):
        m = re.match(r"(\w+)(?: (↔|→|←))?$", t.strip())
        return [m[1], m[2] or "↔"] if m and m[1] in STUFEN else None


def tagtext(iso): return "{2}.{1}.{0}".format(*iso.split("-"))


# ---------------------------------------------------------------- Zeichnen
def anordnung(n):
    """Wer die meisten Verbindungen hat, steht in der Mitte; außen liegen verbundene Figuren nebeneinander.
    Gerechnet über alle Stände, damit beim Verschieben der Zeit nichts springt."""
    gewicht = {k: max([3 - STUFEN.index(p["stufe"])] + [3 - STUFEN.index(s[0]) for e in p["verlauf"] for s in (e["vor"], e["nach"])])
               for k, p in n.paare.items()}
    grad = {v: sum(1 for k, g in gewicht.items() if v in k and g) for v in n.vor}
    mitte = max(n.vor, key=lambda v: (grad[v], -n.vor.index(v)))
    rest = [v for v in n.vor if v != mitte]
    if len(rest) > 3 and len(rest) <= 8:
        kosten = lambda r: sum(g * (min(abs(i - j), len(r) - abs(i - j)) - 1) for i, a in enumerate(r) for j, b in enumerate(r)
                               if i < j for g in [gewicht[frozenset((a, b))]])
        rest = min(([rest[0], *r] for r in itertools.permutations(rest[1:])), key=kosten)
    pos = {mitte: MITTE}
    for i, v in enumerate(rest):
        w = -math.pi / 2 + 2 * math.pi * i / max(len(rest), 1)
        pos[v] = (round(200 + 145 * math.cos(w), 1), round(MITTE[1] + 205 * math.sin(w), 1))
    return pos


STIL = """.n rect{fill:var(--karte,#ffffff);stroke:var(--rand,#1f2a37);stroke-width:1.5}.n text{fill:var(--ink,#1f2a37);text-anchor:middle;font:600 15px system-ui,sans-serif}
.n .z{font-weight:400;font-size:11px}.k{fill:none;stroke-linecap:round}.k.tragend{stroke:var(--s0,#184f95);stroke-width:7}.k.vorhanden{stroke:var(--s1,#2a78d6);stroke-width:3.5}
.k.lose{stroke:var(--s2,#5598e7);stroke-width:2;stroke-dasharray:7 6}.k.fremd{stroke:var(--s3,#9aa3ad);stroke-width:1.2;stroke-dasharray:1 6}
.p{fill:var(--ink,#1f2a37)}.m{fill:var(--ink,#1f2a37);text-anchor:middle;font:600 12px system-ui,sans-serif;paint-order:stroke;stroke:var(--grund,#ffffff);stroke-width:5px;stroke-linejoin:round}"""


def kanten(n, pos):
    """Verlauf jeder Linie; quer über den Kreis wird sie um die Mitte herumgebogen. Dazu Punkt und Winkel für Pfeil und Stimmung."""
    out = []
    for p in n.paare.values():
        (x, y), (u, v) = pos[p["a"]], pos[p["b"]]; mx, my = (x + u) / 2, (y + v) / 2
        cx, cy = mx, my
        if MITTE not in ((x, y), (u, v)):
            d = math.hypot(mx - 200, my - MITTE[1])
            if d < 90:
                s = (150 - d) / (d or 1); cx, cy = mx + (mx - 200) * s, my + (my - MITTE[1]) * s
        bx, by = (x + 2 * cx + u) / 4, (y + 2 * cy + v) / 4
        out.append({"d": f"M{x} {y}Q{cx:.1f} {cy:.1f} {u} {v}", "x": round(bx, 1), "y": round(by, 1), "w": round(math.degrees(math.atan2(v - y, u - x)), 1)})
    return out


def svg(n):
    pos = anordnung(n); e = html.escape; s = ""
    ks = list(zip(n.paare.values(), kanten(n, pos)))
    for i, (p, k) in sorted(enumerate(ks), key=lambda q: -STUFEN.index(q[1][0]["stufe"])):
        s += f'<path class="k {p["stufe"]}" data-k="{i}" d="{k["d"]}"/>'
    for i, (p, k) in enumerate(ks):
        dreh = k["w"] + (180 if p["pfeil"] == "←" else 0)
        zu = ' display="none"' if p["pfeil"] == "↔" or p["stufe"] == "fremd" else ""
        s += f'<path class="p" data-p="{i}" d="M-8 -8L10 0L-8 8Z" transform="translate({k["x"]} {k["y"]}) rotate({dreh})"{zu}/>'
    for i, q in enumerate(n.personen):
        x, y = pos[q["vor"]]; b = max(92, 9 * max(len(q["vor"]), len(q["nach"]) * .8) + 20)
        s += (f'<g class="n" data-n="{i}"><rect x="{x - b / 2:.1f}" y="{y - 23}" width="{b:.1f}" height="46" rx="10"/>'
              f'<text x="{x}" y="{y - 2}">{e(q["vor"])}</text><text class="z" x="{x}" y="{y + 14}">{e(q["nach"])}</text></g>')
    for i, (p, k) in enumerate(ks):   # Stimmungen zuletzt, damit keine Karte sie verdeckt
        stimmung = p["verlauf"][-1]["stimmung"] if p["verlauf"] else ""
        s += f'<text class="m" data-m="{i}" x="{k["x"]}" y="{k["y"] - 12}">{e(stimmung)}</text>'
    hoch = round(max(y for _, y in pos.values()) + 35)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 ' + str(hoch) + '" role="img" aria-label="Beziehungsnetz der Hauptfiguren">'
            f'<style>{STIL}</style><rect width="400" height="{hoch}" fill="var(--grund,#ffffff)"/>{s}</svg>')


SEITE = """<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Beziehungsnetz Firbrook II</title><!--META-->
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
:root{color-scheme:light;--grund:#fff;--karte:#fff;--rand:#1f2a37;--ink:#1f2a37;--leise:#56616d;--linie:#d5dbe2;--s0:#184f95;--s1:#2a78d6;--s2:#5598e7;--s3:#9aa3ad;--warn:#fff1c2}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--grund:#15191e;--karte:#222a33;--rand:#aeb9c5;--ink:#eef2f6;--leise:#aeb9c5;--linie:#37414d;--s0:#b7d3f6;--s1:#6da7ec;--s2:#3987e5;--s3:#6b7683;--warn:#4a3c0c}}
:root[data-theme=dark]{color-scheme:dark;--grund:#15191e;--karte:#222a33;--rand:#aeb9c5;--ink:#eef2f6;--leise:#aeb9c5;--linie:#37414d;--s0:#b7d3f6;--s1:#6da7ec;--s2:#3987e5;--s3:#6b7683;--warn:#4a3c0c}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--grund);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:20px 16px 48px;display:grid;gap:8px 36px}h1{font-size:30px;line-height:1.1;margin:0}h2{font-size:20px;margin:8px 0}
.leise{color:var(--leise);font-size:14px;margin:4px 0}#warn{background:var(--warn);padding:10px 14px;border-radius:8px}#warn:empty{display:none}
#bild svg{width:100%;display:block;max-width:620px;margin:auto}#bild .n,#bild .k{cursor:pointer}.aus{opacity:.13}.n.an rect{stroke-width:3.5}
#stufen{display:flex;flex-wrap:wrap;gap:0 18px}#stufen label{display:flex;align-items:center;gap:8px;min-height:44px}#stufen svg{width:34px;height:10px}input[type=checkbox]{width:18px;height:18px}
select{width:100%;min-height:44px;font:inherit;padding:8px;border:1px solid var(--linie);border-radius:8px;background:var(--karte);color:var(--ink)}
input[type=range]{width:100%;height:44px}#liste div{border-top:1px solid var(--linie);padding:12px 0}#liste p{margin:4px 0}#liste summary{cursor:pointer;min-height:32px;color:var(--leise)}
:focus-visible{outline:3px solid var(--s1);outline-offset:2px}@media(min-width:900px){main{grid-template-columns:1fr 1fr}header,#warn{grid-column:1/-1}#links{position:sticky;top:12px;align-self:start}}
</style></head><body><main><header><h1>Beziehungsnetz der Hauptfiguren</h1><p class="leise">Tippe auf eine Person oder eine Linie. Ein zweites Tippen zeigt wieder alle.</p></header><div id="warn"></div>
<section id="links"><div id="bild"><!--SVG--></div><div id="stufen"></div>
<label class="leise" for="wahl">Hervorheben</label><select id="wahl"></select><p id="gruppe" class="leise"></p>
<div id="zeit"><label for="regler">Stand: <b id="stand"></b></label><input id="regler" type="range" min="0" step="1"></div><p id="ohne" class="leise">Noch keine Veränderung im Verlauf eingetragen. Sobald es eine gibt, erscheint hier ein Zeitregler.</p></section>
<section><h2 id="titel"></h2><div id="liste"></div></section></main><script>
{const D=/*DATEN*/;const $=i=>document.getElementById(i),el=(t,x,c)=>{const e=document.createElement(t);if(x)e.textContent=x;if(c)e.className=c;return e};
const tage=[...new Set(D.paare.flatMap(p=>p.verlauf.map(v=>v.am)))].sort(),tag=t=>t.split('-').reverse().join('.');let wahl=null,zeit=tage.length;
const stand=p=>{const bis=p.verlauf.filter(v=>tage.indexOf(v.am)<zeit),l=bis.at(-1);const s=l?l.nach:p.verlauf.length?p.verlauf[0].vor:[p.stufe,p.pfeil];return{stufe:s[0],pfeil:s[1],stimmung:l?l.stimmung:'',bis}};
D.stufen.forEach(s=>{const l=el('label'),i=el('input');i.type='checkbox';i.checked=s!=='fremd';i.dataset.s=s;i.id='stufe-'+s;l.append(i);l.insertAdjacentHTML('beforeend','<svg viewBox="0 0 34 10"><path class="k '+s+'" d="M4 5H30"/></svg>');l.append(s);$('stufen').append(l);i.onchange=zeige});
const opt=(g,v,t)=>{const o=el('option',t);o.value=v;g.append(o)};opt($('wahl'),'','Alle');const gr={};const og=n=>gr[n]||=(()=>{const g=el('optgroup');g.label=n;$('wahl').append(g);return g})();
D.personen.forEach((p,i)=>opt(og('Personen'),'n'+i,p.vor+' '+p.nach));D.gruppen.forEach((g,i)=>opt(og(g.art),'g'+i,g.name));
D.warnung.forEach(w=>$('warn').append(el('p',w)));
function zeige(){const an=Object.fromEntries([...document.querySelectorAll('[data-s]')].map(i=>[i.dataset.s,i.checked])),art=wahl?wahl[0]:'',nr=wahl?+wahl.slice(1):0,g=art==='g'?D.gruppen[nr]:null;
const I=v=>D.personen.findIndex(p=>p.vor===v),liste=$('liste'),dabei=new Set();liste.replaceChildren();let zahl=0;
const reihe=D.paare.map((p,i)=>({p,i,s:stand(p)})).sort((x,y)=>D.stufen.indexOf(x.s.stufe)-D.stufen.indexOf(y.s.stufe));
for(const {p,i,s} of reihe){const a=I(p.a),b=I(p.b),da=an[s.stufe]||(art==='k'&&nr===i),treffer=!wahl||(art==='n'&&(a===nr||b===nr))||(art==='k'&&i===nr)||(g&&g.mit.includes(a)&&g.mit.includes(b));
const k=document.querySelector('[data-k="'+i+'"]'),q=document.querySelector('[data-p="'+i+'"]'),m=document.querySelector('[data-m="'+i+'"]');
k.setAttribute('class','k '+s.stufe+(treffer?'':' aus'));k.style.display=da?'':'none';const pf=da&&s.pfeil!=='↔'&&s.stufe!=='fremd';q.setAttribute('display',pf?'inline':'none');q.setAttribute('class','p'+(treffer?'':' aus'));q.setAttribute('transform',q.getAttribute('transform').replace(/rotate.*/,'rotate('+(D.winkel[i]+(s.pfeil==='←'?180:0))+')'));
m.textContent=da&&treffer?s.stimmung:'';if(!da||!treffer)continue;dabei.add(a);dabei.add(b);zahl++;
const d=el('div');d.append(el('b',p.a+' '+(s.stufe==='fremd'?'und':s.pfeil)+' '+p.b),el('span',' · '+s.stufe+(s.stimmung?' · '+s.stimmung:''),'leise'));if(zeit===tage.length)d.append(el('p',p.text));
s.bis.forEach(v=>d.append(el('p',tag(v.am)+': '+(v.vor[0]===v.nach[0]?v.nach[0]:'von '+v.vor[0]+' zu '+v.nach[0])+(v.warum?'. '+v.warum:''),'leise')));
if(p.mehr.length&&zeit===tage.length){const x=el('details');x.open=art==='k';x.append(el('summary','Mehr'));p.mehr.forEach(([t,u])=>{const z=el('p');z.append(el('b',t+'. '),u);x.append(z)});d.append(x)}liste.append(d)}
document.querySelectorAll('[data-n]').forEach(e=>{const i=+e.dataset.n,hier=!wahl||dabei.has(i)||(art==='n'&&i===nr)||(g&&g.mit.includes(i));e.setAttribute('class','n'+(hier?'':' aus')+(art==='n'&&i===nr?' an':''))});
$('wahl').value=art==='k'?'':wahl||'';$('gruppe').textContent=g?g.text:art==='n'?D.personen[nr].rolle:'';$('titel').textContent=zahl===1?'1 Paar':zahl+' Paare';
$('stand').textContent=zeit===0&&tage.length?'Ausgangslage':zeit===tage.length?'heute':tag(tage[zeit-1])}
const tippe=w=>{wahl=wahl===w?null:w;zeige()};document.querySelectorAll('[data-n],[data-k]').forEach(e=>{const w=e.dataset.n!==undefined?'n'+e.dataset.n:'k'+e.dataset.k;e.addEventListener('click',()=>tippe(w))});
$('wahl').onchange=e=>{wahl=e.target.value||null;zeige()};$('regler').max=tage.length;$('regler').value=zeit;$('regler').oninput=e=>{zeit=+e.target.value;zeige()};$('zeit').hidden=!tage.length;$('ohne').hidden=!!tage.length;zeige()}
</script></body></html>
"""


def zeichnen(ziel=None):
    n = Netz(); aus = Path(ziel) if ziel else WELT / "Grafiken" / "Beziehungsnetz"; aus.mkdir(parents=True, exist_ok=True)
    bild = svg(n); pos = anordnung(n)
    daten = {"personen": n.personen, "paare": list(n.paare.values()), "gruppen": n.gruppen, "stufen": STUFEN, "warnung": n.warnung,
             "winkel": [k["w"] for k in kanten(n, pos)]}
    seite = SEITE.replace("<!--SVG-->", bild).replace("/*DATEN*/", json.dumps(daten, ensure_ascii=False).replace("</", "<\\/"))
    (aus / "Beziehungsnetz.svg").write_text(bild, encoding="utf-8")
    (aus / "Beziehungsnetz.html").write_text(seite, encoding="utf-8")
    zusatz = " II" if netzdatei().stem.endswith(" II") else ""
    lf = ["---", "dokumentart: abgeleitet", "---", "# Lesefassung · Beziehungsnetz", "",
          "Automatisch erzeugt von `Werkzeuge/Grafiken/beziehungsnetz.py` aus dem Privaten Netz und dem Beziehungsverlauf. Kein Kanon; maßgeblich ist das Private Netz.", ""]
    if n.warnung: lf += ["**Bitte ansehen:**", ""] + [f"- {w}" for w in n.warnung] + [""]
    for s in STUFEN:
        lf += [f"## {s.capitalize()}", ""] + [f'- {p["a"]} {p["pfeil"] if s != "fremd" else "und"} {p["b"]}: {p["text"]}' +
               (f' (zuletzt {tagtext(p["verlauf"][-1]["am"])}: {p["verlauf"][-1]["stimmung"] or p["verlauf"][-1]["warum"]})' if p["verlauf"] else "")
               for p in n.paare.values() if p["stufe"] == s] + [""]
    (aus.parent / f"Lesefassung_Beziehungsnetz{zusatz}.md").write_text("\n".join(lf), encoding="utf-8")
    melden(n); return n


def melden(n):
    z = {s: sum(p["stufe"] == s for p in n.paare.values()) for s in STUFEN}
    print(f"Beziehungsnetz: {len(n.personen)} Personen, {len(n.paare)} Paare (" + ", ".join(f"{v} {k}" for k, v in z.items()) +
          f'), {sum(len(p["verlauf"]) for p in n.paare.values())} Veränderungen' + (f", {len(n.warnung)} Hinweise:" if n.warnung else ", stimmig."))
    for w in n.warnung: print("  - " + w)


# ---------------------------------------------------------------- Ändern
def aendern(o, zeichne=True):
    n = Netz(); p = n.paare.get(frozenset((o.a, o.b)))
    if not p or p["text"] == "noch nicht eingetragen": raise Fehler(f"{o.a} und {o.b}: kein Paar im Privaten Netz (Vornamen verwenden)")
    if n.warnung: raise Fehler("Erst klären:\n- " + "\n- ".join(n.warnung))
    try: datetime.date.fromisoformat(o.am)
    except ValueError: raise Fehler("Das Datum braucht die Form 2027-02-14")
    if p["verlauf"] and o.am < p["verlauf"][-1]["am"]: raise Fehler(f'Vor der letzten Veränderung vom {tagtext(p["verlauf"][-1]["am"])}: Verlauf von Hand ergänzen')
    if p["stufe"] == "tragend" and o.stufe != "tragend": raise Fehler("Aus tragend heraus nur von Hand: Der ausgeschriebene Text ginge verloren.")
    if o.stufe == "fremd" and p["stufe"] != "fremd": raise Fehler("Wer sich kennt, wird nicht wieder fremd.")
    if any("|" in (t or "") or "\n" in (t or "") for t in (o.ausloeser, o.stimmung, o.text)): raise Fehler("Kein | und kein Zeilenumbruch in den Texten.")
    pfeil = p["pfeil"] if not o.richtung else PFEIL[o.richtung] if o.a == p["a"] else UMKEHR[PFEIL[o.richtung]]
    if p["stufe"] == "fremd" and o.stufe != "fremd" and not o.text: raise Fehler("--text fehlt: Was verbindet die beiden jetzt?")
    d = netzdatei(); z = d.read_text(encoding="utf-8").split("\n"); a, b = p["a"], p["b"]; paar = f"{a} {p['pfeil']} {b}"; neu = f"{b} → {a}" if pfeil == "←" else f"{a} {pfeil} {b}"
    start = next(i for i, l in enumerate(z) if l.startswith("## ") and "Die Paare" in l)
    ende = next((i for i in range(start + 1, len(z)) if z[i].startswith("## ")), len(z))
    kap = z[start:ende]
    if p["stufe"] == "tragend":
        for i, l in enumerate(kap):
            if l.startswith(f"| {paar} |"): kap[i] = f"| {neu} | tragend | {o.text} |" if o.text else l.replace(paar, neu, 1)
            elif l == f"#### {paar}": kap[i] = f"#### {neu}"
    else:
        i = next(i for i, l in enumerate(kap) if l.startswith(f"- **{paar}**") or l == f"- {a} und {b}{FREMD}")
        text = o.text or kap[i].split(" — ", 1)[-1]
        if o.stufe == p["stufe"]:
            if o.stufe != "fremd": kap[i] = f"- **{neu}** — {text}"
        else:
            del kap[i]
            kopf = next(j for j, l in enumerate(kap) if l.startswith("### ") and o.stufe.capitalize() in l)
            bis = next((j for j in range(kopf + 1, len(kap)) if kap[j].startswith("### ")), len(kap))
            if o.stufe == "tragend":
                letzte = max(j for j in range(kopf, bis) if kap[j].startswith("|"))
                block = [f"#### {neu}", ""] + sum([[f"**{t}** {'*(offen)*' if t != 'Ursprung.' else text}", ""] for t in
                         ("Ursprung.", "Was sie voneinander wollen.", "Wo es reibt.", "Was sich verändert hat.", "Wer davon weiß.")], [])
                kap[bis:bis] = block; kap.insert(letzte + 1, f"| {neu} | tragend | {text} |")
            else:
                listen = [j for j in range(kopf, bis) if kap[j].startswith("- ")]
                kap.insert(listen[-1] + 1 if listen else kopf + 2, f"- **{neu}** — {text}")
    z[start:ende] = kap
    v = verlaufdatei(); vt = v.read_text(encoding="utf-8").rstrip("\n").split("\n")
    zeile = f"| {o.am} | {a} ↔ {b} | {p['stufe']} {p['pfeil']} | {o.stufe} {pfeil} | {o.stimmung or '–'} | {o.ausloeser} |"
    vt.insert(max(i for i, l in enumerate(vt) if l.startswith("|")) + 1, zeile)
    d.write_text("\n".join(z), encoding="utf-8"); v.write_text("\n".join(vt) + "\n", encoding="utf-8")
    print(f"{a} und {b}: {p['stufe']} {p['pfeil']} wird {o.stufe} {pfeil}")
    if zeichne: zeichnen(o.ziel)


def main():
    q = argparse.ArgumentParser(description="Beziehungsnetz der Hauptfiguren"); q.add_argument("--ziel"); u = q.add_subparsers(dest="was")
    u.add_parser("pruefen"); u.add_parser("fragen"); c = u.add_parser("aendern"); w = u.add_parser("antworten"); v = u.add_parser("vormerken")
    for x in (c, w, v): x.add_argument("a"); x.add_argument("b")
    c.add_argument("stufe", choices=STUFEN); w.add_argument("wahl", choices=["nein", "stimmung", *STUFEN[:3]])
    c.add_argument("--am", required=True); w.add_argument("--am"); v.add_argument("--am", required=True)
    c.add_argument("--ausloeser", required=True); v.add_argument("--grund", required=True); v.add_argument("--stufe", choices=STUFEN[:3]); v.add_argument("--kapitel")
    for x in (c, w, v): x.add_argument("--stimmung"); x.add_argument("--richtung", choices=PFEIL); x.add_argument("--text")
    o = q.parse_args()
    try:
        if o.was == "aendern": aendern(o)
        elif o.was == "pruefen": n = Netz(); melden(n); sys.exit(bool(n.warnung))
        elif o.was in ("fragen", "antworten", "vormerken"): mitlesen(o)
        else: zeichnen(o.ziel)
    except Fehler as e: sys.exit(str(e))


def mitlesen(o):
    sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
    import beziehungsfragen as F
    B = sys.modules[__name__]; notiz = datei("Arbeitsdokumente", "Beziehungsfragen"); getan = []
    if o.was == "antworten": getan.append(F.antworten(B, notiz, o))
    if o.was == "vormerken": F.vormerken(B, o)
    mehr, offen, hinweis = F.fragen(B, notiz); getan += mehr
    for t in getan: print("eingetragen: " + t)
    for k, f in offen.items():
        print(f'offen: {f["a"]} und {f["b"]} ({f["stufe"]})' + (f" – {hinweis[k]}" if k in hinweis else ""))
        for b in f["belege"]: print("    " + b)
    if getan: zeichnen(o.ziel)
    elif not offen: print("Beziehungsfragen: keine offen")


if __name__ == "__main__": main()
