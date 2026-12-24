# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d02.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
from lib import *
from matplotlib.patches import Wedge
W,H=84,30
S=Sheet(W,H,'ST-34 Burg · D02 Zwingertor mit Tunnel · Grundrisse aller Geschosse, möbliert (Entwurf)')
def ring(r0,r1,fc=C['wand'],t1=0,t2=360,z=5,ec=None):
    S.ax.add_patch(Wedge((S.ox,S.oy),r1,t1,t2,width=r1-r0,fc=fc,ec=ec or C['kontur'],lw=0.6,zorder=z))
def pol(r,a): return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def zw(a1,a2,r=8):   # Anschluss Zwingermauer 2,5 m stark, Richtung a1
    x,y=pol(r-0.5,a1); dx,dy=math.cos(math.radians(a1)),math.sin(math.radians(a1)); nx,ny=-dy,dx
    S.poly([(x+1.25*nx,y+1.25*ny),(x+a2*dx+1.25*nx,y+a2*dy+1.25*ny),(x+a2*dx-1.25*nx,y+a2*dy-1.25*ny),(x-1.25*nx,y-1.25*ny)],C['wand'],z=4)
# Tunnel: Mittellinie r = 4,8; Bogen von 63° bis -82° im Uhrzeigersinn, Geraden tangential bis zur Außenwand
rc=4.8
def tunnel_poly():
    pts_o=[];pts_i=[]
    a=np.radians(np.linspace(63,-82,40))
    for t in a: pts_o.append((6.8*math.cos(t),6.8*math.sin(t))); pts_i.append((2.8*math.cos(t),2.8*math.sin(t)))
    return pts_o,pts_i
def draw_tunnel(label=True):
    po,pi_=tunnel_poly()
    S.poly(po+pi_[::-1],C['stein'],z=6)
    for ang,head in ((63,153),(-82,-172)):
        p=np.array(pol(rc,ang)); d=np.array([math.cos(math.radians(head)),math.sin(math.radians(head))])
        if ang==63: d=-d; d=-d
        sgn=-1 if ang==63 else 1
        dd=d if ang==-82 else -np.array([math.cos(math.radians(153)),math.sin(math.radians(153))])*-1
        n=np.array([-d[1],d[0]])
        L=6.6
        q=p+(d*L if ang==-82 else -np.array([math.cos(math.radians(-27)),math.sin(math.radians(-27))])*L)
        dirv=(q-p)/np.hypot(*(q-p)); nn=np.array([-dirv[1],dirv[0]])
        S.poly([tuple(p+2*nn),tuple(q+2*nn),tuple(q-2*nn),tuple(p-2*nn)],C['stein'],z=6,rolle='raeume',name='Tunnel')   # gerade Stücke zum äußeren und inneren Portal
    if label: S.txt(0,-5.6,'Tunnel 4,0 m, 4,5 m hoch\nim Bogen, ca. 25 m',7)
    return po,pi_
# ---------------- EG ----------------
S.at(16,13)
zw(25,9); zw(200,9)
S.circ(0,0,8,C['wand'],z=4)
po,pi_=draw_tunnel(); S.raum_poly('Tunnel',po+pi_[::-1])   # Bogen um den Kern
S.circ(0,0,2.8,C['wand'],z=7); S.spiral(0,0,1.2,0)
S.door(*pol(2.8,-20),0.9,70,-1)              # Tür aus Eiche vom Tunnel in den Kern zur Wendeltreppe, schlägt in den Tunnel auf
# Fallgitter außen und in der Mitte
for ang,head in ((63,-27),):
    p=np.array(pol(rc,63))-np.array([math.cos(math.radians(-27)),math.sin(math.radians(-27))])*5.6
    n=np.array([-math.sin(math.radians(-27)),math.cos(math.radians(-27))]); S.line([tuple(p+2*n),tuple(p-2*n)],c=C['rot'],lw=1.6,z=9)
