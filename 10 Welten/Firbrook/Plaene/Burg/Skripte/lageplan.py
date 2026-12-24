# ST-34 Burg · Lageplan (Entwurf)
# Aufruf im Ordner Plaene/Burg/Skripte:  python3 lageplan.py   [--png  zusätzlich eine Vorschau Burg_Lageplan.png hier im Ordner]
# Schreibt ../Plaene/Burg_Lageplan.svg.
#
# Maßstab 1 : 200, 1 m = 10 px (Leitfaden Pläne, Abschnitt 2: Lageplan).
# Quellen, alle dauerhaft im Vault (keine Zwischendateien, nichts aus /tmp):
#   ../../Stadtplan_Skript.py   BURG (Mittelpunkt), _burgweg() mit BURGWEG_STEIGUNG (Verlauf des Burgwegs) und
#                               _BG (Umrisse aller Bauten, Mauern, Wehrgänge, Rampen). Der Stadtplan ist die Quelle;
#                               ändert sich dort die Burg oder der Burgweg, zieht dieser Plan beim nächsten Lauf mit.
#   trees.json                  Bäume im Burggarten, lokal (u, v, Radius in m)
# Koordinaten: Karte in Metern (x nach Osten, y nach Süden); im Plan relativ zu BURG, Norden oben.
# Lokales Achsenkreuz der Burg (u, v): u entlang 135° der Karte, v senkrecht dazu (wie in den Detailplänen).
#
# Palette (Leitfaden Pläne, Abschnitt 3; Bautöne aus dem Stadtplan):
#   #f4f1ea Papier              #2a2622 Kontur              #1a1a1a Schrift          #5a584f Schrift 2. Ebene
#   #5f8a4a Bäume, Hangwald     #8fa87a Burggarten          #cbbfa2 Burgweg, Rampen
#   #a9a396 Bruchsteinbau       #cfc8b8 Putzbau             #9c968a Burghof          #e9e2d2 überdachter Gang
#   #7a756a Mauer               #a0522d Wehrgang, Zugbrücke #8a8170 Halsgraben       #c9c3a8 Friedhof
#   #d8c99a Brunnenhaus
import json, math, re, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrow, Patch
from matplotlib.path import Path
from scipy.ndimage import distance_transform_edt

# ---- Quellen aus dem Stadtplan-Skript lesen ----
SRC = open('../../Stadtplan_Skript.py', encoding='utf-8').read()
def _hole(muster, name):
    m = re.search(muster, SRC, re.S | re.M)
    if not m: sys.exit(f'Stadtplan_Skript.py: {name} nicht gefunden – Lageplan nicht gezeichnet')
    return m.group(0) if name != '_BG' else m.group(1)
_ns = {'np': np, 'math': math}
exec(_hole(r'^BURG = \(.*?\)$', 'BURG'), _ns)
exec(_hole(r'^BURGWEG_STEIGUNG = .*?$', 'BURGWEG_STEIGUNG'), _ns)
exec(_hole(r'^def _burgweg\(.*?\n    return np\.array\(pts\)$', '_burgweg'), _ns)
BG = json.loads(_hole(r"^_BG = json\.loads\(r'''(.*?)'''\)", '_BG'))
BWP = _ns['_burgweg']()                                   # Burgweg in Kartenkoordinaten, vom Fuß bis r = 120 m vor der Burg
B = np.array(_ns['BURG'], float)
T = json.load(open('trees.json')) + [[-38, 5, 4.5], [76, 4, 4], [86, 9, 3.5]]   # Bäume; die drei letzten: Hoflinde, zwei Bäume an der Vorburg

U = np.array([math.cos(math.radians(135)), math.sin(math.radians(135))]); V = np.array([-U[1], U[0]])
L = lambda u, v: U * u + V * v                                            # lokal (u, v) -> Karte relativ zu B
w = lambda P: np.array([[p[0] - B[0], -(p[1] - B[1])] for p in P])        # Karte -> Plan (Osten rechts, Norden oben)

