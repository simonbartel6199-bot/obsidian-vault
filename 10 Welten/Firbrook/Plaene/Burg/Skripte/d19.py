# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d19.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# D19 Rondell und Schalenturm (Regelform): oben das Rondell, unten der Schalenturm, je drei Ebenen.
# Regelform ohne Himmelsrichtung: Zwinger oben, Feldseite (Burggarten) unten.
from lib import *
from matplotlib.patches import Wedge
W,H=100,44
S=Sheet(W,H,'ST-34 Burg · D19 Rondell und Schalenturm (Regelform) · Grundrisse, möbliert (Entwurf)')
def pol(r,a): return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def ring(r0,r1,t1=0,t2=360,fc=None,z=5):
    S.ax.add_patch(Wedge((S.ox,S.oy),r1,t1,t2,width=r1-r0,fc=fc or C['wand'],ec=C['kontur'],lw=0.6,zorder=z))
def scharte(r0,r1,a,w=5):
    S.line([pol(r0,a),pol(r1,a)],c=C['papier'],lw=w,z=8); S.line([pol(r0,a),pol(r1,a)],lw=0.4,z=9)
def kreis(r,a0=0,a1=360,n=72): return [pol(r,a0+(a1-a0)*k/n) for k in range(n+1)]
def zmauer(y0,y1,x0,x1):  # Zwingermauer 2,5 m
    S.rect(x0,y0,x1-x0,y1-y0,C['wand'],lw=0.6,z=4)
def wehrgang(y0,x0,x1,lab=True):
    S.rect(x0,y0,x1-x0,1.8,C['holz'],a=0.6,z=4.6)   # Bohlengang auf dem Absatz der Mauer
    for x in np.arange(x0+0.5,x1,4.0): S.circ(x,y0+1.8,0.12,C['holzd'],z=6)
    if lab: S.txt((x0+x1)/2 if x1<0 else x1-3.2,y0+0.9,'Wehrgang 1,8 m',6)

# ================= RONDELL =================
RO=dict(y=28.5)
# --- EG ---
S.at(15,RO['y']); S.geschoss('Rondell · Erdgeschoss')
zmauer(2.6,5.1,-15,-5.5); zmauer(2.6,5.1,5.5,15)
S.circ(0,0,7,C['wand'],z=4); S.circ(0,0,4.5,C['stein'],z=5)
S.rect(-0.7,4.3,1.4,2.9,C['stein'],lw=0,z=6); S.door(-0.6,6.6,1.2,0,-1)
S.raum_poly('Geschützkammer',kreis(4.5,99,441)+[(0.7,6.6),(-0.7,6.6)]); S.zugang('Wendeltreppe',-1.0,3.3)
S.txt(0,8.3,'Tür zum Zwinger',6)
S.spiral(-2.4,2.2,1.2,0); S.txt(-2.4,0.6,'Wendeltreppe\nØ 2,4 m',5)
for a in (195,235,270,305,345): scharte(4.5,7,a,6)
S.txt(*pol(8.6,270),'Maulscharten',6)
for x,y,ang in ((-1.8,-2.6,-60),(1.9,-2.5,-120)):
    S.mob('Kammerbüchse auf Lafette (Nachbau)',x-0.4,y-0.9,0.8,1.8,z=7)