S.line([pol(2.8,-10),pol(6.8,-10)],c=C['rot'],lw=1.6,z=9); S.txt(*pol(8.9,-10),'2. Fallgitter',7,C['rot'])
S.txt(-9.5,9.0,'Burgweg vom Torhaus',8,C['t2']); S.txt(-11,-9.5,'Rampen zum Vorburgtor →\n(Westen)',8,C['t2'])
S.txt(4.6,9.6,'äußeres Portal: Fallgitter,\nWappenstein, Pechnase',7,C['rot'])
S.txt(0,-12.5,'Erdgeschoss · 0–6 m · Tunnel um den Kern mit der Wendeltreppe',11,bold=True); S.geschoss('Erdgeschoss')
S.txt(9.5,4.5,'Zwingermauer',7,C['t2']); S.txt(-9.5,-5.5,'Zwingermauer',7,C['t2'])
# ---------------- OG ----------------
S.at(44,13)
zw(25,9); zw(200,9)
S.circ(0,0,8,C['wand'],z=4); S.circ(0,0,6,C['holz'],z=5); S.ax.add_patch(Circle((S.ox,S.oy),6,fc=C['holz'],alpha=0.25,ec=C['kontur'],zorder=5))
ringraum=[pol(6,a) for a in range(0,361,5)]+[pol(2.8,a) for a in range(360,-1,-5)]
S.raum_poly('Geschützkammer',ringraum)      # runder Raum um den Treppenkern, innen Ø 12 m
S.circ(0,0,2.8,C['wand'],z=7); S.spiral(0,0,1.2,40); S.door(*pol(2.8,-60),0.9,30,-1)   # Tür aus dem Kern, schlägt in die Kammer auf
for a in (100,150,250,300,340,60):
    p=pol(6,a); q=pol(8,a); S.line([p,q],c=C['papier'],lw=5,z=8); S.line([p,q],c=C['kontur'],lw=0.4,z=9)
S.txt(*pol(9.3,150),'Maulscharte',6); S.txt(*pol(9.6,300),'Maulscharte',6)
for a in (25,200):                           # Gang durch die Mauer auf den Wehrgang der Zwingermauer
    S.poly([pol(5.95,a-5.7),pol(8.05,a-4.3),pol(8.05,a+4.3),pol(5.95,a+5.7)],C['stein'],z=7,ec='none')
S.door(*pol(6.0,29.8),1.0,-65,-1); S.door(*pol(6.0,204.8),1.0,110,-1)   # Türen aus Eiche an der Innenseite, schlagen in die Kammer auf
S.txt(*pol(10.5,25),'Tür zum Wehrgang',7); S.txt(*pol(10.8,200),'Tür zum Wehrgang',7)
S.mob('Winde des äußeren Fallgitters',-1.0,3.4,2.0,1.0,C['holzd'],z=8); S.txt(0,4.9,'Winde äußeres Gitter',6)
S.line([pol(2.8,-10),pol(6.0,-10)],c=C['rot'],lw=1.2,z=8)   # Schlitz des 2. Fallgitters mit Klappe, senkrecht über dem Gitter im EG
S.mob_dreh('Winde des 2. Fallgitters',*pol(4.6,-4),1.6,0.8,86,C['holzd']); S.txt(*pol(4.6,-30),'Winde 2. Gitter',6)
for a in (150,250,340): S.mob_dreh('Geschütz auf Lafette',*pol(4.6,a),1.8,0.7,a,C['holzd'])   # drei Nachbauten, je vor einer Maulscharte
S.txt(*pol(4.4,200),'Geschütze\nauf Lafetten',6)
for a in (170,178): S.mob_rund('Pulverfass',*pol(5.3,a),0.35,C['holzd'],z=8)
S.mob_dreh('Tafel zur Geschichte des Zwingers',*pol(5.6,125),1.2,0.3,35,C['holzd'],hoch=True); S.txt(*pol(4.6,125),'Tafel',6)
S.txt(0,-12.5,'Obergeschoss · 6,0–10,5 m · Geschützkammer, Wehrgänge',11,bold=True); S.geschoss('Obergeschoss')
# ---------------- Wehrplatte ----------------
S.at(72,13)
S.circ(0,0,8,C['wand'],z=4); S.circ(0,0,7,C['holz'],z=5); S.ax.add_patch(Circle((S.ox,S.oy),7,fc=C['holz'],alpha=0.25,zorder=5))
for k in range(16):
    a=k*22.5; S.line([pol(7,a),pol(8,a)],c=C['papier'],lw=3,z=8)
S.circ(0,0,1.4,C['wand'],z=7); S.txt(0,0,'',6)
for k in range(8): x,y=pol(5.2,k*45+22.5); S.circ(x,y,0.15,C['holzd'],z=8)
S.txt(0,2.6,'Ständer des Kegeldachs',6); S.txt(0,-2.6,'Austritt der Treppe',6)
S.txt(0,-12.5,'Wehrplatte · 10,5–14 m · Zinnen, Kegeldach bis 21 m',11,bold=True); S.geschoss('Wehrplatte')
S.north(81,26,90); S.scale(2,1.2)
S.save('Burg_Detail_02_Zwingertor','ST-34 Burg, D02 Zwingertor mit Tunnel, EG, OG, Wehrplatte, möbliert, 1:50, 1 m = 30 px (Entwurf). Norden oben. Palette Leitfaden Pläne.')
