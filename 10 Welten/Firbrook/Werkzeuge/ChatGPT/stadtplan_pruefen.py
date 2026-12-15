#!/usr/bin/env python3
"""Unabhängige geometrische Prüfung Firbrook. Python >= 3.10, Shapely >= 2.
Nur lesender Zugriff auf Kanon, SVG und Register. Ausgabe JSON nach stdout.
Keine Ausführung des Kartengenerators, keine Änderung an Claude-Werkzeugen.
"""
import argparse
import collections
import hashlib
import heapq
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[2]
NUM = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
TOK = re.compile(r"[MLZmlz]|" + NUM)
STOP = re.compile(r"^\| \*\*(.*?)\*\* \| (.*?) \| .*?x ([\d.]+) · y ([\d.]+) \|")
ADDRESS = re.compile(r"^\d+[a-z]?$", re.I)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def tag(e):
    return e.tag.rsplit("}", 1)[-1] if isinstance(e.tag, str) else ""

def path_lines(d):
    # Der Generator schreibt absolute M/L/Z-Pfade. Andere SVG-Befehle
    # nicht approximieren oder stillschweigend falsch interpretieren.
    if re.sub(TOK, "", d).strip(" ,\t\r\n"):
        raise ValueError("Nicht unterstützte SVG-Pfadsyntax")
    tokens = TOK.findall(d)
    if any(t in ("m", "l", "z") for t in tokens):
        raise ValueError("Relative Pfade nicht unterstützt")
    out, pts, i, cmd = [], [], 0, None
    while i < len(tokens):
        t = tokens[i]
        if t in ("M", "L", "Z"):
            cmd = t
            i += 1
            if cmd == "Z":
                if pts and pts[-1] != pts[0]:
                    pts.append(pts[0])
                if len(pts) >= 2:
                    out.append(LineString(pts))
                pts = []
                cmd = None
                continue
            if cmd == "M":
                if len(pts) >= 2:
                    out.append(LineString(pts))
                pts = []
        if i + 1 >= len(tokens) or cmd is None:
            raise ValueError("Unvollständiger Pfad")
        pts.append((float(tokens[i]), float(tokens[i+1])))
        i += 2
        cmd = "L"
    if len(pts) >= 2:
        out.append(LineString(pts))
    return [p for p in out if p.length > 0]

