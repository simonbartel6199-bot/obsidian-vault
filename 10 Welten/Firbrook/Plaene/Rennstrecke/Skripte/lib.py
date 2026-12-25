# ST-44 Rennstrecke · Zeichenbibliothek der Detailpläne (1 m = 30 px, Palette Leitfaden Pläne); gleiche Bibliothek wie Plaene/Burg/Skripte/lib.py.
import math, json, sys, numpy as np
import matplotlib; matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, Arc, Wedge, FancyArrow
C=dict(wand='#5c5442',papier='#f4f1ea',stein='#cbbfa2',holz='#c07a52',holzd='#5a3521',gruen='#8fa87a',baum='#5f8a4a',text='#1a1a1a',t2='#5a584f',t3='#7a766a',rot='#8a1216',kontur='#2a2622',wasser='#2f6b9e')
class Sheet:
    def __init__(s,w,h,title):
        s.fig=plt.figure(figsize=(w*30/100,h*30/100),dpi=100); s.ax=s.fig.add_axes([0,0,1,1])
        s.ax.set_xlim(0,w); s.ax.set_ylim(0,h); s.ax.set_aspect('equal'); s.ax.axis('off'); s.fig.patch.set_facecolor(C['papier'])
        s.ax.text(1,h-1.4,title,fontsize=20,color=C['text'],va='center',family='serif')
        s.ox=0; s.oy=0; s.felder=[]; s.texte=[]
    def at(s,ox,oy): s.ox,s.oy=ox,oy
    def P(s,pts): return [(x+s.ox,y+s.oy) for x,y in pts]
    def rect(s,x,y,w,h,fc,ec=None,lw=0.8,z=2,a=1,hatch=None):
        s.ax.add_patch(Rectangle((x+s.ox,y+s.oy),w,h,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z,alpha=a,hatch=hatch))
    def poly(s,pts,fc,ec=None,lw=0.8,z=2,a=1):
        s.ax.add_patch(Polygon(s.P(pts),closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z,alpha=a))
    def wall(s,x,y,w,h): s.rect(x,y,w,h,C['wand'],lw=0.6,z=5)
    def circ(s,x,y,r,fc,ec=None,lw=0.8,z=4): s.ax.add_patch(Circle((x+s.ox,y+s.oy),r,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z))
    def line(s,pts,c=None,lw=0.8,z=6,ls='-'):
        p=np.array(s.P(pts)); s.ax.plot(p[:,0],p[:,1],color=c or C['kontur'],lw=lw,zorder=z,ls=ls)
    def door(s,x,y,w,ang,side=1,z=7):
        """Tür: Angelpunkt (x,y), Breite w, ang = Richtung der Öffnung (Grad), side = Aufschlag links(1)/rechts(-1)"""
        a=math.radians(ang); hx,hy=x+s.ox,y+s.oy
        ex,ey=hx+w*math.cos(a),hy+w*math.sin(a)
        s.ax.plot([hx,ex],[hy,ey],color=C['papier'],lw=3.5,zorder=z-1,solid_capstyle='butt')   # Öffnung
        b=a+side*math.pi/2; s.ax.plot([hx,hx+w*math.cos(b)],[hy,hy+w*math.sin(b)],color=C['kontur'],lw=1.2,zorder=z)
        t1,t2=sorted([math.degrees(a),math.degrees(b)])
        if t2-t1>180: t1,t2=t2,t1+360
        s.ax.add_patch(Arc((hx,hy),2*w,2*w,theta1=t1,theta2=t2,color=C['kontur'],lw=0.6,ls='--',zorder=z))
    def window(s,x,y,w,d,horiz=True):
        if horiz: s.rect(x,y,w,d,C['papier'],lw=0.5,z=6); s.line([(x,y+d/2),(x+w,y+d/2)],lw=0.6,z=7)
        else: s.rect(x,y,d,w,C['papier'],lw=0.5,z=6); s.line([(x+d/2,y),(x+d/2,y+w)],lw=0.6,z=7)
    def spiral(s,x,y,r,turn=0):
        s.circ(x,y,r,C['stein'],z=6); s.circ(x,y,0.18,C['wand'],z=8)
        for k in range(12):
            a=math.radians(turn+k*30); s.line([(x+0.18*math.cos(a),y+0.18*math.sin(a)),(x+r*math.cos(a),y+r*math.sin(a))],lw=0.5,z=7)
    def stairs(s,x,y,w,l,n,horiz=True,arrow=True):
        s.rect(x,y,w if horiz else l,l if horiz else w,C['stein'],lw=0.5,z=6) if False else None
        if horiz:
            s.rect(x,y,l,w,C['stein'],lw=0.5,z=6)
            for k in range(1,n): s.line([(x+k*l/n,y),(x+k*l/n,y+w)],lw=0.4,z=7)
            if arrow: s.ax.annotate('',xy=(x+l-0.2+s.ox,y+w/2+s.oy),xytext=(x+0.2+s.ox,y+w/2+s.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
        else:
            s.rect(x,y,w,l,C['stein'],lw=0.5,z=6)
            for k in range(1,n): s.line([(x,y+k*l/n),(x+w,y+k*l/n)],lw=0.4,z=7)
    def txt(s,x,y,t,size=9,c=None,rot=0,ha='center',bold=False):
        s.texte.append((x+s.ox,y+s.oy,t))
        s.ax.text(x+s.ox,y+s.oy,t,fontsize=size,color=c or C['text'],ha=ha,va='center',rotation=rot,zorder=10,weight='bold' if bold else 'normal')
    def north(s,x,y,ang):
        a=math.radians(ang); s.ax.add_patch(FancyArrow(x,y,1.8*math.cos(a),1.8*math.sin(a),width=0.12,head_width=0.6,head_length=0.7,color=C['kontur'],zorder=10))
        s.ax.text(x+2.8*math.cos(a),y+2.8*math.sin(a),'N',fontsize=12,ha='center',va='center')
    def scale(s,x,y):
        for k in range(5): s.ax.add_patch(Rectangle((x+k,y),1,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
        s.ax.text(x,y+0.6,'0',fontsize=8); s.ax.text(x+5,y+0.6,'5 m',fontsize=8,ha='center'); s.ax.text(x+6,y+0.12,'1 : 50 · 1 m = 30 px',fontsize=8,va='center')
    # ---- Raumliste (Simon, 25.12.2026): Räume der Felder für die Weltdatenbank; zeichnet nichts ----
    def feld(s,name,f=1,dx=0,dy=0,gebaeude=None):
        """Neues Feld nach S.at(): name = Geschoss, f = Maßstab des Felds (1 bei 1 : 50, 0,5 bei 1 : 100 …),
        dx, dy = Ursprung der Koordinaten des Bauwerksbuchs im Feld (Meter des Baus); gebaeude = Bau, sonst aus dem Blatttitel."""
        s.felder.append(dict(name=name,gebaeude=gebaeude,f=f,dx=dx,dy=dy,ox=s.ox,oy=s.oy,raeume=[]))
    def raum(s,name,x0,x1,y0,y1):
        """Raum als Rechteck in Metern des Baus (wie die Koordinatentabelle im Bauwerksbuch)."""
        s.raum_poly(name,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    def raum_poly(s,name,pts):
        s.felder[-1]['raeume'].append(dict(name=name,pts=[(float(x),float(y)) for x,y in pts]))
    def _blatt(s,F,x,y): return (F['ox']+F['f']*(x-F['dx']),F['oy']+F['f']*(y-F['dy']))
    def _pruefen(s):
        """Jeder Raum braucht eine Beschriftung im Plan innerhalb seiner Fläche (sonst stimmen Lage oder Feld nicht)."""
        from matplotlib.path import Path
        b=0
        for F in s.felder:
            for r in F['raeume']:
                Q=[s._blatt(F,x,y) for x,y in r['pts']]; P=Path(Q); tol=0.6   # Beschriftung darf 0,6 Blatteinheiten neben der Fläche stehen
                x0,x1=min(q[0] for q in Q)-tol,max(q[0] for q in Q)+tol; y0,y1=min(q[1] for q in Q)-tol,max(q[1] for q in Q)+tol
                if not any(P.contains_point((x,y)) or (x0<=x<=x1 and y0<=y<=y1 and P.contains_point((x,y),radius=2*tol)) for x,y,_ in s.texte):
                    b+=1; print(f"Befund {F['name']}: {r['name']} – keine Beschriftung des Plans in der Fläche")
        print(f"{b} Befunde, {sum(len(F['raeume']) for F in s.felder)} Räume in {len(s.felder)} Feldern")
    def save(s,fn,comment):
        if '--liste' in sys.argv:
            print(json.dumps([dict(name=F['name'],gebaeude=F['gebaeude'],raeume=F['raeume'],hind=[],tueren=[]) for F in s.felder],ensure_ascii=False)); return
        if '--pruefen' in sys.argv: s._pruefen(); return
        s.fig.savefig(fn+'.svg'); s.fig.savefig(fn+'.png',dpi=55)
        t=open(fn+'.svg').read().replace('<!DOCTYPE','<!-- '+comment+' -->\n<!DOCTYPE',1); open(fn+'.svg','w').write(t)

class MSheet(Sheet):
    """Sheet mit Spiegelung je Feld: at(ox,oy,mw) spiegelt x -> mw - x (für richtige Händigkeit)."""
    mw=None
    def at(s,ox,oy,mw=None): s.ox,s.oy,s.mw=ox,oy,mw
    def X(s,x): return x if s.mw is None else s.mw-x
    def P(s,pts): return [(s.X(x)+s.ox,y+s.oy) for x,y in pts]
    def rect(s,x,y,w,h,fc,ec=None,lw=0.8,z=2,a=1,hatch=None):
        xx=x if s.mw is None else s.mw-x-w
        Sheet.rect(s,xx,y,w,h,fc,ec,lw,z,a,hatch)
    def circ(s,x,y,r,fc,ec=None,lw=0.8,z=4): Sheet.circ(s,s.X(x),y,r,fc,ec,lw,z)
    def door(s,x,y,w,ang,side=1,z=7):
        if s.mw is None: return Sheet.door(s,x,y,w,ang,side,z)
        Sheet.door(s,s.mw-x,y,w,180-ang,-side,z)
    def window(s,x,y,w,d,horiz=True):
        if s.mw is None: return Sheet.window(s,x,y,w,d,horiz)
        m=s.mw; s.mw=None
        if horiz: Sheet.window(s,m-x-w,y,w,d,True)
        else: Sheet.window(s,m-x-d,y,w,d,False)
        s.mw=m
    def stairs(s,x,y,w,l,n,horiz=True,arrow=True):
        if s.mw is None: return Sheet.stairs(s,x,y,w,l,n,horiz,arrow)
        m=s.mw; s.mw=None
        if horiz:
            Sheet.stairs(s,m-x-l,y,w,l,n,True,False)
            if arrow: s.ax.annotate('',xy=(m-x-l+0.2+s.ox,y+w/2+s.oy),xytext=(m-x-0.2+s.ox,y+w/2+s.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
        else: Sheet.stairs(s,m-x-w,y,w,l,n,False,arrow)
        s.mw=m
    def txt(s,x,y,t,size=9,c=None,rot=0,ha='center',bold=False):
        if s.mw is not None and ha=='left': ha='right'
        Sheet.txt(s,s.X(x),y,t,size,c,rot,ha,bold)
