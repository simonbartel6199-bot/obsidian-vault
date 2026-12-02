"""Liest alle Personenzeilen (Name und Alter) aus den Bänden und schreibt personen.json.
Aufruf im Ordner Werkzeuge: python3 personen.py [Ordner der Bände]"""
import re, json, sys, os, collections
HIER=os.path.dirname(os.path.abspath(__file__))
D=sys.argv[1] if len(sys.argv)>1 else os.path.join(HIER,'..','claude')
pros2=re.compile(r"^\s*- \*\*([A-ZÄÖÜÁÉÍÓÚ][\w'’.-]+(?: [\w'’.-]+){1,4}) \((\d{1,3})\)\*\*,\s*(.*?)\s+—\s+(.*)$")
pros=re.compile(r"^\s*(?:> |- )?\*\*([A-ZÄÖÜÁÉÍÓÚ][\w'’.-]+(?: [\w'’.-]+){1,4}) \((\d{1,3})\)(.*?)\*\*\s*[—.]?\s*(.*)$")
out=[]
for fn in sorted(os.listdir(D)):
    if not fn.endswith('.md'): continue
    band=fn[:-3]; heads={}; cur=[None]*7; header=None
    for i,l in enumerate(open(os.path.join(D,fn),encoding='utf-8')):
        l=l.rstrip('\n')
        m=re.match(r'^(#{1,6}) (.*)',l)
        if m:
            lv=len(m.group(1)); cur[lv]=m.group(2).strip(); cur[lv+1:]=[None]*(6-lv); continue
        sect=[h for h in cur if h]
        if l.startswith('|'):
            cells=[c.strip() for c in l.strip('|').split('|')]
            if cells[:2]==['Name','Alter']: header=cells; continue
            if set(l)<=set('|-: '): continue
            if header and len(cells)>=3:
                mm=re.match(r'^\*\*(.+?)\*\*$',cells[0])
                if mm and re.match(r'^\d{1,3}$',cells[1]):
                    out.append(dict(name=mm.group(1),alter=int(cells[1]),rolle=cells[2],text=' · '.join(cells[3:]),band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='tabelle'))
            continue
        else: header=None
        m=pros.match(l) or pros2.match(l)
        if m:
            name,alter,rest,text=m.groups()
            rest=rest.lstrip(', ').strip()
            out.append(dict(name=name,alter=int(alter),rolle=rest,text=text.strip(),band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='prosa'))
json.dump(out,open(os.path.join(HIER,'personen.json'),'w'),ensure_ascii=False,indent=1)
c=collections.Counter(p['band'] for p in out); print(len(out)); print(c)
by=collections.defaultdict(list)
for p in out: by[p['name']].append(p)
print('Namen:',len(by))
for n,v in by.items():
    if len(v)>1: print('MEHRFACH',n,[(x['band'],x['alter']) for x in v])
