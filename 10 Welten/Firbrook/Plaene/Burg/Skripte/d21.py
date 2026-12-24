# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d21.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# D21 Mauern und Wehrgänge: Querschnitt Zwingermauer (8 m), Querschnitt innere Ringmauer (9 m) mit dem Gang Wohnturm 6 → Burgvogtei,
# Grundriss und Ansicht des Wehrgangs mit der Steintreppe. Höhen über NN nach Karte (Burghügel) und Bauwerksbuch.
# Wehrgangseite (Innenseite) im Querschnitt immer links, Außenseite rechts. Höhen der Mauern gelten ab dem Boden des Zwingers.
from lib import *
W,H=100,46
S=Sheet(W,H,'ST-34 Burg · D21 Mauern und Wehrgänge · Querschnitte, Grundriss, Ansicht (Entwurf)')
BIBER='#a0522d'

def dim(x1,z1,x2,z2,t,tx=None,tz=None,size=6,rot=0,ha='center'):
    S.ax.annotate('',xy=(x2+S.ox,z2+S.oy),xytext=(x1+S.ox,z1+S.oy),arrowprops=dict(arrowstyle='<->',lw=0.6,color=C['t2']),zorder=9)
    S.txt((x1+x2)/2 if tx is None else tx,(z1+z2)/2 if tz is None else tz,t,size,C['t2'],rot=rot,ha=ha)

def profil(wh,wg,gl,gr,title,sub,roof=True,kern=False):
    """Querschnitt: x=0 Innenseite der Mauer (Wehrgangseite), Mauer 2,2 m, Sockel 2,5 m; z ab Boden des Zwingers.
    wh Krone, wg Wehrgangboden, gl Boden links, gr Boden rechts."""
    zb=min(gl,gr)-0.7
    # Boden
    S.poly([(-5,gl),(0,gl),(0,zb),(-5,zb)],C['stein'],a=0.55,lw=0.4,z=1)
    S.poly([(2.5,gr),(8.5,gr-0.75),(8.5,zb),(2.5,zb)],C['gruen'] if not kern else C['stein'],a=0.5,lw=0.4,z=1)
    # Mauer: Sockel 2,5 m, außen Rücksprung mit Schräge, innen Rücksprung für den Wehrgang
    S.poly([(0,zb),(2.5,zb),(2.5,gr+1.2),(2.2,gr+1.7),(2.2,wh),(1.2,wh),(1.2,wg-0.2),(0,wg-0.2)],C['wand'],ec=C['kontur'],lw=0.8,z=3)
    # Zinnenpfeiler (Schnitt) und Bohlenwand
    S.rect(1.2,wh,1.0,0.0,C['wand'],lw=0,z=3)
    # Bohlengang: Balkenlage und Bohlen, Kragbalken bis -0,6
    S.rect(-0.6,wg-0.2,1.8,0.2,C['holz'],ec=C['holzd'],lw=0.6,z=5)
    for k in (-0.35,0.0,0.4,0.8): S.rect(k,wg-0.2,0.0,0.2,C['holz'],ec=C['holzd'],lw=0.4,z=6)
    S.line([(-0.6,wg-0.2),(0.2,wg-0.9)],c=C['holzd'],lw=1.2,z=5)     # Knagge unter dem Kragbalken
    # Stütze, Kopfband
    S.rect(-0.6,wg,0.2,2.2,C['holzd'],ec=C['kontur'],lw=0.5,z=6)
    if roof:
        S.line([(-0.5,wg+1.5),(0.35,wg+2.55)],c=C['holzd'],lw=1.4,z=6)  # Kopfband
        # Pultdach: Traufe 2,2 m, wandseitig 3,4 m über dem Bohlenboden, Biberschwänze
        S.poly([(-1.0,wg+2.15),(1.3,wg+3.35),(1.3,wg+3.55),(-1.0,wg+2.35)],BIBER,ec=C['kontur'],lw=0.7,z=7)
        S.rect(1.2,wh,0.12,wg+3.4-wh,C['holz'],ec=C['holzd'],lw=0.5,z=6)   # Bohlenwand über den Zinnen
    # Traufstreifen mit Rinne am Fuß
    S.rect(-1.6,gl-0.12,1.2,0.12,C['t3'],ec=C['kontur'],lw=0.5,z=4)
    S.txt(-1.0,gl-0.55,'Traufstreifen\nmit Rinne',5,C['t3'])
    # Maße
    dim(-3.6,gl if gl>0 else 0,-3.6,wh,'',size=6)
    S.txt(-4.4,(wh+gl)/2,'Mauer %.0f m'%wh,6,C['t2'],rot=90) if not kern else S.txt(-2.7,3.0,'Mauer 9 m\n(ab Zwinger)',5.5,C['t2'])
    dim(3.4,wg,3.4,wh,'',size=6); S.txt(3.9,(wg+wh)/2,'Zinnen\n1,6 m',5.5,C['t2'],ha='left')
    S.txt(-0.9,wg-1.6,'Wehrgang\n1,8 m',5.5,C['t2'],ha='right')
    if roof: S.txt(0.6,wg+4.3,'Traufe 2,2 m · Dachkante 3,4 m über dem Bohlenboden',5.5,C['t2'])
    return zb

