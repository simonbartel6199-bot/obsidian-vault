# ST-44 Rennstrecke · Plan-Skript. Aufruf im Ordner Plaene/Rennstrecke/Skripte: python3 d06.py (braucht lib.py und ../../Stadtplan_Skript.py); schreibt SVG und PNG in denselben Ordner.
# D06 Strecke: Rundenplan 1 : 5000 aus der Karte (Norden oben) mit Kurven, Posten, Brücken, Bögen, Tunneln, Bergestationen, Lager, Eisbahn und Sanitärhäusern;
# Regelbauten: Streckenposten 1 : 50, Bogen mit Treppentürmen 1 : 100 (Ansicht), Tunnelportal 1 : 100 (Ansicht), Bergestation und Lager W 1 : 200,
# Sanitärhaus 1 : 100, Querschnitt des Auslaufs einer Kurve 1 : 200.
import re, json
from lib import *
from matplotlib.patches import Rectangle as Rct, PathPatch, Arc
from matplotlib.path import Path as MPath
W,H=128,84
S=Sheet(W,H,'ST-44 Rennstrecke · D06 Strecke mit Posten, Brücken und Tunneln')
CREME='#f3ecd8'; ELF='#e6dcc0'; GRUEN='#2f5d46'; ROT='#b3202a'; MESS='#b8913a'; ASPH='#55565a'; TERR='#ebe5d6'; KLIN='#e8eef0'; KIES='#d9cfb4'
def head(x,y,t,sub=None):
    S.txt(x,y,t,11,ha='left',bold=True)
    if sub: S.txt(x,y-0.9,sub,7,C['t2'],ha='left')
