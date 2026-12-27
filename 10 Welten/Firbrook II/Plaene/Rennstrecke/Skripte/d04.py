# ST-44 Rennstrecke · Plan-Skript. Aufruf im Ordner Plaene/Rennstrecke/Skripte: python3 d04.py (braucht lib.py und ../../Stadtplan_Skript.py); schreibt SVG und PNG in denselben Ordner.
# D04 Fahrerlager: Übersicht 1 : 1000 aus der Karte (Norden oben), eingerichteter Hospitality-Pavillon P1 EG und OG 1 : 50,
# leerer Pavillon 1 : 100, Sanitätszentrum D 1 : 50, Abnahmehalle P6 mit Parc fermé 1 : 100, Fan-Pavillons am Besucherplatz P5 1 : 100.
import re, json
from lib import *
from matplotlib.patches import Rectangle as Rct, Arc
W,H=140,96
S=Sheet(W,H,'ST-44 Rennstrecke · D04 Fahrerlager')
CREME='#f3ecd8'; ELF='#e6dcc0'; GRUEN='#2f5d46'; ROT='#b3202a'; MESS='#b8913a'; TERR='#ebe5d6'; NUSS='#7a4a2a'; LEDER='#3d6b4f'; KLIN='#e8eef0'
def head(x,y,t,sub=None):
    S.txt(x,y,t,11,ha='left',bold=True)
    if sub: S.txt(x,y-0.9,sub,7,C['t2'],ha='left')
