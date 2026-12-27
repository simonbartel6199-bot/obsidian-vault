# ST-44 Rennstrecke · Plan-Skript. Aufruf im Ordner Plaene/Rennstrecke/Skripte: python3 d05.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# D05 Hotel O: Ansicht zur Strecke 1 : 500, Sockel EG und OG 1 : 100, Regelgeschoss des Schafts 1 : 50, Suitengeschoss (erste Staffel) 1 : 100,
# zweite Staffel mit Restaurant und Bar und Krone mit Aussichtsplattform 1 : 100.
# Ausrichtung aller Grundrisse: Längsachse waagerecht, Nordnordost rechts, Vorfahrt (Westnordwest) oben, Strecke (Ostsüdost) unten.
from lib import *
from matplotlib.patches import Rectangle as Rct, Arc
W,H=150,63
S=Sheet(W,H,'ST-44 Rennstrecke · D05 Hotel')
CREME='#f3ecd8'; ELF='#e6dcc0'; GRUEN='#2f5d46'; ROT='#b3202a'; MESS='#b8913a'; TERR='#ebe5d6'; NUSS='#7a4a2a'; LEDER='#3d6b4f'; KLIN='#e8eef0'; MAR='#d9d3c6'; GOLD='#c9a640'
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
def kern(f,x0,y0,full=True):     # Mittelkern 28 × 3,8 m: Treppe 1, 4 Gästeaufzüge, Lastenaufzug, Feuerwehraufzug, Treppe 2
    S.rect(x0*f,y0*f,28*f,3.8*f,'#d9d2c0',z=4)
    for xs in (0,22): S.rect((x0+xs+0.2)*f,(y0+0.3)*f,5.6*f,3.2*f,C['stein'],z=5); [S.line([((x0+xs+0.2+k*0.4)*f,(y0+0.3)*f),((x0+xs+0.2+k*0.4)*f,(y0+3.5)*f)],lw=0.25,z=6) for k in range(1,14)]
    if full:
        for k in range(4): S.rect((x0+6.3+k*2.4)*f,(y0+0.8)*f,2.1*f,2.2*f,'#b9b2a2',z=5)
        S.rect((x0+16.1)*f,(y0+0.6)*f,3.0*f,2.6*f,'#a59e8e',z=5); S.rect((x0+19.3)*f,(y0+0.8)*f,2.4*f,2.2*f,ROT,z=5)
    else:
        for k in range(2): S.rect((x0+8.3+k*2.4)*f,(y0+0.8)*f,2.1*f,2.2*f,'#b9b2a2',z=5)
        S.rect((x0+19.3)*f,(y0+0.8)*f,2.4*f,2.2*f,ROT,z=5)

# ---------------------------------------------------------------- Ansicht zur Strecke 1 : 500
def ansicht(ox,oy):
    S.at(ox,oy); f=0.1
    def R(x,z,w,h,fc): S.rect(x*f,z*f,w*f,h*f,fc,lw=0.4,z=3)
    R(0,0,60,10,CREME); R(10,10,40,38,CREME); R(13.5,48,33,9,CREME); R(18,57,24,6,CREME); R(23,63,14,3,GOLD)
    S.line([(30*f,66*f),(30*f,80*f)],c='#999',lw=1.2); S.circ(30*f,80*f,0.25,MESS)
    for x in np.arange(12,50,4): S.line([(x*f,10*f),(x*f,48*f)],c=ELF,lw=1.4,z=4)
    for z in np.arange(13,48,3.17): S.line([(10.5*f,z*f),(49.5*f,z*f)],c=GRUEN,lw=0.4,z=4)
    for z,t in ((5,'Sockel 0–10 m'),(29,'Schaft 10–48 m, 12 Geschosse'),(52.5,'erste Staffel 48–57 m'),(60,'zweite Staffel 57–63 m'),(64.5,'Krone 63–66 m'),(78,'Mast bis ca. 80 m')): S.txt(62*f,z*f,t,6,C['t2'],ha='left')
    S.line([(-3*f,0),(70*f,0)],lw=0.8)
