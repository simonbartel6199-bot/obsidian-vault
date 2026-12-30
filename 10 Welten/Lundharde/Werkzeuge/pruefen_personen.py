"""Prüft alle Personennotizen gegen die Bände: Fundstellen-Abschnitte vorhanden, Stichworte wörtlich im Band, Alter im Band, Personen-Links auf vorhandene Notizen.
Aufruf im Ordner Werkzeuge: python3 pruefen_personen.py"""
import os,re,collections
HIER=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HIER,'..')
B=os.path.join(R,'Bände'); DIRS=[os.path.join(R,'Stichworte','Personen',d) for d in ('Heute','Geschichte')]
os.makedirs(DIRS[1],exist_ok=True)
E=os.path.join(R,'Erzählgrundlagen')  # Erzählgrundlagen zählen wie Bände
txt={f[:-3]:open(os.path.join(d,f),encoding='utf-8').read() for d in (B,E) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
def norm(s): return re.sub(r'\s+',' ',s.replace('\\|','|').replace('**','').replace('*',''))   # geschützter Strich in Tabellenlinks (\|) gilt wie |
ntxt={k:norm(v) for k,v in txt.items()}
heads={k:{norm(re.sub(r'\s*\*\((?:Entwurf|offen)\)\*','',m)).strip() for m in re.findall(r'^#{1,6} (.*)$',v,re.M)} for k,v in txt.items()}
notes={}
for d in DIRS:
    for f in sorted(os.listdir(d)):
        if f.endswith('.md'): notes[f[:-3]]=(d,open(os.path.join(d,f),encoding='utf-8').read())
import glob
alle_notizen={os.path.basename(f)[:-3]:f for f in sorted(glob.glob(os.path.join(R,'Stichworte','**','*.md'),recursive=True))}
alle_notizen['Lundharde']=os.path.join(R,'Lundharde.md')
PL={os.path.basename(x) for x in glob.glob(os.path.join(R,'Plaene','**','*.svg'),recursive=True)}
F=collections.defaultdict(list)
# Alle Stichwortnotizen: Links auf Notizen oder Bände, Abschnitte vorhanden
_AD=os.path.join(R,'Arbeitsdokumente'); ARBEIT={os.path.basename(f)[:-3] for o in ('Arbeitsdokumente','Hauptfiguren','Garderobe') for f in glob.glob(os.path.join(R,o,'*.md'))}
for n,f in alle_notizen.items():
    t_=open(f,encoding='utf-8').read()
    for l in re.findall(r'\[\[([^\]|]+)(?:\|[^\]]*)?\]\]',t_):
        z,_,h=l.partition('#')
        if z.startswith('10 Welten/') or z.endswith('.base'): continue
        if z in txt:
            if h and norm(h) not in heads[z]: F['Alle Notizen: Abschnitt fehlt'].append((n,z,h))
        elif z not in alle_notizen and z not in ARBEIT: F['Alle Notizen: Link ohne Ziel'].append(z)
for n,(d,t) in notes.items():
    if 'handgepflegt' in t[:400]: continue
    q=re.findall(r'\[\[([^#\]]+)#([^\]]+)\]\]',t.split('## Fundstellen')[1])
    for b,h in q:
        if b not in txt: F['Band fehlt'].append((n,b))
        elif norm(h) not in heads[b]: F['Abschnitt fehlt'].append((n,b,h))
    qs={b for b,_ in q}
    for l in t.split('## Stichworte')[1].split('## Verbunden')[0].split('\n'):
        if l.startswith('- ') and not l.startswith('- … weitere'):
            if not any(norm(l[2:]) in ntxt.get(b,'') for b in qs): F['Stichwort nicht wörtlich'].append((n,l[2:80]))
    if d.endswith('Heute'):
        m=re.search(r'^alter: (.*)$',t,re.M)
        for a in re.findall(r'\d+',m.group(1) if m else ''):
            if not any(re.search(r'\b'+a+r'\b',txt[b]) and re.search(re.escape(n.replace(' (Lundharde)','').split()[-1]),txt[b]) for b in qs): F['Alter nicht im Band'].append((n,a))
    for l in re.findall(r'\[\[([^\]|#]+)\]\]',t.split('## Verbunden mit')[1].split('## Fundstellen')[0]):
        if l not in notes and l not in alle_notizen: F['Link ohne Notiz'].append(l)
# Vollständige Namen: gleicher Vor- und Nachname bei verschiedenen Personen
import json
P=json.load(open(os.path.join(HIER,'personen.json'),encoding='utf-8'))
by=collections.defaultdict(set)
for p in P: by[p['name']].add(p['alter'])
GEPRUEFT={'Lars Detlefsen'}  # eine Person, Alter wird im Band berichtigt
for n,a in by.items():
    if len(a)>1 and n not in GEPRUEFT: F['Voller Name doppelt (verschiedenes Alter)'].append((n,sorted(a)))
hist=set(sorted(os.listdir(DIRS[1])))
for n in by:
    if n+'.md' in hist: F['Voller Name heute und in der Geschichte'].append(n)
print('Notizen:',len(notes))
for k,v in F.items():
    print(f'{k}: {len(v)}')
    if k in ('Link ohne Notiz','Alle Notizen: Link ohne Ziel'): print('  ',collections.Counter(v).most_common())
    else: [print('  ',x) for x in v[:20]]