# ---------------- 1 · Querschnitt Zwingermauer ----------------
S.at(12,22)
profil(8.0,6.4,0.0,-0.35,'','')
S.txt(6.4,-1.0,'Feldseite (Burggarten)',6,C['t2']); S.txt(-2.4,-0.8,'Zwinger',6,C['t2'])
S.txt(3.2,5.2,'Kalkbruchstein,\nunten 2,5 m,\noben 2,2 m',5.5,C['t3'],ha='left')
S.txt(3.2,2.0,'Sockel 2,5 m,\nRücksprung mit Schräge',5.5,C['t3'],ha='left')
S.txt(0.5,14.3,'Querschnitt Zwingermauer · 8 m',9,bold=True)
S.txt(0.5,13.4,'Wehrgang auf 6,4 m = Wehrkammer des Rondells · außen 8,35 m hoch (Gelände fällt)',6,C['t2'])
dim(-2.6,0,-2.6,6.4,'',size=6); S.txt(-1.9,3.2,'6,4',5.5,C['t2'])

# ---------------- 2 · Querschnitt innere Mauer mit Gang ----------------
S.at(50,22)
KG=1.4     # Kernburg am Gang Wohnturm 6 ca. 1.086 m, Mauerfuß im Zwinger ca. 1.084,6 m
profil(9.0,7.4,KG,0.0,'','',roof=False,kern=True)
# Wehrgang unter dem Gang: kein Pultdach, Stützen bleiben
# Gang Wohnturm 6 → Burgvogtei (Schnitt in der Gangachse)
GF=10.4       # Gangboden ca. 1.095 m
S.rect(-7.0,GF,16.0,0.0,C['wand'],lw=0)
S.rect(-6.5,GF-0.4,15.5,0.4,C['holzd'],ec=C['kontur'],lw=0.6,z=7)
S.rect(-6.5,GF,15.5,2.2,C['holz'],ec=C['holzd'],lw=0.7,a=0.28,z=7)
S.poly([(-6.5,GF+2.2),(9.0,GF+2.2),(9.0,GF+2.2),(9.0,GF+2.2)],C['holz'],lw=0,a=0)
S.line([(-6.5,GF+2.2),(-6.5,GF+4.0)],c=C['t3'],lw=0.5,ls='--'); S.line([(9.0,GF+2.2),(9.0,GF+4.0)],c=C['t3'],lw=0.5,ls='--')
S.line([(-6.5,GF+4.0),(9.0,GF+4.0)],c=C['t3'],lw=0.5,ls='--')
for x in np.arange(-5.5,9.0,3.0): S.line([(x,GF),(x,GF+2.2)],c=C['holzd'],lw=0.7,z=8)
# Pfeiler beiderseits der Mauer
S.rect(-6.0,KG,1.5,GF-0.4-KG,C['wand'],a=0.88,lw=0.5,z=4)
S.rect(5.5,0,1.5,GF-0.4,C['wand'],a=0.88,lw=0.5,z=4)
S.txt(-5.25,5.0,'Pfeiler',5,C['papier'],rot=90); S.txt(6.25,5.0,'Pfeiler',5,C['papier'],rot=90)
# lichte Höhe
dim(-1.6,7.4,-1.6,GF-0.4,'',size=6); S.txt(-2.4,8.7,'2,6',6.5,C['rot'],bold=True,rot=90)
S.txt(2.2,13.9,'Gang Wohnturm 6 → Burgvogtei (Schnitt in der Gangachse)',6,C['t2'])
S.txt(-3.0,GF+1.1,'← Wohnturm 6',5.5,C['t2'],ha='right'); S.txt(9.2,GF+1.1,'Burgvogtei →',5.5,C['t2'],ha='left')
S.txt(-2.6,KG-0.45,'Kernburg',6,C['t2']); S.txt(9.6,-0.4,'Zwinger',6,C['t2'])
S.txt(2.6,17.9,'Querschnitt innere Ringmauer · 9 m',9,bold=True)
S.txt(2.6,16.9,'am Gang Wohnturm 6; Wehrgang auf 7,4 m; unter dem Gang endet das Pultdach',6,C['t2'])
# Höhen über NN
for z,t in ((0.0,'1.084,6'),(7.4,'1.092,0'),(9.0,'1.093,6'),(GF,'1.095,0')):
    S.txt(11.8,z,t,5.5,C['t2'],ha='left')