S.at(0,0); head(4,59.5,'Ansicht zur Strecke · 1 : 500','Ostsüdost; gestuft wie ein Leuchtturm'); ansicht(6,46)
S.at(0,0); bar(6,43.5,1.0,'50 m','1 : 500')

# ---------------------------------------------------------------- Sockel 1 : 100 (60 × 36 m)
def sockel_eg(ox,oy):
    S.at(ox,oy); f=0.5; box(0,0,60*f,36*f,0.2)
    S.feld('Sockel · Erdgeschoss',f)   # Räume nach dem Bauwerksbuch, Koordinaten des Sockels
    S.raum('Küche',0,10,0,18); S.raum('Bar',0,10,18,36); S.raum('Ballsaal-Foyer',10,50,0,16); S.raum('Lobby',10,50,20,36); S.raum('Restaurant',50,60,0,36)
    S.rect(10*f,6*f,40*f,24*f,'none',z=6,lw=0.4) ; sub(30*f,30.6*f,'Schaft darüber',5)
    kern(f,16,16.1)
    iw(0.2,18*f,10*f,0.15); iw(50*f,0.2,0.15,36*f-0.4); iw(10*f,0.2,0.15,16*f)
    lab(30*f,26*f,'Lobby',8); sub(30*f,24.6*f,'über zwei Geschosse, Travertin, Marmorboden',5)
    S.rect(22*f,32.5*f,16*f,1.6*f,NUSS,z=4); sub(30*f,31.6*f,'Rezeption',5)
    for x in (14,20,40,46): S.circ(x*f,10*f,0.35,GOLD)
    S.rect(26*f,35.8*f,8*f,0.3,'#d9e8ec',z=6); sub(30*f,37.8*f,'Portal zur Vorfahrt, Vordach aus Messing und Glas',5)
    lab(5*f,27*f,'Bar',7); S.rect(1*f,20*f,8*f,1.2*f,'#222',z=4)
    lab(5*f,9*f,'Küche',7)
    lab(55*f,20*f,'Restaurant',7); sub(55*f,18.4*f,'zur Strecke',5)
    for r in range(4): [S.circ((52+c*3.5)*f,(4+r*7)*f,0.35,'#222') for c in range(2)]
    S.rect(10*f,0,40*f,0.25,'#d9e8ec',z=6); sub(30*f,-1.2,'Strecke · Fensterband',5)
    lab(30*f,5*f,'Ballsaal-Foyer, Treppe',6)
def sockel_og(ox,oy):
    S.at(ox,oy); f=0.5; box(0,0,60*f,36*f,0.2)
    S.feld('Sockel · Obergeschoss',f)
    S.raum('Spa',0,10,0,36); S.raum('Ballsaal',10,42,0,15); S.raum('Anrichte des Ballsaals',42,50,0,15)
    S.raum('Konferenz 1',50,60,0,5); S.raum('Konferenz 2',50,60,5,10); S.raum('Büro der Glenhaven Ring GmbH',50,60,10,15); S.raum('Verwaltung des Hotels',50,60,15,36)
    kern(f,16,16.1); iw(10*f,0.2,0.15,36*f-0.4); iw(42*f,0.2,0.15,15*f); iw(10*f,15*f,40*f,0.15)
    S.rect(16*f,21*f,28*f,13*f,'none',z=6,lw=0.6); sub(30*f,27.5*f,'Luftraum der Lobby',5)
    lab(26*f,8*f,'Ballsaal'); sub(26*f,6.4*f,'400 Gäste, Spiegel, Kronleuchter',5)
    for x in (18,26,34): S.circ(x*f,10.5*f,0.45,'#f7f3e6'); S.circ(x*f,10.5*f,0.18,GOLD)
    sub(46*f,8*f,'Anrichte',5); sub(55*f,2.5*f,'Konferenz 1',5); sub(55*f,7.5*f,'Konferenz 2',5); sub(55*f,12.5*f,'Büro Glenhaven Ring',5); iw(50*f,15*f,10*f-0.2,0.15)   # 25.12.2026: Büro und Verwaltung getrennt
    iw(50*f,0.2,0.15,15*f); iw(50*f,5*f,10*f-0.2,0.15); iw(50*f,10*f,10*f-0.2,0.15)
    lab(5*f,24*f,'Spa',7); S.rect(1*f,8*f,8*f,12*f,'#9cc6d6',z=4); sub(5*f,14*f,'Pool',5); S.rect(1*f,30*f,8*f,4*f,'#c9a27a',z=4); sub(5*f,32*f,'Sauna',5)
    sub(30*f,-1.2,'Dachterrasse des Sockels ringsum',5)
    lab(55*f,26*f,'Verwaltung',6); sub(55*f,24*f,'Hotel',5)   # 08.12.2026
