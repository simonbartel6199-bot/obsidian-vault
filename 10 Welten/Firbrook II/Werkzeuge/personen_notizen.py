"""Schreibt aus personen.json je Person eine Stichwortnotiz.
Aufruf im Ordner Werkzeuge: python3 personen_notizen.py [Zielordner] [Ordner der Bände]
Handgepflegte Ergänzungen in bestehenden Notizen werden überschrieben, sofern die Notiz nicht HANDGEPFLEGT im Tag trägt."""
import json, re, os, sys, collections
HIER=os.path.dirname(os.path.abspath(__file__))
P=json.load(open(os.path.join(HIER,'personen.json'),encoding='utf-8'))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HIER,'..','Stichworte','Personen','Heute')
BAND=sys.argv[2] if len(sys.argv)>2 else os.path.join(HIER,'..','Bände')
sys.path.insert(0,HIER)
from orgregeln import orgs_von
from personen_ids import Register, WELTJAHR
REG=Register()
BANDORT={'Ortsband_Glenhaven':'Glenhaven','Ortsband_Neelville':'Neelville','Ortsband_Candlewick':'Candlewick','Viertelband_Neustadt':'Neustadt','Viertelband_Gartenfeld':'Gartenfeld','Viertelband_Unterstadt':'Unterstadt','Viertelband_Klosterbrunn':'Klosterbrunn','Viertelband_Kirchacker':'Kirchacker','Viertelband_Fischerwiek':'Fischerwiek'}
ORTBAND={'Buch_der_Menschen_Firbrook','Buch_der_Menschen_Doerfer'}
# Tabellenzeilen im Buch der Menschen (z. B. Stände des Wochenmarkts) geben keinen Wohnort an
OHNE_VIERTEL={'Im Wald an der Passstraße West', 'Bei den Stadtwerken', 'Außengebiete', 'Ambulante Pflege', 'Motorsport'}   # Abschnitte, die für sich allein stehen und kein Viertel sind
def clean(h): 
    h=re.sub(r'\s*\*\((?:Entwurf|offen)\)\*','',h); return h.replace('**','').replace('*','').strip()
# Leise Verbindungen je Abschnitt
lines={}
def band_lines(b):
    if b not in lines:
        p=os.path.join(BAND,b+'.md')
        if not os.path.exists(p): p=os.path.join(HIER,'..','Erzählgrundlagen',b+'.md')
        lines[b]=open(p,encoding='utf-8').read().split('\n')
    return lines[b]
sec=collections.defaultdict(list)
for p in P: sec[(p['band'],tuple(p['kopf'][:3]))].append(p)
verb=collections.defaultdict(set)
for (b,k),ps in sec.items():
    L=band_lines(b); start=min(p['zeile'] for p in ps)
    txt=''
    for i in range(start,len(L)):
        if L[i].startswith('#### Leise Verbindungen'):
            j=i+1
            while j<len(L) and not L[j].startswith('#'): txt+=L[j]+' '; j+=1
            break
        if re.match(r'^#{1,3} ',L[i]): break
    if not txt: continue
    sur={}
    for p in ps:
        s=p['name'].split()[-1]; sur.setdefault(s,[]).append(p['name'])
    for satz in re.split(r'(?<=[.!?])\s+',txt):
        hits=[n for s,ns in sur.items() if re.search(r'\b'+re.escape(s)+r'\b',satz) and len(ns)==1 for n in ns]
        for a in hits:
            for c in hits:
                if a!=c: verb[a].add(c)
# Örtliche Netze: „| A ↔ B | Grund |“ verbindet beide Notizen, auch wenn das Paar nur in einem Netz steht (28.12.2026)
_namen={p['name'] for p in P}
for fn in sorted(os.listdir(BAND)):
    if not re.match(r'Oertliches_Netz_.*\.md$',fn): continue
    for z in band_lines(fn[:-3]):
        m=re.match(r'^\|\s*(.+?)\s+(?:↔|→)\s+(.+?)\s*\|',z)
        if m and m[1] in _namen and m[2] in _namen and m[1]!=m[2]: verb[m[1]].add(m[2]); verb[m[2]].add(m[1])