S.txt(11.8,-0.8,'m über NN',5,C['t3'],ha='left')

# ---------------- 3 · Tabelle der Gänge ----------------
S.at(0,0)
tx=68; ty=31
S.txt(tx,ty+8.2,'Gänge über die innere Mauer · Höhen über NN',8,bold=True,ha='left')
rows=(('Gang','Fuß','Wehrgang','Krone','Gangboden','lichte Höhe'),
      ('Wohnturm 3 → Kapelle','1.082,7','1.090,1','1.091,7','1.094,0','3,5 m'),
      ('Wohnturm 1 → Jugendherberge','1.084,6','1.092,0','1.093,6','1.097,0','4,6 m'),
      ('Wohnturm 6 → Burgvogtei','1.084,6','1.092,0','1.093,6','1.095,0','2,6 m'))
cx=(tx,tx+9.6,tx+13.2,tx+17.4,tx+21.4,tx+25.4)
for i,r in enumerate(rows):
    for j,c in enumerate(r):
        S.txt(cx[j],ty+6.8-i*1.5,c,5.5 if i else 5.8,C['text'] if i else C['t2'],ha='left',bold=(i==0))
S.line([(tx,ty+7.55),(tx+27.5,ty+7.55)],c=C['t3'],lw=0.5); S.line([(tx,ty+6.05),(tx+27.5,ty+6.05)],c=C['t3'],lw=0.5)
S.txt(tx,ty+0.4,'Der Gang liegt über der Krone, auf Pfeilern beiderseits der Mauer; sein Boden\nruht auf einer Balkenlage von 0,4 m. Die lichte Höhe gilt vom Wehrgang zur\nUnterkante der Balkenlage. Wohnturm 4 → Festsaal endet an der Wand des Festsaals.',5.5,C['t3'],ha='left')

# ---------------- 4 · Grundriss Wehrgang ----------------
S.at(5,6)
L=40
S.txt(0,12.4,'Grundriss Wehrgang der Zwingermauer mit Steintreppe · Ausschnitt 40 m',8,bold=True,ha='left')
# Feldseite unten, Zwinger oben; Mauer y 0..2,2 (Brustwehr 0..1,0, Absatz 1,0..2,2)
S.rect(0,-1.6,L,1.6,C['gruen'],a=0.35,lw=0,z=1); S.txt(L-4,-0.9,'Feldseite (Burggarten)',6,C['t3'])
S.rect(0,2.8,L,3.4,C['stein'],a=0.45,lw=0,z=1); S.txt(L-4,5.4,'Zwinger',6,C['t3'])
S.rect(0,0,L,2.2,C['wand'],lw=0.6,z=3,a=0.35)
S.rect(0,0,L,1.0,C['stein'],lw=0.5,z=4)                  # niedrige Brüstung zwischen den Zinnen
for x in np.arange(0.4,L-1,2.0):
    S.rect(x,0,1.2,1.0,C['wand'],lw=0.5,z=5)             # Zinnen 1,2 m breit, Lücken 0,8 m
for k,x in enumerate(np.arange(0.4,L-1,4.0)):
    S.rect(x+0.5,0.2,0.14,0.6,C['papier'],lw=0.4,z=6)    # Schlüsselscharte in jeder zweiten Zinne