# ---- Blatt: 380 x 340 m, 1 m = 10 px ----
x0, x1 = -190, 190; y0, y1 = -150, 190
W = (x1 - x0) * 10; H = (y1 - y0) * 10
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.axis('off')
fig.patch.set_facecolor('#f4f1ea')

# ---- Burggarten innerhalb des Zwingers, Hangwald als 30-m-Saum außen ----
t = np.linspace(0, 2 * np.pi, 240, endpoint=False); j = 1 + 0.07 * np.sin(3 * t + 0.5) + 0.05 * np.sin(5 * t + 1.3)
ZW = np.array([L(120 * a * math.cos(b), 85 * a * math.sin(b)) for a, b in zip(j, t)]) * [1, -1]
gx, gy = np.meshgrid(np.arange(x0, x1, 1.0), np.arange(y0, y1, 1.0))
inz = Path(ZW).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
d = distance_transform_edt(~inz)
ax.contourf(gx, gy, d, [0.01, 30], colors=['#5f8a4a'], alpha=0.55)       # Hangwald
ax.add_patch(Polygon(ZW, closed=True, fc='#8fa87a', ec='none', alpha=0.9)) # Burggarten

# ---- Burgweg, 6 m, bis zum Halsgraben (Rest liegt unter Rampen und Torhaus) ----
_r = np.hypot(*(BWP - B).T); _k = int(np.argmax(_r < 150))
bw = w(BWP[:_k + 1]); ax.plot(bw[:, 0], bw[:, 1], color='#cbbfa2', lw=6 * 10 * 0.72, solid_capstyle='butt', zorder=2)

# ---- Linien aus dem Stadtplan: Mauern, Wehrgänge, Rampen ----
for c, b_, k, p in BG['L']:
    P = w(p); rampe = 'Rampe' in k
    ax.plot(P[:, 0], P[:, 1], color='#cbbfa2' if rampe else c, lw=float(b_) * 7.2, zorder=3 if rampe else 5, solid_capstyle='butt')

# ---- Flächen aus dem Stadtplan: Bauten, Hof, Gänge, Graben, Friedhof ----
for f, k, o, sw, da, p in BG['G']:
    ax.add_patch(Polygon(w(p), closed=True, fc=f, ec='#2a2622', lw=1.2, alpha=o, zorder=4 if 'Hof' in k else 6))

# ---- Schalentürme an der Zwingermauer (Regelform D19), sieben Stück ----
for a in (25, 77, 136, 186, 230, 282, 335):
    tt = math.radians(a); jj = 1 + 0.07 * math.sin(3 * tt + 0.5) + 0.05 * math.sin(5 * tt + 1.3)
    u, v = 120 * jj * math.cos(tt), 85 * jj * math.sin(tt)
    n = np.array([u / 120 ** 2, v / 85 ** 2]); n /= np.hypot(*n); tg = np.array([-n[1], n[0]])
    P = np.array([L(*(np.array([u, v]) + 4.5 * (math.cos(q) * tg + math.sin(q) * n))) for q in np.linspace(0, math.pi, 13)]) * [1, -1]
    ax.add_patch(Polygon(P, closed=True, fc='#a9a396', ec='#2a2622', lw=1.2, zorder=6))

# ---- Bäume ----
for u, v, r in T:
    c = L(u, v) * [1, -1]; ax.add_patch(plt.Circle(c, r, fc='#5f8a4a', ec='#2a2622', lw=0.6, alpha=0.85, zorder=7))

# ---- Beschriftung neben den Bauten (lokal u, v; du/dv = Versatz) ----
def lab(u, v, s, du=0, dv=0, size=11, c='#1a1a1a'):
    p = L(u + du, v + dv) * [1, -1]
    ax.text(p[0], p[1], s, fontsize=size, color=c, ha='center', va='center', zorder=9, bbox=dict(fc='#f4f1ea', ec='none', alpha=0.75, pad=1))
