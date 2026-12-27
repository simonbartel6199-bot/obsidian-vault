# ST-44 Rennstrecke · Plan-Skript. Aufruf im Ordner Plaene/Rennstrecke/Skripte: python3 d02.py (braucht lib.py und ../../Stadtplan_Skript.py); schreibt SVG und PNG in denselben Ordner.
# D02 Eingang und Clubhaus: Übersicht 1 : 500 aus der Karte, Eingangstor H 1 : 50, Clubhaus G Erdgeschoss und Obergeschoss 1 : 50, Dach 1 : 100.
# Ausrichtung: Längsachse des Clubhauses (61 m) waagerecht, Nordnordwest (Tor) links, Südsüdost rechts, Westsüdwest (Tribüne F, Strecke) unten.
import re, json
from lib import *
from matplotlib.patches import Rectangle as Rct, Arc, PathPatch
from matplotlib.path import Path as MPath
W,H=138,93
S=Sheet(W,H,'ST-44 Rennstrecke · D02 Eingang und Clubhaus')
CREME='#f3ecd8'; ELF='#e6dcc0'; GRUEN='#2f5d46'; ROT='#b3202a'; MESS='#b8913a'; ASPH='#55565a'; GLAS='#bcd7de'; TERR='#ebe5d6'; NUSS='#7a4a2a'; LEDER='#3d6b4f'
def head(x,y,t,sub=None):
    S.txt(x,y,t,11,ha='left',bold=True)
    if sub: S.txt(x,y-0.9,sub,7,C['t2'],ha='left')
def lab(x,y,t,s=8,b=True): S.txt(x,y,t,s,bold=b)
def sub(x,y,t): S.txt(x,y,t,6,C['t2'])
def rr(x0,y0,x1,y1,rs):      # Rechteck mit Rundungen (rs = Radien unten links, unten rechts, oben rechts, oben links)
    pts=[]
    for (cx,cy,r,a0) in [(x0+rs[0],y0+rs[0],rs[0],180),(x1-rs[1],y0+rs[1],rs[1],270),(x1-rs[2],y1-rs[2],rs[2],0),(x0+rs[3],y1-rs[3],rs[3],90)]:
        for t in np.linspace(a0,a0+90,10): pts.append((cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))))
    return pts
RS=[4,10,4,4]

# ---------------------------------------------------------------- Übersicht 1 : 500
src=open('../../Stadtplan_Skript.py').read()
RG=json.loads(re.search(r"_RG = json.loads\(r'''(.*?)'''\)",src,re.S).group(1))
CL=[np.array(g[5]) for g in RG['G'] if 'Clubhaus' in g[1]]
O=CL[0][0]; d=CL[0][1]-CL[0][0]; uM=d/np.hypot(*d); u=np.array([uM[0],-uM[1]]); v=np.array([-u[1],u[0]])
def T(p): p=np.atleast_2d(p); q=np.c_[p[:,0]-O[0],-(p[:,1]-O[1])]; return np.c_[q@u,q@v]
OX,OY,F=4,58,0.1; X0,X1,Y0,Y1=-120,180,-170,80
def mp(p): q=T(p); return [(OX+F*(a-X0),OY+F*(b-Y0)) for a,b in q]
clip=Rct((OX,OY),F*(X1-X0),F*(Y1-Y0),transform=S.ax.transData)
def mpoly(p,fc,ec=None,lw=0.4,z=3):
    pa=Polygon(mp(p),closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z); S.ax.add_patch(pa); pa.set_clip_path(clip)
S.rect(OX,OY,F*(X1-X0),F*(Y1-Y0),'#dfe6cf',lw=0.8,z=1)
o,i=np.array(RG['TRACK'][0]),np.array(RG['TRACK'][1]); vo,vi=mp(o),mp(i)[::-1]
pa=PathPatch(MPath(vo+[vo[0]]+vi+[vi[0]],[1]+[2]*(len(vo)-1)+[79]+[1]+[2]*(len(vi)-1)+[79]),fc=ASPH,ec='none',zorder=2); S.ax.add_patch(pa); pa.set_clip_path(clip)
for g in RG['G']:
    k=g[1]
    if 'Clubhaus' in k: mpoly(g[5],CREME,z=4)
    elif 'Eingangstor' in k: mpoly(g[5],ELF,z=4)
    elif 'Tribüne' in k: mpoly(g[5],'#c9c1a8',z=4)
    elif 'Busparkplatz' in k or 'Parkwiese' in k: mpoly(g[5],'#d3d6c0',z=2,lw=0.3)
    elif 'Boxengebäude' in k: mpoly(g[5],CREME,z=4)
    elif 'Boxengasse' in k: mpoly(g[5],'#6b6c70',ec='none',z=2)