S.rect(0,1.0,L,1.8,C['holz'],a=0.5,lw=0.4,z=3)           # Bohlengang 1,8 m
for x in np.arange(0.5,L,0.5): S.line([(x,1.0),(x,2.8)],c=C['holzd'],lw=0.15,z=3)
for x in np.arange(2.0,L,4.0): S.circ(x,2.7,0.13,C['holzd'],z=8)
S.line([(0,3.2),(L,3.2)],c=C['rot'],lw=0.7,ls='--',z=8); S.txt(L-9,3.6,'Traufe des Pultdachs',5.5,C['rot'])
# Steintreppe an der Zwingerseite: 35 Stufen von 18,3 cm auf 25 cm = 8,75 m, Podest 1,5 m (Simon 24.12.2026)
S.stairs(6,3.1,1.2,8.75,35,horiz=True)
S.rect(14.75,3.1,1.5,1.2,C['stein'],lw=0.5,z=6)
S.ax.annotate('',xy=(16.15+S.ox,2.9+S.oy),xytext=(16.15+S.ox,3.3+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=9)
S.txt(10.5,5.1,'Steintreppe 1,2 m breit\n35 Stufen 18,3/25 cm',6)
S.txt(16.5,1.3,'Zugang',5.5,C['t2'])
dim(0,-0.5,4.0,-0.5,'4 m',size=6,tz=-0.9)
S.txt(7.0,-0.9,'Pfosten alle 4 m',5.5,C['t3']);
S.txt(24,-0.9,'Zinne 1,2 m · Lücke 0,8 m',5.5,C['t2'])
S.txt(30,7.6,'',5)
S.txt(1.0,7.3,'Pultdach, Stützen, Treppe und Zinnen nach dem Querschnitt; der Wehrgang folgt dem Gelände als Rampe, ohne Stufen (Neigung höchstens 8 %)',5.5,C['t3'],ha='left')

# ---------------- 5 · Ansicht vom Zwinger ----------------
S.at(54,6)
S.txt(0,12.4,'Ansicht vom Zwinger · Ausschnitt 40 m',8,bold=True,ha='left')
WG=6.4
S.rect(0,0,L,WG-0.2,C['wand'],ec=C['kontur'],lw=0.6,z=3,a=0.9)
for z in np.arange(0.8,WG-0.2,0.8):
    S.line([(0,z),(L,z)],c=C['papier'],lw=0.25,z=4)
S.rect(0,WG-0.2,L,0.2,C['holz'],ec=C['holzd'],lw=0.5,z=5)
for x in np.arange(0.5,L,1.0): S.rect(x-0.08,WG-0.5,0.16,0.3,C['holzd'],lw=0,z=6)      # Balkenköpfe
for x in np.arange(2.0,L,4.0):
    S.rect(x-0.1,WG,0.2,2.2,C['holzd'],ec=C['kontur'],lw=0.4,z=6)
    S.line([(x,WG+1.4),(x+1.0,WG+2.2)],c=C['holzd'],lw=1.2,z=6); S.line([(x,WG+1.4),(x-1.0,WG+2.2)],c=C['holzd'],lw=1.2,z=6)
    S.line([(x,WG-0.2),(x+0.6,WG-1.0)],c=C['holzd'],lw=1.0,z=6)
S.rect(0,WG+2.2,L,1.2,BIBER,ec=C['kontur'],lw=0.6,z=7)
for z in np.arange(WG+2.5,WG+3.4,0.3): S.line([(0,z),(L,z)],c=C['kontur'],lw=0.3,z=8)
S.txt(26,WG+3.9,'Pultdach, rote Biberschwänze',5.5,C['t2'])
S.line([(0,0.0),(L,0.0)],lw=1.2,z=7)
S.rect(0,-0.12,L,0.12,C['t3'],lw=0.4,z=4)                                         # Traufstreifen
# Steintreppe, ansteigend von links nach rechts, 35 Stufen
n=35; run=0.25; rise=6.4/35; x0=6.0
pts=[(x0,0)]
for k in range(n): pts+= [(x0+k*run,(k+1)*rise),(x0+(k+1)*run,(k+1)*rise)]
pts+= [(x0+n*run,0)]
S.poly(pts,C['stein'],ec=C['kontur'],lw=0.6,z=8)
S.line([(x0,0.9),(x0+n*run,6.4+0.9)],c=C['kontur'],lw=1.0,z=9)                    # Handlauf
S.rect(x0+n*run,0,1.5,6.4,C['stein'],ec=C['kontur'],lw=0.6,z=8)
S.txt(x0+4.2,5.2,'35 Stufen\n18,3 cm hoch',6)
S.txt(x0+n*run+0.75,3.2,'Podest\nund Zugang',5.5,C['t2'],rot=90)
dim(-1.2,0,-1.2,WG,'',size=6); S.txt(-2.2,WG/2,'6,4 m',6,C['t2'],rot=90)
dim(-1.2,WG,-1.2,8.0,'',size=6); S.txt(-2.2,7.2,'1,6',5.5,C['t2'],rot=90)
S.line([(0,8.0),(L,8.0)],c=C['t3'],lw=0.5,ls='--',z=2); S.txt(33,8.0-0.45,'Krone der Mauer 8 m (hinter dem Dach)',5.5,C['t3'])

# ---------------- Schluss ----------------
S.at(0,0)
S.txt(2,2.2,'Wehrgangseite im Querschnitt links · Höhen der Mauern ab Boden des Zwingers · Bohlengang 1,8 m auf Balkenlage und Kragbalken · Pfosten alle 4 m mit Kopfbändern',6.5,C['t3'],ha='left')
S.txt(2,1.2,'Pultdach ca. 28°, Traufe 2,2 m, wandseitig 3,4 m über dem Bohlenboden · zwischen Zinnen und Dachkante eine Bohlenwand mit Klappläden über den Lücken · Boden und Kernburg nach der Karte des Burghügels',6.5,C['t3'],ha='left')
S.scale(80,1.0)
S.save('Burg_Detail_21_Mauern','ST-34 Burg, D21 Mauern und Wehrgänge, Querschnitte, Grundriss, Ansicht 1:50, 1 m = 30 px (Entwurf). Wehrgangseite links, Höhen ab Zwingerboden. Palette Leitfaden Pläne.')
