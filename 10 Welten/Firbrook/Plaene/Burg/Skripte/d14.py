# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d14.py (braucht bg.json); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D14 Hof mit Brunnenhaus und Linde. Lage 1:100 (1 m = 15 px) nordorientiert aus der Karte, Brunnenhaus 1:50 (1 m = 30 px).
import json, math, numpy as np
import matplotlib; matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, FancyArrow, Wedge, RegularPolygon
C=dict(wand='#5c5442',papier='#f4f1ea',stein='#cbbfa2',holz='#c07a52',holzd='#5a3521',gruen='#8fa87a',baum='#5f8a4a',text='#1a1a1a',t2='#5a584f',t3='#7a766a',rot='#8a1216',kontur='#2a2622',wasser='#2f6b9e')
BG=json.load(open('bg.json'))
G={g[1]:g[5] for g in BG['G']}
def find(k,i=0): return [v for n,v in G.items() if k in n][i] if k!='Wohnturm' else [v for n,v in BG_list if 'Wohnturm' in n][i]
BG_list=[(g[1],g[5]) for g in BG['G']]
hof=[v for n,v in BG_list if 'Burghof' in n][0]
wt=[v for n,v in BG_list if 'Wohnturm' in n]
bf=[v for n,v in BG_list if 'Bergfried' in n][0]
cx=sum(p[0] for p in hof)/4; cy=sum(p[1] for p in hof)/4
S1=0.5   # 1:100 relativ zu 1:50
W,Hh=72,50   # Blatt in Metern bei 1:50 (1 m = 30 px)
fig=plt.figure(figsize=(W*30/100,Hh*30/100),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,Hh); ax.set_aspect('equal'); ax.axis('off'); fig.patch.set_facecolor(C['papier'])
ax.text(1,Hh-1.4,'ST-34 Burg · D14 Hof mit Brunnenhaus und Linde (Entwurf)',fontsize=20,color=C['text'],va='center',family='serif')
OX,OY=24,24   # Lage des Hofmittelpunkts im Blatt
def LW(m): return m*15*72/100   # Wegbreite in Metern (1:100) als Linienstärke in pt
def T(p): return (OX+(p[0]-cx)*S1, OY-(p[1]-cy)*S1)
def poly(pts,fc,ec=None,lw=0.8,z=2,a=1,ls='-'): ax.add_patch(Polygon([T(p) for p in pts],closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z,alpha=a,ls=ls))
def txt(p,t,s=8,c=None,bold=False,rot=0): q=T(p); ax.text(q[0],q[1],t,fontsize=s,color=c or C['text'],ha='center',va='center',weight='bold' if bold else 'normal',rotation=rot,zorder=12)
# Kernburg-Grund
ax.add_patch(Rectangle((1,3),46,42,fc=C['gruen'],ec='none',alpha=0.35,zorder=0))
u=np.array([hof[0][0]-hof[1][0],hof[0][1]-hof[1][1]]); u=u/np.linalg.norm(u)   # lange Seite, WSW->ENE
v=np.array([hof[0][0]-hof[3][0],hof[0][1]-hof[3][1]]); v=v/np.linalg.norm(v)   # kurze Seite, nach SSO
c=np.array([cx,cy])
# Hof
poly(hof,C['stein'],z=2)
# Randband aus Granit 0,6 m
inner=[c+(np.array(p)-c)*np.array([1,1])*0.94 for p in hof]
poly(inner,'none',ec=C['t3'],lw=0.6,z=3,ls='--')
ax.text(49,15.0,'Hof 30 × 14 m · Kalksteinpflaster im Fischgrät, Rand aus Granit,\n   Rinne längs der Mitte nach Westsüdwest zum Einlauf (gepunktet)',fontsize=6.5,color=C['t2'])
# Rinne längs der Mitte, Gefälle nach Westsüdwest zum Einlauf am Hofrand, vom Brunnen weg (Buch 3.8)
a=c-u*14.4; b=c+u*2.6; ax.plot(*zip(T(a),T(b)),color=C['t3'],lw=0.8,ls=':',zorder=4)
ax.add_patch(Rectangle((T(a)[0]-0.25,T(a)[1]-0.25),0.5,0.5,fc=C['kontur'],ec='none',zorder=5)); txt(a+v*1.6,'Einlauf',5,C['t2'])
# Stern aus rotem Sandstein und Basalt mit dem Stadtwappen vor dem Brunnenhaus
st=c+u*3.4; ax.add_patch(RegularPolygon(T(st),8,radius=1.0*S1,fc=C['rot'],ec=C['kontur'],lw=0.5,zorder=5,alpha=0.85))
ax.add_patch(Circle(T(st),0.35*S1,fc=C['wand'],ec='none',zorder=5.5))
# Bänke aus Eiche an den Längsseiten
for sg in (-1,1):
    for k in (-9,-3,3,9):
        m0=c+u*k+v*sg*6.2; poly([m0-u*1.0-v*0.25,m0+u*1.0-v*0.25,m0+u*1.0+v*0.25,m0-u*1.0+v*0.25],C['holz'],z=5)
