# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d17.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D17 Jugendherberge. Grundrisse 1:50 aller acht Ebenen. Innen 2024–2025 saniert, Hülle original.
# Planrahmen: oben = Nord (Giebel, Gang von Wohnturm 1), rechts = Ost (Tal), unten = Süd (Giebel, Streuobst), links = West (innere Mauer, Portal). Nordpfeil 100°.
from lib import *
W,H=96,54
S=Sheet(W,H,'ST-34 Burg · D17 Jugendherberge · Grundrisse 1:50, möbliert (Entwurf)')
L,B=12,14
def lab(t,sub,x=6): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['holz'],a=0.15,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(-0.8,B/2,'West · innere Mauer',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Ost · Tal',6,C['t2'],rot=90)
def win(face,pos,w,t):
    if face=='N': S.window(pos,B-t,w,t)
    if face=='S': S.window(pos,0,w,t)
    if face=='W': S.window(0,pos,w,t,False)
    if face=='O': S.window(L-t,pos,w,t,False)
def wl(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.4,z=5.5)
def modern(x,y,w,h,t,s=4.5): S.rect(x,y,w,h,'#dfe6ea',z=2.5); S.txt(x+w/2,y+h/2,t,s)
def core(t,k):
    """Wendeltreppe, Aufzug und Eichentreppe. Die Läufe der Eichentreppe liegen versetzt in zwei Spuren
    (A x 1,5–2,45 · B x 2,45–3,4), damit nie ein Lauf über dem Lauf des Geschosses darunter liegt (Simon 24.12.2026)."""
    S.spiral(1.75,12.25,1.2,0); S.circ(1.75,12.25,1.35,'none',lw=1.3,z=5.8); S.zugang('Wendeltreppe',3.3,11.6)
    S.hind('Aufzugsschacht',1.25,9.2,1.9,1.6,'#dfe6ea',z=6.8); S.zugang('Aufzug',2.2,8.6); S.line([(1.25,9.2),(3.15,10.8)],lw=0.4,z=7); S.line([(1.25,10.8),(3.15,9.2)],lw=0.4,z=7); S.txt(2.2,8.8,'Aufzug',4.5)
    A,B,w=1.5,2.45,0.95
    # Geschoss: (Auge: Spur, y, Länge, Stufen, Ankunft oben) · (Lauf: Spur, y, Länge, Stufen, nach Norden)
    plan={0:(None,(B,2.3,5.5,23,True)),1:((B,2.3,5.5,23,True),(A,2.3,5.5,23,False)),2:((A,2.3,5.5,23,False),(B,2.3,5.5,23,True)),
          3:((B,2.3,5.5,23,True),(A,2.3,5.5,23,False)),4:((A,2.3,5.5,23,False),(B,2.3,5.5,23,True)),
          5:((B,2.3,5.5,23,True),(A,3.7,4.1,17,False)),6:((A,3.7,4.1,17,False),(B,3.7,4.1,17,True))}[k]
    if plan[0]: x,y,l,n,ob=plan[0]; S.auge(x,y,w,l,n,ob,'Eichentreppe von unten')
    x,y,l,n,no=plan[1]; S.lauf(x,y,w,l,n,no); S.txt(x+w/2,y+l+0.3 if no else y-0.3,'↑',5)
def turret(): S.circ(11.7,13.7,1.8,C['stein'],lw=1.2,z=6.5); S.circ(11.7,13.7,1.3,C['papier'],z=6.6); S.txt(11.7,13.7,'Erker-\ntürmchen',4.5)
def zimmer(y0,y1,xr,n,bar=False,name='Zimmer',dy=None):
    """Ein Gästezimmer zwischen Flurwand (x 4,35) und Außenwand (xr), y0..y1. Bad an der Flurseite, ein Etagenbett an der Südseite,
    die übrigen Betten an der Nordwand, Schränke an der Südwand, Tisch mit zwei Stühlen am Fenster."""
    S.raum_poly(name+(' · barrierefrei' if bar else ''),[(4.35,y0+2.1),(6.25,y0+2.1),(6.25,y0),(xr,y0),(xr,y1),(4.35,y1)])
    S.raum('Bad',4.35,y0,1.8,2.0); wl(4.35,y0+2.0,1.9,0.1); wl(6.15,y0,0.1,2.0); modern(4.4,y0+0.05,1.7,1.9,'Bad',4)
    S.door(4.6,y0+2.0,0.8,0,-1)                                   # Badtür schlägt ins Bad
    S.mob('Etagenbett aus Eiche',6.35,y0+0.02,2.0,0.95,hoch=True,bett=1,z=6)
    if bar:
        for k in range(2): S.mob('Einzelbett',xr-2.0*(k+1)-0.02,y1-0.92,2.0,0.9,bett=1,z=6)
    else:
        for k in range((n-2)//2): S.mob('Etagenbett aus Eiche',xr-2.0*(k+1)-0.02,y1-0.97,2.0,0.95,hoch=True,bett=1,z=6)   # von der Außenwand her, damit am Bad 0,75 m frei bleiben
    S.mob('Schränke aus Eiche, je Bett einer (zwei übereinander)',8.45,y0+0.02,0.25*n,0.55,C['holzd'],hoch=True,z=6)
    S.mob('Tisch',xr-1.0,y0+0.9,0.7,0.7,z=6); S.mob_rund('Stuhl',xr-1.55,y0+1.25,0.22,C['holzd'],z=6); S.mob_rund('Stuhl',xr-0.65,y0+0.5,0.22,C['holzd'],z=6)
    S.txt((6.4+xr)/2,y1-1.5,f'{n} Betten'+(' · barrierefrei' if bar else ''),4.5)
    S.door(4.2,dy,0.9,90,-1)
def rooms(t,beds=(6,6,4),label='',bar=False):
    wl(4.2,t,0.15,B-2*t-0.0)
    S.raum('Flur',t,t,4.2-t,B-2*t)
    ys=[t,5.05,9.0,B-t]
    for i in range(3):
        y0,y1=ys[i],ys[i+1]
        if i<2: wl(4.35,y1,L-t-4.35,0.15)
        zimmer(y0+(0.15 if i else 0),y1,L-t,beds[i],bar and i==0,dy=(3.6,7.45,11.6)[i])
    S.txt(3.3,5.0,'Flur',5,rot=90)

# ---------- 1 Erdgeschoss ----------
S.at(4,32); t=1.5; shell(t,C['stein'],0.4); core(t,0)
opening(0,5.6,t,1.6); S.door(t,5.6,1.6,90,1); S.txt(-2.4,6.4,'Portal',6)   # Rettungsweg: schlägt nach außen auf
S.raum('Windfang, Empfang und Ablage',t,t,5.6-t,B-2*t); S.raum('Küche',5.75,t,10.5-5.75,4.6-t); S.raum('Frühstücksraum',5.75,4.75,10.5-5.75,12.5-4.75)
S.mob('Tresen aus Eiche mit Kalksteinplatte',3.6,4.4,1.9,0.8,z=6); S.txt(4.55,3.8,'Empfang',5)
S.mob('Regal mit Schließfächern',4.95,7.6,0.6,1.8,C['holzd'],hoch=True,z=6); S.mob('Stiefelregal mit Trocknern',4.95,1.6,0.6,1.8,C['holzd'],hoch=True,z=6)
wl(5.6,1.5,0.15,11.0); wl(5.75,4.6,4.75,0.15)
modern(5.8,1.6,4.6,2.9,'Küche (modern)'); S.door(5.8,4.75,0.9,0,1)   # Küche – Frühstücksraum
for y0 in (5.6,7.75,9.9):
    S.mob('Langer Tisch aus Eiche',6.8,y0,3.6,0.9,z=6); S.mob('Bank',6.8,y0-0.45,3.6,0.4,C['holzd'],z=6); S.mob('Bank',6.8,y0+0.95,3.6,0.4,C['holzd'],z=6)
S.mob('Buffet aus Eiche mit Kühlvitrine',6.6,11.75,2.8,0.7,C['holzd'],z=6)
S.txt(8.1,12.2,'Frühstücksraum',5.5,bold=True); S.door(5.6,10.6,0.9,90,-1)
S.line([(1.5,1.5),(10.5,12.5)],lw=0.3,ls='--'); S.line([(1.5,12.5),(10.5,1.5)],lw=0.3,ls='--')
for f,p in (('O',6.0),('O',9.4),('S',3.0),('W',2.4)): win(f,p,1.2,t)
lab('Erdgeschoss','0–4 m · Gewölbe erhalten')

# ---------- 2 1. OG ----------
S.at(22,32); shell(t,C['holz'],0.2); core(t,1)
S.raum('Aufenthaltsraum',t,t,L-2*t,10.0-t); S.raum('Flur',t,10.15,4.2-t,B-t-10.15); S.raum('WC',4.35,10.15,2.65,B-t-10.15); S.raum('Spielraum',7.1,10.15,L-t-7.1,B-t-10.15)
S.mob('Kachelofen, grün glasiert (original)',L-t-1.0,4.0,1.0,2.2,'#6f8f5f',hoch=True,z=6.5); S.mob('Ofenbank mit Kissen',L-t-1.45,4.0,0.45,2.2,C['holzd'],z=6.4); S.txt(L-t-1.8,5.1,'Kachelofen\n(original)',4.5,rot=90)
S.mob('Teppich aus Wolle',6.9,3.3,2.0,3.6,'#b07a6a',art='t',a=0.4,z=5.9)
S.mob('Sofa',7.0,3.6,0.9,2.4,'#5f7f5a',z=6); S.mob('Sofa',7.9,2.0,1.8,0.9,'#9a3b3b',z=6); S.txt(7.45,6.4,'Sofas',4.5)
for k in range(2): S.mob('Tisch aus Eiche für Spiele',4.6+k*2.6,7.4,2.0,1.0,z=6)
S.mob('Schrank mit Bildschirm hinter Schiebetüren',6.8,1.5,1.3,0.5,C['holzd'],hoch=True,z=6)
S.mob('Regal mit Büchern, Spielen und Karten',4.4,9.4,2.2,0.45,C['holzd'],hoch=True,z=6)
wl(4.2,10.0,6.6,0.15); wl(4.2,10.15,0.15,B-t-10.15); wl(7.0,10.15,0.1,B-t-10.15); modern(4.4,10.2,2.6,2.2,'WC',4.5); S.txt(8.6,11.4,'Spielraum',5)
S.door(4.2,10.4,0.8,90,-1); S.door(8.0,10.0,0.9,0,1)
S.mob('Tischkicker',8.2,11.5,1.4,0.8,C['holzd'],z=6); S.mob('Matte unter der Kletterwand',9.9,10.4,0.6,2.0,'#9fb3c8',art='t',z=6)
S.txt(7.4,6.2,'Aufenthaltsraum',6,bold=True)
for f,p in (('O',2.0),('O',8.0),('S',5.0),('N',8.4)): win(f,p,1.2,t)
lab('1. Obergeschoss','4–8 m · Aufenthaltsraum')

# ---------- 3 2. OG ----------
S.at(40,32); t=1.2; shell(t); core(t,2); rooms(t,(4,6,6),bar=True)
for f,p in (('O',1.75),('O',5.75),('O',9.7),('S',4.6),('N',4.6)): win(f,p,1.2,t)
lab('2. Obergeschoss','8–12 m · 16 Betten')

# ---------- 4 3. OG ----------
S.at(58,32); shell(t); core(t,3); rooms(t,(6,6,4)); turret()
opening(3.1,B-t,1.0,t); S.door(3.1,B,1.0,0,1)   # schlägt in den Gang auf (Rettungsweg); neben der Wendeltreppe
S.poly([(3.1,B),(4.1,B),(2.5,B+3.0),(1.5,B+3.0)],C['holz'],a=0.5,z=1.5); S.txt(-0.6,B+3.6,'Gang von Wohnturm 1',4.5)
for f,p in (('O',1.75),('O',5.75),('O',9.7),('S',4.6),('N',4.6)): win(f,p,1.2,t)
lab('3. Obergeschoss','12–16 m · 16 Betten · Gang')

# ---------- 5 4. OG ----------
S.at(76,32); shell(t); core(t,4); rooms(t,(6,6,4)); turret()
for f,p in (('O',1.75),('O',5.75),('O',9.7),('S',4.6),('N',4.6)): win(f,p,1.2,t)
lab('4. Obergeschoss','16–20 m · 16 Betten')

# ---------- 6 Fachwerk 20–23 ----------
S.at(4,8); t=0.25; shell(t,C['holz'],0.12,True); core(1.2,5); turret()
wl(4.2,0.25,0.15,13.5); wl(4.35,6.9,7.4,0.15); S.raum('Flur',t,t,4.2-t,B-2*t)
for i,(y0,y1) in enumerate(((0.25,6.9),(7.05,13.75))): zimmer(y0,y1,L-t,6,dy=y0+2.6)
for f,p in (('O',0.85),('O',2.05),('O',7.65),('O',8.85),('W',4.0),('S',4.6),('N',4.6)): win(f,p,1.1,t)
lab('5. Geschoss','20–23 m · Fachwerk · 12 Betten')

# ---------- 7 Fachwerk 23–26 ----------
S.at(22,8); shell(t,C['holz'],0.12,True); core(1.2,6); turret()
wl(4.2,0.25,0.15,6.65); wl(4.35,6.9,7.4,0.15); wl(8.0,0.25,0.15,6.65)
S.raum('Flur',t,t,4.2-t,B-2*t); S.raum('Dachstube mit Teeküche',4.2,7.05,L-t-4.2,B-t-7.05)
for i,(x0,x1) in enumerate(((4.35,8.0),(8.15,L-t))):
    S.raum_poly('Betreuerzimmer',[(x0,2.35),(x0+1.9,2.35),(x0+1.9,0.25),(x1,0.25),(x1,6.9),(x0,6.9)]); S.raum('Bad',x0,0.25,1.8,2.0)
    wl(x0,2.25,1.9,0.1); wl(x0+1.8,0.25,0.1,2.0); modern(x0+0.05,0.3,1.7,1.9,'Bad',4); S.door(x0+0.25,2.25,0.8,0,-1)
S.mob('Bett',7.05,3.6,0.9,2.0,bett=1,z=6); S.mob('Bett',4.4,5.95,2.0,0.9,bett=1,z=6); S.mob('Schreibtisch aus Eiche',6.4,0.3,1.2,0.6,z=6)
S.mob('Bett',10.8,3.0,0.9,2.0,bett=1,z=6); S.mob('Bett',8.2,3.5,0.9,2.0,bett=1,z=6); S.mob('Schreibtisch aus Eiche',10.2,0.3,1.2,0.6,z=6)
S.txt(6.2,4.6,'Betreuer',4.5); S.txt(9.95,5.8,'Betreuer',4.5)
S.txt(8.0,11.0,'Dachstube mit Teeküche',5.5,bold=True); S.mob('Langer Tisch aus Eiche',5.0,8.4,3.4,1.2,z=6)
S.mob('Bank',5.0,7.95,3.4,0.4,C['holzd'],z=6); S.mob('Bank',5.0,9.65,3.4,0.4,C['holzd'],z=6)
S.mob('Kühlschrank',4.4,13.1,0.6,0.6,'#dfe6ea',hoch=True,z=6); S.mob('Teeküche (modern) mit Spüle und Wasserkocher',5.0,13.1,0.9,0.6,'#dfe6ea',z=6)
S.mob('Sofa',7.8,12.7,1.8,0.9,'#9a3b3b',z=6); S.mob('Fensterbank mit Blick ins Tal',L-t-0.5,8.6,0.5,2.5,C['holzd'],z=6)
S.door(4.2,4.2,0.9,90,-1); S.door(9.0,6.9,0.9,0,-1)   # zweites Betreuerzimmer von der Dachstube aus (vorher nur durch das erste)
for f,p in (('O',1.0),('O',2.4),('O',8.6),('O',10.0),('O',12.0),('W',11.0),('S',6.0),('N',6.0)): win(f,p,1.1,t)
lab('6. Geschoss','23–26 m · Fachwerk · Betreuer, Dachstube')

# ---------- 8 Dach ----------
S.at(40,8)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(L/2,-0.4),(L/2,B+0.4)],lw=1.0)
for y0 in (2.4,9.0): S.rect(0.6,y0,1.6,1.8,C['papier'],z=4); S.rect(9.8,y0,1.6,1.8,C['papier'],z=4)
S.circ(11.7,13.7,1.8,C['holzd'],z=5); S.line([(9.9,13.7),(13.5,13.7)],c=C['papier'],lw=0.4); S.line([(11.7,11.9),(11.7,15.5)],c=C['papier'],lw=0.4)
S.txt(6,6.6,'Satteldach ~59°\nFirst ca. 36,5 m',6,rot=90)
lab('Dach','26–36,5 m · nicht öffentlich')

S.at(0,0); S.north(92,48,100); S.scale(58,6.0)
S.txt(70,3.4,'Wände dunkel · Holz braun · modern (hellblau): Küche, Bäder, WC, Aufzug · Höhen ab Erdgeschoss',7,C['t2'])
S.save('Burg_Detail_17_Jugendherberge','ST-34 Burg D17 Jugendherberge, Grundrisse 1:50, Entwurf, erzeugt von d17.py')