by=collections.OrderedDict()
for p in P: by.setdefault(p['name'],[]).append(p)
VERWEIS=re.compile(r'^(?:(?:Personenband|Organisationsband|Vereinsbuch|Themenband|Stadtbuch|Buch der Menschen)[^,;]*(?:,\s*)?)+$')
VIERTEL=['Neustadt','Altstadt','Gartenfeld','Fischerwiek','Klosterbrunn','Unterstadt','Kirchacker','Glenhaven','Neelville','Candlewick']
def wohnt(t):
    m=re.search(r'wohnt (?:in|im|am|auf) (?:der |dem )?('+'|'.join(VIERTEL)+r')',t)
    return ('Neustadt' if m and m.group(1)=='Altstadt' else m.group(1)) if m else None
def satz(t):
    t=t.strip()
    links=[]   # Links nicht zerschneiden: „[[… Dr. Côté]]“ enthält einen Punkt
    t=re.sub(r'\[\[[^\]]*\]\]',lambda m:(links.append(m.group(0)) or f'\x00{len(links)-1}\x00'),t)
    parts=re.split(r'(?<=[.!?“])\s+(?=[A-ZÄÖÜ„])',t) if ' · ' not in t else t.split(' · ')
    zur=lambda x:re.sub(r'\x00(\d+)\x00',lambda m:links[int(m.group(1))],x)
    return [zur(x.strip().rstrip('.')) for x in parts if x.strip()]
_STW={os.path.basename(x)[:-3] for x in __import__('glob').glob(os.path.join(HIER,'..','Stichworte','**','*.md'),recursive=True)}
def aussen_ort(name):
    """Außengebiete: Hof oder Alm laut Weltdatenbank, wenn es dafür eine Notiz gibt."""
    try:
        import weltdb
        db=weltdb.verbindung(); ids=weltdb.finde(name)
        return [n for i in ids for (n,) in db.execute("select d.name from beziehung b join ding d on d.id=b.zu where b.von=? and b.art='wohnt_in' and d.art in ('hof','bauwerk')",(i,)) if n in _STW]
    except Exception:
        return []
