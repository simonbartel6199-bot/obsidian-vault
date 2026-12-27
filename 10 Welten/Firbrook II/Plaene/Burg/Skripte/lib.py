# ST-34 Burg · Zeichenbibliothek der Detailpläne (1 m = 30 px, Palette Leitfaden Pläne).
# Prüfung nach Leitfaden Pläne, Abschnitt 9: python3 dNN.py --pruefen (schreibt dann nichts, meldet nur).
# Was geprüft wird, muss benannt sein:
#   S.geschoss(name)                      Name des Feldes (Geschoss), steht in jeder Meldung
#   S.raum(name, x, y, w, h, fc=None)     Raum als Rechteck; S.raum_poly(name, punkte, fc=None) als Vieleck
#   S.mob(name, x, y, w, h, fc, hoch=False, bett=0, art='m')   Möbel; hoch = nicht vor Fenster;
#                                         bett = 1 (eine Langseite frei) oder 2 (beide); art 't' = Teppich
#   S.mob_rund(name, x, y, r, fc, hoch=False)
#   S.hind(name, x, y, w, h, fc)          feste Einbauten, in denen nichts stehen darf (Kamin, Schacht)
# Wände (wall), Treppen (stairs, spiral), Säulen (circ in Wandfarbe), Türen (door) und Fenster (window)
# werden beim Zeichnen von selbst aufgezeichnet.
import math, sys, numpy as np
import matplotlib; matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, Arc, Wedge, FancyArrow
from matplotlib.path import Path as _Path
C=dict(wand='#5c5442',papier='#f4f1ea',stein='#cbbfa2',holz='#c07a52',holzd='#5a3521',gruen='#8fa87a',baum='#5f8a4a',text='#1a1a1a',t2='#5a584f',t3='#7a766a',rot='#8a1216',kontur='#2a2622',wasser='#2f6b9e')
PRUEFEN='--pruefen' in sys.argv
FREI=0.75          # freier Weg in Metern (Leitfaden Pläne 9)

def _rpts(X,Y,w,h): return [(X,Y),(X+w,Y),(X+w,Y+h),(X,Y+h)]
def _kpts(X,Y,r,n=24): return [(X+r*math.cos(2*math.pi*k/n),Y+r*math.sin(2*math.pi*k/n)) for k in range(n)]

