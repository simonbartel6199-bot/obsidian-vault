"""Liest alle Personenzeilen (Name und Alter) aus den Bänden und schreibt personen.json.
Aufruf im Ordner Werkzeuge: python3 personen.py [Ordner der Bände]"""
import re, json, sys, os, collections

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]

HIER=os.path.dirname(os.path.abspath(__file__))
D=sys.argv[1] if len(sys.argv)>1 else os.path.join(HIER,'..','Bände')
pros2=re.compile(r"^\s*- \*\*([A-ZÄÖÜÁÉÍÓÚ][\w'’.-]+(?: [\w'’.-]+){1,4}) \((\d{1,3})\)\*\*,\s*(.*?)\s+—\s+(.*)$")
pros=re.compile(r"^\s*(?:> |- )?\*\*([A-ZÄÖÜÁÉÍÓÚ][\w'’.-]+(?: [\w'’.-]+){1,4}) \((\d{1,3})\)(.*?)\*\*\s*[—.]?\s*(.*)$")
out=[]
ROLLEN=r'(?:Ortsbürgermeister(?:in)?|Pfarrer(?:in)?|Pastor(?:in)?|Lehrer(?:in)?|Wehrführer(?:in)?|Stellvertreter(?:in)?|Gerätewart(?:in)?|Vorsitzende[r]?)'
ZELLE=re.compile(r"(?:^|, )("+ROLLEN+r" )?(?:Dr\. )?([A-ZÄÖÜÁÉÍÓÚ][\w'’-]+(?: (?:Ó |Ní |Mac|de |la )?[A-ZÄÖÜÁÉÍÓÚ][\w'’-]+){1,2}) \((\d{1,3})\)")
PAAR=re.compile(r"^\*\*([A-ZÄÖÜ][\w'’-]+) \((\d{1,3})\) und ([A-ZÄÖÜ][\w'’-]+) ([A-ZÄÖÜ][\w'’-]+) \((\d{1,3})\),\s*(.*?)\*\*\s*—\s*(.*)$")
ERZ=os.path.join(HIER,'..','Erzählgrundlagen')  # Erzählgrundlagen werden wie die Bände gelesen
DATEIEN=sorted([(fn,D) for fn in sorted(os.listdir(D))]+([(fn,ERZ) for fn in sorted(os.listdir(ERZ))] if len(sys.argv)<=1 and os.path.isdir(ERZ) else []))
for fn,DD in DATEIEN:
    if not fn.endswith('.md'): continue
    band=fn[:-3]; heads={}; cur=[None]*7; header=None
    if band=='Ausnahmenregister': continue   # nennt Personen nur als Beleg einer Ausnahme
    for i,l in enumerate(open(os.path.join(DD,fn),encoding='utf-8')):
        l=l.rstrip('\n')
        m=re.match(r'^(#{1,6}) (.*)',l)
        if m:
            lv=len(m.group(1)); cur[lv]=m.group(2).strip(); cur[lv+1:]=[None]*(6-lv); continue
        sect=[h for h in cur if h]
        if l.startswith('|'):
            cells=[c.strip() for c in _zellen(l.strip('|'))]
            if 'Name' in cells and 'Alter' in cells: header=cells; continue
            if band.startswith('Vollprofil_') and cells[:3]==['Person','Alter','Verhältnis']: header=['Name']+cells[1:]; continue   # Familientabelle im Vollprofil (Simon, 25.12.2026)
            if set(l)<=set('|-: '): continue
            if header and len(cells)==len(header):
                ni=header.index('Name'); ai=header.index('Alter')
                mm=re.match(r'^\*{0,2}([A-ZÄÖÜÁÉÍÓÚ][^*|()]+?)\*{0,2}(?:\s*\([^)]*\))?$',re.sub(r',\s*geb\.\s.*$','',cells[ni]))
                tot=re.match(r'^†\s*(\d{4}) mit (\d{1,3})$',cells[ai])   # „† 2023 mit 77“: gestorben, Geburtsjahr gerechnet
                if mm and tot:
                    rest=[c for j,c in enumerate(cells) if j not in (ni,ai) and c]
                    out.append(dict(name=mm.group(1).strip(),alter=None,gestorben=int(tot[1]),geburtsjahr=int(tot[1])-int(tot[2]),rolle=rest[0] if rest else '',text=' · '.join(rest[1:]),band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='tabelle'))
                    continue
                if mm and re.match(r'^\d{1,3}$',cells[ai]):
                    rest=[c for j,c in enumerate(cells) if j not in (ni,ai) and header[j] not in ('Nr.','Nr') and c]
                    out.append(dict(name=mm.group(1).strip(),alter=int(cells[ai]),rolle=rest[0] if rest else '',text=' · '.join(rest[1:]),band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='tabelle'))
                    continue
            # Zellen der Form "Rolle Name Nachname (Alter)"
            bezst=cells[0].replace('**','')=='Beziehungsstatus'   # Steckbrief: „Beziehungsstatus“ ist keine Rolle des Partners
            for c in cells:
                for mz in ZELLE.finditer(c.replace('**','')):
                    rolle,name,alter=mz.groups()
                    zeile=[x.replace('**','') for x in cells if x!=c]
                    out.append(dict(name=name,alter=int(alter),rolle=(rolle or '').strip() or (zeile[0] if zeile and not bezst else ''),text=' · '.join(zeile[1:]) if not rolle else '',band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='zelle'))
            continue
        else: header=None
        mp=PAAR.match(l)
        if mp:
            v1,a1,v2,nn,a2,rolle,text=mp.groups()
            for v,a in ((v1,a1),(v2,a2)):
                out.append(dict(name=v+' '+nn,alter=int(a),rolle=rolle,text=text,band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='paar'))
            continue
        m=pros.match(l) or pros2.match(l)
        if m:
            name,alter,rest,text=m.groups()
            rest=rest.lstrip(', ').strip()
            if not rest and text.startswith(','):
                teil=text.lstrip(', ').split(' — ',1)
                rest,text=(teil[0],teil[1]) if len(teil)==2 else ('',teil[0])
            out.append(dict(name=name,alter=int(alter),rolle=rest,text=text.strip(),band=band,abschnitt=sect[-1] if sect else '',kopf=sect,zeile=i+1,art='prosa'))