S.txt(0,-1.2,'Kammerbüchsen\nauf Lafetten',5)
S.mob_rund('Pulverfass',2.6,1.2,0.45,C['holzd'],z=7); S.mob_rund('Pulverfass',3.3,0.3,0.45,C['holzd'],z=7); S.txt(3.0,2.2,'Pulverfässer',5)
S.mob('Stapel Steinkugeln',-3.45,-0.75,1.3,0.3,C['t3'],a=0.5,z=6.9)
for k in range(5): S.circ(-3.3+0.25*k,-0.6,0.12,C['t3'],z=7)
S.mob('Ladeschaufel, Wischer und Ansetzer an der Wand',3.3,-2.6,0.25,1.4,C['holzd'],z=7)
S.txt(-3.0,-0.2,'Steinkugeln',5)
S.txt(0,-9.2,'Rondell · Erdgeschoss · 0–6,4 m',10,bold=True)
S.txt(0,-10.4,'Geschützkammer, Kuppelgewölbe, Zugang vom Zwinger',7,C['t2'])
S.txt(-12,7.2,'Zwinger',8,C['t2']); S.txt(-12,-2.5,'Feldseite\n(Burggarten)',7,C['t2'])
# --- OG ---
S.at(48,RO['y']); S.geschoss('Rondell · Obergeschoss')
zmauer(2.6,5.1,-15,-5.5); zmauer(2.6,5.1,5.5,15)
wehrgang(3.6,-15,-5.2,False); wehrgang(3.6,5.2,15,False); S.txt(-10,6.0,'Wehrgang 1,8 m, auf 6,4 m',6); S.txt(10,6.0,'Wehrgang 1,8 m, auf 6,4 m',6)   # auf der Mauer, 1,0–2,8 m von der Feldseite (wie D21)
S.circ(0,0,7,C['wand'],z=4); S.circ(0,0,5,C['holz'],z=5); S.ax.add_patch(Circle((S.ox,S.oy),5,fc=C['papier'],alpha=0.55,zorder=5)); S.raum_poly('Wehrkammer',kreis(5.0)); S.zugang('Wendeltreppe',-0.9,3.0)
S.door(*pol(5.0,52),1.0,52,1); S.door(*pol(5.0,128),1.0,128,-1)
S.txt(4.6,8.4,'Tür zum Wehrgang',6); S.txt(-4.6,8.4,'Tür zum Wehrgang',6)
S.spiral(-2.4,2.2,1.2,40)
S.stairs(1.6,1.0,0.8,2.6,23,horiz=False); S.txt(2.9,2.3,'Stiege',5,rot=90)   # 23 Stufen von 20 cm, steil (Buch)
for a in (195,235,270,305,345): scharte(5,7,a,5)
S.txt(*pol(8.6,270),'Maul- und Schlüsselscharten',6)
for a in (215,290): x,y=pol(3.4,a); S.mob('Hakenbüchse auf Bock',x-0.9,y-0.3,1.8,0.6,C['holzd'],z=7)
S.txt(0,-2.0,'Hakenbüchsen\nauf Böcken',5)
S.mob('Waffenrechen mit Armbrüsten und Spießen',-4.1,-0.6,0.5,2.0,C['holzd'],hoch=True,z=7); S.txt(-3.0,-0.9,'Waffenrechen',5)
S.mob('Truhe mit Eisenbeschlägen',2.6,-1.4,1.2,0.6,z=7); S.txt(3.2,-0.4,'Truhe',5)
S.txt(0,-9.2,'Rondell · Obergeschoss · 6,4–11 m',10,bold=True)
S.txt(0,-10.4,'Wehrkammer auf Höhe der Wehrgänge, Balkendecke',7,C['t2'])
# --- Wehrplatte ---
S.at(81,RO['y']); S.geschoss('Rondell · Wehrplatte')
zmauer(2.6,5.1,-15,-5.5); zmauer(2.6,5.1,5.5,15)
S.circ(0,0,7,C['wand'],z=4); S.circ(0,0,6.2,C['stein'],z=5)
for k in range(14): S.line([pol(6.2,k*360/14+12),pol(7,k*360/14+12)],c=C['papier'],lw=3.2,z=8)
for k in range(8): x,y=pol(5.0,k*45+22.5); S.circ(x,y,0.16,C['holzd'],z=8,rolle='hind',name='Ständer des Kegeldachs')
S.ax.add_patch(Circle((S.ox,S.oy),7.4,fc='none',ec=C['t3'],lw=0.8,ls='--',zorder=9))
S.raum_poly('Wehrplatte',kreis(6.2)); S.circ(-2.4,2.2,1.4,C['wand'],z=6); S.spiral(-2.4,2.2,1.0,80); S.zugang('Austritt der Wendeltreppe',-0.6,2.9); S.txt(-2.4,0.4,'Austritt\nWendeltreppe',5)   # Gehäuse mit Tür, kein Hindernis für den Austritt
S.hind('Luke der Stiege',1.6,2.6,0.8,1.2,C['holz'],z=6); S.zugang('Luke der Stiege',2.0,1.9); S.txt(3.4,3.2,'Luke der Stiege',5)
for a in (225,315,45,135): x,y=pol(7.4,a); S.circ(x,y,0.2,C['t3'],z=9)
S.txt(0,-1.2,'Umgang, Sandsteinplatten\nmit Gefälle',6); S.txt(0,-3.4,'8 Ständer des Kegeldachs',6)
S.txt(6.2,-7.6,'Traufe des Kegeldachs',6,C['t3'])
S.txt(0,-9.2,'Rondell · Wehrplatte · 11–13 m',10,bold=True)
S.txt(0,-10.4,'14 Zinnen, Kegeldach bis ca. 19 m, Dachreiter',7,C['t2'])

