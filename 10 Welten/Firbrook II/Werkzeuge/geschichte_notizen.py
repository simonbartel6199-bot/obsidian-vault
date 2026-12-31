"""Schreibt Stichwortnotizen für die Personen in geschichte_namen.txt.
Sucht jeden Namen in allen Bänden, sammelt die Sätze, in denen er vorkommt, mit Abschnitt.
Aufruf im Ordner Werkzeuge: python3 geschichte_notizen.py"""
import os, re, json, collections
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from personen_ids import Register
from orgregeln import ORG_BAND

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]

REG=Register()
HIER=os.path.dirname(os.path.abspath(__file__))
BAND=os.path.join(HIER,'..','Bände'); ST=os.path.join(HIER,'..','Stichworte','Personen')
MODERN={'Buch_der_Menschen_Firbrook','Buch_der_Menschen_Doerfer','Personenband_Feuerwehr','Namensregister_neutral'}
TITEL=r'^(?:Fürst(?:in)?|Abt|Bischof|Bruder|Schwester|Mutter|Pfarrer(?:in)?|Meister|Baumeister|Dombaumeister|Glockengießer|Orgelbauer|Steinmetz|Bildhauer|Bürgermeister(?:in)?|Ritter) '
def clean(h):
    h=re.sub(r'\s*\*\((?:Entwurf|offen)\)\*','',h); return h.replace('**','').replace('*','').strip()
personen=[]; HEUTE=set()
for l in open(os.path.join(HIER,'geschichte_namen.txt'),encoding='utf-8'):
    l=l.strip()
    if not l or l.startswith('#'): continue
    teile=[t.strip() for t in _zellen(l)]; name=teile[0]
    alias=[a.strip() for a in teile[1].split(';') if a.strip()] if len(teile)>1 else []
    if len(teile)>2 and teile[2]=='heute': HEUTE.add(name)
    kern=re.sub(TITEL,'',name)
    such=list(dict.fromkeys([name,kern]+alias))
    personen.append((name,alias,such))
LEBEND0={p['name'] for p in json.load(open(os.path.join(HIER,'personen.json'),encoding='utf-8'))}
LEBEND=LEBEND0|{re.sub(TITEL,'',n) for n in LEBEND0}
volle={n for n,_,_ in personen}|{s for _,_,ss in personen for s in ss if ' ' in s}|LEBEND0
# Sätze aller Bände mit Abschnitt
saetze=[]; TEXT={}
ERZ=os.path.join(HIER,'..','Erzählgrundlagen')  # Erzählgrundlagen werden wie die Bände gelesen
for fn,DD in sorted([(f,BAND) for f in sorted(os.listdir(BAND))]+([(f,ERZ) for f in sorted(os.listdir(ERZ))] if os.path.isdir(ERZ) else [])):
    if not fn.endswith('.md'): continue
    b=fn[:-3]; kopf=[None]*7
    TEXT[b]=open(os.path.join(DD,fn),encoding='utf-8').read()
    for l in open(os.path.join(DD,fn),encoding='utf-8'):
        l=l.rstrip('\n'); m=re.match(r'^(#{1,6}) (.*)',l)
        if m:
            lv=len(m.group(1)); kopf[lv]=m.group(2); kopf[lv+1:]=[None]*(6-lv); continue
        if not l.strip() or set(l)<=set('|-: '): continue
        ab=[k for k in kopf if k]; ab=clean(ab[-1]) if ab else ''
        teile=[c.strip() for c in _zellen(l.strip('|'))] if l.startswith('|') else re.split(r'(?<!v\.)(?<=[.!?])\s+(?=[A-ZÄÖÜ„*])(?!Chr\.)',l.lstrip('-> ').strip())
        for t in teile:
            t=t.strip()
            if len(t)>12: saetze.append((b,ab,t.replace('**','')))
JAHR=re.compile(r'(\d{1,2}\.\d{3}|\d{1,4})(?:–\d{1,4})? v\. Chr\.'          # 550 v. Chr., 2000 v. Chr.
               r'|\b(1\d{3}|20[0-2]\d)\b'                                    # 1000–2029
               r'|(?:\b(?:um|ca\.|im Jahr|seit|ab|bis|nach|vor|gegen|Winter|Sommer|Frühjahr|Herbst)\s+|\*\*|(?<=\| ))(\d{2,3})(?:–\d{2,4})?(?![\d.,]| ?(?:m|km|Jahre|Jahren|Mann|Männer|Leute|Schritt|Fuß|Stufen)\b)')
# Vornamen, die in einem Band zu einer heutigen Person gehören (voller Name steht dort):
# dort zählt der Vorname allein nicht als Nennung der historischen Person (z. B. Nuala, Dónal MacPherson).
HEUTIG={b:{v.split()[0] for v in LEBEND0 if ' ' in v and v in tx and re.search(r'(?<![\w-])'+re.escape(v)+r'(?![\w-])',tx)} for b,tx in TEXT.items()}
# Familie der Hauptfiguren außerhalb des Tals (kein Eintrag in personen.json): „Graham Hudson (62)“ im Vollprofil oder im Privaten Netz.
for b,tx in TEXT.items():
    if b.startswith(('Vollprofil_','Privates_Netz_')):
        HEUTIG[b]|=set(re.findall(r"(?<![\w-])([A-ZÄÖÜÉ][\w’'-]+) [A-ZÄÖÜ][\w’'-]+ \(\d{1,3}\)",tx.replace('**','')))
    if b.startswith('Kurzprofile_'):   # dort steht jede Person als Überschrift „## Graham Hudson“
        HEUTIG[b]|=set(re.findall(r"(?m)^## ([A-ZÄÖÜÉ][\w’'-]+) [A-ZÄÖÜ][\w’'-]+\s*$",tx))
    if b.startswith('Persoenliche_Terminkalender'):   # Tabelle „Geburtstage“: „| 27. Oktober | Graham Hudson (1964)“
        HEUTIG[b]|=set(re.findall(r"(?m)^\| \d{1,2}\. \w+ \| ([A-ZÄÖÜÉ][\w’'-]+) [^(|]+\(\d{4}\)",tx))
