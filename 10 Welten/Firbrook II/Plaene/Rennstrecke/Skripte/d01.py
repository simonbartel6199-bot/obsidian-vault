# ST-44 Rennstrecke · Plan-Skript. Aufruf im Ordner Plaene/Rennstrecke/Skripte: python3 d01.py (braucht lib.py und ../../Stadtplan_Skript.py); schreibt SVG und PNG in denselben Ordner.
# D01 Start und Ziel: Übersicht 1 : 500 aus der Karte, Querschnitt Boxen–Strecke–Haupttribüne 1 : 200,
# Regelachse der Boxen (Team-Einheit Boxen 20 und 21 mit Treppenhaus) in EG, OG und Terrasse 1 : 50,
# Rennleitung mit Zielturm B in allen Ebenen 1 : 50.
# Ausrichtung aller Felder gleich: Achse der Start-Ziel-Geraden waagerecht, Nordende (Box 1) links, Strecke oben, Fahrerlager unten.
# Abweichende Maßstäbe (Übersicht, Querschnitt) stehen am Feld und hier im Kommentar (Leitfaden Pläne, Abschnitt 11).
import re, json
from lib import *
from matplotlib.patches import Rectangle as Rct
W,H=104,72
S=Sheet(W,H,'ST-44 Rennstrecke · D01 Start und Ziel · Boxen, Rennleitung und Zielturm')
CREME='#f3ecd8'; ELF='#e6dcc0'; GRUEN='#2f5d46'; ROT='#b3202a'; MESS='#b8913a'; ASPH='#55565a'; GLAS='#cfe3e8'; TERR='#e9e3d3'
def lab(x,y,t,s=8,**k): S.txt(x,y,t,s,**k)
def head(x,y,t,sub=None):
    S.txt(x,y,t,11,ha='left',bold=True)
    if sub: S.txt(x,y-0.9,sub,7,C['t2'],ha='left')
def wallbox(x,y,w,h,t=0.3):          # Außenwände eines Rechtecks
    S.wall(x,y,w,t); S.wall(x,y+h-t,w,t); S.wall(x,y,t,h); S.wall(x+w-t,y,t,h)
def gap(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=6)