def extract(svg):
    tree = ET.parse(svg, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    root = tree.getroot()
    view = [float(x) for x in re.findall(NUM, root.attrib.get("viewBox", ""))]
    if len(view) != 4 or view[:2] != [0, 0] or view[2] < 24000 or view[3] != 24000:
        raise ValueError("Unerwartetes Kartenkoordinatensystem; Maßstab prüfen")
    roads, lines, stops, labels, numbers, explicit, skipped = [], [], [], [], [], [], []
    def walk(parent, transformed=False):
        transformed = transformed or bool(parent.get("transform"))
        children = list(parent)
        for i, el in enumerate(children):
            typ = tag(el)
            note = ((children[i+1].text or "").strip()
                    if i+1 < len(children) and children[i+1].tag is ET.Comment else "")
            if typ == "g":
                walk(el, transformed)
                continue
            if transformed or el.get("transform"):
                # Keine lokalen Koordinaten als Weltkoordinaten verwenden.
                if note.startswith(("Straßenbahn Linie", "Bus:", "Haltestelle", "Hausnummer")):
                    skipped.append("Transformiert: " + note)
                continue
            if typ == "path" and el.get("fill") == "none":
                prev = children[i-1] if i else None
                paired = (prev is not None and tag(prev) == "path" and
                          prev.get("d") == el.get("d") and prev.get("fill") == "none")
                mode = None
                if note.startswith("Straßenbahn Linie"):
                    mode = "tram"
                elif note.startswith("Bus:"):
                    mode = "bus"
                elif note.startswith(("Bahnstrecke,", "Bahnschleife ")):
                    mode = "rail"
                elif note.startswith("Seilbahn ("):
                    mode = "cable"
                elif (paired and note and not note.startswith(("Bahn", "Straßenbahn", "Bus", "Betriebsgleis", "Stadtteilgrenze"))
                      and re.search(r"\b(?:Straße|Gasse|Weg|Zufahrt|Ringstraße|Passstraße|Hauptstraße|Dorfstraße|Betriebsstraße|Wohnstraße|Sammelstraße|Erschließungsstraße|Uferstraße|Bergwerksweg|Kurstraße|Aubry-Ring|Stichstraße|Wohnweg|Sammelweg)\b", note, re.I)):
                    mode = "road"
                elif note.startswith(("Gasse ", "Feldweg ")):
                    mode = "road"
                elif paired and note:
                    skipped.append("Nicht klassifizierter Doppelpfad: " + note)
                if mode:
                    try:
                        for geom in path_lines(el.get("d", "")):
                            if mode == "road":
                                roads.append((note, geom))
                            else:
                                lines.append((mode, note, geom))
                    except ValueError as exc:
                        skipped.append(note + ": " + str(exc))
            elif typ == "circle" and note == "Haltestelle":
                stops.append((float(el.get("cx")), float(el.get("cy"))))
            elif typ == "text":
                value = "".join(el.itertext()).strip()
                try:
                    xy = (float(el.get("x")), float(el.get("y")))
                except (TypeError, ValueError):
                    continue
                if not all(0 <= v <= 24000 for v in xy):
                    continue
                if note.startswith("Haltestelle "):
                    labels.append((note[len("Haltestelle "):], xy))
                if ADDRESS.fullmatch(value) and el.get("font-size") in ("3.2", "6"):
                    numbers.append((xy, value))
                if note.startswith("Hausnummer "):
                    explicit.append((note[len("Hausnummer "):], xy, value))
    walk(root)
    return roads, lines, stops, labels, numbers, explicit, skipped

def nearest(tree, geoms, p):
    if not geoms:
        return None, None
    k = int(tree.nearest(p))
    return k, float(geoms[k].distance(p))

def read_stops(path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## 2 "):
            break
        m = STOP.match(line)
        if m:
            name, modes, x, y = m.groups()
            out.append((name, re.findall(r"\b[123E]\b", modes),
                        (int(x.replace(".", "")), int(y.replace(".", "")))))
    return out

def audit_stops(rows, lines, stops, labels):
    tram = {}
    for mode, name, g in lines:
        if mode == "tram":
            match = re.match(r"Straßenbahn Linie ([123E])\b", name)
            if match:
                tram.setdefault(match[1], []).append(g)
    names = collections.defaultdict(list)
    for name, xy in labels:
        # Der Generator verschiebt Text um +14/-10 m.
        names[name].append((xy[0]-14, xy[1]+10))
    stopgeom = [Point(p) for p in stops]
    tree = STRtree(stopgeom)
    out = []
    for name, modes, xy in rows:
        p = Point(xy)
        _, ds = nearest(tree, stopgeom, p)
        dl = {m: round(min(g.distance(p) for g in tram[m]), 2) if m in tram else None for m in modes}
        label_offset = min((math.dist(xy, q) for q in names[name]), default=None)
        out.append(dict(name=name, koordinate=xy, linien=modes,
                        abstand_symbol_m=ds, abstand_gleis_m=dl,
                        abstand_beschriftung_m=label_offset,
                        status="Kandidat" if ds is None or ds > 30 or label_offset is None or label_offset > 2
                        or any(d is None or d > 30 for d in dl.values()) else "geometrisch plausibel"))
    return out

def road_graph(roads, approved):
    # Nur entlang vorhandener Polylinien und an exakt gemeinsamen
    # Stützpunkten verbinden. Keine Distanzradius-Abkürzungen.
    # Zusätzliche bestätigte Kreuzungen müssen explizit angegeben werden.
    geoms = [g for _, g in roads]
    tree = STRtree(geoms)
    splits = collections.defaultdict(list)
    rejected = []
    for xy in approved:
        p = Point(xy)
        ids = [int(i) for i in tree.query(p, predicate="dwithin", distance=1.5)]
        if len(ids) < 2:
            rejected.append(xy)
            continue
        for i in ids:
            splits[i].append((geoms[i].project(p), tuple(xy)))
    graph = collections.defaultdict(dict)
    def edge(a,b,w):
        if a == b:
            return
        graph[a][b] = min(graph[a].get(b, math.inf), w)
        graph[b][a] = min(graph[b].get(a, math.inf), w)
    for i, g in enumerate(geoms):
        coords = list(g.coords)
        pos = 0.0
        points = [(0.0, coords[0])]
        for a,b in zip(coords, coords[1:]):
            pos += math.dist(a,b)
            points.append((pos,b))
        points.extend(splits[i])
        points.sort(key=lambda x:x[0])
        for (d,a),(e,b) in zip(points,points[1:]):
            edge(tuple(a),tuple(b),max(e-d,math.dist(a,b)))
    return graph, rejected

def components(graph):
    unseen = set(graph)
    sizes = []
    while unseen:
        start = unseen.pop()
        queue = [start]
        count = 0
        while queue:
            p = queue.pop()
            count += 1
            for q in graph[p]:
                if q in unseen:
                    unseen.remove(q)
                    queue.append(q)
        sizes.append(count)
    return sorted(sizes, reverse=True)

def route(graph, start, end, max_snap=30):
    if not graph:
        return {"status":"kein Graph"}
    nodes = list(graph)
    a = min(nodes,key=lambda p:math.dist(start,p))
    b = min(nodes,key=lambda p:math.dist(end,p))
    da,db = math.dist(start,a),math.dist(end,b)
    result = dict(start=start,ziel=end,snap_start_m=round(da,2),snap_ziel_m=round(db,2))
    if max(da,db)>max_snap:
        return dict(result,status="Anschluss nicht verifiziert")
    d={a:0.0}
    heap=[(0.0,a)]
    while heap:
        v,p=heapq.heappop(heap)
        if v!=d[p]:
            continue
        if p==b:
            return dict(result,status="konservative geometrische Route",laenge_m=round(v,2),
                        hinweis="Snap-Strecken nicht enthalten; keine Aussage über Fahrverbote, Ebenen oder Befahrbarkeit")
        for q,w in graph[p].items():
            if v+w<d.get(q,math.inf):
                d[q]=v+w
                heapq.heappush(heap,(v+w,q))
    return dict(result,status="keine Route im konservativen Teilgraphen; kein Beweis fehlender Verbindung")

def connection_candidates(roads, limit=500):
    geoms=[g for _,g in roads]
    tree=STRtree(geoms)
    out=[]
    count=0
    for i,g in enumerate(geoms):
        for xy in (g.coords[0],g.coords[-1]):
            p=Point(xy)
            for k in tree.query(p,predicate="dwithin",distance=3):
                k=int(k)
                if k==i or tuple(xy) in set(geoms[k].coords):
                    continue
                count+=1
                if len(out)<limit:
                    out.append(dict(punkt=xy,strasse=roads[i][0],andere=roads[k][0],
                                    abstand_m=round(geoms[k].distance(p),2)))
    return dict(anzahl=count,beispiele=out,hinweis="Nur Anschlusskandidaten; keine automatische Verbindung.")

def audit_addresses(reg, numbers, explicit, bands):
    index=collections.defaultdict(list)
    unassigned=0
    for x,y,n,street in reg["hausnummern"]:
        if street:
            index[(street,str(n))].append((x,y))
        else:
            unassigned+=1
    bynum=collections.defaultdict(list)
    for xy,n in numbers:
        bynum[n].append(Point(xy))
    trees={n:STRtree(p) for n,p in bynum.items()}
    duplicates=[dict(strasse=k[0],nummer=k[1],punkte=v) for k,v in index.items() if len(set(v))>1]
    stale=[]
    for (street,n),pts in index.items():
        for xy in pts:
            _,d=nearest(trees.get(n),bynum.get(n,[]),Point(xy))
            if d is None or d>4:
                stale.append(dict(strasse=street,nummer=n,punkt=xy,abstand_m=d))
    names=sorted(reg["strassen"],key=len,reverse=True)
    pattern=re.compile(r"(?<![\w-])("+"|".join(map(re.escape,names))+r")\s+(\d{1,3}[a-z]?)(?![\w])")
    refs=collections.defaultdict(list)
    for path in bands:
        for i,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
            for m in pattern.finditer(line):
                refs[m.groups()].append(f"{path.name}:{i}")
    explicit_names={note.split(",")[0] for note,_,_ in explicit}
    results=[]
    for (street,n),sources in sorted(refs.items()):
        pts=index.get((street,n),[])
        confirmed=[]
        for xy in pts:
            _,d=nearest(trees.get(n),bynum.get(n,[]),Point(xy))
            if d is not None and d<=4:
                confirmed.append(xy)
        status=("Nummer am Registerpunkt sichtbar; Straßenzuordnung nicht unabhängig bewiesen" if confirmed
                else "expliziter SVG-Adresskommentar" if street+" "+n in explicit_names
                else "Kandidat: kein direkter SVG/Registertreffer")
        results.append(dict(strasse=street,nummer=n,status=status,quellen=sources,punkte=confirmed))
    return dict(registerstand=reg.get("stand"),registerpunkte=len(reg["hausnummern"]),
                svg_nummernpunkte=len(numbers),ohne_strasse=unassigned,doppelte_schluessel=duplicates,
                nicht_am_registerpunkt_sichtbar=stale,kanon_adresskandidaten=results,
                explizite_svg_adressen=explicit,
                grenzen="Regex nur bekannte Straßennamen und Einzelnummern; Sichtbarkeit beweist keine Gebäudeidentität. Sondergebäude und Nummernbereiche manuell prüfen.")

def selftest():
    assert path_lines("M0,0 L3,4")[0].length==5
    try:
        path_lines("M0,0 C1,2 3,4 5,6")
    except ValueError:
        pass
    else:
        raise AssertionError("Kurve darf nicht stillschweigend umgedeutet werden")
    roads=[("A",LineString([(0,0),(10,0)])),("B",LineString([(0,2),(10,2)])),
           ("C",LineString([(10,0),(20,0)]))]
    graph,_=road_graph(roads,[])
    assert route(graph,(0,0),(20,0))["laenge_m"]==20
    assert "laenge_m" not in route(graph,(0,0),(10,2))
    cross=[("A",LineString([(0,0),(10,0)])),("B",LineString([(5,-5),(5,5)]))]
    graph,_=road_graph(cross,[])
    assert "laenge_m" not in route(graph,(0,0),(5,5))
    graph,_=road_graph(cross,[(5,0)])
    assert route(graph,(0,0),(5,5))["laenge_m"]==10
    print("Selbsttests bestanden")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--svg",type=Path)
    p.add_argument("--junctions",type=Path,help="JSON-Liste explizit bestätigter [x,y]-Kreuzungen")
    p.add_argument("--route",nargs=4,type=float,action="append",default=[],metavar=("X1","Y1","X2","Y2"))
    p.add_argument("--selftest",action="store_true")
    args=p.parse_args()
    if args.selftest:
        selftest()
        return
    root=args.root
    svg=args.svg or root/"Plaene"/"Stadtplan.svg"
    regpath=root/"Werkzeuge"/"Strassenregister.json"
    stopfile=root/"Bände"/"Haltestellenregister.md"
    exception=root/"Bände"/"Ausnahmenregister.md"
    rules=root/"Werkzeuge"/"ChatGPT"/"README.md"
    paths=[svg,regpath,stopfile,exception,rules]
    bands=sorted({*root.glob("Bände/Viertelband_*.md"),*root.glob("Bände/Ortsband_*.md"),
                  root/"Bände"/"Gebaeudefuehrer.md",root/"Bände"/"Stadtbuch.md"})
    paths+=bands
    source_hashes={str(x):digest(x) for x in paths}
    approved=json.loads(args.junctions.read_text(encoding="utf-8")) if args.junctions else []
    if not isinstance(approved,list) or any(not isinstance(x,list) or len(x)!=2 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in x) for x in approved):
        raise ValueError("Kreuzungsdatei muss eine Liste numerischer [x,y]-Paare sein")
    roads,lines,stops,labels,numbers,explicit,skipped=extract(svg)
    graph,rejected=road_graph(roads,approved)
    sizes=components(graph)
    reg=json.loads(regpath.read_text(encoding="utf-8"))
    rows=read_stops(stopfile)
    result=dict(schema_version=1,quelle=source_hashes,
                ausnahmenregister_gelesen=True,
                hinweis="Ausnahmenregister und Arbeitsregeln sind Eingabequellen; ihre semantische Anwendung erfolgt bei der Befundbewertung durch ChatGPT, nicht automatisch.",
                strassen=dict(pfade=len(roads),pfadlaengen_m=[dict(name=n,m=round(g.length,2)) for n,g in roads],
                               komponenten=len(sizes),groesste_komponenten=sizes[:20],
                               knoten=len(graph),anschlusskandidaten=connection_candidates(roads),
                               nicht_bestaetigte_kreuzungen=rejected),
                verkehr=[dict(art=m,name=n,laenge_m=round(g.length,2)) for m,n,g in lines],
                haltestellen=dict(register=len(rows),symbole=len(stops),beschriftungen=len(labels),
                                  pruefung=audit_stops(rows,lines,stops,labels)),
                adressen=audit_addresses(reg,numbers,explicit,bands),
                routen=[route(graph,tuple(x[:2]),tuple(x[2:])) for x in args.route],
                nicht_klassifiziert=skipped,
                grenzen=["SVG enthält keine vollständige semantische Straßen-/Ebenentopologie.",
                         "Konservative Graphkomponenten können durch nicht bestätigte Kreuzungen getrennt sein.",
                         "Exakt gemeinsame Stützpunkte sind geometrische, nicht zwingend verkehrsrechtliche Verbindungen.",
                         "Pfadlängen aus gerundeten, teils ausgedünnten SVG-Punkten; keine Höhenkorrektur.",
                         "Straßenklassifikation über Generator-Kommentare und Doppelpfade; keine Vollständigkeitsgarantie.",
                         "Keine automatische Kanonänderung oder Fortschreibung des Prüfstands."])
    if args.junctions:
        result["quelle"][str(args.junctions)]=digest(args.junctions)
    print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))

if __name__=="__main__":
    main()