def jahr_am_namen(t,such):
    """Jahreszahl der Fundstelle, die dem Namen am nächsten steht; v. Chr. negativ."""
    pos=[m.start() for s in such for m in re.finditer(r'(?<![\w-])'+re.escape(s)+r'(?![\w-])',t)]
    best=None
    for m in JAHR.finditer(t):
        j=-int(m.group(1).replace('.','')) if m.group(1) else int(m.group(2) or m.group(3))
        d=min((abs(m.start()-p) for p in pos),default=0)
        if best is None or d<best[0]: best=(d,j)
    return best[1] if best else None
def jahrtext(j): return f'{-j} v. Chr.' if j<0 else str(j)
n=0
for name,alias,such in personen:
    if name in LEBEND or re.sub(TITEL,'',name) in LEBEND: continue
    treffer=[]
    for b,ab,t in saetze:
        for s in such:
            if ' ' not in s and (b in MODERN or s in HEUTIG.get(b,())): continue
            if s not in t: continue   # Vorfilter, gleiches Ergebnis
            for m in re.finditer(r'(?<![\w-])'+re.escape(s)+r'(?![\w-])',t):
                rest=t[m.end():m.end()+40]; nach=re.match(r' ([A-ZÄÖÜÓ][\w’\'-]+(?: [A-ZÄÖÜ][\w’\'-]+)?)',rest)
                if ' ' not in s and nach and any((s+' '+nach.group(1)).startswith(v) for v in volle if v!=name and not v.endswith(s)): continue
                treffer.append((b,ab,t)); break
            else: continue
            break
    if not treffer: print('KEIN TREFFER',name); continue
    jahre=[j for _,_,t in treffer for j in [jahr_am_namen(t,such)] if j is not None]
    kern=re.sub(TITEL,'',name)
    ordner='Heute' if name in HEUTE or any(re.search(r'(?<!\w\s)(?<!\w)(?<!-)'+re.escape(kern)+r' \(\d{1,3}\)',t) for _,_,t in treffer) else 'Geschichte'
    ziel=os.path.join(ST,ordner,name+'.md')
    if os.path.exists(ziel) and 'handgepflegt' in open(ziel,encoding='utf-8').read().split('---')[1]:
        REG.id_fuer(name,ziel,zeit=f'{jahrtext(min(jahre))}–{jahrtext(max(jahre))} (Jahreszahlen in den Fundstellen)' if jahre else None); continue
    if ordner=='Heute' and os.path.exists(ziel): os.utime(ziel); print('SCHON DA',name); continue  # Zeitstempel für das Aufräumen
    st=[]; fund=[]
    for b,ab,t in treffer:
        if t not in st: st.append(t)
        f=f'[[{b}#{ab}]]' if ab else f'[[{b}]]'
        if f not in fund: fund.append(f)
    gb=[t for b,_,t in treffer if b=='Geschichtsbuch']
    kurz=(gb or st)[0]
    zeit=f'{jahrtext(min(jahre))}–{jahrtext(max(jahre))}' if jahre else ''
    pid=REG.id_fuer(name,ziel,zeit=f'{zeit} (Jahreszahlen in den Fundstellen)' if zeit else None,rolle=kurz)
    fm=['---','typ: person',f'id: {pid}','welt: "[[Firbrook]]"',f'aliases: {json.dumps([a for a in alias if a!=name]+[pid],ensure_ascii=False)}',
        f'zeit: "{zeit} (Jahreszahlen in den Fundstellen)"' if zeit else 'zeit:',
        'organisation: '+json.dumps([f'[[{o}]]' for o in dict.fromkeys(ORG_BAND[b] for b,_,_ in treffer if b in ORG_BAND)],ensure_ascii=False),
        'quelle: '+json.dumps(list(dict.fromkeys(b for b,_,_ in treffer)),ensure_ascii=False),
        'tags: [firbrook, stichwort, person, geschichte, entwurf]','---']
    body=[f'# {name}','','*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*','',
          '## Kurz',kurz,'','## Stichworte']+['- '+s for s in st[:10]]
    if len(st)>10: body.append(f'- … weitere {len(st)-10} Stellen in den Fundstellen')
    orgs=list(dict.fromkeys(ORG_BAND[b] for b,_,_ in treffer if b in ORG_BAND))
    andere=list(orgs)
    for n2,_,ss2 in personen:
        if n2==name or n2 in LEBEND: continue
        if any(x in t and re.search(r'(?<![\w-])'+re.escape(x)+r'(?![\w-])',t) for x in ss2 for t in st): andere.append(n2)
    body+=['','## Verbunden mit','- '+' · '.join(f'[[{a}]]' for a in andere),'','## Fundstellen']+['- '+f for f in fund]
    os.makedirs(os.path.dirname(ziel),exist_ok=True)
    open(ziel,'w',encoding='utf-8').write('\n'.join(fm+body)+'\n'); n+=1
REG.speichern()
print(n,'Notizen')