def mt(x,y,t,s=7,c=None): S.txt(OX+F*(x-X0),OY+F*(y-Y0),t,s,c)
mt(30,20,'Clubhaus G'); mt(-50,25,'Eingangstor H'); mt(10,-95,'Tribüne F'); mt(140,-110,'Haupttribüne E'); mt(-95,62,'Busparkplatz S3',6,C['t2'])
mt(95,-60,'Blick in die Lücke',6,C['rot'])
S.ax.annotate('',xy=(OX+F*(120-X0),OY+F*(-95-Y0)),xytext=(OX+F*(55-X0),OY+F*(-5-Y0)),arrowprops=dict(arrowstyle='->',color=C['rot'],lw=1.0),zorder=8)
head(OX,OY+F*(Y1-Y0)+1.6,'Übersicht 1 : 500','aus der Karte (Plaene/Stadtplan_Skript.py, ST-44)')
for k in range(5): S.ax.add_patch(Rct((OX+k,OY-1.2),1,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
S.txt(OX,OY-0.6,'0',7,ha='left'); S.txt(OX+5,OY-0.6,'50 m',7); S.txt(OX+6,OY-1.1,'1 : 500',7,ha='left')
S.north(OX+F*(X1-X0)-3,OY+4,164)

# ---------------------------------------------------------------- Eingangstor H 1 : 50
def tor(ox,oy):
    S.at(ox,oy)
    S.feld('Erdgeschoss',1,gebaeude='Eingangstor H')   # Räume nach dem Bauwerksbuch
    S.raum('Erste Hilfe und Ordnungsdienst',12.5,17.5,0.5,5.5); S.raum('Information und Fundbüro',12.5,17.5,24.5,29.5)
    S.rect(-2,-1,34,32,'#ddd6c6',z=1); [S.line([(-2,y),(32,y)],c='#cfc6b2',lw=0.3,z=1) for y in np.arange(0,31,1.5)]
    S.rect(9,6,12,18,'#e9e2cf',z=1,lw=0.4); S.line([(9,6),(9,24)],ls='--',lw=0.6); S.line([(21,6),(21,24)],ls='--',lw=0.6)
    sub(15,25.0,'Vordach 12 × 18 m, 12 m hoch, Messing und Glas')
    for y0,t1,t2 in ((0,'Erste Hilfe','Ordnungsdienst'),(24,'Information','Fundbüro')):
        S.rect(12,y0,6,6,ELF,z=2); wallbox(12,y0,6,6,0.5) if False else None
        S.wall(12,y0,6,0.5); S.wall(12,y0+5.5,6,0.5); S.wall(12,y0,0.5,6); S.wall(17.5,y0,0.5,6)
        S.rect(12.5,y0+0.5,5,5,TERR,z=3); lab(15,y0+3.4,t1,7); sub(15,y0+2.6,t2)
        S.rect(12.6,y0+0.6 if y0==0 else y0+4.2,1.2,1.2,C['stein'],z=6); sub(13.2,y0+1.9 if y0==0 else y0+3.9,'Leiter')
    gap(17.5,1.5,0.5,1.2) if False else None
    S.rect(17.5,1.6,0.6,1.1,C['papier'],ec='none',z=6); S.rect(17.5,25.3,0.6,1.1,C['papier'],ec='none',z=6)
    for k in range(8):
        y=7.0+k*2.15; S.rect(4.5,y,2.2,1.5,GRUEN,z=4); S.rect(6.7,y+0.2,0.2,1.1,MESS,z=5)
    sub(5.6,6.2,'8 Kassenhäuschen')
    for k in range(24): y=6.0+k*0.7; S.rect(19.6,y+0.1,0.6,0.5,'#888',z=4); S.line([(19.6,y),(20.2,y)],lw=0.3)
    S.rect(19.6,22.8,0.6,1.2,'#bbb',z=4); sub(23.4,23.4,'Breittor 1,2 m')
    sub(23.4,15,'24 Drehkreuze')
    S.ax.annotate('',xy=(30+S.ox,15+S.oy),xytext=(0+S.ox,15+S.oy),arrowprops=dict(arrowstyle='->',lw=0.6,color=C['t2']),zorder=3)
    sub(1.5,16,'von der Linie E'); sub(28.5,16,'zur Strecke')
    lab(15,-0.2,'Pylon West',7); lab(15,30.4,'Pylon Ost',7)
def wallbox(x,y,w,h,t=0.4):
    S.wall(x,y,w,t); S.wall(x,y+h-t,w,t); S.wall(x,y,t,h); S.wall(x+w-t,y,t,h)
def gap(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=6)
S.at(0,0); head(44,89.5,'Eingangstor H · Erdgeschoss 1 : 50','zwei Pylonen 6 × 6 m, 18 m hoch; Durchgang 18 m'); tor(44,55)

# ---------------------------------------------------------------- Clubhaus G
def shell(fill=TERR):
    S.poly(rr(0,0,61,40,RS),C['wand'],z=2); S.poly(rr(0.4,0.4,60.6,39.6,[max(r-0.4,0.1) for r in RS]),fill,z=2,lw=0.3)
def band(y,x0,x1): S.rect(x0,y-0.2,x1-x0,0.4,GLAS,ec=C['kontur'],lw=0.4,z=6)
def vband(x,y0,y1): S.rect(x-0.2,y0,0.4,y1-y0,GLAS,ec=C['kontur'],lw=0.4,z=6)
def curve():
    a=Arc((51+S.ox,10+S.oy),20,20,theta1=270,theta2=360,color=GLAS,lw=6,zorder=6); S.ax.add_patch(a)
def iw(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.3,z=5)
def stairs2(x,y,n):
    S.rect(x,y,5.5,2.7,'#ece6d6',z=5); S.stairs(x,y,1.25,4.2,n); S.stairs(x,y+1.45,1.25,4.2,n-1,arrow=False); S.rect(x+4.2,y,1.3,2.7,C['stein'],lw=0.5,z=6)
def core():
    iw(14,0.4,0.2,13.6); iw(14,14,8,0.2); stairs2(15,1.0,13); S.rect(15,4.8,1.6,1.9,'#d8d2c2',z=6); sub(15.8,7.2,'Aufzug')
    S.rect(17.2,4.8,4.4,2.6,'#e8eef0',z=4); sub(19.4,6.1,'Lager')
    S.door(18,0.4,1.4,90,1); sub(18.7,-0.6,'Ausgang')
def club_eg(ox,oy):
    S.at(ox,oy); shell()
    S.feld('Erdgeschoss',1,gebaeude='Clubhaus G')   # Räume nach dem Bauwerksbuch
    S.raum_poly('Clubraum',rr(0.4,0.4,14,20,[3.6,0.1,0.1,0.1])); S.raum_poly('Kaminzimmer',rr(0.4,20,14,39.6,[0.1,0.1,0.1,3.6]))
    S.raum('Nebentreppenhaus',14,22,0.4,14); S.raum('Flur',14,22,14,22)
    S.raum('Halle',14,30,22,39.6); S.raum('WC Damen und Herren',22,30,8,22); S.raum('Garderobe',22,30,0.4,8)
    S.raum_poly('Restaurant',rr(30,0.4,60.6,24,[0.1,9.6,0.1,0.1])); S.raum('Bar',30,44,24,39.6); S.raum_poly('Küche',rr(44,24,60.6,39.6,[0.1,0.1,3.6,0.1]))
    tp=[(30,0),(51,0)]+[(51+10*math.cos(math.radians(t)),10+10*math.sin(math.radians(t))) for t in np.linspace(270,360,12)]+[(61,24),(66,24)]+[(51+15*math.cos(math.radians(t)),10+15*math.sin(math.radians(t))) for t in np.linspace(360,270,12)]+[(30,-5)]
    S.poly(tp,'#ddd3bd',z=1,lw=0.3)
    sub(40,-3.0,'Terrasse des Restaurants, unter Markisen')
    # Wände
    iw(14,22,16,0.2); iw(30,0.4,0.2,23.8); iw(30,24,31,0.2); iw(44,24,0.2,15.6); iw(22,8,0.2,14); iw(22,8,8,0.2)
    iw(14,22,0.2,17.6); iw(0.4,20,13.6,0.2)
    core(); S.door(18,22,1.2,90,1)   # Tür Flur–Halle (08.12.2026)
    sub(18,18,'Flur')   # 25.12.2026
    # Halle
    S.circ(22,31,2.2,MESS,z=3); S.circ(22,31,1.6,TERR,z=3); [S.line([(22+1.6*math.cos(a),31+1.6*math.sin(a)),(22+3.6*math.cos(a),31+3.6*math.sin(a))],c=MESS,lw=1.0,z=3) for a in np.linspace(0,2*np.pi,17)[:-1]]
    S.ax.add_patch(Arc((26.5+S.ox,26.5+S.oy),6,6,theta1=90,theta2=270,color=C['stein'],lw=14,zorder=4)); sub(25.6,26.6,'geschwungene Treppe')
    gap(19.5,39.6,5,0.4); S.circ(22,40.4,1.4,GLAS,z=6); sub(22,42.3,'Drehtür aus Messing und Glas, Vordach')
    lab(22,35.0,'Halle'); sub(22,34.2,'Terrazzo, Sonnenstrahl aus Messing')
    S.rect(15,24,0.8,6,C['holz'],z=4); sub(17.2,23.2,'Garderobe')
    # Clubräume links
    lab(7,31,'Kaminzimmer'); sub(7,30.2,'Clubraum mit Kamin'); S.rect(3,39.0,8,0.6,'#bba98a',z=6); sub(7,38.2,'Kamin aus schwarzem Marmor')
    for (cx,cy) in ((4.5,34),(9.5,34),(7,25)): S.rect(cx-1.2,cy-0.6,2.4,1.2,LEDER,z=4)
    lab(7,12,'Clubraum'); sub(7,11.2,'Bilder der ersten Rennen, Billard'); S.rect(4.5,5,5,2.6,'#2f6b4a',z=4)
    S.door(14,26,1.2,180,1); S.door(14,16,1.2,180,-1)
    vband(0.2,4,18); vband(0.2,24,36); band(39.8,4,13.5)
    # Bar
    S.rect(31,30,12,1.0,'#9aa3a8',z=4); S.rect(31,30.0,12,0.15,MESS,z=5); lab(37,35,'Bar'); sub(37,34.2,'Front aus Chrom, Platte aus schwarzem Marmor')
    for k in range(7): S.circ(32+k*1.7,28.8,0.4,LEDER)
    S.door(30,33,1.6,0,-1)
    # Küche
    lab(52.5,33,'Küche'); sub(52.5,32.2,'modern, mit Kühlräumen'); S.rect(46,27,9,1.4,'#c8cdd0',z=4); S.rect(56,26,4,6,'#c8cdd0',z=4)
    S.door(60.6,36,1.6,180,-1); sub(58.5,38.8,'Lieferung'); S.door(46,24,1.4,-90,1); band(39.8,46,57)
    # WC
    lab(26,17,'WC',7); sub(26,16,'Damen und Herren, modern'); S.door(22.2,18,1.0,0,1); S.door(26,8,1.0,-90,1)
    lab(26,4,'Garderobe',7)
    # Restaurant
    lab(40,14,'Restaurant'); sub(40,13.2,'ca. 140 Plätze, rund verglast nach Südwesten')
    for r in range(3):
        for c in range(5): S.rect(33+c*5,3+r*3.2,2,1.2,'#222',z=4)
    for k in range(4): S.rect(56.5,13+k*2.6,2.6,1.4,LEDER,z=4)
    S.rect(30.4,19.5,8,4.3,'#2f6b4a',z=3); sub(34.4,21.6,'Bänke aus grünem Leder')
    band(0.2,30,51); vband(60.8,10,24); curve(); S.door(30,12,1.6,180,1)
    for y in (0.2,): S.door(44,0.4,1.6,-90,1)
    sub(30.5,-1.2,'Glasfront')
def club_og(ox,oy):
    S.at(ox,oy); shell()
    S.feld('Obergeschoss',1,gebaeude='Clubhaus G')
    S.raum_poly('Büro des Clubs',rr(0.4,0.4,14,20,[3.6,0.1,0.1,0.1])); S.raum_poly('Bibliothek und Archiv',rr(0.4,20,14,39.6,[0.1,0.1,0.1,3.6]))
    S.raum('Nebentreppenhaus',14,22,0.4,14); S.raum('Flur',14,22,14,22)
    S.raum('Foyer',14,30,22,39.6); S.raum('WC',22,30,8,22); S.raum('Stuhllager',22,30,0.4,8)
    S.raum_poly('Saal',rr(30,0.4,60.6,24,[0.1,9.6,0.1,0.1])); S.raum('Salon',30,44,24,39.6); S.raum_poly('Anrichte',rr(44,24,60.6,39.6,[0.1,0.1,3.6,0.1]))
    iw(14,22,16,0.2); iw(30,0.4,0.2,23.8); iw(30,24,31,0.2); iw(44,24,0.2,15.6); iw(22,8,0.2,14); iw(22,8,8,0.2); iw(14,22,0.2,17.6); iw(0.4,20,13.6,0.2)
    core(); S.door(18,22,1.2,90,1)   # Tür Flur–Halle (08.12.2026)
    sub(18,18,'Flur')   # 25.12.2026
    S.ax.add_patch(Arc((26.5+S.ox,26.5+S.oy),6,6,theta1=90,theta2=180,color=C['stein'],lw=14,zorder=4))
    lab(22,35,'Foyer'); sub(22,34.2,'Spiegel, gestufte Leuchte aus Opalglas')
    lab(7,31,'Bibliothek'); sub(7,30.2,'Clubbibliothek und Archiv')
    for x in (1,):
        for k in range(5): S.rect(0.6,22+k*3.4,0.6,2.8,NUSS,z=4)
    S.rect(5,26,4,2,NUSS,z=4)
    lab(7,12,'Büro des Clubs'); sub(7,11.2,'Präsident, Sekretariat, Sportleitung'); S.rect(3,4,3,1.4,NUSS,z=4); S.rect(8,4,3,1.4,NUSS,z=4); S.rect(4,15,6,1.6,NUSS,z=4)
    S.door(14,26,1.2,180,1); S.door(14,16,1.2,180,-1); vband(0.2,4,18); vband(0.2,24,36); band(39.8,4,13.5)
    lab(37,35,'Salon'); sub(37,34.2,'Vorraum des Saals, Clubbar'); S.rect(32,37.6,8,0.8,'#9aa3a8',z=4); S.door(30,33,1.6,0,-1)
    lab(52.5,33,'Anrichte'); sub(52.5,32.2,'Speiseaufzug aus der Küche'); S.rect(56,26,4,3,'#c8cdd0',z=4); S.door(46,24,1.4,-90,1)
    lab(26,17,'WC',7); S.door(22.2,18,1.0,0,1); lab(26,4,'Stuhllager',7)
    lab(42,15,'Saal'); sub(42,14.2,'bis 250 Gäste, Parkett in Rauten, Bühne')
    S.rect(30.4,4,4,14,C['holz'],z=3); sub(32.4,11,'Bühne')
    for k in range(3): S.circ(41+k*7,8,0.9,'#f7f3e6'); S.circ(41+k*7,8,0.35,MESS)
    sub(48,5,'drei Kronleuchter aus gestuftem Glas')
    band(0.2,34,51); vband(60.8,10,24); curve(); S.door(30,20,1.6,180,1)
def club_dach(ox,oy):
    S.at(ox,oy); f=0.5
    P=[(x*f,y*f) for x,y in rr(0,0,61,40,RS)]; S.poly(P,'#e4dccb',z=2)
    S.rect(14*f,0.4*f,8*f,14*f,ELF,z=3); S.txt(18*f,7*f,'Treppe',6)
    S.ax.add_patch(Arc((26.5*f+S.ox,26.5*f+S.oy),6*f,6*f,theta1=90,theta2=180,color=C['stein'],lw=6,zorder=4)); S.rect(23*f,24*f,6*f,6*f,ELF,z=3); S.txt(26*f,22.6*f,'Treppenhaus mit Attika',6)
    S.poly([(x*f,y*f) for x,y in rr(30,0.6,60.4,24,[1,9.4,1,1])],'#cdbf9f',z=3); S.txt(45*f,12*f,'Dachterrasse über dem Saal',7,bold=True)
    for x in (0.5,60.5): S.circ(x*f,39.5*f,0.3,MESS)
    S.txt(30*f,-2.2,'Dachterrasse 9 m · Brüstung mit Sonnenstrahlen, Flaggenmasten aus Chrom',6,C['t2'])
    for k in range(5): S.ax.add_patch(Rct((S.ox+k*f*2,S.oy-3.6),2*f,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
    S.txt(0,-3.0,'0',6,ha='left'); S.txt(10*f,-3.0,'10 m',6); S.txt(12*f,-3.5,'1 : 100',6,ha='left')
S.at(0,0); head(84,89.5,'Clubhaus G · Dach 9 m · 1 : 100','zweite Terrasse auf dem Dach'); club_dach(84,66)
S.at(0,0); head(4,51.5,'Clubhaus G · Erdgeschoss 0–4,5 m','Halle, Kaminzimmer, Clubraum, Bar, Küche, Restaurant'); club_eg(4,8.5)
S.at(0,0); head(74,51.5,'Clubhaus G · Obergeschoss 4,5–9 m','Foyer, Bibliothek, Büro, Salon, Saal'); club_og(74,8.5)
S.at(0,0); S.scale(115,56); S.north(132,62,164)
S.save('Rennstrecke_Detail_02_Eingang_Clubhaus','ST-44 Rennstrecke · D02 Eingang und Clubhaus · Übersicht 1:500, Dach 1:100, sonst 1:50 (1 m = 30 px)')
