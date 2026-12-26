#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Firbrook: Beziehungsnetz der acht als SVG, HTML und Lesefassung. Python 3, Standardbibliothek.
Liest bei jedem Lauf die Übersicht der Paare in `Erzählgrundlagen/Privates_Netz_Firbrook.md` neu ein (Stufe, Richtung, Woran es hängt).
Die Beschreibungen der Paare, Tragenden Beziehungen und Nebenfiguren sind von Hand gesetzt (BASIS);
weicht die Übersicht davon ab, steht oben „veraltet“. Vorlage: Firbrook_Beziehungsnetz.py von ChatGPT.
"""
from pathlib import Path
from html import escape
import json, re, sys
WELT = Path(__file__).resolve().parents[2]
QUELLE = WELT / 'Erzählgrundlagen' / 'Privates_Netz_Firbrook.md'

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else WELT / 'Grafiken' / 'Beziehungsnetz'
PEOPLE = [
 ('Simon','Simon Bartel',185,58,'Der Knoten','#773B50'),
 ('Esme','Esme Bartel',57,145,'Über Simon','#773B50'),
 ('Maëlle','Maëlle Thibodeau',57,303,'Café und Ring','#735297'),
 ('Justine','Justine Charbonneau',185,385,'Der Treffpunkt','#92652F'),
 ('Rhiannon','Rhiannon MacPherson',320,303,'Hof und Stadt','#356B53'),
 ('Tristan','Tristan Gallant',320,145,'Die Brücke','#345B83'),
 ('Cilian','Cilian MacPherson',320,445,'Am äußersten Rand','#356B53'),
 ('Senara',"Senara O'Halloran",57,445,'Kurhaus und Boutique','#9A5B2E')]
KINDS=['Tragend','Vorhanden','Lose','Keine Verbindung']
COLORS=['#C04450','#2679BC','#B58A29','#9299A4']
BASIS=[
(0,1,0,'Geschwister','Gleich starke Geschwisterbindung. Esme neckt stärker, Simon passt stärker auf. Täglicher Kontakt.',False),
(0,5,0,'Engste Freunde','Schulfreunde seit dem Abiturjahrgang 2018. Gemeinsame Musik jeden Mittwoch. Tristan hört stärker zu, Simon redet mehr.',False),
(4,6,0,'Geschwister und Hof','Gemeinsame Zukunft auf dem MacPherson-Hof. Rhiannon übernimmt die Leitung, Cilian die Technik.',False),
(0,3,1,'Kaffeewagen am Ring','Regelmäßige Gespräche an Rennwochenenden. Eine Annäherung ist vorgemerkt, aber noch keine Liebesbeziehung.',False),
(3,2,1,'Kaffee und Gespräche','Gespräche im Café und am Kaffeewagen; noch keine tiefere persönliche Beziehung.',False),
(3,5,1,'Nachbarschaft','Blandovikastraße 3 und 4. Tristan repariert Justines Gartentor; Justine betreut Nuka.',False),
(5,4,1,'Hunde und Skijöring','Über Kyle Giguère kennengelernt. Gemeinsame Begegnungen auf den winterlichen Feldwegen.',False),
(1,2,1,'Kundin → Boutique','Esme kauft bei Maëlle ein. Die Beziehung ist von Esme zu Maëlle gerichtet.',True),
(0,2,2,'Motorsport','Verschiedene Rennserien und Teams. Begegnungen nur bei übereinstimmenden Rennterminen.',False),
(3,4,2,'Cafébekanntschaft','Rhiannon trinkt nach dem Wochenmarkt bei Justine Kaffee.',False),
(2,4,2,'Begegnungen im Café','Ein Nicken, gelegentlich ein kurzer Satz.',False),
(1,4,2,'Über Frédérique MacRae','Beide wurden von Frédérique tätowiert. Rhiannon weiß vom Hörensagen von Esmes Verhältnis zu ihr.',False),
(1,3,2,'Vom Sehen','Keine eigenständige engere Beziehung.',False),
(1,5,2,'Über Simon','Sie kennen sich über Simon, ohne eigenes Verhältnis.',False),
(0,4,2,'Vom Sehen','Keine weitergehende persönliche Dynamik.',False),
(2,5,2,'Vom Sehen','Keine weitergehende persönliche Dynamik.',False),
]+[(a,6,3,'Keine Verbindung','Im privaten Netz ausdrücklich ohne eigene Verbindung.',False) for a in [0,1,2,3,5]]+[
(0,7,2,'Vom Sehen','Simon kennt sie vom Sehen, von den Brandsicherheitswachen im Kurhaus.',False),
(7,2,2,'Kundin → Boutique','Senara ist Kundin der Boutique. Die Beziehung ist von Senara zu Maëlle gerichtet.',True),
]+[(a,7,3,'Keine Verbindung','Im privaten Netz ausdrücklich ohne eigene Verbindung.',False) for a in [1,3,4,5,6]]
STUFE={'tragend':0,'vorhanden':1,'lose':2}
def lese_tabelle():
    tx=QUELLE.read_text(encoding='utf-8'); tx=tx[tx.index('## Übersicht der Paare'):]
    namen=[p[0] for p in PEOPLE]; out=[]
    for m in re.finditer(r'^\| (\S+) (↔|→) (\S+) \| (\w+) \| (.*?) \|$', tx, re.M):
        a,pf,b,st,grund=m.groups()
        if a not in namen or b not in namen: continue
        k=STUFE.get(st,2)
        if k==2 and grund.strip().lower()=='keine verbindung': k=3
        out.append((namen.index(a),namen.index(b),k,grund.strip(),pf=='→'))
    return out
def baue():
    basis={frozenset(e[:2]):e for e in BASIS}; edges=[]; veraltet=[]
    for a,b,k,grund,one in lese_tabelle():
        alt=basis.get(frozenset((a,b)))
        if alt and alt[2]==k and alt[5]==one: edges.append(alt)
        else:
            edges.append((a,b,k,grund[:40],grund,one))
            veraltet.append(f'{PEOPLE[a][0]} – {PEOPLE[b][0]}: jetzt „{["tragend","vorhanden","lose","keine Verbindung"][k]}“' + (f', vorher „{["tragend","vorhanden","lose","keine Verbindung"][alt[2]]}“' if alt else ', neu'))
    for p,e in basis.items():
        if p not in {frozenset(x[:2]) for x in edges}: veraltet.append(f'{PEOPLE[e[0]][0]} – {PEOPLE[e[1]][0]}: fehlt in der Übersicht')
    return edges,veraltet
EDGES,VERALTET=baue()
# Stand der Abschnitte 4 bis 9 (Paare im Einzelnen, Konstellationen, Anrede, Umfeld, Späße, Austausch), auf dem DEEP und SIDE beruhen
BASIS_HASH='e6af63d0ea2e9786'
def _hash():
    import hashlib; t=QUELLE.read_text(encoding='utf-8'); return hashlib.sha256(t[t.index('## 4 · Die Paare'):].encode()).hexdigest()[:16]
if _hash()!=BASIS_HASH: VERALTET.append('Privates Netz ab Kapitel 4 geändert: Tragende Beziehungen und Nebenfiguren prüfen, dann BASIS_HASH neu setzen')
DEEP=[
('Simon ↔ Esme',[('Necken','Esme','Simon'),('Aufpassen','Simon','Esme')],'Simon möchte, dass es Esme gut geht. Esme möchte von ihm ernst genommen werden.','Seine Ratschläge und sein ungefragtes Antworten für sie.','Esme weiß nichts von Simons Bandidee.'),
('Simon ↔ Tristan',[('Reden','Simon','Tristan'),('Zuhören','Tristan','Simon')],'Simon sucht jemanden, bei dem er ungezwungen sein kann. Tristan sucht jemanden, der bleibt.','Unterschiedliches Kommunikationsverhalten und die verschwiegene Bandidee.','Simon kennt die Geschichte hinter Tristans Tattoos. Tristan kennt die Bandidee nicht.'),
('Rhiannon ↔ Cilian',[('Reden','Rhiannon','Cilian'),('Warten','Cilian','Rhiannon')],'Rhiannon braucht seine Verlässlichkeit. Cilian möchte selbstständig arbeiten können.','Kaum ernsthafte Konflikte, dafür gegenseitiges Necken.','Beide unterschätzen die musikalischen Ambitionen des anderen.')]
SIDE=[('Kyle Giguère',['Tristan','Rhiannon','Cilian'],'Freundschaft, Viehwirtschaft und Hunde.'),('Frédérique MacRae',['Esme','Rhiannon'],'Tätowierungen und persönliches Verhältnis zu Esme.'),('Mira Babineau',['Justine','Simon'],'Café und Kaffeewagen im Fahrerlager.'),('Ariane Dufour',['Rhiannon','Cilian'],'Rhiannons engste Freundin, regelmäßige Besuche auf dem Hof.')]
SOURCE='Erzählgrundlagen/Privates_Netz_Firbrook.md'
def svg(w,h,body):
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, sans-serif" color="#334155">{body}</svg>'
def rect(x,y,w,h,c,r=5,extra=''):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'
def txt(x,y,s,size=10,c='white',bold=False,anchor='middle',extra=''):
 return f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{"bold" if bold else "normal"}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'
def line(x,y,x2,y2,c='#8492a6',w=1.7,extra=''):
 return f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" {extra}/>'
def path(d,c='#8492a6',w=1.7,extra=''):
 return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" {extra}/>'
def network():
 s='<defs><marker id="oneway" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#2679BC"/></marker><marker id="oneway2" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#B58A29"/></marker></defs>'
 for i,e in sorted(enumerate(EDGES),key=lambda q:-q[1][2]):
  a,b,k,t,d,one=e; x,y=PEOPLE[a][2:4]; xx,yy=PEOPLE[b][2:4]; extra=f'data-edge="{i}" opacity="{.48 if k==3 else .9}"'; extra+= ' stroke-dasharray="2 6"' if k==3 else ' stroke-dasharray="6 4"' if k==2 else ''; extra+=(' marker-end="url(#oneway2)"' if k==2 else ' marker-end="url(#oneway)"') if one else ''
  s+=line(x,y,xx,(yy-28 if yy>y else yy+28) if one else yy,COLORS[k],[4.5,2.7,1.6,1][k],extra)
 for i,(n,full,x,y,role,c) in enumerate(PEOPLE):
  s+=f'<g data-person="{i}">'+rect(x-55,y-26,110,52,c,8)+txt(x,y-5,n,13,bold=True)+txt(x,y+9,full[len(n)+1:],9)+txt(x,y+20,role,8.5,extra='opacity=".8"')+'</g>'
 return svg(390,500,s)
def matrix():
 s=''
 for i,p in enumerate(PEOPLE):
  s+=txt(75,76+i*35,p[0],10,'currentColor',anchor='end')+txt(0,0,p[0],10,'currentColor',anchor='start',extra=f'transform="translate({98+i*38} 48) rotate(-55)"')
  for j in range(len(PEOPLE)):
   x,y=82+j*38,59+i*35
   if i==j: s+=rect(x,y,32,30,'currentColor',4,'opacity=".08"')+txt(x+16,y+19,'—',12,'currentColor',extra='opacity=".4"'); continue
   a,b,k,t,d,one=next(e for e in EDGES if {e[0],e[1]}=={i,j})
   s+=rect(x,y,32,30,COLORS[k],4,f'opacity="{.28 if k==3 else .95}"')+txt(x+16,y+19,('→' if a==i else '←') if one else ['T','V','L','×'][k],12,'currentColor' if k==3 else 'white',True)
 return svg(400,370,s)
def deep_graph():
 s=path('M175 38 L76 110 M175 38 L274 110 M100 188 H250',COLORS[0],4)
 for x,y,n,c in [(175,38,'Simon','#773B50'),(76,110,'Esme','#773B50'),(274,110,'Tristan','#345B83'),(70,188,'Rhiannon','#356B53'),(280,188,'Cilian','#356B53')]: s+=rect(x-50,y-18,100,36,c,6)+txt(x,y+4,n,13,bold=True)
 for x,y,t,z in [(66,60,'Geschwister',10),(283,60,'Schulfreunde',10),(175,178,'Geschwister',10),(175,204,'Gemeinsamer Hof',9)]: s+=txt(x,y,t,z,'currentColor')
 return svg(350,220,s)
def asymmetry(a):
 s=''
 for i,(label,left,right) in enumerate(a):
  y=18+i*47; s+=txt(58,y+16,left,12,'currentColor',True)+txt(175,y,label,10,'currentColor')+line(120,y+14,226,y+14,COLORS[0],2.5)+f'<path d="M224 {y+9}L234 {y+14}L224 {y+19}Z" fill="{COLORS[0]}"/>'+txt(292,y+16,right,12,'currentColor',True)
 return svg(350,105,s)
def places():
 s=''
 groups=[('#2679BC','M43 48 L65 165 M89 48 L65 165 M225 48 L65 165'),('#A34E37','M43 48 L180 165 M89 48 L180 165 M135 48 L180 165'),('#735297','M43 48 L295 165 M180 48 L295 165'),('#356B53','M180 48 L65 310 M225 48 L65 310'),('#64748B','M135 48 L180 310 M180 48 L180 310 M225 48 L180 310 M317 48 L180 310'),('#B58A29','M89 48 L295 310 M271 48 L295 310 M363 48 L295 310')]
 for c,d in groups:s+=path(d,c,1.7,'opacity=".75"')
 for i,n in enumerate(['Justine','Maëlle','Simon','Tristan','Rhiannon','Esme','Cilian','Senara']):s+=rect(21+i*45.7,14,44,34,'#334155',4)+txt(43+i*45.7,35,n,8.1,bold=True)
 for x,y,t,a,c in [(65,165,'Café Justine','Kaffee und Markt','#2679BC'),(180,165,'Glenhaven Ring','Rennsport','#A34E37'),(295,165,'Blandovikastraße','Nachbarschaft','#735297'),(65,310,'Feldwege','Hunde / Skijöring','#356B53'),(180,310,'Musik','Metal / Instrumente','#64748B'),(295,310,'Boutique Maëlle','Kundenkontakt','#B58A29')]:s+=rect(x-54,y-24,108,48,c,6)+txt(x,y-3,t,10.5,bold=True)+txt(x,y+12,a,9)
 return svg(400,385,s)
def side_graph(f):
 n,ps,d=f;s=''
 for i,p in enumerate(ps):
  x=(i+.5)*340/len(ps);s+=path(f'M170 40 V57 H{x} V75')+rect(x-50,75,100,32,'#345B83')+txt(x,95,p,11)
 return svg(340,112,s+rect(77,4,186,36,'#735297',6)+txt(170,26,n,12,bold=True))

def main():
 OUT.mkdir(parents=True, exist_ok=True)
 for alt in OUT.glob('*.svg'): alt.unlink()
 diagrams={'01_Gesamtbeziehungsnetz':network(),'02_Beziehungsmatrix':matrix(),'03_Tragende_Beziehungen':deep_graph(),'04_Orte_und_Aktivitaeten':places()}
 for i,r in enumerate(DEEP,1):diagrams[f'03_{i}_Asymmetrien']=asymmetry(r[1])
 for i,f in enumerate(SIDE,1):diagrams[f'05_{i}_Nebenfigur']=side_graph(f)
 for name,data in diagrams.items():(OUT/(name+'.svg')).write_text(data,encoding='utf-8')
 def legend():return ''.join(f'<span class="legend"><i style="background:{c}"></i>{k}</span>' for k,c in zip(KINDS,COLORS))
 def fig(key):return '<figure>'+diagrams[key]+'</figure>'
 body=('<div style="background:#fde68a;padding:12px;border-radius:8px"><b>Veraltet:</b> '+'<br>'.join(escape(v) for v in VERALTET)+'</div>' if VERALTET else '')+'<h1>Firbrook – Persönliches Beziehungsnetz</h1><p>Die acht sind keine gemeinsame Clique. Die 28 Paarverhältnisse umfassen Familie, Freundschaft, Bekanntschaften und ausdrücklich fehlende Verbindungen.</p><div class="stats">'+''.join(f'<div><strong style="color:{c}">{sum(e[2]==i for e in EDGES)}</strong>{k}</div>' for i,(k,c) in enumerate(zip(KINDS,COLORS)))+'</div>'
 body+='<h2>1. Interaktives Gesamtbeziehungsnetz</h2><p>Beziehungsstufen ein- und ausblenden oder eine Hauptfigur auswählen.</p><section><div class="controls">'+''.join(f'<label><input type="checkbox" data-kind="{i}" checked><i style="background:{c}"></i>{k}</label>' for i,(k,c) in enumerate(zip(KINDS,COLORS)))+'</div><select id="person"><option value="all">Alle acht Hauptfiguren</option>'+''.join(f'<option value="{i}">{escape(p[1])}</option>' for i,p in enumerate(PEOPLE))+'</select>'+fig('01_Gesamtbeziehungsnetz')+'<p id="count" class="muted"></p><p class="muted">Die Pfeilspitzen bei Esme und Maëlle sowie bei Senara und Maëlle kennzeichnen die beiden ausdrücklich einseitig gerichteten Beziehungen.</p><div id="relations"></div></section>'
 body+='<h2>2. Vollständige Beziehungsmatrix</h2><p>Auch fehlende persönliche Verbindungen sind eindeutig abgebildet.</p><section>'+fig('02_Beziehungsmatrix')+legend()+'<p class="muted">T = tragend · V = vorhanden · L = lose · × = keine Verbindung · Pfeil = Richtung.</p></section>'
 body+='<h2>3. Die drei tragenden Beziehungen</h2><p>Diese Verbindungen besitzen eine eigene Geschichte, emotionale Tiefe, Rituale und individuelle Asymmetrien.</p><section>'+fig('03_Tragende_Beziehungen')
 for i,(title,a,w,r,g) in enumerate(DEEP,1):body+=f'<article><h3>{escape(title)}</h3><p class="muted">Asymmetrien innerhalb der gleich starken Bindung</p>'+fig(f'03_{i}_Asymmetrien')+f'<p><b>Bedürfnisse:</b> {escape(w)}</p><p><b>Reibung:</b> {escape(r)}</p><p><b>Unausgesprochenes:</b> {escape(g)}</p></article>'
 body+='</section><h2>4. Orte und verbindende Aktivitäten</h2><section>'+fig('04_Orte_und_Aktivitaeten')+'<p class="muted">Musik ist ein gemeinsames Interesse von vier Figuren, aber bisher keine gemeinsame musikalische Gruppe.</p></section><h2>5. Verbindende Nebenfiguren</h2><section>'
 for i,f in enumerate(SIDE,1):body+=fig(f'05_{i}_Nebenfigur')+f'<p class="muted center">{escape(f[2])}</p>'
 body+=f'</section><h2>Kanonische Grundlage</h2><p><a href="{SOURCE}">Privates Netz Firbrook – Originaldokument im Repository</a></p><p>Alle 28 Paarverhältnisse sind berücksichtigt. Die zehn ausdrücklich nicht vorhandenen Verbindungen sind separat gekennzeichnet, obwohl sie im Original unter „lose“ geführt werden. Die vorgemerkte Annäherung zwischen Simon und Justine bleibt eine vorhandene Beziehung, keine bestehende Romanze. Farben und Anordnung sind grafische Entscheidungen. Das Umfeld ist auf die vier verbindenden Nebenfiguren aus dem Kerndokument begrenzt.</p>'
 css='''*{box-sizing:border-box}body{font-family:Arial,sans-serif;line-height:1.55;color:#263342;background:#fff;margin:0 auto;padding:24px;max-width:760px}h1{font-size:29px;line-height:1.2}h2{font-size:23px;margin-top:38px}h3{font-size:19px}section{border:1px solid #d5dbe2;border-radius:12px;padding:16px;margin:12px 0}figure{margin:12px auto;text-align:center}svg{max-width:100%;height:auto}figure svg{width:100%;max-width:500px}.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}.stats div{padding:14px;border:1px solid #d5dbe2;border-radius:10px}.stats strong{display:block;font-size:30px}.controls{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}label,.legend{display:inline-flex;align-items:center;gap:6px;margin-right:12px;font-size:14px}i{display:inline-block;width:11px;height:11px;border-radius:50%}select{margin-top:12px;width:100%;padding:10px;font:inherit;border:1px solid #cbd5e1;border-radius:6px;background:white;color:#263342}.relation{border-left:4px solid;padding:4px 10px;margin:12px 0}.relation p{margin:2px 0}.muted{color:#657387;font-size:13px}.center{text-align:center}article{border-top:1px solid #e0e5ea;padding:12px 0}a{color:#2679bc} @media print{body{max-width:none}figure,article,.relation{break-inside:avoid}}'''
 js='''const people=DATA_P, edges=DATA_E, colors=DATA_C;function update(){const p=document.querySelector('#person').value;const ks=[...document.querySelectorAll('[data-kind]')].map(e=>e.checked);let visible=edges.map(e=>ks[e[2]]&&(p==='all'||e[0]===+p||e[1]===+p));document.querySelectorAll('[data-edge]').forEach(e=>e.style.display=visible[+e.dataset.edge]?'':'none');document.querySelectorAll('[data-person]').forEach(el=>{let i=+el.dataset.person;el.style.opacity=p==='all'||i===+p||edges.some((e,j)=>visible[j]&&(e[0]===i||e[1]===i))?1:.25;el.querySelector('rect').setAttribute('stroke',p!=='all'&&i===+p?'#E8B840':'none');el.querySelector('rect').setAttribute('stroke-width','3')});document.querySelector('#count').textContent=visible.filter(Boolean).length+' von 28 Paarverhältnissen eingeblendet.';const list=document.querySelector('#relations');list.replaceChildren();edges.forEach((e,i)=>{if(!visible[i])return;const el=document.createElement('div');el.className='relation';el.style.borderColor=colors[e[2]];const title=document.createElement('b');title.textContent=people[e[0]][0]+' '+(e[5]?'→':e[2]===3?'···':'↔')+' '+people[e[1]][0];const a=document.createElement('p');a.style.color=colors[e[2]];a.textContent=e[3];const d=document.createElement('p');d.className='muted';d.textContent=e[4];el.append(title,a,d);list.append(el)})}document.querySelectorAll('[data-kind],#person').forEach(e=>e.addEventListener('change',update));update();'''
 for key,val in [('DATA_P',PEOPLE),('DATA_E',EDGES),('DATA_C',COLORS)]:js=js.replace(key,json.dumps(val,ensure_ascii=False))
 html='<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Firbrook – Persönliches Beziehungsnetz</title><style>'+css+'</style></head><body>'+body+'<script>'+js+'</script></body></html>'
 (OUT/'Beziehungsnetz.html').write_text(html,encoding='utf-8')
 K=['tragend','vorhanden','lose','keine Verbindung']
 lf=['# Lesefassung · Beziehungsnetz der acht','','Automatisch erzeugt aus der Übersicht der Paare in `Erzählgrundlagen/Privates_Netz_Firbrook.md` von `Werkzeuge/Grafiken/beziehungsnetz.py`. Kein Kanon; maßgeblich ist das Private Netz. Für Anrede, Rituale, Konstellationen und Unausgesprochenes das Private Netz lesen.','']
 if VERALTET: lf+=['**Veraltet:** Beschreibungen beruhen auf einem älteren Stand:','']+['- '+v for v in VERALTET]+['']
 for k in range(4):
  lf+=[f'## {K[k]}','']+[f'- {PEOPLE[a][0]} {"→" if one else "↔"} {PEOPLE[b][0]}: {d}' for a,b,kk,t,d,one in EDGES if kk==k]+['']
 lf+=['## Tragende Beziehungen im Einzelnen','']
 for title,asy,w,r,g in DEEP: lf+=[f'### {title}',f'- Asymmetrien: '+'; '.join(f'{l}: {x} stärker als {y}' for l,x,y in asy),f'- Bedürfnisse: {w}',f'- Reibung: {r}',f'- Unausgesprochenes: {g}','']
 lf+=['## Verbindende Nebenfiguren','']+[f'- {n} ({", ".join(ps)}): {d}' for n,ps,d in SIDE]
 (OUT.parent/'Lesefassung_Beziehungsnetz.md').write_text('---\ndokumentart: abgeleitet\n---\n' + '\n'.join(lf),encoding='utf-8')
 assert len(EDGES)==28 and len({frozenset(e[:2]) for e in EDGES})==28
 import xml.etree.ElementTree as ET
 for data in diagrams.values():ET.fromstring(data)
 print(f'Beziehungsnetz: {len(diagrams)} SVG' + (f', VERALTET ({len(VERALTET)})' if VERALTET else ', aktuell') + '.')
if __name__=='__main__':main()