TITEL=re.compile(r'^(?:Bürgermeister(?:in)?|Beigeordnete[r]?|Ortsbürgermeister(?:in)?|Pfarrer(?:in)?|Pastor(?:in)?) ')
KEINE={'Obergaden Langhaus'}
for p in out:
    t=TITEL.match(p['name'])
    if t: p['titel']=t.group(0).strip(); p['name']=p['name'][t.end():]
out=[p for p in out if p['name'] not in KEINE]
# Familientabellen der Vollprofile nur für Menschen, die sonst nirgends eine Personenzeile haben (Tristans Eltern und Großmutter)
_sonst={p['name'] for p in out if not (p.get('art')=='tabelle' and p['band'].startswith('Vollprofil_'))}
out=[p for p in out if not (p.get('art')=='tabelle' and p['band'].startswith('Vollprofil_') and p['name'] in _sonst)]
# Rollenwort vor dem Namen („Leitung Hélène Dupuis (53)“, „Gasthäuser Fiona Landry (48)“): steht derselbe Name ohne das
# erste Wort mit gleichem Alter auch sonst in den Bänden, ist das erste Wort keine Namensteil, sondern Rolle (Simon, 23.12.2026)
_ohne={(p['name'],p['alter']) for p in out}
for p in out:
    w=p['name'].split(' ',1)
    if len(w)==2 and w[0] not in ('Dr.','Prof.') and len(w[1].split())>=2 and (w[1],p['alter']) in _ohne:
        p.setdefault('titel',w[0]); p['name']=w[1]
# Titel „Dr.“: steht dieselbe Person einmal mit, einmal ohne Titel (gleiches Alter), gilt der Name mit Titel
_dr={(p['name'][4:],p['alter']) for p in out if p['name'].startswith('Dr. ')}
for p in out:
    if (p['name'],p['alter']) in _dr: p['name']='Dr. '+p['name']
json.dump(out,open(os.path.join(HIER,'personen.json'),'w'),ensure_ascii=False,indent=1)
c=collections.Counter(p['band'] for p in out); print(len(out)); print(c)
by=collections.defaultdict(list)
for p in out: by[p['name']].append(p)
print('Namen:',len(by))
for n,v in by.items():
    if len(v)>1: print('MEHRFACH',n,[(x['band'],x['alter']) for x in v])
