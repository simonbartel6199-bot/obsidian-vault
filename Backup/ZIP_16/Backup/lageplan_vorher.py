# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 lageplan.py (braucht lib.py, bg.json, trees.json und ../../Stadtplan_Skript.py); schreibt SVG und PNG in denselben Ordner.
import json, math, numpy as np
import matplotlib; matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrow
BG=json.load(open('bg.json')); T=json.load(open('trees.json'))+[[-38,5,4.5],[76,4,4],[86,9,3.5]]
B=np.array([13828.,9444.]); U=np.array([math.cos(math.radians(135)),math.sin(math.radians(135))]); V=np.array([-U[1],U[0]])
L=lambda u,v: U*u+V*v      # relativ zu B, Kartenkoordinaten (y nach Süden)
w=lambda P: np.array([[p[0]-B[0], -(p[1]-B[1])] for p in P])   # Osten rechts, Norden oben
src=open('../../Stadtplan_Skript.py').read()
import re
bwp=np.load('/tmp/gen/burgweg.npy')
allp=np.vstack([w(g[5]) for g in BG['G']]+[w(bwp)])
x0,x1=-190,190; y0,y1=-150,190
W=(x1-x0)*10; H=(y1-y0)*10
fig=plt.figure(figsize=(W/100,H/100),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.axis('off')
fig.patch.set_facecolor('#f4f1ea')
# Burggarten / Hangwald
t=np.linspace(0,2*np.pi,240,endpoint=False); j=1+0.07*np.sin(3*t+0.5)+0.05*np.sin(5*t+1.3)
ZW=np.array([L(120*a*math.cos(b),85*a*math.sin(b)) for a,b in zip(j,t)])*[1,-1]
from scipy.ndimage import distance_transform_edt
gx,gy=np.meshgrid(np.arange(x0,x1,1.0),np.arange(y0,y1,1.0))
from matplotlib.path import Path
inz=Path(ZW).contains_points(np.c_[gx.ravel(),gy.ravel()]).reshape(gx.shape)
d=distance_transform_edt(~inz)
ax.contourf(gx,gy,d,[0.01,30],colors=['#5f8a4a'],alpha=0.55)
ax.add_patch(Polygon(ZW,closed=True,fc='#8fa87a',ec='none',alpha=0.9))
# Burgweg
_r=np.hypot(*(bwp-B).T); _k=int(np.argmax(_r<150)); bw=w(bwp[:_k+1]); ax.plot(bw[:,0],bw[:,1],color='#cbbfa2',lw=6*10*0.72,solid_capstyle='butt',zorder=2)
for c,b_,k,p in BG['L']:
    P=w(p); ax.plot(P[:,0],P[:,1],color=c if 'Rampe' not in k else '#cbbfa2',lw=float(b_)*7.2,zorder=3 if 'Rampe' in k else 5,solid_capstyle='butt')
for f,k,o,sw,da,p in BG['G']:
    P=w(p); ax.add_patch(Polygon(P,closed=True,fc=f,ec='#2a2622',lw=1.2,alpha=o,zorder=6 if 'Hof' not in k else 4))
# Schalentürme
for a in (25,77,136,186,230,282,335):
    tt=math.radians(a); jj=1+0.07*math.sin(3*tt+0.5)+0.05*math.sin(5*tt+1.3); u,v=120*jj*math.cos(tt),85*jj*math.sin(tt)
    n=np.array([u/120**2,v/85**2]); n/=np.hypot(*n); tg=np.array([-n[1],n[0]])
    P=np.array([L(*(np.array([u,v])+4.5*(math.cos(q)*tg+math.sin(q)*n))) for q in np.linspace(0,math.pi,13)])*[1,-1]
    ax.add_patch(Polygon(P,closed=True,fc='#a9a396',ec='#2a2622',lw=1.2,zorder=6))
for u,v,r in T:
    c=L(u,v)*[1,-1]; ax.add_patch(plt.Circle(c,r,fc='#5f8a4a',ec='#2a2622',lw=0.6,alpha=0.85,zorder=7))
# Friedhof der Burg (östlich der Kapelle, ca. 8 x 12 m) und Schuppen des Burggärtners (ca. 6 x 4 m)
ax.add_patch(Polygon(np.array([[89,26],[98.5,26],[98.5,40],[89,40]]),closed=True,fc='#c9c3a8',ec='#2a2622',lw=1.0,zorder=6))
ax.add_patch(Polygon(np.array([L(-46,-74),L(-40,-74),L(-40,-70),L(-46,-70)])*[1,-1],closed=True,fc='#a9a396',ec='#2a2622',lw=1.0,zorder=6))
# Beschriftung (lokal u,v -> Lage), versetzt neben die Bauten
labs=[('Torhaus',None),]
def lab(u,v,s,du=0,dv=0,size=11,c='#1a1a1a'):
    p=L(u+du,v+dv)*[1,-1]; ax.text(p[0],p[1],s,fontsize=size,color=c,ha='center',va='center',zorder=9,
        bbox=dict(fc='#f4f1ea',ec='none',alpha=0.75,pad=1))
tor=w(BG['G'][0][5]).mean(0); ax.text(tor[0]+14,tor[1]+10,'Torhaus mit Zugbrücke',fontsize=11,zorder=9,bbox=dict(fc='#f4f1ea',ec='none',alpha=.75,pad=1))
lab(100,4,'Vorburgtor',dv=-14); lab(64,-12,'Burgschenke',dv=-14); lab(70,20,'Museumskasse',dv=12); lab(42,8,'Marstall',du=-2,dv=12)
lab(6,-6,'Bergfried',dv=-12,size=12); lab(-30,0,'Hof',size=10)
for i,(u,v) in enumerate([(-12,-24),(-34,-28),(-50,-12),(-38,22),(-14,26),(20,-22)],1): lab(u,v,'W%d'%i,size=10)
lab(2,-54,'Jugendherberge',dv=-12); lab(-86,-30,'Kapelle',dv=-12); lab(-64,22,'Festsaal',dv=12); lab(34,-56,'Burgvogtei',dv=-12)
lab(-117,19,'Zwingertor',du=-14,dv=14); lab(-10,74,'Rampen',size=10); lab(-40,-66,'Streuobst',size=10,c='#5a584f'); ax.text(101,33,'Friedhof',fontsize=9,zorder=9)
# Nordpfeil, Maßstab
ax.add_patch(FancyArrow(x1-25,y0+25,0,22,width=1.2,head_width=6,head_length=7,color='#2a2622',zorder=10)); ax.text(x1-25,y0+58,'N',ha='center',fontsize=14,zorder=10)
for k in range(5): ax.add_patch(plt.Rectangle((x0+15+k*10,y0+15),10,2.5,fc='#2a2622' if k%2==0 else '#f4f1ea',ec='#2a2622',lw=0.8,zorder=10))
ax.text(x0+15,y0+21,'0',fontsize=9); ax.text(x0+65,y0+21,'50 m',fontsize=9,ha='center')
ax.text(x0+15,y1-12,'ST-34 Burg · Lageplan · 1 : 200 · 1 m = 10 px (Entwurf)',fontsize=16,zorder=10)
ax.text(x0+15,y1-22,'W1–W6 Wohntürme · Grün: Bäume, Burggarten mit Hangwald · Sand: Burgweg und Rampen',fontsize=10,color='#5a584f',zorder=10)
fig.savefig('Burg_Lageplan.svg')
fig.savefig('Burg_Lageplan.png',dpi=40)