# ================= SCHALENTURM =================
SY=9.5
def schale(y_lab,title,sub,boden=None):
    zmauer(0,2.5,-15,-4.5); zmauer(0,2.5,4.5,15)
    ring(3.0,4.5,180,360)
    S.rect(-4.5,0,1.5,2.5,C['wand'],lw=0.6,z=5); S.rect(3.0,0,1.5,2.5,C['wand'],lw=0.6,z=5)
    S.ax.add_patch(Wedge((S.ox,S.oy),3.0,180,360,fc=boden or C['stein'],ec=C['kontur'],lw=0.4,zorder=4))
    S.rect(-3.0,0,6.0,2.5,boden or C['stein'],lw=0.4,z=4)
    S.line([(-3.0,2.5),(3.0,2.5)],c=C['t3'],lw=0.8,ls='--',z=8); S.txt(0,3.0,'offen zum Zwinger',5,C['t3'])
    S.raum_poly('Schalenturm',kreis(3.0,180,360)+[(3.0,2.5),(-3.0,2.5)]); S.zugang('offen zum Zwinger',0,2.0)
    S.txt(0,-6.0,title,10,bold=True); S.txt(0,-7.2,sub,7,C['t2'])
# --- EG ---
S.at(15,SY); S.geschoss('Schalenturm · Erdgeschoss')
schale(0,'Schalenturm · Erdgeschoss · 0–3,4 m','Stampflehm, Zugang offen vom Zwinger')
for a in (210,270,330): scharte(3.0,4.5,a,5)
S.txt(*pol(5.6,270),'Schlitzscharten',6)
S.stairs(-2.6,-1.6,0.8,2.6,19,horiz=False); S.txt(-1.4,-0.3,'Stiege',5,rot=90)   # 19 Stufen von 18 cm (Buch)
S.mob('Bank aus Eiche',0.6,1.5,2.0,0.45,z=7); S.txt(1.6,1.1,'Bank',5)
S.mob('Tafel zur Geschichte des Zwingers',-0.6,-2.7,1.2,0.25,C['holzd'],z=7); S.txt(0,-2.2,'Tafel',5)
S.txt(-12,4.0,'Zwinger',8,C['t2']); S.txt(-12,-3.0,'Feldseite',7,C['t2'])
# --- 1. Boden ---
S.at(48,SY); S.geschoss('Schalenturm · 1. Boden')
schale(0,'Schalenturm · 1. Boden · 3,4–6,4 m','Holzboden auf Balken, Scharten',C['holz'])
S.ax.add_patch(Wedge((S.ox,S.oy),3.0,180,360,fc=C['papier'],alpha=0.55,zorder=5)); S.rect(-3,0,6,2.5,C['papier'],a=0.55,lw=0,z=5)
for a in (200,240,300,340): scharte(3.0,4.5,a,5)
S.stairs(-2.6,-1.6,0.8,2.6,19,horiz=False); S.stairs(1.8,-1.6,0.8,2.6,17,horiz=False)
S.txt(-1.4,-0.3,'von unten',5,rot=90); S.txt(1.2,-0.3,'nach oben',5,rot=90)
S.mob('Hakenbüchse auf Bock',-0.8,0.6,1.6,0.5,C['holzd'],z=7); S.txt(0,1.6,'Hakenbüchse',5)
# --- Wehrgangboden ---
S.at(81,SY); S.geschoss('Schalenturm · Wehrgangboden')
schale(0,'Schalenturm · Wehrgangboden · 6,4–10 m','Wehrgang läuft hindurch, Halbkegeldach bis ca. 14 m',C['holz'])
S.ax.add_patch(Wedge((S.ox,S.oy),3.0,180,360,fc=C['papier'],alpha=0.55,zorder=5)); S.rect(-3,0,6,2.5,C['papier'],a=0.55,lw=0,z=5)
wehrgang(1.0,-15,15,False); S.txt(-9.5,3.4,'Wehrgang 1,8 m, auf 6,4 m',6)   # auf der Mauer (wie D21)
for a in (200,240,270,300,340): scharte(3.0,4.5,a,5)
S.stairs(1.8,-1.6,0.8,2.6,17,horiz=False); S.txt(1.2,-0.3,'von unten',5,rot=90)
S.stairs(5.4,3.1,1.2,8.75,35,horiz=True); S.txt(9.8,4.7,'Steintreppe vom Zwinger, 35 Stufen',5)
S.txt(0,-2.2,'Schlüsselscharten',5)

S.at(0,0)
S.txt(50,1.2,'Wände dunkel · Stein hell · Holz braun · Zwinger oben, Feldseite unten · Regelform für 6 Rondelle und 7 Schalentürme; das Zwingertor (D02) ist eigens gezeichnet',7,C['t3'])
S.scale(2,2.2)
S.save('Burg_Detail_19_Rondell_Schalenturm','ST-34 Burg, D19 Rondell und Schalenturm (Regelform), je drei Ebenen, möbliert, 1:50, 1 m = 30 px (Entwurf). Zwinger oben, Feldseite unten. Palette Leitfaden Pläne.')