ZWEI_PERSONEN={'Fiete Ahlers','Ilan Cohen','Femi Okafor','Ama Mensah'}  # von Simon bestätigt: je zwei Personen, eine wird umbenannt
GILT_ALTER={'Lars Detlefsen':(47,'Ortsband_Neelville')}  # von Simon bestätigt: eine Person, Alter aus der Dorfwehr
os.makedirs(OUT,exist_ok=True); n=0
for name,ps in by.items():
    tot=[p for p in ps if p.get('gestorben')]   # Verstorbene aus den Familientabellen der Vollprofile (25.12.2026)
    alters=sorted({p['alter'] for p in ps if p['alter'] is not None}) or ([None] if tot else [])
    if name in GILT_ALTER:
        falsch=[p for p in ps if p['alter']!=GILT_ALTER[name][0]]; alters=[GILT_ALTER[name][0]]
    viertel=[]; orgs=[]
    bdm=[p for p in ps if p['band'] in ORTBAND]   # Wohnviertel nach dem Buch der Menschen (Simon, 22.12.2026); andere Bände nur ohne Eintrag dort
    for p in ps:
        if p['band'] in ORTBAND and len(p['kopf'])>1 and clean(p['kopf'][1]) not in OHNE_VIERTEL and not band_lines(p['band'])[p['zeile']-1].lstrip().startswith('|'): viertel.append(clean(p['kopf'][1]))
        orgs+=orgs_von(p)
        if not bdm and p['band'] in BANDORT: viertel.append(BANDORT[p['band']])
    for p in ps:
        w=wohnt(p['text'])
        if w: viertel.append(w)
    if bdm and any(len(p['kopf'])>1 and clean(p['kopf'][1])=='Außengebiete' for p in bdm):
        viertel+=aussen_ort(name)
    viertel=list(dict.fromkeys(viertel)); orgs=list(dict.fromkeys(orgs))
    alias=[name.replace('Dr. ','')] if name.startswith('Dr. ') else []
    alias+=list(dict.fromkeys(p['titel']+' '+name for p in ps if p.get('titel')))
    fm=['---','typ: person','welt: "[[Firbrook]]"',f'aliases: {json.dumps(alias,ensure_ascii=False)}',
        (f"gestorben: {tot[0]['gestorben']}" if alters==[None] else f'alter: {alters[0] if len(alters)==1 else json.dumps(alters)}'),
        'viertel: '+json.dumps(['[['+v+']]' for v in viertel],ensure_ascii=False),
        'organisation: '+json.dumps(['[['+o+']]' for o in orgs],ensure_ascii=False),
        'quelle: '+json.dumps(list(dict.fromkeys([p['band'] for p in ps]+([VP] if (VP:='Vollprofil_'+name.replace(' ','_').replace('ë','e').replace('é','e').replace("'",'')) and os.path.exists(os.path.join(BAND,VP+'.md')) else []))),ensure_ascii=False),
        'tags: [firbrook, stichwort, person, entwurf]','---']
    rolle='; '.join(dict.fromkeys(p['rolle'].rstrip('.').strip() for p in ps if p['rolle'].strip()))
    body=[f'# {name}','','*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*','']
    if name in GILT_ALTER:
        body+=['> [!note] Alter berichtigt *(offen)*',f"> Es gilt {GILT_ALTER[name][0]} Jahre ({GILT_ALTER[name][1]}). "+'; '.join(f"{p['band']} nennt {p['alter']}" for p in falsch)+' und wird dort berichtigt.','']
    if len(alters)>1:
        liste=', '.join(f"{p['alter']} Jahre im {p['band']}" for p in ps)
        if name in ZWEI_PERSONEN:
            body+=['> [!warning] Zwei Personen, ein Name *(offen)*','> Unter diesem Namen stehen zwei verschiedene Personen ('+liste+'). Zwei Personen dürfen nicht denselben Namen tragen; eine wird im Band umbenannt, danach bekommt jede ihre eigene Notiz.','']
        else:
            body+=['> [!warning] Verschiedenes Alter *(offen)*','> In den Bänden stehen unter diesem Namen verschiedene Alter ('+liste+'). Offen ist, ob es eine Person mit einem Fehler im Alter ist oder zwei Personen mit demselben Namen.','']
    ort=', '.join(viertel+orgs)
    body+=['## Kurz',' · '.join([f"† {tot[0]['gestorben']} mit {tot[0]['gestorben']-tot[0]['geburtsjahr']} Jahren" if alters==[None] else f"{'/'.join(map(str,alters))} Jahre"]+[r for r in rolle.split('; ')]+([ort] if ort else [])),'','## Stichworte']
    for p in ps:
        for s in satz(p['text']):
            if VERWEIS.match(s): continue
            body.append('- '+s)
        if len(ps)>1 and p is not ps[-1]: pass
    body+=['','## Verbunden mit']
    links=[f'[[{v}]]' for v in viertel]+[f'[[{o}]]' for o in orgs]+[f'[[{x}]]' for x in sorted(verb.get(name,()))]
    body.append('- '+' · '.join(links) if links else '- ')
    body+=['','## Fundstellen']
    for p in ps:
        body.append(f"- [[{p['band']}#{clean(p['abschnitt'])}]]" if p['abschnitt'] else f"- [[{p['band']}]]")
    if os.path.exists(os.path.join(BAND,'Vollprofil_'+name.replace(' ','_').replace('ë','e').replace('é','e').replace("'",'')+'.md')): body.append('- [[Vollprofil_'+name.replace(' ','_').replace('ë','e').replace('é','e').replace("'",'')+'|Vollprofil]]')
    fn=name.replace('/','-')+'.md'
    ziel=os.path.join(OUT,fn)
    pid=REG.id_fuer(name,ziel,geburtsjahr=WELTJAHR-alters[0] if len(alters)==1 and alters[0] is not None else None,rolle=rolle,
                    **({'zeit':f"{tot[0]['geburtsjahr']}–{tot[0]['gestorben']}"} if alters==[None] else {}))
    fm.insert(2,f'id: {pid}')
    fm[fm.index(next(x for x in fm if x.startswith('aliases: ')))]=f'aliases: {json.dumps(alias+[pid],ensure_ascii=False)}'
    if os.path.exists(ziel) and 'handgepflegt' in open(ziel,encoding='utf-8').read().split('---')[1]: continue
    open(os.path.join(OUT,fn),'w',encoding='utf-8').write('\n'.join(fm+body)+'\n'); n+=1
REG.speichern()
print(n,'Notizen')