# ---------------------------------------------------------------- Übersicht 1 : 500 (Faktor 0,1)
src=open('../../Stadtplan_Skript.py').read()
RG=json.loads(re.search(r"_RG = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
IN=json.loads(re.search(r"_IN = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
O=np.array([15086.9,13587.6]); A=np.array([15101.0,13625.6])            # Fahrerlagerseite des ersten Boxenabschnitts
uM=(A-O)/np.hypot(*(A-O)); u=np.array([uM[0],-uM[1]]); v=np.array([-u[1],u[0]])   # mathematisch: x nach SSO, y nach ONO (Strecke)
def T(p): p=np.atleast_2d(p); q=np.c_[p[:,0]-O[0],-(p[:,1]-O[1])]; return np.c_[q@u,q@v]
OX,OY,F=4,53,0.1; X0,X1,Y0,Y1=-30,320,-60,80
def mp(p): q=T(p); return [(OX+F*(a-X0),OY+F*(b-Y0)) for a,b in q]
clip=Rct((OX,OY),F*(X1-X0),F*(Y1-Y0),transform=S.ax.transData)
def mpoly(p,fc,ec=None,lw=0.4,z=3,a=1):
    pa=Polygon(mp(p),closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z,alpha=a); S.ax.add_patch(pa); pa.set_clip_path(clip)
S.rect(OX,OY,F*(X1-X0),F*(Y1-Y0),'#dfe6cf',lw=0.8,z=1)
o,i=np.array(RG['TRACK'][0]),np.array(RG['TRACK'][1])
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
vo,vi=mp(o),mp(i)[::-1]
pth=MPath(vo+[vo[0]]+vi+[vi[0]],[1]+[2]*(len(vo)-1)+[79]+[1]+[2]*(len(vi)-1)+[79])
pa=PathPatch(pth,fc=ASPH,ec='none',zorder=2); S.ax.add_patch(pa); pa.set_clip_path(clip)
for g in RG['G']+IN['G']:
    k=g[1]
    if 'Boxengasse' in k: mpoly(g[5],'#6b6c70',ec='none',z=2)
    elif 'Boxengebäude' in k: mpoly(g[5],CREME,z=4)
    elif 'Rennleitung' in k: mpoly(g[5],ELF,z=5,lw=0.8)
    elif 'Haupttribüne' in k: mpoly(g[5],'#c9c1a8',z=4)
    elif 'Truck' in k: mpoly(g[5],'#9a9a9a',z=4,lw=0.2)
    elif 'Startbrücke' in k: mpoly(g[5],MESS,z=6)
    elif any(s in k for s in ('Safety','Medical','Bogen über der Boxenausfahrt','Streckenposten MP0.5','Tunnel T ins')): mpoly(g[5],ROT,z=6,lw=0.3)
for l in RG['L']:
    if 'Ziellinie' in l[2]:
        P=mp(np.array(l[3])); S.ax.plot([P[0][0],P[1][0]],[P[0][1],P[1][1]],color='white',lw=2.2,zorder=6)
for n,(x,y,t) in enumerate([(0,-4,'Box 1'),(84,-7,'Rennleitung mit Zielturm B'),(287,-4,'Box 40'),(150,23,'Boxengasse'),(150,48,'Start-Ziel-Gerade'),(150,72,'Haupttribüne E')]):
    q=(OX+F*(x-X0),OY+F*(y-Y0)); S.txt(q[0],q[1],t,7)
S.txt(OX+F*(-20-X0),OY+F*(-40-Y0),'Fahrerlager',7,C['t2'],ha='left')
head(OX,OY+F*(Y1-Y0)+1.6,'Übersicht 1 : 500','aus der Karte (Plaene/Stadtplan_Skript.py, ST-44); Boxenreihe mit Zielturm 294 m')
for k in range(5): S.ax.add_patch(Rct((OX+k,OY-1.2),1,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
S.txt(OX,OY-0.6,'0',7,ha='left'); S.txt(OX+5,OY-0.6,'50 m',7); S.txt(OX+6,OY-1.1,'1 : 500 · 1 m = 3 px',7,ha='left')
S.north(OX+F*(X1-X0)-3,OY+3,155)

# ---------------------------------------------------------------- Querschnitt 1 : 200 (Faktor 0,25)
QX,QY,G=44,56,0.25
def q(x,z): return (QX+G*(x+10),QY+G*z)
def qpoly(pts,fc,ec=None,lw=0.6,z=3): S.ax.add_patch(Polygon([q(*p) for p in pts],closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z))
def qline(pts,c=None,lw=0.8,ls='-',z=6): P=np.array([q(*p) for p in pts]); S.ax.plot(P[:,0],P[:,1],color=c or C['kontur'],lw=lw,ls=ls,zorder=z)
qpoly([(-10,0),(76,0),(76,-0.8),(-10,-0.8)],C['stein'],lw=0.3,z=1)
qpoly([(0,0),(15,0),(15,9.5),(0,9.5)],CREME)                       # Boxen EG + OG
qline([(0,5.5),(15,5.5)],lw=0.6); qline([(0,9.5),(15,9.5)],lw=1.0)
qpoly([(0,9.5),(0.3,9.5),(0.3,10.6),(0,10.6)],ELF)                  # Attika hinten
qpoly([(14.7,9.5),(15,9.5),(15,10.6),(14.7,10.6)],ELF)              # Brüstung vorn
qpoly([(8,11.6),(18,11.9),(18,12.0),(8,12.0)],C['holz'])            # Kragdach
qline([(8.2,9.5),(8.2,11.6)],lw=0.8)
qpoly([(15,0),(27,0),(27,0.05),(15,0.05)],'#6b6c70',z=2)            # Gasse
qpoly([(27,0),(29,0),(29,1.2),(27,1.2)],CREME)                      # Boxenmauer
qline([(28,1.2),(28,5.2)],c=C['t2'],lw=0.6,ls='--')                # Fangzaun
qpoly([(29,0),(44,0),(44,0.08),(29,0.08)],ASPH,z=2)                 # Strecke 15 m
qpoly([(44,0),(49,0),(49,0.05),(44,0.05)],C['gruen'],z=2)
qline([(49,0),(49,0.8)],lw=1.2); qline([(49,0.8),(49,4.8)],c=C['t2'],lw=0.6,ls='--')
qpoly([(27.8,6),(49.2,6),(49.2,7.4),(27.8,7.4)],MESS,z=5)           # Startbrücke, Unterkante 6 m
qpoly([(27.4,0),(28.6,0),(28.6,8.4),(27.4,8.4)],ELF,z=5); qpoly([(48.6,0),(49.8,0),(49.8,8.4),(48.6,8.4)],ELF,z=5)
pts=[(49,0),(51.5,0),(51.5,1.5)]
for r in range(24): pts+= [(51.5+r*0.8,1.5+r*0.4),(51.5+(r+1)*0.8,1.5+r*0.4)]
pts+=[(70.7,11.1),(74.7,11.1),(74.7,0)]; qpoly(pts,'#c9c1a8')
qpoly([(74.4,11.1),(74.7,11.1),(74.7,18),(74.4,18)],ELF)
qpoly([(51.0,15.2),(74.7,18.0),(74.7,18.3),(51.0,15.4)],'#b87333')     # Kragdach, Kupfer
for x,t in [(7.5,'Boxen'),(21,'Gasse'),(36.5,'Strecke 15 m'),(61,'Haupttribüne E, 24 Reihen'),(-5,'Fahrerlager')]: S.txt(*q(x,-2.2),t,7)
for z,t in [(2.7,'EG 5,5 m'),(7.5,'OG 4,0 m'),(10.4,'Terrasse 9,5 m')]: S.txt(*q(7.5,z),t,6,C['t2'])
S.txt(*q(38.5,8.4),'Startbrücke, Unterkante 6 m',6,C['t2']); S.txt(*q(62,19.6),'Dach 18 m',6,C['t2'])
head(QX,QY+7.4,'Querschnitt 1 : 200','durch Box 20, die Startbrücke und Block 3 der Haupttribüne; Blick nach Südsüdost')
for k in range(4): S.ax.add_patch(Rct((QX+k*G*5,QY-3.6),G*5,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
S.txt(QX,QY-3.0,'0',7,ha='left'); S.txt(QX+G*20,QY-3.0,'20 m',7); S.txt(QX+G*22,QY-3.5,'1 : 200',7,ha='left')

# ---------------------------------------------------------------- Regelachse der Boxen 1 : 50 (Boxen 20 und 21)
def core_eg(x0):            # Treppenhaus in Box 21 hinten: Treppe 2 Läufe, Aufzug, WC
    S.rect(x0+0.15,0.3,6.7,5.5,'#ece6d6',z=2); S.wall(x0+0.15,5.8,6.7,0.2)
    S.stairs(x0+1.5,0.4,1.25,4.05,16); S.stairs(x0+1.5,1.85,1.25,4.05,15,arrow=False); S.rect(x0+5.55,0.4,1.25,2.7,C['stein'],lw=0.5,z=6)
    S.rect(x0+0.3,3.6,1.6,1.9,'#d8d2c2',z=6); S.line([(x0+0.3,3.6),(x0+1.9,5.5)],lw=0.4); S.line([(x0+0.3,5.5),(x0+1.9,3.6)],lw=0.4)
    S.rect(x0+2.2,3.4,2.0,2.2,'#e8eef0',z=6); S.txt(x0+3.2,4.5,'WC',6)
    S.txt(x0+3.6,0.0,'Treppenhaus',6,C['t2'])
def unit_eg(ox,oy):
    S.at(ox,oy); S.rect(0,0,14,15,TERR,z=1); wallbox(0,0,14,15)
    S.feld('Erdgeschoss (Boxen 20 und 21)',1,gebaeude='Boxengebäude A')   # Räume nach dem Bauwerksbuch, x ab der Nordwand von Box 20
    S.raum('Box 20',0.3,6.875,0.3,14.7); S.raum('Box 21',7.125,13.7,6.0,14.7); S.raum('Treppenhaus',7.15,13.85,0.3,5.8); S.raum('WC',9.2,11.2,3.4,5.6)
    for x in (0,7,14): S.rect(x-0.25,15,0.5,0.35,ELF,z=6)          # Lisenen zur Gasse
    S.wall(6.875,0.3,0.25,14.4)
    for b in (0,7):
        gap(b+0.7,14.7,5.6,0.3); S.rect(b+0.7,14.85,5.6,0.08,GRUEN,ec=GRUEN,z=7)     # Falttor zur Gasse
        S.line([(b+3.5,7.5),(b+3.5,13.5)],c=MESS,lw=1.2,z=3)                        # Messingstreifen im Terrazzo
        S.rect(b+1.4,7.2,4.2,1.9,'#9aa3a8',z=4); S.txt(b+3.5,8.15,'Rennwagen',5)      # Wagen
        S.rect(b+0.35,9.8,0.7,4.5,C['holz'],z=4); S.rect(b+5.95,9.8,0.7,4.5,C['holz'],z=4)
    gap(1.25,0,4.5,0.3); S.rect(1.25,0.05,4.5,0.08,GRUEN,ec=GRUEN,z=7)                # Tor zum Fahrerlager Box 20
    core_eg(7)
    S.door(7.3,0.3,1.0,180,1); S.door(7.15,6.0,1.0,0,-1)
    S.rect(0.35,2.0,0.7,5.0,C['holz'],z=4); S.rect(5.95,2.0,0.7,5.0,'#777',z=4)
    S.txt(3.5,12.5,'Box 20',8,bold=True); S.txt(10.5,12.5,'Box 21',8,bold=True)
    S.txt(3.5,1.2,'Tor 4,5 m',6,C['t2']); S.txt(3.5,4.6,'Werkbänke, Reifenregale',6,C['t2'])
    S.txt(10.5,9.8,'Box mit Treppenhaus, 9 m tief',6,C['t2'])
    S.txt(7,15.9,'Boxengasse · Falttore 5,6 m',7,C['t2']); S.txt(7,-0.9,'Fahrerlager · Trucks am Heck',7,C['t2'])
def unit_og(ox,oy):
    S.at(ox,oy); S.rect(0,0,14,15,TERR,z=1); wallbox(0,0,14,15)
    S.feld('Obergeschoss (Team-Einheit 10)',1,gebaeude='Boxengebäude A')
    S.raum('Fahrerraum',0.3,4.5,0.3,5.8); S.raum('Dusche und WC',4.5,6.9,0.3,5.8); S.raum('Treppenhaus',7.15,13.85,0.3,5.8); S.raum('Flur',0,14,5.8,8.0)
    S.raum('Besprechung',0.3,8.0,8.1,14.7); S.raum('Ingenieure',8.0,13.7,8.1,14.7)
    S.rect(0.3,5.8,13.4,2.2,'#efe8d6',z=2); S.wall(0.3,5.8,13.4,0.15); S.wall(0.3,7.95,13.4,0.15)
    S.txt(3.5,6.9,'Flur über die ganze Reihe',6,C['t2'])
    S.wall(8.0,8.1,0.15,6.6); S.wall(4.5,0.3,0.15,5.5); S.wall(6.875,0.3,0.25,5.5)
    S.window(0.6,14.7,12.8,0.3)                                          # Fensterband zur Strecke
    S.rect(1.2,10.2,5.4,2.2,C['holz'],z=4); S.txt(3.9,11.3,'Tisch für 10',6)
    S.rect(0.4,8.3,3.0,0.6,C['holzd'],z=4); S.txt(1.9,9.2,'Anrichte',5)
    S.txt(4.0,13.6,'Besprechung',8,bold=True)
    S.rect(8.5,12.8,4.8,0.8,C['holz'],z=4); S.rect(8.5,9.0,0.8,3.0,C['holz'],z=4); S.txt(11,11,'Ingenieure',8,bold=True)
    S.rect(0.6,0.6,2.0,2.4,'#e0d6c2',z=4); S.rect(2.9,3.8,1.4,1.7,C['holz'],z=4); S.txt(2.2,4.4,'Fahrerraum',7,bold=True)
    S.rect(4.8,0.5,1.0,1.0,'#e8eef0',z=4); S.rect(4.8,3.9,1.2,1.6,'#e8eef0',z=4); S.txt(5.7,2.6,'Dusche/WC',6)
    S.rect(7.15,0.3,6.7,5.5,'#ece6d6',z=2)
    S.stairs(8.5,0.4,1.25,4.05,12); S.stairs(8.5,1.85,1.25,4.05,11,arrow=False)
    S.rect(7.3,3.6,1.6,1.9,'#d8d2c2',z=6); S.rect(9.2,3.4,2.0,2.2,'#e8eef0',z=6); S.txt(10.2,4.5,'WC',6)
    for d in ((1.0,8.1,1.0,90,1),(9.0,8.1,1.0,90,-1),(3.0,5.8,0.9,-90,1),(5.0,5.8,0.8,-90,1),(10.0,5.8,1.0,-90,-1)): S.door(*d)
    S.window(1.0,0,3.0,0.3); S.window(4.8,0,1.6,0.3)
    S.txt(7,15.9,'Fensterband zur Strecke, drei Chromlinien darüber',7,C['t2'])
def unit_te(ox,oy):
    S.at(ox,oy); S.rect(0,0,14,15,'#e4dccb',z=1)
    for k in range(1,14): S.line([(k,0.3),(k,14.7)],c='#cfc6b2',lw=0.3,z=2)
    S.rect(0,14.75,14,0.25,'#333',z=6); S.txt(7,15.9,'Brüstung mit Gitter in Sonnenstrahlen, Handlauf aus Chrom',7,C['t2'])
    S.rect(0,0,14,0.3,ELF,z=6); S.line([(0,8.2),(14,8.2)],ls='--',lw=0.6); S.txt(3.0,8.6,'Kante Kragdach (Lärche)',6,C['t2'])
    for x in (0.2,7,13.8): S.circ(x,8.2,0.15,'#888')
    S.rect(7.15,0.3,6.7,5.5,ELF,z=4); S.stairs(8.5,0.4,1.25,4.05,12,arrow=False); S.txt(10.5,4.8,'Treppenhaus mit gestufter Attika',6)
    for cx,cy in ((2.5,11.5),(5.5,11.5),(2.5,3.0)):
        S.circ(cx,cy,0.6,C['holz']); [S.circ(cx+0.95*math.cos(a),cy+0.95*math.sin(a),0.22,GRUEN) for a in np.linspace(0,2*np.pi,5)[:-1]]
    for x in (10,12.5): S.rect(x,9.5,1.6,0.8,C['holz'],z=4)
    S.rect(0.4,6.2,1.2,1.2,'#7a9a6a',z=4); S.rect(5.6,6.2,1.2,1.2,'#7a9a6a',z=4)
    S.txt(4.0,13.6,'Terrasse der Teamgäste',8,bold=True)
RY=31
for k,(f,t,sub) in enumerate([(unit_eg,'Boxen 20 und 21 · EG 0–5,5 m','Team-Einheit 10, Box 21 mit Treppenhaus'),(unit_og,'Obergeschoss 5,5–9,5 m','Räume der Team-Einheit'),(unit_te,'Terrasse 9,5 m','Kragdach bis 12 m')]):
    S.at(0,0); head(4+k*17,RY+18.8,t,sub); f(4+k*17,RY+1.5)

# ---------------------------------------------------------------- Rennleitung mit Zielturm B 1 : 50
def tower_base(ox,oy,lvl):
    S.at(ox,oy); S.rect(0,-3,14,18,TERR,z=1); wallbox(0,-3,14,18,0.4)
    S.rect(1.9,1.9,5.4,2.7,'#ece6d6',z=2)
    n=16 if lvl==0 else 12
    S.stairs(1.9,1.9,1.25,4.05,n); S.stairs(1.9,3.35,1.25,4.05,n-1,arrow=False); S.rect(5.95,1.9,1.35,2.7,C['stein'],lw=0.5,z=6)
    S.rect(7.6,1.9,1.6,1.9,'#d8d2c2',z=6); S.line([(7.6,1.9),(9.2,3.8)],lw=0.4); S.line([(7.6,3.8),(9.2,1.9)],lw=0.4); S.txt(8.4,4.2,'Aufzug',5)
    S.spiral(9.1,9.0,0.95)
def rl_eg(ox,oy):
    tower_base(ox,oy,0)
    S.feld('Erdgeschoss',1,gebaeude='Rennleitung mit Zielturm B')   # Räume nach dem Bauwerksbuch, x ab der Nordwand des Turms
    S.raum('Halle',0.4,13.6,-2.6,7.9); S.raum('Fahrerbesprechung',0.4,13.6,8.1,14.6)
    gap(5.5,-3,3.0,0.4); S.rect(4.5,-4.6,5.0,1.4,ELF,z=1); S.txt(7,-4.0,'Vordach, Portal',6)
    S.door(5.5,-2.6,1.5,90,-1); S.door(8.5,-2.6,1.5,90,1)
    S.txt(7,-1.3,'Halle',9,bold=True); S.circ(7,-0.2,0.5,MESS,z=3)
    S.rect(9.8,-2.4,3.6,0.8,C['holz'],z=4); S.txt(11.6,-1.0,'Empfang',6)
    S.wall(0.4,7.9,14-0.8,0.2); S.door(3.0,8.1,1.2,90,1); S.door(11.0,8.1,1.2,90,-1)
    S.txt(4.3,6.2,'Garderobe',6,C['t2']); S.rect(0.6,5.4,0.6,2.2,C['holz'],z=4)
    for r in range(4):
        for c in range(9): S.rect(1.3+c*0.95,9.2+r*1.0,0.5,0.45,GRUEN,z=4)
    S.rect(2.5,13.4,5.0,0.7,C['holz'],z=4); S.txt(5.0,14.4,'Pult',5)
    S.txt(10.8,12.0,'Fahrerbesprechung',8,bold=True); S.txt(10.8,11.2,'ca. 60 Plätze, auch Presse',6,C['t2'])
    S.window(0.8,14.6,12.4,0.4); gap(11.5,14.6,1.2,0.4); S.door(11.5,14.6,1.2,-90,1)
    S.txt(7,15.8,'zur Boxengasse',7,C['t2']); S.txt(7,-5.2,'vom Fahrerlager',7,C['t2'])
def rl_1(ox,oy):
    tower_base(ox,oy,1)
    S.feld('1. Obergeschoss',1,gebaeude='Rennleitung mit Zielturm B')
    S.raum('Funkzentrale und Zeitnahme der Serien',0.4,9.6,-2.6,5.65); S.raum('Rennleiter',9.6,13.6,-2.6,5.65); S.raum('Flur',0,14,5.8,8.0); S.raum('Saal der Rennleitung',0.4,13.6,8.15,14.6)
    S.rect(0.4,5.8,13.2,2.2,'#efe8d6',z=2); gap(0,5.9,0.4,2.0); gap(13.6,5.9,0.4,2.0); S.txt(4.0,6.9,'Flur zu den Boxen',6,C['t2'])
    S.wall(0.4,8.0,13.2,0.15); S.wall(0.4,5.65,13.2,0.15); S.door(5.0,8.15,1.2,90,1); S.door(11.0,8.15,1.0,90,-1)
    S.wall(9.6,-2.6,0.15,8.25); S.wall(0.4,0.0,1.5,0.15)
    S.txt(11.7,1.5,'Rennleiter',8,bold=True); S.rect(10.2,-1.8,2.8,1.0,C['holz'],z=4)
    S.txt(1.1,-1.3,'Funk',6,bold=True); S.rect(0.6,-2.4,1.0,2.2,'#888',z=4)
    S.txt(4.6,-1.3,'Funkzentrale und Zeitnahme der Serien',6,C['t2']); [S.rect(2.2+k*1.9,-2.5,1.6,0.7,C['holz'],z=4) for k in range(4)]
    S.window(0.8,14.6,12.4,0.4)
    for r in range(2): S.rect(1.2,11.4+r*1.6,10.0,0.8,C['holz'],z=4)
    S.rect(0.5,9.0,0.3,5.0,'#222',z=4); S.rect(13.2,9.0,0.3,5.0,'#222',z=4)
    S.txt(7,10.0,'Saal der Rennleitung',8,bold=True); S.txt(7,9.3,'Bildschirmwände an den Stirnseiten',6,C['t2'])
def rl_2(ox,oy):
    tower_base(ox,oy,2)
    S.feld('2. Obergeschoss',1,gebaeude='Rennleitung mit Zielturm B')
    S.raum('WC',0.6,1.6,-2.4,-1.2); S.raum('Presse und Siegerzimmer',9.6,13.6,-2.6,8.0); S.raum('Sportkommissare',0.4,13.6,8.15,14.6)
    S.wall(0.4,8.0,13.2,0.15); S.door(5.0,8.15,1.2,90,1); S.wall(9.6,-2.6,0.15,10.6)
    gap(0,0.5,0.4,1.2); gap(13.6,0.5,0.4,1.2); S.txt(-0.8,1.1,'Terrasse',5,rot=90); S.txt(14.8,1.1,'Terrasse',5,rot=90)  # Türen auf die Terrasse über den Boxen (08.12.2026)
    S.txt(11.7,1.5,'Presse',8,bold=True); S.txt(11.7,0.8,'und Siegerzimmer',6,C['t2'])
    S.rect(0.6,-2.4,1.0,1.2,'#e8eef0',z=4); S.txt(1.1,-0.9,'WC',6)
    S.window(0.8,14.6,12.4,0.4)
    S.rect(2.5,10.5,9.0,2.2,C['holz'],z=4); S.txt(7,11.6,'Tafel der Kommissare',6)
    S.txt(7,9.3,'Sportkommissare',8,bold=True)
    S.rect(1.0,15.0,12.0,3.0,'#ddd3bd',z=1); S.rect(1.0,17.8,12.0,0.2,'#333',z=5)
    for x,h,t in ((5.0,0.9,'2'),(6.2,1.2,'1'),(7.4,0.6,'3')): S.rect(x,15.6,1.2,1.6,ROT if t=='1' else ELF,z=4); S.txt(x+0.6,16.4,t,8,bold=True)
    gap(6.0,14.6,2.0,0.4); S.door(6.0,14.6,2.0,90,-1)
    S.txt(10.8,16.4,'Siegerbalkon über der Gasse',6,C['t2'])
def rl_st(ox,oy,t1,t2):
    S.at(ox,oy); S.rect(1.5,1.5,11,11,TERR,z=1); wallbox(1.5,1.5,11,11,0.3)
    S.feld('Erste Staffel · '+('14–19 m' if t1=='Zeitnahme' else '19–24 m'),1,gebaeude='Rennleitung mit Zielturm B'); S.raum(t1,1.8,12.2,1.8,12.2)
    S.rect(1.9,1.9,5.4,2.7,'#ece6d6',z=2)
    if t1=='Zeitnahme':
        S.stairs(1.9,1.9,1.25,4.05,15); S.stairs(1.9,3.35,1.25,4.05,14,arrow=False)
        S.rect(2.2,10.6,9.6,0.8,C['holz'],z=4); S.rect(11.4,5.0,0.8,5.0,C['holz'],z=4); S.rect(1.8,5.0,0.8,5.0,C['holz'],z=4)
    else:
        S.stairs(1.9,1.9,1.25,4.05,15,arrow=False); S.stairs(1.9,3.35,1.25,4.05,14,arrow=False); S.txt(4.6,5.0,'Treppe endet',5,C['t2'])
        S.rect(3.0,10.4,8.0,1.2,C['holz'],z=4)
    S.rect(7.6,1.9,1.6,1.9,'#d8d2c2',z=6); S.spiral(9.1,9.0,0.95)
    S.window(2.0,12.2,10.0,0.3); S.window(1.5,4.5,6.0,0.3,horiz=False); S.window(12.2,4.5,6.0,0.3,horiz=False)
    S.txt(7,7.4,t1,8,bold=True); S.txt(7,6.7,t2,6,C['t2'])
def rl_uhr(ox,oy):
    S.at(ox,oy); S.rect(3.5,2.5,7,8,TERR,z=1); wallbox(3.5,2.5,7,8,0.3)
    S.feld('Zweite Staffel',1,gebaeude='Rennleitung mit Zielturm B'); S.raum('Uhrenstube',3.8,10.2,2.8,10.2)
    S.spiral(9.1,9.0,0.95)
    S.rect(3.8,10.0,6.4,0.4,'#f7f3e6',z=6); S.txt(7,11.0,'Zifferblatt Ø 6,4 m, Opalglas',6,C['t2'])
    S.rect(5.6,6.0,2.8,1.6,'#666',z=4); S.txt(7,6.8,'Uhrwerk',6,c='white')
    S.line([(7,7.6),(7,10.0)],c=MESS,lw=1.5)
    S.txt(7,4.4,'Uhrenstube',8,bold=True); S.txt(7,3.7,'nur über die Wendeltreppe',6,C['t2'])
TY=2.7
for k,(f,t,sub) in enumerate([(rl_eg,'Rennleitung · EG 0–5,5 m','Halle, Fahrerbesprechung'),(rl_1,'1. OG 5,5–9,75 m','Rennleitung'),(rl_2,'2. OG 9,75–14 m','Sportkommissare, Siegerbalkon')]):
    S.at(0,0); head(4+k*17,TY+24.3,t,sub); f(4+k*17,TY+4.3)
for k,(t,sub,a,b) in enumerate([('Erste Staffel 14–19 m','Zeitnahme mit Blick auf die Linie','Zeitnahme','Zielrichter, Zeitnehmer'),('Erste Staffel 19–24 m','Kommentatoren und Fernsehen','Kommentar','Sprecher, Kameras')]):
    S.at(0,0); head(55+k*14.5,TY+18.8,t,sub); rl_st(54+k*14.5,TY+4.3,a,b)
S.at(0,0); head(84,TY+18.8,'Zweite Staffel 24–33 m','Uhrenstube'); rl_uhr(81,TY+4.3)
S.at(0,0)
for k,(x,y,n) in enumerate([(55,TY+1.2,'Mast aus Chrom mit Messingkugel bis ca. 36 m · Wendeltreppe aus Stahl, Handlauf Messing, vom EG bis in die Uhrenstube (zweiter Rettungsweg)')]): S.txt(x,y,n,7,C['t2'],ha='left')
S.scale(60,1.2)
S.north(99,RY+10,155)
S.save('Burg_Detail_01_Start_Ziel'.replace('Burg','Rennstrecke'),'ST-44 Rennstrecke · D01 Start und Ziel · Übersicht 1:500, Querschnitt 1:200, sonst 1:50 (1 m = 30 px)')