S.at(0,0); head(34,59.5,'Sockel · Erdgeschoss 0–5 m · 1 : 100'); sockel_eg(34,37)
S.at(0,0); head(68,59.5,'Sockel · Obergeschoss 5–10 m · 1 : 100'); sockel_og(68,37)

# ---------------------------------------------------------------- Regelgeschoss des Schafts 1 : 50 (40 × 24 m, 16 Zimmer)
def regel(ox,oy):
    S.at(ox,oy); box(0,0,40,24,0.35)
    S.feld('Schaft · Regelgeschoss',1,10,6)   # Koordinaten des Sockels; der Schaft beginnt bei x 10, y 6
    for n in range(1,8): S.raum(f'Zimmer {n}',10+5.7*(n-1),10+5.7*n,6.35,14.35); S.raum(f'Zimmer {n+7}',10+5.7*(n-1),10+5.7*n,21.65,29.65)
    S.raum('Zimmer 15',10.35,16,14.35,21.65); S.raum('Zimmer 16',44,49.65,14.35,21.65)
    S.raum('Flur',16,44,14.35,16.1); S.raum('Flur',16,44,19.9,21.65)
    S.rect(0.35,8.35,39.3,7.3,'#efe8d6',z=1)
    kern(1,6,10.1)
    iw(0.35,8.35,39.3,0.15); iw(0.35,15.5,39.3,0.15)
    for k in range(1,7): iw(k*5.7,0.35,0.12,8.0); iw(k*5.7,15.65,0.12,8.0)
    iw(6,8.35,0.15,7.3); iw(34,8.35,0.15,7.3)
    for side,(y0,yb,yd) in enumerate([(0.35,5.6,8.35),(15.65,15.9,15.65)]):
        for k in range(7):
            x=k*5.7+0.2
            S.rect(x+0.4,yb if side==0 else yb+0.0,2.2,2.2,KLIN,z=4)                       # Bad am Flur
            S.rect(x+0.6,(1.0 if side==0 else 19.4),3.0,2.2,'#e9e0d0',z=4)                 # Bett
            S.window(x+0.5,0 if side==0 else 23.65,4.6,0.35)
            S.door(x+3.3,yd,0.9,90 if side==0 else -90,1)
            S.txt(x+2.85,(4.4 if side==0 else 21.6),str(k+1+7*side),6,C['t2'])
    for x0 in (0.35,34.15):
        S.rect(x0+0.8,9.2,3.0,2.2,'#e9e0d0',z=4); S.rect(x0+2.8,12.6,2.2,2.2,KLIN,z=4)
        S.window(0 if x0<1 else 39.65,9.5,5,0.35,horiz=False)
    S.door(6.15,13,0.9,180,1); S.door(34,10,0.9,0,1)
    S.txt(3,15.0,'15',6,C['t2']); S.txt(37,15.0,'16',6,C['t2'])
    sub(20,9.0,'Flur, Teppich in Dunkelgrün mit Messingband',5); sub(20,15.0,'Flur',5)
    sub(20,-1.0,'Zimmer 5,7 × 8 m zur Strecke, Blick auf Kurve 12 und 13',6); sub(20,25.0,'Zimmer zur Vorfahrt und zu den Bergen',6)
    for x,t in ((9,'Treppe 1'),(13.5,'4 Gästeaufzüge'),(23.6,'Lasten'),(26.5,'Feuerwehr'),(31,'Treppe 2')): S.txt(x,12.0 if 'Gäste' not in t else 9.9,t,5,C['text'])