# Linde mit Bank
L=c-u*7.5; q=T(L)
ax.add_patch(Circle(q,7*S1,fc=C['baum'],ec='none',alpha=0.30,zorder=5))
ax.add_patch(RegularPolygon(q,8,radius=1.9*S1,fc=C['stein'],ec=C['kontur'],lw=0.6,zorder=6))
ax.add_patch(Circle(q,0.6*S1,fc=C['holzd'],ec=C['kontur'],lw=0.6,zorder=7))
for k in range(4):   # vier Säulen aus Sandstein unter den unteren Ästen (Tanzlinde)
    sp=L+(u*math.cos(math.radians(45+90*k))+v*math.sin(math.radians(45+90*k)))*3.6; ax.add_patch(Circle(T(sp),0.25*S1*1.6,fc=C['stein'],ec=C['kontur'],lw=0.6,zorder=7))
ax.text(49,12.8,'Linde: Krone Ø ca. 14 m, achteckige Steinbank ringsum, vier Säulen ·\n   Wege 3 m zu den Freitreppen, 4 m zur Vorburg · Bänke an den Längsseiten',fontsize=6.5,color=C['t2'])
# Brunnenhaus
Bp=c+u*7.0; q=T(Bp)
ax.add_patch(RegularPolygon(q,6,radius=3.0*S1,orientation=math.radians(0),fc=C['papier'],ec=C['wand'],lw=1.4,zorder=6))
ax.add_patch(Circle(q,1.2*S1,fc=C['wasser'],ec=C['kontur'],lw=0.6,zorder=7,alpha=0.8))
txt(Bp+v*9.5,'Brunnenhaus (Detail rechts)',6.5)
# Türme
names=['Wohnturm 1','Wohnturm 2','Wohnturm 3 (privat)','Wohnturm 4','Wohnturm 5','Wohnturm 6']
for i,p in enumerate(wt):
    if i==5: continue
    poly(p,C['wand'],z=6,a=0.85)
    m=np.mean(np.array(p),axis=0)
    txt(m,names[i],6.5,C['papier'],True)
poly(bf,C['wand'],z=6); txt(np.mean(np.array(bf),axis=0),'Bergfried',6.5,C['papier'],True)
# Portale mit Freitreppe und Weg zum Hof (je Turm die Seite zum Hof)
def nearest_edge(p):
    best=None
    for i in range(4):
        a_,b_=np.array(p[i]),np.array(p[(i+1)%4]); m=(a_+b_)/2; d=np.linalg.norm(m-c)
        if best is None or d<best[0]: best=(d,a_,b_,m)
    return best
for i,p in enumerate(wt):
    if i==5: continue
    d,a_,b_,m=nearest_edge(p)
    e=(b_-a_)/np.linalg.norm(b_-a_); n=np.array([-e[1],e[0]])
    if np.dot(n,c-m)<0: n=-n
    st=[m-e*1.5,m+e*1.5,m+e*1.5+n*2.4,m-e*1.5+n*2.4]
    poly(st,C['stein'],z=7); 
    for k in range(1,6): ax.plot(*zip(T(m-e*1.5+n*0.4*k),T(m+e*1.5+n*0.4*k)),color=C['kontur'],lw=0.4,zorder=8)
    # Weg zum Hofrand
    s=m+n*2.4
    ax.plot(*zip(T(s),T(c+(s-c)*0.45)),color=C['stein'],lw=LW(3),solid_capstyle='butt',zorder=3,alpha=0.9)
    if i in (0,1):  # Laubengang
        lb=[a_,b_,b_+n*2.2,a_+n*2.2]; poly(lb,C['holz'],z=6.5,a=0.8)
    if i==1: txt(m+n*4.2,'Freitreppe überdacht (Fachwerk)',5.5,C['t2'])
    if i==2:
        tt=b_-e*1.6-n*1.0; ax.add_patch(RegularPolygon(T(tt),8,radius=2.2*S1,fc=C['wand'],ec=C['kontur'],lw=0.6,zorder=7))
        txt(tt-n*4.0,'Treppenturm',5.5,C['t2'])