tor = w([g for g in BG['G'] if 'Torhaus' in g[1]][0][5]).mean(0)
ax.text(tor[0] + 14, tor[1] + 10, 'Torhaus mit Zugbrücke', fontsize=11, zorder=9, bbox=dict(fc='#f4f1ea', ec='none', alpha=.75, pad=1))
_sicht = bw[(bw[:, 0] > x0 + 20) & (bw[:, 0] < x1 - 20) & (bw[:, 1] < y1 - 30)]; bwl = _sicht[len(_sicht) // 4]   # Punkt des Burgwegs im Blatt
ax.text(bwl[0], bwl[1] - 9, 'Burgweg', fontsize=11, style='italic', zorder=9, bbox=dict(fc='#f4f1ea', ec='none', alpha=.75, pad=1))
lab(100, 4, 'Vorburgtor', dv=-14); lab(64, -12, 'Burgschenke', dv=-14); lab(70, 20, 'Museumskasse', dv=12); lab(42, 8, 'Marstall', du=-2, dv=12)
lab(6, -6, 'Bergfried', dv=-12, size=12); lab(-30, 0, 'Hof', size=10)
for i, (u, v) in enumerate([(-12, -24), (-34, -28), (-50, -12), (-38, 22), (-14, 26), (20, -22)], 1): lab(u, v, 'W%d' % i, size=10, dv=(-5 if i == 6 else 0))
lab(2, -54, 'Jugendherberge', dv=-12); lab(-86, -30, 'Kapelle', dv=-12); lab(-64, 22, 'Festsaal', dv=12); lab(34, -56, 'Burgvogtei', dv=-12)
lab(-117, 19, 'Zwingertor', du=-14, dv=14); lab(-10, 74, 'Rampen', size=10); lab(-40, -66, 'Streuobst', du=-10, dv=6, size=10, c='#5a584f')
ax.text(101, 33, 'Friedhof', fontsize=9, zorder=9)

# ---- Nordpfeil, Maßstabsleiste 50 m ----
ax.add_patch(FancyArrow(x1 - 25, y0 + 25, 0, 22, width=1.2, head_width=6, head_length=7, color='#2a2622', zorder=10)); ax.text(x1 - 25, y0 + 56, 'N', ha='center', fontsize=14, zorder=10)
for k in range(5): ax.add_patch(plt.Rectangle((x0 + 15 + k * 10, y0 + 15), 10, 2.5, fc='#2a2622' if k % 2 == 0 else '#f4f1ea', ec='#2a2622', lw=0.8, zorder=10))
ax.text(x0 + 15, y0 + 21, '0', fontsize=9); ax.text(x0 + 65, y0 + 21, '50 m', fontsize=9, ha='center')

# ---- Legende (mehr als fünf Farben tragen Bedeutung) ----
LEG = [('#a9a396', 'Bruchsteinbau'), ('#cfc8b8', 'Putzbau'), ('#9c968a', 'Burghof'), ('#e9e2d2', 'überdachter Gang'),
       ('#7a756a', 'Mauer mit Zinnen'), ('#a0522d', 'Wehrgang, Zugbrücke'), ('#8a8170', 'Halsgraben'), ('#c9c3a8', 'Friedhof'),
       ('#cbbfa2', 'Burgweg, Rampen'), ('#8fa87a', 'Burggarten'), ('#5f8a4a', 'Bäume, Hangwald')]
ax.legend(handles=[Patch(fc=c, ec='#2a2622', lw=0.6, label=s) for c, s in LEG], loc='upper right', fontsize=13, frameon=True,
          facecolor='#f4f1ea', edgecolor='#2a2622', title='Legende', title_fontsize=14).set_zorder(11)

# ---- Titel ----
ax.text(x0 + 15, y1 - 12, 'ST-34 Burg · Lageplan · 1 : 200 · 1 m = 10 px (Entwurf)', fontsize=16, zorder=10)
ax.text(x0 + 15, y1 - 22, 'W1–W6 Wohntürme · Burg und Burgweg aus dem Stadtplan', fontsize=10, color='#5a584f', zorder=10)

fig.savefig('../Plaene/Burg_Lageplan.svg')
if '--png' in sys.argv: fig.savefig('Burg_Lageplan.png', dpi=40)
print('Burgweg', round(float(np.sum(np.hypot(*np.diff(BWP, axis=0).T)))), 'm, im Plan', len(bw), 'Punkte; Bauten', len(BG['G']), '; Linien', len(BG['L']))