class Sheet:
    def __init__(s,w,h,title):
        s.fig=plt.figure(figsize=(w*30/100,h*30/100),dpi=100); s.ax=s.fig.add_axes([0,0,1,1])
        s.ax.set_xlim(0,w); s.ax.set_ylim(0,h); s.ax.set_aspect('equal'); s.ax.axis('off'); s.fig.patch.set_facecolor(C['papier'])
        s.ax.text(1,h-1.4,title,fontsize=20,color=C['text'],va='center',family='serif')
        s.ox=0; s.oy=0; s.felder=[]; s.feld=None; s.title=title
    # ---------- Aufzeichnung für --pruefen ----------
    def _neu(s):
        s.feld=dict(name=None,o=(s.ox,s.oy),raeume=[],moebel=[],hind=[],waende=[],tueren=[],fenster=[],zugaenge=[]); s.felder.append(s.feld)
    def _rec(s,rolle,pts,**kw):
        if s.feld is None: s._neu()
        if rolle in s.feld: s.feld[rolle].append(dict(pts=pts,**kw))
    def geschoss(s,name):
        if s.feld is None: s._neu()
        s.feld['name']=name
    def at(s,ox,oy): s.ox,s.oy=ox,oy; s._neu()
    def P(s,pts): return [(x+s.ox,y+s.oy) for x,y in pts]
    # ---------- Zeichnen ----------
    def rect(s,x,y,w,h,fc,ec=None,lw=0.8,z=2,a=1,hatch=None,rolle=None,**kw):
        if fc is not None: s.ax.add_patch(Rectangle((x+s.ox,y+s.oy),w,h,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z,alpha=a,hatch=hatch))
        if rolle: s._rec(rolle,_rpts(x+s.ox,y+s.oy,w,h),**kw)
    def poly(s,pts,fc,ec=None,lw=0.8,z=2,a=1,rolle=None,**kw):
        if fc is not None: s.ax.add_patch(Polygon(s.P(pts),closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z,alpha=a))
        if rolle: s._rec(rolle,s.P(pts),**kw)
    def wall(s,x,y,w,h): s.rect(x,y,w,h,C['wand'],lw=0.6,z=5,rolle='waende')
    def circ(s,x,y,r,fc,ec=None,lw=0.8,z=4,rolle=None,**kw):
        s.ax.add_patch(Circle((x+s.ox,y+s.oy),r,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=z))
        if rolle is None and fc==C['wand'] and r<=1.0: rolle,kw='hind',dict(name='Säule')   # nur Säulen, keine Turmkörper
        if rolle: s._rec(rolle,_kpts(x+s.ox,y+s.oy,r),**kw)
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
        if s.feld is None: s._neu()
        s.feld['tueren'].append(dict(h=(hx,hy),w=w,a=a,b=b))
    def window(s,x,y,w,d,horiz=True):
        if horiz: s.rect(x,y,w,d,C['papier'],lw=0.5,z=6,rolle='fenster'); s.line([(x,y+d/2),(x+w,y+d/2)],lw=0.6,z=7)
        else: s.rect(x,y,d,w,C['papier'],lw=0.5,z=6,rolle='fenster'); s.line([(x+d/2,y),(x+d/2,y+w)],lw=0.6,z=7)
    def spiral(s,x,y,r,turn=0):
        s.circ(x,y,r,C['stein'],z=6,rolle='hind',name='Wendeltreppe'); s.circ(x,y,0.18,C['wand'],z=8,rolle='keine')
        for k in range(12):
            a=math.radians(turn+k*30); s.line([(x+0.18*math.cos(a),y+0.18*math.sin(a)),(x+r*math.cos(a),y+r*math.sin(a))],lw=0.5,z=7)
    def stairs(s,x,y,w,l,n,horiz=True,arrow=True):
        if horiz:
            s.rect(x,y,l,w,C['stein'],lw=0.5,z=6,rolle='hind',name='Treppe',n=n)
            for k in range(1,n): s.line([(x+k*l/n,y),(x+k*l/n,y+w)],lw=0.4,z=7)
            if arrow: s.ax.annotate('',xy=(x+l-0.2+s.ox,y+w/2+s.oy),xytext=(x+0.2+s.ox,y+w/2+s.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
        else:
            s.rect(x,y,w,l,C['stein'],lw=0.5,z=6,rolle='hind',name='Treppe',n=n)
            for k in range(1,n): s.line([(x,y+k*l/n),(x+w,y+k*l/n)],lw=0.4,z=7)
    # ---------- versetzte Treppenläufe (Simon 24.12.2026: Läufe nicht übereinander, sondern versetzt) ----------
    def lauf(s,x,y,w,l,n,nach_oben_y=True):
        """Gerader Lauf, senkrecht im Blatt: Antritt unten (nach_oben_y) bzw. oben, Pfeil vom Antritt zum Austritt."""
        s.stairs(x,y,w,l,n,False,False)
        a,b=(y+0.2,y+l-0.2) if nach_oben_y else (y+l-0.2,y+0.2)
        s.ax.annotate('',xy=(s.X(x+w/2)+s.ox if hasattr(s,'X') else x+w/2+s.ox,b+s.oy),xytext=(s.X(x+w/2)+s.ox if hasattr(s,'X') else x+w/2+s.ox,a+s.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
    def auge(s,x,y,w,l,n,ankunft_oben=True,name='Treppenauge'):
        """Lauf aus dem Geschoss darunter: offenes Treppenauge mit Brüstung, Austritt mit Zugang (0,425 m vor dem Ende)."""
        s.rect(x,y,w,l,C['papier'],ec=C['t3'],lw=0.6,z=6,rolle='hind',name=name)
        for k in range(1,n): s.line([(x+0.08,y+k*l/n),(x+w-0.08,y+k*l/n)],c=C['t3'],lw=0.25,z=6.5)
        s.line([(x,y),(x,y+l)],c=C['holzd'],lw=1.2,z=7); s.line([(x+w,y),(x+w,y+l)],c=C['holzd'],lw=1.2,z=7)
        if ankunft_oben: s.line([(x,y),(x+w,y)],c=C['holzd'],lw=1.2,z=7); s.zugang('Austritt '+name,x+w/2,y+l+0.43)
        else: s.line([(x,y+l),(x+w,y+l)],c=C['holzd'],lw=1.2,z=7); s.zugang('Austritt '+name,x+w/2,y-0.43)
    def versetzt(s,k,laeufe,spuren,y0,w=1.0,erst_nord=True,lab=True):
        """Gerade Treppe über mehrere Geschosse in zwei Spuren: Lauf aus Geschoss k liegt in spuren[k%2],
        steigt abwechselnd nach +y und −y; der Lauf aus k−1 erscheint als Treppenauge. laeufe[k] = (Stufen, Länge) oder None."""
        nord=lambda i: (i%2==0)==erst_nord
        if k>0 and k-1<len(laeufe) and laeufe[k-1]:
            n,l=laeufe[k-1]; s.auge(spuren[(k-1)%2],y0,w,l,n,nord(k-1),'Treppe von unten')
        if k<len(laeufe) and laeufe[k]:
            n,l=laeufe[k]; x=spuren[k%2]; s.lauf(x,y0,w,l,n,nord(k))
            if lab: s.txt(x+w/2,y0+l+0.3 if nord(k) else y0-0.3,'↑',5)
    # ---------- benannte Räume, Möbel, Einbauten ----------
    def raum(s,name,x,y,w,h,fc=None,a=1,z=2,ec='none'):
        s.rect(x,y,w,h,fc,ec=ec,z=z,a=a,lw=0.8,rolle='raeume',name=name)
    def raum_poly(s,name,pts,fc=None,a=1,z=2,ec='none'):
        s.poly(pts,fc,ec=ec,z=z,a=a,rolle='raeume',name=name)
    def mob(s,name,x,y,w,h,fc=None,hoch=False,bett=0,art='m',ec=None,lw=0.8,z=3,a=1,zeichnen=True):
        """zeichnen=False: nur für die Prüfung (z. B. Aufstandsfläche einer Maschine, die als Sinnbild gezeichnet ist)"""
        s.rect(x,y,w,h,(C['holz'] if fc is None else fc) if zeichnen else None,ec=ec,lw=lw,z=z,a=a,rolle='moebel',name=name,hoch=hoch,bett=bett,art=art)
    def mob_rund(s,name,x,y,r,fc=None,hoch=False,z=4):
        s.circ(x,y,r,C['holz'] if fc is None else fc,z=z,rolle='moebel',name=name,hoch=hoch,bett=0,art='m')
    def mob_dreh(s,name,cx,cy,l,b,ang,fc=None,hoch=False,z=8):
        """Möbel als gedrehtes Rechteck: Mitte (cx,cy), Länge l in Richtung ang (Grad), Breite b"""
        a=math.radians(ang); ux,uy=math.cos(a)*l/2,math.sin(a)*l/2; vx,vy=-math.sin(a)*b/2,math.cos(a)*b/2
        s.poly([(cx-ux-vx,cy-uy-vy),(cx+ux-vx,cy+uy-vy),(cx+ux+vx,cy+uy+vy),(cx-ux+vx,cy-uy+vy)],C['holz'] if fc is None else fc,z=z,rolle='moebel',name=name,hoch=hoch,bett=0,art='m')
    def zugang(s,name,x,y):
        """Zugang ohne Tür (Wendeltreppe, Aufzug, Durchgang): der Punkt im Raum muss mit 0,75 m erreichbar sein"""
        if s.feld is None: s._neu()
        s.feld['zugaenge'].append(dict(name=name,p=s.P([(x,y)])[0]))
    def hind(s,name,x,y,w,h,fc=None,z=6,a=1):
        s.rect(x,y,w,h,fc,z=z,a=a,rolle='hind',name=name)
    def txt(s,x,y,t,size=9,c=None,rot=0,ha='center',bold=False):
        s.ax.text(x+s.ox,y+s.oy,t,fontsize=size,color=c or C['text'],ha=ha,va='center',rotation=rot,zorder=10,weight='bold' if bold else 'normal')
    def north(s,x,y,ang):
        a=math.radians(ang); s.ax.add_patch(FancyArrow(x,y,1.8*math.cos(a),1.8*math.sin(a),width=0.12,head_width=0.6,head_length=0.7,color=C['kontur'],zorder=10))
        s.ax.text(x+2.8*math.cos(a),y+2.8*math.sin(a),'N',fontsize=12,ha='center',va='center')
    def scale(s,x,y):
        for k in range(5): s.ax.add_patch(Rectangle((x+k,y),1,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
        s.ax.text(x,y+0.6,'0',fontsize=8); s.ax.text(x+5,y+0.6,'5 m',fontsize=8,ha='center'); s.ax.text(x+6,y+0.12,'1 : 50 · 1 m = 30 px',fontsize=8,va='center')
    def save(s,fn,comment):
        if '--liste' in sys.argv:   # Geschosse, Räume, Treppen, Wendeltreppen und Türen in Blattkoordinaten je Geschoss (für die Koordinatentabellen im Bauwerksbuch)
            import json
            out=[]
            for F in s.felder:
                ox,oy=F.get('o',(0,0)); L=lambda pts:[(round(x-ox,3),round(y-oy,3)) for x,y in pts]
                out.append(dict(name=F['name'],raeume=[dict(name=r['name'],pts=L(r['pts'])) for r in F['raeume']],
                    hind=[dict(name=h.get('name'),n=h.get('n'),pts=L(h['pts'])) for h in F['hind'] if h.get('name') in ('Treppe','Wendeltreppe')],
                    tueren=[dict(h=L([d['h']])[0],w=d['w']) for d in F['tueren']]))
            print(json.dumps(out,ensure_ascii=False)); return
        if PRUEFEN:
            m=pruefe(s); print("\n".join(m)); print(f"{len(m)} Befunde"); return
        s.fig.savefig(fn+'.svg'); s.fig.savefig(fn+'.png',dpi=55)
        t=open(fn+'.svg').read().replace('<!DOCTYPE','<!-- '+comment+' -->\n<!DOCTYPE',1); open(fn+'.svg','w').write(t)

class MSheet(Sheet):
    """Sheet mit Spiegelung je Feld: at(ox,oy,mw) spiegelt x -> mw - x (für richtige Händigkeit)."""
    mw=None
    def at(s,ox,oy,mw=None): s.ox,s.oy,s.mw=ox,oy,mw; s._neu()
    def X(s,x): return x if s.mw is None else s.mw-x
    def P(s,pts): return [(s.X(x)+s.ox,y+s.oy) for x,y in pts]
    def rect(s,x,y,w,h,fc,ec=None,lw=0.8,z=2,a=1,hatch=None,rolle=None,**kw):
        xx=x if s.mw is None else s.mw-x-w
        Sheet.rect(s,xx,y,w,h,fc,ec,lw,z,a,hatch,rolle,**kw)
    def circ(s,x,y,r,fc,ec=None,lw=0.8,z=4,rolle=None,**kw): Sheet.circ(s,s.X(x),y,r,fc,ec,lw,z,rolle,**kw)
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

# =====================================================================================
# Prüfung nach Leitfaden Pläne, Abschnitt 9 (Raster 5 cm, je Feld getrennt)
# =====================================================================================
RES=0.05
def _maske(pts,gx,gy):
    """Rasterzellen (Mittelpunkte gx, gy) innerhalb des Vielecks pts."""
    p=np.array(pts); x0,y0=p.min(0); x1,y1=p.max(0)
    m=np.zeros(gx.shape,bool)
    ix=(gx[0]>=x0-RES)&(gx[0]<=x1+RES); iy=(gy[:,0]>=y0-RES)&(gy[:,0]<=y1+RES)
    if not ix.any() or not iy.any(): return m
    sx,sy=np.where(ix)[0],np.where(iy)[0]
    sub=np.column_stack([gx[np.ix_(sy,sx)].ravel(),gy[np.ix_(sy,sx)].ravel()])
    m[np.ix_(sy,sx)]=_Path(pts).contains_points(sub).reshape(len(sy),len(sx))
    return m

def _fmt(v): return f"{v:.2f}".replace(".",",")

def pruefe(S):
    from scipy import ndimage as nd
    meld=[]
    for F in S.felder:
        if not F['raeume'] and not F['moebel']: continue
        gname=F['name'] or 'ohne Namen'
        if not F['raeume']: meld.append(f"{gname}: Möbel gezeichnet, aber kein Raum benannt"); continue
        allp=np.array([p for k in ('raeume','moebel','hind','waende') for o in F[k] for p in o['pts']])
        x0,y0=allp.min(0)-1.5; x1,y1=allp.max(0)+1.5
        xs=np.arange(x0+RES/2,x1,RES); ys=np.arange(y0+RES/2,y1,RES); gx,gy=np.meshgrid(xs,ys)
        def zelle(px,py):
            i,j=int((py-y0)/RES),int((px-x0)/RES)
            return (i,j) if 0<=i<gx.shape[0] and 0<=j<gx.shape[1] else None
        # Räume
        rid=np.full(gx.shape,-1); rm=[]
        for k,r in enumerate(F['raeume']):
            m=_maske(r['pts'],gx,gy); rm.append(m)
            if (m&(rid>=0)).sum()>4:
                andere={F['raeume'][q]['name'] for q in np.unique(rid[m&(rid>=0)])}
                meld.append(f"{gname}: Raum {r['name']} überschneidet sich mit {', '.join(sorted(andere))}")
            rid[m&(rid<0)]=k
        def rname(k): return F['raeume'][k]['name']
        # Hindernisse
        hm=np.zeros(gx.shape,bool); hl=[]
        for o in F['hind']+[dict(o,name='Wand') for o in F['waende']]:
            if o.get('name') is None: continue
            m=_maske(o['pts'],gx,gy)
            if o['name']=='Wand': m&=rid<0          # ein benannter Raum geht vor: Durchgänge durch dicke Mauern sind frei
            hl.append((o['name'],m)); hm|=m
        # Möbel
        ML=[]
        for o in F['moebel']:
            m=_maske(o['pts'],gx,gy)
            c=np.array(o['pts']).mean(0); z=zelle(*c); k=rid[z] if z else -1
            ML.append(dict(o,m=m,raum=k,c=c))
        # Türen: Räume beidseits, Zugangspunkte, Schwenkbereich
        TU=[]
        for t in F['tueren']:
            hx,hy=t['h']; a,b,w=t['a'],t['b'],t['w']
            cx,cy=hx+w/2*math.cos(a),hy+w/2*math.sin(a); nx,ny=-math.sin(a),math.cos(a)
            seiten=[]
            for sg in (1,-1):
                for d in np.arange(0.15,4.0,0.05):     # ab 15 cm: Türen an gekrümmten Wänden
                    z=zelle(cx+sg*nx*d,cy+sg*ny*d)
                    if z and rid[z]>=0:
                        d0=d                                   # zurück bis zur Raumkante
                        while d0>0.01:
                            z0=zelle(cx+sg*nx*(d0-0.05),cy+sg*ny*(d0-0.05))
                            if not z0 or rid[z0]!=rid[z]: break
                            d0-=0.05
                        dd=d0+FREI/2+0.05; seiten.append((rid[z],(cx+sg*nx*dd,cy+sg*ny*dd))); break
            if not seiten:
                treppe=any(o.get('name') in ('Treppe','Wendeltreppe') and min(math.hypot(px-cx,py-cy) for px,py in o['pts'])<1.6 for o in F['hind'])
                if not treppe: meld.append(f"{gname}: Tür bei {_fmt(cx)}|{_fmt(cy)} führt in keinen benannten Raum")   # Pforten direkt auf eine Treppe sind erlaubt
            # Schwenkbereich als Viertelkreis
            ang=np.arctan2(gy-hy,gx-hx); rr=np.hypot(gx-hx,gy-hy)
            d1=(ang-a)%(2*math.pi); d2=(b-a)%(2*math.pi)
            sek=(rr<=w)&(((d2<=math.pi)&(d1<=d2))|((d2>math.pi)&((d1>=d2)|(d1==0))))
            TU.append(dict(t,c=(cx,cy),seiten=seiten,sek=sek))
        for t in TU:
            for n,m in hl:
                if n!='Wand' and (t['sek']&m).sum()>2: meld.append(f"{gname}: Tür bei {_fmt(t['c'][0])}|{_fmt(t['c'][1])} schlägt in {n}")
        # Möbel einzeln
        for o in ML:
            if o['m'].sum()==0: meld.append(f"{gname}: {o['name']} ohne Fläche"); continue
            if o['raum']<0: meld.append(f"{gname}: {o['name']} bei {_fmt(o['c'][0])}|{_fmt(o['c'][1])} steht in keinem benannten Raum"); continue
            wo=f"{gname} · {rname(o['raum'])}"
            aus=(o['m']&~rm[o['raum']]).sum()
            if aus>2: meld.append(f"{wo}: {o['name']} ragt aus dem Raum ({aus*RES*RES:.2f} m²)".replace(".",","))
            if o['art']=='t': continue
            for t in TU:
                if (o['m']&t['sek']).sum()>2: meld.append(f"{wo}: {o['name']} im Schwenkbereich der Tür bei {_fmt(t['c'][0])}|{_fmt(t['c'][1])}")
            for n,m in hl:
                if n!='Wand' and (o['m']&m).sum()>2: meld.append(f"{wo}: {o['name']} steht in {n}")
            if o['hoch']:
                for f in F['fenster']:
                    fm=_maske(f['pts'],gx,gy); fm=nd.binary_dilation(fm,iterations=int(0.6/RES))
                    if (o['m']&fm).sum()>2: meld.append(f"{wo}: {o['name']} (hoch) vor einem Fenster")
        mm=[o for o in ML if o['art']!='t' and o['raum']>=0]
        for i,p in enumerate(mm):
            for q in mm[i+1:]:
                if (p['m']&q['m']).sum()>2: meld.append(f"{gname} · {rname(p['raum'])}: {p['name']} und {q['name']} überschneiden sich")
        # Wege je Raum: Scheibe Ø 0,75 m muss alle Türen und Bettseiten verbinden
        mob_all=np.zeros(gx.shape,bool)
        for o in mm: mob_all|=o['m']
        for k in range(len(F['raeume'])):
            frei=rm[k]&~hm&~mob_all
            if not frei.any(): continue
            ok=nd.distance_transform_edt(frei)*RES>=FREI/2
            lab,_=nd.label(ok)
            ziele=[]
            for t in TU:
                for kk,p in t['seiten']:
                    if kk==k: ziele.append((f"Tür bei {_fmt(t['c'][0])}|{_fmt(t['c'][1])}",p,True))
            for zg in F.get('zugaenge',[]):
                z=zelle(*zg['p'])
                if z and rid[z]==k: ziele.append((f"Zugang {zg['name']}",tuple(zg['p']),True))
            for o in mm:
                if o['raum']!=k or not o['bett']: continue
                pts=np.array(o['pts']); xa,ya=pts.min(0); xb,yb=pts.max(0); d=FREI/2+0.05
                if xb-xa>=yb-ya: sp=[((xa+xb)/2,ya-d),((xa+xb)/2,yb+d)]
                else: sp=[(xa-d,(ya+yb)/2),(xb+d,(ya+yb)/2)]
                ziele.append((o['name'],sp,o['bett']))
            def komp(p):
                z=zelle(*p)
                if not z: return 0
                i,j=z; r=int(0.2/RES)
                win=lab[max(0,i-r):i+r+1,max(0,j-r):j+r+1]; v=win[win>0]
                return int(np.bincount(v).argmax()) if v.size else 0
            tz=[(n,komp(p)) for n,p,_ in ziele if isinstance(p,tuple)]
            for n,c in tz:
                if c==0: meld.append(f"{gname} · {rname(k)}: vor {'der ' if n.startswith('Tür') else 'dem '}{n} kein Platz für {_fmt(FREI)} m")
            ks={c for _,c in tz if c}
            if len(ks)>1: meld.append(f"{gname} · {rname(k)}: kein freier Weg von {_fmt(FREI)} m zwischen allen Türen und Zugängen ({len(ks)} getrennte Bereiche: "+'; '.join(sorted({n for n,c in tz if c}))+')')
            haupt=max(ks,key=lambda c:sum(1 for _,x in tz if x==c)) if ks else 0
            # Treppen im Raum: ein Antritt muss mit 0,75 m erreichbar sein
            for o in F['hind']:
                if o.get('name') not in ('Treppe','Wendeltreppe'): continue
                pts=np.array(o['pts']); c=pts.mean(0); z=zelle(*c)
                if not z or rid[z]!=k: continue
                d=FREI/2+0.05
                if o['name']=='Wendeltreppe':
                    r=np.hypot(*(pts[0]-c)); kand=[(c[0]+(r+d)*math.cos(math.radians(g)),c[1]+(r+d)*math.sin(math.radians(g))) for g in range(0,360,15)]
                else:
                    xa,ya=pts.min(0); xb,yb=pts.max(0)
                    kand=[(xa-d,(ya+yb)/2),(xb+d,(ya+yb)/2)] if xb-xa>=yb-ya else [((xa+xb)/2,ya-d),((xa+xb)/2,yb+d)]
                if not any(komp(p) and (komp(p)==haupt or not ks) for p in kand):
                    meld.append(f"{gname} · {rname(k)}: {o['name']} bei {_fmt(c[0])}|{_fmt(c[1])} nicht mit {_fmt(FREI)} m erreichbar")
            for n,sp,need in [z for z in ziele if not isinstance(z[1],tuple)]:
                erreicht=sum(1 for p in sp if komp(p) and (komp(p)==haupt or not ks))
                if erreicht<need: meld.append(f"{gname} · {rname(k)}: {n} – {'Langseite' if need==1 else 'beide Langseiten'} nicht mit {_fmt(FREI)} m erreichbar")
    return meld