# Laubengang-Beschriftung
txt(np.mean(np.array(wt[0]),axis=0)+np.array([0,-9.5]),'Laubengang zum Hof, 2 Geschosse',5.5,C['t2'])
# Weg Bergfried -> Hof (Hocheingang über den Gang von Wohnturm 6, unten Weg)
d,a_,b_,m=nearest_edge(bf); s=m; ax.plot(*zip(T(s),T(c+(s-c)*0.45)),color=C['stein'],lw=LW(3),solid_capstyle='butt',zorder=3,alpha=0.9)
# Weg zur Vorburg nach Südwesten
s=np.array([cx-30,cy+24]); ax.plot(*zip(T(s),T(c+(s-c)*0.3)),color=C['stein'],lw=LW(4),solid_capstyle='butt',zorder=3,alpha=0.9)
txt(s+np.array([-1,3.5]),'zur Vorburg',6.5,C['t2'])
txt(np.array([cx-24,cy-30]),'Rasen der Kernburg',7,C['t2']); txt(np.array([cx+8,cy+44]),'Wohnturm 6 mit Kapellenerker ca. 40 m südlich ↓',6.5,C['t2'])
# Laternen auf Pfosten an den Hofecken
for p in hof:
    q=T(np.array(p)+(c-np.array(p))*0.06); ax.add_patch(Circle(q,0.35,fc=C['rot'],ec='none',zorder=9))
ax.text(49,11.0,'● Laterne auf Pfosten',fontsize=6.5,color=C['rot'])
ax.text(2,3.8,'Lage 1 : 100 · 1 m = 15 px · nordorientiert aus der Karte',fontsize=7,color=C['t2'])
# Maßstab 1:100
for k in range(5): ax.add_patch(Rectangle((2+k*5*S1,1.4),5*S1,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
ax.text(2,2.1,'0',fontsize=7); ax.text(2+25*S1,2.1,'25 m',fontsize=7,ha='center')
# Nordpfeil
ax.add_patch(FancyArrow(44,40,0,1.8,width=0.12,head_width=0.6,head_length=0.7,color=C['kontur'],zorder=10)); ax.text(44,43.3,'N',fontsize=12,ha='center')
# ---- Brunnenhaus 1:50, nordorientiert gleich ----
BX,BY=59,26; R=3.0
ang0=math.degrees(math.atan2(-u[1],u[0]))  # Richtung u im Blatt
hexp=[(BX+R*math.cos(math.radians(ang0+60*k)),BY+R*math.sin(math.radians(ang0+60*k))) for k in range(6)]
ax.add_patch(Polygon(hexp,closed=True,fc=C['stein'],ec=C['kontur'],lw=0.8,zorder=2,alpha=0.5))
for k,(x,y) in enumerate(hexp):
    ax.add_patch(Circle((x,y),0.32,fc=C['wand'],ec=C['kontur'],lw=0.6,zorder=6))
for k in range(6):
    x1,y1=hexp[k]; x2,y2=hexp[(k+1)%6]
    if k in (0,3): continue   # zwei offene Seiten als Zugang
    ax.plot([x1,x2],[y1,y2],color=C['wand'],lw=4,zorder=5)
ax.add_patch(Circle((BX,BY),1.2,fc=C['wand'],ec=C['kontur'],lw=0.6,zorder=6))
ax.add_patch(Circle((BX,BY),0.8,fc=C['wasser'],ec=C['kontur'],lw=0.6,zorder=7))
# Haspel mit Speichenrad quer über dem Schacht
ux,uy=math.cos(math.radians(ang0+90)),math.sin(math.radians(ang0+90))
ax.plot([BX-ux*1.9,BX+ux*1.9],[BY-uy*1.9,BY+uy*1.9],color=C['holzd'],lw=2.5,zorder=8)
wx,wy=math.cos(math.radians(ang0)),math.sin(math.radians(ang0))
cxw,cyw=BX+ux*1.2,BY+uy*1.2
ax.plot([cxw-wx*1.2,cxw+wx*1.2],[cyw-wy*1.2,cyw+wy*1.2],color=C['holz'],lw=5,zorder=9)
ax.text(BX,BY-4.2,'Brunnenhaus 1 : 50',fontsize=12,weight='bold',ha='center')
ax.text(BX,BY-5.2,'Sechseck, Seite 3 m · Schacht Ø 1,6 m, ca. 90 m tief',fontsize=8,ha='center',color=C['t2'])
ax.text(BX,BY-6.1,'Brunnenkranz, Haspel mit Speichenrad Ø 2,4 m, Kette und Eimer',fontsize=8,ha='center',color=C['t2'])
ax.text(BX,BY-7.0,'Brüstung mit Maßwerk an vier Seiten, zwei offen',fontsize=8,ha='center',color=C['t2'])
for k in range(5): ax.add_patch(Rectangle((BX-3+k,BY-9.5),1,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
ax.text(BX-3,BY-8.9,'0',fontsize=7); ax.text(BX+2,BY-8.9,'5 m',fontsize=7,ha='center')
fn='Burg_Detail_14_Hof'
fig.savefig(fn+'.svg'); fig.savefig(fn+'.png',dpi=55)
t=open(fn+'.svg').read().replace('<!DOCTYPE','<!-- ST-34 Burg, D14 Hof mit Brunnenhaus und Linde: Lage 1:100 (1 m = 15 px), Brunnenhaus 1:50 (1 m = 30 px), nordorientiert (Entwurf). Palette Leitfaden Pläne. -->\n<!DOCTYPE',1); open(fn+'.svg','w').write(t)