def lab(x,y,t,s=8): S.txt(x,y,t,s,bold=True)
def sub(x,y,t,s=6): S.txt(x,y,t,s,C['t2'])
def iw(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.3,z=5)
def box(x,y,w,h,t=0.25,fill=TERR): S.rect(x,y,w,h,fill,z=1); iw(x,y,w,t); iw(x,y+h-t,w,t); iw(x,y,t,h); iw(x+w-t,y,t,h)
def bar(x,y,f,l,m):
    for k in range(5): S.ax.add_patch(Rct((x+k*f,y),f,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
    S.txt(x,y+0.6,'0',6,ha='left'); S.txt(x+5*f,y+0.6,l,6); S.txt(x+5*f+0.8,y+0.1,m,6,ha='left')

# ---------------------------------------------------------------- Rundenplan 1 : 5000
src=open('../../Stadtplan_Skript.py').read()
RG=json.loads(re.search(r"_RG = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
IN=json.loads(re.search(r"_IN = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
OX,OY,F=4,36,0.02; X0,X1,Y0,Y1=14650,16700,12850,14850
def mp(p): p=np.atleast_2d(p); return [(OX+F*(x-X0),OY+F*(Y1-y)) for x,y in p]
S.rect(OX,OY,F*(X1-X0),F*(Y1-Y0),'#e3e8d5',lw=0.8,z=1)
for g in RG['G']+IN['G']:
    k=g[1]; c=None
    if 'Fahrerlager,' in k: c='#d9d6cc'
    elif 'Campingplatz' in k or 'Parkwiese' in k: c='#d3d6c0'
    elif any(s in k for s in ('Boxengebäude','Rennleitung','Clubhaus','Hotel','Tribüne','Abnahme','Sanitätszentrum','Hospitality','Eingangstor')): c=CREME
    elif 'Kiesbett' in k: c=KIES
    elif 'Streckenposten' in k: c=ROT
    elif 'Bergestation' in k: c='#8a6d3b'
    elif 'Lager' in k: c='#8a6d3b'
    elif 'Sanitärhaus' in k: c='#4a7aa0'
    elif 'Bogen' in k or 'Fußgängerbrücke' in k or 'Treppenturm' in k: c=MESS
    elif 'Tunnel' in k: c=ROT
    if c:
        pa=Polygon(mp(g[5]),closed=True,fc=c,ec=C['kontur'],lw=0.15,zorder=3); S.ax.add_patch(pa); pa.set_clip_path(Rct((OX,OY),F*(X1-X0),F*(Y1-Y0),transform=S.ax.transData))
vo,vi=mp(np.array(RG['TRACK'][0])),mp(np.array(RG['TRACK'][1]))[::-1]
S.ax.add_patch(PathPatch(MPath(vo+[vo[0]]+vi+[vi[0]],[1]+[2]*(len(vo)-1)+[79]+[1]+[2]*(len(vi)-1)+[79]),fc=ASPH,ec='none',zorder=2))
for e in RG['EIS']:
    P=np.array(mp(np.array(e))); S.ax.plot(np.r_[P[:,0],P[:1,0]],np.r_[P[:,1],P[:1,1]],color='#7fb3d5',lw=0.8,zorder=3)
for n,p in RG['KP'].items(): q=mp(p)[0]; S.txt(q[0],q[1],n,7,bold=True)
for g in IN['G']:
    if 'Streckenposten' in g[1]:
        nm=g[1].split(':')[0].replace('ST-44 Streckenposten ',''); q=mp(np.array(g[5]).mean(0))[0]; S.txt(q[0]+0.6,q[1]+0.3,nm,4,C['rot'],ha='left')
S.at(0,0); head(OX,OY+F*(Y1-Y0)+1.6,'Rundenplan · 1 : 5000','aus der Karte; Norden oben; rot: Posten und Tunnel, Messing: Brücken und Bögen, braun: Bergestationen und Lager, blau: Sanitärhäuser und Eisbahn')
bar(OX,OY-1.3,1.0,'250 m','1 : 5000'); S.north(OX+F*(X1-X0)-2,OY+F*(Y1-Y0)-4,90)

# ---------------------------------------------------------------- Streckenposten 1 : 50
def posten(ox,oy):
    S.at(ox,oy)
    S.feld('Erdgeschoss',1,gebaeude='Streckenposten'); S.raum('Hütte',0.2,3.8,0.2,2.8)   # Räume nach dem Bauwerksbuch
    S.rect(-1,-3.2,8,0.25,'#999',z=3); S.rect(-1,-3.6,8,0.25,'#999',z=3); sub(3,-4.4,'Leitplanke doppelt, Fangzaun')
    S.rect(-0.5,-2.6,7,2.4,'#ddd3bd',z=1); sub(3,-1.4,'Plattform, überdacht, Lichtpaneel nach FIA')
    S.rect(5.6,-2.4,0.9,0.7,ROT,z=4)
    box(0,0,4,3,0.2); S.window(0.3,0,3.4,0.2); S.door(3.8,3.0,0.9,180,1) if False else S.rect(2.6,2.8,1.0,0.2,C['papier'],ec='none',z=6)
    S.rect(0.3,0.3,0.5,2.4,'#8a6d3b',z=4); sub(0.55,1.5,'Flaggen',4)
    S.rect(1.1,0.3,2.4,0.6,'#8a6d3b',z=4); sub(2.3,1.2,'Bank, Funk',5)
    S.circ(3.5,2.4,0.2,ROT); sub(3.0,2.0,'Löscher',4)
    sub(2,3.8,'Hütte 4 × 3 m, Heizung, Dach mit gestufter Attika')
    S.rect(1.0,4.7,2.0,0.25,'#cbbfa2',z=2); sub(2,5.6,'Serviceweg 4 m')
# ---------------------------------------------------------------- Bogen mit Treppentürmen, Ansicht 1 : 100
def bogen(ox,oy):
    S.at(ox,oy); f=0.5
    S.rect(-6*f,0,36*f,0.1,ASPH,z=2)
    for x in (-5,24): S.rect(x*f,0,5*f,14*f,ELF,z=3); S.rect((x+1)*f,14*f,3*f,1.2*f,ELF,z=3)
    S.ax.add_patch(Arc(((12)*f+S.ox,5.5*f+S.oy),24*f,8*f,theta1=0,theta2=180,color='#555',lw=2.0,zorder=4))
    S.rect(0,5.5*f,24*f,1.2*f,MESS,z=4); S.rect(0,6.7*f,24*f,1.0*f,'#333',z=4); sub(12*f,6.1*f,'Werbefläche, Messingrahmen',4)
    S.rect(1*f,0,22*f,0.1,'#fff',z=3); sub(12*f,-1.0,'Strecke 12 m, lichte Höhe 5,5 m',5)
    sub(12*f,8.8,'Spannweite ca. 24 m, Steg 3 m',5)
# ---------------------------------------------------------------- Tunnelportal, Ansicht 1 : 100
def portal(ox,oy):
    S.at(ox,oy); f=0.5
    S.rect(-2*f,0,14*f,14*f*0.5/0.5*0.5*2,'#d8cdb3',z=2) if False else S.rect(-2*f,0,14*f,7*f*2,'#d8cdb3',z=2)
    for k in range(3): S.rect((-2+k*0.6)*f,(k*0.6)*f,(14-k*1.2)*f,(14-k*0.6)*f,'none',z=3,lw=0.5)
    S.rect(0,0,10*f,4.5*f,'#333',z=4); sub(5*f,2.2*f,'10 × 4,5 m',4)
    S.rect(1*f,8.5*f,8*f,1.6*f,ROT,z=4); S.txt(5*f,9.3*f,'FAHRERLAGER',5,c=MESS,bold=True)
    sub(5*f,-1.0,'Portal 10 × 14 m, Travertin, gestufte Rahmung',5)
# ---------------------------------------------------------------- Bergestation und Lager W 1 : 200
def berg(ox,oy):
    S.at(ox,oy); f=0.25
    S.rect(0,0,32*f,16*f,'#d9cfb4',z=1); [S.rect((2+k*10)*f,4*f,7*f,3*f,c,z=3) for k,c in enumerate(('#c84','#777','#444'))]
    sub(16*f,-1.0,'Bergestation 32 × 16 m: Abschlepp-, Kran-, Streckenfahrzeug',5)
def lager(ox,oy):
    S.at(ox,oy); f=0.25
    S.feld('Erdgeschoss',f,gebaeude='Lager W'); S.raum('Halle',10.15,69.85,10.15,39.85)
    S.rect(0,0,80*f,100*f,'#d9d3c3',z=1); sub(40*f,95*f,'Freilager 80 × 100 m',5)
    for k in range(6): S.rect((5+k*12)*f,70*f,8*f,15*f,'#333',z=3)
    sub(40*f,66*f,'Reifenstapel, Leitplanken, Barrieren, Kies',5)
    box(10*f,10*f,60*f,30*f,0.15,fill='#e9e4d6')
    lab(25*f,30*f,'Werkstatt',6); lab(55*f,30*f,'Streckenfahrzeuge',6)
    for k in range(5): S.rect((40+k*5.5)*f,14*f,4*f,8*f,'#888',z=3)
    S.rect(14*f,14*f,10*f,6*f,'#5577aa',z=3); sub(19*f,12.5*f,'Schneepflug, Walzen, Eisgerät',4)
    sub(40*f,7*f,'Halle 60 × 30 m, Tonnendach',5)
# ---------------------------------------------------------------- Sanitärhaus 1 : 100
def sanit(ox,oy):
    S.at(ox,oy); f=0.5; box(0,0,20*f,10*f,0.15)
    S.feld('Erdgeschoss',f,gebaeude='Sanitärhaus Q'); S.raum_poly('Damen',[(0.3,0.3),(10,0.3),(10,5.1),(7.5,5.1),(7.5,9.7),(0.3,9.7)]); S.raum_poly('Herren',[(10.24,0.3),(19.7,0.3),(19.7,9.7),(12.62,9.7),(12.62,5.1),(10.24,5.1)]); S.raum('Spülküche',7.62,12.5,5.2,9.7)
    iw(10*f,0.15,0.12,5.1*f-0.15); iw(0.15,5*f,5.2*f,0.1); iw(14.5*f,5*f,5.35*f,0.1)   # Mittelwand nur bis zur Spülküche (25.12.2026)
    iw(7.5*f,5.1*f,0.12,4.6*f); iw(12.5*f,5.1*f,0.12,4.6*f); iw(7.5*f,5.1*f,5*f,0.1)          # Spülküche 5 × 4,6 m in der Mitte
    S.rect(7.8*f,5.4*f,0.8*f,3.8*f,'#c8cdd0',z=4); sub(10*f,7.0*f,'Spülküche',5); S.rect(9.5*f,10*f-0.15,1.0*f,0.15,C['papier'],ec='none',z=6); S.door(9.5*f,10*f-0.15,1.0*f,0,-1)
    for k in range(6): S.rect((0.5+k*1.5)*f,0.3*f,1.2*f,1.4*f,KLIN,z=4); S.rect((10.5+k*1.5)*f,0.3*f,1.2*f,1.4*f,KLIN,z=4)
    for k in range(4): S.rect((0.5+k*1.6)*f,8.2*f,1.4*f,1.5*f,'#9cc6d6',z=4); S.rect((12.8+k*1.6)*f,8.2*f,1.4*f,1.5*f,'#9cc6d6',z=4)
    sub(5*f,4*f,'Damen',5); sub(15*f,4*f,'Herren',5); sub(10*f,-1.0,'Sanitärhaus 20 × 10 m, WC, Duschen, Spülküche',5)
# ---------------------------------------------------------------- Querschnitt Auslauf 1 : 200 (Kurve 1)
def auslauf(ox,oy):
    S.at(ox,oy); f=0.25
    S.rect(0,0,12*f,0.4,ASPH,z=3); sub(6*f,-0.9,'Strecke 12 m',5)
    S.rect(12*f,0,1.5*f,0.4,'#fff',z=4); S.rect(12*f,0,0.75*f,0.4,ROT,z=5)
    S.rect(13.5*f,0,3*f,0.3,C['gruen'],z=3); S.rect(16.5*f,0,50*f,0.5,KIES,z=3); S.rect(66.5*f,0,5*f,0.3,C['gruen'],z=3)
    S.rect(71.5*f,0,3*f,1.2*f,'#222',z=4); S.rect(74.5*f,0,0.4*f,1.0*f,'#999',z=4); S.line([(74.7*f,1.0*f),(74.7*f,4.5*f)],c=C['t2'],ls='--',lw=0.6)
    S.rect(75*f,0,4*f,0.2,'#cbbfa2',z=3)
    for x,t in ((15,'Gras 3 m'),(41.5,'Kiesbett ca. 50 m'),(69,'Gras 5 m'),(73,'Reifen'),(77,'Serviceweg')): sub(x*f,1.6,t,5)
S.at(0,0)
S.at(0,0); head(50,80.5,'Streckenposten · 1 : 50','18 Posten, je ca. 320 m'); posten(52,70)
S.at(0,0); head(66,80.5,'Bogen über der Strecke · Ansicht 1 : 100','3 Bögen'); bogen(70,68)
S.at(0,0); head(92,80.5,'Tunnelportal · Ansicht 1 : 100','Tunnel T und T2'); portal(95,68)
S.at(0,0); head(50,58.5,'Bergestation · 1 : 200','5 Stationen'); berg(51,53)
S.at(0,0); head(66,58.5,'Lager W · 1 : 200'); lager(66,30)
S.at(0,0); head(92,58.5,'Sanitärhaus Q · 1 : 100','6 auf dem Campingplatz'); sanit(93,50)
S.at(0,0); head(92,44.5,'Auslauf einer Kurve · 1 : 200','Kurve 1, außen'); auslauf(92,38)
S.at(0,0); bar(52,26,1.25,'25 m','1 : 200'); bar(80,26,2.5,'25 m','1 : 100'); S.scale(52,22)
S.ax.set_ylim(19,H); S.fig.set_size_inches(W*0.3,(H-19)*0.3)
S.save('Rennstrecke_Detail_06_Strecke','ST-44 Rennstrecke · D06 Strecke · Rundenplan 1:5000, Posten 1:50 (1 m = 30 px), sonst 1:100 und 1:200')