def lab(x,y,t,s=8): S.txt(x,y,t,s,bold=True)
def sub(x,y,t,s=6): S.txt(x,y,t,s,C['t2'])
def iw(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.3,z=5)
def box(x,y,w,h,t=0.3,fill=TERR): S.rect(x,y,w,h,fill,z=1); iw(x,y,w,t); iw(x,y+h-t,w,t); iw(x,y,t,h); iw(x+w-t,y,t,h)
def bar(x,y,f,l,m):
    for k in range(5): S.ax.add_patch(Rct((x+k*f,y),f,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
    S.txt(x,y+0.6,'0',6,ha='left'); S.txt(x+5*f,y+0.6,l,6); S.txt(x+5*f+1,y+0.1,m,6,ha='left')

# ---------------------------------------------------------------- Übersicht 1 : 1000, Norden oben
src=open('../../Stadtplan_Skript.py').read()
RG=json.loads(re.search(r"_RG = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
IN=json.loads(re.search(r"_IN = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
OX,OY,F=4,52,0.05; X0,X1,Y0,Y1=14780,15380,13500,14230
def mp(p): p=np.atleast_2d(p); return [(OX+F*(x-X0),OY+F*(Y1-y)) for x,y in p]
clip=Rct((OX,OY),F*(X1-X0),F*(Y1-Y0),transform=S.ax.transData)
def mpoly(p,fc,lw=0.3,z=3):
    pa=Polygon(mp(p),closed=True,fc=fc,ec=C['kontur'],lw=lw,zorder=z); S.ax.add_patch(pa); pa.set_clip_path(clip)
S.rect(OX,OY,F*(X1-X0),F*(Y1-Y0),'#dfe6cf',lw=0.8,z=1)
for g in RG['G']+IN['G']:
    k=g[1]
    if 'Fahrerlager,' in k: mpoly(g[5],'#d9d6cc',z=2)
    elif 'Hospitality' in k: mpoly(g[5],CREME,z=4)
    elif any(s in k for s in ('Abnahme','Sanitätszentrum','Parc')): mpoly(g[5],ELF,z=4)
    elif 'Hubschrauber' in k: mpoly(g[5],'#b9c7a4',z=4)
    elif 'Zelt' in k: mpoly(g[5],'#f7f3e6',z=4)
    elif 'Truck' in k: mpoly(g[5],'#9a9a9a',z=4,lw=0.15)
    elif any(s in k for s in ('Boxengebäude','Rennleitung')): mpoly(g[5],CREME,z=4)
    elif 'Tribüne' in k: mpoly(g[5],'#c9c1a8',z=4)
    elif 'Tunnel' in k: mpoly(g[5],ROT,z=5)
for t in (RG['TRACK'][0],RG['TRACK'][1]):
    P=np.array(mp(np.array(t))); l,=S.ax.plot(P[:,0],P[:,1],color=C['kontur'],lw=0.6,zorder=3); l.set_clip_path(clip)
def mt(x,y,t,s=6,c=None): q=mp((x,y))[0]; S.txt(q[0],q[1],t,s,c)
for x,y,t in ((15060,13525,'P5 Besucherplatz'),(15030,13660,'P1 Hospitality'),(15020,13870,'P3 Rahmenserien'),(15240,14080,'P4 LKW'),(15190,13895,'P6 Abnahme'),(15215,13990,'D Sanitätszentrum'),(15150,13875,'Parc fermé'),(15330,13815,'Hubschrauber'),(15120,14050,'P1 neu'),(15160,13700,'Boxen A'),(15285,13870,'Tunnel T')): mt(x,y,t,6,C['kontur'] if 'neu' not in t else ROT)
head(OX,OY+F*(Y1-Y0)+1.6,'Übersicht 1 : 1000','aus der Karte (Plaene/Stadtplan_Skript.py, ST-44); Norden oben')
bar(OX,OY-1.3,1.0,'100 m','1 : 1000')
S.north(OX+F*(X1-X0)-2,OY+F*(Y1-Y0)-5,90)

# ---------------------------------------------------------------- Hospitality-Pavillon, eingerichtet, 1 : 50 (15 × 22 m)
def pav_eg(ox,oy):
    S.at(ox,oy); box(0,0,15,22)
    S.feld('Erdgeschoss',1,gebaeude='Hospitality-Pavillon P1')   # Räume nach dem Bauwerksbuch
    S.raum('Küche',0.3,9,0.3,6); S.raum('WC',13,14.4,0.6,2.8); S.raum('Gastraum',0.3,14.7,6.2,21.7)
    S.window(0.3,21.7,14.4,0.3); S.window(0,6,10,0.3,horiz=False); S.window(14.7,6,10,0.3,horiz=False)
    iw(0.3,6,14.4,0.2); iw(9,0.3,0.2,5.7)
    S.stairs(10,0.6,1.2,4.4,14,horiz=False); S.stairs(11.5,0.6,1.2,4.4,13,horiz=False,arrow=False); sub(12.2,5.4,'Treppe')
    S.rect(13,0.6,1.4,2.2,KLIN,z=4); sub(13.7,3.2,'WC')
    lab(4.5,3.8,'Küche',7); sub(4.5,3.0,'modern'); S.rect(0.6,0.6,8,1.2,'#c8cdd0',z=4)
    S.rect(1,7,12.5,0.9,NUSS,z=4); S.rect(1,7.85,12.5,0.12,MESS,z=5); sub(7,8.6,'Theke aus Nussbaum')
    for r in range(3):
        for c in range(3): S.circ(2.8+c*4.5,11+r*3.4,0.8,'#222'); [S.circ(2.8+c*4.5+1.2*math.cos(a),11+r*3.4+1.2*math.sin(a),0.25,LEDER) for a in np.linspace(0,2*np.pi,5)[:-1]]
    lab(7.5,20.2,'Gastraum'); sub(7.5,19.4,'ca. 80 Gäste')
    S.door(6.5,21.7,2.0,-90,1); sub(7.5,23.0,'zur Hauptstraße, Vordach')
    S.door(9.2,0.3,1.0,90,1)
def pav_og(ox,oy):
    S.at(ox,oy); box(0,0,15,22)
    S.feld('Obergeschoss',1,gebaeude='Hospitality-Pavillon P1')
    S.raum('Besprechung',0.3,9,0.3,6); S.raum('WC',13,14.4,0.6,2.8); S.raum('Lounge',0.3,14.7,6.2,21.7)
    S.window(0.3,21.7,14.4,0.3); S.window(0,6,10,0.3,horiz=False); S.window(14.7,6,10,0.3,horiz=False)
    iw(0.3,6,14.4,0.2); iw(9,0.3,0.2,5.7)
    S.stairs(10,0.6,1.2,4.4,14,horiz=False,arrow=False); S.stairs(11.5,0.6,1.2,4.4,13,horiz=False); S.rect(13,0.6,1.4,2.2,KLIN,z=4); sub(13.7,3.2,'WC')   # 25.12.2026
    lab(4.5,3.4,'Besprechung',7); S.rect(1.5,1.5,6,1.4,NUSS,z=4)
    for k in range(2): S.rect(1.5+k*6,9,4.5,1.8,LEDER,z=4)
    lab(7.5,15,'Lounge'); sub(7.5,14.2,'Sofas, Bildschirme mit Zeiten')
    S.rect(1,18.5,13,0.6,NUSS,z=4); sub(7.5,19.6,'Bar')
    sub(7.5,23.0,'Treppe weiter zur Dachterrasse')
def pav_leer(ox,oy):
    S.at(ox,oy); f=0.5; box(0,0,15*f,22*f,0.15,fill='#efeadc')
    S.rect(10*f,0.3*f,4.4*f,5*f,'#ddd',z=4); sub(12.2*f,2.8*f,'Treppe, WC',5)
    for k in range(4): S.circ((2+k*3.5)*f,1.2*f,0.15,ROT)
    sub(7.5*f,12*f,'leer: Strom, Wasser,',6); sub(7.5*f,11*f,'Abwasser, Daten',6)
    sub(7.5*f,-1.2,'Team baut selbst aus',6)
# ---------------------------------------------------------------- Sanitätszentrum D 1 : 50 (36 × 26 m)
def med(ox,oy):
    S.at(ox,oy); box(0,0,36,26,0.35)
    S.feld('Erdgeschoss',1,gebaeude='Sanitätszentrum D')   # Räume nach dem Bauwerksbuch
    S.raum('Reanimation 1',0.35,12,0.35,13); S.raum('Röntgen',12,24,0.35,10); S.raum('Flur',13,23,10,12.8); S.raum('Reanimation 2',24,35.65,0.35,13)
    S.raum('Behandlung',0.35,12,13.2,25.65); S.raum('Verbrennungen',12,20,13.2,25.65); S.raum('Ärzte',20,28,13.2,25.65); S.raum('Lager',28,35.65,13.2,25.65)
    iw(0.35,13,35.3,0.2); iw(12,0.35,0.2,12.65); iw(24,0.35,0.2,12.65); iw(12,13.2,0.2,12.45); iw(20,13.2,0.2,12.45); iw(28,13.2,0.2,12.45)
    S.rect(13,10.0,10,2.8,'#efe8d6',z=2); sub(18,11.4,'Flur')
    lab(6,8,'Reanimation 1'); lab(30,8,'Reanimation 2')
    for x in (6,30): S.rect(x-1,3,2,4,KLIN,z=4); S.rect(x-3,1,1.2,1.2,'#999',z=4); S.rect(x+1.8,1,1.2,1.2,'#999',z=4)
    lab(18,7,'Röntgen'); S.rect(16,3,4,2,'#bbb',z=4)
    S.door(12,9,1.6,0,-1); S.door(24,9,1.6,180,1); S.door(18,13,1.2,-90,1)
    lab(6,20,'Behandlung'); sub(6,19.2,'4 Plätze'); [S.rect(1+k*2.6,22,1.4,2.8,KLIN,z=4) for k in range(4)]
    lab(16,20,'Verbrennungen',7); S.rect(15,22.5,2,2.4,KLIN,z=4)
    lab(24,20,'Ärzte',7); sub(24,19.2,'Funk, Akten')
    lab(32,20,'Lager',7); sub(32,19.2,'Geräte, unreiner Raum')
    S.door(12,15,1.2,180,1); S.door(20,15,1.2,0,-1); S.door(28,15,1.2,0,-1)
    gap=lambda x,y,w,h: S.rect(x,y,w,h,C['papier'],ec='none',z=6)
    gap(16,-0.0,4,0.35); S.door(16,0.35,2,-90,1); S.door(20,0.35,2,-90,-1); sub(18,-1.2,'Einfahrt Rettungswagen, Vordach, getrennt vom Publikum')
    S.rect(-6,-5,6,4,'#ddd',z=1); sub(-3,-3,'Stellplätze')
    sub(18,27.2,'Zaun und Sichtschutz rings; zum Hubschrauber durch den Tunnel T')
# ---------------------------------------------------------------- Abnahmehalle P6 mit Parc fermé 1 : 100
def abn(ox,oy):
    S.at(ox,oy); f=0.5
    S.feld('Halle',f,gebaeude='Abnahmehalle P6'); S.raum('Büro der Kommissare und Raum für Proben',36,48,2,11)
    box(0,0,50*f,30*f,0.2,fill='#e9e4d6')
    for x in np.arange(5,50,5): S.line([(x*f,0.2),(x*f,30*f-0.2)],c='#cfc6b2',lw=0.4,z=2)
    for k in range(4): S.rect((3+k*11)*f,16*f,8*f,5*f,'#bfc4c6',z=3); sub((7+k*11)*f,18.5*f,'Prüfplatz %d'%(k+1),5)
    S.rect(3*f,4*f,10*f,6*f,'#9aa3a8',z=3); sub(8*f,7*f,'Waage',5)
    box(36*f,2*f,12*f,9*f,0.12,fill='#efe8d6'); sub(42*f,7.5*f,'Kommissare',5); sub(42*f,5.5*f,'Proben',5)
    sub(25*f,27*f,'Tonnendach, Oberlichter',5)
    S.rect(15*f,0,8*f,0.25,C['papier'],ec='none',z=6); S.rect(30*f,30*f-0.25,8*f,0.25,C['papier'],ec='none',z=6)
    S.rect(0,32*f,24*f,26*f,'#dcd6c8',z=1)
    for r in range(3):
        for c in range(6): S.rect((1.5+c*3.7)*f,(34+r*8)*f,2.2*f,5*f,'#9a9a9a',z=3)
    sub(12*f,57*f,'Parc fermé 24 × 26 m, Gitterzaun',5)
# ---------------------------------------------------------------- Fan-Pavillons am Besucherplatz 1 : 100
def fan(ox,oy):
    S.at(ox,oy); f=0.5
    S.feld('Erdgeschoss',f,-18,gebaeude='Fan-Pavillon mit Café'); S.raum('Café',0.15,14.85,0.15,21.85)   # zweiter Pavillon, bei x 18 gezeichnet
    box(0,0,15*f,22*f,0.15); S.rect(1*f,16*f,13*f,5*f,NUSS,z=3); sub(7.5*f,18.5*f,'Bühne',5)
    for r in range(5):
        for c in range(6): S.rect((1.5+c*2)*f,(3+r*2.2)*f,0.8*f,0.8*f,GRUEN,z=3)
    sub(7.5*f,-1.2,'Fahrerpräsentation, Autogramme',6)
    box(18*f,0,15*f,22*f,0.15); S.rect(19*f,18*f,8*f,1.2*f,NUSS,z=3); sub(25.5*f,20*f,'Theke',5)
    for r in range(3):
        for c in range(3): S.circ((21+c*4)*f,(5+r*4)*f,0.5,'#222')
    S.window(18*f,0,15*f,0.2); sub(25.5*f,-1.2,'Café, Blick auf die Boxen',6)
S.at(0,0); head(42,92.5,'Hospitality-Pavillon P1 · eingerichtet · EG 0–4 m · 1 : 50','5 von 13 Pavillons; 15 × 22 m, 8 m hoch'); pav_eg(42,67)
S.at(0,0); head(60,92.5,'OG 4–8 m','Dachterrasse darüber'); pav_og(60,67)
S.at(0,0); head(78,92.5,'Pavillon P1 · leer · 1 : 100','8 von 13 Pavillons'); pav_leer(79,78)
S.at(0,0); head(78,72.5,'Fan-Pavillons am Besucherplatz P5 · 1 : 100'); fan(79,58)
S.at(0,0); head(4,45.5,'Sanitätszentrum D · 1 : 50','36 × 26 m, 7 m; zwei Reanimationsplätze'); med(10,12)
S.at(0,0); head(52,45.5,'Abnahmehalle P6 · 1 : 100','50 × 30 m, 10 m, mit Parc fermé'); abn(53,13)
S.at(0,0); bar(53,9.5,1.0,'10 m','1 : 100'); S.scale(10,6)
S.at(0,0); S.txt(84,40,'Mitgebrachte Hospitality-Bauten der Teams',8,ha='left',bold=True)
S.txt(84,39,'(Motorhomes, Zeltbauten) stehen ohne feste Ordnung',7,C['t2'],ha='left')
S.txt(84,38.2,'überall im Fahrerlager; Anschlusssäulen für Strom,',7,C['t2'],ha='left')
S.txt(84,37.4,'Wasser und Abwasser alle ca. 40 m.',7,C['t2'],ha='left')
S.save('Rennstrecke_Detail_04_Fahrerlager','ST-44 Rennstrecke · D04 Fahrerlager · Übersicht 1:1000, Pavillon und Sanitätszentrum 1:50 (1 m = 30 px), sonst 1:100')