S.at(0,0); head(4,33.5,'Schaft · Regelgeschoss 10–48 m · 1 : 50','12 Geschosse × 16 Zimmer = 192 Zimmer; Mittelkern mit 2 Sicherheitstreppen und 6 Aufzügen'); regel(4,5)

# ---------------------------------------------------------------- erste Staffel, Suiten 1 : 100 (33 × 19 m)
def suiten(ox,oy):
    S.at(ox,oy); f=0.5
    S.feld('Erste Staffel · Suitengeschoss',f,13.5,8.5)
    for k,x in enumerate((13.5,24.5,35.5)): S.raum(f'Suite {k+1}',x,x+11,8.7,15.9); S.raum(f'Suite {k+4}',x,x+11,20.2,27.3)
    S.rect(-3.5*f,-2.5*f,40*f,24*f,'#ddd3bd',z=1,lw=0.3); sub(16.5*f,-1.9,'Terrassen auf dem Rücksprung 3,5 / 2,5 m',5)
    box(0,0,33*f,19*f,0.2)
    kern(f,2.5,7.6,False)
    iw(0.2,7.4*f,33*f-0.4,0.12); iw(0.2,11.6*f,33*f-0.4,0.12)
    for x in (11,22): iw(x*f,0.2,0.12,7.2*f); iw(x*f,11.7*f,0.12,7.1*f)
    for k,(x,y) in enumerate([(5.5,3.5),(16.5,3.5),(27.5,3.5),(5.5,15.3),(16.5,15.3),(27.5,15.3)]): lab(x*f,y*f,'Suite %d'%(k+1),6)
    sub(16.5*f,20.6*f,'6 Suiten je Geschoss, 3 Geschosse = 18 Suiten',5)
def staffel2(ox,oy):
    S.at(ox,oy); f=0.5
    S.feld('Zweite Staffel · 57 m',f,18,11.5); S.raum('Restaurant',18,42,11.5,24.5)
    S.feld('Zweite Staffel · 60 m',f,18,11.5); S.raum('Bar',18,42,11.5,24.5)
    S.rect(-4.5*f,-3*f,33*f,19*f,'#ddd3bd',z=1,lw=0.3)
    box(0,0,24*f,13*f,0.2); S.rect(0,0,24*f,0.2,'#d9e8ec',z=6); S.rect(0,13*f-0.2,24*f,0.2,'#d9e8ec',z=6)
    S.rect(5*f,5.5*f,14*f,2*f,'#d9d2c0',z=4); sub(12*f,6.5*f,'Aufzüge, Treppe',5)
    for r in (2.5,10.5): [S.circ((3+c*4.5)*f,r*f,0.3,'#222') for c in range(5)]
    lab(12*f,14.4*f,'57 m · Restaurant',6); sub(12*f,-1.9,'Rundblick auf Strecke und Berge; 60 m: Bar aus schwarzem Lack und Chrom',5)
def krone(ox,oy):
    S.at(ox,oy); f=0.5
    S.rect(0,0,24*f,13*f,'#cfc6b2',z=1); sub(12*f,-1.2,'Aussichtsplattform auf 63 m, Brüstung mit Sonnenstrahlen',5)
    S.rect(5*f,2.5*f,14*f,8*f,GOLD,z=3); sub(12*f,6.5*f,'Krone, Lichtbänder',5); S.circ(12*f,6.5*f,0.3,MESS)
S.at(0,0); head(50,33.5,'Erste Staffel · Suiten 48–57 m · 1 : 100'); suiten(52,15)
S.at(0,0); head(76,33.5,'Zweite Staffel · 57–63 m · 1 : 100'); staffel2(78,17)
S.at(0,0); head(96,33.5,'Krone · 63–66 m · 1 : 100'); krone(97,19)
S.at(0,0); bar(52,9,1.0,'10 m','1 : 100'); S.scale(48,1.2)
S.north(140,25,20)
S.save('Rennstrecke_Detail_05_Hotel','ST-44 Rennstrecke · D05 Hotel · Ansicht 1:500, Regelgeschoss 1:50 (1 m = 30 px), sonst 1:100')
