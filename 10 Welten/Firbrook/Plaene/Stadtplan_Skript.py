#!/usr/bin/env python3
"""Stadtplan der Stadt, vollständig: Stufe a (Gelände), b (Verkehr), c (Altstadt), d (Stadtteile).
1 Einheit = 1 m. Blatt 24 x 24 km, Norden oben, Nullpunkt oben links.
Aufruf: python3 Stadtplan_Skript.py  ->  schreibt Stadtplan.svg in denselben Ordner wie das Skript.
Benötigt: Python 3, numpy, scipy, matplotlib. Keine weiteren Eingabedateien.
Deterministisch (fester Zufallsstartwert 20261115): Jeder Lauf erzeugt dieselbe Karte, Byte für Byte."""
import numpy as np, json, math, re
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
KG_PARZELLEN = []   # Parzellen der Kleingartenanlagen (Entwurf), je (Stadtteil, Anlage)

rng = np.random.default_rng(20261115)
W = H = 24000
G = 50                      # Rasterweite 50 m
nx, ny = W // G + 1, H // G + 1
xs = np.arange(nx) * G
ys = np.arange(ny) * G
X, Y = np.meshgrid(xs, ys)

def smooth_noise(sigma_m, amp):
    n = rng.standard_normal((ny, nx))
    n = ndimage.gaussian_filter(n, sigma_m / G)
    return n / n.std() * amp

def poly_mask(pts):
    p = Path(pts)
    return p.contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(ny, nx)

def blob(cx, cy, rx, ry, rot=0, rough=0.12, n=64, seed=None):
    r = np.random.default_rng(seed)
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    k = np.ones(n)
    for f in (2, 3, 5, 7):
        k += rough / f * 2 * np.sin(f*t + r.uniform(0, 2*np.pi))
    px = rx * k * np.cos(t); py = ry * k * np.sin(t)
    c, s = math.cos(rot), math.sin(rot)
    return np.c_[cx + c*px - s*py, cy + s*px + c*py]

def area(pts):
    x, y = pts[:, 0], pts[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

def perimeter(pts):
    return np.sum(np.hypot(*(np.roll(pts, -1, 0) - pts).T))

# ---------------------------------------------------------------- Talboden
# Talkessel ca. 12,6 x 11,6 km, Mitte (12000, 10400); schmale Öffnung im Süden
floor_poly = blob(12000, 10400, 6300, 5800, rot=0.05, rough=0.10, n=90, seed=3)
corridor = np.array([[11650, 15600], [12950, 15600], [12850, 17400], [13050, 19900],
                     [11950, 19900], [11750, 17400]])
floor = poly_mask(floor_poly) | poly_mask(corridor)
vorland = poly_mask(blob(12300, 26600, 11500, 6300, rot=0.0, rough=0.12, n=80, seed=5))
low = floor | vorland
dist = ndimage.distance_transform_edt(~low) * G          # Abstand zum Talboden in m

# Grundhöhe Talboden: Nord ca. 1.040 m, Süd ca. 980 m, Engstelle 940 m, Vorland 900 -> 820 m
base = 1040 - (Y - 4600) / 11800 * 60
base = np.where(Y > 15600, 980 - (Y - 15600) / 3800 * 60, base)
base = np.where(Y > 19400, 920 - np.clip(Y - 19400, 0, None) / 4600 * 100, base)
base += smooth_noise(900, 6)

# Gebirgsrampe: Bergfuß -> Kammlinie ca. 2.150 m in 3,5 km Abstand
ramp = 1330 * (1 - np.exp(-(dist / 2000) ** 1.5))
# Massive: breite Gipfel mit großem Abstand (5–7 km), 2.500–3.000 m
peaks = [(4000, 4000, 2900), (9600, 1700, 2760), (15300, 1800, 2930), (20500, 4300, 2850),
         (22000, 10300, 2720), (20300, 15600, 2900), (4300, 15800, 2800), (1900, 10200, 2640),
         (16900, 18000, 2950), (7700, 18000, 3150)]
mount = np.zeros_like(base)
for px, py, ph in peaks:
    g = np.exp(-(((X - px) ** 2 + (Y - py) ** 2) / (2 * 1950 ** 2)))
    mount = np.maximum(mount, g * (ph - 1000))
rug = smooth_noise(600, 80) + smooth_noise(220, 30)
mfac = np.clip(dist / 1500, 0, 1)
h = base + np.maximum(ramp, mount * np.clip(dist / 2500, 0, 1)) + rug * mfac
h = np.where(h > 2940, 2940 + (h - 2940) * 0.25, h)

# Ausläufer ins Stadtgebiet (unbebaut): flache Rücken vom Bergfuß
for (ax, ay, ex, ey, hh) in [(6200, 12800, 8100, 12000, 140), (17600, 6200, 15900, 7200, 160),
                             (9000, 5100, 9800, 6600, 120), (17000, 14800, 15600, 14700, 110)]:
    t = np.clip(((X - ax) * (ex - ax) + (Y - ay) * (ey - ay)) / ((ex - ax) ** 2 + (ey - ay) ** 2), 0, 1)
    d = np.hypot(X - (ax + t * (ex - ax)), Y - (ay + t * (ey - ay)))
    h += hh * (1 - t) ** 0.7 * np.exp(-(d / 320) ** 2)

# Burghügel am Nordostrand der bebauten Stadt (+85 m); sein Mittelpunkt liegt auf dem Stadtrand, die stadtseitige Hälfte gehört zu Nord (Entwurf)
BURG = (13828, 9444)
h += 85 * np.exp(-(((X - BURG[0]) ** 2 + (Y - BURG[1]) ** 2) / (2 * 230 ** 2)))

# ---------------------------------------------------------------- Gewässer
def meander(pts, amp, wl, seed, n_per=60):
    """natürlich mäandernde Mittellinie entlang einer Grundlinie"""
    r = np.random.default_rng(seed)
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T); L = seg.sum()
    s = np.linspace(0, L, int(L / wl * n_per))
    cs = np.r_[0, np.cumsum(seg)]
    bx = np.interp(s, cs, pts[:, 0]); by = np.interp(s, cs, pts[:, 1])
    bx = ndimage.gaussian_filter1d(bx, 25, mode="nearest"); by = ndimage.gaussian_filter1d(by, 25, mode="nearest")
    dx = np.gradient(bx); dy = np.gradient(by); nrm = np.hypot(dx, dy)
    nxv, nyv = -dy / nrm, dx / nrm
    ph1, ph2 = r.uniform(0, 6.3, 2)
    a = amp * (0.6 + 0.4 * np.sin(s / (wl * 3.7) + ph2))
    off = a * np.sin(2 * np.pi * s / wl * (1 + 0.15 * np.sin(s / (wl * 2.3))) + ph1)
    off = off * np.clip(s / wl, 0, 1) * np.clip((L - s) / wl, 0, 1)
    return np.c_[bx + nxv * off, by + nyv * off]

BERGSEE = blob(3900, 6900, 410, 235, rot=0.5, rough=0.14, n=48, seed=11)          # ca. 0,3 km²
TALSEE = blob(7350, 6450, 1250, 560, rot=0.62, rough=0.10, n=70, seed=12)          # ca. 2 km²
geb_base = [(4250, 7050), (4900, 7300), (5500, 6900), (6100, 6350), (6450, 6050)]
GEBIRGSFLUSS = meander(geb_base, 90, 420, 21)
fluss_base = [(8250, 7050), (8050, 8300), (7600, 9700), (7500, 11200), (7900, 12700),
              (8800, 14000), (10200, 14900), (11500, 15300), (12250, 15900), (12350, 17200),
              (12500, 18600), (12400, 19800), (11900, 21500), (11600, 24000)]
FLUSS = meander(fluss_base, 190, 950, 22)
# Kanal: zweigt oberhalb der Stadt ab, in der bebauten Fläche gerade Abschnitte, mündet unterhalb
k_i = np.argmin(np.hypot(FLUSS[:, 0] - 7550, FLUSS[:, 1] - 10100))
k_o = np.argmin(np.hypot(FLUSS[:, 0] - 9600, FLUSS[:, 1] - 14500))
kanal_out1 = meander([FLUSS[k_i], (8700, 10250), (9850, 10300)], 30, 520, 31)
kanal_city = np.array([(9850, 10300), (10700, 10400), (11400, 10550), (11900, 10750),
                       (12250, 11000), (12300, 11450), (12000, 11950), (11500, 12500), (11000, 12950)])
kanal_out2 = meander([(11000, 12950), (10500, 13700), FLUSS[k_o]], 40, 480, 32)
KANAL = np.r_[kanal_out1, kanal_city[1:], kanal_out2[1:]]

# Täler der Fließgewässer ins Gelände einschneiden
def carve(line, z0, z1, depth_w):
    seg = np.hypot(*np.diff(line, axis=0).T); cs = np.r_[0, np.cumsum(seg)]
    tree_pts = line[::3]; zz = np.interp(cs[::3], [0, cs[-1]], [z0, z1])
    global h
    for (lx, ly), z in zip(tree_pts, zz):
        d = np.hypot(X - lx, Y - ly)
        h = np.where(d < 1500, np.minimum(h, z + d * depth_w), h)
carve(GEBIRGSFLUSS, 1905, 1000, 0.55)
lake_b = poly_mask(BERGSEE); lake_t = poly_mask(TALSEE)
h = np.where(ndimage.binary_dilation(lake_b, iterations=6), np.minimum(h, 1905 + ndimage.distance_transform_edt(~lake_b) * G * 0.5), h)
h[lake_b] = 1900
h = np.where(ndimage.binary_dilation(lake_t, iterations=4), np.minimum(h, 998 + ndimage.distance_transform_edt(~lake_t) * G * 0.08), h)
h[lake_t] = 996
# Kleine Seen und Bäche mit Wasserfällen (Entwurf)
KLEINSEEN = {   # Name: (Mitte, Halbachsen, Drehung)
    "Karsee Nordost": ((18900, 6300), (210, 130), 0.6),
    "Karsee Ost": ((20200, 12500), (190, 120), -0.3),
    "Karsee Südwest": ((5700, 15500), (230, 140), 0.9),
    "Weiher Nordost": ((16900, 7350), (150, 100), 0.2),
    "Weiher Ost": ((18350, 12250), (140, 95), -0.5),
    "Weiher Nord": ((12150, 5650), (160, 105), 0.1),
}
KS = {k: blob(c[0], c[1], r[0], r[1], rot=rt, rough=0.16, n=36, seed=60 + i) for i, (k, (c, r, rt)) in enumerate(KLEINSEEN.items())}
BACH_DEF = [  # (Grundlinie, Amplitude, Wellenlänge, Seed)
    ([(18800, 6450), (18300, 6800), (17700, 7000), (17150, 7250)], 35, 260, 71),      # Karsee NO -> Weiher NO
    ([(20000, 12550), (19500, 12400), (18900, 12350), (18550, 12280)], 35, 260, 72),  # Karsee O -> Weiher O
    ([(5900, 15350), (6500, 14900), (7200, 14500), (7900, 14050), (8450, 13700)], 40, 300, 73),  # Karsee SW -> Fluss
    ([(12600, 3700), (12450, 4300), (12300, 4900), (12200, 5450)], 30, 240, 74),      # Nordhang -> Weiher N
    ([(15600, 4600), (15700, 5300), (15900, 5900), (16300, 6600), (16750, 7200)], 30, 260, 75),  # Nordosthang -> Weiher NO
]
BAECHE = [meander(bp, a_, wl, sd) for bp, a_, wl, sd in BACH_DEF]
for k, p_ in KS.items():
    m_ = poly_mask(p_)
    lvl = float(np.min(h[m_])) if m_.any() else 1000
    h = np.where(ndimage.binary_dilation(m_, iterations=3), np.minimum(h, lvl + 2 + ndimage.distance_transform_edt(~m_) * G * 0.3), h)
    h[m_] = lvl
for b_ in BAECHE:
    zs = [float(h[int(np.clip(y_, 0, H) / G), int(np.clip(x_, 0, W) / G)]) for x_, y_ in (b_[0], b_[-1])]
    carve(b_, zs[0], zs[1], 0.4)
hs = ndimage.gaussian_filter(h, 1.2)
# Wasserfälle: wo der Bach auf 100 m mehr als 45 m fällt
WASSERFAELLE = []
for b_ in BAECHE:
    zz = np.array([hs[int(y_ / G), int(x_ / G)] for x_, y_ in b_])
    ss = np.r_[0, np.cumsum(np.hypot(*np.diff(b_, axis=0).T))]
    last = -1e9
    for i in range(len(b_)):
        j = np.searchsorted(ss, ss[i] + 100)
        if j < len(b_) and zz[i] - zz[j] > 45 and ss[i] - last > 500:
            WASSERFAELLE.append((b_[i][0], b_[i][1], float(zz[i] - zz[j]))); last = ss[i]

# ---------------------------------------------------------------- Siedlung und Platzhalter
CITY = blob(12250, 10900, 2550, 2000, rot=-0.08, rough=0.10, n=80, seed=41)        # ca. 16 km²
ALTSTADT = blob(12000, 10900, 590, 450, rot=-0.35, rough=0.06, n=48, seed=42)      # ca. 0,85 km²
DORF_O = blob(17150, 10100, 330, 230, rot=0.4, rough=0.15, n=40, seed=43)
DORF_V = blob(13300, 22500, 300, 240, rot=-0.2, rough=0.15, n=40, seed=44)
def rect(cx, cy, w, hgt, rot):
    c, s = math.cos(rot), math.sin(rot)
    pts = np.array([(-w/2, -hgt/2), (w/2, -hgt/2), (w/2, hgt/2), (-w/2, hgt/2)])
    return np.c_[cx + c*pts[:, 0] - s*pts[:, 1], cy + s*pts[:, 0] + c*pts[:, 1]]
RENN = rect(15700, 14000, 2000, 1250, 0.35)          # 2,5 km² Platzhalter
STADION_ALT = rect(14500 - 30 * math.cos(0.1), 11400 - 30 * math.sin(0.1), 360, 300, 0.1)   # bisheriges Gelände 360 x 300 m, nur noch für die Masken der Nachbarschaft (Straßen, Häuser bleiben)
STADION = rect(14500 - 35 * math.cos(0.1), 11400 - 35 * math.sin(0.1), 370, 300, 0.1)   # Stadiongelände ca. 370 x 300 m (11,1 ha, Gebäudeführer ST-41) für 30.000–35.000 Zuschauer, Ostkante wie bisher
ARENA = rect(12300, 9200, 300, 240, -0.05)
# ST-64 Trainingszentrum Firbrook Athletic (Entwurf): ca. 320 x 220 m nordwestlich der Arena vor dem Stadtrand
TRAIN = np.array([(11700, 8660), (12020, 8660), (12020, 8880), (11700, 8880)], float)
TRAIN_BUF = np.array([(11685, 8645), (12035, 8645), (12035, 8895), (11685, 8895)], float)   # Feldweg bleibt 15 m außerhalb
BURG_PH = np.array([[13736.2, 9535.8], [13726.8, 9528.0], [13721.5, 9516.6], [13720.2, 9502.9], [13721.7, 9488.6], [13724.7, 9474.6], [13727.9, 9461.1], [13731.3, 9447.9], [13735.5, 9434.6], [13741.3, 9421.3], [13749.4, 9408.5], [13759.4, 9396.9], [13770.8, 9386.8], [13782.5, 9377.8], [13794.2, 9369.0], [13805.9, 9359.7], [13818.4, 9349.7], [13832.2, 9339.9], [13847.1, 9332.1], [13862.3, 9328.1], [13876.2, 9329.1], [13887.5, 9335.0], [13895.7, 9344.5], [13901.4, 9355.5], [13905.9, 9366.1], [13910.7, 9375.4], [13916.5, 9383.7], [13923.0, 9392.1], [13928.8, 9401.7], [13932.5, 9413.1], [13932.9, 9426.1], [13930.0, 9439.9], [13924.5, 9453.8], [13917.3, 9467.4], [13909.4, 9480.7], [13900.8, 9494.0], [13891.0, 9507.0], [13879.6, 9519.1], [13866.4, 9529.0], [13852.0, 9535.7], [13837.6, 9538.7], [13824.2, 9538.6], [13812.1, 9537.1], [13800.8, 9535.9], [13789.3, 9536.2], [13776.7, 9537.8], [13762.9, 9539.6], [13748.9, 9539.4]])   # Burg ST-34: Zwingermauer, ca. 240 x 170 m (Entwurf)

# ---------------------------------------------------------------- Gemarkungen
m_city = poly_mask(CITY); m_ren = poly_mask(RENN)
m_lake_zone = ndimage.binary_dilation(lake_t, iterations=6)
# Gemarkung Glenhaven: Dorf + Ausläufer, schneidet die Rennstrecke
dorfO_zone = poly_mask(np.array([(16300, 9300), (17500, 9000), (18100, 10000), (17700, 11300),
                                 (16900, 12700), (16700, 14700), (16000, 14600), (16100, 12600), (16500, 11200), (16100, 10200)]))
dorfV_zone = poly_mask(np.array([(12200, 21300), (13600, 21200), (14600, 21900), (14500, 23200),
                                 (13200, 23700), (12100, 23100), (11900, 22100)]))
def stadt_mask(L):
    m = (hs < L) & ~vorland & ~m_lake_zone & ~dorfO_zone & ~dorfV_zone & (Y < 17200)
    lab, _ = ndimage.label(m)
    return lab == lab[int(10850 / G), int(12250 / G)]
lo, hi = 1000, 1600
for _ in range(30):
    L = (lo + hi) / 2
    a = stadt_mask(L).sum() * G * G / 1e6
    if a < 100: lo = L
    else: hi = L
m_stadt = stadt_mask(L)
m_dorfO = dorfO_zone & (hs < L + 150)
m_dorfV = dorfV_zone & ~m_stadt
bergS_zone = ((X - 20150) ** 2 + (Y - 12300) ** 2 < 440 ** 2)                          # Candlewick am Karsee Ost: eigene Gemarkung, aus dem Nationalpark ausgenommen (Entwurf)
m_np = ~(m_stadt | m_dorfO | m_dorfV | bergS_zone | (vorland & (hs < 1150)))

def dp(pts, eps):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; ab = b - a; n = np.hypot(*ab)
    v = pts - a
    d = np.abs(ab[0]*v[:,1] - ab[1]*v[:,0]) / n if n else np.hypot(v[:,0], v[:,1])
    i = np.argmax(d)
    if d[i] > eps:
        return np.r_[dp(pts[:i+1], eps)[:-1], dp(pts[i:], eps)]
    return np.array([a, b])

def outline(mask, eps=110):
    fig = plt.figure(); cs = plt.contour(xs, ys, ndimage.binary_closing(mask, iterations=2).astype(float), [0.5]); plt.close(fig)
    segs = sorted(cs.allsegs[0], key=len, reverse=True)
    s = segs[0]
    k = len(s)//2
    return np.r_[dp(s[:k+1], eps)[:-1], dp(np.r_[s[k:], s[:1]], eps)[:-1]]

STADT = outline(m_stadt); DORFO_G = outline(m_dorfO); DORFV_G = outline(m_dorfV); BERGS_G = outline(bergS_zone, eps=40)
NP = outline(m_np & (X > 100) & (Y > 100) & (X < W - 100) & (Y < H - 100), eps=150)
# Innere Gemarkungsgrenzen des Stadtgebiets (Kerngemarkung + drei eingemeindete Gemarkungen)
GEM_INNER = [np.array([(9300, 4900), (9500, 6200), (10100, 7400), (11000, 8100), (12600, 7950), (14200, 7600), (15300, 6600)]),
             np.array([(9500, 14400), (9700, 13300), (9550, 12300), (8900, 11500), (8100, 11300), (6400, 11600)]),
             np.array([(16100, 12800), (15200, 12900), (14400, 13300), (13600, 13600), (13000, 14600), (12600, 16000)])]

# ---------------------------------------------------------------- Bodenbedeckung
north = -np.gradient(hs, G, axis=0)                      # Nordhang > 0 (y wächst nach Süden)
ice_field = hs + 220 * np.tanh(north * 3)
inside_mun = m_stadt | m_dorfO | m_dorfV
valley_free = (low | (hs < L)) & ~poly_mask(CITY) & ~lake_t & ~poly_mask(RENN) & ~poly_mask(DORF_O) & ~poly_mask(DORF_V)
# Felder: Fluren aus Parzellenstreifen
def flur(cx, cy, w, hgt, rot, n, seed):
    r = np.random.default_rng(seed); out = []
    xs_ = np.sort(np.r_[0, r.uniform(0.08, 0.92, n - 1), 1]) * w - w / 2
    for a0, a1 in zip(xs_[:-1], xs_[1:]):
        out.append(rect(0, 0, 1, 1, 0))
        q = np.array([(a0, -hgt/2 + r.uniform(-30, 30)), (a1, -hgt/2 + r.uniform(-30, 30)),
                      (a1, hgt/2 + r.uniform(-30, 30)), (a0, hgt/2 + r.uniform(-30, 30))])
        c, s = math.cos(rot), math.sin(rot)
        out[-1] = np.c_[cx + c*q[:, 0] - s*q[:, 1], cy + s*q[:, 0] + c*q[:, 1]]
    return out
FELDER = (flur(8800, 13700, 1300, 800, 0.5, 8, 51) + flur(8650, 11800, 800, 1200, 0.1, 6, 52) +
          flur(11200, 7400, 1600, 700, -0.2, 10, 53) + flur(13600, 7000, 1100, 650, 0.15, 6, 54) +
          flur(15350, 10200, 800, 1100, -0.3, 6, 55) + flur(11300, 14300, 1100, 600, 0.4, 6, 56) +
          flur(13700, 23000, 1300, 700, 0.05, 7, 57))
# Einzelhöfe an den Feldern (Entwurf): 4 Höfe an Fluren, die nicht direkt an der Stadt liegen; Hofstelle 50 x 40 m am äußeren Rand der Flur
_FLUR_N = [8, 6, 10, 6, 6, 6, 7]
_fl_grp, _k = [], 0
for _n in _FLUR_N: _fl_grp.append(FELDER[_k:_k + _n]); _k += _n
from matplotlib.path import Path as _HP
_cityHP = _HP(CITY)
def _dcity(p):
    if _cityHP.contains_point(p): return 0.0
    q = np.r_[CITY, CITY[:1]]; a_, b_ = q[:-1], q[1:]; ab = b_ - a_
    t = np.clip(((p - a_) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
    return float(np.min(np.hypot(*(p - (a_ + ab * t[:, None])).T)))
EINZELHOEFE = []
_kand_h = []
for _gi, _grp in enumerate(_fl_grp[:6]):                                 # ohne die Flur bei Neelville
    _pts = np.vstack(_grp); _cg = _pts.mean(0)
    _best = max(_pts, key=lambda p: _dcity(p))
    _kand_h.append((_dcity(_best), _gi, _best, _cg))
for _d, _gi, _p, _cg in sorted(_kand_h, reverse=True)[:4]:
    if _d < 400: continue
    _u = (_p - _cg) / np.hypot(*(_p - _cg)); _hc = _p + _u * 45
    _v = np.array([-_u[1], _u[0]])
    EINZELHOEFE.append(dict(flur=_gi, c=_hc, u=_u, v=_v, d_stadt=round(_d),
                            poly=np.array([_hc - _u * 20 - _v * 25, _hc + _u * 20 - _v * 25, _hc + _u * 20 + _v * 25, _hc - _u * 20 + _v * 25])))
m_felder = np.zeros_like(low)
for f in FELDER: m_felder |= poly_mask(f)
for _h in EINZELHOEFE: m_felder |= poly_mask(_h['poly'])
# Talwald: lose verteilte Gehölze; Bergwald bis zur Waldgrenze ~1.950 m
wn = smooth_noise(260, 1.0)
talwald = np.where(valley_free & ~m_felder & (hs < L + 40), wn, -9)
almen = np.where((hs >= 1900) & (hs < 2320 + 40 * smooth_noise(250, 1)), 1.0, 0.0)
bergwald = np.where((hs >= L + 40) & (hs < 1950 + 60 * smooth_noise(300, 1)) & ~lake_b, 1.0, 0.0)


# ---------------------------------------------------------------- Stufe b Verkehr (freigegeben)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def rasterize_line(line, width):
    m = np.zeros((ny, nx), bool)
    for (x0, y0), (x1, y1) in zip(line[:-1], line[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / (G / 2)) + 1
        for t in np.linspace(0, 1, n):
            i, j = int(round((y0 + t * (y1 - y0)) / G)), int(round((x0 + t * (x1 - x0)) / G))
            if 0 <= i < ny and 0 <= j < nx: m[i, j] = True
    return ndimage.binary_dilation(m, iterations=max(1, int(width / G)))
m_water = lake_t | lake_b | rasterize_line(FLUSS, 30) | rasterize_line(KANAL, 10)
for p_ in KS.values(): m_water |= poly_mask(p_)
def route(a, b, max_grade, avoid, water_pen=800, climb_w=6.0, step=2, target=None, target_w=0.0):
    """Trassierung auf dem Höhenraster: kürzester Weg mit Steigungsgrenze, Steigungs- und Brückenaufschlag"""
    sub = (slice(None, None, step), slice(None, None, step))
    hh = hs[sub]; av = avoid[sub]; wa = m_water[sub]; R, C = hh.shape; gs = G * step
    idx = np.arange(R * C).reshape(R, C); rows, cols, wts = [], [], []
    dirs = sorted({(di // math.gcd(abs(di), abs(dj)), dj // math.gcd(abs(di), abs(dj))) for di in range(-4, 5) for dj in range(-4, 5) if (di, dj) != (0, 0)})
    for di, dj in dirs:
        i0, i1 = max(0, -di), R - max(0, di); j0, j1 = max(0, -dj), C - max(0, dj)
        A = idx[i0:i1, j0:j1]; B = idx[i0 + di:i1 + di, j0 + dj:j1 + dj]
        d = gs * math.hypot(di, dj)
        dz = np.abs(hh[i0 + di:i1 + di, j0 + dj:j1 + dj] - hh[i0:i1, j0:j1])
        ok = (dz / d <= max_grade) & ~av[i0 + di:i1 + di, j0 + dj:j1 + dj] & ~av[i0:i1, j0:j1]
        wt = d + climb_w * dz + water_pen * wa[i0 + di:i1 + di, j0 + dj:j1 + dj]
        if target is not None: wt = wt + target_w * d * np.abs(hh[i0 + di:i1 + di, j0 + dj:j1 + dj] - target) / 100
        rows.append(A[ok]); cols.append(B[ok]); wts.append(wt[ok])
    g = coo_matrix((np.concatenate(wts), (np.concatenate(rows), np.concatenate(cols))), shape=(R * C, R * C)).tocsr()
    sa = int(round(a[1] / gs)) * C + int(round(a[0] / gs)); sb = int(round(b[1] / gs)) * C + int(round(b[0] / gs))
    dist_, pred = dijkstra(g, indices=sa, return_predecessors=True)
    if not np.isfinite(dist_[sb]): raise RuntimeError(f"keine Trasse {a}->{b}")
    pth = [sb]
    while pth[-1] != sa: pth.append(pred[pth[-1]])
    pts = np.array([((k % C) * gs, (k // C) * gs) for k in pth[::-1]], float)
    pts[0], pts[-1] = a, b
    sm = np.c_[ndimage.gaussian_filter1d(pts[:, 0], 1.5, mode="nearest"), ndimage.gaussian_filter1d(pts[:, 1], 1.5, mode="nearest")]
    sm[0], sm[-1] = a, b
    return sm
def length(p): return float(np.sum(np.hypot(*np.diff(p, axis=0).T)))
def zprof(p): return np.array([hs[int(np.clip(y_, 0, H - 1) / G), int(np.clip(x_, 0, W - 1) / G)] for x_, y_ in p])
m_cityb = poly_mask(CITY); m_alt = poly_mask(ALTSTADT)
blocked_out = m_cityb | lake_t | lake_b | poly_mask(RENN) | poly_mask(DORF_O) | poly_mask(DORF_V)
# Grenzpunkt der Bundesstraße an der Stadtgrenze (Süden, Engstelle)
sp = STADT[np.argmin(np.hypot(STADT[:, 0] - 12700, STADT[:, 1] - 17300))]
B_END = (12700.0, float(sp[1]) - 20)
BAHNHOF = (11650, 12950)            # Kopfbahnhof am Südrand der Bebauung
BUNDESSTR = route((13900, 23950), B_END, 0.07, blocked_out & ~m_stadt, step=2)
BAHN = route((11300, 23950), BAHNHOF, 0.035, blocked_out & ~(m_cityb & (Y > 12700)) | ((X > 12450) & (Y > 16800)), water_pen=1500, climb_w=20, step=2)
LANDSTR_O = route((14850, 10500), (16880, 10050), 0.08, poly_mask(RENN), step=2)
ZUF_RENN = route((14700, 12500), (15250, 13300), 0.08, np.zeros_like(low), step=2)
col_e = hs[60:400, -2]; pe_y = (60 + int(np.argmin(col_e))) * G
PASS = route((17450, 10050), (23950, pe_y), 0.12, lake_b | lake_t, climb_w=3.0, step=1)
pass_z = zprof(PASS)
# Seilbahn: Gipfel mit der breitesten Kuppe (größte Fläche über 2.300 m im Umkreis von 3 km)
breite = []
for px, py, _ in peaks:
    m_ = (np.hypot(X - px, Y - py) < 3000) & (hs > 2300)
    breite.append(m_.sum() * G * G / 1e6)
pk = int(np.argmax(breite)); PK = peaks[pk]
d_ = np.hypot(STADT[:, 0] - PK[0], STADT[:, 1] - PK[1]); tal = STADT[np.argmin(d_)]
TAL = (float(tal[0] + (12250 - tal[0]) * 0.03), float(tal[1] + (10900 - tal[1]) * 0.03))
v = np.array(PK[:2]) - np.array(TAL); BERG = tuple(np.array(TAL) + v * (1 - 260 / np.hypot(*v)))
MITTE = tuple(np.array(TAL) + v * 0.48)
SEILBAHN = np.array([TAL, MITTE, BERG])
# Hauptstraßen (vorläufig, verschieben sich mit den Stadtteilen)
ring_pts = blob(12000, 10900, 720, 580, rot=-0.35, rough=0.06, n=48, seed=42)
HAUPT = {
    "Rhiannonring": np.r_[ring_pts, ring_pts[:1]],
    "Südachse (Bundesstraße – Bahnhof – Altstadt)": np.array([B_END, (12500, 16000), (12450, 14800), (12250, 13600), (12050, 12950), (12000, 11480)]),
    "Ostachse (Altstadt – Stadion – Glenhaven)": np.array([(12700, 10950), (13600, 11050), (14300, 11150), (14850, 10500)]),
    "Nordachse (Altstadt – Arena – Seilbahn)": np.array([(12050, 10320), (12250, 9750), (12300, 9320)]),
    "Südostachse (Bahnhof – Rennstrecke)": np.array([(12250, 13050), (13300, 12750), (14200, 12550), (14700, 12500)]),
    "Westachse (Altstadt – Fluss)": np.array([(11300, 10850), (10500, 10900), (9800, 11000), (8600, 11250), (7700, 11400)]),
}
arena_c = ARENA.mean(axis=0)
# Nordachse führt westlich und nördlich um den Arenapark herum (Entwurf, Stufe d Nord), danach wie bisher zur Seilbahn
def _chaikin(pts, it=3):
    p = np.asarray(pts, float)
    for _ in range(it):
        q = [p[0]]
        for a_, b_ in zip(p[:-1], p[1:]): q += [0.75 * a_ + 0.25 * b_, 0.25 * a_ + 0.75 * b_]
        q.append(p[-1]); p = np.array(q)
    return p
HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"] = np.r_[_chaikin([(12050, 10320), (12250, 9750), (12140, 9530), (12030, 9440), (12012, 9200), (12020, 9000), (12080, 8952), (12300, 8945)]),
                                                     route((12300, 8945), TAL, 0.08, lake_t, step=2)[1:]]
# Talstation (Gebäudeführer ST-46, Entwurf): stand im Weiher Nordost; an das Südwestufer zurückgenommen, die Nordachse endet dort
_na_full = np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float)
_na_1 = np.concatenate([np.c_[np.linspace(a_[0], b_[0], max(int(np.hypot(*(b_ - a_))), 1), endpoint=False), np.linspace(a_[1], b_[1], max(int(np.hypot(*(b_ - a_))), 1), endpoint=False)] for a_, b_ in zip(_na_full[:-1], _na_full[1:])] + [_na_full[-1:]])
from matplotlib.path import Path as _TPath
_wnp = _TPath(KS["Weiher Nordost"])
TAL_IM_WEIHER = TAL
for _k in range(len(_na_1) - 1, 0, -1):
    _p = _na_1[_k]; _u = (np.array(MITTE) - _p) / np.hypot(*(np.array(MITTE) - _p)); _vv = np.array([-_u[1], _u[0]])
    _pts = np.array([_p + _u * a + _vv * b for a in np.linspace(-28, 21, 25) for b in np.linspace(-12, 12, 13)])
    if not _wnp.contains_points(_pts, radius=6.0).any() and not _wnp.contains_points(_pts, radius=-6.0).any(): break
TAL = (float(_na_1[_k][0]), float(_na_1[_k][1]))
_s_cut = length(_na_1[:_k + 1]); _sn = np.r_[0, np.cumsum(np.hypot(*np.diff(_na_full, axis=0).T))]
HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"] = np.r_[_na_full[_sn < _s_cut], [TAL]]
SEILBAHN = np.array([TAL, MITTE, BERG])
# Skigebiet am Hausberg: eigener Bereich um Seilbahn, Lifte und Pisten, aus dem Nationalpark ausgenommen
def _seg_d(p0, p1):
    p0, p1 = np.array(p0), np.array(p1); d = p1 - p0; t = np.clip(((X - p0[0]) * d[0] + (Y - p0[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(X - p0[0] - t * d[0], Y - p0[1] - t * d[1])
SKI_ZONE = (np.minimum(_seg_d(TAL, MITTE), _seg_d(MITTE, BERG)) < 1000) | ((np.hypot(X - MITTE[0], Y - MITTE[1]) < 2300) & (hs < 2450) & (hs > hs[int(round(MITTE[1] / G)), int(round(MITTE[0] / G))] - 350))
SKI_ZONE = ndimage.binary_closing(SKI_ZONE, iterations=3)
m_np = m_np & ~SKI_ZONE
NP = outline(m_np & (X > 100) & (Y > 100) & (X < W - 100) & (Y < H - 100), eps=150)
print("TALSTATION", json.dumps(dict(alt=[round(c) for c in TAL_IM_WEIHER], neu=[round(c) for c in TAL], zurueck_m=round(float(np.hypot(TAL[0] - TAL_IM_WEIHER[0], TAL[1] - TAL_IM_WEIHER[1]))), sektion1_m=round(float(np.hypot(MITTE[0] - TAL[0], MITTE[1] - TAL[1]))))))
VERKEHR_STATS = dict(bundesstrasse_km=length(BUNDESSTR) / 1000, bahn_km=length(BAHN) / 1000, bahn_max_steig=float(np.max(np.abs(np.diff(ndimage.gaussian_filter1d(zprof(BAHN), 3))) / np.maximum(np.hypot(*np.diff(BAHN, axis=0).T), 1)) * 1000),
                     bahn_dz=float(zprof(BAHN)[-1] - zprof(BAHN)[0]), landstr_km=length(LANDSTR_O) / 1000, pass_km=length(PASS) / 1000, pass_hoehe=float(pass_z.max()),
                     seilbahn_gipfel=pk, seilbahn_breite_km2=breite, seilbahn_tal=TAL, seilbahn_berg=BERG,
                     seilbahn_h_tal=float(zprof(np.array([TAL]))[0]), seilbahn_h_berg=float(zprof(np.array([BERG]))[0]), seilbahn_m=float(np.hypot(*v) - 260))

# Ringstraße an der Waldgrenze (Wald/Almen), schmal, Wintersperre
RING_Z = 1950
lakes_all = lake_b | lake_t
for p_ in KS.values(): lakes_all |= poly_mask(p_)
fig = plt.figure(); cs_ = plt.contour(xs, ys, ndimage.gaussian_filter(hs, 6), [RING_Z]); plt.close(fig)
cand = np.concatenate([sg for sg in cs_.allsegs[0] if len(sg) > 20])
CX, CY = 12000, 10400
ang = np.degrees(np.arctan2(cand[:, 1] - CY, cand[:, 0] - CX)) % 360
rad = np.hypot(cand[:, 0] - CX, cand[:, 1] - CY)
WP = []
for a_ in range(0, 360, 24):
    if 70 <= a_ <= 110: continue            # Engstelle im Süden: Ring steigt dort ab
    sel = np.abs(((ang - a_ + 180) % 360) - 180) < 8
    if not sel.any(): continue
    k = np.where(sel)[0][np.argmin(rad[sel])]   # innerste Waldgrenze in dieser Richtung
    WP.append((float(cand[k, 0]), float(cand[k, 1])))
# Engstelle als Zwangspunkt: der Ring steigt dort zur Talsohle ab und quert Fluss, Bahn und Bundesstraße
WP.append((12450.0, 17900.0))
WP.sort(key=lambda p: np.degrees(np.arctan2(p[1] - CY, p[0] - CX)) % 360)
RING_PARTS = []
for i in range(len(WP)):
    a_, b_ = WP[i], WP[(i + 1) % len(WP)]
    gap_seg = (12450.0, 17900.0) in (a_, b_)
    RING_PARTS.append(route(a_, b_, 0.12, lakes_all | m_cityb, climb_w=2.0, step=1,
                            target=None if gap_seg else RING_Z, target_w=0 if gap_seg else 1.5))
RING_LEN = [round(length(p)/1000, 1) for p in RING_PARTS]
RING = np.concatenate([p[:-1] for p in RING_PARTS] + [RING_PARTS[-1][-1:]])
def nearest(line, pt):
    return tuple(line[np.argmin(np.hypot(line[:, 0] - pt[0], line[:, 1] - pt[1]))])
# Passstraßen in alle Himmelsrichtungen (Nord, Süd enden am Ring; West führt aus dem Blatt; Ost besteht)
PASS_N = route((12300, 9320), nearest(RING, (12000, 2500)), 0.12, lakes_all | (m_cityb & (Y < 9300)), climb_w=3.0, step=1)
PASS_S = route((14700, 12500), nearest(RING, (17500, 17500)), 0.12, lakes_all | poly_mask(RENN), climb_w=3.0, step=1)
col_w = hs[60:400, 1]; pw_y = (60 + int(np.argmin(col_w))) * G
PASS_W = route((7700, 11400), (60, pw_y), 0.12, lakes_all, climb_w=3.0, step=1)
pw_z = zprof(PASS_W)
# Bahn: Schleife bei Neelville (zweigt südlich ab, mündet nördlich wieder ein)
def at_y(line, yv): return tuple(line[np.argmin(np.abs(line[:, 1] - yv))])
dv = DORF_V.mean(axis=0)
B_SUED = at_y(BAHN, dv[1] + 1350); B_NORD = at_y(BAHN, dv[1] - 2300)
HP_DORF = (float(DORF_V[:, 0].min() - 120), float(dv[1]))
from scipy.interpolate import splprep, splev
def tangente(line, pt):
    k = int(np.argmin(np.hypot(line[:, 0] - pt[0], line[:, 1] - pt[1])))
    t = line[min(k + 3, len(line) - 1)] - line[max(k - 3, 0)]
    return t / np.hypot(*t)
tS = tangente(BAHN, B_SUED); tN = tangente(BAHN, B_NORD)          # Richtung der Hauptstrecke (nach Norden)
ostS = np.array([-tS[1], tS[0]]); ostS = ostS if ostS[0] > 0 else -ostS
ostN = np.array([-tN[1], tN[0]]); ostN = ostN if ostN[0] > 0 else -ostN
hp = np.array(HP_DORF)
kS = int(np.argmin(np.hypot(BAHN[:, 0] - B_SUED[0], BAHN[:, 1] - B_SUED[1])))
kN = int(np.argmin(np.hypot(BAHN[:, 0] - B_NORD[0], BAHN[:, 1] - B_NORD[1])))
base_ = BAHN[min(kS, kN):max(kS, kN) + 1][::-1 if kS > kN else 1]
tck0, _ = splprep(base_.T, s=len(base_) * 400, k=3)
uu = np.linspace(0, 1, 600)
bx, by = splev(uu, tck0); tx, ty = splev(uu, tck0, der=1); tn = np.hypot(tx, ty)
nxo, nyo = ty / tn, -tx / tn
if np.mean(nxo) < 0: nxo, nyo = -nxo, -nyo                 # Normale nach Osten
kmid = np.argmin(np.abs(by - hp[1]))
D = float(np.hypot(bx[kmid] - hp[0], by[kmid] - hp[1]))
def sstep(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
off = D * sstep(0.0, 0.36, uu) * sstep(1.0, 0.55, uu)          # gerade Mitte am Dorfrand (Bahnsteig)
BAHN_SCHLEIFE = np.c_[bx + nxo * off, by + nyo * off]
BAHN_SCHLEIFE[0], BAHN_SCHLEIFE[-1] = base_[0], base_[-1]
tck = splprep(BAHN_SCHLEIFE.T, s=0, k=3)[0]
dx1, dy1 = splev(uu, tck, der=1); dx2, dy2 = splev(uu, tck, der=2)
kr = np.abs(dx1 * dy2 - dy1 * dx2) / np.power(dx1 ** 2 + dy1 ** 2, 1.5)
SCHLEIFE_RMIN = float(1 / kr[5:-5].max())
VERKEHR_STATS.update(ring_teile=RING_LEN, ring_km=length(RING) / 1000, ring_zmin=float(zprof(RING).min()), ring_zmax=float(zprof(RING).max()),
                     pass_n_km=length(PASS_N) / 1000, pass_s_km=length(PASS_S) / 1000, pass_w_km=length(PASS_W) / 1000,
                     pass_w_hoehe=float(pw_z.max()), schleife_km=length(BAHN_SCHLEIFE) / 1000, schleife_rmin=SCHLEIFE_RMIN)

# ---------------------------------------------------------------- SVG
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", wasser="#2f6b9e", kontur="#2a2622", schrift="#1a1a1a",
         schrift2="#5a584f", schrift3="#7a766a", papier="#f4f1ea", weg="#cbbfa2", bau="#5c5442",
         rot="#8a1216", ziegel_h="#c07a52", acker="#d6cc9c", fels="#a9a396", firn="#e9eff1")
out = []
# Entwurfsvermerk nur für noch offene Gegenstände (Simon, 07.12.2026: Bestätigtes trägt keinen Entwurfsvermerk)
_ENTWURF_OFFEN = (lambda k: False)   # derzeit nichts offen; offene Gegenstände hier eintragen
def _ohne_entwurf(m):
    k = m.group(0)
    if _ENTWURF_OFFEN(k): return k
    return k.replace(" (Entwurf)", "").replace(", Entwurf)", ")").replace("(Entwurf, ", "(").replace(" *(Entwurf)*", "")
def w(s): out.append(re.sub(r"<!--.*?-->", _ohne_entwurf, s))
def path_from_segs(segs, close=True):
    d = []
    for s in segs:
        if len(s) < 3: continue
        s = s[::2] if len(s) > 40 else s
        d.append("M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in s) + (" Z" if close else ""))
    return " ".join(d)
def poly_d(p, close=True):
    return "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in p) + (" Z" if close else "")
def filled(field, level, fill, extra=""):
    fig = plt.figure(); cs = plt.contourf(xs, ys, field, [level, 1e9]); plt.close(fig)
    segs = []
    for pth in cs.get_paths():
        for poly in pth.to_polygons(): segs.append(poly)
    return f'<path d="{path_from_segs(segs)}" fill="{fill}" fill-rule="evenodd" {extra}/>'

w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 7200}" height="{H}" viewBox="0 0 {W + 7200} {H}">')   # Rand rechts für die Legende (Entwurf)
w(f"""<!-- Stadtplan · Stufe a Gelände (freigegeben)
Maßstab 1 : 1 — 1 Einheit = 1 m. Blatt 24 x 24 km, Norden oben, Nullpunkt oben links.
Palette (Standardpalette Leitfaden Pläne, ergänzt um Acker, Fels, Firn):
 Grün {P['gruen']} · helles Grün {P['hgruen']} · Wasser {P['wasser']} · Kontur {P['kontur']} · Schrift {P['schrift']} / {P['schrift2']} / {P['schrift3']}
 Papier {P['papier']} · Weg {P['weg']} · Bau {P['bau']} · Akzent Rot {P['rot']} · Ziegel hell {P['ziegel_h']}
 Acker {P['acker']} · Fels/Geröll {P['fels']} · Firn/Gletscher {P['firn']}
Stadtgebiet {a:.1f} km² (Grenze bei geglätteter Höhe {L:.0f} m) -->""")
w(f'<rect width="{W + 7200}" height="{H}" fill="{P["papier"]}"/>')
w('<!-- Talboden und Wiesen -->')
w(filled(np.where(hs < 1950, 1.0, 0.0), 0.5, P["hgruen"], 'opacity="0.55"'))
w('<!-- Almen und Matten zwischen Waldgrenze und Fels -->')
w(filled(almen, 0.5, P["hgruen"], 'opacity="0.8"'))
w('<!-- Bergwald bis zur Waldgrenze -->')
# Burgberg ST-34: die Waldinsel auf der Kuppe (Raster 50 m) entfällt, dafür ein Burggarten mit Hangwald,
# der der Zwingermauer in ca. 30 m Abstand folgt (Entwurf)
_bw_lab, _ = ndimage.label(bergwald > 0.5)
_bw_k = _bw_lab[int(round(BURG_PH[:, 1].mean() / G)), int(round(BURG_PH[:, 0].mean() / G))]
_bergwald_karte = bergwald.copy()
if _bw_k and (_bw_lab == _bw_k).sum() < 200: _bergwald_karte[_bw_lab == _bw_k] = 0.0
w(filled(_bergwald_karte, 0.5, P["gruen"], 'opacity="0.75"'))
_bx0, _by0 = BURG_PH.min(0) - 60; _bx1, _by1 = BURG_PH.max(0) + 60
_bgx, _bgy = np.meshgrid(np.arange(_bx0, _bx1, 2.0), np.arange(_by0, _by1, 2.0))
_bin = Path(BURG_PH).contains_points(np.c_[_bgx.ravel(), _bgy.ravel()]).reshape(_bgx.shape)
_bdist = ndimage.distance_transform_edt(~_bin) * 2.0
fig = plt.figure(); _bcs = plt.contour(_bgx, _bgy, _bdist, [30.0]); plt.close(fig)
BURGGARTEN = max(_bcs.allsegs[0], key=len)[::3]
BURGGARTEN = np.c_[[ndimage.uniform_filter1d(BURGGARTEN[:, k], 7, mode="wrap") for k in (0, 1)]].T   # Rand geglättet
w(f'<path d="{poly_d(BURGGARTEN)}" fill="{P["gruen"]}" opacity="0.75"/><!-- ST-34 Burggarten mit Hangwald, ca. 30 m um die Zwingermauer (Entwurf) -->')
w('<!-- Fels und Geröll über ca. 2.250 m -->')
_FELSFELD = hs + 40 * smooth_noise(200, 1)                       # für den Messblock aufbewahrt
w(filled(_FELSFELD, 2300, P["fels"]))
w('<!-- Firn und Gletscher: Nordseiten ab ca. 2.430 m, sonst ab ca. 2.650 m -->')
w(filled(ice_field, 2650, P["firn"], f'stroke="{P["wasser"]}" stroke-width="6" stroke-opacity="0.5"'))
w('<!-- Felder (Fluren aus Parzellenstreifen) -->')
w('<g fill="%s" stroke="%s" stroke-width="5">' % (P["acker"], P["schrift3"]))
for f in FELDER: w(f'<path d="{poly_d(f)}"/>')
w('</g>')

w('<!-- Einzelhöfe an den Feldern (Entwurf): Hofstelle 50 x 40 m mit Wohnhaus, Scheune und Stall, der MacPherson-Hof (freigegeben) nach seinem Lageplan 110 x 94 m mit den Weiden am Hof; Feldweg 4 m zur nächsten Hauptstraße -->')
_m_hof = np.zeros_like(low)
for _h in EINZELHOEFE: _m_hof |= poly_mask(_h["poly"])
_av_fw = blocked_out | (m_felder & ~_m_hof) | poly_mask(TRAIN_BUF)   # Feldweg um das Trainingszentrum ST-64 herum (Entwurf)
MPH0 = np.array([7811.0, 13728.0])   # MacPherson-Hof: Nullpunkt des Lageplans (Nordwestecke des alten Hofs), 150 m westlich der Feldspitze, damit Hofstelle und Weiden frei vom Feld liegen
EINZELHOEFE[0]["start"] = MPH0 + (-10, 39)   # MacPherson-Hofweg endet an der Einfahrt im Westen (Lageplan y = 39)
def _dicht(l_, d=20):
    l_ = np.asarray(l_, float); o = [l_[0]]
    for p_, q_ in zip(l_[:-1], l_[1:]):
        n_ = max(1, int(np.hypot(*(q_ - p_)) // d)); o += [p_ + (q_ - p_) * t_ / n_ for t_ in range(1, n_ + 1)]
    return np.array(o)
_ziele_fw = np.vstack([_dicht(l_) for l_ in list(HAUPT.values()) + [RING, PASS_N, PASS_S, PASS_W, PASS, LANDSTR_O, ZUF_RENN, BUNDESSTR]])   # alle Straßen außerhalb der Stadt
for _k_, _h in enumerate(EINZELHOEFE):
    _c = _h["c"]
    _st = _c - _h["u"] * 22                                                # Ausfahrt an der Feldseite der Hofstelle
    _dd = np.hypot(*(_ziele_fw - _c).T); _cand = []
    for _i in np.argsort(_dd):                                          # drei nächste, voneinander entfernte Straßenpunkte
        if all(np.hypot(*(_ziele_fw[_i] - q_)) > 400 for q_ in _cand): _cand.append(_ziele_fw[_i])
        if len(_cand) == 3: break
    _best = None
    for _zz in _cand:
        try:
            _p = route(tuple(_h.get("start", _c + _h["u"] * 30)), tuple(_zz), 0.12, _av_fw & ~poly_mask(np.array([_zz - 60, _zz + (60, -60), _zz + 60, _zz + (-60, 60)])), water_pen=3000, climb_w=6.0, step=2)
        except RuntimeError:
            continue
        _wi_ = [int(np.clip(y_, 0, H - 1) / G) for x_, y_ in _p]; _wj_ = [int(np.clip(x_, 0, W - 1) / G) for x_, y_ in _p]
        _sc = length(_p) + 1500 * int(np.sum(np.diff(np.r_[0, m_water[_wi_, _wj_].astype(int)]) == 1))   # kürzester Weg, Flussquerung teuer
        if _best is None or _sc < _best[0]: _best = (_sc, _p)
    _fw = _best[1] if _best else np.array([_c, _cand[0]])
    _tb = Path(TRAIN_BUF)
    if any(_tb.intersects_path(Path(np.array([_p0, _p1]))) for _p0, _p1 in zip(_fw[:-1], _fw[1:])):   # Umweg an West- und Südseite des Trainingszentrums ST-64 (Entwurf)
        _i0 = max(k_ for k_ in range(len(_fw)) if _fw[k_][0] < 11685 and _fw[k_][1] < 8895 and not _tb.contains_point(_fw[k_]))
        _fw = np.vstack([_fw[:_i0 + 1], [(11670, 8700), (11670, 8910), (12000, 8910)], _fw[-1:]])
    _h["weg"] = _fw; _h["weg_m"] = round(length(_fw))
    _wi = [int(np.clip(y_, 0, H - 1) / G) for x_, y_ in _fw]; _wj = [int(np.clip(x_, 0, W - 1) / G) for x_, y_ in _fw]
    _h["bruecken"] = int(np.sum(np.diff(np.r_[0, m_water[_wi, _wj].astype(int), 0]) == 1))
    print("FELDWEG", _k_ + 1, len(_fw), _h["weg_m"], [round(float(v)) for v in _fw[-1]])
    _fwz = _fw   # alle Punkte, damit der Weg nicht über das Trainingszentrum ST-64 abkürzt (Entwurf)
    w(f'<path d="{poly_d(_fwz, False)}" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><!-- Feldweg 4 m zum Einzelhof {_k_ + 1}, ca. {_h["weg_m"]} m, Brücken {_h["bruecken"]} (Entwurf) -->')
    for _q in _fw[np.where(np.diff(np.r_[0, m_water[_wi, _wj].astype(int)]) == 1)[0]]:
        w(f'<circle cx="{_q[0]:.0f}" cy="{_q[1]:.0f}" r="18" fill="none" stroke="{P["kontur"]}" stroke-width="5"/><!-- Holzbrücke des Feldwegs über den Fluss (Entwurf) -->')
# ---- MacPherson-Hof (Einzelhof 1) nach dem Lageplan Plaene/MacPherson_Hof/MacPherson_Hof_Lageplan.py:
# Hofstelle 110 x 94 m, Norden oben; Lageplan-Nullpunkt (Nordwestecke des alten Hofs) bei MPH0 (oben festgelegt),
# der Hofweg endet an der Mitte der Einfahrt (Lageplan y = 39).
MPH_WEIDEN = ((110, -16, 104, 96, "Schaf- und Ziegenweide 104 x 96 m, rund 1,0 ha, direkt am Stall"),
              (-60, 80, 200, 250, "Winterweide der Rinder 200 x 250 m, 5,0 ha, am offenen Laufstall; Hecke an der Westseite"))
MPH_FLAECHEN = ((0, 0, 45, 33, "gruen", "Obstgarten mit Bauerngarten 45 x 33 m"), (0, 36, 47, 6, "weg", "Hofeinfahrt 6 m von Westen"),
                (47, 25, 40, 30, "weg", "Hofplatz 40 x 30 m"), (3, 45, 20, 11, "weg", "Parkplatz für Besucher 20 x 11 m"))
MPH_BAUTEN = ((25, 21, 16, 11, "Wohnhaus 16 x 11 m"), (5, 23, 10, 8, "Wohnhaus 2, 10 x 8 m"),
              (26, 45, 15, 11, "Hofladen mit Käserei 15 x 11 m"), (41.5, 45, 4, 10, "Unterstand für das Marktmobil 4 x 10 m"),
              (3, 58.5, 12, 6, "Carport 12 x 6 m"), (48, 3, 30, 18, "Scheune 30 x 18 m"), (80, 4, 24, 15, "Maschinenhalle 24 x 15 m"),
              (48, -14, 56, 10.5, "Gerätehalle 56 x 10,5 m"), (97, 24, 11, 22, "Stall für Schafe und Ziegen 11 x 22 m"),
              (108, 24, 7, 22, "Überdachter Auslauf 7 x 22 m"), (47, 58, 40, 20, "Laufstall 40 x 20 m, nach Süden offen"),
              (89, 62, 10, 15, "Mistplatte 10 x 15 m"), (89, 50, 8, 5, "BHKW-Häuschen 8 x 5 m"))
def _mph(x_, y_, b_, h_):
    o_ = MPH0 + (x_, y_); return np.array([o_, o_ + (b_, 0), o_ + (b_, h_), o_ + (0, h_)])
for _k_, _h in enumerate(EINZELHOEFE):
    _c, _u, _v = _h["c"], _h["u"], _h["v"]
    if _k_ == 0:
        for _x, _y, _b, _hh, _nm in MPH_WEIDEN:
            w(f'<path d="{poly_d(_mph(_x, _y, _b, _hh))}" fill="{P["gruen"]}" fill-opacity="0.3" stroke="{P["kontur"]}" stroke-width="1" stroke-dasharray="6 4"/><!-- MacPherson-Hof: {_nm} -->')
        _hk = MPH0 + (-60, 82)
        w(f'<path d="M{_hk[0]:.0f},{_hk[1]:.0f} L{_hk[0]:.0f},{_hk[1] + 246:.0f}" stroke="{P["gruen"]}" stroke-width="5"/><!-- MacPherson-Hof: Hecke als Windschutz an der Westseite der Winterweide -->')
        w(f'<path d="{poly_d(_mph(0, -14, 110, 94))}" fill="{P["weg"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="1"/><!-- Einzelhof 1: MacPherson-Hof, Hofstelle 110 x 94 m, ca. {round(_dcity(MPH0 + (55, 33)))} m vom Stadtrand -->')
        for _x, _y, _b, _hh, _f, _nm in MPH_FLAECHEN:
            w(f'<path d="{poly_d(_mph(_x, _y, _b, _hh))}" fill="{P[_f]}" fill-opacity="0.6"/><!-- MacPherson-Hof: {_nm} -->')
        for _x, _y, _b, _hh, _nm in MPH_BAUTEN:
            w(f'<path d="{poly_d(_mph(_x, _y, _b, _hh))}" fill="{P["acker"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- MacPherson-Hof: {_nm} -->')
        for _cy, _nm in ((58, "Fermenter, Ø 10 m"), (71.5, "Gärrestlager, Ø 10 m")):
            _q = MPH0 + (104.5, _cy)
            w(f'<circle cx="{_q[0]:.1f}" cy="{_q[1]:.1f}" r="5" fill="{P["acker"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- MacPherson-Hof: {_nm} -->')
        continue
    w(f'<path d="{poly_d(_h["poly"])}" fill="{P["weg"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="1"/><!-- Einzelhof {_k_ + 1}: Hofstelle 50 x 40 m, ca. {_h["d_stadt"]} m vom Stadtrand (Entwurf) -->')
    for _a0, _a1, _b0, _b1, _nm in ((-18, -4, -22, 0, "Wohnhaus 14 x 22 m"), (2, 18, -22, 8, "Scheune 16 x 30 m"), (-18, -4, 4, 22, "Stall 14 x 18 m")):
        _q = np.array([_c + _u * _a0 + _v * _b0, _c + _u * _a1 + _v * _b0, _c + _u * _a1 + _v * _b1, _c + _u * _a0 + _v * _b1])
        w(f'<path d="{poly_d(_q)}" fill="{P["acker"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Einzelhof {_k_ + 1}: {_nm} (Entwurf) -->')
print("EINZELHOEFE", json.dumps([dict(flur=_h["flur"] + 1, x=round(float(_h["c"][0])), y=round(float(_h["c"][1])), d_stadt=_h["d_stadt"], weg_m=_h["weg_m"], bruecken=_h["bruecken"]) for _h in EINZELHOEFE]))
# Alte Wassermühle der Familie Munro am Steinbach, knapp 2 km vom Munro-Hof (TB LAF Kap. 3)
_mp = np.array([15919.0, 5980.0]); _mu = np.array([8.0, 16.0]) / np.hypot(8, 16); _mv = np.array([_mu[1], -_mu[0]])
_mc = _mp + _mv * 14
_mq = np.array([_mc + _mu * a_ + _mv * b_ for a_, b_ in ((-7, -5), (7, -5), (7, 5), (-7, 5))])
w(f'<path d="{poly_d(_mq)}" fill="{P["acker"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Alte Wassermühle der Familie Munro, 14 x 10 m, am Steinbach; Mühlrad zum Bach -->')
_mr = _mp + _mv * 6
w(f'<circle cx="{_mr[0]:.0f}" cy="{_mr[1]:.0f}" r="4" fill="none" stroke="{P["kontur"]}" stroke-width="1.5"/><!-- Mühlrad der alten Wassermühle der Familie Munro -->')
w(f'<text x="{_mc[0] - 30:.0f}" y="{_mc[1] + 8:.0f}" font-family="Georgia, serif" font-size="22" fill="{P["schrift"]}" text-anchor="end" font-style="italic" stroke="{P["papier"]}" stroke-width="3" paint-order="stroke">alte Mühle</text>')
w('<!-- Talwald, lose verteilt -->')
w(filled(talwald, 0.95, P["gruen"], 'opacity="0.85"'))
w('<!-- Höhenlinien: 100 m, Zählkurven 500 m, im Tal zusätzlich 50 m -->')
fig = plt.figure(); cs = plt.contour(xs, ys, hs, np.arange(950, 3100, 50)); plt.close(fig)
for lev, segs in zip(cs.levels, cs.allsegs):
    lev = int(round(lev))
    if lev % 100 and lev > 1250: continue
    sw, op, dash = (14, 0.75, "") if lev % 500 == 0 else ((7, 0.55, "") if lev % 100 == 0 else (5, 0.45, ' stroke-dasharray="60 40"'))
    w(f'<path d="{path_from_segs(segs, close=False)}" fill="none" stroke="{P["bau"]}" stroke-width="{sw}" stroke-opacity="{op}"{dash}><title>{lev} m</title></path>')
w('<!-- Gewässer -->')
w(f'<path d="{poly_d(TALSEE)}" fill="{P["wasser"]}" fill-opacity="0.85"/><!-- See, ca. {area(TALSEE)/1e6:.2f} km², 996 m -->')
w(f'<path d="{poly_d(BERGSEE)}" fill="{P["wasser"]}" fill-opacity="0.85"/><!-- Bergsee, ca. {area(BERGSEE)/1e6:.2f} km², 1.900 m -->')
w(f'<path d="{poly_d(GEBIRGSFLUSS, False)}" fill="none" stroke="{P["wasser"]}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><!-- Gebirgsfluss 10 m -->')
w(f'<path d="{poly_d(FLUSS, False)}" fill="none" stroke="{P["wasser"]}" stroke-width="28" stroke-linejoin="round" stroke-linecap="round"/><!-- Fluss 28 m -->')
w(f'<path d="{poly_d(KANAL, False)}" fill="none" stroke="{P["wasser"]}" stroke-width="8" stroke-linejoin="round"/><!-- Kanal 8 m, in der bebauten Fläche gerade Abschnitte -->')
for k, p_ in KS.items():
    w(f'<path d="{poly_d(p_)}" fill="{P["wasser"]}" fill-opacity="0.85"/><!-- {k}, ca. {area(p_)/1e4:.1f} ha -->')
for b_ in BAECHE:
    w(f'<path d="{poly_d(b_, False)}" fill="none" stroke="{P["wasser"]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><!-- Bach 4 m -->')
for x_, y_, dz in WASSERFAELLE:
    w(f'<g transform="translate({x_:.0f},{y_:.0f})"><circle r="70" fill="{P["papier"]}" stroke="{P["wasser"]}" stroke-width="14"/><path d="M-30,-35 L-30,35 M0,-35 L0,35 M30,-35 L30,35" stroke="{P["wasser"]}" stroke-width="12"/></g><!-- Wasserfall, ca. {dz:.0f} m Fall auf 100 m -->')
w('<!-- Bebaute Flächen (Umriss) -->')
w(f'<path d="{poly_d(CITY)}" fill="{P["ziegel_h"]}" fill-opacity="0.35" stroke="{P["ziegel_h"]}" stroke-width="12"/><!-- bebaute Stadt -->')
w(f'<path d="{poly_d(ALTSTADT)}" fill="{P["ziegel_h"]}" fill-opacity="0.45" stroke="none"/><!-- Altstadt; die Stadtmauer steht als Grundriss bei ST-10 (Entwurf) -->')
# Wallgarten (Entwurf): grüner Gürtel zwischen Stadtmauer und Rhiannonring, angelegt mit dem Ring 1866; Bäume und die Wallpromenade rund um die Mauer
w(f'<path d="{poly_d(ring_pts)} {poly_d(ALTSTADT)}" fill="{P["hgruen"]}" fill-opacity="0.55" fill-rule="evenodd" stroke="none"/><!-- Wallgarten, ca. {(area(ring_pts) - area(ALTSTADT)) / 1e4:.0f} ha -->')
WALLPROMENADE = blob(12000, 10900, 655, 515, rot=-0.35, rough=0.06, n=48, seed=42)
w(f'<path d="{poly_d(WALLPROMENADE)}" fill="none" stroke="{P["papier"]}" stroke-width="4" stroke-dasharray="14 8"/><!-- Wallpromenade, ca. {length(np.r_[WALLPROMENADE, WALLPROMENADE[:1]]) / 1000:.1f} km -->')
_wr = np.random.default_rng(1866)
from matplotlib.path import Path as _MPw
_rw, _aw = _MPw(ring_pts), _MPw(ALTSTADT)
_bb_ = ring_pts.min(0), ring_pts.max(0); _bz = 0
for _q in _wr.uniform(_bb_[0], _bb_[1], (9000, 2)):
    if _rw.contains_point(_q) and not _aw.contains_point(_q) and min(np.hypot(*(ring_pts - _q).T)) > 14 and min(np.hypot(*(ALTSTADT - _q).T)) > 14 and abs(np.hypot(*(WALLPROMENADE - _q).T).min()) > 6:
        w(f'<circle cx="{_q[0]:.0f}" cy="{_q[1]:.0f}" r="{_wr.uniform(4, 7):.1f}" fill="{P["gruen"]}" fill-opacity="0.8"/>'); _bz += 1
        if _bz >= 700: break
print("WALLGARTEN", dict(ha=round((area(ring_pts) - area(ALTSTADT)) / 1e4, 1), promenade_km=round(length(np.r_[WALLPROMENADE, WALLPROMENADE[:1]]) / 1000, 2), baeume=_bz))
for nm, d_ in (("Glenhaven", DORF_O), ("Neelville", DORF_V)):
    w(f'<path d="{poly_d(d_)}" fill="{P["ziegel_h"]}" fill-opacity="0.45" stroke="{P["ziegel_h"]}" stroke-width="10"/><!-- {nm} -->')
w('<!-- Platzhalterflächen -->')
for nm, r_ in (("Stadion", STADION), ("Arena", ARENA)):          # Rennstrecke: Grundriss ST-44 (Entwurf), kein Platzhalter mehr
    w(f'<path d="{poly_d(r_)}" fill="{P["weg"]}" fill-opacity="0.6" stroke="{P["kontur"]}" stroke-width="10" stroke-dasharray="50 30"/><!-- {nm} (Platzhalter) -->')
w('<!-- Grenzen: Gemarkungen innen, Gemeindegebiete, Nationalpark -->')
for g in GEM_INNER:
    w(f'<path d="{poly_d(g, False)}" fill="none" stroke="{P["schrift2"]}" stroke-width="8" stroke-dasharray="20 60"/>')
for nm, g in (("Stadtgebiet", STADT), ("Gemarkung Glenhaven", DORFO_G), ("Gemarkung Neelville", DORFV_G), ("Gemarkung Candlewick (Entwurf)", BERGS_G)):
    w(f'<path d="{poly_d(g)}" fill="none" stroke="{P["kontur"]}" stroke-width="22" stroke-dasharray="160 50 30 50"/><!-- {nm}, {area(g)/1e6:.1f} km² -->')
# Nationalpark: alles Gebirge außerhalb der Gemeindegebiete
np_d = []
cur = []
for x_, y_ in NP:
    if min(x_, y_, W - x_, H - y_) < 300:
        if len(cur) > 1: np_d.append(cur)
        cur = []
    else: cur.append((x_, y_))
if len(cur) > 1: np_d.append(cur)
NP_D = " ".join(poly_d(np.array(c), False) for c in np_d)
w(f'<path d="{NP_D}" fill="none" stroke="{P["gruen"]}" stroke-width="70" stroke-opacity="0.55" stroke-dasharray="250 80"/><!-- Nationalparkgrenze -->')

w('<!-- Stufe b Verkehr (freigegeben) -->')
LS = float(__import__("os").environ.get("LINIENFAKTOR", "1"))   # nur für Übersichtsbilder > 1
_ALLE_STR = []
def strasse(p, breite, fuell, rand=P["kontur"], kommentar=""):
    _ALLE_STR.append(np.asarray(p, float))
    w(f'<path d="{poly_d(p, False)}" fill="none" stroke="{rand}" stroke-width="{(breite + 3) * LS:.0f}" stroke-linejoin="round" stroke-linecap="round"/>')
    w(f'<path d="{poly_d(p, False)}" fill="none" stroke="{fuell}" stroke-width="{breite * LS:.0f}" stroke-linejoin="round" stroke-linecap="round"/><!-- {kommentar} -->')
BHF_STR_Y, BHF_STR_B, BHF_BAHN_Y = BAHNHOF[1] - 68.0, 10.0, BAHNHOF[1] + 350.0   # Straße am Bahnhof (Achse, Breite); Ende der Strecke, nördlich davon das Gleisfeld (Grundriss ST-23)
BAHN_ZEICHNUNG = np.r_[BAHN[BAHN[:, 1] >= BHF_BAHN_Y], [(float(np.interp(BHF_BAHN_Y, BAHN[::-1, 1], BAHN[::-1, 0])), BHF_BAHN_Y)]]
w(f'<path d="{poly_d(BAHN_ZEICHNUNG, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="{12 * LS:.0f}" stroke-linejoin="round"/>')
w(f'<path d="{poly_d(BAHN_ZEICHNUNG, False)}" fill="none" stroke="{P["papier"]}" stroke-width="{6 * LS:.0f}" stroke-dasharray="{60 * LS:.0f} {60 * LS:.0f}" stroke-linejoin="round"/><!-- Bahnstrecke, zweigleisig, ca. 12 m Bahnkörper, endet im Kopfbahnhof am Südrand der Bebauung -->')
strasse(RING, 4, P["weg"], kommentar=f"Ringstraße an der Waldgrenze, 4 m, einspurig mit Ausweichstellen, Wintersperre")
strasse(PASS_N, 5, P["weg"], kommentar="Passstraße Nord bis zur Ringstraße, 5 m")
strasse(PASS_S, 5, P["weg"], kommentar="Passstraße Süd bis zur Ringstraße, 5 m")
strasse(PASS_W, 6, P["weg"], kommentar=f"Passstraße West, 6 m, Passhöhe ca. {pw_z.max():.0f} m")
w(f'<path d="{poly_d(BAHN_SCHLEIFE, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="{8 * LS:.0f}" stroke-linejoin="round"/>')
w(f'<path d="{poly_d(BAHN_SCHLEIFE, False)}" fill="none" stroke="{P["papier"]}" stroke-width="{3 * LS:.0f}" stroke-dasharray="{60 * LS:.0f} {60 * LS:.0f}"/><!-- Bahnschleife bei Neelville, eingleisig, Haltepunkt am Dorfrand -->')
w(f'<rect x="{HP_DORF[0]-50*LS/2:.0f}" y="{HP_DORF[1]-50*LS/2:.0f}" width="{50*LS:.0f}" height="{50*LS:.0f}" fill="{P["rot"]}"/><!-- Haltepunkt Dorf (Vorland) -->')
strasse(PASS, 6, P["weg"], kommentar=f"Passstraße 6 m, Passhöhe ca. {pass_z.max():.0f} m")
strasse(LANDSTR_O, 7, P["weg"], kommentar="Landstraße nach Glenhaven, 7 m")
strasse(ZUF_RENN, 7, P["weg"], kommentar="Zufahrt Rennstrecke, 7 m")
strasse(BUNDESSTR, 9, P["ziegel_h"], kommentar="Bundesstraße 9 m, endet an der Stadtgrenze")
for nm, p in HAUPT.items():
    strasse(p, 14, P["papier"], kommentar=f"Hauptstraße 14 m (vorläufig): {nm}")
w(f'<path d="{poly_d(SEILBAHN, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="{4 * LS:.0f}" stroke-dasharray="{40 * LS:.0f} {25 * LS:.0f}"/><!-- Seilbahn (Pendelbahn, zwei Sektionen) -->')
def txt(x, y, s, size, col=None, weight="normal", anchor="middle", italic=False):
    col = col or P["schrift"]
    st = ' font-style="italic"' if italic else ""
    w(f'<text x="{x:.0f}" y="{y:.0f}" font-family="Georgia, serif" font-size="{size}" fill="{col}" font-weight="{weight}" text-anchor="{anchor}"{st} stroke="{P["papier"]}" stroke-width="{size*0.12:.0f}" paint-order="stroke">{s}</text>')
# ---- Stufe c Altstadt: Hauptplatz ----
X0, YC = 12000.0, 10715.0          # Mitte der geraden Platzseite (Kathedralenseite, Osten)
PL_A, PL_B = 70.0, 50.0            # Tiefe nach Westen, halbe Länge der geraden Seite
th = np.linspace(-np.pi/2, np.pi/2, 61)
PLATZ = np.c_[X0 - PL_A*np.cos(th), YC + PL_B*np.sin(th)]          # halbe Ellipse, gerade Seite x = X0
KATH = np.array([(X0+4, YC-30), (X0+129, YC-30), (X0+129, YC+30), (X0+4, YC+30)])   # vorgehaltene Fläche 125 x 60 m
def arcpt(deg, r=0.0):   # Punkt auf dem Bogen, deg 0 = Westscheitel, +90 = Nordecke
    t = np.radians(deg); return np.array([X0 - (PL_A+r)*np.cos(t), YC - (PL_B+r)*np.sin(t)])
def rechteck(c, nrm, lang, tief):
    n = nrm/np.hypot(*nrm); tt = np.array([-n[1], n[0]])
    return np.array([c + tt*lang/2, c - tt*lang/2, c - tt*lang/2 + n*tief, c + tt*lang/2 + n*tief])
def normale(deg):
    t = np.radians(deg); return np.array([-np.cos(t)/PL_A, -np.sin(t)/PL_B])
RATH = rechteck(arcpt(45, 8), normale(45), 55, 30)                  # vorgehaltene Fläche Rathaus 55 x 30 m am Nordbogen
TRAM = np.array([arcpt(d, 6) for d in np.linspace(-15, -88, 30)])   # Gleisachse am Südbogen
BRUNNEN = (X0 - PL_A*0.42, YC)
# ---- Stufe c Altstadt: Straßennetz ----
from scipy.spatial import Voronoi
from matplotlib.path import Path as _MP
_altP = _MP(ALTSTADT)
def _dseg_pt(p, L):
    a, b = L[:-1], L[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
    return float(np.min(np.hypot(*(a + ab * t[:, None] - p).T)))
def bogen(pts, n=40):
    pts = np.asarray(pts, float)
    tck_, _ = splprep(pts.T, s=0, k=min(3, len(pts) - 1))
    return np.array(splev(np.linspace(0, 1, n), tck_)).T
def _seg_x(p1, p2, q1, q2):
    d = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    return d(p1, p2, q1) * d(p1, p2, q2) < 0 and d(q1, q2, p1) * d(q1, q2, p2) < 0
def kreuzungen(line, other):
    out = []
    for i in range(len(line) - 1):
        for j in range(len(other) - 1):
            if _seg_x(line[i], line[i+1], other[j], other[j+1]):
                out.append(tuple((line[i] + line[i+1]) / 2))
    return out
# Hauptstraßen von den vier Toren zum Hauptplatz, leicht geschwungen, 12 m
ALT_HAUPT = {
    "Untertorstraße (Nordtor – Platz Nordecke)": bogen([(12050, 10320), (12085, 10470), (12045, 10590), (12008, 10650), (11985, 10690)]),
    "Salzstraße (Westtor – Platz Westscheitel)": bogen([(11300, 10850), (11520, 10790), (11740, 10745), (11905, 10717), (11950, 10715)]),
    "Diviciacosstraße (Südtor – Brücke – Platz Südostecke)": bogen([(12000, 11480), (11960, 11220), (12030, 10960), (12006, 10790), (11988, 10745)]),
    "Pilgerstraße (Osttor – südlich der Kathedrale – Platz Südostecke)": bogen([(12700, 10950), (12460, 10880), (12230, 10805), (12030, 10778), (11990, 10750)]),
}
# Uferstraße am Kanal innerhalb der Mauer, 6 m, 10 m neben der Kanalachse (Nordseite)
_kd_ = np.r_[0, np.cumsum(np.hypot(*np.diff(KANAL, axis=0).T))]; _ks = np.arange(0, _kd_[-1], 5.0)
_kdense = np.c_[np.interp(_ks, _kd_, KANAL[:, 0]), np.interp(_ks, _kd_, KANAL[:, 1])]
_kin = np.array([p for p in _kdense if _altP.contains_point(p)])
_kd = np.gradient(_kin, axis=0); _kn = np.c_[_kd[:, 1], -_kd[:, 0]] / np.hypot(*_kd.T)[:, None]
_kn = np.where((_kn[:, 1] < 0)[:, None], _kn, -_kn)          # Normale nach Norden
UFER = _kin + _kn * 12
UFER = np.array([p for p in UFER if _dseg_pt(p, PLATZ) > 14 and _altP.contains_point(p)])[::4]
# Gassen: unregelmäßiges Netz aus Blockgrenzen (Voronoi, geglättet), 2–6 m
_r = np.random.default_rng(77)
_bb = ALTSTADT.min(0), ALTSTADT.max(0)
_pts = _r.uniform(_bb[0], _bb[1], (900, 2)); _pts = _pts[[_altP.contains_point(p) for p in _pts]][:140]
for _ in range(3):                                        # zwei, drei Lloyd-Schritte: Blöcke gleichmäßiger, doch unregelmäßig
    vor = Voronoi(np.r_[_pts, ALTSTADT * 1.0 + (ALTSTADT - ALTSTADT.mean(0)) * 0.6])
    new = []
    for i, p in enumerate(_pts):
        reg = vor.regions[vor.point_region[i]]
        if -1 in reg or not reg: new.append(p); continue
        c = vor.vertices[reg].mean(0); new.append(c if _altP.contains_point(c) else p)
    _pts = np.array(new) + _r.normal(0, 12, (len(new), 2))
vor = Voronoi(np.r_[_pts, ALTSTADT + (ALTSTADT - ALTSTADT.mean(0)) * 0.6])
_sperr = np.r_[PLATZ, KATH, RATH]
_sperrP = [_MP(PLATZ), _MP(KATH), _MP(RATH)]
GASSEN = []
for (a_, b_) in vor.ridge_vertices:
    if a_ < 0 or b_ < 0: continue
    p1, p2 = vor.vertices[a_], vor.vertices[b_]
    seg = np.linspace(p1, p2, 8)
    if not all(_altP.contains_point(q) for q in seg): continue
    if any(P_.contains_point(q) for P_ in _sperrP for q in seg): continue
    if min(min(_dseg_pt(q, KATH), _dseg_pt(q, RATH)) for q in seg) < 6: continue
    # parallel zu einer Hauptstraße in weniger als 25 m: entfällt (dort stehen die Häuser der Hauptstraße)
    mid = (p1 + p2) / 2
    if any(_dseg_pt(mid, h_) < 25 and _dseg_pt(p1, h_) < 35 and _dseg_pt(p2, h_) < 35 for h_ in ALT_HAUPT.values()): continue
    if len(UFER) > 2 and _dseg_pt(mid, UFER) < 20 and _dseg_pt(p1, UFER) < 28 and _dseg_pt(p2, UFER) < 28: continue
    L_ = np.hypot(*(p2 - p1))
    if L_ < 12: continue
    # leicht krumm: Mittelpunkt seitlich versetzt
    nn = np.array([-(p2 - p1)[1], (p2 - p1)[0]]) / L_
    m2 = mid + nn * _r.normal(0, min(6, L_ * 0.06))
    GASSEN.append((bogen([p1, m2, p2], 8) if L_ > 30 else np.array([p1, p2]), float(_r.choice([2.5, 3, 4, 4, 5, 5, 6]))))
# Gassen über den Kanal: höchstens die mit Steg, sonst entfallen
_steg = [(g, b) for g, b in GASSEN if kreuzungen(g, KANAL)]
_steg.sort(key=lambda gb: -len(gb[0]))
STEGE_GASSEN = _steg[:4]
GASSEN = [(g, b) for g, b in GASSEN if not kreuzungen(g, KANAL)] + STEGE_GASSEN
# Kathedrale ST-07 (Entwurf): Grundriss nach dem 3D-Modell, Kuppelhalle 4 m hinter der Platzkante; die Gasse zwischen Block und Garten entfällt,
# die Gasse nördlich des Querhauses rückt nach Norden, damit vor dem Portalturm mindestens 3,5 m für die Feuerwehr bleiben
_kf = X0 + 4 + 114.6                      # Ursprung des Modells (Vierung West = -6)
def _kr(x1, x2, z): return np.array([(_kf + x1, YC - z), (_kf + x2, YC - z), (_kf + x2, YC + z), (_kf + x1, YC + z)])
# Koordinaten nach dem Bauwerksbuch Kathedrale (bestätigt) (Abschnitt Grundriss): x ab der Westfront nach Osten, y ab der Achse, Norden negativ
_KX0 = _kf - 109.2
def _kb(x, y): return np.array([_KX0 + x, YC + y])
def _kbr(x1, x2, y1, y2): return np.array([_kb(x1, y1), _kb(x2, y1), _kb(x2, y2), _kb(x1, y2)])
def _kbk(cx, cy, r, a1=-90, a2=90, n=25): return np.array([_kb(cx + r * np.cos(np.radians(t)), cy + r * np.sin(np.radians(t))) for t in np.linspace(a1, a2, n)])
KATH_KAP = [(a_, 4.0 if a_ == 0 else 3.5) for a_ in (-72, -36, 0, 36, 72)]; KATH_KR = 18.6   # Kapellenmitten auf r = 18,6 m          # fünf Kapellen: Winkel, Halbmesser innen
def _kranz():
    pts = []
    for t in np.linspace(-90, 90, 181):
        r = 16.5 + 2.0
        for a_, rk in KATH_KAP:
            d = np.radians(t - a_); cx, cy = KATH_KR * np.cos(np.radians(a_)), KATH_KR * np.sin(np.radians(a_))
            for rr in np.linspace(0, 30, 301):
                px, py = rr * np.cos(np.radians(t)), rr * np.sin(np.radians(t))
                if np.hypot(px - cx, py - cy) <= rk + 1.0: r = max(r, rr)
        pts.append(_kb(157.2 + r * np.cos(np.radians(t)), r * np.sin(np.radians(t))))
    return np.array(pts)
KATH_TEILE = {"Westbau mit drei Türmen, 24 × 67 m": _kbr(0, 24, -33.5, 33.5), "Langhaus, siebenschiffig, 13 Joche": _kbr(24, 94.2, -33.5, 33.5),
              "Vierung 33 × 33 m mit Kuppel": _kbr(94.2, 127.2, -16.5, 16.5), "Querhaus mit Giebeln, 24 × 99 m": _kbr(98.7, 122.7, -49.5, 49.5),
              "Chor 30 × 33 m": _kbr(127.2, 157.2, -16.5, 16.5), "Chorhaupt, Umgang und Kapellenkranz": _kranz()}
KATH_KUPPEL = np.array([_kf + 1.5, YC]); KATH_VIERUNG = np.array([_kf + 1.5, YC]); KATH_WEST = np.array([_kf - 97.2, YC])   # Kuppel über der Vierung, Westbau
GASSE_AUF = None
for _gi, (g, b) in enumerate(GASSEN):
    e = {(round(g[0][0]), round(g[0][1])), (round(g[-1][0]), round(g[-1][1]))}
    if (12140, 10673) in e and (12150, 10764) in e: GASSE_AUF = g
# kleine Plätze an Gassenkreuzungen
_knoten = {}
for g, b in GASSEN:
    for q in (g[0], g[-1]):
        k = (round(q[0]), round(q[1])); _knoten[k] = _knoten.get(k, 0) + 1
_kand = [np.array(k, float) for k, n in _knoten.items() if n >= 3 and _dseg_pt(np.array(k, float), PLATZ) > 120
         and min(_dseg_pt(np.array(k, float), h_) for h_ in ALT_HAUPT.values()) > 40 and _dseg_pt(np.array(k, float), ALTSTADT) > 60]
_kp = []
for c in sorted(_kand, key=lambda c: _r.random()):
    if all(np.hypot(*(c - d)) > 250 for d in _kp): _kp.append(c)
    if len(_kp) == 3: break
KLEINPLAETZE = [blob(c[0], c[1], _r.uniform(14, 22), _r.uniform(11, 16), rot=_r.uniform(0, 3), rough=0.12, n=18, seed=90 + i) for i, c in enumerate(_kp)]
# drei weitere kleine Plätze, gleichmäßig verteilt (am weitesten von den bestehenden Plätzen entfernt)
_r2 = np.random.default_rng(78)
_kand2 = [np.array(k, float) for k, n in _knoten.items() if n >= 3 and _dseg_pt(np.array(k, float), PLATZ) > 120
          and min(_dseg_pt(np.array(k, float), h_) for h_ in ALT_HAUPT.values()) > 30 and _dseg_pt(np.array(k, float), ALTSTADT) > 50]
_zent = [np.array(c) for c in _kp] + [PLATZ.mean(0)]
_kp2 = []
for _ in range(3):
    best = max(_kand2, key=lambda c: min(np.hypot(*(c - d)) for d in _zent))
    _kp2.append(best); _zent.append(best)
KLEINPLAETZE += [blob(c[0], c[1], _r2.uniform(14, 22), _r2.uniform(11, 16), rot=_r2.uniform(0, 3), rough=0.12, n=18, seed=95 + i) for i, c in enumerate(_kp2)]
_zz = [np.array(c) for c in _kp] + [np.array(c) for c in _kp2] + [PLATZ.mean(0)]
PLATZ_ABST = sorted(round(min(np.hypot(*(c - d)) for j, d in enumerate(_zz) if j != i)) for i, c in enumerate(_zz))
# Gasse nördlich des Querhauses der Kathedrale nach Norden gerückt (erst nach der Wahl der kleinen Plätze)
for _gi, (g, b) in enumerate(GASSEN):
    if g is GASSE_AUF: continue
    for _end in (0, -1):
        if np.hypot(*(g[_end] - np.array([12140.0, 10673.0]))) < 1.0:
            _w = np.linspace(1, 0, len(g)) if _end == 0 else np.linspace(0, 1, len(g))
            GASSEN[_gi] = (g + np.outer(_w, [0.0, -14.0]), b)
# Gassen am südlichen Querhausgiebel: mindestens 3,5 m Abstand für die Feuerwehr (Querhaus 99 m nach dem Bauwerksbuch)
_qs_y = YC + 49.5; _qx1, _qx2 = _KX0 + 98.7 - 6, _KX0 + 122.7 + 6
for _gi, (g, b) in enumerate(GASSEN):
    g = np.array(g, float); _need = _qs_y + 3.5 + b / 2
    _m = (g[:, 0] > _qx1) & (g[:, 0] < _qx2) & (g[:, 1] > YC) & (g[:, 1] < _need)
    if _m.any():
        _dy = float((_need - g[_m, 1]).max())
        _d = np.hypot(*(g - g[_m].mean(0)).T); _wgt = np.clip(1 - (_d - 12) / 40, 0, 1)
        GASSEN[_gi] = (g + np.outer(_wgt, [0.0, _dy]), b)
# Brücken und Tore
BRUECKEN = []
for h_ in ALT_HAUPT.values(): BRUECKEN += kreuzungen(h_, KANAL)
STEGE = [kreuzungen(g, KANAL)[0] for g, _ in STEGE_GASSEN]
TORE = []
for h_ in ALT_HAUPT.values(): TORE += kreuzungen(h_, np.r_[ALTSTADT, ALTSTADT[:1]])
w('<!-- Stufe c Altstadt: Straßennetz — Gassen 2–6 m, Uferstraße 6 m, Hauptstraßen 12 m, kleine Plätze, Brücken, Stege, Tore -->')
for g, b in GASSEN:
    if g is GASSE_AUF: continue
    w(f'<path d="{poly_d(g, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="{b + 1.2:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
for g, b in GASSEN:
    if g is GASSE_AUF: continue
    w(f'<path d="{poly_d(g, False)}" fill="none" stroke="{P["papier"]}" stroke-width="{b:.1f}" stroke-linecap="round" stroke-linejoin="round"/><!-- Gasse {b:.1f} m -->')
if len(UFER) > 2:
    strasse(UFER, 6, P["papier"], kommentar="Uferstraße am Kanal, 6 m")
_SPAET_NAMEN = []
def _beschrift(poly, name, groesse=12):
    _SPAET_NAMEN.append((np.asarray(poly, float).copy(), name, groesse))
def _beschrift_jetzt(poly, name, groesse=12):
    _p = np.asarray(poly, float); _j = len(_p) // 2; _m = _p[_j]
    _t = _p[min(_j + 3, len(_p) - 1)] - _p[max(_j - 3, 0)]
    _w = float(np.degrees(np.arctan2(_t[1], _t[0])))
    if _w > 90: _w -= 180
    if _w < -90: _w += 180
    w(f'<text x="{_m[0]:.1f}" y="{_m[1]:.1f}" transform="rotate({_w:.1f} {_m[0]:.1f} {_m[1]:.1f})" dy="-8" font-size="{groesse}" font-style="italic" text-anchor="middle" fill="{P["schrift"]}" font-family="serif" stroke="{P["papier"]}" stroke-width="1.5" paint-order="stroke">{name}</text>')
for nm, h_ in ALT_HAUPT.items():
    strasse(h_, 12, P["papier"], kommentar=f"Hauptstraße der Altstadt 12 m: {nm}")
    _beschrift(h_, nm.split(" (")[0], 14)   # Straßennamen der vier Hauptstraßen (nachgetragen 05.12.2026)
for i, kp in enumerate(KLEINPLAETZE):
    w(f'<path d="{poly_d(kp)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- kleiner Platz {i+1}, ca. {area(kp):.0f} m² -->')
# Brücken, Stege und Stadttore: Grundrisse bei ST-10, ST-12 und ST-13 (Entwurf)
w('<!-- Stufe c Altstadt: Hauptplatz, halbrund, gerade Seite an der Kathedrale -->')
w(f'<path d="{poly_d(PLATZ)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="2"/><!-- Hauptplatz ca. {area(PLATZ):.0f} m², 100 m gerade Seite, 70 m tief -->')
for nm, h_ in ALT_HAUPT.items():          # Einmündung der Hauptstraßen in den Platz: Platzkante offen
    w(f'<path d="{poly_d(h_[-8:], False)}" fill="none" stroke="{P["papier"]}" stroke-width="12" stroke-linecap="butt" stroke-linejoin="round"/><!-- Mündung in den Platz: {nm} -->')
for _nm, _kp in KATH_TEILE.items():
    w(f'<path d="{poly_d(_kp)}" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="2"/><!-- Kathedrale ST-07: {_nm} (Entwurf) -->')
for _nm, _kp in KATH_TEILE.items():
    w(f'<path d="{poly_d(_kp)}" fill="{P["weg"]}" stroke="none"/>')
def _kl(pts, sw=0.8, c=None): w(f'<path d="{poly_d(np.array(pts), False)}" fill="none" stroke="{c or P["kontur"]}" stroke-width="{sw}"/>')
def _kpf(x, y, r=0.9): q = _kb(x, y); w(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{r}" fill="{P["kontur"]}"/>')
w('<!-- Kathedrale ST-07: Binnengliederung nach der Koordinatentabelle des Bauwerksbuchs (Entwurf) -->')
for _y1, _y2, _nm in ((-10, 10, "Mittelturm 20 × 20 m, 142 m"), (-32.5, -14.5, "Westturm Nord 20 × 18 m, 94 m"), (14.5, 32.5, "Westturm Süd 20 × 18 m, 94 m")):
    w(f'<path d="{poly_d(_kbr(4, 24, _y1, _y2))}" fill="none" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- {_nm} (Entwurf) -->')
for _y in (-31.5, -24, -16.5, -9, 9, 16.5, 24, 31.5): _kl([_kb(24, _y), _kb(94.2 if abs(_y) > 16.5 else 94.2, _y)], 0.5)
for _y in (-16.5, -9, 9, 16.5): _kl([_kb(127.2, _y), _kb(157.2, _y)], 0.5)
for _k in range(14):
    _x = 24 + 5.4 * _k
    for _y in (-24, -16.5, -9, 9, 16.5, 24): _kpf(_x, _y, 1.1 if (_y in (-9, 9) and round(_x, 1) in (24.0, 34.8, 45.6, 72.6, 83.4, 94.2)) else 0.7)
    for _s in (-1, 1): w(f'<path d="{poly_d(_kbr(_x - 0.6, _x + 0.6, _s * 31.5, _s * 33.5))}" fill="{P["kontur"]}" stroke="none"/>')
for _x in (133.2, 139.2, 145.2, 151.2):
    for _y in (-16.5, -9, 9, 16.5): _kpf(_x, _y, 0.7)
for _t in range(-90, 91, 30): _kpf(157.2 + 9 * np.cos(np.radians(_t)), 9 * np.sin(np.radians(_t)), 0.8)
w(f'<path d="{poly_d(_kbk(157.2, 0, 9, n=19), False)}" fill="none" stroke="{P["kontur"]}" stroke-width="0.5"/>')
for _a, _rk in KATH_KAP:
    _c = (157.2 + KATH_KR * np.cos(np.radians(_a)), KATH_KR * np.sin(np.radians(_a)))
    w(f'<path d="{poly_d(_kbk(_c[0], _c[1], _rk, _a - 90, _a + 90, 15), False)}" fill="none" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Kapelle, Halbmesser {_rk} m (Entwurf) -->')
for _t in (-90, -54, -18, 18, 54, 90):
    _kl([_kb(157.2 + 16.5 * np.cos(np.radians(_t)), 16.5 * np.sin(np.radians(_t))), _kb(157.2 + 23.6 * np.cos(np.radians(_t)), 23.6 * np.sin(np.radians(_t)))], 1.4)
for _sx, _sy in ((94.2, -16.5), (127.2, -16.5), (94.2, 16.5), (127.2, 16.5)):
    _dx, _dy = (1 if _sx < 110 else -1), (1 if _sy < 0 else -1)
    for _i in range(4): _kpf(_sx + _dx * (0.8 + 2.33 * _i), _sy + _dy * (7.8 - 2.33 * _i), 1.1)
w(f'<circle cx="{KATH_KUPPEL[0]:.1f}" cy="{KATH_KUPPEL[1]:.1f}" r="18.2" fill="none" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- Kuppel über der Vierung, ca. 36 m (Entwurf) -->')
# Rathaus und Brunnen: Grundrisse bei ST-08 und ST-09 (Entwurf)
for off in (-1.5, 1.5):
    g_ = np.array([arcpt(d, 6+off) for d in np.linspace(-15, -88, 30)])
    w(f'<path d="{poly_d(g_, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="0.6"/>')
w('<!-- Straßenbahn am Südbogen, zweigleisig (Linienführung folgt mit den Stadtteilen) -->')
# ---- Stufe d: Grenzen der sechs Stadtteile und der vier Außengebiete ----
from matplotlib.path import Path as _GP
_cityP, _ringP, _stadtP = _GP(CITY), _GP(ring_pts), _GP(STADT)
def _dicht(line, step=10.0):
    line = np.asarray(line, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]; s_ = np.arange(0, d[-1], step)
    return np.c_[np.interp(s_, d, line[:, 0]), np.interp(s_, d, line[:, 1])]
def _verl(line, L=7000):
    line = [np.array(p, float) for p in line]; dv = line[-1] - line[-2]; dv /= np.hypot(*dv); return np.array(line + [line[-1] + dv * L])
def _abschnitte(line, keep):
    out, cur = [], []
    for p in _dicht(line):
        if keep(p): cur.append(p)
        else:
            if len(cur) > 2: out.append(np.array(cur))
            cur = []
    if len(cur) > 2: out.append(np.array(cur))
    return out
_c = (12000, 10900)
_kw = [p for p in KANAL if p[1] < 10800 and p[0] < 12350]
GRENZEN_ST = {
    "Nord | Nordwest (Nordachse, westlich der Arena)": _verl([_c, (12050, 10320), (12250, 9750), (12050, 9450), (11950, 8500)]),
    "Nordwest | West (Kanal, Westarm)": np.array([_c] + [tuple(p) for p in _kw[::-1]]),
    "West | Süd": _verl([_c, (11500, 11300), (10500, 12150), (9300, 12700)]),
    "Süd | Ost": _verl([_c, (12450, 11400), (12900, 12200), (13100, 13400)]),
    "Ost | Nord (Ostachse)": _verl([_c, (12700, 10950), (13600, 11050), (14300, 11150), (15100, 10900)]),
}
_in_bebaut = lambda p: _cityP.contains_point(p) and not _ringP.contains_point(p)
_cc = CITY.mean(0)
GRENZEN_AUSSEN = {}
for nm, deg in (("Nord | Ost", 45), ("Nord | West", 135), ("West | Süd", 225), ("Süd | Ost", 315)):
    t = np.radians(deg); v = np.array([np.cos(t), -np.sin(t)])
    GRENZEN_AUSSEN[nm] = np.array([_cc, _cc + v * 16000])
# ---- Stufe d (Entwurf): Stadtteil Süd — Bereiche und Straßen ----
_rs = 10.0; _x0s, _y0s = 8600.0, 8400.0; _nxs, _nys = 700, 560     # deckt Süd, West, Nordwest und Nord
_XX, _YY = np.meshgrid(_x0s + np.arange(_nxs) * _rs + 5, _y0s + np.arange(_nys) * _rs + 5)
_PP = np.c_[_XX.ravel(), _YY.ravel()]
_mcity = _cityP.contains_points(_PP).reshape(_nys, _nxs) & ~_ringP.contains_points(_PP).reshape(_nys, _nxs)
def _ras(line):
    m = np.zeros((_nys, _nxs), bool)
    for p in _dicht(line, 3.0):
        i, j = int((p[1] - _y0s) / _rs), int((p[0] - _x0s) / _rs)
        if 0 <= i < _nys and 0 <= j < _nxs: m[i, j] = True
    return ndimage.binary_dilation(m, iterations=1)
_bar = _ras(GRENZEN_ST["West | Süd"]) | _ras(GRENZEN_ST["Süd | Ost"])
_lab, _ = ndimage.label(_mcity & ~_bar)
SUED_M = _lab == _lab[int((12500 - _y0s) / _rs), int((12000 - _x0s) / _rs)]
SUED_M = ndimage.binary_closing(SUED_M, iterations=2)
_ADD_P = np.array([(11380, 12420), (12120, 12420), (12120, 13060), (11380, 13060)])     # Anschluss an den Bahnhof (Erweiterung der bebauten Fläche, Entwurf)
SUED_ADD = _GP(_ADD_P).contains_points(_PP).reshape(_nys, _nxs) & ~_cityP.contains_points(_PP).reshape(_nys, _nxs)
SUED_M = SUED_M | SUED_ADD
def _inm(m, p):
    i, j = int((p[1] - _y0s) / _rs), int((p[0] - _x0s) / _rs)
    return 0 <= i < _nys and 0 <= j < _nxs and bool(m[i, j])
_SA = np.array([(12000, 11480), (12050, 12950)], float)                  # Südachse in Süd
_ksued = np.array([p for p in KANAL if p[1] > 11400 and p[1] < 13300 and p[0] < 12400], float)
def _dist_m(line):
    m = np.zeros((_nys, _nxs), bool)
    for p in _dicht(line, 5.0):
        i, j = int((p[1] - _y0s) / _rs), int((p[0] - _x0s) / _rs)
        if 0 <= i < _nys and 0 <= j < _nxs: m[i, j] = True
    return ndimage.distance_transform_edt(~m) * _rs
_d_sa = _dist_m(_SA); _d_k = _dist_m(_ksued)
_d_bhf = np.hypot(_XX - BAHNHOF[0], _YY - BAHNHOF[1])
Z_GEWERBE = SUED_M & (_XX > BAHNHOF[0] + 180) & (_XX < 12020) & (_YY > 12620)
_platz_m = (np.abs(_XX - BAHNHOF[0]) < 75) & (_YY > BAHNHOF[1] - 165) & (_YY < BAHNHOF[1] - 55)
Z_KANAL = SUED_M & (_d_k < 140) & ~Z_GEWERBE
Z_BAHNHOF = SUED_M & ((_d_sa < 260) | SUED_ADD) & ~Z_KANAL & ~Z_GEWERBE & ~_platz_m & ~((_YY > BAHNHOF[1] - 60))
Z_BAHNGELAENDE = SUED_ADD & (_YY > BAHNHOF[1] - 60)
Z_WOHN = SUED_M & ~Z_KANAL & ~Z_BAHNHOF & ~Z_GEWERBE & ~Z_BAHNGELAENDE & ~_platz_m & ~SUED_ADD
def _umriss(m):
    fig = plt.figure(); cs_ = plt.contour(_x0s + np.arange(_nxs) * _rs + 5, _y0s + np.arange(_nys) * _rs + 5, ndimage.binary_opening(m, iterations=1).astype(float), [0.5]); plt.close(fig)
    return [sg for sg in cs_.allsegs[0] if len(sg) > 8]
# Straßen: Bahnhofsviertel als Raster entlang der Südachse (Blöcke ca. 130 x 100 m), 12 m
_ax = (_SA[1] - _SA[0]) / np.hypot(*(_SA[1] - _SA[0])); _nr = np.array([-_ax[1], _ax[0]])
S_BHF = []
for k in range(-4, 5):                                  # Längsstraßen parallel zur Achse
    if k == 0: continue
    a_ = _SA[0] + _nr * k * 100 - _ax * 200; b_ = _SA[1] + _nr * k * 100 + _ax * 200
    S_BHF += _abschnitte(np.array([a_, b_]), lambda p: _inm(Z_BAHNHOF, p))
for k in range(0, 20):                                  # Querstraßen
    c_ = _SA[0] + _ax * (60 + k * 130)
    S_BHF += _abschnitte(np.array([c_ - _nr * 400, c_ + _nr * 400]), lambda p: _inm(Z_BAHNHOF, p))
S_BHF = [sg for sg in S_BHF if length(sg) > 40]
S_BHF.append(_dicht(np.array([(BAHNHOF[0] + 75, BAHNHOF[1] - 110), (12045, BAHNHOF[1] - 110)]), 10.0))   # Bahnhofstraße: Bahnhofsplatz – Südachse
S_BHF.append(_dicht(np.array([(BAHNHOF[0], BAHNHOF[1] - 165), (BAHNHOF[0] + 40, 12450)]), 10.0))                 # vom Bahnhofsplatz nach Norden
# Kanalviertel: Uferstraßen beidseits (8 m), Querstraßen, Stege
_kd2 = _dicht(_ksued, 10.0); _kt = np.gradient(_kd2, axis=0); _kt /= np.hypot(*_kt.T)[:, None]; _kn2 = np.c_[-_kt[:, 1], _kt[:, 0]]
S_UFER = []
for sgn in (1, -1):
    S_UFER += _abschnitte(_kd2 + _kn2 * 14 * sgn, lambda p: _inm(Z_KANAL, p) or _inm(Z_BAHNHOF, p))
S_UFER = [sg for sg in S_UFER if length(sg) > 60]
S_KQ, STEGE_SUED = [], []
for i in range(6, len(_kd2) - 6, 9):
    p_, n_ = _kd2[i], _kn2[i]
    if not _inm(SUED_M, p_): continue
    for sgn in (1, -1):
        S_KQ += _abschnitte(np.array([p_ + n_ * 14 * sgn, p_ + n_ * 135 * sgn]), lambda q: _inm(Z_KANAL, q))
    if (i // 9) % 2 == 0: STEGE_SUED.append(p_)
S_KQ = [sg for sg in S_KQ if length(sg) > 30]
# Wohngebiet (nach Colmar): leicht geschwungene Wohnstraßen je Teilfläche, 6 m (Blöcke ca. 110 x 200 m)
S_WOHN = []
_labw, _nw = ndimage.label(Z_WOHN)
for _iw in range(1, _nw + 1):
    _mw = _labw == _iw
    if _mw.sum() < 400: continue
    _ptsw = np.c_[_XX[_mw], _YY[_mw]]; _cen = _ptsw.mean(0)
    _ev = np.linalg.eigh(np.cov((_ptsw - _cen).T))[1][:, -1]; _ev2 = np.array([-_ev[1], _ev[0]])
    _ext = np.abs((_ptsw - _cen) @ np.c_[_ev, _ev2]).max(0) + 50
    _inw = lambda p, m=_mw: _inm(m, p)
    _tt = np.linspace(-_ext[0], _ext[0], 120)
    for k in np.arange(-_ext[1], _ext[1], 110):
        line = _cen[None] + _tt[:, None] * _ev + (k + 18 * np.sin(_tt / 380 * 2 * np.pi + k))[:, None] * _ev2
        S_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 80]
    _tt2 = np.linspace(-_ext[1], _ext[1], 80)
    for k in np.arange(-_ext[0], _ext[0], 200):
        line = _cen[None] + (k + 15 * np.sin(_tt2 / 300 * 2 * np.pi))[:, None] * _ev + _tt2[:, None] * _ev2
        S_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 60]
# ---- Süd: bereinigtes Straßennetz (ohne lose Enden, ohne Doppelungen) und Grünplätze ----
from scipy.spatial import cKDTree
_xg = _x0s + np.arange(_nxs) * _rs + 5; _yg = _y0s + np.arange(_nys) * _rs + 5
def _glatt(p, eps=5.0, it=2):
    p = np.asarray(p, float)
    if len(p) > 3: p = np.r_[dp(p[:len(p)//2 + 1], eps)[:-1], dp(p[len(p)//2:], eps)]
    for _ in range(it):
        if len(p) < 3: break
        q = [p[0]]
        for a_, b_ in zip(p[:-1], p[1:]): q += [0.75 * a_ + 0.25 * b_, 0.25 * a_ + 0.75 * b_]
        q.append(p[-1]); p = np.array(q)
    return p
def _konturen(m):
    fig = plt.figure(); cs_ = plt.contour(_xg, _yg, m.astype(float), [0.5]); plt.close(fig)
    return [_glatt(sg) for sg in cs_.allsegs[0] if len(sg) > 6]
_PLATZ_M = _platz_m & SUED_M
# ---- Stufe d (Entwurf): Aubry-Ring ----
# glatter Verlauf auf 45 % zwischen Rhiannonring und Stadtrand, an die Feuerwache in Ost herangeführt;
# um die Grünplätze von Süd herum; im Kanal- und Bahnhofsviertel über deren vorhandene Straßen (Raster und Grachten bleiben)
from matplotlib.path import Path as _MP
from scipy.sparse import coo_matrix as _coo
from scipy.sparse.csgraph import dijkstra as _dijkstra
_ringP_ = _MP(ring_pts); _cityP_ = _MP(CITY); _cc_ = np.asarray(_c, float)
def _strahlrad(P_, th):
    d_ = np.array([np.cos(th), np.sin(th)]); lo, hi = 0.0, 6000.0
    for _ in range(40):
        m_ = (lo + hi) / 2
        if P_.contains_point(_cc_ + d_ * m_): lo = m_
        else: hi = m_
    return lo
_rth = np.linspace(0, 2 * np.pi, 720, endpoint=False)
_r_a = np.array([_strahlrad(_ringP_, t) for t in _rth]); _r_e = np.array([_strahlrad(_cityP_, t) for t in _rth])
_rr = _r_a + 0.45 * (_r_e - _r_a)
for _ in range(40): _rr = 0.25 * np.roll(_rr, 1) + 0.5 * _rr + 0.25 * np.roll(_rr, -1)
_fwz = np.array([13420.0, 11850.0]); _thf = np.arctan2(*(_fwz - _cc_)[::-1]) % (2 * np.pi)
_kf = int(round(_thf / (2 * np.pi) * 720)) % 720
_rr = _rr + ((np.hypot(*(_fwz - _cc_)) - 75) - _rr[_kf]) * np.exp(-(np.angle(np.exp(1j * (_rth - _thf))) / 0.35) ** 2)
# Grünplätze von Süd (Stand vor dem Ring) bleiben; der Ring weicht ihnen aus und läuft an ihrem Rand
GRUEN_SUED_FEST = [np.array(q, float) for q in [[[12795, 12140], [12797, 12143], [12800, 12150], [12804, 12161], [12811, 12174], [12815, 12192], [12818, 12212], [12820, 12236], [12820, 12264], [12819, 12285], [12817, 12301], [12814, 12311], [12811, 12314], [12805, 12317], [12797, 12319], [12786, 12320], [12774, 12320], [12763, 12319], [12755, 12317], [12749, 12314], [12746, 12311], [12740, 12303], [12733, 12291], [12725, 12275], [12715, 12255], [12708, 12236], [12702, 12217], [12700, 12199], [12700, 12181], [12705, 12168], [12716, 12158], [12732, 12153], [12753, 12152], [12770, 12150], [12782, 12148], [12789, 12146], [12791, 12144], [12793, 12142], [12794, 12141], [12795, 12140]], [[11255, 11760], [11256, 11760], [11258, 11761], [11261, 11762], [11264, 11763], [11268, 11767], [11271, 11772], [11274, 11780], [11276, 11790], [11272, 11805], [11262, 11826], [11244, 11852], [11221, 11883], [11202, 11907], [11189, 11922], [11181, 11930], [11179, 11930], [11176, 11929], [11173, 11927], [11169, 11924], [11166, 11921], [11160, 11913], [11153, 11901], [11145, 11885], [11135, 11865], [11135, 11847], [11144, 11830], [11163, 11814], [11192, 11801], [11215, 11789], [11232, 11780], [11242, 11772], [11248, 11768], [11251, 11764], [11254, 11761], [11255, 11760]], [[12505, 12800], [12509, 12800], [12518, 12800], [12526, 12802], [12531, 12806], [12546, 12809], [12572, 12810], [12593, 12808], [12601, 12804], [12607, 12802], [12614, 12803], [12619, 12808], [12620, 12818], [12622, 12826], [12626, 12831], [12629, 12848], [12630, 12879], [12628, 12904], [12624, 12918], [12616, 12927], [12604, 12934], [12588, 12938], [12567, 12937], [12545, 12920], [12525, 12885], [12512, 12854], [12510, 12836], [12508, 12825], [12504, 12819], [12502, 12813], [12503, 12806], [12505, 12801]], [[12425, 11550], [12426, 11573], [12428, 11628], [12432, 11669], [12436, 11681], [12439, 11690], [12440, 11704], [12444, 11719], [12452, 11734], [12459, 11747], [12460, 11758], [12450, 11768], [12426, 11781], [12408, 11774], [12402, 11743], [12398, 11718], [12394, 11709], [12391, 11700], [12390, 11686], [12386, 11669], [12378, 11650], [12377, 11632], [12389, 11616], [12398, 11603], [12400, 11592], [12405, 11580], [12416, 11563], [12423, 11552]]]]
for _gpoly in GRUEN_SUED_FEST:
    _gr = np.hypot(*(_gpoly - _cc_).T); _gth = np.arctan2(_gpoly[:, 1] - _cc_[1], _gpoly[:, 0] - _cc_[0]) % (2 * np.pi)
    _rin, _rout = _gr.min() - 14, _gr.max() + 14
    _dth = np.angle(np.exp(1j * (_rth[:, None] - _gth[None, :])))
    _span = (_dth.min(1) <= 0) & (_dth.max(1) >= 0)          # Strahlen, die den Grünplatz treffen
    _hit = _span & (_rr > _rin) & (_rr < _rout)
    if _hit.any():
        _ziel = _rin if np.mean(_rr[_hit] - _rin) < np.mean(_rout - _rr[_hit]) else _rout
        _wgt = np.zeros(len(_rth)); _wgt[_span] = 1.0
        for _ in range(12): _wgt = np.maximum(_wgt, 0.5 * (np.roll(_wgt, 1) + np.roll(_wgt, -1)))
        _wgt = np.clip(_wgt, 0, 1)
        _rr = _rr + (_ziel - _rr) * _wgt * (np.sign(_ziel - _rr) == np.sign(_ziel - np.mean(_rr[_hit])))
RING_GLATT = _cc_ + np.c_[_rr * np.cos(_rth), _rr * np.sin(_rth)]
# Abschnitt im Kanal- und Bahnhofsviertel: kürzester Weg über deren Straßen, der dem glatten Verlauf folgt
_ZKB = ndimage.binary_dilation(Z_KANAL | Z_BAHNHOF, iterations=3)
_in_z = np.array([_inm(_ZKB, p) for p in RING_GLATT]); _kz = np.where(_in_z)[0]
_k0, _k1 = int(_kz[0]), int(_kz[-1])
from scipy.spatial import cKDTree as _KD
_gl = list(S_BHF) + list(S_KQ) + list(S_UFER) + [np.asarray(HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"], float)]
_gp, _gid = [], []
for gi_, l_ in enumerate(_gl):
    d_ = _dicht(np.asarray(l_, float), 8.0); _gp.append(np.r_[d_, np.asarray(l_, float)[-1:]]); _gid += [gi_] * (len(d_) + 1)
_gp = np.concatenate(_gp); _gid = np.array(_gid)
_tg = _KD(_gp); _tr = _KD(_dicht(RING_GLATT, 5.0))
_rows, _cols, _w = [], [], []
def _kante(a_, b_, L_=None):
    L_ = np.hypot(*(_gp[a_] - _gp[b_])) if L_ is None else L_
    c_ = L_ * (1 + (_tr.query((_gp[a_] + _gp[b_]) / 2)[0] / 25.0) ** 2)
    _rows.extend([a_, b_]); _cols.extend([b_, a_]); _w.extend([c_, c_])
for k_ in range(len(_gp) - 1):
    if _gid[k_] == _gid[k_ + 1] and np.hypot(*(_gp[k_] - _gp[k_ + 1])) < 12: _kante(k_, k_ + 1)
for a_, b_ in _tg.query_pairs(10.0):
    if _gid[a_] != _gid[b_]: _kante(a_, b_)
_kd_ = _dicht(KANAL, 4.0); _tk_ = _KD(_kd_)
_seg_ = RING_GLATT[_k0:_k1 + 1]
_cp_i = _tk_.query(_seg_[np.argmin(_tk_.query(_seg_)[0])])[1]
_cp = _kd_[_cp_i]; _ct = _kd_[min(_cp_i + 3, len(_kd_) - 1)] - _kd_[max(_cp_i - 3, 0)]; _ct = _ct / np.hypot(*_ct); _cn = np.array([-_ct[1], _ct[0]])
_ba = _tg.query(_cp + _cn * 14)[1]; _bb = _tg.query(_cp - _cn * 14)[1]
RINGBRUECKE = np.array([_gp[_ba], _gp[_bb]])
_kante(_ba, _bb)
_G = _coo((_w, (_rows, _cols)), shape=(len(_gp), len(_gp))).tocsr()
_s0 = _tg.query(RING_GLATT[_k0])[1]; _s1 = _tg.query(RING_GLATT[_k1])[1]
_dist, _pred = _dijkstra(_G, indices=_s0, return_predecessors=True)
_weg = [_s1]
while _weg[-1] != _s0 and _pred[_weg[-1]] >= 0: _weg.append(_pred[_weg[-1]])
RING_KB = _gp[_weg[::-1]]
MRING = np.r_[RING_GLATT[:_k0], RING_KB, RING_GLATT[_k1 + 1:]]
MRING = np.r_[MRING, MRING[:1]]
RING_STATS = dict(ring_km=length(MRING) / 1000, kb_abschnitt_km=length(RING_KB) / 1000, kb_glatt_km=length(RING_GLATT[_k0:_k1 + 1]) / 1000,
                  weg_gefunden=bool(_weg[-1] == _s0), ringbruecke_m=float(np.hypot(*(RINGBRUECKE[0] - RINGBRUECKE[1]))),
                  r_min=float(_rr.min()), r_max=float(_rr.max()),
                  abstand_gruen_m=[round(float(np.hypot(*(_dicht(MRING, 5.0)[:, None, :] - g_[None, :, :]).transpose(2, 0, 1)).min())) for g_ in GRUEN_SUED_FEST])
_EXIST = [np.r_[ring_pts, ring_pts[:1]]] + [np.asarray(v, float) for v in HAUPT.values()] + [BUNDESSTR]
_EXIST.append(MRING)
_kan_tree = cKDTree(_dicht(KANAL, 4.0))
NET = []                         # (Linie, Breite, Art)
def _baum():
    pts, ids = [], []
    for i_, l_ in enumerate(_EXIST): d_ = _dicht(l_, 4.0); pts.append(d_); ids += [-1 - i_] * len(d_)
    for i_, (l_, _, _) in enumerate(NET): d_ = _dicht(l_, 4.0); pts.append(d_); ids += [i_] * len(d_)
    return cKDTree(np.concatenate(pts)), np.array(ids), np.concatenate(pts)
def _aufnehmen(line, breite, art, tol, maske=None, min_l=25.0, wasser=10.0):
    if len(line) < 2: return
    tree, _, _ = _baum(); d_ = _dicht(line, 4.0)
    if len(d_) < 2: return
    frei = tree.query(d_)[0] > tol
    if wasser: frei &= _kan_tree.query(d_)[0] > wasser
    if maske is not None: frei &= np.array([_inm(maske, p) for p in d_])
    run = []
    for p_, f_ in zip(d_, frei):
        if f_: run.append(p_)
        else:
            if len(run) > 1 and length(np.array(run)) >= min_l: NET.append((np.array(run), breite, art))
            run = []
    if len(run) > 1 and length(np.array(run)) >= min_l: NET.append((np.array(run), breite, art))
_SUED_W = ndimage.binary_dilation(SUED_M, iterations=2)
# 1 Rahmen: Rand des Stadtteils und Grenzen der Bereiche als Straßen
_OHNE_BAHN = ~ndimage.binary_dilation(Z_BAHNGELAENDE, iterations=2)
_aufnehmen(np.array([(11385.0, BAHNHOF[1] - 68), (12048.0, BAHNHOF[1] - 68)]), 10, "Straße am Bahnhof", 5, None)
_aufnehmen(np.array([(11925.0, 12560.0), (11925.0, BAHNHOF[1] - 68)]), 8, "Gewerbestraße", 5, None)
for sg in _konturen(SUED_M): _aufnehmen(sg, 8, "Randstraße", 16, _OHNE_BAHN | ~_SUED_W)
for m_ in (Z_KANAL, Z_BAHNHOF, Z_GEWERBE, _PLATZ_M):
    for sg in _konturen(m_): _aufnehmen(sg, 8, "Erschließungsstraße", 16, _SUED_W & _OHNE_BAHN)
# 2 Uferstraßen, 3 Straßen im Inneren der Bereiche
for sg in S_UFER: _aufnehmen(sg, 8, "Uferstraße", 10, _SUED_W, wasser=8.0)
for sg in S_BHF: _aufnehmen(sg, 12, "Straße Bahnhofsviertel", 22, Z_BAHNHOF | _PLATZ_M)
for sg in S_KQ: _aufnehmen(sg, 5, "Querstraße Kanalviertel", 18, Z_KANAL)
for sg in S_WOHN: _aufnehmen(sg, 6, "Wohnstraße", 22, Z_WOHN)
# 4 Enden an die nächste Straße anschließen; was danach noch lose endet und kurz ist, entfällt
def _lose_enden():
    tree, ids, pts = _baum(); lose = []
    for i_, (l_, b_, a_) in enumerate(NET):
        for e_ in (0, -1):
            dd, kk = tree.query(l_[e_], k=60)
            ok = [(d2, k2) for d2, k2 in zip(dd, kk) if ids[k2] != i_]
            if not ok: lose.append((i_, e_, None)); continue
            d2, k2 = ok[0]
            if d2 > 3.0: lose.append((i_, e_, (d2, pts[k2])))
    return lose
def _strahl(i_, e_):
    l_ = NET[i_][0]; p0 = l_[e_]; p1 = l_[-3 if e_ == -1 else 2] if len(l_) > 3 else l_[0 if e_ == -1 else -1]
    v = p0 - p1; n = np.hypot(*v)
    if n == 0: return None
    v = v / n; tree, ids, pts = _baum()
    for t in np.arange(2.0, 46.0, 2.0):
        q = p0 + v * t
        dd, kk = tree.query(q, k=20)
        for d2, k2 in zip(np.atleast_1d(dd), np.atleast_1d(kk)):
            if d2 < 3.0 and ids[k2] != i_: return pts[k2]
    return None
for _ in range(3):
    for i_, e_, info in _lose_enden():
        l_, b_, a_ = NET[i_]
        q = _strahl(i_, e_)
        if q is None and info is not None and info[0] <= 45: q = info[1]
        if q is not None:
            NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
    rest = _lose_enden()
    drop = {i_ for i_, e_, info in rest if length(NET[i_][0]) < 120}
    NET = [n_ for j_, n_ in enumerate(NET) if j_ not in drop]
for _ in range(2):
    lose_ids = {i_ for i_, e_, info in _lose_enden()}
    NET = [n_ for j_, n_ in enumerate(NET) if not (length(n_[0]) < 40 and (j_ in lose_ids or n_[2] != "Randstraße"))]
def _entdoppeln(_dist=10, _minrun=25):
    global NET
    neu = []
    order = sorted(range(len(NET)), key=lambda j: (NET[j][1], length(NET[j][0])))
    keep = {j: True for j in order}
    for i_ in order:
        l_, b_, a_ = NET[i_]
        if a_.startswith(("Uferweg", "Burgweg")): continue
        others = [_dicht(NET[j][0], 4.0) for j in order if j != i_ and keep[j]]
        if not others: continue
        t_ = cKDTree(np.concatenate(others)); d_ = _dicht(l_, 4.0); near = t_.query(d_)[0] < _dist
        runs, run = [], []
        for p_, f_ in zip(d_, near):
            if f_: run.append(p_)
            else:
                if run and len(run) * 4 > _minrun: runs.append(len(run))
                run = []
        if not any(runs) and not (run and len(run) * 4 > _minrun): continue
        keep[i_] = False
        piece = []
        streak = []
        for p_, f_ in zip(d_, near):
            if f_:
                streak.append(p_)
            else:
                if len(streak) * 4 <= _minrun: piece += streak
                else:
                    if len(piece) > 1: neu.append((np.array(piece + [streak[0]]), b_, a_))
                    piece = [streak[-1]]
                streak = []
                piece.append(p_)
        if len(streak) * 4 <= _minrun: piece += streak
        elif len(piece) > 1: piece.append(streak[0])
        if len(piece) > 1: neu.append((np.array(piece), b_, a_))
    NET = [NET[j] for j in range(len(NET)) if keep[j]] + [n for n in neu if length(n[0]) > 20]
_entdoppeln()
for _ in range(2):
    for i_, e_, info in _lose_enden():
        l_, b_, a_ = NET[i_]
        q = _strahl(i_, e_)
        if q is None and info is not None and info[0] <= 45: q = info[1]
        if q is not None:
            NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
    lose_ids = {i_ for i_, e_, info in _lose_enden()}
    NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
# Bahnhofsumfeld beruhigen: im Rechteck vor dem Bahnhof alles entfernen und geordnet neu anlegen
_RX0, _RX1, _RY0, _RY1 = 11392.0, 12040.0, 12600.0, 12872.0
def _im_r(p): return _RX0 < p[0] < _RX1 and _RY0 < p[1] < _RY1
_neu = []
for l_, b_, a_ in NET:
    d_ = _dicht(l_, 4.0); run = []
    for p_ in d_:
        if not _im_r(p_): run.append(p_)
        else:
            if len(run) > 1: _neu.append((np.array(run), b_, a_))
            run = []
    if len(run) > 1: _neu.append((np.array(run), b_, a_))
NET = [n for n in _neu if length(n[0]) > 15]
_YQ = 12620.0
_EXIST.append(np.array([(BAHNHOF[0] - 75, BAHNHOF[1] - 165), (BAHNHOF[0] + 75, BAHNHOF[1] - 165), (BAHNHOF[0] + 75, BAHNHOF[1] - 60), (BAHNHOF[0] - 75, BAHNHOF[1] - 60), (BAHNHOF[0] - 75, BAHNHOF[1] - 165)]))   # Rand des Bahnhofsplatzes
NET.append((_dicht(np.array([(11384.0, _YQ), (11845.0, _YQ)]), 8.0), 10, "Querstraße am Bahnhof"))
NET.append((_dicht(np.array([(BAHNHOF[0], BAHNHOF[1] - 165), (BAHNHOF[0], _YQ)]), 8.0), 12, "Bahnhofstraße"))
for _sg in _konturen(Z_GEWERBE): _aufnehmen(_sg, 8, "Erschließungsstraße im Bogen um das Gewerbe", 14, _YY < BAHNHOF[1] - 72)
for _xv in (11500.0,):
    _aufnehmen(np.array([(_xv, _YQ), (_xv, BAHNHOF[1] - 68)]), 8, "Straße am Bahnhof", 0.5, None, wasser=10.0)
_entdoppeln()
for _ in range(3):
    for i_, e_, info in _lose_enden():
        l_, b_, a_ = NET[i_]
        q = _strahl(i_, e_)
        if q is None and info is not None and info[0] <= 45: q = info[1]
        if q is not None:
            NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
    lose_ids = {i_ for i_, e_, info in _lose_enden()}
    NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
SUED_LOSE_ENDEN = len(_lose_enden())
print('LOSE', [(NET[i][2], NET[i][0][e].round().tolist(), None if inf is None else round(inf[0])) for i, e, inf in _lose_enden()])
# Doppelungen prüfen: Abschnitte verschiedener Straßen, die über 40 m näher als 10 m nebeneinander laufen
def _doppel():
    n_ = 0
    for i_, (l_, _, _) in enumerate(NET):
        d_ = _dicht(l_, 5.0)
        others = [_dicht(m_[0], 5.0) for j_, m_ in enumerate(NET) if j_ != i_]
        if not others: continue
        t_ = cKDTree(np.concatenate(others)); near = t_.query(d_)[0] < 10
        best = run = 0; bi = 0
        for ii, f_ in enumerate(near):
            run = run + 1 if f_ else 0
            if run > best: best, bi = run, ii
        if best * 5 > 40: n_ += 1; print('DOPPEL', NET[i_][2], d_[bi - best + 1].round().tolist(), d_[bi].round().tolist(), best * 5)
    return n_
SUED_DOPPEL = _doppel()
# 5 Grünplätze: freie Blöcke im Wohngebiet, gleichmäßig verteilt, ganze Blöcke als Platz
_rm = np.zeros((_nys, _nxs), bool)
for l_, b_, a_ in NET + [(e_, 10, "") for e_ in _EXIST]:
    for p_ in _dicht(l_, 4.0):
        i_, j_ = int((p_[1] - _y0s) / _rs), int((p_[0] - _x0s) / _rs)
        if 0 <= i_ < _nys and 0 <= j_ < _nxs: _rm[i_, j_] = True
_rm = ndimage.binary_dilation(_rm, iterations=1)
_lb, _nb = ndimage.label(Z_WOHN & ~_rm)
_d_rand = ndimage.distance_transform_edt(SUED_M) * _rs
_bl = []
for k_ in range(1, _nb + 1):
    mm = _lb == k_; a_ = mm.sum() * 100
    if not (6000 <= a_ <= 30000): continue
    ys_, xs_ = np.where(mm); bb = (np.ptp(ys_) + 1) * (np.ptp(xs_) + 1)
    rand = (_d_rand[mm] < 40).any()
    if mm.sum() / bb > 0.45 and min(np.ptp(ys_), np.ptp(xs_)) >= 5 and not rand:
        _bl.append((k_, a_, np.array([_XX[mm].mean(), _YY[mm].mean()])))
GRUEN = []
_zentren = [np.array(BAHNHOF, float), np.array(_c, float)]
for _gf in GRUEN_SUED_FEST:                                   # die bisherigen vier Grünplätze von Süd bleiben
    _gc_ = _gf.mean(0); _lab_ = _lb[int((_gc_[1] - _y0s) / _rs), int((_gc_[0] - _x0s) / _rs)]
    _m_ = [b for b in _bl if b[0] == _lab_]
    if _m_:
        best = _m_[0]; _zentren.append(best[2]); _bl.remove(best)
        GRUEN += [(sg, best[1]) for sg in _konturen(_lb == best[0])]
for _ in range(4 - len(GRUEN)):
    if not _bl: break
    best = max(_bl, key=lambda b: min(np.hypot(*(b[2] - z)) for z in _zentren))
    _zentren.append(best[2]); _bl.remove(best)
    mm = _lb == best[0]
    GRUEN += [(sg, best[1]) for sg in _konturen(mm)]
BHF_PLATZ = np.array([(BAHNHOF[0] - 75, BAHNHOF[1] - 60), (BAHNHOF[0] + 75, BAHNHOF[1] - 60), (BAHNHOF[0] + 75, BAHNHOF[1] - 165), (BAHNHOF[0] - 75, BAHNHOF[1] - 165)])
w('<!-- Stufe d (Entwurf): Stadtteil Süd — Bahnhofsviertel, Kanalviertel, Gewerbe an der Bahn, Wohngebiet nach Colmar -->')
for m_, col, nm in ((Z_BAHNHOF, P["ziegel_h"], "Bahnhofsviertel (Gründerzeit, neoflämische Renaissance)"), (Z_KANAL, P["wasser"], "Kanalviertel (Grachtenhäuser)"),
                    (Z_GEWERBE, P["bau"], "Gewerbe an der Bahn"), (Z_BAHNGELAENDE, P["kontur"], "Bahngelände"), (Z_WOHN, P["hgruen"], "Wohngebiet nach Colmar")):
    for sg in _umriss(m_):
        w(f'<path d="{poly_d(sg[::2])}" fill="{col}" fill-opacity="0.18" stroke="none"/><!-- Süd: {nm} -->')
for sg, a_ in GRUEN:
    w(f'<path d="{poly_d(sg)}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["gruen"]}" stroke-width="2"/><!-- Grünplatz im Wohngebiet, ca. {a_:.0f} m² (Block) -->')
for b_sort in (5, 6, 8, 10, 12):
    for l_, b_, a_ in NET:
        if b_ == b_sort: strasse(l_, b_, P["papier"], kommentar=f"{a_} {b_} m (Süd)")
w(f'<path d="{poly_d(BHF_PLATZ)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="2"/><!-- Bahnhofsplatz ca. 150 x 105 m (Entwurf) -->')
for p_ in STEGE_SUED:
    w(f'<circle cx="{p_[0]:.1f}" cy="{p_[1]:.1f}" r="5" fill="none" stroke="{P["kontur"]}" stroke-width="1.5"/><!-- Steg Kanalviertel -->')
SUED_STATS = dict(sued_km2=SUED_M.sum() * _rs * _rs / 1e6, bahnhofsviertel_km2=Z_BAHNHOF.sum() * 1e-4, kanalviertel_km2=Z_KANAL.sum() * 1e-4,
                  gewerbe_km2=Z_GEWERBE.sum() * 1e-4, wohngebiet_km2=Z_WOHN.sum() * 1e-4, strassen_km=sum(length(n[0]) for n in NET) / 1000, strassenstuecke=len(NET), lose_enden=SUED_LOSE_ENDEN, doppelungen=SUED_DOPPEL,
                  gruen_m2=[round(a) for _, a in GRUEN], stege=len(STEGE_SUED), erweiterung_km2=SUED_ADD.sum() * 1e-4)
# ---- Stufe d (Entwurf): Stadtteil West — Schulzentrum, Supermarkt, Wohnen nach Trelleborg ----
_EXIST += [n_[0] for n_ in NET]                 # Straßen von Süd gelten für West als vorhanden
NET_SUED = NET; NET = []
_bar_w = _ras(GRENZEN_ST["West | Süd"]) | _ras(GRENZEN_ST["Nordwest | West (Kanal, Westarm)"])
_labw0, _ = ndimage.label(_mcity & ~_bar_w)
WEST_M = _labw0 == _labw0[int((11300 - _y0s) / _rs), int((10300 - _x0s) / _rs)]
WEST_M = ndimage.binary_closing(WEST_M, iterations=2) & ~SUED_M
_WA = np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float)
_wa_d = _dicht(_WA, 5.0)
_wa_in = np.array([_inm(WEST_M, p) for p in _wa_d])
_wa_i = np.where(_wa_in)[0]
_wa_in_pts = _wa_d[_wa_i[0]:_wa_i[-1] + 1]                  # Westachse innerhalb von West, vom Tor nach außen
_wa_len = length(_wa_in_pts)
def _wa_frame(s_):                                          # Punkt und Richtung auf der Westachse nach Laufweg s_ (vom Tor)
    d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(_wa_in_pts, axis=0).T))]
    p_ = np.array([np.interp(s_, d_, _wa_in_pts[:, 0]), np.interp(s_, d_, _wa_in_pts[:, 1])])
    q_ = np.array([np.interp(s_ + 10, d_, _wa_in_pts[:, 0]), np.interp(s_ + 10, d_, _wa_in_pts[:, 1])])
    u_ = (q_ - p_) / np.hypot(*(q_ - p_)); v_ = np.array([-u_[1], u_[0]])
    if v_[1] < 0: v_ = -v_                                  # nach Süden (von der Achse weg, Seite zum Stadtteil Süd)
    return p_, u_, v_
def _rechteck(p_, u_, v_, u0, u1, v0, v1):
    return np.array([p_ + u_ * a + v_ * b for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
# Schulzentrum: 320 x 230 m an der Südseite der Westachse, 80 m hinter dem Westtor (zur Altstadt hin)
_sp, _su, _sv = _wa_frame(80.0)
SCHUL_FRAME = (_sp, _su, _sv)                                 # für die Grundrisse (ST-27)
_SV0 = 14.0                                                  # Abstand zur Achse (Straßenrand)
SCHULE = dict(
    gymnasium=_rechteck(_sp, _su, _sv, 0, 190, _SV0, _SV0 + 110),
    realschule=_rechteck(_sp, _su, _sv, 190, 320, _SV0, _SV0 + 110),
    sportplatz=_rechteck(_sp, _su, _sv, 0, 190, _SV0 + 110, _SV0 + 230),
    sporthalle=_rechteck(_sp, _su, _sv, 197, 233, _SV0 + 125, _SV0 + 175),          # Dreifeldhalle 36 x 50 m (Gebäudeführer ST-27)
    grundschule=_rechteck(_sp, _su, _sv, 240, 320, _SV0 + 110, _SV0 + 230),
)
SCHULZENTRUM = _rechteck(_sp, _su, _sv, 0, 320, _SV0, _SV0 + 230)
# 400-m-Bahn im Sportplatz: Geraden 84,39 m, Innenradius 36,5 m, 6 Bahnen à 1,22 m
_spc = _sp + _su * 95 + _sv * (_SV0 + 170)
_rr = 36.5 + 6 * 1.22
_tb = np.linspace(-np.pi / 2, np.pi / 2, 30)
_bahn = np.r_[[(_spc + _su * (42.2 + _rr * np.cos(t)) + _sv * (_rr * np.sin(t))) for t in _tb],
              [(_spc + _su * (-42.2 - _rr * np.cos(t)) + _sv * (-_rr * np.sin(t))) for t in _tb]]
# Supermarkt: 100 x 70 m an der Südseite der Westachse, 150 m vor der Stadtgrenze
_mp, _mu, _mv = _wa_frame(_wa_len - 250.0)
SUPERMARKT = _rechteck(_mp, _mu, _mv, 0, 100, _SV0, _SV0 + 70)
_poly_m = lambda poly: _GP(poly).contains_points(_PP).reshape(_nys, _nxs)
# ---- Stufe d (Entwurf): Einrichtungen in den Wohnblöcken — Grundschulen, Kitas, Kirchen, Pflegeheime, Versorgungszentrum, Jugendzentrum ----
EINRICHTUNGEN = []                                                # (Stadtteil, Art, Rechteck)
_EIGENER_GRUNDRISS = {" (Stil: Colmar)", " (Stil: Trelleborg)", " (Stil: Corfe Castle und Castleton)", " (Stil: Monreal)"}                          # Kirchen mit fertigem Grundriss nach dem Gebäudeführer
_KITA_HOF = [0]                                                   # Wechsel: grüner Hof an der Straße / als Hinterhof
GROESSE = dict(grundschule=(125, 80), grundschule_k=(105, 70), kita=(50, 50), kirche=(60, 40), kirche_hof=(100, 70), pflegeheim=(110, 70), mvz=(70, 50), jugendzentrum=(50, 40), feuerwache2=(42, 30))
def _bauplatz(lb, kand, L, T, ziel=None, zentren=None):
    """Rechteck L x T in einem Wohnblock, mit der Längsseite an der Straße. Wahl des Blocks: am nächsten am Ziel oder am weitesten von allem Bisherigen."""
    if ziel is not None: order = sorted(kand, key=lambda b: np.hypot(*(b[2] - ziel)))
    else: order = sorted(kand, key=lambda b: -min(np.hypot(*(b[2] - z)) for z in zentren))
    for b in order:
        k, a_, c_ = b
        mm = lb == k
        dt = ndimage.distance_transform_edt(mm) * _rs
        gy, gx = np.gradient(dt)
        cand = np.argwhere(mm & (dt >= T / 2) & (dt <= T / 2 + 12))
        if not len(cand): continue
        pts = np.c_[_XX[cand[:, 0], cand[:, 1]], _YY[cand[:, 0], cand[:, 1]]]
        _dd = dt[cand[:, 0], cand[:, 1]]
        for j in np.lexsort((np.hypot(*(pts - c_).T), np.round(_dd / 5)))[:300]:
            i0, j0 = cand[j]; g = np.array([gx[i0, j0], gy[i0, j0]]); n = np.hypot(*g)
            if n == 0: continue
            vin = g / n; u = np.array([-vin[1], vin[0]]); p = pts[j]
            ok = all(_inm(mm, p + u * a * (L / 2 - 3) + vin * bb * (T / 2 - 3)) for a in np.linspace(-1, 1, 7) for bb in np.linspace(-1, 1, 7))
            if ok:
                kand.remove(b)
                _st = cKDTree(np.concatenate([_dicht(n_[0], 3.0) for n_ in NET] + [_dicht(e_, 3.0) for e_ in _EXIST]))
                for _ in range(25):                                   # an die Straße heranrücken: Vorderkante ca. 8 m von der Straßenachse
                    front = [p + u * a * L / 2 - vin * T / 2 for a in np.linspace(-0.8, 0.8, 5)]
                    if _st.query(np.array(front))[0].min() <= 9.0: break
                    p = p - vin * 2.0
                return dict(p=p, u=u, v=vin, L=L, T=T, block=k)
    return None
def _lokal(b, a0, a1, s0, s1):
    """Teilfläche: a entlang der Straße (von -L/2 bis L/2), s Tiefe ab der Straßenseite (0 bis T)."""
    return np.array([b["p"] + b["u"] * a + b["v"] * (s - b["T"] / 2) for a, s in ((a0, s0), (a1, s0), (a1, s1), (a0, s1))])
def _zeichne_einr(b, art, stil=""):
    L, T = b["L"], b["T"]; R = _lokal(b, -L / 2, L / 2, 0, T)
    def teil(poly, fill, op, nm):
        w(f'<path d="{poly_d(poly)}" fill="{fill}" fill-opacity="{op}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- {nm}, ca. {area(poly):.0f} m² -->')
    w(f'<path d="{poly_d(R)}" fill="{P["papier"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="1.5" stroke-dasharray="6 4"/><!-- {art}{stil}, Grundstück ca. {area(R):.0f} m² (vorgehaltene Fläche, Entwurf) -->')
    if art == "Grundschule":
        teil(_lokal(b, -L / 2 + 4, 20, 4, 24), P["papier"], 0.95, "Grundschule: Schulgebäude")
        teil(_lokal(b, 26, L / 2 - 4, 4, 34), P["papier"], 0.95, "Grundschule: Sporthalle (Einfeldhalle)")
        teil(_lokal(b, -L / 2 + 4, 22, 28, T - 4), P["gruen"], 0.5, "Grundschule: Schulhof mit Grün")
    elif art == "Kita":
        _KITA_HOF[0] ^= 1
        if _KITA_HOF[0]:
            teil(_lokal(b, -L / 2 + 3, L / 2 - 3, 3, 20), P["gruen"], 0.5, "Kita: grüner Hof an der Straße"); teil(_lokal(b, -L / 2 + 6, L / 2 - 6, 22, T - 4), P["papier"], 0.95, "Kita: Gebäude")
        else:
            teil(_lokal(b, -L / 2 + 6, L / 2 - 6, 3, 24), P["papier"], 0.95, "Kita: Gebäude"); teil(_lokal(b, -L / 2 + 3, L / 2 - 3, 27, T - 3), P["gruen"], 0.5, "Kita: grüner Hinterhof")
    elif art in ("Kirche", "Kirche mit Kirchhof"):
        if art == "Kirche mit Kirchhof": teil(_lokal(b, -L / 2 + 2, L / 2 - 2, 2, T - 2), P["gruen"], 0.4, "Kirchhof")
        if stil not in _EIGENER_GRUNDRISS: teil(_lokal(b, -22, 22, 8, 26), P["weg"], 0.9, "Kirche")
    elif art == "Feuerwache Nordwest":                              # zweite Wache für den Erstangriff, 2 Stellplätze (Entwurf)
        teil(_lokal(b, -21, -9, 0, 12), P["weg"], 0.6, "Feuerwache Nordwest: Vorplatz und Ausfahrt (12 x 12 m)")          # nach Gebäudeführer ST-53
        teil(_lokal(b, -9, 0, 0, 11), P["gruen"], 0.5, "Feuerwache Nordwest: Vorgarten (9 x 11 m)")
        teil(_lokal(b, -21, -10, 12, 28), P["papier"], 0.95, "Feuerwache Nordwest: Fahrzeughalle (11 x 16 m)")
        teil(_lokal(b, -10, 0, 13, 27), P["papier"], 0.95, "Feuerwache Nordwest: Flügel mit Umkleiden und Aufenthalt (10 x 14 m)")
        teil(_lokal(b, 0, 3, 0, 30), P["gruen"], 0.4, "Feuerwache Nordwest: Grünstreifen mit Trockenmauer (3 m)")
        teil(_lokal(b, 3, 19, 2, 28), P["weg"], 0.5, "Feuerwache Nordwest: Parkplatz für die Einsatzkräfte (16 x 26 m)")
    elif art == "Pflegeheim":
        teil(_lokal(b, -L / 2 + 5, L / 2 - 5, 5, 35), P["papier"], 0.95, "Pflegeheim: Gebäude"); teil(_lokal(b, -L / 2 + 5, L / 2 - 5, 38, T - 4), P["gruen"], 0.5, "Pflegeheim: Garten")
    else:
        teil(_lokal(b, -L / 2 + 5, L / 2 - 5, 5, T * 0.6), P["papier"], 0.95, f"{art}: Gebäude")
    c_ = R.mean(0); txt(c_[0], c_[1] + 4, art, 11, P["schrift"])
def _einrichtungen(stadtteil, lb, kand, zentren, liste):
    """liste: (Art, Größenschlüssel, Ziel oder None, Stil)."""
    for art, gk, ziel, stil in liste:
        L, T = GROESSE[gk]
        b = _bauplatz(lb, kand, L, T, ziel=ziel, zentren=zentren)
        if b is None: print("KEIN BAUPLATZ", stadtteil, art); continue
        zentren.append(b["p"]); _zeichne_einr(b, art, stil)
        EINRICHTUNGEN.append((stadtteil, art, _lokal(b, -L / 2, L / 2, 0, T)))
w('<!-- Stufe d (Entwurf): Einrichtungen in Süd -->')
_einrichtungen("Süd", _lb, _bl, _zentren, [("Grundschule", "grundschule", None, ""), ("Kirche", "kirche", None, " (Stil: Colmar)"), ("Kita", "kita", None, ""), ("Kita", "kita", None, ""),
    ("Grundschule", "grundschule_k", np.array([11150.0, 12000.0]), ""), ("Kita", "kita", np.array([10900.0, 12100.0]), ""), ("Kita", "kita", np.array([11350.0, 12300.0]), ""),
    ("Kita", "kita", np.array([12300.0, 12300.0]), ""), ("Kita", "kita", np.array([12650.0, 12550.0]), ""), ("Kita", "kita", np.array([10750.0, 11750.0]), "")])
# dritte Grundschule Gartenfeld (Entwurf): der ganze Block zwischen FitzHamonstraße und Rote-Bete-Weg, vierzügig
from scipy.spatial import ConvexHull as _CH3
_gs3_b = min(_bl, key=lambda b_: np.hypot(*(b_[2] - np.array([11539.0, 11839.0]))))
_m3 = _lb == _gs3_b[0]; _P3 = np.c_[_XX[_m3], _YY[_m3]]
GRUNDSCHULE_GF3 = _P3[_CH3(_P3).vertices]
_bl.remove(_gs3_b)
_u3 = np.array([-0.721, 0.693]); _u3 = _u3 / np.hypot(*_u3); _v3 = np.array([-_u3[1], _u3[0]])
_b3 = dict(p=np.array([11535.0, 11835.0]), u=_u3, v=_v3, L=100, T=76)
w(f'<path d="{poly_d(GRUNDSCHULE_GF3)}" fill="{P["papier"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="1.5" stroke-dasharray="6 4"/><!-- Grundschule Gartenfeld Nord, ganzer Block, Grundstück ca. {area(GRUNDSCHULE_GF3):.0f} m² (Entwurf) -->')
for _nm3, _r3, _f3, _o3 in (("Grundschule Gartenfeld Nord: Schulgebäude, Fachwerk auf farbigem Erdgeschoss", _lokal(_b3, -46, 18, 4, 26), P["papier"], 0.95),
                            ("Grundschule Gartenfeld Nord: Sporthalle (Einfeldhalle)", _lokal(_b3, 22, 46, 4, 36), P["papier"], 0.95),
                            ("Grundschule Gartenfeld Nord: Schulhof mit Grün", _lokal(_b3, -46, 18, 30, 72), P["gruen"], 0.5)):
    w(f'<path d="{poly_d(_r3)}" fill="{_f3}" fill-opacity="{_o3}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- {_nm3}, ca. {area(_r3):.0f} m² (Entwurf) -->')
_c3 = GRUNDSCHULE_GF3.mean(0); txt(_c3[0], _c3[1] + 4, "Grundschule", 11, P["schrift"])
EINRICHTUNGEN.append(("Süd", "Grundschule", GRUNDSCHULE_GF3))
Z_SCHULE = _poly_m(SCHULZENTRUM) & WEST_M
Z_MARKT = _poly_m(SUPERMARKT) & WEST_M
_d_wa = _dist_m(_wa_in_pts)
Z_W_HAUPT = WEST_M & (_d_wa < 70) & ~Z_SCHULE & ~Z_MARKT          # Zwei- und Dreifamilienhäuser an der Westachse
Z_W_WOHN = WEST_M & ~Z_W_HAUPT & ~Z_SCHULE & ~Z_MARKT                # Einfamilienhäuser nach Trelleborg
# Wohnstraßen: leicht geschwungen, Blöcke ca. 110 x 200 m, 6 m
W_WOHN = []
_lw, _nlw = ndimage.label(Z_W_WOHN | Z_W_HAUPT)
for _iw in range(1, _nlw + 1):
    _mw = (_lw == _iw) & ~Z_W_HAUPT
    if _mw.sum() < 400: continue
    _ptsw = np.c_[_XX[_mw], _YY[_mw]]; _cen = _ptsw.mean(0)
    _ev = _su.copy(); _ev2 = _sv.copy()                     # Raster an der Westachse ausgerichtet
    _ext = np.abs((_ptsw - _cen) @ np.c_[_ev, _ev2]).max(0) + 50
    _inw = lambda p, m=_mw: _inm(m, p)
    _tt = np.linspace(-_ext[0], _ext[0], 160)
    for k in np.arange(-_ext[1], _ext[1], 110):
        line = _cen[None] + _tt[:, None] * _ev + (k + 16 * np.sin(_tt / 420 * 2 * np.pi + k))[:, None] * _ev2
        W_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 80]
    _tt2 = np.linspace(-_ext[1] - 150, _ext[1] + 150, 120)
    _inq = lambda p, m=_mw: _inm(m | (Z_W_HAUPT & (_lw == _iw)), p)      # Querstraßen laufen bis an die Westachse
    for k in np.arange(-_ext[0], _ext[0], 200):
        line = _cen[None] + (k + 14 * np.sin(_tt2 / 320 * 2 * np.pi))[:, None] * _ev + _tt2[:, None] * _ev2
        W_WOHN += [sg for sg in _abschnitte(line, _inq) if length(sg) > 60]
# Netz: Rand, Erschließung um Schulzentrum und Supermarkt, Querstraßen von der Westachse, Wohnstraßen
_WEST_W = ndimage.binary_dilation(WEST_M, iterations=2)
_tor_w = _wa_in_pts[0]
for sg in _konturen(WEST_M): _aufnehmen(sg, 8, "Randstraße", 16, ~ndimage.binary_dilation(Z_SCHULE, iterations=4) & (np.hypot(_XX - _tor_w[0], _YY - _tor_w[1]) > 160))
_SR = lambda a_, b_: _dicht(np.array([_sp + _su * a_[0] + _sv * a_[1], _sp + _su * b_[0] + _sv * b_[1]]), 8.0)
for _l in (_SR((-12, 0), (-12, _SV0 + 242)), _SR((-12, _SV0 + 242), (332, _SV0 + 242)), _SR((332, _SV0 + 242), (332, 0))):
    NET.append((_l, 8, "Straße um das Schulzentrum"))       # Schulzentrum: von der Westachse und drei Seitenstraßen erschlossen; Supermarkt: Zufahrt direkt von der Westachse
for sg in W_WOHN: _aufnehmen(sg, 6, "Wohnstraße", 22, (Z_W_WOHN | Z_W_HAUPT) & ~ndimage.binary_dilation(Z_MARKT, iterations=2))
for _ in range(3):
    for i_, e_, info in _lose_enden():
        l_, b_, a_ = NET[i_]
        q = _strahl(i_, e_)
        if q is None and info is not None and info[0] <= 70: q = info[1]
        if q is not None:
            NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
    lose_ids = {i_ for i_, e_, info in _lose_enden()}
    NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
_entdoppeln()
for _ in range(3):
    for i_, e_, info in _lose_enden():
        l_, b_, a_ = NET[i_]
        q = _strahl(i_, e_)
        if q is None and info is not None and info[0] <= 70: q = info[1]
        if q is not None:
            NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
    lose_ids = {i_ for i_, e_, info in _lose_enden()}
    NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
NET = [n_ for n_ in NET if not (length(n_[0]) < 200 and np.hypot(*(n_[0].mean(0) - _tor_w)) < 110)]   # kein Haken am Westtor
WEST_LOSE = len(_lose_enden()); WEST_DOPPEL = _doppel()
print('WLOSE', [(NET[i][2], NET[i][0][e].round().tolist(), None if inf is None else round(inf[0])) for i, e, inf in _lose_enden()])
# Grünplätze: ganze Blöcke im Wohngebiet, gleichmäßig verteilt
_rmw = np.zeros((_nys, _nxs), bool)
for l_ in [n_[0] for n_ in NET] + _EXIST:
    for p_ in _dicht(l_, 4.0):
        i_, j_ = int((p_[1] - _y0s) / _rs), int((p_[0] - _x0s) / _rs)
        if 0 <= i_ < _nys and 0 <= j_ < _nxs: _rmw[i_, j_] = True
_rmw = ndimage.binary_dilation(_rmw, iterations=1)
_lbw, _nbw = ndimage.label(Z_W_WOHN & ~_rmw)
_d_randw = ndimage.distance_transform_edt(WEST_M) * _rs
_blw = []
for k_ in range(1, _nbw + 1):
    mm = _lbw == k_; a_ = mm.sum() * 100
    if not (6000 <= a_ <= 30000): continue
    ys_, xs_ = np.where(mm); bb = (np.ptp(ys_) + 1) * (np.ptp(xs_) + 1)
    if mm.sum() / bb > 0.45 and min(np.ptp(ys_), np.ptp(xs_)) >= 5 and not (_d_randw[mm] < 40).any():
        _blw.append((k_, a_, np.array([_XX[mm].mean(), _YY[mm].mean()])))
GRUEN_W = []
_zw = [SCHULZENTRUM.mean(0), SUPERMARKT.mean(0)]
for _ in range(3):
    if not _blw: break
    best = max(_blw, key=lambda b: min(np.hypot(*(b[2] - z)) for z in _zw))
    _zw.append(best[2]); _blw.remove(best)
    GRUEN_W += [(sg, best[1]) for sg in _konturen(_lbw == best[0])]
w('<!-- Stufe d (Entwurf): Stadtteil West — Schulzentrum, Supermarkt, Zwei- und Dreifamilienhäuser an der Westachse, Einfamilienhäuser nach Trelleborg -->')
for m_, col, nm in ((Z_W_HAUPT, P["ziegel_h"], "Zwei- und Dreifamilienhäuser an der Westachse (Trelleborg)"), (Z_W_WOHN, P["hgruen"], "Einfamilienhäuser nach Trelleborg"),
                    (Z_SCHULE, P["weg"], "Schulzentrum"), (Z_MARKT, P["bau"], "Supermarkt")):
    for sg in _umriss(m_):
        w(f'<path d="{poly_d(sg[::2])}" fill="{col}" fill-opacity="0.18" stroke="none"/><!-- West: {nm} -->')
for sg, a_ in GRUEN_W:
    w(f'<path d="{poly_d(sg)}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["gruen"]}" stroke-width="2"/><!-- Grünplatz in West, ca. {a_:.0f} m² (Block) -->')
for b_sort in (5, 6, 8, 10, 12):
    for l_, b_, a_ in NET:
        if b_ == b_sort: strasse(l_, b_, P["papier"], kommentar=f"{a_} {b_} m (West)")
w('<!-- Stufe d (Entwurf): Einrichtungen in West -->')
_einrichtungen("West", _lbw, _blw, _zw, [("Jugendzentrum", "jugendzentrum", SCHULZENTRUM.mean(0), ""), ("Kirche", "kirche", None, " (Stil: Trelleborg)"), ("Kita", "kita", None, ""), ("Kita", "kita", None, "")])
for nm, poly in SCHULE.items():
    fill = P["gruen"] if nm == "sportplatz" else P["papier"]
    w(f'<path d="{poly_d(poly)}" fill="{fill}" fill-opacity="{0.45 if nm == "sportplatz" else 0.9}" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Schulzentrum: {nm}, ca. {area(poly):.0f} m² (vorgehaltene Fläche) -->')
w(f'<path d="{poly_d(SUPERMARKT)}" fill="{P["papier"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Supermarkt mit Parkplatz, ca. {area(SUPERMARKT):.0f} m² -->')
for nm, poly, sz in (("Schulzentrum", SCHULZENTRUM, 34), ("Supermarkt", SUPERMARKT, 22)):
    c_ = poly.mean(0); txt(c_[0], c_[1] + 8, nm, sz, P["schrift"])
WEST_STATS = dict(west_km2=WEST_M.sum() * 1e-4, schulzentrum_ha=area(SCHULZENTRUM) / 1e4,
                  schulen_ha={k: round(area(v) / 1e4, 2) for k, v in SCHULE.items()}, supermarkt_ha=area(SUPERMARKT) / 1e4,
                  hauptstrasse_km2=Z_W_HAUPT.sum() * 1e-4, efh_km2=Z_W_WOHN.sum() * 1e-4, strassen_km=sum(length(n[0]) for n in NET) / 1000,
                  strassenstuecke=len(NET), lose_enden=WEST_LOSE, doppelungen=WEST_DOPPEL, gruen_m2=[round(a) for _, a in GRUEN_W],
                  westachse_in_west_m=_wa_len, schule_ab_tor_m=80.0)
_EXIST += [n_[0] for n_ in NET]
NET_WEST = NET
def _entspitzen(_streng=True):
    """Spitzen entfernen (Ende knickt um mehr als 90° zurück) und lose Enden bis zur letzten Einmündung kürzen."""
    global NET
    neu = []
    for l_, b_, a_ in NET:
        l_ = np.asarray(l_, float)
        keep = np.r_[True, np.hypot(*np.diff(l_, axis=0).T) > 0.5]
        l_ = l_[keep]
        teile, start = [], 0
        for k in range(1, len(l_) - 1):
            v1 = l_[k] - l_[k - 1]; v2 = l_[k + 1] - l_[k]
            n1, n2 = np.hypot(*v1), np.hypot(*v2)
            if n1 > 0 and n2 > 0 and np.dot(v1, v2) / (n1 * n2) < -0.2:      # Knick über ca. 100°: hier trennen
                teile.append(l_[start:k + 1]); start = k
        teile.append(l_[start:])
        for t_ in teile:
            if len(t_) > 1 and length(t_) >= 40: neu.append((t_, b_, a_))
    NET = neu
    _entdoppeln(12, 25) if _streng else _entdoppeln()
    NET = [n_ for n_ in NET if len(n_[0]) > 1 and length(n_[0]) > 5]
    for _ in range(4):
        lose = _lose_enden()
        if not lose: break
        tree, ids, pts = _baum()
        for i_, e_, info in lose:
            l_, b_, a_ = NET[i_]
            if len(l_) < 2 or length(l_) < 5: NET[i_] = (l_[:1], b_, a_); continue
            if info is not None and info[0] <= 15:                     # kleine Lücke: anschließen
                NET[i_] = (np.r_[l_, info[1][None]] if e_ == -1 else np.r_[info[1][None], l_], b_, a_); continue
            d_ = _dicht(l_, 4.0)
            if e_ == 0: d_ = d_[::-1]
            dd, kk = tree.query(d_, k=8)
            ok = np.array([any(d2 <= 3.0 and ids[k2] != i_ for d2, k2 in zip(r1, r2)) for r1, r2 in zip(dd, kk)])
            idx = np.where(ok)[0]
            keep = d_[:idx[-1] + 1] if len(idx) else d_[:0]
            if e_ == 0: keep = keep[::-1]
            NET[i_] = (keep, b_, a_)
        NET = [n_ for n_ in NET if len(n_[0]) > 1 and length(n_[0]) > 20]
def _abschluss(_streng=True):
    """Schlussbereinigung: Stücke, die über 30 m dicht neben einer vorhandenen Straße laufen, schneiden; Doppelungen schneiden; Enden anschließen."""
    global NET
    _te = cKDTree(np.concatenate([_dicht(e_, 4.0) for e_ in _EXIST]))
    neu = []
    for l_, b_, a_ in NET:
        d_ = _dicht(l_, 4.0); near = _te.query(d_)[0] < 30
        if a_.startswith(("Uferweg", "Burgweg")): near[:] = False           # Uferwege bleiben am Wasser, der Burgweg bleibt am Hang
        piece, streak = [], []
        for p_, f_ in zip(d_, near):
            if f_: streak.append(p_)
            else:
                if len(streak) * 4 <= 30: piece += streak
                else:
                    if len(piece) > 1: neu.append((np.array(piece), b_, a_))
                    piece = []
                streak = []
                piece.append(p_)
        if len(streak) * 4 <= 30: piece += streak
        if len(piece) > 1: neu.append((np.array(piece), b_, a_))
    NET = [n for n in neu if length(n[0]) > 20]
    for _r in range(2):
        _entdoppeln()
        for _ in range(3):
            for i_, e_, info in _lose_enden():
                l_, b_, a_ = NET[i_]
                q = _strahl(i_, e_)
                if q is None and info is not None and info[0] <= 45: q = info[1]
                if q is not None:
                    NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
            lose_ids = {i_ for i_, e_, info in _lose_enden()}
            NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 120)]
    _entspitzen(_streng)
    _entspitzen(_streng)
# ---- Stufe d (Entwurf): Stadtteil Nordwest — Krankenhaus im Park am Kanal, Wohnen nach Bibury ----
NET = []
_bar_nw = _ras(GRENZEN_ST["Nord | Nordwest (Nordachse, westlich der Arena)"]) | _ras(GRENZEN_ST["Nordwest | West (Kanal, Westarm)"])
_labn, _ = ndimage.label(_mcity & ~_bar_nw)
NW_M = _labn == _labn[int((10000 - _y0s) / _rs), int((11000 - _x0s) / _rs)]
NW_M = ndimage.binary_closing(NW_M, iterations=2) & ~WEST_M & ~SUED_M
# Kanal am Südrand von Nordwest, von der Altstadt nach Westen
_knw = _dicht(np.array([p for p in KANAL if p[1] < 10950 and p[0] < 12100], float), 5.0)
if _knw[0][0] < _knw[-1][0]: _knw = _knw[::-1]                 # Reihenfolge: von Osten (Altstadt) nach Westen
_knw = np.array([p for p in _knw if (_dist_m(np.array([p, p + 1]))[0, 0] >= 0)])
_kt3 = np.gradient(_knw, axis=0); _kt3 /= np.hypot(*_kt3.T)[:, None]
_kn3 = np.c_[_kt3[:, 1], -_kt3[:, 0]]
_kn3 = np.where((_kn3[:, 1] < 0)[:, None], _kn3, -_kn3)        # Normale nach Norden (in den Stadtteil)
_UFER_NW = _knw + _kn3 * 14
_un_in = np.array([_inm(NW_M, p) for p in _UFER_NW])
_ui = np.where(_un_in)[0]
# Krankenhaus: Grundstück ca. 250 x 200 m (5 ha) am Kanal, 250 m westlich des Rhiannonrings
_kd_nw = np.r_[0, np.cumsum(np.hypot(*np.diff(_knw, axis=0).T))]
_k0 = _kd_nw[_ui[0]] + 250.0
_kp = np.array([np.interp(_k0, _kd_nw, _knw[:, 0]), np.interp(_k0, _kd_nw, _knw[:, 1])])
_kq = np.array([np.interp(_k0 + 20, _kd_nw, _knw[:, 0]), np.interp(_k0 + 20, _kd_nw, _knw[:, 1])])
_ku = (_kq - _kp) / np.hypot(*(_kq - _kp)); _kv = np.array([_ku[1], -_ku[0]])
if _kv[1] > 0: _kv = -_kv                                     # nach Norden
KRANKENHAUS = _rechteck(_kp, _ku, _kv, 0, 250, 30, 230)
KH_FRAME = (_kp, _ku, _kv)                                     # für die Grundrisse (ST-31)
RETTUNGSWACHE = _rechteck(_kp, _ku, _kv, -60, -12, 30, 80)
Z_KH = (_poly_m(KRANKENHAUS) | _poly_m(RETTUNGSWACHE)) & NW_M
# Pflegeheim zwischen Rettungswache und Straße am Krankenhaus, nördlich der Zufahrt zur Rettungswache
PFLEGEHEIM_NW = _rechteck(_kp, _ku, _kv, -62, -12, 100, 228)
def _am_ring(M, L, T, meide, ziel):
    """Rechteck L x T an der Innenseite des Aubry-Rings (zur Altstadt hin), ganz in M, nicht in meide; am nächsten am Ziel."""
    best = None
    rp = _dicht(MRING, 10.0); _rt_ = cKDTree(_dicht(MRING, 3.0))
    for i in range(len(rp) - 2):
        p, q = rp[i], rp[i + 1]; u = (q - p) / np.hypot(*(q - p)); v = np.array([-u[1], u[0]])
        if np.dot(np.array(_c) - p, v) < 0: v = -v
        R = _rechteck(p, u, v, 0, L, 14, 14 + T)
        sm = [R[0] + (R[1] - R[0]) * a + (R[3] - R[0]) * bb for a in np.linspace(0, 1, 9) for bb in np.linspace(0, 1, 9)]
        if all(_inm(M, s) and not _inm(meide, s) for s in sm) and _rt_.query(np.array(sm))[0].min() >= 12.0:
            d = np.hypot(*(R.mean(0) - ziel))
            if best is None or d < best[0]: best = (d, R, p, u, v)
    return best
_fh = _am_ring(NW_M, 260.0, 210.0, ndimage.binary_dilation(Z_KH | _poly_m(PFLEGEHEIM_NW), iterations=8), np.array([_XX[NW_M].mean(), _YY[NW_M].mean()]))
HAUPTFRIEDHOF = _fh[1]; _fhp, _fhu, _fhv = _fh[2:]
FRIEDHOFSKAPELLE = _rechteck(_fhp, _fhu, _fhv, 115, 145, 30, 48)
Z_FH = _poly_m(HAUPTFRIEDHOF) & NW_M
Z_KH = Z_KH | (_poly_m(PFLEGEHEIM_NW) & NW_M)
# Leichtathletik- und Breitensportstadion im äußeren Teil an der Nordachse, Kloster am Kanal westlich des Krankenhauses (Entwurf)
_MRP = _MP(MRING)
_na_nw = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 10.0)
_meide = ndimage.binary_dilation(Z_KH | Z_FH, iterations=6)
def _passt(R, M):
    sm = [R[0] + (R[1] - R[0]) * a + (R[3] - R[0]) * bb for a in np.linspace(0, 1, 11) for bb in np.linspace(0, 1, 11)]
    return all(_inm(M, q) and not _inm(_meide, q) and not _MRP.contains_point(q) for q in sm) if M is NW_M else all(_inm(M, q) and not _inm(_meide, q) for q in sm)
LA_STADION = None; _la = []
for i in range(len(_na_nw) - 2):
    p, q = _na_nw[i], _na_nw[i + 1]; u = (q - p) / np.hypot(*(q - p))
    for v in (np.array([-u[1], u[0]]), np.array([u[1], -u[0]])):
        R = _rechteck(p, u, v, 0, 250, 14, 194)
        if _passt(R, NW_M): _la.append((i, p, u, v, R))
if _la:
    _i, _lap, _lau, _lav, LA_STADION = _la[len(_la) // 2]           # Mitte der passenden Lagen im äußeren Teil
    _LR = lambda u0, u1, v0, v1: _rechteck(_lap, _lau, _lav, u0, u1, 14 + v0, 14 + v1)
    _occ = _lap + _lau * 100 + _lav * (14 + 94)                  # Mitte des Ovals
    _ri, _ra = 36.5, 36.5 + 6 * 1.22
    def _oval(r):
        tb = np.linspace(-np.pi / 2, np.pi / 2, 30)
        return np.r_[[(_occ + _lau * (42.195 + r * np.cos(t)) + _lav * (r * np.sin(t))) for t in tb], [(_occ + _lau * (-42.195 - r * np.cos(t)) + _lav * (-r * np.sin(t))) for t in tb]]
    LA_TEILE = dict(bahn_aussen=_oval(_ra), bahn_innen=_oval(_ri), rasenfeld=_LR(50, 150, 62, 126), tribuene=_LR(55, 145, 6, 30),
                    funktionsgebaeude=_LR(195, 240, 6, 36), nebenplatz=_LR(195, 240, 46, 126), parkplatz=_LR(192, 246, 134, 176), wurfwiese=_LR(14, 186, 140, 176))
else: print("KEIN PLATZ Leichtathletikstadion")
KLOSTER = None
_mr_tree = cKDTree(_dicht(MRING, 3.0))
_kd_k = np.r_[0, np.cumsum(np.hypot(*np.diff(_knw, axis=0).T))]
for _s in np.arange(_k0 + 280.0, _kd_k[-1] - 180, 10.0):
    _p = np.array([np.interp(_s, _kd_k, _knw[:, 0]), np.interp(_s, _kd_k, _knw[:, 1])]); _q = np.array([np.interp(_s + 20, _kd_k, _knw[:, 0]), np.interp(_s + 20, _kd_k, _knw[:, 1])])
    _u = (_q - _p) / np.hypot(*(_q - _p)); _v = np.array([_u[1], -_u[0]])
    if _v[1] > 0: _v = -_v
    _R = _rechteck(_p, _u, _v, 0, 180, 24, 164)
    _smk = np.array([_R[0] + (_R[1] - _R[0]) * x_ + (_R[3] - _R[0]) * y_ for x_ in np.linspace(0, 1, 11) for y_ in np.linspace(0, 1, 11)])
    if _passt(_R, NW_M | ~_mcity) and all(_inm(NW_M, c) for c in _R) and _mr_tree.query(_smk)[0].min() >= 20.0:
        KLOSTER = _R
        _RX = _rechteck(_p, _u, _v, 0, 180, 24, 280)                 # einen Block nach Norden verlängert (Entwurf)
        _smx = np.array([_RX[0] + (_RX[1] - _RX[0]) * x_ + (_RX[3] - _RX[0]) * y_ for x_ in np.linspace(0, 1, 11) for y_ in np.linspace(0, 1, 15)])
        if _passt(_RX, NW_M | ~_mcity) and all(_inm(NW_M, c) for c in _RX) and _mr_tree.query(_smx)[0].min() >= 20.0: KLOSTER = _RX
        else: print("KLOSTER nicht verlängert")
        break
if KLOSTER is None: print("KEIN PLATZ Kloster")
Z_SONDER_NW = np.zeros_like(NW_M)
for _R in (LA_STADION, KLOSTER):
    if _R is not None: Z_SONDER_NW |= _poly_m(_R) & NW_M
Z_NW_WOHN = NW_M & ~ndimage.binary_dilation(Z_KH | Z_FH | Z_SONDER_NW, iterations=1)
# Wohnstraßen: leicht geschwungen, je Teilfläche nach der Hauptrichtung, Blöcke ca. 110 x 200 m
NW_WOHN = []
_lnw, _nlnw = ndimage.label(Z_NW_WOHN)
for _iw in range(1, _nlnw + 1):
    _mw = _lnw == _iw
    if _mw.sum() < 400: continue
    _ptsw = np.c_[_XX[_mw], _YY[_mw]]; _cen = _ptsw.mean(0)
    _ev = _ku.copy(); _ev2 = _kv.copy()                       # Raster parallel zum Kanal
    _ext = np.abs((_ptsw - _cen) @ np.c_[_ev, _ev2]).max(0) + 50
    _inw = lambda p, m=_mw: _inm(m, p)
    _tt = np.linspace(-_ext[0], _ext[0], 160)
    for k in np.arange(-_ext[1], _ext[1], 110):
        line = _cen[None] + _tt[:, None] * _ev + (k + 16 * np.sin(_tt / 420 * 2 * np.pi + k))[:, None] * _ev2
        NW_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 80]
    _tt2 = np.linspace(-_ext[1], _ext[1], 120)
    for k in np.arange(-_ext[0], _ext[0], 200):
        line = _cen[None] + (k + 14 * np.sin(_tt2 / 320 * 2 * np.pi))[:, None] * _ev + _tt2[:, None] * _ev2
        NW_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 60]
# Netz: Uferweg am Kanal, Straßen um Krankenhaus und Rettungswache, Rand, Wohnstraßen
if len(_ui) > 1:
    NET.append((_UFER_NW[_ui[0]:_ui[-1] + 1], 5, "Uferweg am Kanal"))
_KR = lambda a_, b_: _dicht(np.array([_kp + _ku * a_[0] + _kv * a_[1], _kp + _ku * b_[0] + _kv * b_[1]]), 8.0)
for _l in (_KR((-72, 14), (-72, 242)), _KR((-72, 242), (262, 242)), _KR((262, 242), (262, 14)), _KR((-72, 92), (-2, 92))):
    NET.append((_l, 8, "Straße am Krankenhaus"))
for sg in _konturen(ndimage.binary_dilation(Z_FH, iterations=2)): _aufnehmen(sg, 8, "Straße am Friedhof", 14, NW_M)
for sg in _konturen(ndimage.binary_dilation(Z_SONDER_NW, iterations=2)): _aufnehmen(sg, 8, "Straße an Stadion und Kloster", 14, NW_M, wasser=8.0)
for sg in _konturen(NW_M): _aufnehmen(sg, 8, "Randstraße", 16, ~ndimage.binary_dilation(Z_KH | Z_FH | Z_SONDER_NW, iterations=4), wasser=10.0)
for sg in NW_WOHN: _aufnehmen(sg, 6, "Wohnstraße", 22, Z_NW_WOHN)
for _rnd in range(3):
    for _ in range(3):
        for i_, e_, info in _lose_enden():
            l_, b_, a_ = NET[i_]
            q = _strahl(i_, e_)
            if q is None and info is not None and info[0] <= 70: q = info[1]
            if q is not None:
                NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
        lose_ids = {i_ for i_, e_, info in _lose_enden()}
        NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
    if _rnd < 2: _entdoppeln()
NET = [n_ for n_ in NET if not (length(n_[0]) < 60 and n_[2] == "Randstraße")]   # keine Randstücke als Haken
_abschluss(False)
# Nordrand Nordwest: eine Wohnstraße lief im spitzen Winkel neben der Randstraße aus; sie wird vorher gekürzt und mündet quer ein
_rnw = [n_ for n_ in NET if n_[2] == "Randstraße" and np.hypot(*(np.asarray(n_[0]) - np.array([11720.0, 9000.0])).T).min() < 10]
if _rnw:
    _rt = cKDTree(_dicht(_rnw[0][0], 2.0)); _rp = _dicht(_rnw[0][0], 2.0)
    for _i, (_l, _b, _a) in enumerate(NET):
        _l = np.asarray(_l, float)
        for _e in (0, -1):
            if _a == "Wohnstraße" and np.hypot(*(_l[_e] - np.array([11735.0, 8996.0]))) < 4.0:
                _d = _dicht(_l if _e == -1 else _l[::-1], 2.0)
                _k = np.where(_rt.query(_d)[0] >= 25.0)[0][-1]
                _n = np.r_[_d[:_k + 1], _rp[_rt.query(_d[_k])[1]][None]]
                NET[_i] = (_n if _e == -1 else _n[::-1], _b, _a)
NW_LOSE = len(_lose_enden()); NW_DOPPEL = _doppel()
print('NWLOSE', [(NET[i][2], NET[i][0][e].round().tolist(), None if inf is None else round(inf[0])) for i, e, inf in _lose_enden()])
# Stege über den Kanal, etwa alle 250 m
STEGE_NW = [_knw[i] for i in range(_ui[0] + 30, _ui[-1] - 10, 50)] if len(_ui) > 1 else []
# Grünplätze
_rmn = np.zeros((_nys, _nxs), bool)
for l_ in [n_[0] for n_ in NET] + _EXIST:
    for p_ in _dicht(l_, 4.0):
        i_, j_ = int((p_[1] - _y0s) / _rs), int((p_[0] - _x0s) / _rs)
        if 0 <= i_ < _nys and 0 <= j_ < _nxs: _rmn[i_, j_] = True
_rmn = ndimage.binary_dilation(_rmn, iterations=1)
_lbn, _nbn = ndimage.label(Z_NW_WOHN & ~_rmn)
_d_randn = ndimage.distance_transform_edt(NW_M) * _rs
_bln = []
for k_ in range(1, _nbn + 1):
    mm = _lbn == k_; a_ = mm.sum() * 100
    if not (6000 <= a_ <= 30000): continue
    ys_, xs_ = np.where(mm); bb = (np.ptp(ys_) + 1) * (np.ptp(xs_) + 1)
    if mm.sum() / bb > 0.45 and min(np.ptp(ys_), np.ptp(xs_)) >= 5 and not (_d_randn[mm] < 40).any():
        _bln.append((k_, a_, np.array([_XX[mm].mean(), _YY[mm].mean()])))
GRUEN_NW = []
_zn = [KRANKENHAUS.mean(0)]
for _ in range(3):
    if not _bln: break
    best = max(_bln, key=lambda b: min(np.hypot(*(b[2] - z)) for z in _zn))
    _zn.append(best[2]); _bln.remove(best)
    GRUEN_NW += [(sg, best[1]) for sg in _konturen(_lbn == best[0])]
w('<!-- Stufe d (Entwurf): Stadtteil Nordwest — Krankenhaus mit Pavillons im Park am Kanal, Rettungswache, Einfamilienhäuser nach Bibury -->')
for sg in _umriss(Z_NW_WOHN):
    w(f'<path d="{poly_d(sg[::2])}" fill="{P["hgruen"]}" fill-opacity="0.18" stroke="none"/><!-- Nordwest: Einfamilienhäuser nach Bibury -->')
for sg, a_ in GRUEN_NW:
    w(f'<path d="{poly_d(sg)}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["gruen"]}" stroke-width="2"/><!-- Grünplatz in Nordwest, ca. {a_:.0f} m² (Block) -->')
w(f'<path d="{poly_d(KRANKENHAUS)}" fill="{P["gruen"]}" fill-opacity="0.45" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Krankenhaus: Pavillons im Park, Grundstück ca. {area(KRANKENHAUS):.0f} m² (vorgehaltene Fläche) -->')
w(f'<path d="{poly_d(RETTUNGSWACHE)}" fill="{P["papier"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Rettungswache (ST-55), ca. {area(RETTUNGSWACHE):.0f} m² -->')
for b_sort in (5, 6, 8, 10, 12):
    for l_, b_, a_ in NET:
        if b_ == b_sort: strasse(l_, b_, P["papier"], kommentar=f"{a_} {b_} m (Nordwest)")
w(f'<path d="{poly_d(HAUPTFRIEDHOF)}" fill="{P["gruen"]}" fill-opacity="0.45" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Hauptfriedhof an der Innenseite des Aubry-Rings, ca. {area(HAUPTFRIEDHOF):.0f} m² (Entwurf) -->')
_c_ = HAUPTFRIEDHOF.mean(0); txt(_c_[0], _c_[1] + 8, "Hauptfriedhof", 26, P["schrift"])
w(f'<path d="{poly_d(PFLEGEHEIM_NW)}" fill="{P["papier"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="1.5" stroke-dasharray="6 4"/><!-- Pflegeheim am Krankenhaus, ca. {area(PFLEGEHEIM_NW):.0f} m² (Entwurf) -->')
_c_ = PFLEGEHEIM_NW.mean(0); txt(_c_[0], _c_[1] + 4, "Pflegeheim", 11, P["schrift"])
EINRICHTUNGEN += [("Nordwest", "Hauptfriedhof", HAUPTFRIEDHOF), ("Nordwest", "Pflegeheim", PFLEGEHEIM_NW)]
if KLOSTER is not None:
    w(f'<path d="{poly_d(KLOSTER)}" fill="{P["weg"]}" fill-opacity="0.6" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Kloster mit Kirche, Kreuzgang, Klostergarten, Wohngebäuden und Besucherzentrum, vorgehaltene Fläche ca. {area(KLOSTER):.0f} m² (Entwurf) -->')
    _c_ = KLOSTER.mean(0); txt(_c_[0], _c_[1] + 6, "Kloster", 18, P["schrift"])
    EINRICHTUNGEN.append(("Nordwest", "Kloster", KLOSTER))
    # Gliederung nach dem 3D-Modell (Entwurf, Gebäudeführer ST-30): Modell x 0–180 von West nach Ost, z 0–256 von der Straße im Norden zum Kanal im Süden
    _K = lambda x0, x1, z0, z1: _rechteck(_p, _u, _v, 180 - x1, 180 - x0, 280 - z1, 280 - z0)
    KLOSTER_TEILE = dict(
        kirche_langhaus=_K(25, 78, 118, 140), westtuerme=_K(24, 33, 117, 141), querhaus=_K(78, 90, 106, 154), chor=_K(90, 115, 121, 137), ostkapelle=_K(115, 123, 124, 134),
        kreuzgang=_K(35, 78, 75, 118), ostfluegel_dormitorium=_K(78, 91, 62, 106), kapitelsaal=_K(91, 105, 82, 96), refektorium=_K(35, 78, 62, 75), westfluegel_gaestehaus=_K(23, 35, 62, 117),
        hochschule_hoersaalbau=_K(8, 48, 8, 20), hochschule_bibliothek=_K(8, 20, 20, 42), hochschule_seminarfluegel=_K(36, 48, 20, 42), hochschule_wohnheim=_K(8, 48, 42, 50), hochschulhof=_K(20, 36, 20, 42),
        torhaus_besucherzentrum=_K(70, 110, 0, 16), abtshaus=_K(125, 150, 64, 76), kraeutergarten=_K(112, 142, 90, 110), abtsgarten=_K(125, 150, 76, 88), friedhof=_K(127, 140, 149, 161),
        obstgarten=_K(116, 166, 168, 230), gemuesegarten=_K(12, 72, 165, 232), kanaltor=_K(78, 90, 248, 251), brauhaus=_K(34, 58, 236, 248), muehle=_K(60, 74, 239, 248), suedportal=_K(80, 88, 154, 162), fischteich=_K(96, 114, 192, 218))
    _K_FLAECHE = ("kreuzgang", "hochschulhof", "kraeutergarten", "abtsgarten", "friedhof", "obstgarten", "gemuesegarten")
    for _nm, _pl in KLOSTER_TEILE.items():
        if _nm == "fischteich": w(f'<path d="{poly_d(_pl)}" fill="{P["wasser"]}" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Kloster: fischteich, ca. {area(_pl):.0f} m² -->')
        elif _nm in _K_FLAECHE: w(f'<path d="{poly_d(_pl)}" fill="{P["gruen"]}" fill-opacity="0.45" stroke="{P["kontur"]}" stroke-width="0.6" stroke-dasharray="3 3"/><!-- Kloster: {_nm}, ca. {area(_pl):.0f} m² -->')
        else: w(f'<path d="{poly_d(_pl)}" fill="{P["kontur"]}" fill-opacity="0.28" stroke="{P["kontur"]}" stroke-width="1.0"/><!-- Kloster: {_nm}, ca. {area(_pl):.0f} m² -->')
    print("KLOSTER_TEILE", json.dumps({k: round(area(v)) for k, v in KLOSTER_TEILE.items()}))
if LA_STADION is not None:
    w(f'<path d="{poly_d(LA_STADION)}" fill="{P["papier"]}" fill-opacity="0.85" stroke="{P["kontur"]}" stroke-width="2"/><!-- Leichtathletik- und Breitensportstadion, Grundstück ca. {area(LA_STADION):.0f} m² (Entwurf) -->')
    for _nm, _f, _o in (("wurfwiese", P["hgruen"], 0.8), ("parkplatz", P["weg"], 0.8), ("nebenplatz", P["gruen"], 0.55), ("funktionsgebaeude", P["papier"], 0.95), ("tribuene", P["weg"], 0.95)):
        w(f'<path d="{poly_d(LA_TEILE[_nm])}" fill="{_f}" fill-opacity="{_o}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Leichtathletikstadion: {_nm}, ca. {area(LA_TEILE[_nm]):.0f} m² (Entwurf) -->')
    w(f'<path d="{poly_d(LA_TEILE["bahn_aussen"])} {poly_d(LA_TEILE["bahn_innen"])}" fill="#b5583a" fill-rule="evenodd" stroke="{P["kontur"]}" stroke-width="0.5"/><!-- 400-m-Rundbahn, sechs Bahnen (Entwurf) -->')
    w(f'<path d="{poly_d(LA_TEILE["bahn_innen"])}" fill="{P["gruen"]}" fill-opacity="0.45" stroke="none"/><!-- Innenraum mit Sprung- und Wurfanlagen -->')
    w(f'<path d="{poly_d(LA_TEILE["rasenfeld"])}" fill="{P["gruen"]}" fill-opacity="0.5" stroke="{P["papier"]}" stroke-width="1"/><!-- Rasenfeld 100 x 64 m -->')
    _c_ = LA_TEILE["tribuene"].mean(0); txt(_c_[0], _c_[1] + 4, "Tribüne", 9, P["schrift"])
    _c_ = LA_TEILE["rasenfeld"].mean(0); txt(_c_[0], _c_[1] + 6, "Leichtathletikstadion", 14, P["schrift"])
    EINRICHTUNGEN.append(("Nordwest", "Leichtathletikstadion", LA_STADION))
    print("LA_STADION", json.dumps({k: round(area(v)) for k, v in LA_TEILE.items()} | dict(gesamt=round(area(LA_STADION)), kloster=None if KLOSTER is None else round(area(KLOSTER)))))
w('<!-- Stufe d (Entwurf): Einrichtungen in Nordwest -->')
_einrichtungen("Nordwest", _lbn, _bln, _zn + [HAUPTFRIEDHOF.mean(0)], [("Grundschule", "grundschule", None, ""), ("Kita", "kita", None, ""), ("Kita", "kita", None, "")])                     # die Kirche von Nordwest ist das Kloster
# zweite Feuerwache für den Erstangriff (Entwurf): 42 x 30 m, mit der Ausfahrt direkt auf den Aubry-Ring, an seiner Südseite
_fz = np.array([11145.0, 9904.0]); _ki = int(np.argmin(np.hypot(*(MRING - _fz).T)))
_fu = MRING[min(_ki + 3, len(MRING) - 1)] - MRING[max(_ki - 3, 0)]; _fu = _fu / np.hypot(*_fu)
_fv = np.array([-_fu[1], _fu[0]])
if _fv[1] < 0: _fv = -_fv                                          # von der Ringachse weg nach Süden in den Block
_fb = dict(p=MRING[_ki] + _fv * (6 + 4 + 30 / 2), u=_fu, v=_fv, L=42.0, T=30.0, block=None)
_zeichne_einr(_fb, "Feuerwache Nordwest")
EINRICHTUNGEN.append(("Nordwest", "Feuerwache Nordwest", _lokal(_fb, -21, 21, 0, 30)))
w('<!-- Feuerwache Nordwest (ST-53): Kennnummer nach Gebäudeführer -->')
FW_NW = _lokal(_fb, -21, 21, 0, 30); FW_NW_SPERR = _lokal(_fb, -33, 33, -10, 42)          # Sperrfläche mit Abstand zu den Nachbarhäusern
for p_ in STEGE_NW:
    w(f'<circle cx="{p_[0]:.1f}" cy="{p_[1]:.1f}" r="5" fill="none" stroke="{P["kontur"]}" stroke-width="1.5"/><!-- Brücke am Kanal (Nordwest) -->')
_khc = KRANKENHAUS.mean(0); txt(_khc[0], _khc[1] + 8, "Krankenhaus", 30, P["schrift"])
NW_STATS = dict(nordwest_km2=NW_M.sum() * 1e-4, krankenhaus_ha=area(KRANKENHAUS) / 1e4, rettungswache_m2=area(RETTUNGSWACHE), efh_km2=Z_NW_WOHN.sum() * 1e-4,
                uferweg_km=sum(length(n[0]) for n in NET if n[2] == "Uferweg am Kanal") / 1000, strassen_km=sum(length(n[0]) for n in NET) / 1000,
                strassenstuecke=len(NET), lose_enden=NW_LOSE, doppelungen=NW_DOPPEL, gruen_m2=[round(a) for _, a in GRUEN_NW], bruecken=len(STEGE_NW),
                kh_ab_ring_m=250.0)
_EXIST += [n_[0] for n_ in NET]
NET_NW = NET
# ---- Stufe d (Entwurf): Stadtteil Nord — Arena, Hallenbad, Polizeiinspektion, Grundschule, Wohnen nach Corfe Castle und Castleton ----
NET = []
_bar_n = _ras(GRENZEN_ST["Nord | Nordwest (Nordachse, westlich der Arena)"]) | _ras(GRENZEN_ST["Ost | Nord (Ostachse)"])
_labN, _ = ndimage.label(_mcity & ~_bar_n)
N_M = _labN == _labN[int((10000 - _y0s) / _rs), int((13000 - _x0s) / _rs)]
N_M = ndimage.binary_closing(N_M, iterations=2) & ~NW_M & ~WEST_M & ~SUED_M
def _frame(pts, s_, ost=True):
    d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    p_ = np.array([np.interp(s_, d_, pts[:, 0]), np.interp(s_, d_, pts[:, 1])])
    q_ = np.array([np.interp(s_ + 10, d_, pts[:, 0]), np.interp(s_ + 10, d_, pts[:, 1])])
    u_ = (q_ - p_) / np.hypot(*(q_ - p_)); v_ = np.array([-u_[1], u_[0]])
    if (v_[0] < 0) == ost: v_ = -v_
    return p_, u_, v_
_NA = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 5.0)
_na_in = np.where([_inm(N_M, p) or _inm(ndimage.binary_dilation(N_M, iterations=3), p) for p in _NA])[0]
_NA_N = _NA[_na_in[0]:]                                         # Nordachse ab dem Rhiannonring
_na_arena = np.argmin(np.hypot(*(_NA_N - ARENA.mean(0)).T))
_na_len_arena = length(_NA_N[:_na_arena + 1])
# Polizeiinspektion: 80 x 60 m an der Ostseite der Nordachse, 40 m hinter dem Rhiannonring
_pp, _pu, _pv = _frame(_NA_N, 40.0)
POLIZEI = _rechteck(_pp, _pu, _pv, 0, 80, 14, 74)
# Stadtverwaltung (ST-62): 80 x 60 m an der Westseite der Nordachse, gegenüber der Polizeiinspektion (Entwurf)
STADTVERWALTUNG = _rechteck(_pp, _pu, -_pv, 0, 80, 14, 74)
POL_FRAME = (_pp, _pu, _pv)                                    # für die Grundrisse (ST-37)
# Hallenbad und Parkplatz bei der Arena
_ac = ARENA.mean(0)
# Arenapark: die Arena steht in einem Park, der sie ringsum ca. 100 m breit umschließt
_apx = np.r_[[(_ac[0] - 250 + 40 * (1 - np.cos(t)), _ac[1] - 220 + 40 * (1 - np.sin(t))) for t in np.linspace(0, np.pi / 2, 6)],
             [(_ac[0] + 250 - 40 * (1 - np.sin(t)), _ac[1] - 220 + 40 * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, 6)],
             [(_ac[0] + 250 - 40 * (1 - np.cos(t)), _ac[1] + 220 - 40 * (1 - np.sin(t))) for t in np.linspace(0, np.pi / 2, 6)],
             [(_ac[0] - 250 + 40 * (1 - np.sin(t)), _ac[1] + 220 - 40 * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, 6)]]
ARENAPARK = _apx
HALLENBAD = np.array([(_ac[0] + 270, _ac[1] - 40), (_ac[0] + 370, _ac[1] - 40), (_ac[0] + 370, _ac[1] + 40), (_ac[0] + 270, _ac[1] + 40)])
FREIBAD = np.array([(_ac[0] + 375, _ac[1] - 60), (_ac[0] + 545, _ac[1] - 60), (_ac[0] + 545, _ac[1] + 60), (_ac[0] + 375, _ac[1] + 60)])   # ca. 170 x 120 m beim Hallenbad (Entwurf)
FREIBAD_BECKEN = np.array([(_ac[0] + 410, _ac[1] - 35), (_ac[0] + 460, _ac[1] - 35), (_ac[0] + 460, _ac[1] - 14), (_ac[0] + 410, _ac[1] - 14)])   # 50 x 21 m
# Parkplatz am Stadtrand: wo die Nordachse die bebaute Stadt verlässt, an ihrer Ostseite
_na_out = [k for k in range(_na_arena, len(_NA_N)) if not _cityP.contains_point(_NA_N[k])]
_s_out = length(_NA_N[:_na_out[0] + 1]) if _na_out else _na_len_arena + 400
_qp, _qu, _qv = _frame(_NA_N, _s_out - 230.0)
PARKPLATZ_ARENA = _rechteck(_qp, _qu, _qv, 0, 200, 14, 114)
Z_ARENA = (_poly_m(ARENAPARK) | _poly_m(HALLENBAD) | _poly_m(FREIBAD) | _poly_m(PARKPLATZ_ARENA)) & N_M
Z_POLIZEI = _poly_m(POLIZEI) & N_M
_d_na = _dist_m(_NA_N[:_na_arena + 1])
Z_N_HAUPT = N_M & (_d_na < 70) & ~Z_ARENA & ~Z_POLIZEI       # Zwei- und Dreifamilienhäuser an der Nordachse (Ring – Arena)
Z_BURG = ndimage.binary_dilation(_poly_m(BURG_PH), iterations=4) & N_M          # Burg mit Burggarten, frei von Wohnstraßen
_Z_N_REST = N_M & ~Z_N_HAUPT & ~ndimage.binary_dilation(Z_ARENA | Z_POLIZEI | Z_BURG, iterations=2)
# Grundschule: 100 x 100 m dort, wo das Wohngebiet am weitesten von Rand und Achsen entfernt ist
_dgs = ndimage.distance_transform_edt(_Z_N_REST) * _rs
_gi = np.unravel_index(np.argmax(_dgs), _dgs.shape); _gc = np.array([_XX[_gi], _YY[_gi]])
GRUNDSCHULE_N = np.array([(_gc[0] - 50, _gc[1] - 50), (_gc[0] + 50, _gc[1] - 50), (_gc[0] + 50, _gc[1] + 50), (_gc[0] - 50, _gc[1] + 50)])
Z_GS_N = _poly_m(GRUNDSCHULE_N) & N_M
Z_N_WOHN = _Z_N_REST & ~ndimage.binary_dilation(Z_GS_N, iterations=1)
# Wohnstraßen: leicht geschwungen, an der Nordachse ausgerichtet, Blöcke ca. 110 x 200 m
N_WOHN = []
_d_oa = _dist_m(_dicht(np.asarray(HAUPT["Ostachse (Altstadt – Stadion – Glenhaven)"], float), 5.0))
_ln_, _nln = ndimage.label(Z_N_WOHN | Z_N_HAUPT)
_pu0, _pv0 = _frame(_NA_N, 200.0)[1:]
for _iw in range(1, _nln + 1):
    _mw = (_ln_ == _iw) & ~Z_N_HAUPT
    if _mw.sum() < 400: continue
    _ptsw = np.c_[_XX[_mw], _YY[_mw]]; _cen = _ptsw.mean(0)
    _ev = _pv0.copy(); _ev2 = _pu0.copy()                     # Längsstraßen quer zur Nordachse (nach Osten), Querstraßen parallel
    _ext = np.abs((_ptsw - _cen) @ np.c_[_ev, _ev2]).max(0) + 50
    _inw = lambda p, m=_mw: _inm(m, p)
    _inq = lambda p, m=_mw, k_=_iw: _inm((m & (_d_oa > 60)) | (Z_N_HAUPT & (_ln_ == k_)), p)
    _tt = np.linspace(-_ext[0] - 150, _ext[0] + 150, 180)
    for k in np.arange(-_ext[1], _ext[1], 110):
        line = _cen[None] + _tt[:, None] * _ev + (k + 16 * np.sin(_tt / 420 * 2 * np.pi + k))[:, None] * _ev2
        N_WOHN += [sg for sg in _abschnitte(line, _inq) if length(sg) > 80]
    _tt2 = np.linspace(-_ext[1], _ext[1], 120)
    for k in np.arange(-_ext[0], _ext[0], 200):
        line = _cen[None] + (k + 14 * np.sin(_tt2 / 320 * 2 * np.pi))[:, None] * _ev + _tt2[:, None] * _ev2
        N_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 60]
# Netz
# Burgweg (Entwurf): gewunden um den Hügel, gleichmäßig ca. 8 % Steigung, 6 m; beginnt im Wohngebiet von Nord am Fuß und endet am Burgtor
BURGWEG_STEIGUNG = 0.08
def _burgweg(g=BURGWEG_STEIGUNG, r0=450.0, r1=120.0, ds=5.0, sgn=1.0):
    b_ = np.array(BURG, float); th = math.atan2(10900.0 - b_[1], 12250.0 - b_[0]); r = r0; pts = [b_ + r * np.array([math.cos(th), math.sin(th)])]
    while r > r1:
        m = 85 * r / 230.0 ** 2 * math.exp(-r * r / (2 * 230.0 ** 2))
        dr = min(g / m, 1.0) * ds; r -= dr; th += sgn * math.sqrt(max(ds * ds - dr * dr, 0)) / r
        pts.append(b_ + r * np.array([math.cos(th), math.sin(th)]))
    return np.array(pts)
BURGWEG = _burgweg()
_EXIST.append(np.r_[BURG_PH, BURG_PH[:1]])                                      # Burghof: Ende des Burgwegs
NET.append((BURGWEG, 6, "Burgweg zur Burg"))
_PR = lambda a_, b_: _dicht(np.array([_pp + _pu * a_[0] + _pv * a_[1], _pp + _pu * b_[0] + _pv * b_[1]]), 8.0)
for _l in (_PR((-10, 0), (-10, 86)), _PR((-10, 86), (90, 86)), _PR((90, 86), (90, 0))):
    NET.append((_l, 8, "Straße an der Polizeiinspektion"))
_g = GRUNDSCHULE_N
for a_, b_ in ((( -62, -62), (62, -62)), ((62, -62), (62, 62)), ((62, 62), (-62, 62)), ((-62, 62), (-62, -62))):
    NET.append((_dicht(np.array([_gc + np.array(a_), _gc + np.array(b_)], float), 8.0), 8, "Straße an der Grundschule"))
for _zm, _zn_ in ((_poly_m(ARENAPARK) | _poly_m(HALLENBAD) | _poly_m(FREIBAD), "Straße um Arenapark, Hallenbad und Freibad"), (_poly_m(PARKPLATZ_ARENA), "Straße am Parkplatz")):
    for sg in _konturen(ndimage.binary_dilation(_zm & N_M, iterations=2)): _aufnehmen(sg, 10, _zn_, 14, N_M)
for sg in _konturen(N_M): _aufnehmen(sg, 8, "Randstraße", 32, ~ndimage.binary_dilation(Z_ARENA | Z_POLIZEI | Z_BURG, iterations=4))
for sg in N_WOHN: _aufnehmen(sg, 6, "Wohnstraße", 22, Z_N_WOHN | Z_N_HAUPT)
for _rnd in range(3):
    for _ in range(3):
        for i_, e_, info in _lose_enden():
            l_, b_, a_ = NET[i_]
            q = _strahl(i_, e_)
            if q is None and info is not None and info[0] <= 70: q = info[1]
            if q is not None:
                NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
        lose_ids = {i_ for i_, e_, info in _lose_enden()}
        NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
    if _rnd < 2: _entdoppeln()
_abschluss()
N_LOSE = len(_lose_enden()); N_DOPPEL = _doppel()
print('NLOSE', [(NET[i][2], NET[i][0][e].round().tolist(), None if inf is None else round(inf[0])) for i, e, inf in _lose_enden()])
# Grünplätze
_rmN = np.zeros((_nys, _nxs), bool)
for l_ in [n_[0] for n_ in NET] + _EXIST:
    for p_ in _dicht(l_, 4.0):
        i_, j_ = int((p_[1] - _y0s) / _rs), int((p_[0] - _x0s) / _rs)
        if 0 <= i_ < _nys and 0 <= j_ < _nxs: _rmN[i_, j_] = True
_rmN = ndimage.binary_dilation(_rmN, iterations=1)
_lbN, _nbN = ndimage.label(Z_N_WOHN & ~_rmN)
_d_randN = ndimage.distance_transform_edt(N_M) * _rs
_blN = []
for k_ in range(1, _nbN + 1):
    mm = _lbN == k_; a_ = mm.sum() * 100
    if not (6000 <= a_ <= 30000): continue
    ys_, xs_ = np.where(mm); bb = (np.ptp(ys_) + 1) * (np.ptp(xs_) + 1)
    if mm.sum() / bb > 0.45 and min(np.ptp(ys_), np.ptp(xs_)) >= 5 and not (_d_randN[mm] < 40).any():
        _blN.append((k_, a_, np.array([_XX[mm].mean(), _YY[mm].mean()])))
GRUEN_N = []
_zN = [ARENA.mean(0), _gc, POLIZEI.mean(0)]
for _ in range(4):
    if not _blN: break
    best = max(_blN, key=lambda b: min(np.hypot(*(b[2] - z)) for z in _zN))
    _zN.append(best[2]); _blN.remove(best)
    GRUEN_N += [(sg, best[1]) for sg in _konturen(_lbN == best[0])]
w('<!-- Stufe d (Entwurf): Stadtteil Nord — Arena mit Hallenbad und Parkplatz, Polizeiinspektion, Grundschule, Zwei- und Dreifamilienhäuser an der Nordachse, Einfamilienhäuser nach Corfe Castle und Castleton -->')
for m_, col, nm in ((Z_N_HAUPT, P["ziegel_h"], "Zwei- und Dreifamilienhäuser an der Nordachse"), (Z_N_WOHN, P["hgruen"], "Einfamilienhäuser nach Corfe Castle und Castleton")):
    for sg in _umriss(m_):
        w(f'<path d="{poly_d(sg[::2])}" fill="{col}" fill-opacity="0.18" stroke="none"/><!-- Nord: {nm} -->')
for sg, a_ in GRUEN_N:
    w(f'<path d="{poly_d(sg)}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["gruen"]}" stroke-width="2"/><!-- Grünplatz in Nord, ca. {a_:.0f} m² (Block) -->')
for b_sort in (5, 6, 8, 10, 12):
    for l_, b_, a_ in NET:
        if b_ == b_sort: strasse(l_, b_, P["papier"], kommentar=f"{a_} {b_} m (Nord)")
w(f'<path d="{poly_d(FREIBAD)}" fill="{P["gruen"]}" fill-opacity="0.4" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Freibad beim Hallenbad, ca. {area(FREIBAD):.0f} m² (Entwurf) -->')
w(f'<path d="{poly_d(FREIBAD_BECKEN)}" fill="{P["wasser"]}" fill-opacity="0.7" stroke="{P["kontur"]}" stroke-width="1"/><!-- Freibad: 50-m-Becken (Entwurf) -->')
_c_ = FREIBAD.mean(0); txt(_c_[0], _c_[1] + 40, "Freibad", 18, P["schrift"])
EINRICHTUNGEN += [("Nord", "Freibad", FREIBAD)]
w('<!-- Stufe d (Entwurf): Einrichtungen in Nord -->')
for _nm, _r in (("Grundschule: Schulgebäude", np.array([(_gc[0] - 46, _gc[1] - 46), (_gc[0] + 20, _gc[1] - 46), (_gc[0] + 20, _gc[1] - 24), (_gc[0] - 46, _gc[1] - 24)])),
                ("Grundschule: Sporthalle", np.array([(_gc[0] + 24, _gc[1] - 46), (_gc[0] + 46, _gc[1] - 46), (_gc[0] + 46, _gc[1] - 12), (_gc[0] + 24, _gc[1] - 12)]))):
    w(f'<path d="{poly_d(_r)}" fill="{P["papier"]}" fill-opacity="0.95" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- {_nm} (Entwurf) -->')
_r = np.array([(_gc[0] - 46, _gc[1] - 8), (_gc[0] + 46, _gc[1] - 8), (_gc[0] + 46, _gc[1] + 46), (_gc[0] - 46, _gc[1] + 46)])
w(f'<path d="{poly_d(_r)}" fill="{P["gruen"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Grundschule: Schulhof mit Grün (Entwurf) -->')
_einrichtungen("Nord", _lbN, _blN, _zN + [FREIBAD.mean(0)], [("Kirche mit Kirchhof", "kirche_hof", None, " (Stil: Corfe Castle und Castleton)"), ("Kita", "kita", None, ""), ("Kita", "kita", None, "")])
w(f'<path d="{poly_d(ARENAPARK)}" fill="{P["gruen"]}" fill-opacity="0.5" stroke="{P["gruen"]}" stroke-width="3"/><!-- Arenapark, ca. {area(ARENAPARK) - area(ARENA):.0f} m² Grün um die Arena -->')
for nm, poly in (("Hallenbad", HALLENBAD), ("Parkplatz an der Arena", PARKPLATZ_ARENA), ("Polizeiinspektion", POLIZEI), ("Stadtverwaltung", STADTVERWALTUNG), ("Grundschule", GRUNDSCHULE_N)):
    w(f'<path d="{poly_d(poly)}" fill="{P["papier"]}" fill-opacity="{0.0 if nm in ("Hallenbad", "Polizeiinspektion", "Stadtverwaltung") else 0.9}" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- {nm}{" (ST-62)" if nm == "Stadtverwaltung" else ""}, ca. {area(poly):.0f} m² (vorgehaltene Fläche) -->')
    c_ = poly.mean(0); txt(c_[0], c_[1] + 6, nm, 18, P["schrift"])
N_STATS = dict(nord_km2=N_M.sum() * 1e-4, hauptstrasse_km2=Z_N_HAUPT.sum() * 1e-4, efh_km2=Z_N_WOHN.sum() * 1e-4,
               polizei_m2=area(POLIZEI), hallenbad_m2=area(HALLENBAD), parkplatz_m2=area(PARKPLATZ_ARENA), arenapark_ha=area(ARENAPARK) / 1e4, park_gruen_ha=(area(ARENAPARK) - area(ARENA)) / 1e4, parkplatz_in_stadt=float((_poly_m(PARKPLATZ_ARENA) & N_M).sum() * 100), park_in_stadt_ha=float((_poly_m(ARENAPARK) & _mcity).sum() * 1e-2), grundschule_m2=area(GRUNDSCHULE_N),
               strassen_km=sum(length(n[0]) for n in NET) / 1000, strassenstuecke=len(NET), lose_enden=N_LOSE, doppelungen=N_DOPPEL,
               gruen_m2=[round(a) for _, a in GRUEN_N], nordachse_ring_arena_m=_na_len_arena,
               hallenbad_in_nord=bool(Z_ARENA.sum() > 0), polizei_in=float(Z_POLIZEI.sum() * 100), gs_in=float(Z_GS_N.sum() * 100))
_EXIST += [n_[0] for n_ in NET]
NET_N = NET
# ---- Stufe d (Entwurf): Stadtteil Ost — Feuerwache an einer neuen Querachse, Stadion, Wohnen; Betriebshöfe außerhalb der bebauten Stadt ----
NET = []
_bar_o = _ras(GRENZEN_ST["Süd | Ost"]) | _ras(GRENZEN_ST["Ost | Nord (Ostachse)"])
_labO, _ = ndimage.label(_mcity & ~_bar_o)
O_M = _labO == _labO[int((11830 - _y0s) / _rs), int((13460 - _x0s) / _rs)]
O_M = ndimage.binary_closing(O_M, iterations=2) & ~N_M & ~NW_M & ~WEST_M & ~SUED_M
# Querachse Ost: von der Ostachse durch die Mitte von Ost zur Südostachse (10 m)
_OA_ = _dicht(np.asarray(HAUPT["Ostachse (Altstadt – Stadion – Glenhaven)"], float), 5.0)
_SOA_ = _dicht(np.asarray(HAUPT["Südostachse (Bahnhof – Rennstrecke)"], float), 5.0)
_qa0 = _OA_[np.argmin(np.hypot(*(_OA_ - np.array([13450.0, 11040.0])).T))]
_qa1 = _SOA_[np.argmin(np.hypot(*(_SOA_ - np.array([13250.0, 12770.0])).T))]
_ro_in = np.array([_inm(ndimage.binary_dilation(O_M, iterations=3), p) for p in MRING])
_ro_k = np.where(_ro_in)[0]
QUERACHSE_OST = MRING[_ro_k[0]:_ro_k[-1] + 1]                    # die Querachse Ost ist der Abschnitt des Aubry-Rings in Ost
if QUERACHSE_OST[0][1] > QUERACHSE_OST[-1][1]: QUERACHSE_OST = QUERACHSE_OST[::-1]
# Feuerwache: Grundstück 130 x 90 m an der Ostseite der Querachse, mitten im Stadtteil
_qd = np.r_[0, np.cumsum(np.hypot(*np.diff(QUERACHSE_OST, axis=0).T))]
_fs = _qd[np.argmin(np.hypot(*(QUERACHSE_OST - np.array([13420.0, 11850.0])).T))] - 65
_fp, _fu, _fv = _frame(QUERACHSE_OST, _fs)
FEUERWACHE = _rechteck(_fp, _fu, _fv, 0, 130, 12, 102)
FW_TEILE = dict(                                               # Gliederung des Grundstücks nach dem 3D-Modell (Entwurf, Gebäudeführer ST-42); u = x, v = 12 + Tiefe
    vorplatz=_rechteck(_fp, _fu, _fv, 5, 125, 12, 32),
    fahrzeughalle=_rechteck(_fp, _fu, _fv, 35, 95, 32, 50),
    uhrenturm=_rechteck(_fp, _fu, _fv, 61.5, 68.5, 30.5, 37.5),
    treppenhaus_nord=_rechteck(_fp, _fu, _fv, 31, 35, 34, 46),
    treppenhaus_sued=_rechteck(_fp, _fu, _fv, 95, 99, 34, 46),
    parkplatz_nord=_rechteck(_fp, _fu, _fv, 9, 25, 32, 64),
    zufahrt_nord=_rechteck(_fp, _fu, _fv, 0, 9, 56, 64),
    parkplatz_sued=_rechteck(_fp, _fu, _fv, 105, 121, 32, 50),
    parkplatz_sued_ecke=_rechteck(_fp, _fu, _fv, 111, 121, 50, 58),   # 2 Stellplätze an die Tankstelle abgegeben (Entwurf)
    tankstelle=_rechteck(_fp, _fu, _fv, 95, 111, 50, 58),             # Zapfinsel mit Überdachung vor der Stirnseite des Südflügels (Entwurf)
    grillplatz=_rechteck(_fp, _fu, _fv, 111, 130, 64, 102),           # hinter dem Südflügel, Pergola und Grill (Entwurf)
    zufahrt_sued=_rechteck(_fp, _fu, _fv, 121, 130, 56, 64),
    nordfluegel_werkstaetten=_rechteck(_fp, _fu, _fv, 19, 35, 64, 102),
    schlauchturm=_rechteck(_fp, _fu, _fv, 29, 35, 58, 64),
    uebungshof=_rechteck(_fp, _fu, _fv, 35, 95, 50, 84),
    abrollbehaelterhalle=_rechteck(_fp, _fu, _fv, 35, 95, 84, 102),
    suedfluegel=_rechteck(_fp, _fu, _fv, 95, 111, 58, 102),
)
Z_FW = _poly_m(FEUERWACHE) & O_M
_su_ = np.array([math.cos(0.1), math.sin(0.1)]); _sv_ = np.array([-math.sin(0.1), math.cos(0.1)]); _sc_ = STADION.mean(0)
FESTWIESE = np.array([_sc_ + _su_ * a_ + _sv_ * b_ for a_, b_ in ((-365, -58), (-185, -58), (-185, 58), (-365, 58))])   # 180 x 116 m, mit dem Stadiongelände (370 m) um 10 m nach Westen gerückt
FESTWIESE_ALT = np.array([_sc_ + _su_ * a_ + _sv_ * b_ for a_, b_ in ((-355, -58), (-175, -58), (-175, 58), (-355, 58))])   # Westkante wie bisher; das Gelände reicht 10 m weiter nach Westen (370 m)
_st_ = lambda a0, a1, b0, b1: np.array([_sc_ + _su_ * a_ + _sv_ * b_ for a_, b_ in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
STADION_TEILE = dict(einfriedung=_st_(-135, 155, -120, 120), stadionbau=_st_(-110, 130, -95, 95))   # Vorplätze außerhalb der Einfriedung: Westen 50 m (Hauptvorplatz), Osten 30 m, Norden und Süden 30 m; innerer Umlauf 25 m   # ca. 180 x 116 m westlich vor dem Stadion (Entwurf)
Z_ST = ndimage.binary_dilation(_poly_m(STADION_ALT) | _poly_m(FESTWIESE_ALT), iterations=3) & O_M
Z_O_WOHN = O_M & ~ndimage.binary_dilation(Z_FW | Z_ST, iterations=2)
# Wohnstraßen: leicht geschwungen, an der Querachse ausgerichtet
O_WOHN = []
_lo, _nlo = ndimage.label(Z_O_WOHN)
_ou, _ov = _fu.copy(), _fv.copy()
for _iw in range(1, _nlo + 1):
    _mw = _lo == _iw
    if _mw.sum() < 400: continue
    _ptsw = np.c_[_XX[_mw], _YY[_mw]]; _cen = _ptsw.mean(0)
    _ev = _ov; _ev2 = _ou
    _ext = np.abs((_ptsw - _cen) @ np.c_[_ev, _ev2]).max(0) + 50
    _inw = lambda p, m=_mw: _inm(m, p)
    _tt = np.linspace(-_ext[0], _ext[0], 180)
    for k in np.arange(-_ext[1], _ext[1], 110):
        line = _cen[None] + _tt[:, None] * _ev + (k + 16 * np.sin(_tt / 420 * 2 * np.pi + k))[:, None] * _ev2
        O_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 80]
    _tt2 = np.linspace(-_ext[1], _ext[1], 140)
    for k in np.arange(-_ext[0], _ext[0], 200):
        line = _cen[None] + (k + 14 * np.sin(_tt2 / 320 * 2 * np.pi))[:, None] * _ev + _tt2[:, None] * _ev2
        O_WOHN += [sg for sg in _abschnitte(line, _inw) if length(sg) > 60]
_FR = lambda a_, b_: _dicht(np.array([_fp + _fu * a_[0] + _fv * a_[1], _fp + _fu * b_[0] + _fv * b_[1]]), 8.0)
for _l in (_FR((-8, 0), (-8, 110)), _FR((-8, 110), (138, 110)), _FR((138, 110), (138, 0))):
    NET.append((_l, 8, "Straße an der Feuerwache"))
for sg in _konturen(ndimage.binary_dilation(Z_ST, iterations=2)): _aufnehmen(sg, 10, "Straße um das Stadion", 14, O_M)
for sg in _konturen(O_M): _aufnehmen(sg, 8, "Randstraße", 32, None)
for sg in O_WOHN: _aufnehmen(sg, 6, "Wohnstraße", 22, Z_O_WOHN)
for _rnd in range(3):
    for _ in range(3):
        for i_, e_, info in _lose_enden():
            l_, b_, a_ = NET[i_]
            q = _strahl(i_, e_)
            if q is None and info is not None and info[0] <= 70: q = info[1]
            if q is not None:
                NET[i_] = (np.r_[l_, q[None]] if e_ == -1 else np.r_[q[None], l_], b_, a_)
        lose_ids = {i_ for i_, e_, info in _lose_enden()}
        NET = [n_ for j_, n_ in enumerate(NET) if not (j_ in lose_ids and length(n_[0]) < 80)]
    if _rnd < 2: _entdoppeln()
_abschluss()
O_LOSE = len(_lose_enden()); O_DOPPEL = _doppel()
print('OLOSE', [(NET[i][2], NET[i][0][e].round().tolist(), None if inf is None else round(inf[0])) for i, e, inf in _lose_enden()])
# Grünplätze
_rmO = np.zeros((_nys, _nxs), bool)
for l_ in [n_[0] for n_ in NET] + _EXIST:
    for p_ in _dicht(l_, 4.0):
        i_, j_ = int((p_[1] - _y0s) / _rs), int((p_[0] - _x0s) / _rs)
        if 0 <= i_ < _nys and 0 <= j_ < _nxs: _rmO[i_, j_] = True
_rmO = ndimage.binary_dilation(_rmO, iterations=1)
_lbO, _nbO = ndimage.label(Z_O_WOHN & ~_rmO)
_d_randO = ndimage.distance_transform_edt(O_M) * _rs
_blO = []
for k_ in range(1, _nbO + 1):
    mm = _lbO == k_; a_ = mm.sum() * 100
    if not (6000 <= a_ <= 30000): continue
    ys_, xs_ = np.where(mm); bb = (np.ptp(ys_) + 1) * (np.ptp(xs_) + 1)
    if mm.sum() / bb > 0.45 and min(np.ptp(ys_), np.ptp(xs_)) >= 5 and not (_d_randO[mm] < 40).any():
        _blO.append((k_, a_, np.array([_XX[mm].mean(), _YY[mm].mean()])))
GRUEN_O = []
_zO = [FEUERWACHE.mean(0), STADION_ALT.mean(0)]
for _ in range(3):
    if not _blO: break
    best = max(_blO, key=lambda b: min(np.hypot(*(b[2] - z)) for z in _zO))
    _zO.append(best[2]); _blO.remove(best)
    GRUEN_O += [(sg, best[1]) for sg in _konturen(_lbO == best[0])]
# Betriebshöfe außerhalb der bebauten Stadt: an der Nordseite der Südostachse, mit Abstand zum Stadtrand
_bs = _qd[0] * 0 + length(_SOA_[:np.argmin(np.hypot(*(_SOA_ - np.array([14520.0, 12520.0])).T)) + 1])
_bp, _bu, _bv = _frame(_SOA_, _bs, ost=True)
if _bv[1] > 0: _bv = -_bv                                      # nach Norden, weg von der Straße
BETRIEB = dict(
    strassenbahn_betriebshof=_rechteck(_bp, _bu, _bv, 0, 220, 15, 105),
    busdepot=_rechteck(_bp, _bu, _bv, 230, 350, 15, 125),
    stadtwerke=_rechteck(_bp, _bu, _bv, 0, 120, 135, 235),
    bauhof_winterdienst=_rechteck(_bp, _bu, _bv, 130, 290, 135, 245),
)
_BR = lambda a_, b_: _dicht(np.array([_bp + _bu * a_[0] + _bv * a_[1], _bp + _bu * b_[0] + _bv * b_[1]]), 8.0)
_soa_rest = length(_SOA_) - _bs                                # Südostachse endet hier; Betriebsstraße bis zum Busdepot
BETRIEB_STR = [_BR((-12, 0), (-12, 255)), _BR((-12, 128), (362, 128)), _BR((362, 0), (362, 128)), _BR((-12, 255), (300, 255)), _BR((300, 255), (300, 128)), _BR((_soa_rest - 2, 0), (362, 0))]
_cityM = _mcity
_abst = []
for nm, poly in BETRIEB.items():
    _abst.append(float(np.min([np.hypot(*(np.array(p) - np.asarray(CITY)).T).min() for p in _dicht(np.r_[poly, poly[:1]], 5.0)])))
w('<!-- Stufe d (Entwurf): Stadtteil Ost — Querachse, Feuerwache, Stadion, Wohnen; Betriebshöfe an der Südostachse außerhalb der bebauten Stadt -->')
for sg in _umriss(Z_O_WOHN):
    w(f'<path d="{poly_d(sg[::2])}" fill="{P["hgruen"]}" fill-opacity="0.18" stroke="none"/><!-- Ost: Wohngebiet -->')
for sg, a_ in GRUEN_O:
    w(f'<path d="{poly_d(sg)}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["gruen"]}" stroke-width="2"/><!-- Grünplatz in Ost, ca. {a_:.0f} m² (Block) -->')
for l_ in BETRIEB_STR: strasse(l_, 8, P["papier"], kommentar="Betriebsstraße 8 m (Betriebshöfe Ost)")
for b_sort in (5, 6, 8, 10, 12):
    for l_, b_, a_ in NET:
        if b_ == b_sort: strasse(l_, b_, P["papier"], kommentar=f"{a_} {b_} m (Ost)")
w(f'<path d="{poly_d(FESTWIESE)}" fill="{P["hgruen"]}" fill-opacity="0.8" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Festwiese vor dem Stadion, ca. {area(FESTWIESE):.0f} m² (Entwurf) -->')
_c_ = FESTWIESE.mean(0); txt(_c_[0], _c_[1] + 6, "Festwiese", 18, P["schrift"])
EINRICHTUNGEN += [("Ost", "Festwiese", FESTWIESE), ("Ost", "Stadiongelände", STADION)]
w('<!-- Stufe d (Entwurf): Einrichtungen in Ost -->')
_rio = _dicht(MRING, 10.0); _rio = _rio[[_inm(O_M, p) for p in _rio]]
_mvz_ziel = _rio[len(_rio) // 2] if len(_rio) else FEUERWACHE.mean(0)
_einrichtungen("Ost", _lbO, _blO, _zO, [("Medizinisches Versorgungszentrum", "mvz", _mvz_ziel, ""), ("Pflegeheim", "pflegeheim", _mvz_ziel, ""), ("Grundschule", "grundschule", None, ""),
                                        ("Kirche mit Kirchhof", "kirche_hof", None, " (Stil: Monreal)"), ("Kita", "kita", None, ""), ("Kita", "kita", None, "")])
w(f'<path d="{poly_d(FEUERWACHE)}" fill="{P["papier"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Feuerwache (ST-42), Grundstück ca. {area(FEUERWACHE):.0f} m² -->')
_FW_FLAECHE = ("vorplatz", "parkplatz_nord", "parkplatz_sued", "parkplatz_sued_ecke", "grillplatz", "zufahrt_nord", "zufahrt_sued", "uebungshof")
for nm, poly in FW_TEILE.items():
    if nm in _FW_FLAECHE: w(f'<path d="{poly_d(poly)}" fill="{P["weg"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="0.6" stroke-dasharray="3 3"/><!-- Feuerwache: {nm}, ca. {area(poly):.0f} m² -->')
    else: w(f'<path d="{poly_d(poly)}" fill="{P["kontur"]}" fill-opacity="0.28" stroke="{P["kontur"]}" stroke-width="1.0"/><!-- Feuerwache: {nm}, ca. {area(poly):.0f} m² -->')
c_ = FEUERWACHE.mean(0); txt(c_[0], c_[1] + 6, "Feuerwache", 18, P["schrift"])
for nm, poly in BETRIEB.items():
    w(f'<path d="{poly_d(poly)}" fill="{P["bau"]}" fill-opacity="0.35" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Betriebshof: {nm}, ca. {area(poly):.0f} m² -->')
    c_ = poly.mean(0); txt(c_[0], c_[1] + 6, {"strassenbahn_betriebshof": "Straßenbahn-Betriebshof", "busdepot": "Busdepot", "stadtwerke": "Stadtwerke", "bauhof_winterdienst": "Bauhof / Winterdienst"}[nm], 16, P["schrift"])
O_STATS = dict(ost_km2=O_M.sum() * 1e-4, wohn_km2=Z_O_WOHN.sum() * 1e-4, feuerwache_m2=area(FEUERWACHE), fw_teile={k: round(area(v)) for k, v in FW_TEILE.items()},
               querachse_km=length(QUERACHSE_OST) / 1000, strassen_km=sum(length(n[0]) for n in NET) / 1000, strassenstuecke=len(NET), lose_enden=O_LOSE, doppelungen=O_DOPPEL,
               gruen_m2=[round(a) for _, a in GRUEN_O], betrieb_m2={k: round(area(v)) for k, v in BETRIEB.items()}, abstand_stadtrand_m=[round(a) for a in _abst],
               fw_in_ost=float(Z_FW.sum() * 100))
_EXIST += [n_[0] for n_ in NET] + BETRIEB_STR
# ---- Stufe d (Entwurf): Umspannwerk und Wertstoffhof außerhalb der bebauten Stadt ----
def _vor_rand(pts, ab, l_, t_, seite):
    """Rechteck an einer Achse, ab Austritt aus der bebauten Stadt um ab Meter weiter, Länge l_ entlang, Tiefe t_ quer (14 m vom Straßenrand)."""
    d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    k_ = [i for i, p in enumerate(pts) if not _cityP.contains_point(p)][0]
    p_, u_, v_ = _frame(pts, d_[k_] + ab)
    v_ = np.array([-u_[1], u_[0]]) * seite
    return _rechteck(p_, u_, v_, 0, l_, 14, 14 + t_), (p_, u_, v_)
_wa_aus = np.array([p for p in _dicht(np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float), 5.0) if p[0] < 11000])
WERTSTOFFHOF, (_wp, _wu, _wv) = _vor_rand(_wa_aus, 120.0, 80.0, 70.0, -1)          # Südseite der Westachse, wie der Supermarkt
_oa_aus = _dicht(np.r_[np.asarray(HAUPT["Ostachse (Altstadt – Stadion – Glenhaven)"], float), LANDSTR_O[1:]], 5.0)
_oa_aus = np.array([p for p in _oa_aus if p[0] > 13000])
UMSPANNWERK, (_up, _uu, _uv) = _vor_rand(_oa_aus, 100.0, 120.0, 85.0, 1)           # Seite weg von der Stadt
ANL_STR = [_dicht(np.array([_wp + _wv * 0, _wp + _wv * 14]), 4.0), _dicht(np.array([_up + _uu * 60, _up + _uu * 60 + _uv * 14]), 4.0)]   # Zufahrten von der Achse
KATS_ZENTRUM = _rechteck(_bp, _bu, _bv, 308, 398, 136, 206)                  # Standort des Katastrophen- und Zivilschutzes, östlich des Bauhofs (Entwurf)
HKW_FRAME = (_bp, _bu, _bv)                                    # für die Grundrisse (ST-45)
HEIZKRAFTWERK = _rechteck(_bp, _bu, _bv, -150, -40, 15, 95)                   # zwischen Betriebshöfen und Stadtrand, an der Südostachse (Entwurf, Größe offen)
_na_aus = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 5.0)
WASSERWERK, _ = _vor_rand(_na_aus, 300.0, 80.0, 60.0, 1)
FORSTHAUS, (_fp, _fu, _fv) = _vor_rand(_na_aus, 410.0, 30.0, 25.0, 1)          # Forsthaus der Reviere Stadtwald und Bergwald, Ategnatastraße 22, hinter dem Wasserwerk (Entwurf)
ANL_STR.append(_dicht(np.array([_fp + _fu * 15, _fp + _fu * 15 + _fv * 14]), 4.0))
TIERHEIM, (_tp, _tu, _tv) = _vor_rand(_wa_aus, 260.0, 70.0, 60.0, 1)            # Tierheim an der Nordseite der Westachse, außerhalb der bebauten Stadt (Entwurf, nur Lage)
ANL_STR.append(_dicht(np.array([_tp + _tu * 35, _tp + _tu * 35 + _tv * 14]), 4.0))
print("TIERHEIM", [round(float(x)) for x in TIERHEIM.mean(0)])
# Kläranlage (Entwurf): flussabwärts der Stadt zwischen Südachse und Firwater, im Außengebiet Süd vor der Engstelle; ca. 200 x 150 m (3 ha) für rund 50.000 Einwohnerwerte mit Gästen
_bs_aus = _dicht(np.asarray(HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"], float)[::-1], 5.0)   # Südachse vom Bahnhof nach Süden bis zur Stadtgrenze
_fl_ = _dicht(np.asarray(FLUSS, float), 10.0)
KLAERANLAGE = None; _best = None
_bahn_ = _dicht(np.asarray(BAHN, float), 5.0)
for _ab in np.arange(150.0, 3000.0, 50.0):
    _kp, _ku, _kv = _vor_rand(_bs_aus, _ab, 200.0, 150.0, 1)[1]
    _q = _fl_[np.argmin(np.hypot(*(_fl_ - _kp).T))]
    _sd = 1 if np.dot(_q - _kp, np.array([-_ku[1], _ku[0]])) > 0 else -1
    _r, _fr = _vor_rand(_bs_aus, _ab, 200.0, 150.0, _sd)
    _rd = _dicht(np.r_[_r, _r[:1]], 5.0)
    _dm = min(np.hypot(*(_fl_ - c).T).min() for c in _rd)
    _db = min(np.hypot(*(_bahn_ - c).T).min() for c in _rd)
    _dg = np.hypot(*(_fl_ - _r.mean(0)).T).min()
    if _r[:, 1].max() < B_END[1] - 60 and _dm >= 30.0 and _db >= 25.0 and not any(_cityP.contains_point(c) for c in _r) and (_best is None or _dg < _best[0]):
        _best = (_dg, _r, _fr, _ab, _dm, _db)
if _best is not None:
    _, KLAERANLAGE, (_kp, _ku, _kv), _ab, _dm, _db = _best
assert KLAERANLAGE is not None, "keine Lage für die Kläranlage"
ANL_STR.append(_dicht(np.array([_kp + _ku * 100, _kp + _ku * 100 + _kv * 14]), 4.0))
print("KLAERANLAGE", [round(float(x)) for x in KLAERANLAGE.mean(0)], "ab", _ab, "fluss_m", round(_dm), "bahn_m", round(_db))
ANL_ABST = {nm: round(float(min(np.hypot(*(np.asarray(CITY) - q).T).min() for q in _dicht(np.r_[r_, r_[:1]], 5.0)))) for nm, r_ in (("wertstoffhof", WERTSTOFFHOF), ("umspannwerk", UMSPANNWERK), ("heizkraftwerk", HEIZKRAFTWERK), ("wasserwerk", WASSERWERK))}
w(f'<path d="{poly_d(KATS_ZENTRUM)}" fill="{P["bau"]}" fill-opacity="0.35" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Standort Katastrophen- und Zivilschutz (Schnelleinsatzgruppen), ca. {area(KATS_ZENTRUM):.0f} m² (Entwurf) -->')
_c_ = KATS_ZENTRUM.mean(0); txt(_c_[0], _c_[1] + 6, "Katastrophenschutz", 14, P["schrift"])
w(f'<path d="{poly_d(FORSTHAUS)}" fill="{P["bau"]}" fill-opacity="0.35" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Forsthaus, Ategnatastraße 22, ca. {area(FORSTHAUS):.0f} m² (Entwurf) -->')
_c_ = FORSTHAUS.mean(0); txt(_c_[0], _c_[1] + 6, "Forsthaus", 14, P["schrift"])
print("FORSTHAUS", [round(float(x)) for x in FORSTHAUS.mean(0)])
w('<!-- Stufe d (Entwurf): Umspannwerk an der Ostachse Richtung Glenhaven und Wertstoffhof an der Westachse, beide außerhalb der bebauten Stadt -->')
for l_ in ANL_STR: strasse(l_, 8, P["papier"], kommentar="Zufahrt 8 m")
for nm, poly, lab in (("Wertstoffhof", WERTSTOFFHOF, "Wertstoffhof"), ("Umspannwerk 110/20 kV", UMSPANNWERK, "Umspannwerk"), ("Heizkraftwerk mit Fernwärme (Entwurf)", HEIZKRAFTWERK, "Heizkraftwerk"), ("Wasserwerk (Entwurf)", WASSERWERK, "Wasserwerk"), ("Tierheim (Entwurf)", TIERHEIM, "Tierheim"), ("Kläranlage (Entwurf)", KLAERANLAGE, "Kläranlage")):
    w(f'<path d="{poly_d(poly)}" fill="{P["bau"]}" fill-opacity="{0.0 if lab == "Heizkraftwerk" else 0.35}" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- {nm}, ca. {area(poly):.0f} m² (vorgehaltene Fläche) -->')
    c_ = poly.mean(0); txt(c_[0], c_[1] + 6, lab, 16, P["schrift"])
# ---- Gewerbegebiet an der Isabeaustraße (Themenband Wirtschaft und Handel Kap. 1, 08.12.2026): Außengebiet Ost, Südseite der Isabeaustraße gegenüber den Betriebshöfen,
#      zwischen Anschlussgleis Heizkraftwerk, Linie E und der Grenze zum Außengebiet Süd; rund 40 Betriebe, rund 2.500 Beschäftigte, holzverschalte Hallen ----
GEWERBEGEBIET = np.array([(14380, 12580), (14650, 12545), (14700, 12630), (14760, 12790), (14600, 12790), (14480, 12718), (14380, 12635)], float)
GEWERBE_STR = [_dicht(np.array([(14522, 12530), (14522, 12735)], float), 4.0)]   # Erschließungsstraße 8 m mit Wendeplatz, von der Isabeaustraße über das Anschlussgleis
GEWERBE_BETRIEBE = [
    ("Sägewerk Le Goff", np.array([(14395, 12592), (14505, 12580), (14505, 12665), (14395, 12642)], float)),
    ("Bau Duffy", np.array([(14425, 12672), (14505, 12672), (14505, 12728), (14488, 12728)], float)),
    ("Molkerei der Höfe", np.array([(14540, 12575), (14640, 12562), (14660, 12620), (14540, 12630)], float)),
    ("Getränke Vachon", np.array([(14540, 12640), (14665, 12635), (14685, 12690), (14540, 12690)], float)),
    ("Baustoffe Ryan", np.array([(14540, 12700), (14690, 12700), (14705, 12740), (14540, 12740)], float)),
    ("Autohaus Rioux", np.array([(14565, 12748), (14725, 12748), (14738, 12785), (14598, 12785), (14565, 12765)], float)),
]
w(f'<path d="{poly_d(GEWERBEGEBIET)}" fill="{P["bau"]}" fill-opacity="0.25" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- Gewerbegebiet an der Isabeaustraße, ca. {area(GEWERBEGEBIET):.0f} m², rund 40 Betriebe, rund 2.500 Beschäftigte -->')
for l_ in GEWERBE_STR: strasse(l_, 8, P["papier"], kommentar="Am Sägewerk 8 m (Gewerbegebiet Isabeaustraße)")
txt(14528, 12690, "Am Sägewerk", 10, P["schrift"], italic=True)
w(f'<circle cx="14522" cy="12738" r="12" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Wendeplatz Gewerbegebiet, Durchmesser 24 m -->')
for nm, poly in GEWERBE_BETRIEBE:
    w(f'<path d="{poly_d(poly)}" fill="{P["bau"]}" fill-opacity="0.45" stroke="{P["kontur"]}" stroke-width="1"/><!-- Gewerbegebiet Isabeaustraße: {nm}, ca. {area(poly):.0f} m² -->')
    c_ = poly.mean(0); txt(c_[0], c_[1] + 4, nm, 9, P["schrift"])
_c_ = GEWERBEGEBIET.mean(0); txt(14420, 12770, "Gewerbegebiet Isabeaustraße", 16, P["schrift"], italic=True)
print("GEWERBEGEBIET", round(area(GEWERBEGEBIET)), {n: round(area(q)) for n, q in GEWERBE_BETRIEBE})
# ---- Parkwiesen (temporär) für Stadion und Feste: sonst Mähwiese bzw. Schafweide ----
PARKWIESEN = {"Parkwiese A (Schafweide)": np.array([(14900, 10680), (15140, 10680), (15140, 10880), (14900, 10880)], float),
              "Parkwiese B (Mähwiese)": np.array([(14960, 11200), (15200, 11200), (15200, 11440), (14960, 11440)], float),
              "Parkwiese C (Schafweide, Reserve)": np.array([(14920, 12240), (15160, 12240), (15160, 12440), (14920, 12440)], float)}
for nm, poly in PARKWIESEN.items():
    print("PARKWIESE", nm, round(area(poly)), "umspannwerk_ueberlapp", bool((_poly_m(poly) & _poly_m(UMSPANNWERK)).any()))
    w(f'<path d="{poly_d(poly)}" fill="{P["hgruen"]}" fill-opacity="0.6" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="10 6"/><!-- {nm}, ca. {area(poly):.0f} m², temporär -->')
    c_ = poly.mean(0); txt(c_[0], c_[1] - 6, "Parkwiese " + nm.split()[1], 16, P["schrift"]); txt(c_[0], c_[1] + 14, "(temporär)", 12, P["schrift"])
w('<path d="M 14650 11320 L 14960 11320" fill="none" stroke="#bfb39a" stroke-width="5"/><!-- Wiesenzufahrt zur Parkwiese B von der Maletstraße -->')
# ---- Tankstellen (Entwurf): drei am Stadtrand an den Ausfallstraßen, eine in Neelville an der Bundesstraße, eine kleine auf dem Salzpass ----
from matplotlib.path import Path as _TkP
_city_p = _TkP(CITY)
def _tank_aus(line, w=40, h=30, abst=38, seite=1):
    L_ = _dicht(np.asarray(line, float), 5.0); innen = _city_p.contains_points(L_)
    k = int(np.argmax(~innen[np.argmax(innen):]) + np.argmax(innen)) if innen.any() else 0
    k = max(1, min(len(L_) - 2, k + 6)); t_ = L_[k + 1] - L_[k - 1]; t_ = t_ / np.hypot(*t_); n_ = np.array([-t_[1], t_[0]]) * seite
    c_ = L_[k] + n_ * abst; return rect(c_[0], c_[1], w, h, math.atan2(t_[1], t_[0])), L_[k]
def _tank_bei(line, ziel, w=40, h=30, abst=38, seite=1):
    L_ = _dicht(np.asarray(line, float), 5.0); k = int(np.argmin(np.hypot(*(L_ - np.asarray(ziel)).T))); k = max(1, min(len(L_) - 2, k))
    t_ = L_[k + 1] - L_[k - 1]; t_ = t_ / np.hypot(*t_); n_ = np.array([-t_[1], t_[0]]) * seite
    c_ = L_[k] + n_ * abst; return rect(c_[0], c_[1], w, h, math.atan2(t_[1], t_[0])), L_[k]
_hk = {k_.split(" (")[0]: np.asarray(v_, float) for k_, v_ in HAUPT.items()}
TANKSTELLEN = {}
TANKSTELLEN["Tankstelle Herluinstraße"] = _tank_bei(_hk["Südachse"], (12330, 13750), seite=1)
TANKSTELLEN["Tankstelle Sveinssonstraße"] = _tank_aus(_hk["Westachse"], seite=-1)
TANKSTELLEN["Tankstelle Ategnatastraße"] = _tank_bei(_hk["Nordachse"], (13400, 8450), seite=-1)
TANKSTELLEN["Tankstelle Neelville (Ben Zin)"] = _tank_bei(BUNDESSTR, DORF_V.mean(0), seite=1)
_kp = int(np.argmax(pw_z)); TANKSTELLEN["Tankstelle Salzpass"] = _tank_bei(PASS_W, PASS_W[min(len(PASS_W) - 1, _kp + 3)], w=24, h=16, abst=28, seite=-1)
for nm, (poly, anker) in TANKSTELLEN.items():
    print("TANKSTELLE", nm, [round(float(x)) for x in poly.mean(0)], round(area(poly)), "anker", [round(float(x)) for x in anker], "in_city", bool(_city_p.contains_point(poly.mean(0))))
    w(f'<path d="{poly_d(poly)}" fill="{P["bau"]}" fill-opacity="0.45" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="6 4"/><!-- {nm}, ca. {area(poly):.0f} m² (Entwurf) -->')
    c_ = poly.mean(0); txt(c_[0], c_[1] + 5, "Tankstelle", 12, P["schrift"])
# ---- Lücken (Entwurf): Kita in der Altstadt, Hochbehälter ----
_kpz = [k.mean(0) for k in KLEINPLAETZE]
_kz = max(range(len(_kpz)), key=lambda i: np.hypot(*(_kpz[i] - PLATZ.mean(0))))
_kc = _kpz[_kz]; KITA_ALT = None
_gl = [g for g, _ in GASSEN] + list(ALT_HAUPT.values())
for _r in (34.0, 40.0, 46.0):
    for _t in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        _v = np.array([math.cos(_t), math.sin(_t)]); _u = np.array([-_v[1], _v[0]])
        _p = _kc + _v * _r
        _R = np.array([_p + _u * a_ + _v * b_ for a_, b_ in ((-15, -17), (15, -17), (15, 17), (-15, 17))])
        _sm = [_R[0] + (_R[1] - _R[0]) * x_ + (_R[3] - _R[0]) * y_ for x_ in np.linspace(0, 1, 6) for y_ in np.linspace(0, 1, 6)]
        if all(_altP.contains_point(q) for q in _sm) and min(_dseg_pt(q, g) for q in _sm for g in _gl) > 4.0 \
           and all(_dseg_pt(q, np.r_[k, k[:1]]) > 2 and not _MP(k).contains_point(q) for q in _sm for k in KLEINPLAETZE) \
           and min(_dseg_pt(q, np.r_[PLATZ, PLATZ[:1]]) for q in _sm) > 10:
            KITA_ALT = (_R, _p, _u, _v); break
    if KITA_ALT is not None: break
if KITA_ALT is not None:
    _R, _p, _u, _v = KITA_ALT
    _vh = -_v                                                      # zum Platz hin = Straßenseite
    w(f'<path d="{poly_d(_R)}" fill="{P["papier"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="1" stroke-dasharray="4 3"/><!-- Kita in der Altstadt, Fachwerk, ca. {area(_R):.0f} m², 50–60 Plätze (Entwurf) -->')
    _geb = np.array([_p + _u * a_ + _v * b_ for a_, b_ in ((-13, -15), (13, -15), (13, -1), (-13, -1))])
    _hof = np.array([_p + _u * a_ + _v * b_ for a_, b_ in ((-13, 2), (13, 2), (13, 15), (-13, 15))])
    w(f'<path d="{poly_d(_geb)}" fill="{P["papier"]}" fill-opacity="0.95" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Kita Altstadt: Gebäude -->')
    w(f'<path d="{poly_d(_hof)}" fill="{P["gruen"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Kita Altstadt: grüner Hinterhof -->')
    txt(_p[0], _p[1] + 3, "Kita", 8, P["schrift"])
    EINRICHTUNGEN.append(("Altstadt", "Kita", _R))
else: print("KEIN BAUPLATZ Altstadt Kita")
# Wasserversorgung: Tiefbehälter mit Druckerhöhungsanlage am Wasserwerk; historischer Wasserturm in der Altstadt mitten in einem Block
TIEFBEHAELTER = np.array([WASSERWERK[0] + (WASSERWERK[1] - WASSERWERK[0]) * a_ + (WASSERWERK[3] - WASSERWERK[0]) * b_ for a_, b_ in ((0.08, 0.15), (0.45, 0.15), (0.45, 0.85), (0.08, 0.85))])
w(f'<path d="{poly_d(TIEFBEHAELTER)}" fill="{P["hgruen"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="1"/><!-- Tiefbehälter mit Druckerhöhungsanlage im Wasserwerk (Entwurf) -->')
_sperr_wt = [g for g, _ in GASSEN] + list(ALT_HAUPT.values()) + [np.r_[k, k[:1]] for k in KLEINPLAETZE] + [np.r_[PLATZ, PLATZ[:1]], np.r_[KATH, KATH[:1]], np.r_[RATH, RATH[:1]]]
if KITA_ALT is not None: _sperr_wt.append(np.r_[KITA_ALT[0], KITA_ALT[0][:1]])
if len(UFER) > 2: _sperr_wt.append(UFER)
_sperr_wt.append(_kin)
_bbx = ALTSTADT.min(0), ALTSTADT.max(0); _r2 = 2.0
_gx = np.arange(_bbx[0][0], _bbx[1][0], _r2); _gy = np.arange(_bbx[0][1], _bbx[1][1], _r2)
_GX, _GY = np.meshgrid(_gx, _gy); _GP2 = np.c_[_GX.ravel(), _GY.ravel()]
_inalt = _altP.contains_points(_GP2).reshape(_GX.shape)
_sp = np.zeros(_GX.shape, bool)
for _l in _sperr_wt:
    for _p in _dicht(np.asarray(_l, float), 1.0):
        _i, _j = int((_p[1] - _bbx[0][1]) / _r2), int((_p[0] - _bbx[0][0]) / _r2)
        if 0 <= _i < _sp.shape[0] and 0 <= _j < _sp.shape[1]: _sp[_i, _j] = True
_sp = ndimage.binary_dilation(_sp, iterations=3)
_lbA, _nA = ndimage.label(_inalt & ~_sp)
_rand = ~ndimage.binary_erosion(_inalt, iterations=3)
_bestwt = None
for _k in range(1, _nA + 1):
    _mk = _lbA == _k
    if (_mk & _rand).any(): continue                                  # Block berührt die Mauer: kein Straßenviereck
    _dt = ndimage.distance_transform_edt(_mk) * _r2
    _ix = np.unravel_index(np.argmax(_dt), _dt.shape)
    if _bestwt is None or _dt[_ix] > _bestwt[0]: _bestwt = (float(_dt[_ix]), np.array([_GX[_ix], _GY[_ix]]))
WASSERTURM = _bestwt[1]; WT_FREI = float(_bestwt[0])
_tt = np.linspace(0, 2 * np.pi, 32, endpoint=False)
WT_GRUNDSTUECK = np.c_[WASSERTURM[0] + 17 * np.cos(_tt), WASSERTURM[1] + 17 * np.sin(_tt)]
WT_TURM = np.c_[WASSERTURM[0] + 9 * np.cos(_tt), WASSERTURM[1] + 9 * np.sin(_tt)]
# Wasserturm: Grundriss bei ST-11 (Entwurf)
txt(WASSERTURM[0], WASSERTURM[1] - 22, "Wasserturm", 9, P["schrift"])
EINRICHTUNGEN += [("Altstadt", "Wasserturm", WT_GRUNDSTUECK)]
HB_HOEHE = float(hs[int(WASSERTURM[1] / G), int(WASSERTURM[0] / G)]); _hb = WASSERTURM; _wc = WASSERTURM
# ---- Stufe e (Entwurf): Häuser der Altstadt — vorerst nur die Fläche, die jedes Haus einnimmt ----
# Haustypen (Breite min–max, Tiefe min–max in m) nach Stadtband, Altstadt, „Bebauung in der Karte“
HAUSTYP = {
    "platz": (8.0, 14.0, 14.0, 18.0, "Hauptplatz (Weserrenaissance / neoflämische Renaissance)"),
    "edinburgh": (7.0, 10.0, 12.0, 16.0, "Salz- und Untertorstraße (Edinburgh)"),
    "neoflaemisch": (7.0, 10.0, 14.0, 16.0, "Diviciacosstraße (neoflämische Renaissance)"),
    "amerikanisch": (7.5, 15.0, 20.0, 25.0, "Pilgerstraße (amerikanische Kleinstadt)"),
    "ufer": (5.0, 7.0, 10.0, 14.0, "Uferstraße und Kanal (schmale Häuser am Wasser)"),
    "gasse": (6.0, 9.0, 9.0, 12.0, "Gassen (Fachwerk)"),
}
_rh = np.random.default_rng(20261116)
_AR = 1.0                                                          # Rechenraster 1 m
_ab0 = ALTSTADT.min(0) - 5; _ab1 = ALTSTADT.max(0) + 5
_ax_ = np.arange(_ab0[0], _ab1[0], _AR); _ay_ = np.arange(_ab0[1], _ab1[1], _AR)
_AGX, _AGY = np.meshgrid(_ax_, _ay_)
_ainside = _altP.contains_points(np.c_[_AGX.ravel(), _AGY.ravel()]).reshape(_AGX.shape)
def _aras(line, halb):
    """Linie mit halber Breite halb in das 1-m-Raster"""
    m = np.zeros(_AGX.shape, bool)
    for p in _dicht(np.asarray(line, float), 0.5):
        i, j = int(round((p[1] - _ab0[1]) / _AR)), int(round((p[0] - _ab0[0]) / _AR))
        if 0 <= i < m.shape[0] and 0 <= j < m.shape[1]: m[i, j] = True
    return ndimage.distance_transform_edt(~m) * _AR <= halb if halb > 0 else m
def _apoly(poly):
    return _MP(poly).contains_points(np.c_[_AGX.ravel(), _AGY.ravel()]).reshape(_AGX.shape)
_belegt = ~_ainside | _aras(np.r_[ALTSTADT, ALTSTADT[:1]], 2.0)    # außerhalb und Stadtmauer
for g, b in GASSEN: _belegt |= _aras(g, b / 2)
for h_ in ALT_HAUPT.values(): _belegt |= _aras(h_, 6.0)
if len(UFER) > 2: _belegt |= _aras(UFER, 3.0)
_belegt |= _aras(KANAL, 4.5)
for poly in [PLATZ, RATH] + list(KLEINPLAETZE) + list(KATH_TEILE.values()): _belegt |= _apoly(poly)
_KATH_M = np.zeros_like(_belegt)
for poly in KATH_TEILE.values(): _KATH_M |= _apoly(poly)
if KITA_ALT is not None: _belegt |= _apoly(KITA_ALT[0])
_belegt |= _apoly(WT_GRUNDSTUECK)
# Mehr Freiraum (Entwurf): weitere kleine Plätze an Gassenkreuzungen, öffentliche Gärten, Spielplätze und kleine Höfe im Inneren der Blöcke
_rf = np.random.default_rng(20261117)
_alle_pl = [k.mean(0) for k in KLEINPLAETZE] + [PLATZ.mean(0)]
PLAETZE_NEU = []
for c in sorted(_kand2, key=lambda c: -min(np.hypot(*(c - d)) for d in _alle_pl)):
    if min(np.hypot(*(c - d)) for d in _alle_pl) < 140: continue
    if min(_dseg_pt(c, h_) for h_ in ALT_HAUPT.values()) < 45 or _dseg_pt(c, KANAL) < 40: continue
    if KITA_ALT is not None and np.hypot(*(c - KITA_ALT[1])) < 60: continue
    if np.hypot(*(c - WASSERTURM)) < 60: continue
    PLAETZE_NEU.append(blob(c[0], c[1], _rf.uniform(13, 19), _rf.uniform(10, 14), rot=_rf.uniform(0, 3), rough=0.12, n=18, seed=200 + len(PLAETZE_NEU))); _alle_pl.append(c)
    if len(PLAETZE_NEU) == 8: break
PLAETZE_NEU = [p_ for p_ in PLAETZE_NEU if not any(_apoly(p_)[_apoly(k_)].any() for k_ in []) and min(np.hypot(*(p_ - KATH_VIERUNG).T)) > 55]   # kein Platz auf dem Grund der Kathedrale
for poly in PLAETZE_NEU: _belegt |= _apoly(poly)
# Raum um die Kathedrale nur für die Kathedrale; im Block hinter dem Chor ein größerer Garten (Entwurf)
def _amask_umriss(m):
    fig = plt.figure(); cs_ = plt.contour(_ax_, _ay_, ndimage.binary_opening(m, iterations=1).astype(float), [0.5]); plt.close(fig)
    return [sg for sg in cs_.allsegs[0] if len(sg) > 8]
_G_AUF = _aras(GASSE_AUF, 2.5) if GASSE_AUF is not None else np.zeros_like(_belegt)
_lb0, _ = ndimage.label(~_belegt | _KATH_M | _G_AUF)
def _blk(pt):
    i, j = int(round((pt[1] - _ab0[1]) / _AR)), int(round((pt[0] - _ab0[0]) / _AR)); return _lb0 == _lb0[i, j]
_kges = _blk(KATH_KUPPEL) & ~_KATH_M
KATH_GARTEN = _kges & (_AGX >= 12147.0) & (_AGY <= 10764.0) & ~ndimage.binary_dilation(_KATH_M, iterations=6)
KATH_BEZIRK = _kges & ~KATH_GARTEN & ~((_AGX >= 12147.0) & (_AGY > 10764.0))
_belegt |= KATH_BEZIRK | KATH_GARTEN
_lbB, _nB = ndimage.label(~_belegt)
_dtB, _idxB = ndimage.distance_transform_edt(~_belegt, return_indices=True)
_kand_f = []
for k in range(1, _nB + 1):
    mk = _lbB == k
    if mk.sum() < 2500: continue
    dk = np.where(mk, _dtB, 0); ix = np.unravel_index(np.argmax(dk), dk.shape)
    _kand_f.append((float(dk[ix]) * _AR, np.array([_AGX[ix], _AGY[ix]]), ix))
_kand_f.sort(key=lambda x: -x[0])
FREIRAUM = []                                                       # (Fläche, Art, Zugang)
_fz = [WASSERTURM] + ([KITA_ALT[1]] if KITA_ALT is not None else [])
for art, anzahl, rmax, abst in (("Öffentlicher Garten", 4, 30.0, 220.0), ("Spielplatz", 6, 15.0, 160.0), ("Kleiner Hof", 10, 12.0, 110.0)):
    n_ = 0
    for dmax, c, ix in _kand_f:
        r = min(dmax - 14.0, rmax)                                  # ringsum bleibt Platz für die Häuser an der Straße
        if r < 8.0 or min(np.hypot(*(c - z)) for z in _fz) < abst: continue
        poly = blob(c[0], c[1], r, r * _rf.uniform(0.7, 0.95), rot=_rf.uniform(0, 3), rough=0.08, n=24, seed=300 + len(FREIRAUM))
        q = np.array([_AGX[tuple(_idxB[:, ix[0], ix[1]])], _AGY[tuple(_idxB[:, ix[0], ix[1]])]])   # nächster Punkt im Straßenraum
        zug = np.array([c, q])
        FREIRAUM.append((poly, art, zug)); _fz.append(c); n_ += 1
        _belegt |= _apoly(poly) | _aras(zug, 1.5)
        if n_ == anzahl: break
def _frei(R, schrumpf=0.3):
    """Rechteck R (4 Ecken) frei? Prüfpunkte im Abstand von rund 1 m, leicht nach innen versetzt"""
    a, b, d = R[0], R[1] - R[0], R[3] - R[0]
    lb, ld = np.hypot(*b), np.hypot(*d)
    if lb < 1 or ld < 1: return False
    us = np.linspace(schrumpf / lb, 1 - schrumpf / lb, max(2, int(lb) + 1)); vs = np.linspace(schrumpf / ld, 1 - schrumpf / ld, max(2, int(ld) + 1))
    P_ = a + us[:, None, None] * b + vs[None, :, None] * d
    i = np.round((P_[..., 1] - _ab0[1]) / _AR).astype(int); j = np.round((P_[..., 0] - _ab0[0]) / _AR).astype(int)
    if (i < 0).any() or (j < 0).any() or (i >= _belegt.shape[0]).any() or (j >= _belegt.shape[1]).any(): return False
    return not _belegt[i, j].any()
def _belege(R):
    i0, j0 = np.floor((R.min(0) - _ab0) / _AR).astype(int) - 1; i1, j1 = np.ceil((R.max(0) - _ab0) / _AR).astype(int) + 2
    sub = np.c_[_AGX[j0:j1, i0:i1].ravel(), _AGY[j0:j1, i0:i1].ravel()]
    _belegt[j0:j1, i0:i1] |= _MP(R).contains_points(sub).reshape(_AGX[j0:j1, i0:i1].shape)
def _front(line, off, innen=None):
    """Baulinie: Linie seitlich um off versetzt; Seite +1/-1; Normale zeigt vom Straßenraum weg"""
    d_ = _dicht(np.asarray(line, float), 0.5)
    if len(d_) < 3: return []
    t_ = np.gradient(d_, axis=0); t_ /= np.maximum(np.hypot(*t_.T), 1e-9)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]
    out = []
    for sg in ((1, -1) if innen is None else (innen,)):
        out.append((d_ + n_ * off * sg, n_ * sg))
    return out
HAEUSER = []                                                       # (Rechteck, Typ)
def _reihe(pts, nrm, typ, closes=False):
    wmin, wmax, dmin, dmax, _ = HAUSTYP[typ]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    pos, k = 0.0, 0
    while pos < s[-1] - wmin:
        w0 = float(_rh.uniform(wmin, wmax)); d_ = float(_rh.uniform(dmin, dmax))
        ok = None
        for w_ in (w0, wmin, max(wmin * 0.75, 4.5)):                  # schmaler, damit die Reihe geschlossen bleibt
            e_ = min(pos + w_, s[-1])
            p0 = np.array([np.interp(pos, s, pts[:, 0]), np.interp(pos, s, pts[:, 1])]); p1 = np.array([np.interp(e_, s, pts[:, 0]), np.interp(e_, s, pts[:, 1])])
            if np.hypot(*(p1 - p0)) < 4.0: continue
            i0 = int(np.searchsorted(s, (pos + e_) / 2)); n = nrm[min(i0, len(nrm) - 1)]
            t = (p1 - p0) / np.hypot(*(p1 - p0)); nn = np.array([-t[1], t[0]])
            if np.dot(nn, n) < 0: nn = -nn
            for dd in (d_, d_ * 0.8, max(dmin * 0.6, 6.0)):
                R = np.array([p0, p1, p1 + nn * dd, p0 + nn * dd])
                if _frei(R): ok = R; break
            if ok is not None: break
        if ok is None: pos += 0.5; continue
        HAEUSER.append((ok, typ)); _belege(ok); k += 1
        pos = e_ + (2.0 if closes and k % 4 == 0 else 0.0)   # Closes: schmale Durchgänge in die Höfe
# 1 Einrichtungen der Altstadt zuerst
ALT_EINR = []
def _einr_an(fronten, ziel, w_, d_, art):
    best = None
    for pts, nrm in fronten:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        for pos in np.arange(0, max(s[-1] - w_, 0), 1.0):
            if np.hypot(np.interp(pos, s, pts[:, 0]) - ziel[0], np.interp(pos, s, pts[:, 1]) - ziel[1]) > 90: continue
            p0 = np.array([np.interp(pos, s, pts[:, 0]), np.interp(pos, s, pts[:, 1])]); p1 = np.array([np.interp(pos + w_, s, pts[:, 0]), np.interp(pos + w_, s, pts[:, 1])])
            dist = np.hypot(*((p0 + p1) / 2 - ziel))
            if best is not None and dist >= best[0]: continue
            t = (p1 - p0) / max(np.hypot(*(p1 - p0)), 1e-9); nn = np.array([-t[1], t[0]])
            i0 = int(np.searchsorted(s, pos + w_ / 2)); n = nrm[min(i0, len(nrm) - 1)]
            if np.dot(nn, n) < 0: nn = -nn
            R = np.array([p0, p1, p1 + nn * d_, p0 + nn * d_])
            if _frei(R): best = (dist, R)
    if best is None: print("KEIN BAUPLATZ Altstadt (Versuch)", art); return
    ALT_EINR.append((best[1], art)); _belege(best[1])
_parc = PLATZ[PLATZ[:, 0] < X0 - 1]
_pf = []
for pts, nrm in _front(_parc, 0.5):
    if np.mean(np.hypot(*(pts - PLATZ.mean(0)).T)) > np.mean(np.hypot(*(_parc - PLATZ.mean(0)).T)): _pf.append((pts, nrm))
_einr_an(_pf, arcpt(72, 6), 20.0, 15.0, "Bürgerbüro")
_einr_an(_pf, arcpt(20, 6), 15.0, 12.0, "Tourist-Information")
_n_einr = len(ALT_EINR); _einr_an(_pf, arcpt(-22, 6), 20.0, 12.0, "Post")
if len(ALT_EINR) == _n_einr:                                       # am Westbogen kein Platz: an der Salzstraße gleich am Platz
    _einr_an(_front(ALT_HAUPT["Salzstraße (Westtor – Platz Westscheitel)"], 6.5), arcpt(0, 40), 20.0, 14.0, "Post")
_kpf = sorted([i for i in range(len(KLEINPLAETZE)) if i != _kz], key=lambda i: -np.hypot(*(_kpz[i] - PLATZ.mean(0))))[:3]
for i, (art, w_, d_) in zip(_kpf, (("Bibliothek", 24.0, 20.0), ("Musikschule", 20.0, 16.0), ("Volkshochschule", 22.0, 16.0))):
    kp = KLEINPLAETZE[i]; c = kp.mean(0); ring = np.r_[kp, kp[:1]]
    fr = [(p, n) for p, n in _front(ring, 0.5) if np.mean(np.hypot(*(p - c).T)) > np.mean(np.hypot(*(kp - c).T))]
    for g, b in GASSEN:
        if _dseg_pt(c, g) < 60: fr += _front(g, b / 2 + 0.3)
    _einr_an(fr, c, w_, d_, art)
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Altstadt — Bauplätze nach dem Gebäudeführer, vor den Häuserreihen ----
def _rahmen(R):
    """Rechteck R = [p0, p1, p1 + n d, p0 + n d]: Ursprung p0, Achse u entlang der Front, Achse v in die Tiefe"""
    e_u = (R[1] - R[0]) / np.hypot(*(R[1] - R[0])); e_v = (R[3] - R[0]) / np.hypot(*(R[3] - R[0]))
    return R[0].astype(float), e_u, e_v
def _lok(fr, u0, u1, v0, v1):
    o, e_u, e_v = fr
    return np.array([o + e_u * u0 + e_v * v0, o + e_u * u1 + e_v * v0, o + e_u * u1 + e_v * v1, o + e_u * u0 + e_v * v1])
def _lokpt(fr, u, v):
    o, e_u, e_v = fr; return o + e_u * u + e_v * v
def _kreis(c, r, n=24):
    t_ = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.c_[c[0] + r * np.cos(t_), c[1] + r * np.sin(t_)]
def _achteck(c, r):
    return _kreis(c, r / math.cos(math.pi / 8), 8)
_E = {a: R for R, a in ALT_EINR}
# Rathaus (ST-08): Vorfeld 8 m vor der Front, Ratshof dahinter bis zur nächsten Gasse
FR_RATH = _rahmen(RATH)
_belegt |= _apoly(_lok(FR_RATH, 0, 55, -20, 0)) | _apoly(_lok(FR_RATH, 0, 55, 30, 59))
# Bürgerbüro (ST-14): Eckhaus 20 x 15 m zwischen Rathaus und Untertorstraße, Schmalseite an der Untertorstraße, Gasse zum Rathaus ca. 2,5 m
_NS_ = _dicht(np.asarray(ALT_HAUPT["Untertorstraße (Nordtor – Platz Nordecke)"], float), 0.5)
_RR_ = _dicht(np.r_[RATH, RATH[:1]], 0.25)
def _dm(q, L): return float(np.min(np.hypot(*(L - q).T)))
_bb = None
for pts, nrm in _pf:
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    for pos in np.arange(0, s[-1] - 20, 0.25):
        a = np.array([np.interp(pos, s, pts[:, 0]), np.interp(pos, s, pts[:, 1])]); b = np.array([np.interp(pos + 20, s, pts[:, 0]), np.interp(pos + 20, s, pts[:, 1])])
        t = (b - a) / np.hypot(*(b - a)); nn = np.array([-t[1], t[0]]); n = nrm[min(int(np.searchsorted(s, pos + 10)), len(nrm) - 1)]
        if nn @ n < 0: nn = -nn
        b = a + t * 20; R = np.array([a, b, b + nn * 15, a + nn * 15]); rand = _dicht(np.r_[R, R[:1]], 0.5)
        ds = min(_dm(q, _NS_) for q in rand); gp = min(_dm(q, _RR_) for q in rand)
        if ds >= 6.3 and gp >= 2.0 and not _MP(RATH).contains_points(R).any() and (_bb is None or ds < _bb[0]): _bb = (ds, gp, R)
BB_GASSE = _bb[1]
ALT_EINR = [(_bb[2] if a == "Bürgerbüro" else R, a) for R, a in ALT_EINR]
# Bibliothek (ST-17): Giebel 20 m zum Platz, 24 m tief, Vorfeld ca. 4 m, Treppenturm 6 x 6 m mittig an der Hofseite
_kp = KLEINPLAETZE[_kpf[0]]; _kc = _kp.mean(0); _ring = np.r_[_kp, _kp[:1]]
_alt_bib = [R for R, a in ALT_EINR if a == "Bibliothek"][0]
ALT_EINR = [(R, a) for R, a in ALT_EINR if a != "Bibliothek"]
_i0, _j0 = np.floor((_alt_bib.min(0) - _ab0) / _AR).astype(int) - 1; _i1, _j1 = np.ceil((_alt_bib.max(0) - _ab0) / _AR).astype(int) + 2
_sub = np.c_[_AGX[_j0:_j1, _i0:_i1].ravel(), _AGY[_j0:_j1, _i0:_i1].ravel()]
_belegt[_j0:_j1, _i0:_i1] &= ~_MP(_alt_bib).contains_points(_sub).reshape(_AGX[_j0:_j1, _i0:_i1].shape)   # alten Bauplatz freigeben
_bib = None
for pts, nrm in [(p, n) for p, n in _front(_ring, 4.5) if np.mean(np.hypot(*(p - _kc).T)) > np.mean(np.hypot(*(_kp - _kc).T))]:
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    for pos in np.arange(0, max(s[-1] - 20, 0), 0.5):
        a = np.array([np.interp(pos, s, pts[:, 0]), np.interp(pos, s, pts[:, 1])]); b = np.array([np.interp(pos + 20, s, pts[:, 0]), np.interp(pos + 20, s, pts[:, 1])])
        t = (b - a) / np.hypot(*(b - a)); nn = np.array([-t[1], t[0]]); n = nrm[min(int(np.searchsorted(s, pos + 10)), len(nrm) - 1)]
        if nn @ n < 0: nn = -nn
        b = a + t * 20; R = np.array([a, b, b + nn * 24, a + nn * 24]); fr = _rahmen(R)
        sw = -nn @ np.array([-0.7071, 0.7071])                        # Giebel möglichst nach Südwesten
        hof = 0 if (-fr[1]) @ np.array([-0.7071, -0.7071]) > fr[1] @ np.array([-0.7071, -0.7071]) else 20   # Hofseite nach Nordwesten
        turm = _lok(fr, -6, 0, 9, 15) if hof == 0 else _lok(fr, 20, 26, 9, 15)
        if _frei(R) and _frei(turm) and _frei(_lok(fr, 0, 20, -4, 0)) and (_bib is None or sw > _bib[0]): _bib = (sw, R, turm, hof)
FR_BIB = _rahmen(_bib[1]); BIB_TURM = _bib[2]; BIB_HOF = _bib[3]
ALT_EINR.append((_bib[1], "Bibliothek"))
for R_ in (_bib[1], BIB_TURM, _lok(FR_BIB, 0, 20, -4, 0)): _belege(R_)
# Post (ST-16): runder Treppenturm, Durchmesser 4,5 m, mittig an der Rückseite
FR_POST = _rahmen([R for R, a in ALT_EINR if a == "Post"][0])
POST_TURM = _kreis(_lokpt(FR_POST, 10, 14 + 1.6), 2.25)
_belege(np.array([POST_TURM.min(0), [POST_TURM[:, 0].max(), POST_TURM[:, 1].min()], POST_TURM.max(0), [POST_TURM[:, 0].min(), POST_TURM[:, 1].max()]]))
# Volkshochschule (ST-19): achteckiger Treppenturm hinten, Durchmesser ca. 4,5 m (Entwurf)
FR_VHS = _rahmen([R for R, a in ALT_EINR if a == "Volkshochschule"][0])
VHS_TURM = _achteck(_lokpt(FR_VHS, 11, 16 + 1.8), 2.25)
_belege(_lok(FR_VHS, 8.5, 13.5, 16, 20.5))
# Wasserturm (ST-11): Torweg 3 m von der nächsten Gasse auf den Hof, unter dem Obergeschoss eines Fachwerkhauses
_wq = None
for g, b in GASSEN:
    for q in _dicht(np.asarray(g, float), 1.0):
        dd = np.hypot(*(q - WASSERTURM)) - 17 - b / 2
        if _wq is None or dd < _wq[0]: _wq = (dd, q, b)
_wr = (_wq[1] - WASSERTURM) / np.hypot(*(_wq[1] - WASSERTURM))
WT_TORWEG = np.array([WASSERTURM + _wr * 16.5 + np.array([-_wr[1], _wr[0]]) * 1.5, _wq[1] - _wr * (_wq[2] / 2 - 0.3) + np.array([-_wr[1], _wr[0]]) * 1.5,
                      _wq[1] - _wr * (_wq[2] / 2 - 0.3) - np.array([-_wr[1], _wr[0]]) * 1.5, WASSERTURM + _wr * 16.5 - np.array([-_wr[1], _wr[0]]) * 1.5])
_belege(WT_TORWEG)
# Musikschule (ST-18) und Volkshochschule (ST-19): traufständig an der Platzkante, Front zum Platz
def _freigeben(R):
    i0, j0 = np.floor((R.min(0) - _ab0) / _AR).astype(int) - 1; i1, j1 = np.ceil((R.max(0) - _ab0) / _AR).astype(int) + 2
    sub = np.c_[_AGX[j0:j1, i0:i1].ravel(), _AGY[j0:j1, i0:i1].ravel()]
    _belegt[j0:j1, i0:i1] &= ~_MP(R).contains_points(sub).reshape(_AGX[j0:j1, i0:i1].shape)
VORFELDER = {}
def _platzbau(art, kp, w_, d_, extra=None):
    """gerade Front als Tangente an den runden Platz, Front zum Platz; der Zwickel zwischen Front und Platzkante wird Vorfeld"""
    alt = [R for R, a in ALT_EINR if a == art][0]; _freigeben(alt)
    c = kp.mean(0); best = None
    for th_ in np.radians(np.arange(0, 360, 2.0)):
        e = np.array([math.cos(th_), math.sin(th_)]); t = np.array([-e[1], e[0]])
        h = float(np.max((kp - c) @ e))
        for dl in np.arange(0.5, 5.0, 0.5):
            m = c + e * (h + dl); R = np.array([m - t * w_ / 2, m + t * w_ / 2, m + t * w_ / 2 + e * d_, m - t * w_ / 2 + e * d_])
            if _frei(R) and (extra is None or _frei(extra(_rahmen(R)))):
                sc = dl * 10 + np.hypot(*(R.mean(0) - alt.mean(0)))
                if best is None or sc < best[0]: best = (sc, R, m, e, t)
                break
    if best is None: print("KEIN PLATZ an der Platzkante", art); _belege(alt); return alt
    _, R, m, e, t = best
    rp = kp[np.abs((kp - m) @ t) < w_ / 2]; rp = rp[np.argsort(-((rp - m) @ t))]
    vf = np.r_[[R[0], R[1]], rp] if len(rp) else np.array([R[0], R[1], m])
    VORFELDER[art] = vf
    _belege(R); ALT_EINR[:] = [(R if a == art else R0, a) for R0, a in ALT_EINR]; return R
_platzbau("Musikschule", KLEINPLAETZE[_kpf[1]], 20.0, 16.0)
_vhs_alt_turm = True
_freigeben(_lok(FR_VHS, 8.5, 13.5, 16, 20.5))
_R_vhs = _platzbau("Volkshochschule", KLEINPLAETZE[_kpf[2]], 22.0, 16.0, extra=lambda fr: _lok(fr, 8.5, 13.5, 16, 20.5))
# ST-54 Roter Turm: frei stehender romanischer Hausturm 9 x 9 m auf dem größten freien kleinen Platz; Portal nach Süden, Apsiserker nach Osten
_ti = max([i for i in range(len(KLEINPLAETZE)) if i != _kz and i not in _kpf], key=lambda i: area(KLEINPLAETZE[i]))
_tc = KLEINPLAETZE[_ti].mean(0)
TURM_ROM = np.array([_tc + (-4.5, -4.5), _tc + (4.5, -4.5), _tc + (4.5, 4.5), _tc + (-4.5, 4.5)])
w(f'<path d="{poly_d(TURM_ROM)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="1.6"/><!-- ST-54 Roter Turm 9 x 9 m, Rautenhelm über vier Giebeln ca. 41 m -->')
_ter = np.array([_tc + (4.5, -1.7)] + [_tc + (4.5 + 1.7 * np.sin(t_), -1.7 * np.cos(t_)) for t_ in np.linspace(0, np.pi, 11)[1:]])
w(f'<path d="{poly_d(_ter)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- ST-54 Apsiserker der Hauskapelle nach Osten, Halbmesser 1,7 m, im 2. Obergeschoss -->')
w(f'<path d="{poly_d(np.array([_tc + (-1.8, 4.5), _tc + (1.8, 4.5), _tc + (1.8, 5.7), _tc + (-1.8, 5.7)]))}" fill="{P["kontur"]}" fill-opacity="0.35" stroke="none"/><!-- ST-54 zwei Stufen vor dem Portal nach Süden -->')
txt(_tc[0], _tc[1] - 7, "Roter Turm", 9, P["schrift"])
print("TURM_ROM", json.dumps(dict(platz=_ti + 1, platz_m2=round(area(KLEINPLAETZE[_ti])), abstand_min=round(float(min(np.hypot(*(KLEINPLAETZE[_ti] - _tc).T))) - 4.5, 1))))
FR_VHS = _rahmen(_R_vhs); VHS_TURM = _achteck(_lokpt(FR_VHS, 11, 16 + 1.8), 2.25); _belege(_lok(FR_VHS, 8.5, 13.5, 16, 20.5))
# Stadtmauer (ST-10): Torburgen 22 x 22 m, der Torturm 12 m innerhalb der Mauer über der Straße — Platz vor den ersten Häusern
def _schnitt(line, other):
    """echte Schnittpunkte zweier Linienzüge"""
    line = np.asarray(line, float); other = np.asarray(other, float); res = []
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        for j in range(len(other) - 1):
            c, d = other[j], other[j + 1]; r_, s_ = b - a, d - c; den = r_[0] * s_[1] - r_[1] * s_[0]
            if abs(den) < 1e-12: continue
            t1 = ((c - a)[0] * s_[1] - (c - a)[1] * s_[0]) / den; t2 = ((c - a)[0] * r_[1] - (c - a)[1] * r_[0]) / den
            if 0 <= t1 <= 1 and 0 <= t2 <= 1: res.append(a + t1 * r_)
    return res
TORBURGEN = []
_ring_m = np.r_[ALTSTADT, ALTSTADT[:1]]
for nm, h_ in ALT_HAUPT.items():
    for q in _schnitt(h_, _ring_m):
        A = _dicht(np.asarray(h_, float), 0.5); j = int(np.argmin(np.hypot(*(A - q).T)))
        t_ = A[min(j + 6, len(A) - 1)] - A[max(j - 6, 0)]; t_ /= np.hypot(*t_)
        u_ = t_ if not _altP.contains_point(q + t_ * 5) else -t_; v_ = np.array([-u_[1], u_[0]])
        TORBURGEN.append((q, u_, v_, nm.split("(")[0].strip().replace("straße", "tor")))
        _belege(np.array([q + u_ * -13 + v_ * -11.5, q + u_ * 1 + v_ * -11.5, q + u_ * 1 + v_ * 11.5, q + u_ * -13 + v_ * 11.5]))
# 2 Häuserreihen: Hauptplatz, Hauptstraßen, Wasser, kleine Plätze, Gassen
for pts, nrm in _pf: _reihe(pts, nrm, "platz")
for nm, h_ in ALT_HAUPT.items():
    typ = "edinburgh" if nm.startswith(("Salzstraße", "Untertorstraße")) else ("neoflaemisch" if nm.startswith("Diviciacosstraße") else "amerikanisch")
    for pts, nrm in _front(h_, 6.5): _reihe(pts, nrm, typ, closes=(typ == "edinburgh"))
if len(UFER) > 2:
    for pts, nrm in _front(UFER, 3.5): _reihe(pts, nrm, "ufer")
for pts, nrm in _front(_kin, 5.0): _reihe(pts, nrm, "ufer")
for kp in list(KLEINPLAETZE) + PLAETZE_NEU:
    c = kp.mean(0)
    for pts, nrm in _front(np.r_[kp, kp[:1]], 0.5):
        if np.mean(np.hypot(*(pts - c).T)) > np.mean(np.hypot(*(kp - c).T)): _reihe(pts, nrm, "gasse")
for g, b in sorted(GASSEN, key=lambda gb: -gb[1]):
    for pts, nrm in _front(g, b / 2 + 0.3): _reihe(pts, nrm, "gasse")
_hfarbe = {"platz": "#b98a5a", "edinburgh": "#8a8378", "neoflaemisch": "#b06a4a", "amerikanisch": "#c9a66b", "ufer": "#9c7b5c", "gasse": "#a8744f"}
w('<!-- Stufe e (Entwurf): Häuser der Altstadt, je Haus nur die Grundfläche -->')
for typ in HAUSTYP:
    d_all = " ".join(poly_d(R) for R, t_ in HAEUSER if t_ == typ)
    if d_all: w(f'<path d="{d_all}" fill="{_hfarbe[typ]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- Häuser: {HAUSTYP[typ][4]}, {sum(1 for _, t_ in HAEUSER if t_ == typ)} Häuser (Entwurf) -->')
_kbz = " ".join(poly_d(sg[::2]) for sg in _amask_umriss(KATH_BEZIRK))        # Umriss mit Löchern: gerade-ungerade-Regel, damit die Kathedrale frei bleibt
if _kbz: w(f'<path d="{_kbz}" fill="{P["hgruen"]}" fill-opacity="0.45" fill-rule="evenodd" stroke="none"/><!-- Raum um die Kathedrale, nur für die Kathedrale, ca. {KATH_BEZIRK.sum() * _AR ** 2:.0f} m² (Entwurf) -->')
for sg in _amask_umriss(KATH_GARTEN):
    w(f'<path d="{poly_d(sg[::2])}" fill="{P["gruen"]}" fill-opacity="0.6" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Gartenanlage hinter dem Chor der Kathedrale, ca. {KATH_GARTEN.sum() * _AR ** 2:.0f} m² (Entwurf) -->')
if KATH_GARTEN.any():
    _gc2 = np.array([_AGX[KATH_GARTEN].mean(), _AGY[KATH_GARTEN].mean()])
    _lp = (_AGY < YC - 20) & KATH_GARTEN; _lx, _ly = (_AGX[_lp].mean(), _AGY[_lp].mean() - 6) if _lp.any() else tuple(_gc2)
    txt(_lx, _ly, "Garten an der Kathedrale", 6, P["schrift"])
    # Paradiesgarten (Entwurf): Laubengang an der Mauer, Wegekreuz mit Brunnen, Pavillon
    for sg in _amask_umriss(ndimage.binary_erosion(KATH_GARTEN, iterations=3)):
        w(f'<path d="{poly_d(sg[::2])}" fill="none" stroke="#8a6a3a" stroke-width="2.5" stroke-dasharray="1.5 1"/><!-- Laubengang aus Holz mit Wein, Rosen und Geißblatt an der Gartenmauer (Entwurf) -->')
    _gy = YC                                                       # Achsweg in der Achse der Kathedrale vom Chor nach Osten
    _row = KATH_GARTEN & (np.abs(_AGY - _gy) < 0.6)
    _dk = ndimage.distance_transform_edt(~_KATH_M) * _AR             # Abstand zur Kathedrale
    _dmed = float(np.median(_dk[KATH_GARTEN]))
    _x0g, _y0g = _AGX[0, 0], _AGY[0, 0]; _hv = []
    for _Rh, _th in HAEUSER:
        for _q in _Rh:
            _i, _j = int(round((_q[1] - _y0g) / _AR)), int(round((_q[0] - _x0g) / _AR))
            if 0 <= _i < _dk.shape[0] and 0 <= _j < _dk.shape[1]: _hv.append(_dk[_i, _j])
    print("KATH_ABSTAND_HAEUSER", round(min(_hv), 2) if _hv else None)
    _do = ndimage.distance_transform_edt(KATH_GARTEN) * _AR          # Abstand zum Gartenrand
    from skimage.morphology import skeletonize
    _sk = skeletonize(ndimage.binary_opening(KATH_GARTEN, iterations=3)) & (_do > 7)    # Mittellinie des Halbrunds, ohne Ausläufer
    _lab, _n = ndimage.label(_sk, structure=np.ones((3, 3)))
    if _n > 1: _sk = _lab == (np.argmax(np.bincount(_lab.ravel())[1:]) + 1)
    _band = ndimage.binary_dilation(_sk, iterations=1) & KATH_GARTEN
    for sg in _amask_umriss(_band):
        w(f'<path d="{poly_d(sg[::2])}" fill="{P["papier"]}" stroke="none"/><!-- Bogenweg aus Kies, 3 m, mit Buchs gesäumt, im Halbrund um den Chor (Entwurf) -->')
    if _row.any():
        _x1, _x2 = _AGX[_row].min(), _AGX[_row].max() - 3
        w(f'<path d="M{_x1:.1f},{_gy:.1f} L{_x2:.1f},{_gy:.1f}" fill="none" stroke="{P["papier"]}" stroke-width="3"/><!-- Achsweg aus Kies, 3 m, vom Chor nach Osten (Entwurf) -->')
    _bx = _AGX[_band & _row]; _gx = float(_bx.mean()) if _bx.size else float(_AGX[_row].mean())
    print("KATH_GARTEN", {"x": [float(_AGX[KATH_GARTEN].min()), float(_AGX[KATH_GARTEN].max())], "y": [float(_AGY[KATH_GARTEN].min()), float(_AGY[KATH_GARTEN].max())],
          "achse_x": [float(_AGX[_row].min()), float(_AGX[_row].max())] if _row.any() else None, "abstand_median": _dmed, "bogenweg_m": float(_band.sum() / 3), "m2": float(KATH_GARTEN.sum())})
    _ok = [(np.cos(k * np.pi / 4 + np.pi / 8), np.sin(k * np.pi / 4 + np.pi / 8)) for k in range(8)]
    w(f'<path d="{poly_d(np.array([(_gx + 3 * c, _gy + 3 * s) for c, s in _ok]))}" fill="#9fc3d6" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- achteckiger Brunnen aus Sandstein, wo Achsweg und Bogenweg sich kreuzen (Entwurf) -->')
    _kd = (_AGX - _AGX[KATH_GARTEN].max()) ** 2 + (_AGY - _AGY[KATH_GARTEN].min()) ** 2
    _kd[~ndimage.binary_erosion(KATH_GARTEN, iterations=7)] = np.inf
    _pi = np.unravel_index(np.argmin(_kd), _kd.shape); _px, _py = _AGX[_pi], _AGY[_pi]
    w(f'<path d="{poly_d(np.array([(_px + 3.5 * c, _py + 3.5 * s) for c, s in _ok]))}" fill="#8a6a3a" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- offener achteckiger Pavillon aus Holz mit Kupferdach (Entwurf) -->')
_ffarbe = {"Öffentlicher Garten": (P["gruen"], 0.6), "Spielplatz": (P["hgruen"], 0.9), "Kleiner Hof": (P["papier"], 1.0)}
for poly in PLAETZE_NEU:
    w(f'<path d="{poly_d(poly)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- weiterer kleiner Platz, ca. {area(poly):.0f} m² (Entwurf) -->')
for poly, art, zug in FREIRAUM:
    w(f'<path d="{poly_d(zug, False)}" fill="none" stroke="{P["papier"]}" stroke-width="3" stroke-linecap="round"/><!-- Durchgang zum {art} (Entwurf) -->')
    w(f'<path d="{poly_d(poly)}" fill="{_ffarbe[art][0]}" fill-opacity="{_ffarbe[art][1]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- {art}, ca. {area(poly):.0f} m² (Entwurf) -->')
    if art != "Kleiner Hof": c_ = poly.mean(0); txt(c_[0], c_[1] + 2, "Garten" if art.startswith("Öff") else art, 5, P["schrift"])
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Altstadt — Zeichnung nach dem Gebäudeführer ----
# Farben nach Material, nur aus der Palette: Mauerwerk und Hauptbau bau · Backstein ziegel_h · Haustein, Granit, Kalkstein fels ·
# Pflaster und Höfe weg · Holz acker · Wasser wasser · Bäume und Rasen gruen / hgruen · Eisen und Basalt kontur · Obergeschoss gestrichelt
def _pd(p, close=True):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p) + (" Z" if close else "")
def _g(poly, fill, kom, op=0.95, sw=0.5, dash=None, stroke=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<path d="{_pd(poly)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke or P["kontur"]}" stroke-width="{sw}"{da}/><!-- {kom} (Entwurf) -->')
def _ln(line, col, breite, kom, cap="butt"):
    w(f'<path d="{_pd(line, False)}" fill="none" stroke="{col}" stroke-width="{breite}" stroke-linecap="{cap}"/><!-- {kom} (Entwurf) -->')
def _pkt(c, r, col, kom, op=1.0):
    w(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="{col}" fill-opacity="{op}" stroke="none"/><!-- {kom} (Entwurf) -->')
GRUNDRISSE = []                                                    # (Nummer, Name, Umriss) für Einrichtungen und Prüfung
_GG, _GL = _g, _ln                                                 # feste Namen der Zeichenhilfen für spätere Abschnitte
w('<!-- Grundrisse der fertigen Bauwerke, Altstadt (Gebäudeführer ST-08 bis ST-19), 1 Einheit = 1 m (Entwurf) -->')
# ST-09 Hauptplatz: Randband aus Granit 3 m, acht Strahlen aus Basalt, barocker Brunnen (Vierpass 14 m), Bänke, Kandelaber
_th = np.linspace(-np.pi / 2, np.pi / 2, 61)
_innen = np.c_[X0 - 3 - (PL_A - 3) * np.cos(_th), YC + (PL_B - 3) * np.sin(_th)]
w(f'<path d="{_pd(PLATZ)} {_pd(_innen[::-1])}" fill="{P["fels"]}" fill-opacity="0.9" fill-rule="evenodd" stroke="none"/><!-- ST-09 Randband aus Granit-Großpflaster, 3 m, mit Rinne -->')
_bc = np.array(BRUNNEN, float)
for k in range(8):
    a_ = k * math.pi / 4; d_ = np.array([math.cos(a_), math.sin(a_)])
    ss_ = np.linspace(7.5, 120, 400); q_ = _bc + ss_[:, None] * d_
    q_ = q_[_MP(_innen).contains_points(q_)]
    if len(q_) > 1: _ln(np.array([q_[0], q_[-1]]), P["kontur"], 0.6, f"ST-09 Strahl {k + 1} aus dunklem Basalt, 0,6 m")
def _vierpass(c, r_ges, n=160):
    d_, R_ = r_ges * 0.414, r_ges * 0.586                              # Mittelpunkte der Pässe und ihr Halbmesser: d + R = r_ges
    pts = []
    for th_ in np.linspace(0, 2 * math.pi, n, endpoint=False):
        s_ = max(d_ * math.cos(th_ - a_) + math.sqrt(max(R_ ** 2 - (d_ * math.sin(th_ - a_)) ** 2, 0)) for a_ in np.arange(4) * math.pi / 2 + math.pi / 4)
        pts.append(c + s_ * np.array([math.cos(th_), math.sin(th_)]))
    return np.array(pts)
_vpr = _vierpass(_bc, 7.0)
_g(_vpr, P["fels"], "ST-09 Brunnen: Beckenrand aus hellem Kalkstein, Vierpass, Durchmesser 14 m", 1.0, 0.4)
_g(_bc + (_vpr - _bc) * (6.5 / 7.0), P["wasser"], "ST-09 Brunnenbecken", 1.0, 0.2)
_g(_kreis(_bc, 2.2, 16), P["fels"], "ST-09 Felssockel mit Figurengruppe der vier Jahreszeiten und Obelisk (Spitze ca. 12 m)", 1.0, 0.3)
_pkt(_bc, 0.7, P["ziegel_h"], "ST-09 Obelisk aus rötlichem Sandstein")
for k in range(8):
    a_ = k * math.pi / 4 + math.pi / 8; d_ = np.array([math.cos(a_), math.sin(a_)]); t_ = np.array([-d_[1], d_[0]]); c_ = _bc + d_ * 11
    _g(np.array([c_ - t_ - d_ * 0.3, c_ + t_ - d_ * 0.3, c_ + t_ + d_ * 0.3, c_ - t_ + d_ * 0.3]), P["acker"], f"ST-09 Bank {k + 1} aus Holz auf Gusseisen", 1.0, 0.15)
for k in range(4):
    a_ = k * math.pi / 2; _pkt(_bc + 9 * np.array([math.cos(a_), math.sin(a_)]), 0.4, P["kontur"], "ST-09 kleiner Kandelaber am Brunnen")
for d_ in np.linspace(-80, 80, 12):
    _pkt(arcpt(d_, -4.5), 0.5, P["kontur"], "ST-09 Kandelaber aus Gusseisen, 5 m, drei Laternen")
# ST-08 Rathaus
F = FR_RATH
_pl = np.c_[(PLATZ - F[0]) @ F[1], (PLATZ - F[0]) @ F[2]]; _pl = _pl[(_pl[:, 0] > 0) & (_pl[:, 0] < 55) & (_pl[:, 1] < 0) & (_pl[:, 1] > -30)]
_pl = _pl[np.argsort(-_pl[:, 0])]
_vf = np.r_[[_lokpt(F, 0, 0), _lokpt(F, 55, 0)], [_lokpt(F, 55, min(_pl[0, 1], -8))], [_lokpt(F, a, b) for a, b in _pl], [_lokpt(F, 0, min(_pl[-1, 1], -8))]]
_g(_vf, P["weg"], "ST-08 Vorfeld 8 m bis an die Platzkante, Kleinpflaster wie der Platz", 0.9, 0.2)
for u_ in (7.5, 12.5, 42.5, 47.5): _pkt(_lokpt(F, u_, -5), 0.5, P["kontur"], "ST-08 Fahnenmast 12 m auf achteckigem Granitsockel")
_g(_lok(F, 15, 40, -4 - 1.5, -4), P["fels"], "ST-08 drei Stufen aus Granit vor der Arkade", 1.0, 0.2)
for u_ in (14, 41): _pkt(_lokpt(F, u_, -5.5), 0.6, P["kontur"], "ST-08 Kandelaber mit drei Laternen an den Stufen")
_g(_lok(F, 0, 55, 30, 59), P["weg"], "ST-08 Ratshof ca. 55 x 29 m, Kopfsteinpflaster", 0.9, 0.3)
_g(_kreis(_lokpt(F, 27.5, 44.5), 2.0, 16), P["wasser"], "ST-08 Brunnen aus Sandstein im Ratshof", 1.0, 0.3)
for u_, v_ in ((14, 38), (41, 38), (14, 52), (41, 52)): _pkt(_lokpt(F, u_, v_), 3.0, P["gruen"], "ST-08 Linde im Ratshof", 0.85)
_g(_lok(F, 24, 31, 58.4, 59), P["kontur"], "ST-08 schmiedeeisernes Tor zur Gasse", 1.0, 0.1)
_g(_lok(F, 0, 55, 0, 16), P["ziegel_h"], "ST-08 Vorderbau 55 x 16 m, roter Backstein mit Kalkstein- und Sandsteinbändern", 1.0, 0.6)
_g(_lok(F, 0, 12, 16, 30), P["ziegel_h"], "ST-08 Flügel Ost 12 x 14 m", 1.0, 0.6)
_g(_lok(F, 43, 55, 16, 30), P["ziegel_h"], "ST-08 Flügel West 12 x 14 m", 1.0, 0.6)
_g(_lok(F, 12, 43, 16, 30), P["weg"], "ST-08 Ehrenhof 31 x 14 m, Kalksteinplatten", 1.0, 0.3)
for poly, k in ((_lok(F, 12, 43, 16, 18.5), "Vorderbau"), (_lok(F, 9.5, 12, 18.5, 30), "Flügel Ost"), (_lok(F, 43, 45.5, 18.5, 30), "Flügel West")):
    _g(poly, P["fels"], f"ST-08 Laubengang auf Säulen im Erdgeschoss zum Ehrenhof ({k})", 0.9, 0.2)
_g(_lok(F, 23, 32, 16, 25), P["bau"], "ST-08 Uhrenturm 9 x 9 m im Ehrenhof, Spitze ca. 58 m", 1.0, 0.6)
_g(_lok(F, 15, 40, -4, 0), P["fels"], "ST-08 Arkade 25 x 4 m, fünf Korbbögen auf Granitsäulen", 1.0, 0.5)
for u_ in np.linspace(15.4, 39.6, 6): _pkt(_lokpt(F, u_, -3.6), 0.35, P["kontur"], "ST-08 Säule der Arkade aus poliertem Granit")
for u0 in (5, 45): _g(_lok(F, u0, u0 + 5, -2, 0), P["ziegel_h"], "ST-08 Utlucht 5 x 2 m bis über das 2. Obergeschoss", 1.0, 0.5)
for u_ in (0, 55): _g(_achteck(_lokpt(F, u_, 0), 2.0), P["bau"], "ST-08 Ecktürmchen, achteckig, 4 m, ab dem 1. Obergeschoss auf Kragsteinen", 0.9, 0.4, "1 0.6")
GRUNDRISSE.append(("ST-08", "Rathaus", _lok(F, 0, 55, 0, 30)))
# ST-14 Bürgerbüro mit gedecktem Gang
R = [R for R, a in ALT_EINR if a == "Bürgerbüro"][0]; F = _rahmen(R)
_g(R, P["fels"], "ST-14 Bürgerbüro 20 x 15 m, heller Kalkstein mit Sandsteinzier, Eckhaus zur Untertorstraße", 1.0, 0.6)
_g(_lok(F, 7.75, 12.25, -1.8, 0), P["fels"], "ST-14 Utlucht 4,5 x 1,8 m über zwei Geschosse", 1.0, 0.5)
_e = min(range(4), key=lambda i: _dm(R[i], _NS_)); _g(_achteck(R[_e], 1.4), P["bau"], "ST-14 Eckerker über die beiden Obergeschosse", 0.9, 0.4, "1 0.6")
_ws = [(R[i], R[(i + 1) % 4]) for i in range(4)]; _wg = min(_ws, key=lambda s_: _dm((s_[0] + s_[1]) / 2, _RR_))
_mg = (_wg[0] + _wg[1]) / 2; _tg = (_wg[1] - _wg[0]) / np.hypot(*(_wg[1] - _wg[0]))
_rp = _RR_[np.argmin(np.hypot(*(_RR_ - _mg).T))]
_g(np.array([_mg - _tg * 1.5, _mg + _tg * 1.5, _rp + _tg * 1.5, _rp - _tg * 1.5]), P["fels"], f"ST-14 gedeckter Gang im 1. Obergeschoss über der Gasse (ca. {BB_GASSE:.1f} m) zum Rathaus, Durchgang darunter", 0.8, 0.4, "1 0.6")
GRUNDRISSE.append(("ST-14", "Bürgerbüro", R))
# ST-15 Tourist-Information
R = [R for R, a in ALT_EINR if a == "Tourist-Information"][0]; F = _rahmen(R)
_g(R, P["ziegel_h"], "ST-15 Tourist-Information 15 x 12 m, Erdgeschoss Kalkstein, darüber Backstein, Treppengiebel zum Platz", 1.0, 0.6)
_g(_lok(F, 0, 15, 0, 2.5), P["fels"], "ST-15 Laube aus drei Korbbögen, 2,5 m tief", 1.0, 0.4)
_g(_lok(F, 5.25, 9.75, -1.5, 0), P["ziegel_h"], "ST-15 Utlucht aus Sandstein über beide Obergeschosse, 4,5 x 1,5 m", 0.9, 0.4, "1 0.6")
GRUNDRISSE.append(("ST-15", "Tourist-Information", R))
# ST-16 Post
R = [R for R, a in ALT_EINR if a == "Post"][0]; F = FR_POST
_g(R, P["fels"], "ST-16 Post 20 x 14 m, grauer Kalkbruchstein, Staffelgiebel zum Kanal", 1.0, 0.6)
_ec = min(range(4), key=lambda i: np.hypot(*(R[i] - np.array(BRUECKEN[0]))))
_g(_kreis(R[_ec], 1.75, 16), P["bau"], "ST-16 rundes Ecktürmchen, 3,5 m, ab dem 2. Obergeschoss auf Kragsteinen, zur Brücke", 0.9, 0.4, "1 0.6")
_g(POST_TURM, P["fels"], "ST-16 runder Treppenturm mit Wendeltreppe, Durchmesser 4,5 m", 1.0, 0.5)
GRUNDRISSE.append(("ST-16", "Post", R))
# ST-17 Bibliothek
R = [R for R, a in ALT_EINR if a == "Bibliothek"][0]; F = FR_BIB
_g(_lok(F, 0, 20, -4, 0), P["weg"], "ST-17 Vorfeld ca. 4 m, Belag des Platzes", 0.9, 0.2)
_g(_lok(F, 7, 13, -1.0, 0), P["acker"], "ST-17 zwei Stufen aus Sandstein vor dem Portal", 1.0, 0.2)
for u_ in (6.5, 13.5): _pkt(_lokpt(F, u_, -2.0), 0.5, P["kontur"], "ST-17 Kandelaber aus Schmiedeeisen am Portal")
_g(R, P["acker"], "ST-17 Bibliothek 20 x 24 m, warmgelber Sandstein mit Bändern aus rotem Sandstein, Giebel zum Platz", 1.0, 0.6)
_g(_lok(F, 7, 13, 0, 1.2), P["ziegel_h"], "ST-17 Stufenportal, 6 m breit", 1.0, 0.3)
_g(BIB_TURM, P["acker"], "ST-17 Treppenturm 6 x 6 m an der Hofseite, Rautenhelm bis ca. 42 m", 1.0, 0.6)
_ost = _lokpt(F, 20 - 2.75, 24 - 2.75) if BIB_HOF == 0 else _lokpt(F, 2.75, 24 - 2.75)
_g(_kreis(_ost, 1.75, 16), P["papier"], "ST-17 zweite Treppe, Wendeltreppe im steinernen Schacht, Durchmesser ca. 3,5 m", 0.9, 0.3, "0.8 0.5")
GRUNDRISSE.append(("ST-17", "Bibliothek", R))
# ST-18 Musikschule
for _art, _vf in VORFELDER.items(): _g(_vf, P["papier"], f"Zwickel zwischen Platzkante und Front, gepflastert wie der Platz ({_art})", 1.0, 0.0)
R = [R for R, a in ALT_EINR if a == "Musikschule"][0]; F = _rahmen(R)
_g(R, P["ziegel_h"], "ST-18 Musikschule 20 x 16 m, Erdgeschoss Kalkstein, zwei Fachwerkgeschosse", 1.0, 0.6)
_g(_lok(F, 4, 16, 0, 3), P["fels"], "ST-18 offene Laube aus drei Rundbögen", 1.0, 0.4)
_ek = 0 if np.hypot(*(R[0] - KLEINPLAETZE[_kpf[1]].mean(0))) < np.hypot(*(R[1] - KLEINPLAETZE[_kpf[1]].mean(0))) else 1
_g(_achteck(R[_ek], 1.5), P["bau"], "ST-18 achteckiger Eckerker zur Platzecke über zwei Geschosse", 0.9, 0.4, "1 0.6")
GRUNDRISSE.append(("ST-18", "Musikschule", R))
# ST-19 Volkshochschule
R = [R for R, a in ALT_EINR if a == "Volkshochschule"][0]; F = FR_VHS
_g(R, P["fels"], "ST-19 Volkshochschule 22 x 16 m, Kalkstein, Fachwerk im 2. Obergeschoss", 1.0, 0.6)
_g(_lok(F, 18.5, 21.5, 0, 16), P["weg"], "ST-19 Torweg 3 m unter dem Haus in den Hof", 1.0, 0.3)
_g(_lok(F, 2, 6, -1.5, 0), P["fels"], "ST-19 Freitreppe zum Hauptportal", 1.0, 0.2)
_g(VHS_TURM, P["fels"], "ST-19 achteckiger Treppenturm, Durchmesser ca. 4,5 m, Spitzhelm bis ca. 22 m", 1.0, 0.5)
GRUNDRISSE.append(("ST-19", "Volkshochschule", R))
# ST-11 Wasserturm: Hof, Behältergeschoss, Scharwachttürmchen, Torweg, Linden, Trinkbrunnen
_g(WT_TORWEG, P["weg"], "ST-11 Torweg 3 m von der Gasse auf den Hof, unter dem Obergeschoss eines Fachwerkhauses", 1.0, 0.3, "1 0.6")
_g(_kreis(WASSERTURM, 17, 64), P["weg"], "ST-11 Hof, Kopfsteinpflaster, Grundstück 34 m", 0.9, 0.3)
_ln(np.r_[_kreis(WASSERTURM, 16.6, 64), _kreis(WASSERTURM, 16.6, 64)[:1]], P["fels"], 0.8, "ST-11 Mauer aus Kalkbruchstein, 1,2 m, gegen die Gärten")
for a_ in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
    _pkt(WASSERTURM + 13 * np.array([math.cos(a_), math.sin(a_)]), 2.5, P["gruen"], "ST-11 Linde im Hof", 0.85)
_g(_kreis(WASSERTURM, 9, 48), P["ziegel_h"], "ST-11 Wasserturm, roter Backstein über Bossensockel, Durchmesser 18 m", 1.0, 0.6)
_g(_kreis(WASSERTURM, 9.6, 48), P["ziegel_h"], "ST-11 Behältergeschoss, 0,6 m vorkragend, Durchmesser 19,2 m", 0, 0.4, "1 0.6")
for k in range(4):
    a_ = math.atan2(_wr[1], _wr[0]) + math.pi / 4 + k * math.pi / 2
    _g(_kreis(WASSERTURM + 9.6 * np.array([math.cos(a_), math.sin(a_)]), 1.25, 12), P["bau"], "ST-11 Scharwachttürmchen auf Kragsteinen", 0.9, 0.3, "0.6 0.4")
_pkt(WASSERTURM + _wr * 10.5, 0.6, P["wasser"], "ST-11 Trinkbrunnen mit Löwenkopf am Portal")
GRUNDRISSE.append(("ST-11", "Wasserturm", _kreis(WASSERTURM, 9, 48)))
def _schnitt(line, other):
    """echte Schnittpunkte zweier Linienzüge"""
    line = np.asarray(line, float); other = np.asarray(other, float); res = []
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        for j in range(len(other) - 1):
            c, d = other[j], other[j + 1]; r_, s_ = b - a, d - c; den = r_[0] * s_[1] - r_[1] * s_[0]
            if abs(den) < 1e-12: continue
            t1 = ((c - a)[0] * s_[1] - (c - a)[1] * s_[0]) / den; t2 = ((c - a)[0] * r_[1] - (c - a)[1] * r_[0]) / den
            if 0 <= t1 <= 1 and 0 <= t2 <= 1: res.append(a + t1 * r_)
    return res
BRUECKEN_P = [_schnitt(h_, KANAL)[0] for h_ in ALT_HAUPT.values() if _schnitt(h_, KANAL)]
STEGE_P = [_schnitt(g_, KANAL)[0] for g_, _ in STEGE_GASSEN]
TORE_P = [q for h_ in ALT_HAUPT.values() for q in _schnitt(h_, np.r_[ALTSTADT, ALTSTADT[:1]])]
# ST-12 Kanalbrücken und ST-13 Stege: Fahrbahn der Straße, Stirnen parallel zum Ufer
_KD = _dicht(np.asarray(KANAL, float), 1.0)
def _bruecke(pt, achse, breite, ueber):
    """Parallelogramm: Straßenband (breite) zwischen zwei Linien parallel zum Kanal im Abstand ueber von der Kanalachse"""
    pt = np.asarray(pt, float); i = int(np.argmin(np.hypot(*(_KD - pt).T)))
    k_ = _KD[min(i + 3, len(_KD) - 1)] - _KD[max(i - 3, 0)]; k_ /= np.hypot(*k_); kn = np.array([-k_[1], k_[0]]); kc = _KD[i]
    A = _dicht(np.asarray(achse, float), 0.5); j = int(np.argmin(np.hypot(*(A - pt).T)))
    t_ = A[min(j + 6, len(A) - 1)] - A[max(j - 6, 0)]; t_ /= np.hypot(*t_); s_ = np.array([-t_[1], t_[0]])
    if t_ @ kn < 0: t_ = -t_
    def hit(off, side):                                              # Punkt auf der Straßenkante side, Abstand off von der Kanalachse
        q0 = pt + s_ * side; lam = (off - (q0 - kc) @ kn) / (t_ @ kn); return q0 + t_ * lam
    return np.array([hit(-ueber, -breite / 2), hit(-ueber, breite / 2), hit(ueber, breite / 2), hit(ueber, -breite / 2)]), t_, s_, kn
_st = {nm: h_ for nm, h_ in ALT_HAUPT.items()}
for (bx, by) in BRUECKEN_P:
    nm = min(_st, key=lambda n_: _dseg_pt(np.array([bx, by]), _st[n_]))
    west = nm.startswith("Salzstraße")
    Q, t_, s_, kn = _bruecke((bx, by), _st[nm], 13.0, 6.0)
    farbe = P["fels"] if west else P["ziegel_h"]
    _g(Q, farbe, f"ST-12 Kanalbrücke der {'Salzstraße, grauer Kalkstein' if west else 'Diviciacosstraße, Backstein und Haustein'}: schiefe Segmentbogenbrücke, 13 m breit", 1.0, 0.6)
    Qf, _, _, _ = _bruecke((bx, by), _st[nm], 12.0, 6.0)
    _g(Qf, P["fels"], "ST-12 Fahrbahn aus Granit-Großpflaster mit den Gleisen, Gehwege aus Kalksteinplatten", 0.6, 0.2)
    for c_ in Q: _g(_kreis(c_, 0.9, 8), P["fels"] if west else P["acker"], "ST-12 Eckpfeiler mit " + ("Kandelaber (drei Laternen)" if west else "Figur aus Sandstein auf Postament und Kandelaber (zwei Laternen)"), 1.0, 0.3)
    GRUNDRISSE.append(("ST-12", "Kanalbrücke " + ("Salzstraße" if west else "Diviciacosstraße"), Q))
_ord = sorted(range(len(STEGE_P)), key=lambda i: (STEGE_P[i][0] > 12000, STEGE_P[i][1]))       # West, dann Ost von Nord nach Süd
_stegart = ["West, gedeckter Holzsteg mit Satteldach aus Biberschwanz (außen 3,5 m)", "Ost, nördlicher: Holzsteg auf zwei Kalksteinpfeilern, Geländer aus Gusseisen",
            "Ost, mittlerer: gusseiserner Bogensteg, Belag aus Eichenbohlen", "Ost, südlicher: schiefer Bogensteg aus dunkelrotem Backstein"]
_stegfarbe = [P["ziegel_h"], P["acker"], P["acker"], P["ziegel_h"]]
_stegbreite = [3.5, 3.0, 3.0, 3.0]
for k, i in enumerate(_ord):
    g_ = STEGE_GASSEN[i][0]
    Q, t_, s_, kn = _bruecke(STEGE_P[i], g_, _stegbreite[k], 5.0)
    _g(Q, _stegfarbe[k], f"ST-13 Steg {_stegart[k]}", 1.0, 0.5 if k != 2 else 0.9)
    if k == 1:
        for sg in (-1, 1): _g(_kreis(STEGE_P[i] + kn * 1.6 * sg, 0.7, 8), P["fels"], "ST-13 Pfeiler aus Kalkstein im Wasser", 1.0, 0.2)
    GRUNDRISSE.append(("ST-13", "Steg " + _stegart[k].split(":")[0].split(",")[0], Q))
# ST-10 Stadtmauer (offen): Mauer 2 m, 36 Mauertürme im Wechsel halbrund und viereckig, vier Torburgen 22 x 22 m, zwei Wassertore
_ring = np.r_[ALTSTADT, ALTSTADT[:1]]
_area_sign = np.sign(np.sum(ALTSTADT[:, 0] * np.roll(ALTSTADT[:, 1], -1) - np.roll(ALTSTADT[:, 0], -1) * ALTSTADT[:, 1]))
_ln(_ring, P["fels"], 2.0, "ST-10 Stadtmauer aus Kalkbruchstein, unten ca. 2 m stark, Wehrgang 1,5 m mit Pultdach (offen)")
_md = _dicht(_ring, 1.0); _ms = np.r_[0, np.cumsum(np.hypot(*np.diff(_md, axis=0).T))]
def _aussen(i):
    t_ = _md[min(i + 2, len(_md) - 1)] - _md[max(i - 2, 0)]; t_ /= np.hypot(*t_); n_ = np.array([t_[1], -t_[0]]) * _area_sign
    if _altP.contains_point(_md[i] + n_ * 5): n_ = -n_
    return t_, n_
_wtore = _schnitt(KANAL, _ring)
_sperr = list(TORE_P) + list(_wtore)
_frei_s = np.array([min(np.hypot(*(_md[i] - q)) for q in _sperr) >= 40 for i in range(len(_md))])
_fs = np.r_[0, np.cumsum(np.hypot(*np.diff(_md, axis=0).T) * _frei_s[1:])]          # Länge nur über freie Strecken
_turm_i = 0
for k in range(36):
    i = int(np.searchsorted(_fs, (k + 0.5) * _fs[-1] / 36)); i = min(i, len(_md) - 1); c_ = _md[i]
    t_, n_ = _aussen(i)
    if k % 2 == 0:
        hb = np.array([c_ + 3.5 * (math.cos(a_) * t_ + math.sin(a_) * n_) for a_ in np.linspace(0, math.pi, 13)])
        _g(hb, P["fels"], "ST-10 halbrunder Schalenturm, 7 m, zur Stadt offen, Kegeldach (offen)", 1.0, 0.4)
    else:
        _g(np.array([c_ - t_ * 3.5 - n_ * 1, c_ + t_ * 3.5 - n_ * 1, c_ + t_ * 3.5 + n_ * 6, c_ - t_ * 3.5 + n_ * 6]), P["fels"], "ST-10 viereckiger Mauerturm, 7 m, Zeltdach (offen)", 1.0, 0.4)
    _turm_i += 1
TURM_ABSTAND = _fs[-1] / 36
_torname = {}
for nm, h_ in ALT_HAUPT.items():
    for q in _schnitt(h_, _ring): _torname[tuple(np.round(q, 3))] = nm.split("(")[0].strip().replace("straße", "tor")
for q, u_, v_, nm in TORBURGEN:
    _LT = lambda a, b, c, e: np.array([q + u_ * a + v_ * c, q + u_ * b + v_ * c, q + u_ * b + v_ * e, q + u_ * a + v_ * e])
    _g(_LT(-12, 10, -11, 11), P["weg"], f"ST-10 {nm}: Torburg 22 x 22 m, Zwinger (offen)", 0.9, 0.3)
    _g(_LT(-12, 0, -6, 6), P["bau"], f"ST-10 {nm}: Torturm 12 x 12 m über der Durchfahrt, ca. 30 m (offen)", 1.0, 0.6)
    for sg in (-1, 1):
        _g(_LT(0, 10, sg * 10, sg * 11), P["fels"], f"ST-10 {nm}: Zwingermauer (offen)", 1.0, 0.3)
        _g(_kreis(q + u_ * 6 + v_ * sg * 7.5, 3.5, 20), P["bau"], f"ST-10 {nm}: runder Flankenturm am Vortor (offen)", 1.0, 0.5)
    _g(_LT(-12.5, 10.5, -3.5, 3.5), P["papier"], f"ST-10 {nm}: Durchfahrt 7 m breit, 7 m hoch, für die Straßenbahn (offen)", 1.0, 0.3)
    GRUNDRISSE.append(("ST-10", nm, _LT(-12, 10, -11, 11)))
for q in _wtore:
    q = np.asarray(q, float); i = int(np.argmin(np.hypot(*(_KD - q).T)))
    k_ = _KD[min(i + 3, len(_KD) - 1)] - _KD[max(i - 3, 0)]; k_ /= np.hypot(*k_); kn = np.array([-k_[1], k_[0]])
    for sg in (-1, 1):
        c_ = q + kn * sg * 8.0
        _g(np.array([c_ - k_ * 3 - kn * 3, c_ + k_ * 3 - kn * 3, c_ + k_ * 3 + kn * 3, c_ - k_ * 3 + kn * 3]), P["fels"], "ST-10 Wassertor: viereckiger Turm am Ufer (offen)", 1.0, 0.4)
    _ln(np.array([q - kn * 5, q + kn * 5]), P["kontur"], 0.5, "ST-10 Wassertor: Rundbogen 10 m mit Gitter aus Eisen über dem Kanal (offen)")
# Beschriftung
for nr, nm, poly in GRUNDRISSE:
    if nr in ("ST-10", "ST-11", "ST-12", "ST-13"): continue
    c_ = poly.mean(0); txt(c_[0], c_[1] + 1.5, nm, 4, P["papier"])
for R, art in ALT_EINR: EINRICHTUNGEN.append(("Altstadt", art, R))
print("ALTSTADT_HAEUSER", json.dumps(dict(je_typ={t: sum(1 for _, t_ in HAEUSER if t_ == t) for t in HAUSTYP}, gesamt=len(HAEUSER),
      grundflaeche_m2={t: round(sum(area(R) for R, t_ in HAEUSER if t_ == t)) for t in HAUSTYP}, einrichtungen=[(a, round(area(R))) for R, a in ALT_EINR],
      kath_bezirk_m2=int(KATH_BEZIRK.sum() * _AR ** 2), kath_garten_m2=int(KATH_GARTEN.sum() * _AR ** 2), plaetze_neu=[round(area(p_)) for p_ in PLAETZE_NEU], freiraum={a: [round(area(p_)) for p_, a_, _ in FREIRAUM if a_ == a] for a in ("Öffentlicher Garten", "Spielplatz", "Kleiner Hof")},
      ueberbaut_anteil=round(sum(area(R) for R, _ in HAEUSER) / area(ALTSTADT), 3)), ensure_ascii=False))
# ---- Stufe e: allgemeines Verfahren zum Einzeichnen der Häuser in einem Stadtteil (je Haus nur die Grundfläche) ----
# ---- Stufe e: einzelne Häuser auf das Maß ihres Hausbuchs bringen (Mitte des alten Umrisses, Breite an der Straße, Tiefe inklusive Veranda) ----
HAUS_MASSE = [((16882.3, 10066.0), 9.0, 10.0, "Blandovikastraße 4, Hausbuch Blandovikastraße 4: Haus 9 x 7,5 m mit Veranda 9 x 2,5 m")]
ERSETZT_WEG = []                                                   # Mitten der dadurch entfallenen Häuser (ihre Hausnummern entfallen mit)
ERSETZT = []                                                       # Grundrisse von Einzelbauten, die nach dem Würfeln die Häuser an ihrer Stelle ersetzen
def _hausmass(R):
    R = np.asarray(R, float); c_ = R.mean(0)
    for (mx_, my_), b_, t_, _k in HAUS_MASSE:
        if np.hypot(c_[0] - mx_, c_[1] - my_) > 4.0 or len(R) != 4: continue
        k_ = sorted([(R[i_], R[(i_ + 1) % 4]) for i_ in range(4)], key=lambda e_: float((e_[0][1] + e_[1][1]) / 2))[0]   # Straßenkante (nördlichste)
        a_, e_ = sorted(k_, key=lambda q_: float(q_[0]))
        u_ = (e_ - a_) / np.hypot(*(e_ - a_)); v_ = np.array([-u_[1], u_[0]])
        if np.dot(v_, c_ - a_) < 0: v_ = -v_
        s_ = a_ + u_ * (float(np.hypot(*(e_ - a_))) - b_) / 2
        return np.array([s_, s_ + u_ * b_, s_ + u_ * b_ + v_ * t_, s_ + v_ * t_])
    return R
def _bebauen(name, region10, linien, sperr_polys, sperr10, typ_at, typen, freiraum_plan, seed, gruenluecke=None, ganze_bloecke=(), bloecke_um=(), halbe_bloecke=(), hof_bloecke=(), mitte_bloecke=()):
    """region10: Maske des Stadtteils (10-m-Raster). linien: [(Linie, halbe Breite)]. typ_at(p, nn): Haustyp an der Baulinie oder None.
    typen: Typ -> dict(w=(min,max), d=(min,max), vor=(min,max) Vorgarten, abst=(min,max) Abstand zum Nachbarn, paar=bool, farbe, name).
    freiraum_plan: [(Art, Zone-Funktion, Anzahl, Radius max, Mindestabstand)]. gruenluecke: (Typ, Wahrscheinlichkeit, Breite) für Grünflächen an der Straße."""
    rg = np.random.default_rng(seed)
    if isinstance(region10, tuple):                                   # ("poly", Umriss): Gebiet außerhalb des 10-m-Rasters (Dörfer)
        rp_ = np.asarray(region10[1], float)
        x0, y0 = np.floor(rp_.min(0)) - 20; x1, y1 = np.ceil(rp_.max(0)) + 20
        gx = np.arange(x0, x1, 1.0); gy = np.arange(y0, y1, 1.0); GX, GY = np.meshgrid(gx, gy)
        bel = ~_MP(rp_).contains_points(np.c_[GX.ravel(), GY.ravel()]).reshape(GX.shape)
    else:
        ii, jj = np.where(region10)
        x0, x1 = _x0s + jj.min() * _rs - 20, _x0s + (jj.max() + 1) * _rs + 20
        y0, y1 = _y0s + ii.min() * _rs - 20, _y0s + (ii.max() + 1) * _rs + 20
        gx = np.arange(x0, x1, 1.0); gy = np.arange(y0, y1, 1.0); GX, GY = np.meshgrid(gx, gy)
        I10 = np.clip(((GY - _y0s) / _rs).astype(int), 0, _nys - 1); J10 = np.clip(((GX - _x0s) / _rs).astype(int), 0, _nxs - 1)
        bel = ~region10[I10, J10]
        for m10 in sperr10: bel |= m10[I10, J10]
    # Straßenraum: alle Achsen in ein Raster, eine Abstandsrechnung, halbe Breite der nächsten Achse
    cl = np.zeros(GX.shape, bool); hw = np.zeros(GX.shape)
    for line, halb in linien:
        d_ = _dicht(np.asarray(line, float), 0.5)
        i = np.round(d_[:, 1] - y0).astype(int); j = np.round(d_[:, 0] - x0).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < GX.shape[0]) & (j < GX.shape[1])
        cl[i[ok], j[ok]] = True; hw[i[ok], j[ok]] = np.maximum(hw[i[ok], j[ok]], halb)
    dist, idx = ndimage.distance_transform_edt(~cl, return_indices=True)
    strasse_m = dist <= hw[idx[0], idx[1]] + 0.5
    bel |= strasse_m
    def poly_m(poly):
        poly = np.asarray(poly, float)
        a0 = np.floor(poly.min(0) - [x0, y0]).astype(int) - 1; a1 = np.ceil(poly.max(0) - [x0, y0]).astype(int) + 2
        a0 = np.maximum(a0, 0); a1 = np.minimum(a1, [GX.shape[1], GX.shape[0]])
        m = np.zeros(GX.shape, bool)
        if (a1 <= a0).any(): return m
        sub = np.c_[GX[a0[1]:a1[1], a0[0]:a1[0]].ravel(), GY[a0[1]:a1[1], a0[0]:a1[0]].ravel()]
        m[a0[1]:a1[1], a0[0]:a1[0]] = _MP(poly).contains_points(sub).reshape(a1[1] - a0[1], a1[0] - a0[0])
        return m
    for poly in sperr_polys: bel |= poly_m(poly)
    def frei(R, s=0.8):
        a, b, d = R[0], R[1] - R[0], R[3] - R[0]; lb, ld = np.hypot(*b), np.hypot(*d)
        if lb < 1 or ld < 1: return False
        us = np.linspace(s / lb, 1 - s / lb, max(2, int(lb) + 1)); vs = np.linspace(s / ld, 1 - s / ld, max(2, int(ld) + 1))
        P_ = a + us[:, None, None] * b + vs[None, :, None] * d
        i = np.round(P_[..., 1] - y0).astype(int); j = np.round(P_[..., 0] - x0).astype(int)
        if (i < 0).any() or (j < 0).any() or (i >= GX.shape[0]).any() or (j >= GX.shape[1]).any(): return False
        return not bel[i, j].any()
    HS, GL, NB = [], [], []
    # Blöcke um bestimmte Flächen ganz ohne Häuser (Umfeld des Klosters, Stadtwald um eine Schule)
    BU = []
    if bloecke_um:
        lbu, _ = ndimage.label(~bel)
        for poly, art in bloecke_um:
            mu = ndimage.binary_dilation(poly_m(poly), iterations=4)
            ks = [k for k in np.unique(lbu[mu]) if k != 0]
            mk = np.isin(lbu, ks); BU.append((art, mk.copy(), int(mk.sum()))); bel |= mk
    # Ganze Blöcke ohne Wohnhäuser (Wiesen, Kleingärten, Gärtnereien), gleichmäßig verteilt
    GB = []
    lb_, nb_ = ndimage.label(~bel)
    blk = []
    for k in range(1, nb_ + 1):
        mk = lb_ == k; a_ = int(mk.sum())
        if a_ < 8000: continue
        blk.append((k, a_, np.array([GX[mk].mean(), GY[mk].mean()])))
    gz = []
    for art, zone, anzahl, abst in ganze_bloecke:
        n_ = 0
        for k, a_, c in sorted(blk, key=lambda b: -min([np.hypot(*(b[2] - z)) for z in gz] or [1e9])):
            if not zone(c) or any(np.hypot(*(c - z)) < abst for z in gz) or k in [g[0] for g in GB]: continue
            mk = lb_ == k; GB.append((k, art, mk.copy(), a_)); gz.append(c); bel[mk] = True; n_ += 1
            if n_ == anzahl: break
    # Halbe Blöcke (eine Hälfte Wiese oder Weide) und Hofblöcke (wenige Häuser am Rand, innen Weide oder Streuobst)
    hofzone = np.zeros(GX.shape, bool)
    if halbe_bloecke or hof_bloecke or mitte_bloecke:
        lb2, nb2 = ndimage.label(~bel); blk2 = []
        for k in range(1, nb2 + 1):
            mk = lb2 == k; a_ = int(mk.sum())
            if a_ < 8000: continue
            blk2.append((k, a_, np.array([GX[mk].mean(), GY[mk].mean()])))
        for art, zone, anzahl, abst in halbe_bloecke:
            n_ = 0
            for k, a_, c in sorted(blk2, key=lambda b: -min([np.hypot(*(b[2] - z)) for z in gz] or [1e9])):
                if not zone(c) or any(np.hypot(*(c - z)) < abst for z in gz): continue
                mk = lb2 == k; pts = np.c_[GX[mk], GY[mk]]; ev = np.linalg.eigh(np.cov((pts - c).T))[1][:, -1]
                half = mk & (((GX - c[0]) * ev[0] + (GY - c[1]) * ev[1]) > 0)
                GB.append((k, art + " (halber Block)", half, int(half.sum()))); gz.append(c); bel |= half; n_ += 1
                if n_ == anzahl: break
        for art, zone, anzahl, abst, rand in hof_bloecke:
            n_ = 0
            for k, a_, c in sorted(blk2, key=lambda b: -min([np.hypot(*(b[2] - z)) for z in gz] or [1e9])):
                if not zone(c) or any(np.hypot(*(c - z)) < abst for z in gz): continue
                mk = lb2 == k; inn = mk & (ndimage.distance_transform_edt(mk) > rand)
                if inn.sum() < 2000: continue
                GB.append((k, art + " (hinter den Häusern)", inn, int(inn.sum()))); gz.append(c); bel |= inn; hofzone |= mk; n_ += 1
                if n_ == anzahl: break
        for art, zone, anzahl, abst, typ in mitte_bloecke:             # ein Haus in der Mitte, ringsum Wiese oder Wald
            n_ = 0; T = typen[typ]
            for k, a_, c in sorted(blk2, key=lambda b: -min([np.hypot(*(b[2] - z)) for z in gz] or [1e9])):
                if not zone(c) or any(np.hypot(*(c - z)) < abst for z in gz): continue
                mk = lb2 == k
                if (mk & bel).any(): continue
                pts = np.c_[GX[mk], GY[mk]]; ev = np.linalg.eigh(np.cov((pts - c).T))[1][:, -1]; e2 = np.array([-ev[1], ev[0]])
                hw, hd = sum(T["w"]) / 4, sum(T["d"]) / 4
                R = np.array([c - ev * hw - e2 * hd, c + ev * hw - e2 * hd, c + ev * hw + e2 * hd, c - ev * hw + e2 * hd])
                if not frei(R): continue
                HS.append((R, typ))
                if T.get("neben"):
                    nw_, nd_ = sum(T["neben"][0]) / 2, sum(T["neben"][1]) / 2; b0 = c + e2 * (hd + 10)
                    NB.append((np.array([b0 - ev * nw_ / 2, b0 + ev * nw_ / 2, b0 + ev * nw_ / 2 + e2 * nd_, b0 - ev * nw_ / 2 + e2 * nd_]), typ))
                GB.append((k, art + " (mit Hof in der Mitte)", mk, int(mk.sum()))); gz.append(c); bel |= mk; n_ += 1
                if n_ == anzahl: break
    # Freiraum im Inneren der Blöcke (vor den Häusern), je mit Durchgang zur nächsten Straße
    FR = []
    lb_, nb_ = ndimage.label(~bel)
    dtB, idxB = ndimage.distance_transform_edt(~bel, return_indices=True)
    kand = []
    for k in range(1, nb_ + 1):
        mk = lb_ == k
        if mk.sum() < 1500: continue
        dk = np.where(mk, dtB, 0); ix = np.unravel_index(np.argmax(dk), dk.shape)
        kand.append((float(dk[ix]), np.array([GX[ix], GY[ix]]), ix))
    kand.sort(key=lambda x: -x[0])
    belegt_z = []
    for art, zone, anzahl, rmax, abst, rand in freiraum_plan:
        n_ = 0
        for dmax, c, ix in kand:
            if not zone(c): continue
            r = min(dmax - rand, rmax)
            if r < 7.0 or any(np.hypot(*(c - z)) < abst for z in belegt_z): continue
            poly = blob(c[0], c[1], r, r * rg.uniform(0.7, 0.95), rot=rg.uniform(0, 3), rough=0.1, n=24, seed=int(rg.integers(1e6)))
            q = np.array([GX[tuple(idxB[:, ix[0], ix[1]])], GY[tuple(idxB[:, ix[0], ix[1]])]])
            FR.append((poly, art, np.array([c, q]))); belegt_z.append(c); n_ += 1
            bel |= poly_m(poly)
            zl = _dicht(np.array([c, q]), 0.5); zi = np.round(zl[:, 1] - y0).astype(int); zj = np.round(zl[:, 0] - x0).astype(int)
            zm = np.zeros(GX.shape, bool); ok = (zi >= 0) & (zj >= 0) & (zi < GX.shape[0]) & (zj < GX.shape[1]); zm[zi[ok], zj[ok]] = True
            bel |= ndimage.binary_dilation(zm, iterations=1)
            if n_ == anzahl: break
    # Häuser entlang der Straßen
    def reihe(pts, nrm):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        pos, paar = 0.0, 0
        while pos < s[-1] - 5:
            p = np.array([np.interp(pos, s, pts[:, 0]), np.interp(pos, s, pts[:, 1])])
            i0 = min(int(np.searchsorted(s, pos)), len(nrm) - 1); typ = typ_at(p + nrm[i0] * 8.0)
            if typ is None: pos += 2.0; continue
            T = typen[typ]
            if gruenluecke and typ == gruenluecke[0] and rg.random() < gruenluecke[1]:
                bw = float(rg.uniform(*gruenluecke[2])); e_ = min(pos + bw, s[-1])
                p1 = np.array([np.interp(e_, s, pts[:, 0]), np.interp(e_, s, pts[:, 1])]); t = (p1 - p) / max(np.hypot(*(p1 - p)), 1e-9)
                nn = np.array([-t[1], t[0]]); nn = nn if np.dot(nn, nrm[i0]) > 0 else -nn
                R = np.array([p, p1, p1 + nn * 28, p + nn * 28])
                if frei(R): GL.append(R); bel[poly_m(R)] = True; pos = e_ + 1.0; continue
            ok = None; w0 = float(rg.uniform(*T["w"])); d0 = float(rg.uniform(*T["d"])); vor = float(rg.uniform(*T["vor"]))
            for w_ in (w0, T["w"][0], max(T["w"][0] * 0.75, 4.5)):
                e_ = min(pos + w_, s[-1])
                p1 = np.array([np.interp(e_, s, pts[:, 0]), np.interp(e_, s, pts[:, 1])])
                if np.hypot(*(p1 - p)) < 4.0: continue
                t = (p1 - p) / np.hypot(*(p1 - p)); nn = np.array([-t[1], t[0]]); nn = nn if np.dot(nn, nrm[i0]) > 0 else -nn
                for dd in (d0, d0 * 0.8, max(T["d"][0] * 0.6, 6.0)):
                    R = np.array([p + nn * vor, p1 + nn * vor, p1 + nn * (vor + dd), p + nn * (vor + dd)])
                    if frei(R): ok = R; break
                if ok is not None: break
            if ok is None: pos += 0.5; continue
            HS.append((ok, typ)); bel[poly_m(ok)] = True
            if T.get("neben"):                                  # Nebenhaus hinten im Garten (Schuppen, Werkstatt)
                nw_, nd_ = float(rg.uniform(*T["neben"][0])), float(rg.uniform(*T["neben"][1])); gap = float(rg.uniform(*T["neben"][2]))
                bvec = ok[3] - ok[0]; dl = np.hypot(*bvec); bn = bvec / dl; tv = ok[1] - ok[0]; tl = np.hypot(*tv); tu = tv / tl
                off = float(rg.uniform(0, max(tl - nw_, 0)))
                a_ = ok[3] + bn * gap + tu * off
                R2 = np.array([a_, a_ + tu * nw_, a_ + tu * nw_ + bn * nd_, a_ + bn * nd_])
                if frei(R2): NB.append((R2, typ)); bel[poly_m(R2)] = True
            if T.get("hof_abst") is not None and hofzone[min(max(int(round(ok.mean(0)[1] - y0)), 0), GX.shape[0] - 1), min(max(int(round(ok.mean(0)[0] - x0)), 0), GX.shape[1] - 1)]:
                pos = e_ + float(rg.uniform(*T["hof_abst"]))          # Hofblock: nur wenige Häuser
            elif T.get("paar"):
                paar ^= 1; pos = e_ + (0.0 if paar else float(rg.uniform(*T["abst"])))
            else:
                pos = e_ + float(rg.uniform(*T["abst"]))
    for line, halb in sorted(linien, key=lambda lh: -lh[1]):
        d_ = _dicht(np.asarray(line, float), 0.5)
        if len(d_) < 3: continue
        if not (((d_[:, 0] > x0) & (d_[:, 0] < x1) & (d_[:, 1] > y0) & (d_[:, 1] < y1)).any()): continue
        t_ = np.gradient(d_, axis=0); t_ /= np.maximum(np.hypot(*t_.T), 1e-9)[:, None]; n_ = np.c_[-t_[:, 1], t_[:, 0]]
        for sg in (1, -1): reihe(d_ + n_ * (halb + 0.5) * sg, n_ * sg)
    # Zeichnen
    farbe_fr = {"Kleiner Park": (P["gruen"], 0.55), "Miniwald": ("#3f6b35", 0.85), "Spielplatz": (P["hgruen"], 0.9), "Grünfläche": (P["hgruen"], 0.7)}
    w(f'<!-- Stufe e (Entwurf): Häuser in {name}, je Haus nur die Grundfläche -->')
    farbe_gb = {"Wiese": (P["hgruen"], 0.85), "Kleingärten": ("#a9bf86", 0.9), "Gärtnerei": (P["acker"], 0.9), "Wäldchen": ("#3f6b35", 0.8), "Weide": ("#b9c98f", 0.85), "Schafweide": ("#b9c98f", 0.85), "Streuobstwiese": ("#9fb87a", 0.85), "Ziegenweide": ("#c3c98a", 0.85)}
    for k, art, mk, a_ in GB:
        fig = plt.figure(); cs_ = plt.contour(gx, gy, ndimage.binary_opening(mk, iterations=1).astype(float), [0.5]); plt.close(fig)
        for sg in cs_.allsegs[0]:
            if len(sg) > 8: w(f'<path d="{poly_d(sg[::2])}" fill="{farbe_gb[art.split(" (")[0]][0]}" fill-opacity="{farbe_gb[art.split(" (")[0]][1]}" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- {art} in {name}, ca. {a_} m² (Entwurf) -->')
        # Kleingärten (Entwurf, Buch der kleinen Vereine): Hauptweg 3 m längs, Querwege 1,5 m alle 31,5 m, Parzellen ca. 11 x 15 m mit Laube 3 x 4 m
        if art.startswith("Kleingärten") and len(cs_.allsegs[0]):
            _kp = max(cs_.allsegs[0], key=len); _kP = Path(_kp); _kc = _kp.mean(0)
            _ev, _evec = np.linalg.eigh(np.cov((_kp - _kc).T)); _ku = _evec[:, -1]; _kv = np.array([-_ku[1], _ku[0]])
            _ks = (_kp - _kc) @ _ku; _kt = (_kp - _kc) @ _kv
            _kL = lambda a_, b_: _kc + _ku * a_ + _kv * b_
            _lfarbe = "#b5442e" if name == "West" else "#8a5a3c"
            _anz = 0
            _hw = [_kL(a_, 0) for a_ in np.arange(_ks.min(), _ks.max(), 2.0) if _kP.contains_point(_kL(a_, 0))]
            if len(_hw) > 1: w(f'<path d="M{_hw[0][0]:.1f},{_hw[0][1]:.1f} L{_hw[-1][0]:.1f},{_hw[-1][1]:.1f}" stroke="{P["papier"]}" stroke-width="3"/><!-- Kleingärten in {name}: Hauptweg 3 m (Entwurf) -->')
            for _q in np.arange(_ks.min() + 16.5, _ks.max() - 15, 31.5):        # Querwege
                for _sd in (1, -1):
                    _qw = [_kL(_q, _sd * b_) for b_ in np.arange(1.5, 400, 2.0)]
                    _qw = [p_ for p_ in _qw if _kP.contains_point(p_)]
                    if len(_qw) < 6: continue
                    w(f'<path d="M{_kL(_q, _sd * 1.5)[0]:.1f},{_kL(_q, _sd * 1.5)[1]:.1f} L{_qw[-1][0]:.1f},{_qw[-1][1]:.1f}" stroke="{P["papier"]}" stroke-width="1.5"/>')
                    for _r in np.arange(1.5, 400, 11.0):                         # Parzellen beiderseits des Querwegs
                        for _qs in (1, -1):
                            _ec = [_kL(_q + _qs * 0.75, _sd * _r), _kL(_q + _qs * 15.75, _sd * _r), _kL(_q + _qs * 15.75, _sd * (_r + 11)), _kL(_q + _qs * 0.75, _sd * (_r + 11))]
                            if not all(_kP.contains_point(e_) for e_ in _ec): continue
                            if any(abs(e_[0] - 12946) < 15 and abs(e_[1] - 12950) < 11 for e_ in _ec + [np.mean(_ec, 0)]): continue   # Platz für das Vereinsheim
                            w(f'<path d="M{" L".join(f"{e_[0]:.1f},{e_[1]:.1f}" for e_ in _ec)} Z" fill="none" stroke="{P["kontur"]}" stroke-width="0.3"/>')
                            _lb = [_kL(_q + _qs * 11.75, _sd * (_r + 7)), _kL(_q + _qs * 15.25, _sd * (_r + 7)), _kL(_q + _qs * 15.25, _sd * (_r + 10.5)), _kL(_q + _qs * 11.75, _sd * (_r + 10.5))]
                            w(f'<path d="M{" L".join(f"{e_[0]:.1f},{e_[1]:.1f}" for e_ in _lb)} Z" fill="{_lfarbe}" stroke="none"/>')
                            _anz += 1
            KG_PARZELLEN.append((name, round(a_ if isinstance(a_, (int, float)) else 0), _anz))
            w(f'<!-- Kleingärten in {name}: {_anz} Parzellen ca. 11 x 15 m mit Laube 3 x 4 m (Entwurf) -->')
        c_ = np.array([GX[mk].mean(), GY[mk].mean()]); txt(c_[0], c_[1] + 3, art.split(" (")[0], 8, P["schrift"])
    farbe_bu = {"Stadtwald": ("#3f6b35", 0.8), "Klosterumfeld": (P["hgruen"], 0.45), "Schulgelände": (P["papier"], 0.0)}
    for art, mk, a_ in BU:
        fig = plt.figure(); cs_ = plt.contour(gx, gy, ndimage.binary_opening(mk, iterations=1).astype(float), [0.5]); plt.close(fig)
        for sg in cs_.allsegs[0]:
            if len(sg) > 8: w(f'<path d="{poly_d(sg[::2])}" fill="{farbe_bu[art][0]}" fill-opacity="{farbe_bu[art][1]}" stroke="none"/><!-- {art} in {name}, ca. {a_} m² (Entwurf) -->')
        if art == "Stadtwald": c_ = np.array([GX[mk].mean(), GY[mk].mean()]); txt(c_[0], c_[1] - 40, art, 8, P["schrift"])
    for R in GL: w(f'<path d="{poly_d(R)}" fill="{P["hgruen"]}" fill-opacity="0.7" stroke="none"/><!-- Grünfläche zwischen den Häusern (Entwurf) -->')
    for poly, art, zug in FR:
        w(f'<path d="{poly_d(zug, False)}" fill="none" stroke="{P["papier"]}" stroke-width="3" stroke-linecap="round"/><!-- Weg zu {art} (Entwurf) -->')
        f_, o_ = farbe_fr[art]
        w(f'<path d="{poly_d(poly)}" fill="{f_}" fill-opacity="{o_}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- {art} in {name}, ca. {area(poly):.0f} m² (Entwurf) -->')
        if art in ("Spielplatz", "Miniwald", "Kleiner Park"): c_ = poly.mean(0); txt(c_[0], c_[1] + 2, art, 5, P["schrift"])
    ERSETZT_WEG.extend(np.asarray(R, float).mean(0) for R, t_ in HS if any(_MP(E_).contains_points(np.r_[np.asarray(R, float), [np.asarray(R, float).mean(0)]]).any() for E_ in ERSETZT))
    HS = [(R, t_) for R, t_ in HS if not any(_MP(E_).contains_points(np.r_[np.asarray(R, float), [np.asarray(R, float).mean(0)]]).any() for E_ in ERSETZT)]   # Einzelbauten auf mehreren Parzellen (z. B. ST-69)
    NB = [(R, t_) for R, t_ in NB if not any(_MP(E_).contains_points(np.r_[np.asarray(R, float), [np.asarray(R, float).mean(0)]]).any() for E_ in ERSETZT)]
    HS = [(_hausmass(R), t_) for R, t_ in HS]
    for typ, T in typen.items():
        d_all = " ".join(poly_d(R) for R, t_ in HS if t_ == typ)
        if d_all: w(f'<path d="{d_all}" fill="{T["farbe"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- Häuser in {name}: {T["name"]}, {sum(1 for _, t_ in HS if t_ == typ)} Häuser (Entwurf) -->')
    d_nb = " ".join(poly_d(R) for R, _ in NB)
    if d_nb: w(f'<path d="{d_nb}" fill="{P["bau"]}" fill-opacity="0.85" stroke="{P["kontur"]}" stroke-width="0.3"/><!-- Nebenhäuser in den Gärten von {name}, {len(NB)} (Entwurf) -->')
    stat = dict(nebenhaeuser=len(NB), je_typ={t: sum(1 for _, t_ in HS if t_ == t) for t in typen}, gesamt=len(HS), grundflaeche_m2=round(sum(area(R) for R, _ in HS)),
                freiraum={a: [round(area(p_)) for p_, a_, _ in FR if a_ == a] for a in sorted({a for _, a, _ in FR})}, gruenluecken=len(GL),
                ganze_bloecke={a: [a_ for _, a2, _, a_ in GB if a2 == a] for a in sorted({g[1] for g in GB})}, bloecke_um={a: a_ for a, _, a_ in BU})
    print("HAEUSER", name, json.dumps(stat, ensure_ascii=False))
    return HS, FR, GL, stat
# ---- Stufe e (Entwurf): Häuser in Süd ----
_zw = np.argwhere(Z_WOHN); _dw = np.hypot(_XX[Z_WOHN] - _c[0], _YY[Z_WOHN] - _c[1])
_dw0, _dw1 = np.percentile(_dw, 5), np.percentile(_dw, 95)
def _t_wohn(p): return (np.hypot(p[0] - _c[0], p[1] - _c[1]) - _dw0) / (_dw1 - _dw0)
def _typ_sued(p):
    if _inm(Z_BAHNHOF, p): return "bahnhof"
    if _inm(Z_KANAL, p): return "kanal"
    if _inm(Z_GEWERBE, p): return "gewerbe"
    if _inm(Z_WOHN, p):
        t = _t_wohn(p)
        return "reihe" if t < 0.08 else ("doppel" if t < 0.2 else "frei")
    return None
TYPEN_SUED = {
    "bahnhof": dict(w=(12, 16), d=(12, 16), vor=(0, 0), abst=(0, 0), farbe="#b06a4a", name="Bahnhofsviertel (neoflämische Renaissance)"),
    "kanal": dict(w=(6, 9), d=(12, 16), vor=(0, 0), abst=(0, 0), farbe="#9c7b5c", name="Kanalviertel (Grachten)"),
    "gewerbe": dict(w=(20, 40), d=(15, 25), vor=(4, 6), abst=(5, 10), farbe=P["bau"], name="Gewerbe an der Bahn"),
    "reihe": dict(w=(6, 8), d=(10, 12), vor=(3, 4), abst=(0, 0), farbe="#c4956a", name="Reihenhäuser (Colmar)"),
    "doppel": dict(w=(8, 10), d=(10, 12), vor=(4, 5), abst=(6, 10), paar=True, farbe="#c9a27a", name="Doppelhäuser (Colmar)"),
    "frei": dict(w=(9, 12), d=(10, 12), vor=(5, 8), abst=(13, 20), farbe="#d1ae86", name="freistehende Einfamilienhäuser (Colmar)"),
}
_z_bk = lambda p: _inm(Z_BAHNHOF, p) or _inm(Z_KANAL, p)
_z_frei = lambda p: _inm(Z_WOHN, p) and _t_wohn(p) >= 0.2
_z_wohn = lambda p: _inm(Z_WOHN, p)
_lin_sued = [(l_, b_ / 2) for l_, b_, _ in NET_SUED] + [(MRING, 6.0), (RINGBRUECKE, 6.0), (KANAL, 4.5)] + [(np.asarray(v, float), 7.0) for v in HAUPT.values()]
GARAGENHOEFE_SUED = [["reihe", [[12536.0, 11627.4], [12555.4, 11656.5], [12532.9, 11676.3], [12513.5, 11647.2]], [[12558.9, 11626.6], [12562.2, 11631.5], [12547.0, 11644.8], [12543.7, 11639.8]]], ["reihe", [[11736.5, 11694.1], [11709.6, 11716.5], [11689.6, 11694.0], [11716.5, 11671.6]], [[11739.3, 11719.1], [11734.7, 11722.9], [11720.4, 11706.8], [11725.0, 11703.0]]], ["reihe", [[11584.2, 11700.6], [11552.9, 11716.2], [11538.3, 11690.0], [11569.6, 11674.3]], [[11580.6, 11723.9], [11575.2, 11726.6], [11565.6, 11709.3], [11571.0, 11706.6]]], ["reihe", [[11358.4, 11544.7], [11329.3, 11564.1], [11347.7, 11587.8], [11376.8, 11568.3]], [[11333.8, 11536.6], [11328.8, 11539.9], [11341.7, 11556.4], [11346.6, 11553.1]]], ["reihe", [[11463.1, 11641.2], [11449.3, 11609.1], [11476.1, 11595.7], [11489.9, 11627.8]], [[11439.3, 11636.9], [11437.0, 11631.4], [11455.4, 11622.2], [11457.8, 11627.7]]], ["reihe", [[12436.4, 11691.8], [12446.0, 11725.4], [12418.2, 11736.6], [12408.6, 11702.9]], [[12453.7, 11700.4], [12455.4, 11706.2], [12441.6, 11711.7], [12439.9, 11705.9]]], ["reihe", [[12362.0, 11728.5], [12362.0, 11763.5], [12332.0, 11763.5], [12332.0, 11728.5]], [[12382.0, 11743.0], [12382.0, 11749.0], [12361.5, 11749.0], [12361.5, 11743.0]]], ["reihe", [[11537.0, 11475.8], [11512.3, 11500.5], [11493.9, 11476.8], [11518.6, 11452.1]], [[11539.3, 11502.1], [11535.1, 11506.4], [11522.2, 11489.9], [11526.5, 11485.6]]], ["reihe", [[11477.5, 11515.8], [11445.3, 11529.6], [11434.2, 11501.8], [11466.3, 11488.0]], [[11471.5, 11539.9], [11466.0, 11542.3], [11458.4, 11523.4], [11464.0, 11521.1]]], ["reihe", [[11613.4, 11503.4], [11596.0, 11473.0], [11622.8, 11459.5], [11640.2, 11489.9]], [[11588.1, 11499.8], [11585.1, 11494.6], [11603.6, 11485.3], [11606.6, 11490.5]]], ["reihe", [[11507.9, 11409.2], [11478.8, 11389.8], [11462.1, 11414.8], [11491.3, 11434.2]], [[11506.8, 11384.7], [11501.8, 11381.3], [11490.6, 11398.2], [11495.6, 11401.6]]], ["reihe", [[12396.2, 11613.0], [12371.5, 11637.7], [12394.9, 11656.5], [12419.6, 11631.7]], [[12373.9, 11613.6], [12369.7, 11617.9], [12382.1, 11627.8], [12386.4, 11623.6]]], ["reihe", [[11721.2, 11600.0], [11691.2, 11582.0], [11707.8, 11557.0], [11737.8, 11575.0]], [[11697.7, 11609.0], [11692.6, 11605.9], [11703.9, 11589.0], [11709.0, 11592.1]]], ["reihe", [[11635.5, 11595.0], [11608.6, 11572.6], [11588.8, 11595.1], [11615.7, 11617.5]], [[11637.3, 11570.9], [11632.6, 11567.1], [11619.4, 11582.2], [11624.0, 11586.1]]], ["reihe", [[11415.1, 11544.7], [11395.7, 11515.6], [11419.3, 11497.2], [11438.8, 11526.3]], [[11390.9, 11545.2], [11387.6, 11540.2], [11404.1, 11527.4], [11407.4, 11532.3]]], ["reihe", [[12316.4, 11753.5], [12294.6, 11780.8], [12319.5, 11797.5], [12341.4, 11770.1]], [[12290.9, 11753.8], [12287.1, 11758.5], [12304.0, 11769.8], [12307.8, 11765.1]]], ["reihe", [[11732.0, 11553.5], [11732.0, 11518.5], [11702.0, 11518.5], [11702.0, 11553.5]], [[11752.0, 11539.0], [11752.0, 11533.0], [11731.5, 11533.0], [11731.5, 11539.0]]], ["reihe", [[11581.8, 11536.0], [11557.0, 11560.8], [11535.8, 11539.5], [11560.5, 11514.8]], [[11585.9, 11560.6], [11581.6, 11564.9], [11566.9, 11550.1], [11571.1, 11545.9]]], ["reihe", [[11678.2, 11483.1], [11646.9, 11498.7], [11632.3, 11472.5], [11663.6, 11456.8]], [[11674.6, 11506.4], [11669.2, 11509.1], [11659.6, 11491.8], [11665.0, 11489.1]]], ["reihe", [[12468.0, 11558.3], [12468.0, 11593.3], [12497.9, 11596.0], [12497.9, 11561.0]], [[12448.0, 11571.0], [12448.0, 11577.0], [12468.5, 11578.8], [12468.5, 11572.8]]], ["doppel", [[11736.7, 11870.9], [11732.4, 11836.2], [11702.9, 11841.5], [11707.2, 11876.3]], [[11754.8, 11852.9], [11754.0, 11846.9], [11733.7, 11850.6], [11734.4, 11856.6]]], ["doppel", [[11677.2, 11752.6], [11658.7, 11782.3], [11632.9, 11766.9], [11651.5, 11737.2]], [[11687.2, 11775.5], [11684.1, 11780.6], [11665.9, 11769.7], [11669.1, 11764.7]]], ["doppel", [[11605.9, 11853.0], [11577.4, 11873.3], [11559.0, 11849.6], [11587.5, 11829.3]], [[11606.6, 11877.5], [11601.7, 11881.0], [11588.9, 11864.5], [11593.8, 11861.0]]], ["doppel", [[11500.1, 11749.2], [11477.4, 11775.8], [11454.8, 11756.1], [11477.6, 11729.5]], [[11505.5, 11773.2], [11501.6, 11777.7], [11486.4, 11764.5], [11490.3, 11759.9]]], ["doppel", [[11462.3, 11792.5], [11443.7, 11822.2], [11418.8, 11805.5], [11437.3, 11775.9]], [[11471.1, 11815.8], [11467.9, 11820.9], [11451.0, 11809.6], [11454.2, 11804.5]]], ["doppel", [[11450.2, 11697.7], [11420.6, 11716.2], [11404.7, 11690.8], [11434.4, 11672.2]], [[11447.7, 11721.0], [11442.6, 11724.2], [11432.6, 11708.1], [11437.7, 11704.9]]], ["doppel", [[11393.0, 11727.7], [11360.3, 11740.0], [11346.9, 11713.1], [11379.6, 11700.8]], [[11388.5, 11750.8], [11382.9, 11752.9], [11373.6, 11734.4], [11379.2, 11732.3]]], ["doppel", [[11336.1, 11608.2], [11315.1, 11636.2], [11291.1, 11618.2], [11312.1, 11590.2]], [[11342.6, 11631.2], [11339.0, 11636.0], [11323.4, 11624.3], [11327.0, 11619.5]]], ["doppel", [[11319.8, 11708.0], [11297.0, 11734.6], [11321.0, 11752.6], [11343.8, 11726.0]], [[11295.2, 11707.6], [11291.2, 11712.2], [11306.8, 11723.9], [11310.8, 11719.3]]], ["doppel", [[11622.0, 11786.9], [11601.7, 11758.4], [11625.4, 11740.0], [11645.7, 11768.5]], [[11597.5, 11787.6], [11594.0, 11782.7], [11610.5, 11769.9], [11614.0, 11774.8]]], ["doppel", [[11271.8, 11680.1], [11249.1, 11653.5], [11273.6, 11636.3], [11296.4, 11662.9]], [[11245.0, 11681.2], [11241.1, 11676.7], [11258.9, 11664.2], [11262.8, 11668.8]]], ["doppel", [[12481.2, 11802.8], [12495.4, 11834.8], [12468.6, 11848.2], [12454.4, 11816.3]], [[12505.1, 11807.1], [12507.6, 11812.6], [12489.1, 11821.8], [12486.7, 11816.3]]], ["doppel", [[12357.6, 11852.4], [12361.4, 11887.1], [12331.5, 11889.6], [12327.7, 11854.8]], [[12380.1, 11865.0], [12380.8, 11871.0], [12359.3, 11872.8], [12358.7, 11866.8]]], ["doppel", [[12336.3, 11904.1], [12340.6, 11938.8], [12370.1, 11933.5], [12365.8, 11898.7]], [[12318.2, 11922.1], [12319.0, 11928.1], [12339.3, 11924.4], [12338.6, 11918.4]]]]   # (Entwurf) 34 Garagenhöfe 35 x 30 m mit Zufahrt 6 m, gemessen hinter den Reihen- und Doppelhausreihen
GARAGENHOEFE_SUED = [g_ for g_ in GARAGENHOEFE_SUED if not _MP(GRUNDSCHULE_GF3).contains_point(np.asarray(g_[1], float).mean(0))]   # Platz der dritten Grundschule Gartenfeld (Entwurf)
# ST-67 Lichtspielhaus: Nordseite des Bahnhofsplatzes an der Ostecke der De-la-Haye-Straße, Eckgrundstück 30 x 50 m, runde Ecke R 7 m
_kx0 = float(BAHNHOF[0]) + 6.5; _ky1 = float(BHF_PLATZ[:, 1].min())
KINO = np.array([(_kx0, _ky1 - 50.0), (_kx0 + 30.0, _ky1 - 50.0), (_kx0 + 30.0, _ky1)] + [(_kx0 + 7 + 7 * np.cos(t_), _ky1 - 7 + 7 * np.sin(t_)) for t_ in np.linspace(np.pi / 2, np.pi, 9)], float)
# ST-69 Lager 9 (bestätigt 20.12.2026): Speicher um 1700, 22 x 36 m an der Ecke Idriskai/Krangasse, Front nach Westen (Westnordwest) zum Kai, Langseite an der Krangasse
_l9u = np.array([-25.0, 41.0]) / np.hypot(-25.0, 41.0); _l9n = np.array([_l9u[1], -_l9u[0]])          # u: Kai nach Süden, n: vom Kai nach Osten
_l9p = np.array([12234.0, 11587.0]) + _l9n * 4.5 - _l9u * 3.0                                      # Südwestecke: 4 m Kai und 0,5 m Abstand, 2,5 m Krangasse und 0,5 m
LAGER9 = np.array([_l9p, _l9p - _l9u * 22.0, _l9p - _l9u * 22.0 + _l9n * 36.0, _l9p + _l9n * 36.0])
ERSETZT.append(LAGER9)                                                                             # Häuser an seiner Stelle entfallen erst nach dem Würfeln, damit alle übrigen bleiben
# ST-71 Naturkundemuseum (Entwurf 26.12.2026): erster Block des Bahnhofsviertels westlich der Herluinstraße vor dem Südtor,
# Grundstück ca. 78 x 112 m (Rhiannonring, Herluinstraße, Lauchgasse, Rotkohlstraße), Bau 58 x 42 m um einen Lichthof 30 x 14 m,
# 8 m hinter dem Ring, je 10 m von Herluinstraße und Rotkohlstraße; Eckturm 7 x 7 m an der Nordostecke, 1,5 m vor beide Fronten
def _schnitt71(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    for p0, p1 in zip(a[:-1], a[1:]):
        for q0, q1 in zip(b[:-1], b[1:]):
            d = (p1 - p0)[0] * (q1 - q0)[1] - (p1 - p0)[1] * (q1 - q0)[0]
            if abs(d) < 1e-9: continue
            t = ((q0 - p0)[0] * (q1 - q0)[1] - (q0 - p0)[1] * (q1 - q0)[0]) / d
            u_ = ((q0 - p0)[0] * (p1 - p0)[1] - (q0 - p0)[1] * (p1 - p0)[0]) / d
            if 0 <= t <= 1 and 0 <= u_ <= 1: return p0 + t * (p1 - p0), (q1 - q0) / np.hypot(*(q1 - q0))
    raise ValueError("Ring und Südachse schneiden sich nicht")
_m71p, _m71u = _schnitt71(HAUPT["Rhiannonring"], HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"])
if _m71u[1] < 0: _m71u = -_m71u                                    # u: längs der Herluinstraße nach Süden
_m71n = np.array([_m71u[1], -_m71u[0]])                            # n: quer nach Westen
if _m71n[0] > 0: _m71n = -_m71n
def _m71(a, b): return _m71p + _m71u * a + _m71n * b                # a nach Süden ab Ringmitte, b nach Westen ab Achsmitte
def _m71r(a0, a1, b0, b1): return np.array([_m71(a0, b0), _m71(a1, b0), _m71(a1, b1), _m71(a0, b1)])
MUSEUM71_GRUND = _m71r(6.0, 118.0, 6.0, 84.0)                     # Grundstück 112 x 78 m hinter Ring (6 m) und Herluinstraße (6 m)
MUSEUM71 = _m71r(14.0, 56.0, 16.0, 74.0)                           # Bau 42 x 58 m
MUSEUM71_HOF = _m71r(28.0, 42.0, 30.0, 60.0)                       # Lichthof 14 x 30 m
MUSEUM71_TURM = _m71r(12.5, 19.5, 14.5, 21.5)                      # Eckturm 7 x 7 m, 1,5 m vor beide Fronten
ERSETZT.append(MUSEUM71_GRUND)
_sperr_sued = [BHF_PLATZ, KINO, MUSEUM71_GRUND] + [np.asarray(h_[1]) for h_ in GARAGENHOEFE_SUED] + [np.asarray(h_[2]) for h_ in GARAGENHOEFE_SUED] + [np.asarray(sg) for sg, _ in GRUEN] + [R for st, _, R in EINRICHTUNGEN if st == "Süd"]
HAEUSER_SUED, FREIRAUM_SUED, GRUENLUECKEN_SUED, STAT_SUED = _bebauen("Süd", SUED_M & ~Z_BAHNGELAENDE, _lin_sued, _sperr_sued, [Z_BAHNGELAENDE], _typ_sued, TYPEN_SUED,
    [("Spielplatz", _z_bk, 4, 14.0, 180.0, 18.0), ("Grünfläche", _z_bk, 4, 12.0, 150.0, 18.0),
     ("Kleiner Park", _z_frei, 5, 35.0, 250.0, 20.0), ("Miniwald", _z_frei, 6, 22.0, 200.0, 20.0), ("Spielplatz", _z_wohn, 4, 14.0, 220.0, 20.0)],
    20261118, gruenluecke=("frei", 0.15, (20, 30)),
    ganze_bloecke=[("Wiese", _z_frei, 5, 300.0), ("Kleingärten", _z_frei, 3, 300.0), ("Gärtnerei", _z_frei, 1, 300.0)], bloecke_um=[(GRUNDSCHULE_GF3, "Schulgelände")])
for _typ_g, _hof, _zuf in GARAGENHOEFE_SUED:
    _hof = np.asarray(_hof); _zuf = np.asarray(_zuf)
    w(f'<path d="{poly_d(_zuf)}" fill="{P["weg"]}" stroke="none"/><!-- Zufahrt zum Garagenhof 6 m (Entwurf) -->')
    w(f'<path d="{poly_d(_hof)}" fill="{P["weg"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- Garagenhof der {"Reihenhäuser" if _typ_g == "reihe" else "Doppelhäuser"} 35 x 30 m (Entwurf) -->')
    _a, _b, _c, _d = _hof; _t = (_b - _a) / np.hypot(*(_b - _a)); _n = (_d - _a) / np.hypot(*(_d - _a))
    for _off in (0.0, 24.0):                                          # zwei Zeilen mit je 10 Garagen 3 x 6 m, dazwischen Fahrgasse
        _z = np.array([_a + _t * 2.5 + _n * _off, _a + _t * 32.5 + _n * _off, _a + _t * 32.5 + _n * (_off + 6), _a + _t * 2.5 + _n * (_off + 6)])
        w(f'<path d="{poly_d(_z)}" fill="#b06a4a" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="0.3"/><!-- Garagenzeile, 10 Garagen 3 x 6 m, Backstein, Satteldach, Holztore in Tiefgrün (Entwurf) -->')
# ---- Stufe e (Entwurf): Häuser in West — Trelleborg aufgelockert ----
def _typ_west(p):
    if _inm(Z_W_HAUPT, p): return "zwei"
    if _inm(Z_W_WOHN, p): return "frei"
    return None
TYPEN_WEST = {
    "zwei": dict(w=(12, 16), d=(10, 12), vor=(3, 4), abst=(6, 10), farbe="#c98a6a", name="Zwei- und Dreifamilienhäuser an der Westachse (Trelleborg)"),
    "frei": dict(w=(11, 15), d=(7, 9), vor=(3, 5), abst=(10, 16), neben=((4, 6), (3, 4), (6, 12)), farbe="#d9a679", name="Straßen- und Fischerhäuser (Trelleborg)"),
}
_z_wefh = lambda p: _inm(Z_W_WOHN, p)
_lin_west = [(l_, b_ / 2) for l_, b_, _ in NET_WEST + NET_SUED + NET_NW] + [(MRING, 6.0), (KANAL, 4.5)] + [(np.asarray(v, float), 7.0) for v in HAUPT.values()]
_sperr_west = [SCHULZENTRUM, SUPERMARKT] + [np.asarray(sg) for sg, _ in GRUEN_W] + [R for st, _, R in EINRICHTUNGEN if st == "West"]
HAEUSER_WEST, FREIRAUM_WEST, GRUENLUECKEN_WEST, STAT_WEST = _bebauen("West", WEST_M, _lin_west, _sperr_west, [], _typ_west, TYPEN_WEST,
    [("Kleiner Park", _z_wefh, 5, 35.0, 250.0, 20.0), ("Miniwald", _z_wefh, 6, 22.0, 200.0, 20.0), ("Spielplatz", _z_wefh, 4, 14.0, 220.0, 20.0)],
    20261119, gruenluecke=("frei", 0.15, (20, 30)),
    ganze_bloecke=[("Wiese", _z_wefh, 2, 300.0), ("Kleingärten", _z_wefh, 2, 300.0), ("Gärtnerei", _z_wefh, 1, 300.0)])
# ---- Stufe e (Entwurf): Häuser in Nordwest — Cottages nach Bibury auf großen Grundstücken ----
TYPEN_NW = {"frei": dict(w=(9, 12), d=(6, 8), vor=(6, 10), abst=(20, 30), neben=((4, 6), (3, 5), (8, 16)), farbe="#d8c39a", name="Cottages (Bibury)")}
_z_nw = lambda p: _inm(Z_NW_WOHN, p)
_lin_nw = [(l_, b_ / 2) for l_, b_, _ in NET_NW + NET_WEST + NET_N] + [(MRING, 6.0), (KANAL, 4.5)] + [(np.asarray(v, float), 7.0) for v in HAUPT.values()]
_sperr_nw = [STADTVERWALTUNG, KRANKENHAUS, RETTUNGSWACHE, PFLEGEHEIM_NW, HAUPTFRIEDHOF, FW_NW_SPERR] + [np.asarray(sg) for sg, _ in GRUEN_NW] + [R for st, _, R in EINRICHTUNGEN if st == "Nordwest"]
_gegen_nw = _poly_m(HAUPTFRIEDHOF) | (_poly_m(LA_STADION) if LA_STADION is not None else False)
_d_gegen_nw = ndimage.distance_transform_edt(~_gegen_nw) * _rs                  # gegenüber Hauptfriedhof und Leichtathletikstadion keine Häuser
_typ_nw = lambda p: "frei" if (_z_nw(p) and not (_inm(_d_gegen_nw < 70, p))) else None
_gs_nw = [R for st, art, R in EINRICHTUNGEN if st == "Nordwest" and art == "Grundschule"]
_bu_nw = ([(KLOSTER, "Klosterumfeld")] if KLOSTER is not None else []) + [(R, "Stadtwald") for R in _gs_nw]
HAEUSER_NW, FREIRAUM_NW, GRUENLUECKEN_NW, STAT_NW = _bebauen("Nordwest", NW_M, _lin_nw, _sperr_nw, [], _typ_nw, TYPEN_NW,
    [("Kleiner Park", _z_nw, 5, 35.0, 250.0, 20.0), ("Miniwald", _z_nw, 6, 22.0, 200.0, 20.0), ("Spielplatz", _z_nw, 4, 14.0, 220.0, 20.0)],
    20261120, gruenluecke=("frei", 0.15, (20, 30)), ganze_bloecke=[("Wiese", _z_nw, 6, 300.0)], bloecke_um=_bu_nw)
# ---- Stufe e: Mönchsufer 54 — der alte Anbau mit dem Esszimmer an der Nordseite (Hausbuch Mönchsufer 54) ----
_m54 = np.asarray(min(HAEUSER_NW, key=lambda h_: float(np.hypot(*(np.asarray(h_[0], float).mean(0) - (10243.0, 10320.0)))))[0], float)
_m54c = _m54.mean(0)
_m54k = [(_m54[i_], _m54[(i_ + 1) % len(_m54)]) for i_ in range(len(_m54))]
_m54n = min(sorted(_m54k, key=lambda k_: -float(np.hypot(*(k_[1] - k_[0]))))[:2], key=lambda k_: float((k_[0][1] + k_[1][1]) / 2))   # lange Kante nach Norden
_a, _b = sorted(_m54n, key=lambda q_: float(q_[0]))                               # von West nach Ost
_u = (_b - _a) / np.hypot(*(_b - _a)); _nv = np.array([_u[1], -_u[0]])
if np.dot(_nv, _a - _m54c) < 0: _nv = -_nv                                         # Normale zeigt vom Haus weg nach Norden
_L = float(np.hypot(*(_b - _a)))
ANBAU_M54 = np.array([_a + _u * (_L - 5.0), _b, _b + _nv * 5.5, _a + _u * (_L - 5.0) + _nv * 5.5])
w(f'<path d="{poly_d(ANBAU_M54)}" fill="{TYPEN_NW["frei"]["farbe"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- Mönchsufer 54: Anbau mit dem Esszimmer, 5 x 5,5 m, an der Nordseite des Cottages -->')
# ---- Stufe e (Entwurf): Häuser in Nord — Steinhäuser nach Corfe Castle und Castleton ----
TYPEN_N = {
    "zwei": dict(w=(11, 14), d=(9, 11), vor=(4, 6), abst=(10, 15), farbe="#a7a39a", name="Ein- und Zweifamilienhäuser an der Nordachse (Stein)"),
    "frei": dict(w=(9, 13), d=(6, 8), vor=(6, 10), abst=(30, 40), neben=((5, 8), (4, 5), (8, 16)), hof_abst=(70, 100), farbe="#bdb8ad", name="Steinhäuser (Corfe Castle und Castleton)"),
}
_gegen_n = _poly_m(ARENAPARK) | _poly_m(HALLENBAD) | _poly_m(FREIBAD)
_d_gegen_n = ndimage.distance_transform_edt(~_gegen_n) * _rs                    # um den Arenapark keine Häuser
_d_bw_n = _dist_m(BURGWEG)                                                      # am Burgweg keine Häuser
def _typ_n(p):
    if _inm(_d_gegen_n < 90, p) or _inm(_d_bw_n < 30, p): return None
    if _inm(Z_N_HAUPT, p): return "zwei"
    if _inm(Z_N_WOHN, p): return "frei"
    return None
_z_n = lambda p: _inm(Z_N_WOHN, p)
_lin_n = [(l_, b_ / 2) for l_, b_, _ in NET_N + NET_NW + NET] + [(MRING, 6.0)] + [(np.asarray(v, float), 7.0) for v in HAUPT.values()]
_krN = np.asarray(next(R for st, a, R in EINRICHTUNGEN if st == "Nord" and a == "Kirche mit Kirchhof"), float)
_dpx, _dpy = float(_krN[:, 0].mean()), float(_krN[:, 1].max()) + 17.0        # Dónalsplatz südlich vor dem Friedhofstor, jenseits der Wohnstraße (Entwurf)
DONALSPLATZ = np.array([(_dpx - 30, _dpy), (_dpx + 30, _dpy), (_dpx + 30, _dpy + 30), (_dpx - 30, _dpy + 30)])
_sperr_n = [DONALSPLATZ, ARENAPARK, HALLENBAD, FREIBAD, PARKPLATZ_ARENA, POLIZEI, STADTVERWALTUNG, GRUNDSCHULE_N, BURG_PH] + [np.asarray(sg) for sg, _ in GRUEN_N] + [R for st, _, R in EINRICHTUNGEN if st == "Nord"]
HAEUSER_N, FREIRAUM_N, GRUENLUECKEN_N, STAT_N = _bebauen("Nord", N_M, _lin_n, _sperr_n, [Z_BURG], _typ_n, TYPEN_N,
    [("Kleiner Park", _z_n, 5, 35.0, 250.0, 20.0), ("Miniwald", _z_n, 6, 22.0, 200.0, 20.0), ("Spielplatz", _z_n, 4, 14.0, 220.0, 20.0)],
    20261121, gruenluecke=("frei", 0.12, (25, 35)),
    ganze_bloecke=[("Wiese", _z_n, 4, 300.0), ("Wäldchen", _z_n, 3, 300.0), ("Weide", _z_n, 3, 300.0)],
    halbe_bloecke=[("Wiese", _z_n, 2, 250.0), ("Weide", _z_n, 2, 250.0)],
    hof_bloecke=[("Schafweide", _z_n, 2, 250.0, 26.0), ("Streuobstwiese", _z_n, 2, 250.0, 26.0)])
# ---- Stufe e (Entwurf): Häuser in Ost — innen Fachwerk nach Monreal, außen verstreute Holzhäuser nach Undredal ----
TYPEN_O = {
    "fach": dict(w=(8, 11), d=(9, 12), vor=(4, 8), abst=(30, 40), neben=((4, 6), (3, 4), (8, 16)), farbe="#c47a5a", name="Fachwerkhäuser (Monreal)"),
    "holz": dict(w=(8, 11), d=(6, 8), vor=(4, 8), abst=(50, 80), neben=((5, 7), (4, 5), (8, 16)), hof_abst=(90, 140), farbe="#d7a24a", name="Holzhäuser (Undredal)"),
}
_gegen_o = _poly_m(STADION_ALT) | _poly_m(FESTWIESE_ALT)
_d_gegen_o = ndimage.distance_transform_edt(~_gegen_o) * _rs                    # um Stadion und Festwiese keine Häuser
_o_in = lambda p: _MRP.contains_point(p)
def _typ_o(p):
    if _inm(_d_gegen_o < 110, p) or not _inm(Z_O_WOHN, p): return None
    return "fach" if _o_in(p) else "holz"
_z_oi = lambda p: _inm(Z_O_WOHN, p) and _o_in(p)
_z_oa = lambda p: _inm(Z_O_WOHN, p) and not _o_in(p)
_lin_o = [(l_, b_ / 2) for l_, b_, _ in NET + NET_N] + [(MRING, 6.0)] + [(np.asarray(v, float), 7.0) for v in HAUPT.values()]
_krO = np.asarray(next(R for st, a, R in EINRICHTUNGEN if st == "Ost" and a == "Kirche mit Kirchhof"), float)
_kuO = (_krO[1] - _krO[0]) / np.hypot(*(_krO[1] - _krO[0])); _kvO = (_krO[3] - _krO[0]) / np.hypot(*(_krO[3] - _krO[0]))
_torO = _krO[0] + _kuO * np.hypot(*(_krO[1] - _krO[0])) / 2
_epc = _torO - _kvO * 32.0                                                   # Eannaplatz vor dem Friedhofstor, jenseits der Wohnstraße (Entwurf)
EANNAPLATZ = np.array([_epc - _kuO * 30 - _kvO * 15, _epc + _kuO * 30 - _kvO * 15, _epc + _kuO * 30 + _kvO * 15, _epc - _kuO * 30 + _kvO * 15])
_sperr_o = [EANNAPLATZ, FEUERWACHE, STADION_ALT, FESTWIESE_ALT] + [np.asarray(sg) for sg, _ in GRUEN_O] + [R for st, _, R in EINRICHTUNGEN if st == "Ost"]
HAEUSER_O, FREIRAUM_O, GRUENLUECKEN_O, STAT_O = _bebauen("Ost", O_M, _lin_o, _sperr_o, [], _typ_o, TYPEN_O,
    [("Kleiner Park", _z_oi, 3, 35.0, 250.0, 20.0), ("Miniwald", _z_oi, 3, 22.0, 200.0, 20.0), ("Spielplatz", _z_oi, 2, 14.0, 220.0, 20.0),
     ("Kleiner Park", _z_oa, 2, 35.0, 250.0, 20.0), ("Spielplatz", _z_oa, 2, 14.0, 220.0, 20.0)],
    20261122, gruenluecke=("fach", 0.12, (25, 35)),
    ganze_bloecke=[("Wiese", _z_oi, 2, 250.0), ("Streuobstwiese", _z_oi, 2, 250.0),
                   ("Wiese", _z_oa, 3, 220.0), ("Weide", _z_oa, 2, 220.0), ("Wäldchen", _z_oa, 2, 220.0)],
    halbe_bloecke=[("Wiese", _z_oi, 1, 220.0), ("Streuobstwiese", _z_oi, 1, 220.0)],
    hof_bloecke=[("Ziegenweide", _z_oa, 3, 200.0, 26.0), ("Schafweide", _z_oa, 3, 200.0, 26.0)],
    mitte_bloecke=[("Wiese", _z_oa, 2, 200.0, "holz"), ("Wäldchen", _z_oa, 1, 200.0, "holz")])
print("LUECKEN", json.dumps(dict(kita_alt=None if KITA_ALT is None else round(area(KITA_ALT[0])), kita_alt_mitte=None if KITA_ALT is None else [round(float(v)) for v in KITA_ALT[1]],
                                 wt_gelaende=round(HB_HOEHE), wt_frei_m=round(WT_FREI), wt_mitte=[round(float(v)) for v in WASSERTURM], burgweg_m=round(length(BURGWEG)), burgweg_steigung_max=round(float(np.max(np.abs(np.diff(ndimage.map_coordinates(hs, [BURGWEG[::4, 1] / G, BURGWEG[::4, 0] / G], order=1))) / 20.0)) * 100, 1), burg_zum_rand_m=round(float(np.hypot(*(np.asarray(CITY) - np.array(BURG)).T).min())),
                                 altstadt_max=round(float(np.max(hs[m_alt]))), stadt_max=round(float(np.max(hs[m_cityb]))))))
print("EINRICHTUNGEN", json.dumps([(st, art, round(area(r))) for st, art, r in EINRICHTUNGEN], ensure_ascii=False))
_ue = [(EINRICHTUNGEN[i][1], EINRICHTUNGEN[j][1]) for i in range(len(EINRICHTUNGEN)) for j in range(i + 1, len(EINRICHTUNGEN)) if (_poly_m(EINRICHTUNGEN[i][2]) & _poly_m(EINRICHTUNGEN[j][2])).any()]
print("UEBERLAPPUNG", _ue)
print("ANLAGEN", json.dumps(dict(wertstoffhof_m2=round(area(WERTSTOFFHOF)), umspannwerk_m2=round(area(UMSPANNWERK)), abstand_stadtrand_m=ANL_ABST)))
NET_O = NET
strasse(MRING, 12, P["papier"], kommentar="Aubry-Ring 12 m (Entwurf)")
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Süd — Bahnhof mit Bahnhofsplatz (ST-23), Kirche (ST-24), Brücke des Aubry-Rings (ST-25) ----
w('<!-- Grundrisse der fertigen Bauwerke, Süd (Gebäudeführer ST-23 bis ST-25), 1 Einheit = 1 m (Entwurf) -->')
def _re(x0, x1, y0, y1): return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
_cx = float(BAHNHOF[0])
BHF_Y = BHF_STR_Y + BHF_STR_B / 2 + 7.0                          # Front des Mittelbaus: Straße am Bahnhof, dann Vorfeld 7 m (vor den Flügeln 9 m)
_yf = BHF_Y; _yw = _yf + 2.0; _yh = _yf + 34.0                   # Flügel 2 m hinter dem Mittelbau; Rückseite des Empfangsgebäudes
_pn, _ps = float(BHF_PLATZ[:, 1].min()), BHF_STR_Y - BHF_STR_B / 2    # Bahnhofsplatz: Nordkante bis an die Straße am Bahnhof
_pw, _po = float(BHF_PLATZ[:, 0].min()), float(BHF_PLATZ[:, 0].max())
# ST-63 Grand Hôtel de la Gare (Entwurf): Nordseite des Bahnhofsplatzes, Westecke der Bahnhofstraße (De-la-Haye-Straße), U-Form 60 x 40 m, Flügel 13 m, Lichthof nach Norden offen
_hx1 = float(BAHNHOF[0]) - 6.0; _hx0 = _hx1 - 60.0; _hy1 = float(BHF_PLATZ[:, 1].min()); _hy0 = _hy1 - 40.0
_g(_re(_hx0, _hx1, _hy0, _hy1), P["bau"], "ST-63 Grand Hôtel de la Gare, U-Form 60 x 40 m, 120 Zimmer", 1.0, 0.6)
_g(_re(_hx0 + 13.0, _hx1 - 13.0, _hy0, _hy1 - 13.0), P["papier"], "ST-63 Lichthof 34 x 27 m", 1.0, 0.4)
_pkt((_hx1 - 4.5, _hy1 - 4.5), 4.5, P["bau"], "ST-63 Eckturm an der Platzecke, Durchmesser 9 m")
_g(KINO, P["bau"], "ST-67 Lichtspielhaus, Eckgrundstück 30 x 50 m, runde Ecke R 7 m, drei Säle mit 424 Plätzen, Art déco 1927", 1.0, 0.6)
_g(_re(_kx0 + 12.0, _kx0 + 30.0, _ky1 - 44.0, _ky1 - 14.0), P["papier"], "ST-67 Saal 1, 18 x 30 m, Tonnendach aus Kupfer", 0.0, 0.4, "2 1.5")
_g(_re(_kx0, _kx0 + 12.0, _ky1 - 50.0, _ky1 - 24.0), P["papier"], "ST-67 Seitenflügel 1956 mit Saal 2 (Jadesaal) und Saal 3 (Studio), Gang 1,8 m", 0.0, 0.4, "2 1.5")
_g(_re(_kx0 + 13.0, _kx0 + 30.0, _ky1, _ky1 + 4.0), P["papier"], "ST-67 Vordach mit Programmtafeln, um die Ecke gezogen", 0.0, 0.4, "2 1.5")
txt(_kx0 + 15.0, _ky1 - 28.0, "Lichtspielhaus", 9, P["schrift"], italic=True)
_g(LAGER9, P["bau"], "ST-69 Lager 9, Speicher um 1700, 22 x 36 m, drei Treppengiebel zum Idriskai, Langseite an der Krangasse; Konzerte und Clubnächte", 1.0, 0.6)
_g(MUSEUM71_GRUND, P["hgruen"], "ST-71 Naturkundemuseum: Grundstück 78 x 112 m mit Museumsgarten, Gitter auf Kalksteinsockel", 0.7, 0.6)
_g(_m71r(70.0, 80.0, 52.0, 70.0), P["wasser"], "ST-71 Teich im Museumsgarten 18 x 10 m", 0.9, 0.4)
_g(_m71r(98.0, 112.0, 60.0, 80.0), P["weg"], "ST-71 Wirtschaftshof 20 x 14 m mit Zufahrt von der Lauchgasse", 0.9, 0.4)
_g(MUSEUM71, P["bau"], "ST-71 Naturkundemuseum, 58 x 42 m um den Lichthof, Flügel 14 m, Traufe 14 m, First ca. 21 m, neoflämische Renaissance 1906-1909", 1.0, 0.6)
_g(MUSEUM71_HOF, P["papier"], "ST-71 Lichthof 30 x 14 m unter Glasdach, Scheitel ca. 18 m", 1.0, 0.4)
_g(MUSEUM71_TURM, P["bau"], "ST-71 Eckturm 7 x 7 m, Spitzhelm ca. 30 m, Wetterfahne ca. 31,5 m", 1.0, 0.6)
_g(_m71r(6.9, 13.2, 41.0, 49.0), P["papier"], "ST-71 Podest und Freitreppe vor dem Portal, neun Stufen", 0.9, 0.4)
_g(_m71r(9.2, 12.6, 50.0, 65.0), P["weg"], "ST-71 Rampe in vier Läufen zu 6 m, zwei Bahnen", 0.9, 0.4)
_g(_m71r(13.2, 14.0, 38.0, 52.0), P["bau"], "ST-71 Mittelrisalit 14 m, 0,8 m vorgezogen", 1.0, 0.4)
for _b71 in (27.0, 63.0):                                          # Seitenrisalite an Ring- und Gartenfront
    _g(_m71r(13.4, 14.0, _b71 - 3.7, _b71 + 3.7), P["bau"], "ST-71 Seitenrisalit zum Ring, 7,3 m, 0,6 m vorgezogen", 1.0, 0.4)
    _g(_m71r(56.0, 56.6, _b71 - 3.7, _b71 + 3.7), P["bau"], "ST-71 Seitenrisalit zum Garten, 7,3 m, 0,6 m vorgezogen", 1.0, 0.4)
for _a71 in (25.5, 44.5):                                          # Seitenrisalite an Ost- und Westfront
    _g(_m71r(_a71 - 3.8, _a71 + 3.8, 15.4, 16.0), P["bau"], "ST-71 Seitenrisalit zur Herluinstraße, 7,6 m", 1.0, 0.4)
    _g(_m71r(_a71 - 3.8, _a71 + 3.8, 74.0, 74.6), P["bau"], "ST-71 Seitenrisalit nach Westen, 7,6 m", 1.0, 0.4)
_g(_m71r(56.0, 60.5, 35.0, 55.0), P["papier"], "ST-71 Arkade 20 x 4,5 m vor dem Gartensaal, darüber die Terrasse", 1.0, 0.5)
_pkt(_m71(56.4, 74.4), 2.7, P["bau"], "ST-71 Treppenturm an der Südwestecke, Durchmesser 5,4 m, welsche Haube ca. 26 m")
_pkt(_m71(13.6, 72.0), 1.7, P["bau"], "ST-71 Erker an der Nordwestecke")
_pkt(_m71(35.0, 45.0), 2.1, P["bau"], "ST-71 Dachreiter mit Laterne auf dem Glasdach, ca. 26 m")
for _s9 in (7.3, 14.6):                                                                             # drei Schiffe von je 7,3 m, Brandwände von West nach Ost
    _gbl9 = np.array([_l9p - _l9u * _s9, _l9p - _l9u * _s9 + _l9n * 36.0])
    w(f'<path d="M{_gbl9[0][0]:.1f},{_gbl9[0][1]:.1f} L{_gbl9[1][0]:.1f},{_gbl9[1][1]:.1f}" stroke="{P["kontur"]}" stroke-width="0.4" stroke-dasharray="2 1.5" fill="none"/><!-- ST-69 Brandwand zwischen zwei Schiffen -->')
_c9 = LAGER9.mean(0); txt(float(_c9[0]), float(_c9[1]) + 2.0, "Lager 9", 6, P["schrift"], italic=True)
_g(_re(_hx0 + 22.0, _hx0 + 42.0, _hy1, _hy1 + 6.0), P["papier"], "ST-63 Marquise aus Eisen und Glas vor dem Portal, 20 x 6 m", 0.0, 0.4, "2 1.5")
# ST-23 Bahnhofsplatz: drei Streifen — Busbahnhof 35 m, Schmuckplatz 90 m, Haltestelle der Straßenbahn 25 m
_xb, _xs = _pw + 35.0, _pw + 125.0
_g(_re(_pw, _po, _pn, _ps), P["weg"], "ST-23 Bahnhofsplatz 150 x 105 m, Granitpflaster in Segmentbögen", 0.9, 0.4)
_g(_re(_xb, _xs, _ps, _ps + BHF_STR_B), P["weg"], "ST-23 Straße am Bahnhof auf 90 m im Granitpflaster des Platzes, ohne Bordsteine, Schrittgeschwindigkeit", 0.95, 0.2)
for _x in np.arange(_xb + 2, _xs - 1, 6.0):
    for _y in (_ps - 0.6, _ps + BHF_STR_B + 0.6): _pkt((_x, _y), 0.25, P["kontur"], "ST-23 Poller aus Gusseisen")
for _x0 in (_pw + 6.0, _pw + 21.0):                                 # Busbahnhof: zwei Inseln mit je drei Bussteigen am mittleren Fahrweg
    _g(_re(_x0, _x0 + 4.0, _pn + 15, _pn + 69), P["fels"], "ST-23 Bussteiginsel 4 x 54 m mit drei Bussteigen", 1.0, 0.3)
    _g(_re(_x0 - 0.5, _x0 + 4.5, _pn + 14, _pn + 70), P["papier"], "ST-23 Dach aus Eisen und Glas auf Säulen über der Bussteiginsel", 0.0, 0.4, "2 1.5")
    for _y in np.arange(_pn + 17, _pn + 68, 8.0): _pkt((_x0 + 2.0, _y), 0.2, P["kontur"], "ST-23 Säule des Bussteigdachs")
_ln(np.array([(_pw + 3, _ps), (_pw + 3, _pn + 8), (_pw + 32, _pn + 8), (_pw + 32, _ps)]), P["papier"], 0.4, "ST-23 Umfahrt der Busse: hinein und hinaus über die Straße am Bahnhof")
_ln(np.array([(_pw + 17.5, _pn + 8), (_pw + 17.5, _ps)]), P["papier"], 0.4, "ST-23 mittlerer Fahrweg mit den sechs Bussteigen, nach Süden")
for _x in (_xb + 5.0, _xs - 5.0):                                   # Schmuckplatz: Lindenreihen, Brunnen mit Granitschale
    for _y in np.arange(_pn + 8, _ps - 4, 10.0): _pkt((_x, _y), 3.0, P["gruen"], "ST-23 Linde in der Reihe am Schmuckplatz", 0.85)
_bbr = np.array([_cx, (_pn + _ps) / 2])
_g(_kreis(_bbr, 4.0, 32), P["fels"], "ST-23 Brunnen mit Schale aus Granit, Durchmesser 8 m", 1.0, 0.4)
_g(_kreis(_bbr, 3.4, 32), P["wasser"], "ST-23 Wasserbecken des Brunnens", 1.0, 0.2)
for _y in np.arange(_pn + 10, _ps - 4, 14.0):
    for _x in (_xb + 12.0, _xs - 12.0): _pkt((_x, _y), 0.4, P["kontur"], "ST-23 Laterne auf dem Platz")
_th = _xs + 6.0                                                     # Haltestelle der Straßenbahn: zwei Bahnsteige mit Wartehallen
for _x0 in (_xs + 1.5, _xs + 10.5):
    _g(_re(_x0, _x0 + 3.5, _pn + 8, _pn + 48), P["fels"], "ST-23 Bahnsteig der Straßenbahn, 3,5 x 40 m", 1.0, 0.3)
    _g(_re(_x0 + 0.4, _x0 + 3.1, _pn + 20, _pn + 32), P["papier"], "ST-23 Wartehalle aus Eisen und Glas", 0.0, 0.4, "2 1.5")
# Straße am Bahnhof: Taxistand vor dem Ostflügel, Kurzzeitparken vor dem Westflügel
_yb = BHF_STR_Y + BHF_STR_B / 2
_g(_re(_pw, _po, _yb, _yw), P["weg"], "ST-23 Vorfeld vor dem Empfangsgebäude, vor den Flügeln 9 m (6,5 m neben den Buchten), vor dem Mittelbau 7 m, Granitpflaster", 0.95, 0.2)
_g(_re(_cx + 18, _cx + 48, _yb, _yb + 2.5), P["weg"], "ST-23 Taxistand: Haltebucht 30 x 2,5 m für fünf Taxis", 1.0, 0.3)
_g(_re(_cx + 20, _cx + 46, _yb + 0.2, _yb + 2.3), P["papier"], "ST-23 gläsernes Wartedach am Taxistand", 0.0, 0.3, "1.5 1")
_g(_re(_cx - 48, _cx - 18, _yb, _yb + 2.5), P["weg"], "ST-23 Kurzzeitparken: Bucht 30 x 2,5 m mit fünf Längsparkplätzen", 1.0, 0.3)

_g(_re(_cx - 8, _cx + 8, _yf - 1.0, _yf), P["fels"], "ST-23 drei Stufen aus Granit vor den Portalen", 1.0, 0.2)
for _x in (_cx - 9.5, _cx + 9.5): _pkt((_x, _yf - 1.5), 0.6, P["kontur"], "ST-23 Kandelaber mit fünf Laternen an den Stufen")
for _sg in (-1, 1):                                                 # Fahrradständer an beiden Eckpavillons
    _x0 = _cx + _sg * 50 + (0.5 if _sg > 0 else -5.5)
    _g(_re(_x0, _x0 + 5.0, _yw + 4, _yw + 24), P["papier"], "ST-23 Dach aus Eisen und Glas über Bügeln für 40 Fahrräder", 0.3, 0.4, "2 1.5")
# ST-23 Empfangsgebäude: Mittelbau mit Kuppelhalle, Türme, Flügel, Eckpavillons
_g(_re(_cx - 50, _cx - 17, _yw, _yh), P["fels"], "ST-23 Flügel West 33 x 32 m, heller Kalkstein über Granit, Bänder aus rosa Marmor", 1.0, 0.6)
_g(_re(_cx + 17, _cx + 50, _yw, _yh), P["fels"], "ST-23 Flügel Ost 33 x 32 m", 1.0, 0.6)
for _sg in (-1, 1):
    _x0, _x1 = sorted((_cx + _sg * 50, _cx + _sg * 41))
    _g(_re(_x0, _x1, _yw, _yh), P["fels"], "ST-23 Eckpavillon 9 x 32 m mit Kuppelhaube aus Kupfer", 1.0, 0.8)
    _g(_kreis(np.array([(_x0 + _x1) / 2, _yw + 16]), 4.0, 24), P["papier"], "ST-23 Kuppelhaube des Eckpavillons (Dach)", 0.0, 0.5, "1.5 1")
    _x0, _x1 = sorted((_cx + _sg * 17, _cx + _sg * 25))
    _g(_re(_x0, _x1, _yw, _yw + 8), P["bau"], "ST-23 Turm 8 x 8 m mit Uhrenstube und Kupferhaube, Spitze ca. 38 m", 1.0, 0.6)
_g(_re(_cx - 17, _cx + 17, _yf, _yh), P["fels"], "ST-23 Mittelbau 34 x 34 m mit der Kuppelhalle, 2 m vor die Flügel vorspringend", 1.0, 0.8)
_g(_re(_cx - 14, _cx + 14, _yf + 3, _yh - 3), P["weg"], "ST-23 Kuppelhalle innen 28 x 28 m, Boden aus Marmor", 0.6, 0.3)
_g(_kreis(np.array([_cx, _yf + 17]), 13.0, 48), P["papier"], "ST-23 Tambour und Kuppel aus Kupfer über der Halle (Dach), Spitze ca. 50 m", 0.0, 0.5, "2 1.5")
_g(_kreis(np.array([_cx, _yf + 17]), 2.5, 24), P["fels"], "ST-23 Information, rund, ca. 5 m", 1.0, 0.3)
GRUNDRISSE.append(("ST-23", "Empfangsgebäude", _re(_cx - 50, _cx + 50, _yf, _yh)))
# ST-23 Gleishalle, Querbahnsteig, Bahnsteige, Gleise
_yq = _yh + 12.0; _ye = _yq + 160.0
_g(_re(_cx - 22, _cx + 22, _yh, _yq), P["fels"], "ST-23 Querbahnsteig 44 x 12 m, Brüstungen aus rosa Marmor", 1.0, 0.3)
for _x0, _x1 in ((-16.15, -7.15), (7.15, 16.15)):
    _g(_re(_cx + _x0, _cx + _x1, _yq, _ye), P["fels"], "ST-23 Mittelbahnsteig 9 x 160 m, Granitplatten, Kante 0,55 m über Schienenoberkante", 1.0, 0.3)
    _g(_re(_cx + _x0 + 3, _cx + _x1 - 3, _yq + 30, _yq + 36), P["acker"], "ST-23 Kiosk aus Holz und Glas mit Kupferdach", 1.0, 0.3)
    _g(_re(_cx + _x0 + 1, _cx + _x1 - 1, _yh + 100, _ye), P["papier"], "ST-23 Bahnsteigdach auf gusseisernen Säulen, 72 m (Dach)", 0.0, 0.4, "2 1.5")
    for _y in np.arange(_yh + 104, _ye, 8.0): _pkt((_cx + (_x0 + _x1) / 2, _y), 0.25, P["kontur"], "ST-23 gusseiserne Säule des Bahnsteigdachs")
    _g(_re(_cx + _x0 + 2.5, _cx + _x1 - 2.5, _ye - 30, _ye - 24), P["papier"], "ST-23 Wartehäuschen aus Eisen und Glas", 0.6, 0.3)
_GLEISE = [-17.8, -5.5, 5.5, 17.8]
_bt = BAHN_ZEICHNUNG[-1]                                            # Ende der gezeichneten Strecke
for _k, _o in enumerate(_GLEISE):
    _hg = -2.0 if _o < 0 else 2.0                                   # Gleis 1 und 2 auf das westliche, 3 und 4 auf das östliche Streckengleis
    _t = np.linspace(0, 1, 40); _s = _t * _t * (3 - 2 * _t)
    _harfe = np.c_[_cx + _o + (_bt[0] + _hg - _cx - _o) * _s, _ye + (_bt[1] - _ye) * _t]
    _ln(np.r_[[(_cx + _o, _yq + 1.0)], _harfe], P["kontur"], 1.6, f"ST-23 Gleis {_k + 1}, Normalspur, Oberleitung 15 kV 16,7 Hz")
    _g(_re(_cx + _o - 1.2, _cx + _o + 1.2, _yq, _yq + 1.0), P["bau"], f"ST-23 Prellbock aus Eisen mit Federpuffern am Gleis {_k + 1}", 1.0, 0.2)
_g(_re(_cx - 22, _cx + 22, _yh, _yh + 100), P["papier"], "ST-23 Gleishalle aus Eisen und Glas, Bogen 44 m, 100 m lang, Scheitel 22 m (Dach)", 0.0, 0.8, "3 2")
for _y in np.arange(_yh, _yh + 100.1, 10.0):
    _ln(np.array([(_cx - 22, _y), (_cx + 22, _y)]), P["kontur"], 0.35, "ST-23 genieteter Bogenbinder der Gleishalle")
_ln(np.array([(_cx, _yh), (_cx, _yh + 100)]), P["kontur"], 0.3, "ST-23 Dachreiter im Scheitel")
GRUNDRISSE.append(("ST-23", "Gleishalle und Bahnsteige", _re(_cx - 22, _cx + 22, _yh, _ye)))
# ST-24 Kirche (Süd): gotische Saalkirche aus rosa Sandstein, Westturm mit Vorhalle, Chor mit Fünfachtelschluss
_kr = next(R for st, a, R in EINRICHTUNGEN if st == "Süd" and a == "Kirche")
_ku = (_kr[1] - _kr[0]) / np.hypot(*(_kr[1] - _kr[0])); _kv = (_kr[3] - _kr[0]) / np.hypot(*(_kr[3] - _kr[0]))
_kL, _kT = np.hypot(*(_kr[1] - _kr[0])), np.hypot(*(_kr[3] - _kr[0]))
_ke = _ku if _ku[0] >= 0 else -_ku                                  # Achse nach Osten: Chor im Osten
_kn = np.array([-_ke[1], _ke[0]]); _kc = _kr[0] + _ku * _kL / 2 + _kv * (10 + 9)
def _kp(a, b): return _kc + _ke * a + _kn * b
def _kpoly(lst): return np.array([_kp(a, b) for a, b in lst])
_g(_kr, P["gruen"], "ST-24 Kirchgarten, Grundstück 60 x 40 m", 0.45, 0.3)
_g(np.array([_kr[0], _kr[1], _kr[1] + _kv * 10, _kr[0] + _kv * 10]), P["weg"], "ST-24 Kirchplatz zur Straße, Kalksteinpflaster", 0.95, 0.3)
_mauer = np.array([_kr[0] + _kv * 10, _kr[3], _kr[2], _kr[1] + _kv * 10])
_ln(_mauer, P["ziegel_h"], 0.6, "ST-24 Mauer aus Sandstein um den Kirchgarten")
_g(_kpoly([(-22, -4), (-14, -4), (-14, 4), (-22, 4)]), P["bau"], "ST-24 Westturm 8 x 8 m mit offener Turmvorhalle, Spitzhelm ca. 52 m", 1.0, 0.6)
_g(_kpoly([(-14, -9), (12, -9), (12, 9), (-14, 9)]), P["ziegel_h"], "ST-24 Langhaus 26 x 18 m, rosa bis roter Sandstein", 1.0, 0.6)
_g(_kpoly([(12, -6), (18.485, -6), (22, -2.485), (22, 2.485), (18.485, 6), (12, 6)]), P["ziegel_h"], "ST-24 Chor 10 x 12 m mit Fünfachtelschluss", 1.0, 0.6)
for _a in (-7.5, -1.0, 5.5):
    for _b in (-1, 1): _g(_kpoly([(_a - 0.6, _b * 9), (_a + 0.6, _b * 9), (_a + 0.6, _b * 10.3), (_a - 0.6, _b * 10.3)]), P["ziegel_h"], "ST-24 Strebepfeiler", 1.0, 0.3)
for _a, _b, _ang in ((18.485, -6, -67.5), (22, -2.485, -22.5), (22, 2.485, 22.5), (18.485, 6, 67.5), (15, -6, -90), (15, 6, 90)):
    _d = np.array([math.cos(math.radians(_ang)), math.sin(math.radians(_ang))]); _q = np.array([-_d[1], _d[0]]); _p0 = np.array([_a, _b])
    _g(np.array([_kp(*(_p0 + _q * 0.5)), _kp(*(_p0 + _q * 0.5 + _d * 1.2)), _kp(*(_p0 - _q * 0.5 + _d * 1.2)), _kp(*(_p0 - _q * 0.5))]), P["ziegel_h"], "ST-24 Strebepfeiler am Chor", 1.0, 0.3)
GRUNDRISSE.append(("ST-24", "Kirche", _kpoly([(-22, -10.3), (22, -10.3), (22, 10.3), (-22, 10.3)])))
# ST-25 Brücke des Aubry-Rings: Segmentbogen aus Backstein, 13 m breit, ca. 28 m lang mit Widerlagern und Rampen
_rb0, _rb1 = np.asarray(RINGBRUECKE, float)
_rt = (_rb1 - _rb0) / np.hypot(*(_rb1 - _rb0)); _rs_ = np.array([-_rt[1], _rt[0]]); _rm = (_rb0 + _rb1) / 2; _rl = np.hypot(*(_rb1 - _rb0))
def _rp(a, b): return _rm + _rt * a + _rs_ * b
def _rre(a0, a1, b0, b1): return np.array([_rp(a0, b0), _rp(a1, b0), _rp(a1, b1), _rp(a0, b1)])
_g(_rre(-_rl / 2, _rl / 2, -6.5, 6.5), P["ziegel_h"], "ST-25 Brücke des Aubry-Rings: Bogen und Stirnwände aus dunkelrotem Backstein, 13 m breit", 1.0, 0.6)
_g(_rre(-_rl / 2, _rl / 2, -4, 4), P["weg"], "ST-25 Fahrbahn 8 m, Kopfsteinpflaster", 1.0, 0.2)
for _b in (-1, 1): _g(_rre(-_rl / 2, _rl / 2, _b * 4, _b * 6), P["fels"], "ST-25 Gehweg 2 m, Kalksteinplatten", 1.0, 0.2)
for _b in (-1, 1): _ln(np.array([_rp(-_rl / 2, _b * 6.25), _rp(_rl / 2, _b * 6.25)]), P["kontur"], 0.3, "ST-25 Gusseisengeländer 1,1 m mit Ranken und vergoldeten Knäufen")
for _a in (-1, 1):
    for _b in (-1, 1):
        _g(_rre(_a * _rl / 2 - 0.6, _a * _rl / 2 + 0.6, _b * 6.5 - 0.6, _b * 6.5 + 0.6), P["fels"], "ST-25 Eckpfeiler aus Haustein mit Kandelaber (zwei Laternen)", 1.0, 0.3)
GRUNDRISSE.append(("ST-25", "Brücke des Aubry-Rings", _rre(-_rl / 2, _rl / 2, -6.5, 6.5)))
# ---- Grundrisse der fertigen Bauwerke (Entwurf): West — Schulzentrum (ST-27), Kirche (ST-28) ----
w('<!-- Grundrisse der fertigen Bauwerke, West (Gebäudeführer ST-27 und ST-28), 1 Einheit = 1 m (Entwurf) -->')
def _sr(u0, u1, v0, v1): return _rechteck(*SCHUL_FRAME, u0, u1, v0, v1)
_v0 = _SV0
# ST-27 Gymnasium: dreiflügelig, Hauptbau 80 x 16 m zur Achse, zwei Flügel 30 x 16 m nach hinten um den Schulhof, Mittelrisalit mit Turm
_g(_sr(71, 119, _v0 + 26, _v0 + 86), P["gruen"], "ST-27 Innenhof des Gymnasiums, 48 x 60 m, Rasen mit Linden und Bänken, seit der Erweiterung 1962–1966 geschlossen (Entwurf)", 0.95, 0.3)
_g(_sr(55, 135, _v0 + 10, _v0 + 26), P["ziegel_h"], "ST-27 Gymnasium, Hauptbau 80 x 16 m, roter Backstein mit glasierten Bändern, Sockel aus Granit", 1.0, 0.6)
for _a in (55, 119): _g(_sr(_a, _a + 16, _v0 + 26, _v0 + 56), P["ziegel_h"], "ST-27 Gymnasium, Flügel 16 x 30 m nach hinten (1908–1912)", 1.0, 0.6)
for _a in (55, 119): _g(_sr(_a, _a + 16, _v0 + 56, _v0 + 86), P["ziegel_h"], "ST-27 Gymnasium, Verlängerung der Flügel um 30 m (1962–1966, Entwurf)", 1.0, 0.6)
_g(_sr(55, 135, _v0 + 86, _v0 + 100), P["ziegel_h"], "ST-27 Gymnasium, Rückflügel 80 x 14 m (1962–1966, Entwurf)", 1.0, 0.6)
_g(_sr(87, 103, _v0 + 8, _v0 + 10), P["ziegel_h"], "ST-27 Mittelrisalit des Gymnasiums, 16 m breit, 2 m vor", 1.0, 0.6)
_g(_sr(91, 99, _v0 + 10, _v0 + 18), P["bau"], "ST-27 Treppenturm mit Uhr über dem Mittelrisalit, achteckiger Helm mit Laterne, ca. 34 m", 1.0, 0.6)
_g(_sr(92.5, 97.5, _v0 + 7.4, _v0 + 8), P["fels"], "ST-27 Hauptportal in Haustein mit Wappenfeld", 1.0, 0.2)
# Realschule 60 x 16 m mit Mittelrisalit und Schweifgiebel
_g(_sr(225, 285, _v0 + 10, _v0 + 26), P["ziegel_h"], "ST-27 Realschule 60 x 16 m, gelber Backstein mit Bändern aus rotem Formziegel, Mansarddach", 1.0, 0.6)
_g(_sr(249, 261, _v0 + 8.5, _v0 + 10), P["ziegel_h"], "ST-27 Mittelrisalit der Realschule mit Schweifgiebel, 12 m breit", 1.0, 0.6)
_g(_sr(241, 269, _v0 + 26, _v0 + 66), P["gruen"], "ST-27 Innenhof der Realschule, 28 x 40 m, Rasen und Obstbäume (Entwurf)", 0.95, 0.3)
for _a in (225, 269): _g(_sr(_a, _a + 16, _v0 + 26, _v0 + 66), P["ziegel_h"], "ST-27 Realschule, Seitenflügel 16 x 40 m (1962–1966, Entwurf)", 1.0, 0.6)
_g(_sr(225, 285, _v0 + 66, _v0 + 80), P["ziegel_h"], "ST-27 Realschule, Rückflügel 60 x 14 m (1962–1966, Entwurf)", 1.0, 0.6)
# Dreifeldhalle 36 x 50 m mit Lüftungsreiter
_g(_sr(197, 233, _v0 + 125, _v0 + 175), P["ziegel_h"], "ST-27 Dreifeldhalle 36 x 50 m, Backstein, hohe Rundbogenfenster", 1.0, 0.6)
_ln(np.array([_sr(215, 215, _v0 + 127, _v0 + 127)[0], _sr(215, 215, _v0 + 173, _v0 + 173)[0]]), P["kontur"], 0.6, "ST-27 Lüftungsreiter über die ganze Länge der Halle")
# Grundschule 50 x 14 m mit offener Pausenhalle zum Hof
_g(_sr(255, 305, _v0 + 149, _v0 + 200), P["weg"], "ST-27 Schulhof der Grundschule", 0.95, 0.3)
_g(_sr(255, 305, _v0 + 135, _v0 + 149), P["ziegel_h"], "ST-27 Grundschule 50 x 14 m, roter Backstein, Dachreiter mit Schulglocke", 1.0, 0.6)
_g(_sr(270, 290, _v0 + 149, _v0 + 155), P["acker"], "ST-27 offene Pausenhalle auf Holzstützen, 20 x 6 m", 0.9, 0.4, "1.5 1")
# Sportplatz: Rasenfeld in der 400-m-Bahn, überdachte Holztribüne an der Geraden
_ri = 36.5
_rasen = np.r_[[(_spc + _su * (42.2 + _ri * np.cos(t)) + _sv * (_ri * np.sin(t))) for t in _tb],
               [(_spc + _su * (-42.2 - _ri * np.cos(t)) + _sv * (-_ri * np.sin(t))) for t in _tb]]
w(f'<path d="{_pd(_bahn)} {_pd(_rasen[::-1])}" fill="{P["ziegel_h"]}" fill-rule="evenodd" stroke="{P["kontur"]}" stroke-width="0.3"/><!-- ST-27 400-m-Bahn, sechs Bahnen zu 1,22 m, Kunststoffbelag (Entwurf) -->')
_g(_rasen, P["gruen"], "ST-27 Rasenfeld im Innenraum der 400-m-Bahn", 0.9, 0.3)
_g(_sr(65, 125, _v0 + 170 - 43.8 - 9, _v0 + 170 - 43.8 - 1), P["acker"], "ST-27 überdachte Holztribüne an der Geraden, 60 x 8 m", 1.0, 0.5)
for _nm, _q in (("Gymnasium", _sr(55, 135, _v0 + 8, _v0 + 100)), ("Realschule", _sr(225, 285, _v0 + 8.5, _v0 + 80)), ("Dreifeldhalle", _sr(197, 233, _v0 + 125, _v0 + 175)), ("Grundschule", _sr(255, 305, _v0 + 135, _v0 + 155))):
    GRUNDRISSE.append(("ST-27", _nm, _q))
# ST-28 Kirche West: weiß gekalkte Landkirche, Westturm 9 x 9 m, Langhaus 22 x 13 m, Chor 8 x 10 m, halbrunde Apsis, Vorhalle 6 x 5 m im Süden
_kr = next(R for st, a, R in EINRICHTUNGEN if st == "West" and a == "Kirche")
_ku = (_kr[1] - _kr[0]) / np.hypot(*(_kr[1] - _kr[0])); _kv = (_kr[3] - _kr[0]) / np.hypot(*(_kr[3] - _kr[0]))
_kL, _kT = np.hypot(*(_kr[1] - _kr[0])), np.hypot(*(_kr[3] - _kr[0]))
_ke = _ku if _ku[0] >= 0 else -_ku
_kn = np.array([-_ke[1], _ke[0]]); _kc = _kr[0] + _ku * _kL / 2 + _kv * _kT / 2
def _kp(a, b): return _kc + _ke * a + _kn * b
def _kpoly(lst): return np.array([_kp(a, b) for a, b in lst])
_g(_kr, P["gruen"], "ST-28 Kirchhof, Grundstück 60 x 40 m", 0.45, 0.3)
_ln(np.r_[_kr, _kr[:1]], P["papier"], 0.8, "ST-28 niedrige, weiß gekalkte Mauer mit Ziegelabdeckung und zwei Pforten")
_per = _dicht(np.r_[_kr, _kr[:1]], 1.0); _mc = _kr.mean(0)
for _p in _per[:-5][::9]: _pkt(_p + (_mc - _p) / np.hypot(*(_mc - _p)) * 4.0, 2.5, P["gruen"], "ST-28 Linde in der Reihe am Kirchhof", 0.85)
_g(_kpoly([(-21.5, -4.5), (-12.5, -4.5), (-12.5, 4.5), (-21.5, 4.5)]), P["bau"], "ST-28 Westturm 9 x 9 m mit Treppengiebeln, First ca. 26,5 m", 1.0, 0.6)
_g(_kpoly([(-12.5, -6.5), (9.5, -6.5), (9.5, 6.5), (-12.5, 6.5)]), P["papier"], "ST-28 Langhaus 22 x 13 m, Backstein weiß gekalkt", 1.0, 0.7)
_g(_kpoly([(9.5, -5), (17.5, -5), (17.5, 5), (9.5, 5)]), P["papier"], "ST-28 Chor 8 x 10 m", 1.0, 0.7)
_g(_kpoly([(17.5 + 3.5 * math.cos(t), 3.5 * math.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, 19)]), P["papier"], "ST-28 halbrunde Apsis, ca. 3,5 m tief", 1.0, 0.7)
_g(_kpoly([(-4, 6.5), (2, 6.5), (2, 11.5), (-4, 11.5)]), P["papier"], "ST-28 Vorhalle 6 x 5 m an der Südseite mit Treppengiebel, Eingang", 1.0, 0.7)
GRUNDRISSE.append(("ST-28", "Kirche", _kpoly([(-21.5, -6.5), (21, -6.5), (21, 11.5), (-21.5, 11.5)])))
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Nordwest — Krankenhaus (ST-31), Friedhofskapelle (ST-32) ----
w('<!-- Grundrisse der fertigen Bauwerke, Nordwest (Gebäudeführer ST-31 und ST-32), 1 Einheit = 1 m (Entwurf) -->')
def _kr_(u0, u1, v0, v1): return _rechteck(*KH_FRAME, u0, u1, v0, v1)
def _kpt(u, v): return KH_FRAME[0] + KH_FRAME[1] * u + KH_FRAME[2] * v
_GLAS = dict(fill=P["wasser"], op=0.4)
# Park: Wege, Rosenrondelle, Brunnen mit Majolikaschale, Liegewiese, Tor zum Uferweg, Bäume
_ln(np.array([_kpt(114, 150), _kpt(114, 30)]), P["weg"], 4.0, "ST-31 Hauptweg vom Bettenhaus durch den Park zum Tor am Uferweg")
_ln(np.array([_kpt(114 + 70 * math.sin(t), 95 + 45 * math.cos(t)) for t in np.linspace(0, 2 * np.pi, 60)]), P["weg"], 2.5, "ST-31 geschwungener Rundweg im Park")
for _u, _v in ((79, 110), (149, 110), (79, 70), (149, 70)):
    _g(np.array([_kpt(_u + 4 * math.cos(t), _v + 4 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)]), P["ziegel_h"], "ST-31 Rosenbeet im Rondell, 8 m", 0.6, 0.3)
_g(np.array([_kpt(114 + 3 * math.cos(t), 130 + 3 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)]), P["wasser"], "ST-31 Brunnen mit Majolikaschale vor dem Bettenhaus, 6 m", 1.0, 0.4)
_g(_kr_(20, 70, 36, 76), P["hgruen"], "ST-31 Liegewiese zum Kanal", 0.5, 0.2)
_g(_kr_(22, 52, 40, 70), P["weg"], "ST-31 Hubschrauberlandestelle 30 x 30 m auf der Liegewiese, Anflug über den Kanal (Entwurf)", 0.95, 0.5)
_ln(np.array([_kpt(37 + 10 * math.cos(t), 55 + 10 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)]), P["papier"], 1.5, "ST-31 Aufsetzkreis der Hubschrauberlandestelle, 20 m")
_g(_kr_(110, 118, 30, 31), P["kontur"], "ST-31 schmiedeeisernes Tor zum Uferweg", 1.0, 0.1)
_rng = np.random.default_rng(31)
_baeume = []
while len(_baeume) < 46:
    _u, _v = _rng.uniform(6, 244), _rng.uniform(36, 226)
    if (_v > 128 and not (_u > 232 or _u < 2)) or (40 < _u < 188 and _v > 120): continue          # nicht in den Pavillons
    if 18 < _u < 56 and 36 < _v < 74: continue                                                      # nicht auf der Hubschrauberlandestelle
    if abs(_u - 114) < 6 or (abs(math.hypot((_u - 114) / 70, (_v - 95) / 45) - 1) < 0.08): continue
    if any(math.hypot(_u - a, _v - b) < 13 for a, b in _baeume): continue
    _baeume.append((_u, _v))
for _u, _v in _baeume: _pkt(_kpt(_u, _v), 3.5, P["gruen"], "ST-31 Baum im Park (Linde, Kastanie, Ahorn)", 0.85)
# Vorplätze an der Untertorstraße: Liegendanfahrt der Notaufnahme, Vorplatz der Ambulanzen mit Haltebucht
_g(_kr_(84, 144, 216, 230), P["weg"], "ST-31 Vorplatz der Ambulanzen, 14 m tief, mit Haltebucht für Taxis und Busse", 0.95, 0.3)
_g(_kr_(18, 68, 216, 230), P["weg"], "ST-31 Liegendanfahrt der Notaufnahme, Einfahrt und Ausfahrt getrennt", 0.95, 0.3)
_g(_kr_(28, 58, 216, 230), P["papier"], "ST-31 Vordach aus Eisen und Glas über der Liegendanfahrt, 30 x 14 m, Platz für drei Rettungswagen (Dach)", 0.0, 0.5, "2 1.5")
_g(_kr_(188, 250, 145, 180), P["weg"], "ST-31 Wirtschaftshof zur Salzstraße mit Tor aus Schmiedeeisen, Anlieferung von Westen", 0.95, 0.3)
# Glasgänge (4 m breit, je ca. 16 m) und Rotunde
for _q, _nm in ((_kr_(112, 116, 174, 190), "Ambulanzen – Bettenhaus (mit Rotunde)"), (_kr_(68, 84, 199, 203), "Ambulanzen – Notaufnahme"),
                (_kr_(27, 31, 164, 180), "Notaufnahme – OP-Pavillon, zweigeschossig"), (_kr_(40, 56, 159, 163), "OP-Pavillon – Bettenhaus (Ostflügel)"),
                (_kr_(172, 188, 160, 164), "Bettenhaus (Westflügel) – Wirtschaftsgebäude")):
    _g(_q, _GLAS["fill"], f"ST-31 Glasgang aus Eisen und Glas, 4 m breit: {_nm}", _GLAS["op"], 0.4)
_g(np.array([_kpt(114 + 5 * math.cos(t), 182 + 5 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 32, endpoint=False)]), _GLAS["fill"], "ST-31 gläserne Rotunde mit Wintergarten, ca. 10 m", 0.55, 0.5)
# Pavillons: Putz in warmem Weiß über Kalkstein
_g(_kr_(18, 68, 180, 216), P["papier"], "ST-31 Pavillon Notaufnahme und Intensivstation, 50 x 36 m, später Jugendstil", 1.0, 0.7)
_g(_kr_(84, 144, 190, 216), P["papier"], "ST-31 Pavillon Ambulanzen mit Haupteingang, 60 x 26 m, Jugendstil mit Formen der Neogotik", 1.0, 0.7)
_g(_kr_(110, 118, 212, 220), P["bau"], "ST-31 Eingangsturm 8 x 8 m mit Spitzhelm aus Kupfer, ca. 32 m", 1.0, 0.6)
_g(_kr_(0, 40, 132, 164), P["papier"], "ST-31 Pavillon OPs und Intermediate Care, 40 x 32 m", 1.0, 0.7)
_g(_kr_(56, 104, 158, 174), P["papier"], "ST-31 Bettenhaus, Ostflügel 48 x 16 m", 1.0, 0.7)
_g(_kr_(124, 172, 158, 174), P["papier"], "ST-31 Bettenhaus, Westflügel 48 x 16 m", 1.0, 0.7)
_g(_kr_(104, 124, 150, 174), P["papier"], "ST-31 Bettenhaus, Mittelbau 20 x 24 m mit Eingangshalle zum Park, Dachreiter mit Uhr", 1.0, 0.7)
_g(_kr_(108, 120, 148, 150), P["papier"], "ST-31 Vordach aus Eisen und Glas in Form eines Fächers über dem Portal zum Park (Dach)", 0.0, 0.4, "1.5 1")
for _a in (72, 140): _g(_kr_(_a, _a + 16, 155, 158), _GLAS["fill"], "ST-31 gläserne Loggia über vier Achsen, 3 m tief, Tagesraum und Liegehalle", 0.55, 0.4)
for _a in (80, 148): _g(np.array([_kpt(_a + 2 * math.cos(t), 176 + 2 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]), P["papier"], "ST-31 rundes Treppentürmchen mit Kupferhaube an der Nordseite", 1.0, 0.5)
_g(_kr_(188, 228, 145, 180), P["papier"], "ST-31 Wirtschaftsgebäude 40 x 35 m: Küche, Apotheke, Lager, Notstrom", 1.0, 0.7)
for _nm, _q in (("Notaufnahme", _kr_(18, 68, 180, 216)), ("Ambulanzen", _kr_(84, 144, 190, 220)), ("OP-Pavillon", _kr_(0, 40, 132, 164)),
                ("Bettenhaus", _kr_(56, 172, 150, 178)), ("Wirtschaftsgebäude", _kr_(188, 228, 145, 180))):
    GRUNDRISSE.append(("ST-31", _nm, _q))
# ST-32 Friedhofskapelle: zwei Kapellen 11 x 16 m, Turm 8 x 8 m mit Durchfahrt, Vorbauten, Vorplatz mit Eiben
def _fr(u0, u1, v0, v1): return _rechteck(_fhp, _fhu, _fhv, u0, u1, v0, v1)
def _fpt(u, v): return _fhp + _fhu * u + _fhv * v
_g(_fr(105, 155, 16, 30), P["weg"], "ST-32 Vorplatz mit Kalksteinplatten", 0.95, 0.3)
for _u in np.arange(107, 154, 6.0):
    if abs(_u - 130) > 5: _pkt(_fpt(_u, 17.5), 1.4, P["gruen"], "ST-32 Eibe am Vorplatz", 0.9)
_ln(np.array([_fpt(130, 44), _fpt(130, 200)]), P["weg"], 4.0, "ST-32 Hauptweg des Friedhofs auf die Durchfahrt zu")
_g(_fr(115, 126, 32, 48), P["fels"], "ST-32 Kapelle 11 x 16 m, honigfarbener Kalkstein, giebelständig nach vorn", 1.0, 0.7)
_g(_fr(134, 145, 32, 48), P["fels"], "ST-32 Kapelle 11 x 16 m", 1.0, 0.7)
for _a in (118.5, 137.5): _g(_fr(_a, _a + 4, 30, 32), P["fels"], "ST-32 Vorbau mit Giebel als Eingang", 1.0, 0.5)
_g(_fr(126, 134, 36, 44), P["bau"], "ST-32 Turm 8 x 8 m mit offener Durchfahrt 4 m, Spitzhelm aus Stein, ca. 32 m", 1.0, 0.6)
_g(_fr(128, 132, 36, 44), P["weg"], "ST-32 Durchfahrt im Turm, spitzbogig, 4 m breit", 1.0, 0.3)
for _v0 in (32, 44): _g(_fr(126, 134, _v0, _v0 + 4), P["papier"], "ST-32 überdachter Gang von der Durchfahrt zu den Kapellen (Dach)", 0.0, 0.4, "1.5 1")
GRUNDRISSE.append(("ST-32", "Friedhofskapelle", _fr(115, 145, 30, 48)))
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Nord — Arena (ST-35), Hallenbad (ST-36), Polizeiinspektion (ST-37), Kirche mit Kirchhof (ST-38) ----
w('<!-- Grundrisse der fertigen Bauwerke, Nord (Gebäudeführer ST-35 bis ST-38), 1 Einheit = 1 m (Entwurf) -->')
_ar = -0.05; _ax = np.array([math.cos(_ar), math.sin(_ar)]); _ay = np.array([-math.sin(_ar), math.cos(_ar)]); _a0 = ARENA.mean(0)
def _ap(x, y): return _a0 + _ax * x + _ay * y
def _apoly(lst): return np.array([_ap(x, y) for x, y in lst])
def _arr(x0, x1, y0, y1): return _apoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def _rrect(L, B, r, cx=0.0, cy=0.0, n=10):
    """abgerundetes Rechteck L x B mit Eckhalbmesser r, im Rahmen der Arena"""
    pts = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        c = (cx + sx * (L / 2 - r), cy + sy * (B / 2 - r))
        pts += [(c[0] + r * math.cos(math.radians(a0 + 90 * k / n)), c[1] + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return _apoly(pts)
def _oval(L, B, ex=2.6, cx=0.0, cy=0.0, n=120):
    """rundes Oval (Superellipse) L x B"""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return _apoly([(cx + L / 2 * np.sign(math.cos(a)) * abs(math.cos(a)) ** (2 / ex), cy + B / 2 * np.sign(math.sin(a)) * abs(math.sin(a)) ** (2 / ex)) for a in t])
# ST-35 Einlasszone 300 x 240 m: Rasen, Wege aus Granitpflaster 10 m, Tore, Unterstände, Bäume
_g(ARENA, P["hgruen"], "ST-35 Einlasszone 300 x 240 m, Rasen und Baumgruppen, eingezäunt", 0.55, 0.3)
_ln(np.r_[ARENA, ARENA[:1]], P["kontur"], 0.6, "ST-35 Zaun der Einlasszone")
for _q, _nm in ((_arr(-150, -64, -5, 5), "West: Tor zur Haltestelle an der Nordachse – Glasfront West"), (_arr(64, 150, -5, 5), "Ost: Tor zum Hallenbad – Glasfront Ost"),
                (_arr(-5, 5, -120, -52), "Nord: Tor zur Haltestelle und zum Parkplatz – Längsseite Nord"), (_arr(-5, 5, 52, 120), "Süd: Tor zum Fußweg aus der Stadt – Längsseite Süd")):
    _g(_q, P["weg"], f"ST-35 Weg 10 m aus Granitpflaster, {_nm}", 0.95, 0.2)
_ring_w = _oval(124 + 36, 104 + 36, 2.6); _ring_i = _oval(124 + 16, 104 + 16, 2.6)
w(f'<path d="{_pd(_ring_w)} {_pd(_ring_i[::-1])}" fill="{P["weg"]}" fill-opacity="0.95" fill-rule="evenodd" stroke="{P["kontur"]}" stroke-width="0.2"/><!-- ST-35 Weg aus Granitpflaster rings um die Arena zu den Ausgängen an den Längsseiten (Entwurf) -->')
_g(_arr(-96, -66, -40, 40), P["weg"], "ST-35 Vorplatz vor der Glasfront West unter dem auskragenden Dach", 0.95, 0.2)
for _x, _y in ((-150, 0), (150, 0), (0, -120), (0, 120)):
    _vx, _vy = (1, 0) if _y == 0 else (0, 1)
    _g(_arr(_x - 6 * _vy - 2 * _vx, _x + 6 * _vy + 2 * _vx, _y - 6 * _vx - 2 * _vy, _y + 6 * _vx + 2 * _vy), P["bau"], "ST-35 Tor mit vier Kontrollspuren und Drehkreuzen unter einem Vordach", 1.0, 0.3)
for _x, _y in ((-110, -30), (-110, 30), (110, -30), (110, 30), (-30, -95), (30, -95), (-30, 95), (30, 95)):
    _g(_arr(_x - 3, _x + 3, _y - 2, _y + 2), P["acker"], "ST-35 Imbissbude oder Stand für Fanartikel", 1.0, 0.2)
for _x, _y in ((-125, -60), (125, -60), (-125, 60), (125, 60)):
    _g(_arr(_x - 8, _x + 8, _y - 4, _y + 4), P["papier"], "ST-35 offener Unterstand gegen Schnee und Regen (Dach)", 0.0, 0.4, "1.5 1")
for _x, _y in ((-135, -100), (-120, -105), (-130, -85), (130, -100), (118, -106), (135, -85), (-135, 100), (-118, 106), (-128, 86), (135, 100), (120, 106), (128, 85),
               (-60, -100), (-75, -108), (60, -100), (75, -108), (-60, 100), (-75, 108), (60, 100), (75, 108)):
    _pkt(_ap(_x, _y), 3.0, P["gruen"], "ST-35 Baum in der Einlasszone", 0.85)
# ST-35 unter der Einlasszone (unterirdisch, gestrichelt): Trainingshallen, Trainingstrakt, Ladehof, Rampe im Tunnel
for _q, _nm in ((_arr(-136, -70, 66, 102), "Trainingshalle Eishockey ca. 66 x 36 m, Eisfläche 60 x 30 m, ca. −15,5 m"),
                (_arr(70, 118, 70, 98), "Trainingshalle Handball ca. 48 x 28 m, Spielfeld 40 x 20 m, ca. −15,5 m"),
                (_arr(-30, 30, 74, 94), "Trainingstrakt ca. 60 x 20 m zwischen den Hallen"), (_arr(-2, 2, 52, 74), "Gang vom Trainingstrakt zur Innenraumebene"),
                (_arr(-20, 20, -110, -85), "Ladehof ca. 40 x 25 m für vier Sattelzüge, ca. −15,5 m"), (_arr(-2, 2, -85, -52), "Gang vom Ladehof zum Tor des Innenraums"),
                (_arr(20, 165, -101, -93), "Rampe im Tunnel ca. 145 m, 11 %, 8 m breit, zum Portal im Park")):
    _g(_q, P["papier"], f"ST-35 {_nm} (unterirdisch)", 0.0, 0.5, "3 1.5")
_g(_arr(160, 166, -103, -91), P["bau"], "ST-35 Portal der Rampe im Park östlich der Einlasszone, nur das Portal sichtbar", 1.0, 0.4)
# ST-35 Baukörper: Hülle, Glasfronten, Umlauf, Ränge, Innenraum
_huelle = _oval(124, 104, 2.6)
_g(_huelle, P["weg"], "ST-35 Umlauf Ebene 1 auf Geländehöhe und Plattformen West und Ost, geschliffener Beton", 1.0, 0.3)
_ln(np.r_[_huelle, _huelle[:1]], P["kontur"], 1.5, "ST-35 Außenhaut aus gebogenen Metallpaneelen in Silber und Schwarz, an den Längsseiten LED-Fassade ca. 100 x 14 m (Hülle 1,5 m)")
_g(_oval(112, 78, 2.4), P["fels"], "ST-35 oberer Rang, sechs Reihen, nach oben runder", 1.0, 0.4)
_g(_rrect(64 + 32.2, 34 + 32.2, 26.1), P["papier"], "ST-35 Logenrang mit ca. 60 Logen 4 x 4 m", 1.0, 0.3)
_g(_rrect(64 + 24.2, 34 + 24.2, 22.1), P["weg"], "ST-35 Umgang 1,5 m am oberen Rand des unteren Rangs", 1.0, 0.2)
_g(_rrect(64 + 21.2, 34 + 21.2, 20.6), P["fels"], "ST-35 unterer Rang, zwölf Reihen, als abgerundetes Rechteck um die Eisfläche", 1.0, 0.4)
_g(_rrect(64, 34, 10), P["bau"], "ST-35 Innenraum 64 x 34 m mit Glasboden über LED-Fläche, ca. −15,5 m", 0.55, 0.4)
_g(_rrect(60, 30, 8), P["papier"], "ST-35 Eisfläche 60 x 30 m, nur für Eishockey", 0.0, 0.4, "1.5 1")
for _x in (-63.6, 63.6):
    _sg = 1 if _x > 0 else -1
    _gl = [(_sg * (62 * (1 - abs(y / 52) ** 2.6) ** (1 / 2.6) + 2), y) for y in np.linspace(-20, 20, 21)]
    _ln(_apoly(_gl), P["wasser"], 1.0, f"ST-35 gebogene Glasfront {'Ost' if _x > 0 else 'West'} ca. 40 x 12 m, zwei Schiebeflügel, ca. 2 m vor der Rundung")
_g(_oval(72, 45, 2.0), P["papier"], "ST-35 Videoring ca. 72 x 45 m, Unterkante ca. 20 m über der Fläche (oben)", 0.0, 0.4, "2 1.5")
# ST-35 freistehendes Dach auf zwölf Stützen, nach Westen ca. 30 m über die Glasfront hinaus
_g(_oval(165, 125, 2.6, cx=-13.5), P["papier"], "ST-35 freistehendes Dach ca. 165 x 125 m aus klaren ETFE-Kissen auf Seilnetz, im Osten ca. 18 m, im Westen ca. 26 m hoch (Dach)", 0.0, 0.8, "4 2")
for _x in np.linspace(-50, 50, 6):
    _yw = 52 * (1 - abs(_x / 62) ** 2.6) ** (1 / 2.6)
    for _sg in (-1, 1): _g(np.array([_ap(_x + 1.0 * math.cos(t), _sg * (_yw + 7.0) + 1.0 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)]), P["bau"], "ST-35 Stütze des Daches, 6–9 m vor der Wand", 1.0, 0.3)
GRUNDRISSE.append(("ST-35", "Arena", _huelle))
# ST-36 Hallenbad: Eingangsbau mit Kuppel, große und kleine Schwimmhalle, Flügel um einen Hof, gedeckter Gang zum Freibad
def _hb(x0, x1, y0, y1): return np.array([(_ac[0] + x0, _ac[1] + y0), (_ac[0] + x1, _ac[1] + y0), (_ac[0] + x1, _ac[1] + y1), (_ac[0] + x0, _ac[1] + y1)], float)
_g(_hb(270, 370, 25, 40), P["fels"], "ST-36 Vorplatz 15 m mit Kalksteinplatten", 0.9, 0.3)
_g(np.array([(_ac[0] + 328 + 2.5 * math.cos(t), _ac[1] + 33 + 2.5 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)]), P["wasser"], "ST-36 Brunnen mit Figur aus Bronze, ca. 5 m", 1.0, 0.3)
for _x in (293, 308, 348, 363): _pkt((_ac[0] + _x, _ac[1] + 32), 3.0, P["gruen"], "ST-36 Linde am Vorplatz", 0.85)
_g(_hb(270, 296, 16, 19), P["acker"], "ST-36 Pergola am Weg zum Arenapark", 0.6, 0.3, "1.5 1")
_g(_hb(354, 370, -19, 11), P["weg"], "ST-36 kleiner Hof zwischen den Flügeln", 0.95, 0.3)
_g(_hb(324, 336, -35, 11), P["fels"], "ST-36 niedriger Flügel mit Umkleiden zwischen den Hallen", 1.0, 0.6)
_g(_hb(336, 370, -35, -19), P["fels"], "ST-36 niedriger Flügel mit Schwitzbad und Technik", 1.0, 0.6)
_g(_hb(298, 324, -35, 11), P["fels"], "ST-36 große Schwimmhalle 26 x 46 m, Tonnendach aus Kupfer, Thermenfenster", 1.0, 0.7)
_g(_hb(304.75, 317.25, -30, -5), P["wasser"], "ST-36 Becken 25 x 12,5 m mit geschwungenem Rand", 1.0, 0.3)
_ln(np.array([(_ac[0] + 311, _ac[1] - 34), (_ac[0] + 311, _ac[1] + 10)]), P["kontur"], 0.5, "ST-36 verglaste Laterne auf dem First der großen Halle")
_g(_hb(336, 354, -19, 11), P["fels"], "ST-36 kleine Schwimmhalle 18 x 30 m, flaches Gewölbe mit Wolken und Schwänen", 1.0, 0.7)
_g(_hb(338.75, 351.25, -8, 0), P["wasser"], "ST-36 Becken 12,5 x 8 m, wärmeres Wasser", 1.0, 0.3)
_g(_hb(296, 360, 11, 25), P["fels"], "ST-36 Eingangsbau 64 x 14 m, grauer Kalkstein, Zier aus Sandstein im Jugendstil", 1.0, 0.7)
_g(_hb(320, 336, 11, 25), P["fels"], "ST-36 Mittelrisalit 16 m mit der Eingangshalle", 1.0, 0.8)
_g(np.array([(_ac[0] + 328 + 7 * math.cos(t), _ac[1] + 18 + 7 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False) + np.pi / 8]), P["papier"], "ST-36 achteckige Kuppel aus Kupfer auf Tambour, ca. 30 m (Dach)", 0.0, 0.5, "1.5 1")
_g(_hb(370, 375, -31, -27), P["papier"], "ST-36 gedeckter Gang über die Lücke zum Freibad", 0.9, 0.4)
GRUNDRISSE.append(("ST-36", "Hallenbad", _hb(296, 370, -35, 25)))
# ST-37 Polizeiinspektion: Hauptgebäude 40 x 14 m mit Mittelrisalit, Hof mit Fahrzeughalle, Mauer mit Torbogen
def _pr(u0, u1, v0, v1): return _rechteck(*POL_FRAME, u0, u1, v0, v1)
_g(_pr(4, 76, 32, 72), P["weg"], "ST-37 Hof", 0.95, 0.3)
_ln(np.array([_pr(20, 20, 32, 32)[0], _pr(0, 0, 32, 32)[0], _pr(0, 0, 74, 74)[0], _pr(80, 80, 74, 74)[0], _pr(80, 80, 49, 49)[0]]), P["fels"], 0.8, "ST-37 Mauer aus grauem Bruchstein um den Hof")
_ln(np.array([_pr(80, 80, 43, 43)[0], _pr(80, 80, 32, 32)[0], _pr(60, 60, 32, 32)[0]]), P["fels"], 0.8, "ST-37 Mauer aus grauem Bruchstein")
_g(_pr(79.2, 80.8, 49, 43), P["fels"], "ST-37 Torbogen zur Seitenstraße, 6 m", 0.0, 0.5, "1 0.6")
_g(_pr(20, 60, 18, 32), P["fels"], "ST-37 Hauptgebäude 40 x 14 m, grauer Kalkstein, Ecken und Gewände aus braunem Sandstein", 1.0, 0.7)
_g(_pr(35, 45, 18, 32), P["fels"], "ST-37 Mittelrisalit 10 m mit Giebel, Wappenfeld und Uhr", 1.0, 0.8)
_g(_pr(37, 43, 16.3, 18), P["ziegel_h"], "ST-37 Freitreppe aus fünf Stufen vor dem Portal aus braunem Sandstein", 1.0, 0.3)
_g(_pr(25, 55, 60, 70), P["fels"], "ST-37 Fahrzeughalle 30 x 10 m mit vier dunkelgrünen Holztoren", 1.0, 0.6)
GRUNDRISSE.append(("ST-37", "Polizeiinspektion", _pr(20, 60, 16.3, 32)))
# ST-38 Kirche Nord: dreischiffig, Westturm 7 x 7 m, Langhaus 25 x 18 m, Chor 12 x 7 m; Kirchhof mit Trockenmauer, Friedhofstor, Grabsteinen, Eiben, Kreuz
_kr = next(R for st, a, R in EINRICHTUNGEN if st == "Nord" and a == "Kirche mit Kirchhof")
_ku = (_kr[1] - _kr[0]) / np.hypot(*(_kr[1] - _kr[0])); _kv = (_kr[3] - _kr[0]) / np.hypot(*(_kr[3] - _kr[0]))
_kL, _kT = np.hypot(*(_kr[1] - _kr[0])), np.hypot(*(_kr[3] - _kr[0]))
_ke = _ku if _ku[0] >= 0 else -_ku
_kn = np.array([-_ke[1], _ke[0]]); _kc = _kr[0] + _ku * _kL / 2 + _kv * _kT / 2
def _kp(a, b): return _kc + _ke * a + _kn * b
def _kpoly(lst): return np.array([_kp(a, b) for a, b in lst])
_ln(np.r_[_kr, _kr[:1]], P["fels"], 1.0, "ST-38 Trockenmauer aus grauem Bruchstein mit aufrecht gestellten Decksteinen")
_tor = _kr[0] + _ku * _kL / 2 + _kv * 0.5
_q1 = _tor + _kv * 3.0; _bq = float((_q1 - _kc) @ _kn)
_ln(np.array([_q1, _kp(-27, _bq), _kp(-27, 0), _kp(-22, 0)]), P["weg"], 2.5, "ST-38 Hauptweg vom Friedhofstor zum Turm")
_g(np.array([_tor - _ku * 2.5, _tor + _ku * 2.5, _tor + _ku * 2.5 + _kv * 3, _tor - _ku * 2.5 + _kv * 3]), P["acker"], "ST-38 überdachtes Friedhofstor aus Eichenholz auf Steinsockel, mit Bänken", 1.0, 0.4)
for _a in np.arange(-44, 45, 4.0):
    for _b in list(np.arange(-31, -14, 3.0)) + list(np.arange(15, 32, 3.0)):
        _p = _kp(_a, _b)
        if all(abs((_p - _kr[0]) @ d_) < l_ - 3 and (_p - _kr[0]) @ d_ > 3 for d_, l_ in ((_ku, _kL), (_kv, _kT))):
            _g(np.array([_p - _ke * 0.3 - _kn * 0.5, _p + _ke * 0.3 - _kn * 0.5, _p + _ke * 0.3 + _kn * 0.5, _p - _ke * 0.3 + _kn * 0.5]), P["fels"], "ST-38 Grabstein im Rasen", 1.0, 0.1)
for _a, _b in ((-40, -8), (-40, 8), (34, -10), (34, 10), (0, -12.5), (0, 12.5)): _pkt(_kp(_a, _b), 2.5, P["gruen"], "ST-38 alte Eibe", 0.9)
_g(_kpoly([(29, -0.4), (30, -0.4), (30, 0.4), (29, 0.4)]), P["fels"], "ST-38 steinernes Kreuz", 1.0, 0.2)
_g(_kpoly([(-22, -3.5), (-15, -3.5), (-15, 3.5), (-22, 3.5)]), P["bau"], "ST-38 Westturm 7 x 7 m mit Zinnenkranz und vier Eckfialen, ca. 29 m", 1.0, 0.6)
for _b0, _b1 in ((-9, -4.5), (4.5, 9)): _g(_kpoly([(-15, _b0), (10, _b0), (10, _b1), (-15, _b1)]), P["fels"], "ST-38 Seitenschiff 25 x 4,5 m mit Pultdach", 1.0, 0.6)
_g(_kpoly([(-15, -4.5), (10, -4.5), (10, 4.5), (-15, 4.5)]), P["fels"], "ST-38 Mittelschiff 25 x 9 m mit Obergaden", 1.0, 0.7)
_g(_kpoly([(10, -3.5), (22, -3.5), (22, 3.5), (10, 3.5)]), P["fels"], "ST-38 eingezogener rechteckiger Chor 12 x 7 m mit großem Ostfenster", 1.0, 0.7)
for _a in (-8.75, -2.5, 3.75):
    for _sg in (-1, 1): _g(_kpoly([(_a - 0.5, _sg * 9), (_a + 0.5, _sg * 9), (_a + 0.5, _sg * 10.1), (_a - 0.5, _sg * 10.1)]), P["fels"], "ST-38 Strebepfeiler", 1.0, 0.3)
GRUNDRISSE.append(("ST-38", "Kirche", _kpoly([(-22, -10.1), (22, -10.1), (22, 10.1), (-22, 10.1)])))
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Ost — Stadion (ST-41), Kirche mit Kirchhof (ST-43) ----
w('<!-- Grundrisse der fertigen Bauwerke, Ost (Gebäudeführer ST-41 und ST-43), 1 Einheit = 1 m (Entwurf) -->')
def _S(a, b): return _sc_ + _su_ * a + _sv_ * b
def _Sp(lst): return np.array([_S(a, b) for a, b in lst])
def _Sr(a0, a1, b0, b1): return _Sp([(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
_SB = 10.0                                                         # Mitte des Stadionbaus 240 x 190 m in der Einfriedung
def _Srr(L, B, r, n=10):
    pts = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        c = (_SB + sx * (L / 2 - r), sy * (B / 2 - r))
        pts += [(c[0] + r * math.cos(math.radians(a0 + 90 * k / n)), c[1] + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return _Sp(pts)
def _ring(aussen, innen, fill, kom, op=1.0):
    w(f'<path d="{_pd(aussen)} {_pd(innen[::-1])}" fill="{fill}" fill-opacity="{op}" fill-rule="evenodd" stroke="{P["kontur"]}" stroke-width="0.3"/><!-- {kom} (Entwurf) -->')
# Gelände 370 x 300 m: Vorplätze (Westen 50 m Hauptvorplatz, sonst 30 m), Einfriedung, innerer Umlauf
_g(STADION, P["weg"], "ST-41 Vorplätze aus Granitpflaster, im Westen 50 m Hauptvorplatz an der Festwiese, sonst 30 m", 0.9, 0.4)
_g(_Sr(-135, 155, -120, 120), P["weg"], "ST-41 innerer Umlauf innerhalb der Einfriedung", 0.95, 0.3)
_ln(np.r_[_Sr(-135, 155, -120, 120), _Sr(-135, 155, -120, 120)[:1]], P["kontur"], 0.8, "ST-41 Einfriedung mit Einlässen und Kontrollen")
for _b in np.arange(-110, 111, 20.0):
    _pkt(_S(-170, _b), 3.0, P["gruen"], "ST-41 Baum am Hauptvorplatz", 0.85)
    _pkt(_S(-150, _b + 10), 0.5, P["kontur"], "ST-41 Laterne am Hauptvorplatz")
# Tragmasten mit Rückspannseilen auf den Diagonalen, ca. 10 m vor den gerundeten Ecken
_r0 = 50.0
for _sx in (-1, 1):
    for _sy in (-1, 1):
        _ec = np.array([_SB + _sx * (120 - _r0) + _sx * _r0 / math.sqrt(2), _sy * (95 - _r0) + _sy * _r0 / math.sqrt(2)])
        _m = _ec + np.array([_sx, _sy]) * (14 / math.sqrt(2)); _an = _m + np.array([_sx, _sy]) * (20 / math.sqrt(2))
        _ln(np.array([_S(*_m), _S(*_an)]), P["kontur"], 0.6, "ST-41 Rückspannseil zum Fundament innerhalb der Einfriedung")
        _g(_Sr(_an[0] - 2, _an[0] + 2, _an[1] - 2, _an[1] + 2), P["bau"], "ST-41 Fundament der Rückspannseile", 1.0, 0.3)
        _g(np.array([_S(_m[0] + 4 * math.cos(t), _m[1] + 4 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)]), P["fels"], "ST-41 Tragmast rund, Durchmesser ca. 8 m, ca. 75 m, Kern aus Stahlbeton in Kalkstein", 1.0, 0.6)
# Atrium um die Westkurve und Pforte
_g(_Sr(_SB - 135, _SB - 120, -45, 45), P["ziegel_h"], "ST-41 Atrium aus rotem Sandstein, neogotisch, vier Geschosse, im Bogen ca. 90 x 15 m", 1.0, 0.6)
for _b in np.linspace(-45, 45, 16): _g(_Sr(_SB - 136.2, _SB - 135, _b - 0.5, _b + 0.5), P["ziegel_h"], "ST-41 Strebepfeiler des Atriums", 1.0, 0.2)
for _sg in (-1, 1): _g(_Sr(_SB - 138, _SB - 131, _sg * 4.5, _sg * 11.5), P["ziegel_h"], "ST-41 Pfeiler der Pforte 7 x 7 m, Rustika, Zeltdach aus Schiefer", 1.0, 0.6)
_ln(np.array([_S(_SB - 134.5, -4.5), _S(_SB - 134.5, 4.5)]), P["kontur"], 0.5, "ST-41 Tor der Pforte, Rundbogen 9 m, Gitter aus Stahl")
_g(_Sr(_SB - 135, _SB - 120, -12, 12), P["fels"], "ST-41 Eingangshalle hinter der Pforte, Boden aus Marmor", 0.9, 0.3)
# Stadionbau: Fassade aus Rundbogenarkaden, Hallen, Umgang, Schüssel, Rasen
_fa = _Srr(240, 190, 50); _fi = _Srr(234.8, 184.8, 47.4); _ua = _Srr(206, 166, 38); _ui = _Srr(200, 160, 35); _si = _Srr(140, 100, 8)
_ring(_fa, _fi, P["fels"], "ST-41 Fassade aus hellem Kalkstein, 60 Rundbögen auf Pfeilern mit Doppelpilastern")
_ring(_fi, _ua, P["weg"], "ST-41 Hallen hinter der Fassade mit Kiosken, Toiletten und Treppen, Galerien hinter den Balustraden")
_ring(_ua, _ui, P["papier"], "ST-41 Umgang 3 m am oberen Rand der Schüssel")
_ring(_ui, _si, P["rot"], "ST-41 Schüssel mit 38 Reihen, rote Sitze", 0.85)
_g(_Sr(_SB + 70, _SB + 100, -40, 40), P["fels"], "ST-41 Stehtribüne in der Ostkurve, Stufen aus Beton, Wellenbrecher schwarz", 0.9, 0.3)
_g(_Srr(140, 100, 8), P["weg"], "ST-41 Innenraum vor der ersten Reihe", 1.0, 0.3)
_g(_Sr(_SB - 60, _SB + 60, -40, 40), P["gruen"], "ST-41 Rasen 120 x 80 m mit Rasenheizung", 1.0, 0.4)
_ln(np.r_[_Sr(_SB - 52.5, _SB + 52.5, -34, 34), _Sr(_SB - 52.5, _SB + 52.5, -34, 34)[:1]], P["papier"], 0.25, "ST-41 Fußballfeld 105 x 68 m")
_ln(np.array([_S(_SB, -34), _S(_SB, 34)]), P["papier"], 0.25, "ST-41 Mittellinie")
_ln(np.array([_S(_SB + 9.15 * math.cos(t), 9.15 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)]), P["papier"], 0.25, "ST-41 Mittelkreis")
for _sg in (-1, 1): _ln(np.array([_S(_SB + _sg * 52.5, -20.16), _S(_SB + _sg * 36, -20.16), _S(_SB + _sg * 36, 20.16), _S(_SB + _sg * 52.5, 20.16)]), P["papier"], 0.25, "ST-41 Strafraum")
for _sg in (-1, 1): _g(_Sr(_SB + _sg * 101 - 3.5, _SB + _sg * 101 + 3.5, -15.5, 15.5), P["bau"], "ST-41 gebogene LED-Videowand ca. 31 x 10 m in den oberen Reihen der Kurve, Umgang dort unterbrochen", 1.0, 0.4)
# Pressebau Süd mit großer Videowand, Logen Nord
_g(_Sr(_SB - 60, _SB + 60, 83, 93), P["fels"], "ST-41 Pressebau ca. 120 x 10 m, drei Geschosse, Logen und Presse", 1.0, 0.6)
_ln(np.array([_S(_SB - 20, 83.3), _S(_SB + 20, 83.3)]), P["bau"], 0.8, "ST-41 große LED-Videowand ca. 40 x 14 m an der Front des Pressebaus")
_g(_Sr(_SB - 60, _SB + 60, -91.8, -83), P["papier"], "ST-41 Logen Nord, ca. 30 Logen in einem Geschoss unter der Fassadenkante, Gang 1,8 m", 1.0, 0.5)
# Ostseite: Glasfront mit LED-Streben und großem Eingang mit Vordach
_ln(_Sp([(_SB + 120.3, -45), (_SB + 120.3, 45)]), P["wasser"], 1.2, "ST-41 Glasfront über die ganze Höhe mit LED-Streben alle 1,5 m (Ostkurve)")
_g(_Sr(_SB + 120, _SB + 128, -12, 12), P["papier"], "ST-41 Vordach aus Glas mit leuchtender LED-Kante, 8 m auskragend, über dem Eingang 24 x 9 m (Dach)", 0.0, 0.5, "1.5 1")
# Hängedach aus ETFE an den Tragmasten, Band des Spielfeldlichts
_g(_Srr(244, 190, 52), P["papier"], "ST-41 Hängedach aus ETFE, Ring außen ca. 244 x 190 m (Dach)", 0.0, 0.8, "4 2")
_g(_Srr(165, 110, 25), P["papier"], "ST-41 Hängedach aus ETFE, Innenkante ca. 165 x 110 m (Dach)", 0.0, 0.8, "4 2")
_g(_Srr(191, 137, 35), P["papier"], "ST-41 Band aus LED-Flutlicht im Dach ca. 191 x 137 m", 0.0, 0.4, "1 2")
GRUNDRISSE.append(("ST-41", "Stadion", _fa))
# ST-43 Kirche Ost: romanische Saalkirche, Westturm 8 x 8 m, Langhaus 26 x 14 m, Chor 7 x 9 m mit halbrunder Apsis (r 3 m), Sakristei 6 x 4 m im Norden als späterer Anbau
_kr = next(R for st, a, R in EINRICHTUNGEN if st == "Ost" and a == "Kirche mit Kirchhof")
_ku = (_kr[1] - _kr[0]) / np.hypot(*(_kr[1] - _kr[0])); _kv = (_kr[3] - _kr[0]) / np.hypot(*(_kr[3] - _kr[0]))
_kL, _kT = np.hypot(*(_kr[1] - _kr[0])), np.hypot(*(_kr[3] - _kr[0]))
_ke = _ku if _ku[0] >= 0 else -_ku
_kn = np.array([-_ke[1], _ke[0]]); _kc = _kr[0] + _ku * _kL / 2 + _kv * _kT / 2
def _kp(a, b): return _kc + _ke * a + _kn * b
def _kpoly(lst): return np.array([_kp(a, b) for a, b in lst])
_ln(np.r_[_kr, _kr[:1]], P["fels"], 1.0, "ST-43 Mauer aus grauem Bruchstein mit Schieferabdeckung")
_tor = _kr[0] + _ku * _kL / 2
_g(np.array([_tor - _ku * 3, _tor + _ku * 3, _tor + _ku * 3 + _kv * 4, _tor - _ku * 3 + _kv * 4]), P["acker"], "ST-43 Torhaus in rot-weißem Fachwerk über einem Rundbogen aus Werkstein", 1.0, 0.4)
_q1 = _tor + _kv * 4.0; _bq = float((_q1 - _kc) @ _kn)
_ln(np.array([_q1, _kp(-27, _bq), _kp(-27, 0), _kp(-22, 0)]), P["weg"], 2.5, "ST-43 Weg vom Torhaus zum Turm")
for _a in np.arange(-44, 45, 4.0):
    for _b in list(np.arange(-31, -13, 3.5)) + list(np.arange(14, 32, 3.5)):
        _p = _kp(_a, _b)
        if all(3 < (_p - _kr[0]) @ d_ < l_ - 3 for d_, l_ in ((_ku, _kL), (_kv, _kT))) and np.hypot(*(_p - _q1)) > 4:
            _g(np.array([_p + _ke * 0.15 + _kn * 0.5, _p - _ke * 0.15 + _kn * 0.5, _p - _ke * 0.15 - _kn * 0.5, _p + _ke * 0.15 - _kn * 0.5]), P["fels"], "ST-43 Grabkreuz aus Stein oder Schmiedeeisen", 1.0, 0.1)
for _a, _b in ((-38, -10), (-38, 10), (30, -12), (30, 12), (-5, -12), (-5, 12)): _pkt(_kp(_a, _b), 3.5, P["gruen"], "ST-43 alte Linde", 0.85)
_g(_kpoly([(23, -1.5), (24, -1.5), (24, 1.5), (23, 1.5)]), P["acker"], "ST-43 Ruhebank am Chor", 1.0, 0.2)
_g(_kpoly([(-22, -4), (-14, -4), (-14, 4), (-22, 4)]), P["bau"], "ST-43 Westturm 8 x 8 m mit Rautenhelm, ca. 34 m", 1.0, 0.6)
_g(_kpoly([(-14, -7), (12, -7), (12, 7), (-14, 7)]), P["papier"], "ST-43 Langhaus 26 x 14 m, Bruchstein weiß verputzt, Lisenen und Rundbogenfriese", 1.0, 0.7)
_g(_kpoly([(12, -4.5), (19, -4.5), (19, 4.5), (12, 4.5)]), P["papier"], "ST-43 Chor 7 x 9 m", 1.0, 0.7)
_g(_kpoly([(19, -3)] + [(19 + 3 * np.sin(t_), -3 * np.cos(t_)) for t_ in np.linspace(0, np.pi, 13)[1:]]), P["papier"], "ST-43 halbrunde Apsis, Halbmesser 3 m", 1.0, 0.7)
_g(_kpoly([(13, -8.5), (19, -8.5), (19, -4.5), (13, -4.5)]), P["papier"], "ST-43 Sakristei 6 x 4 m an der Nordseite des Chors, späterer Anbau", 1.0, 0.7)
GRUNDRISSE.append(("ST-43", "Kirche", _kpoly([(-22, -8.5), (22, -8.5), (22, 7), (-22, 7)])))
# ---- Stufe d (Entwurf): Straßenbahn — Meterspur, drei Linien, Ringlinie, Sonderlinie; Knotenpunkt Bahnhof ----
from scipy.sparse import coo_matrix as _coo
from scipy.sparse.csgraph import dijkstra as _dij
_strm = np.zeros((_nys, _nxs), bool)
for _l in _EXIST:
    for _p in _dicht(_l, 3.0):
        _i, _j = int((_p[1] - _y0s) / _rs), int((_p[0] - _x0s) / _rs)
        if 0 <= _i < _nys and 0 <= _j < _nxs: _strm[_i, _j] = True
_strm = ndimage.binary_dilation(_strm, iterations=1)
_sidx = -np.ones(_strm.shape, int); _sc = np.argwhere(_strm); _sidx[_sc[:, 0], _sc[:, 1]] = np.arange(len(_sc))
_r_, _c_, _w_ = [], [], []
for _di, _dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
    _a = _sc; _b = _sc + np.array([_di, _dj]); _ok = (_b[:, 0] < _nys) & (_b[:, 1] >= 0) & (_b[:, 1] < _nxs)
    _a, _b = _a[_ok], _b[_ok]; _ok2 = _strm[_b[:, 0], _b[:, 1]]
    _r_.append(_sidx[_a[_ok2, 0], _a[_ok2, 1]]); _c_.append(_sidx[_b[_ok2, 0], _b[_ok2, 1]]); _w_.append(np.full(_ok2.sum(), math.hypot(_di, _dj)))
_sg = _coo((np.concatenate(_w_), (np.concatenate(_r_), np.concatenate(_c_))), shape=(len(_sc), len(_sc))).tocsr()
_spts = np.c_[_XX[_sc[:, 0], _sc[:, 1]], _YY[_sc[:, 0], _sc[:, 1]]]; _stree = cKDTree(_spts)
def _strassenweg(a, b):
    """kürzester Weg auf vorhandenen Straßen (10-m-Raster), geglättet"""
    ia = _stree.query(a)[1]; ib = _stree.query(b)[1]
    _d, _pr = _dij(_sg, directed=False, indices=ia, return_predecessors=True)
    pth = [ib]
    while pth[-1] != ia: pth.append(_pr[pth[-1]])
    pts = _spts[pth[::-1]]
    pts = np.c_[ndimage.gaussian_filter1d(pts[:, 0], 2, mode="nearest"), ndimage.gaussian_filter1d(pts[:, 1], 2, mode="nearest")]
    return np.r_[np.array(a, float)[None], pts, np.array(b, float)[None]]
def _bis(line, p, rueck=False):
    """Linie bis zum nächsten Punkt an p (oder ab p)"""
    k = int(np.argmin(np.hypot(*(np.asarray(line) - p).T)))
    return np.asarray(line)[k:] if rueck else np.asarray(line)[:k + 1]
_BHF_O = np.array([BAHNHOF[0] + 75.0, BAHNHOF[1] - 100.0])          # Haltestelle Bahnhofsplatz (Ostseite)
_BHF_W = np.array([BAHNHOF[0] - 75.0, BAHNHOF[1] - 100.0])          # Westseite des Platzes
_BHF_M = np.array([BAHNHOF[0] + 58.0, BAHNHOF[1] - 137.0])       # Haltestelle der Straßenbahn im Oststreifen des Bahnhofsplatzes (ST-23)
_SUED_A = np.asarray(HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"], float)
_sa_d = _dicht(_SUED_A, 5.0)
# Linie 1: Talstation – Arena – Nordtor – Hauptplatz – Südtor – Bahnhof
_na = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 5.0)[::-1]
_l1 = [_na, _bis(_dicht(ALT_HAUPT["Untertorstraße (Nordtor – Platz Nordecke)"], 5.0), np.array([X0 - 4, YC - 62])),
       np.array([(X0 - 4, YC - 50), (X0 - 4, YC + 50)]),
       _dicht(ALT_HAUPT["Diviciacosstraße (Südtor – Brücke – Platz Südostecke)"], 5.0)[::-1],
       _bis(_sa_d[::-1], np.array([12030.0, 12860.0])), _strassenweg(np.array([12030.0, 12860.0]), _BHF_O), _BHF_M[None]]
LINIE_1 = np.concatenate(_l1)
# Linie 2: Westachse am Stadtrand – Schulzentrum – Westtor – Hauptplatz – Osttor – Stadion – Glenhaven
_wa_ = _dicht(np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float), 5.0)
_wa_ = _wa_[: [i for i, p in enumerate(_wa_) if p[0] < 11000 and not _cityP.contains_point(p)][0] + 1][::-1]
_oa_ = _dicht(np.r_[np.asarray(HAUPT["Ostachse (Altstadt – Stadion – Glenhaven)"], float), LANDSTR_O[1:]], 5.0)
LINIE_2 = np.concatenate([_wa_, _bis(_dicht(ALT_HAUPT["Salzstraße (Westtor – Platz Westscheitel)"], 5.0), TRAM[0] + np.array([-12.0, -3.0])), TRAM,
                          _dicht(ALT_HAUPT["Pilgerstraße (Osttor – südlich der Kathedrale – Platz Südostecke)"], 5.0)[::-1], _oa_])
# Linie 3: Ringlinie über den Bahnhof (Gleise verlassen den Ring im Bahnhofsviertel und führen über den Bahnhofsplatz)
_mr = _dicht(MRING, 5.0)
_iA = int(np.argmin(np.hypot(*(_mr - np.array([12034.0, 12189.0])).T)))
_bw = _strassenweg(_BHF_W, np.array([BAHNHOF[0], 12500.0]))
_cand = [i for i, p in enumerate(_mr) if p[0] < 11900 and p[1] > 11900]
_iB = min(_cand, key=lambda i: np.hypot(*(_mr[i] - np.array([BAHNHOF[0], 12100.0])))) if _cand else _iA
_n = len(_mr)
_arc1 = np.r_[_mr[_iB:], _mr[:_iA + 1]] if _iB > _iA else _mr[_iB:_iA + 1]
_arc2 = np.r_[_mr[_iA:], _mr[:_iB + 1]] if _iA > _iB else _mr[_iA:_iB + 1]
_lang = _arc1 if length(_arc1) > length(_arc2) else _arc2
if np.hypot(*(_lang[0] - _mr[_iB])) > 1: _lang = _lang[::-1]               # beginnt bei B, endet bei A
_sar = _sa_d[::-1]; _ka = int(np.argmin(np.hypot(*(_sar - _mr[_iA]).T))); _kb = int(np.argmin(np.hypot(*(_sar - np.array([12030.0, 12860.0])).T)))
LINIE_3 = np.concatenate([_lang, _sar[_ka:_kb + 1], _strassenweg(np.array([12030.0, 12860.0]), _BHF_O), _BHF_M[None], _dicht(np.array([(BAHNHOF[0] + 58.0, BAHNHOF[1] - 137.0), (BAHNHOF[0] + 58.0, BAHNHOF[1] - 160.0), (BAHNHOF[0], BAHNHOF[1] - 160.0), (BAHNHOF[0], 12620.0)]), 5.0), _strassenweg(np.array([BAHNHOF[0], 12620.0]), _mr[_iB])])
# Sonderlinie E: Bahnhof – Südostachse – Betriebshof – Rennstrecke
_soa = _dicht(np.asarray(HAUPT["Südostachse (Bahnhof – Rennstrecke)"], float), 5.0)
LINIE_E = np.concatenate([_BHF_M[None], _BHF_O[None], _strassenweg(_BHF_O, _soa[0]), _soa, _dicht(ZUF_RENN, 5.0)])
_bh = BETRIEB["strassenbahn_betriebshof"]
BETRIEBSGLEIS = np.array([_bp + _bu * 110, _bp + _bu * 110 + _bv * 15, _bh.mean(0)])
TRAM_LINIEN = {"Linie 1 (Seilbahn – Arena – Hauptplatz – Bahnhof)": LINIE_1, "Linie 2 (West – Hauptplatz – Stadion – Glenhaven)": LINIE_2,
               "Linie 3 (Ringlinie über den Bahnhof)": LINIE_3, "Linie E (Bahnhof – Betriebshof – Rennstrecke, nur zu Veranstaltungen)": LINIE_E}
# Haltestellen: rund alle 400 m je Linie, Endpunkte, Knoten; nahe beieinander liegende werden zusammengelegt
_ls = cKDTree(np.concatenate([_dicht(l, 10.0) for l in TRAM_LINIEN.values()]))
_hk, _hk2 = [], []
for _a in TRAM_LINIEN.values():                                       # Kreuzungen der Linien als Haltestellen, zuerst gesetzt, damit sie beim Zusammenlegen Vorrang haben
    for _b in TRAM_LINIEN.values():
        if _a is _b: continue
        _tb = cKDTree(_dicht(_b, 10.0)); _da = _dicht(_a, 10.0); _q = _tb.query(_da)[0]
        _iw = np.where(_q < 12)[0]
        for _run in np.split(_iw, np.where(np.diff(_iw) > 1)[0] + 1):
            if len(_run) == 0: continue
            _kc = _run[len(_run) // 2]; _db = _dicht(_b, 10.0); _jb = int(_tb.query(_da[_kc])[1])
            _ta = _da[min(_kc + 2, len(_da) - 1)] - _da[max(_kc - 2, 0)]; _tb_ = _db[min(_jb + 2, len(_db) - 1)] - _db[max(_jb - 2, 0)]
            _cw = abs(float(np.dot(_ta, _tb_))) / max(np.hypot(*_ta) * np.hypot(*_tb_), 1e-9)
            if len(_run) <= 6 and _cw < 0.7: _hk.append(_da[_kc])          # echte Kreuzung (Winkel über ca. 45°): Vorrang
            else: _hk2.extend(_da[_k] for _k in _run[::30])                   # gemeinsamer Abschnitt: wie bisher, ohne Vorrang
_hs = [_BHF_M, np.array([X0 - 4, YC + 50.0]), np.array(TAL)] + _hk
for _l in TRAM_LINIEN.values():
    _d = np.r_[0, np.cumsum(np.hypot(*np.diff(_l, axis=0).T))]
    for _s in list(np.arange(0, _d[-1], 400.0)) + [_d[-1]]:
        _hs.append(np.array([np.interp(_s, _d, _l[:, 0]), np.interp(_s, _d, _l[:, 1])]))
_hs += _hk2
HALTESTELLEN = []
for _p in _hs:
    if all(np.hypot(*(_p - q)) > 220 for q in HALTESTELLEN): HALTESTELLEN.append(_p)
# außerhalb der Stadt nur Haltestellen an Orten, höchstens rund 1000 m Abstand (Entwurf)
_HS_WEG = [(13658, 8366), (14421, 8127), (15193, 7914), (15957, 7679), (15184, 10411), (15960, 10214)]
HALTESTELLEN = [p for p in HALTESTELLEN if min(np.hypot(p[0] - q[0], p[1] - q[1]) for q in _HS_WEG) > 30]
w('<!-- Stufe d (Entwurf): Straßenbahn, Meterspur, in der Stadt zweigleisig, nach Glenhaven eingleisig mit Ausweichen; Knotenpunkt Bahnhofsplatz -->')
for nm, l_ in TRAM_LINIEN.items():
    w(f'<path d="{poly_d(l_[::2], False)}" fill="none" stroke="{P["rot"]}" stroke-width="{5 * LS:.0f}" stroke-opacity="0.85" stroke-linejoin="round" stroke-linecap="round"/><!-- Straßenbahn {nm}, ca. {length(l_) / 1000:.1f} km (Entwurf) -->')
w(f'<path d="{poly_d(BETRIEBSGLEIS, False)}" fill="none" stroke="{P["rot"]}" stroke-width="{4 * LS:.0f}" stroke-dasharray="{12 * LS:.0f} {8 * LS:.0f}"/><!-- Betriebsgleis zum Straßenbahn-Betriebshof (Entwurf) -->')
for _p in HALTESTELLEN:
    w(f'<circle cx="{_p[0]:.0f}" cy="{_p[1]:.0f}" r="{9 * LS:.0f}" fill="{P["papier"]}" stroke="{P["rot"]}" stroke-width="{3 * LS:.0f}"/><!-- Haltestelle (Entwurf) -->')
txt(BAHNHOF[0], BAHNHOF[1] - 180, "Knotenpunkt Bahnhof", 18, P["rot"])
HS_NAMEN = [(11708, 12813, 'De-la-Haye-Straße'), (11996, 10765, 'Hauptplatz'), (16715, 7417, 'Talstation'), (12188, 9625, 'Aubry-Ring Nord'), (10571, 10896, 'Aubry-Ring'), (13644, 11056, 'Dónalsplatz'), (16336, 7551, 'Seilbahnwiese'), (15576, 7801, 'Birkenschlag'), (14807, 8021, 'Hangwald'), (14037, 8239, 'Langacker'), (13287, 8514, 'Tankstelle Ategnatastraße'), (12921, 8675, 'Wasserwerk'), (12554, 8834, 'Ambigatosring'), (12177, 8949, 'Arena'), (12016, 9237, 'Leichtathletikstadion'), (12170, 9976, 'Grundschule'), (12067, 10351, 'Untertor'), (12003, 11083, 'Diviciacosbrücke'), (11991, 11466, 'Südtor'), (12013, 11863, 'Kanalviertel'), (12027, 12263, 'Gärtnerei'), (12040, 12663, 'Thibodeaustraße'), (9622, 11037, 'Ulfsring'), (10016, 10969, 'Bunte Reihe'), (10811, 10881, 'Schulzentrum'), (11210, 10856, 'Westtor'), (11600, 10773, 'Salzbrücke'), (12331, 10828, 'Kathedrale'), (12710, 10951, 'Osttor'), (13107, 10995, 'Schlackenweg'), (13901, 11093, 'Hanfweg'), (14297, 11150, 'Festwiese'), (14557, 10847, 'Ambigatosring Ost'), (14815, 10541, 'Umspannwerk'), (15572, 10310, 'Kornfeld'), (16350, 10125, 'Glenhaven Ortseingang'), (16744, 10063, 'Glenhaven'), (11693, 11975, 'Rote-Bete-Weg'), (11327, 11818, 'Möhrenstraße'), (10998, 11622, 'Steinarplatz'), (10687, 11373, 'Altwiek'), (10627, 10610, 'Mühlkanal'), (10733, 10226, 'Kloster'), (11016, 9953, 'Wache'), (11397, 9837, 'Hauptfriedhof'), (11785, 9740, 'Islastraße'), (12566, 9642, 'Arenapark'), (12774, 9880, 'Schafweide'), (13191, 10092, 'Nualastraße'), (13360, 10454, 'Bláthnaidgasse'), (13539, 10810, 'Urquhartstraße'), (13529, 11560, 'Feldkirche'), (13295, 11884, 'Hauptwache'), (12981, 12127, 'Scheunenweg'), (12636, 12214, 'Rosenstraße'), (12241, 12182, 'Greenwoodstraße'), (11649, 12539, 'Ringbrücke'), (12398, 12995, 'Gärtnerring'), (12863, 12875, 'Himbeerstraße'), (13248, 12765, 'Luzernegasse'), (13637, 12675, 'Lerchenweg'), (14028, 12588, 'Gebhardtring'), (14422, 12528, 'Heizkraftwerk'), (14764, 12603, 'Am Betriebshof'), (14982, 12938, 'Fahrerlager'), (15220, 13260, 'Rennstrecke'), (11977, 12875, 'Bahnhof')]
_hn = 0
for _x, _y, _n in HS_NAMEN:
    if any(np.hypot(_x - p[0], _y - p[1]) < 30 for p in HALTESTELLEN):
        w(f'<text x="{_x + 14:.0f}" y="{_y - 10:.0f}" font-size="11" fill="{P["rot"]}" font-family="sans-serif" stroke="{P["papier"]}" stroke-width="2" paint-order="stroke">{_n}</text><!-- Haltestelle {_n} (Entwurf) -->'); _hn += 1
print("HALTESTELLEN_NAMEN", _hn, "von", len(HALTESTELLEN))
_ue_hs = sum(np.hypot(*(np.array(_hs) - p).T).min() < 1 for p in HALTESTELLEN)
print("TRAM", json.dumps(dict(linien_km={k.split(" (")[0]: round(length(v) / 1000, 2) for k, v in TRAM_LINIEN.items()},
                              netz_km=round(sum(length(l) for l in [_dicht(v, 10.0) for v in TRAM_LINIEN.values()]) / 1000, 1), haltestellen=len(HALTESTELLEN)), ensure_ascii=False))
# ---- Dörfer (Entwurf): Glenhaven als Bergdorf der Rocky Mountains (Straßendorf), Neelville als alpines Bauerndorf (Haufendorf um einen Anger) ----
def _rr(p_, u_, v_, a0, a1, b0, b1): return np.array([p_ + u_ * a + v_ * b for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
def _auf_linie(line, s_):
    d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    p_ = np.array([np.interp(s_, d_, line[:, 0]), np.interp(s_, d_, line[:, 1])]); q_ = np.array([np.interp(s_ + 5, d_, line[:, 0]), np.interp(s_ + 5, d_, line[:, 1])])
    u_ = (q_ - p_) / np.hypot(*(q_ - p_)); return p_, u_, np.array([-u_[1], u_[0]])
def _hoefe(umriss, linien, anzahl, seed_):
    """Bauernhöfe am Ortsrand: Hofstelle 50 x 40 m mit Wohnhaus, Scheune und Stall, zum Ortsinneren gedreht, gleichmäßig verteilt"""
    c_ = umriss.mean(0); P_ = _MP(umriss); t_ = cKDTree(np.concatenate([_dicht(l_, 3.0) for l_, _ in linien])); out = []
    for ang in np.linspace(0, 2 * np.pi, 144, endpoint=False) + seed_:
        v_ = np.array([np.cos(ang), np.sin(ang)]); r_ = 0.0
        while P_.contains_point(c_ + v_ * (r_ + 5)): r_ += 5
        p_ = c_ + v_ * (r_ - 30); u_ = np.array([-v_[1], v_[0]])
        R = _rr(p_, u_, v_, -25, 25, -20, 20)
        sm = np.array([R[0] + (R[1] - R[0]) * a + (R[3] - R[0]) * b for a in np.linspace(0, 1, 7) for b in np.linspace(0, 1, 7)])
        if not all(P_.contains_point(q) for q in sm) or t_.query(sm)[0].min() < 5: continue
        if any(np.hypot(*(p_ - o[1])) < 2 * np.pi * r_ / (anzahl + 1) * 0.8 for o in out): continue
        out.append((R, p_, u_, v_))
    out = sorted(out, key=lambda o: np.arctan2(*(o[1] - c_)[::-1]))
    sel = [out[int(round(i * len(out) / anzahl))] for i in range(anzahl)] if len(out) >= anzahl else out
    H = []
    for R, p_, u_, v_ in sel:     # v_ zeigt nach außen; Hof zur Straße (innen)
        H.append(dict(gelaende=R, teile=[_rr(p_, u_, v_, -22, -8, -18, -6), _rr(p_, u_, v_, -4, 22, 2, 16), _rr(p_, u_, v_, -22, -6, 2, 16)], mitte=p_))
    return H
DOERFER = {}
# Glenhaven: Hauptstraße von der Landstraße bis zum Beginn der Passstraße
_ho = np.array([LANDSTR_O[-1], (17000.0, 10070.0), (17150.0, 10080.0), (17300.0, 10070.0), PASS[0]])
_ho = _dicht(bogen(_ho, 40), 4.0)
_PDO = _MP(DORF_O)
_lin_do = [(_ho, 8)]
_beschrift(_ho, "Blandovikastraße", 12)   # Hauptstraße von Glenhaven (nachgetragen 05.12.2026)
_pu = np.array([1.0, 0.0])
_DO_R = np.r_[DORF_O, DORF_O[:1]]
_in_do = lambda p, r_=45.0: _PDO.contains_point(p) and _dseg_pt(p, _DO_R) > r_      # Gassen enden vor dem Ortsrand (Platz für Höfe und Wiesen)
for off in (-105.0, 105.0):                                     # Hintergassen, leicht geschwungen
    _hg = _ho + np.array([0.0, off]) + np.c_[np.zeros(len(_ho)), 12 * np.sin(np.linspace(0, 3 * np.pi, len(_ho)))]
    _lin_do += [(sg, 5) for sg in _abschnitte(_hg, _in_do) if length(sg) > 80]
for k_, xq in enumerate(np.arange(16950.0, 17450.0, 110.0)):     # Quergassen, leicht schräg
    _lin_do += [(sg, 5) for sg in _abschnitte(np.array([(xq - 15 + 10 * (k_ % 3), 9850.0), (xq + 15 - 10 * (k_ % 2), 10330.0)]), _in_do) if length(sg) > 40]
_sd = lambda s_: _auf_linie(_ho, s_)
_p, _u, _v = _sd(95.0)
_vn = _v if _v[1] < 0 else -_v                                    # Nordseite
_vs = -_vn
_DPLATZ_O = blob(*(_p + _vn * 26), 26, 18, rot=0.0, rough=0.08, n=20, seed=401)
_E_O = []
# Einmündungen der Gassen in die Hauptstraße (Bogenlänge), damit keine Einrichtung auf einer Gasse steht
_hd = np.r_[0, np.cumsum(np.hypot(*np.diff(_ho, axis=0).T))]; _ht = cKDTree(_ho)
_kreuz_s = []
for l_, b_ in _lin_do[1:]:
    dd, ii = _ht.query(_dicht(l_, 2.0))
    if dd.min() < 12: _kreuz_s.append(float(_hd[ii[np.argmin(dd)]]))
_belegt_s = {"n": [(60.0, 130.0)], "s": []}                       # Dorfplatz an der Nordseite
def _setze(L_, seite, s0):
    s_ = s0
    while s_ < _hd[-1] - L_:
        a_, b_ = s_ - L_ / 2 - 4, s_ + L_ / 2 + 4
        if all(b_ < k - 9 or a_ > k + 9 for k in _kreuz_s) and all(b_ < x0 or a_ > x1 for x0, x1 in _belegt_s[seite]):
            _belegt_s[seite].append((a_, b_)); return s_
        s_ += 2.0
    return None
for art, s0, L_, T_, seite in (("Kirche mit Kirchhof", 140, 60, 45, "n"), ("Rathaus", 200, 25, 15, "n"), ("Café und Restaurant", 230, 20, 15, "n"),
                               ("Feuerwehrhaus (1–2 Fahrzeuge)", 55, 25, 30, "s"), ("Tante-Emma-Laden", 90, 15, 12, "s"), ("Kita", 110, 40, 40, "s"),
                               ("Gasthaus mit Frühstückspension", 320, 25, 18, "s"), ("Gasthaus mit Frühstückspension", 360, 25, 18, "s"), ("Gasthaus mit Frühstückspension", 400, 25, 18, "s")):
    s_ = _setze(L_, seite, float(s0))
    if s_ is None: print("KEIN PLATZ Dorf", art); continue
    p_, u_, v_ = _sd(s_); vv = _vn if seite == "n" else _vs
    if np.dot(v_, vv) < 0: v_ = -v_
    _E_O.append((art, _rr(p_, u_, v_, -L_ / 2, L_ / 2, 7, 7 + T_)))
DOERFER["Glenhaven"] = dict(umriss=DORF_O, linien=_lin_do, platz=_DPLATZ_O, einr=_E_O, hoefe=_hoefe(DORF_O, _lin_do, 5, 0.05), hofladen=set(),
    typen={"berg": dict(w=(9, 13), d=(10, 13), vor=(3, 6), abst=(8, 14), neben=((4, 6), (3, 4), (6, 12)), farbe="#a9825c", name="Blockhäuser und Holzcottages (Rocky Mountains)")}, typ="berg", seed=20261123)
# Neelville: Anger mit Ringstraße, Gassen nach außen, Anschluss an Bundesstraße und Haltepunkt
_cv = DORF_V.mean(0); _PDV = _MP(DORF_V)
_tt = np.linspace(0, 2 * np.pi, 60)
ANGER = np.c_[_cv[0] + 75 * np.cos(_tt), _cv[1] + 32 * np.sin(_tt)]
_ring_v = np.c_[_cv[0] + 92 * np.cos(_tt), _cv[1] + 48 * np.sin(_tt)]
_lin_dv = [(_ring_v, 7)]
for k_, ang in enumerate(np.radians([10, 60, 120, 170, 215, 265, 320])):
    a_ = np.array([_cv[0] + 92 * np.cos(ang), _cv[1] + 48 * np.sin(ang)]); b_ = _cv + np.array([np.cos(ang), np.sin(ang)]) * 420
    m_ = (a_ + b_) / 2 + np.array([-np.sin(ang), np.cos(ang)]) * (25 if k_ % 2 else -25)
    _lin_dv += [(sg, 5) for sg in _abschnitte(bogen([a_, m_, b_], 30), lambda p: _PDV.contains_point(p)) if length(sg) > 60]
_DV_R = np.r_[DORF_V, DORF_V[:1]]
_ring2_v = np.c_[_cv[0] + 190 * np.cos(_tt), _cv[1] + 125 * np.sin(_tt)] + np.c_[8 * np.sin(3 * _tt), 6 * np.cos(2 * _tt)]
_lin_dv += [(sg, 5) for sg in _abschnitte(_ring2_v, lambda p: _PDV.contains_point(p) and _dseg_pt(p, _DV_R) > 40) if length(sg) > 60]     # äußerer Dorfweg
_bk = BUNDESSTR[np.argmin(np.hypot(*(BUNDESSTR - _cv).T))]
_lin_dv.append((_dicht(np.array([_ring_v[0], _bk]), 4.0), 6))                                       # Dorfstraße zur Bundesstraße
_lin_dv.append((_dicht(np.array([_ring_v[30], np.array(HP_DORF)]), 4.0), 5))                         # Weg zum Haltepunkt
_E_V = []
for art, ang, L_, T_ in (("Kirche mit Kirchhof", 90, 60, 45), ("Rathaus", 0, 25, 15), ("Café und Restaurant", 35, 32, 15), ("Feuerwehrhaus (1–2 Fahrzeuge)", 200, 25, 30), ("Kita", 250, 40, 40)):
    t_ = np.radians(ang); p_ = np.array([_cv[0] + 92 * np.cos(t_), _cv[1] + 48 * np.sin(t_)])
    nrm = np.array([np.cos(t_) / 92, np.sin(t_) / 48]); v_ = nrm / np.hypot(*nrm); u_ = np.array([-v_[1], v_[0]])
    a0_ = -10.0 if art.startswith("Café") else -L_ / 2                                          # Café: Haus 20 m wie bisher, Gastgarten 12 m zur Kirche hin (Entwurf)
    _E_V.append((art, _rr(p_, u_, v_, a0_, a0_ + L_, 7, 7 + T_)))
_hv = _hoefe(DORF_V, _lin_dv, 5, 0.12)
DOERFER["Neelville"] = dict(umriss=DORF_V, linien=_lin_dv, platz=ANGER, einr=_E_V, hoefe=_hv, hofladen={0, 2},
    typen={"bauer": dict(w=(9, 12), d=(9, 12), vor=(4, 8), abst=(10, 16), neben=((5, 8), (4, 6), (8, 16)), farbe="#c08a5a", name="Bauern- und Wohnhäuser (alpin)")}, typ="bauer", seed=20261124)
# ---- Burgruine Caisteal Nèill (Entwurf): Ruine der Ritterburg des Hauses des Néel, flach, dicht am Dorfrand von Neelville ----
_ru_hind = [(BUNDESSTR, 30), (BAHN_SCHLEIFE, 40), (np.array([HP_DORF, np.array(HP_DORF) + 1.0]), 60)] + [(l_, 15) for l_, _ in _lin_dv]
_ru_best = None
for _ang in np.linspace(0, 2 * np.pi, 180, endpoint=False):
    _v = np.array([np.cos(_ang), np.sin(_ang)]); _r = 0.0
    while _PDV.contains_point(_cv + _v * (_r + 5)): _r += 5
    _c = _cv + _v * (_r + 45); _u = np.array([-_v[1], _v[0]])
    _R = _rr(_c, _u, _v, -32, 32, -22, 22)
    _sm = np.array([_R[0] + (_R[1] - _R[0]) * a + (_R[3] - _R[0]) * b for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9)])
    if any(_PDV.contains_point(q) for q in _sm): continue
    if any(cKDTree(_dicht(np.asarray(l_, float), 3.0) if len(_dicht(np.asarray(l_, float), 3.0)) else np.asarray(l_, float)).query(_sm)[0].min() < d_ for l_, d_ in _ru_hind): continue
    _dd = float(np.hypot(*(_c - _cv)))
    if _ru_best is None or _dd < _ru_best[0]: _ru_best = (_dd, _R, _c, _u, _v)
RUINE_NEEL = None
if _ru_best is None: print("KEIN PLATZ Burgruine")
else:
    _dd, _R, _c, _u, _v = _ru_best
    _gate = _c - _v * 22; _kl = np.concatenate([_dicht(np.asarray(l_, float), 3.0) for l_, _ in _lin_dv]); _ziel = _kl[np.argmin(np.hypot(*(_kl - _gate).T))]
    RUINE_NEEL = dict(mauer=_R, bergfried=_rr(_c + _v * 8 + _u * 18, _u, _v, -5, 5, -5, 5), palas=_rr(_c + _v * 12 - _u * 10, _u, _v, -12, 12, -5, 5),
                      tor=_gate, weg=np.array([_ziel, _gate]))
    print("BURGRUINE", [round(float(x)) for x in _c], "Abstand Dorfmitte", round(_dd), "Abstand Dorfrand ca. 45", "Burgweg", round(float(np.hypot(*(_gate - _ziel)))))
    _RN = RUINE_NEEL
    w(f'<path d="{poly_d(_RN["weg"], close=False)}" fill="none" stroke="#b9a98c" stroke-width="4"/><!-- Burgweg zur Ruine (Entwurf) -->')
    w(f'<path d="{poly_d(_RN["mauer"])}" fill="#b8cf9a" fill-opacity="0.6" stroke="#6f6a63" stroke-width="2.5" stroke-dasharray="14 3 4 3"/><!-- Burgruine Caisteal Nèill, Ringmauer ca. 64 x 44 m (Entwurf) -->')
    for _k in ("bergfried", "palas"): w(f'<path d="{poly_d(_RN[_k])}" fill="none" stroke="#6f6a63" stroke-width="2" stroke-dasharray="6 2"/><!-- Ruine {_k} (Entwurf) -->')
    txt(_c[0], _c[1] + 4, "Caisteal Nèill", 11, P["schrift"], italic=True)
# ---- Reste der Steinwälle von 842-858 bei Glenhaven: Trockenmauern an den Weiden nördlich und östlich des Dorfs ----
_PDO = _MP(DORF_O); _do_c = np.asarray(DORF_O, float).mean(0)
_sw_hind = np.concatenate([_dicht(np.asarray(l_, float), 3.0) for l_ in (PASS, LANDSTR_O, ZUF_RENN)]); _sw_tree = cKDTree(_sw_hind)
STEINWAELLE = []
for _a0, _a1 in ((-2.35, -1.95), (-1.6, -1.15), (-0.85, -0.45), (-0.2, 0.2)):
    _ang = np.linspace(_a0, _a1, 25); _pts = []
    for _a in _ang:
        _dir = np.array([np.cos(_a), np.sin(_a)]); _r = 0.0
        while _PDO.contains_point(_do_c + _dir * _r): _r += 5.0
        _pts.append(_do_c + _dir * (_r + 110.0))
    _pts = np.array(_pts); _ok = _sw_tree.query(_pts)[0] > 25.0
    if _ok.sum() >= 2:
        _seg = _pts[_ok]; STEINWAELLE.append(_seg)
        w(f'<path d="{poly_d(_seg, close=False)}" fill="none" stroke="#8c8778" stroke-width="2" stroke-dasharray="5 2"/><!-- Rest der Steinwälle von 842-858, Trockenmauer, ca. {length(_seg):.0f} m (Entwurf) -->')
print("STEINWAELLE", [round(length(s_)) for s_ in STEINWAELLE], "Abstand Dorfrand ca. 110 m")
# Candlewick am Karsee Ost (Entwurf): Straßendorf im Stil der amerikanischen Bergbaustadt, Main Street am Nordufer, Terrassen am Hang, Schaubergwerk darüber
BERGS = blob(20190, 12245, 150, 105, rot=-0.08, rough=0.1, n=36, seed=611)
_PBS = _MP(BERGS)
_jk = int(np.argmin(np.hypot(*(np.asarray(PASS, float) - np.array([20330.0, 12330.0])).T))); _J = np.asarray(PASS, float)[_jk]
_ms = _dicht(bogen(np.array([_J, (20230.0, 12318.0), (20140.0, 12322.0), (20080.0, 12312.0)]), 40), 3.0)          # Main Street 8 m
_tr = _dicht(bogen(np.array([(20100.0, 12205.0), (20150.0, 12198.0), (20195.0, 12205.0)]), 30), 3.0)               # Terrassenstraße 5 m
_hg1 = _dicht(np.array([(20040.0, 12312.0), (20030.0, 12205.0)]), 3.0); _hg2 = _dicht(np.array([(20180.0, 12319.0), (20190.0, 12206.0)]), 3.0)
_MINE = np.array([20440.0, 12110.0])
_bw = _dicht(bogen(np.array([_dicht(np.asarray(PASS, float), 3.0)[np.argmin(np.hypot(*(_dicht(np.asarray(PASS, float), 3.0) - np.array([20290.0, 12240.0])).T))], (20350.0, 12215.0), (20370.0, 12165.0), _MINE + np.array([-35.0, 22.0])]), 30), 3.0)   # Bergwerksweg 4 m
_bw = np.r_[_dicht(np.asarray(PASS, float), 3.0)[np.argmin(np.hypot(*(_dicht(np.asarray(PASS, float), 3.0) - _bw[0]).T))][None, :], _bw]
_lin_bs = [(_ms, 8), (_tr, 5), (_hg2, 5)]
_sm = lambda s_: _auf_linie(_ms, s_)
_E_B = []
def _eb(art, s_, L_, T_, seite, ab=5):
    p_, u_, v_ = _sm(s_); v_ = v_ if (v_[1] < 0) == (seite == "n") else -v_
    _E_B.append((art, _rr(p_, u_, v_, -L_ / 2, L_ / 2, ab, ab + T_)))
_eb("Feuerwehrhaus (1 Fahrzeug), davor Vorplatz 14 × 10 m", 72, 14, 18, "n", ab=14); _eb("General Store mit Post und Café", 150, 16, 14, "n"); _eb("Hotel mit Saloon-Bar", 120, 28, 18, "s")
_pt, _ut, _vt = _auf_linie(_tr, 45.0); _vt = _vt if _vt[1] > 0 else -_vt
_E_B.append(("Kirche", _rr(_pt, _ut, _vt, -14, 14, 4, 26)))
_pp, _up, _vp = _sm(110.0); _vp = _vp if _vp[1] < 0 else -_vp
_BPLATZ = blob(*(_pp + _vp * 14), 16, 9, rot=float(np.arctan2(_up[1], _up[0])), rough=0.05, n=18, seed=612)
_bh = np.asarray(PASS, float)[max(_jk - 3, 0)]
BERGWERK = blob(*_MINE, 45, 32, rot=0.2, rough=0.08, n=20, seed=613)
_bpd = _dicht(np.asarray(PASS, float), 5.0); _bpd = _bpd[np.hypot(*(_bpd - np.array([20150.0, 12300.0])).T) < 500]
_pt_ = np.gradient(_bpd, axis=0); _pt_ /= np.maximum(np.hypot(*_pt_.T), 1e-9)[:, None]; _pn = np.c_[-_pt_[:, 1], _pt_[:, 0]]
_pass_band = np.r_[_bpd + _pn * 20, (_bpd - _pn * 20)[::-1]]                                      # kein Haus und kein Spielplatz an der Passstraße
DOERFER["Candlewick"] = dict(umriss=BERGS, linien=_lin_bs, platz=_BPLATZ, einr=_E_B, hoefe=[], hofladen=set(),
    typen={"main": dict(w=(7.5, 15), d=(14, 20), vor=(0, 0.5), abst=(0, 0.6), farbe="#b0703c", name="Holzhäuser mit Scheinfassade und Backsteinhäuser (Main Street)"),
           "hang": dict(w=(8, 11), d=(8, 10), vor=(3, 5), abst=(12, 18), neben=((3, 5), (3, 4), (4, 8)), farbe="#c08a5a", name="Wohnhäuser aus Holz am Hang")},
    typ="hang", seed=20261123, typ_fn=lambda p: "main" if _dseg_pt(p, _ms) < 26 else "hang", sperr=[KS["Karsee Ost"], _pass_band])
DORF_STATS = {}
for dn, D in DOERFER.items():
    w(f'<!-- Dorf (Entwurf): {dn} -->')
    for l_, b_ in sorted(D["linien"], key=lambda x: x[1]): strasse(l_, b_, P["papier"], kommentar=f"Dorfstraße {b_} m ({dn}, Entwurf)")
    w(f'<path d="{poly_d(D["platz"])}" fill="{P["hgruen"] if dn == "Neelville" else P["papier"]}" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- {"Anger" if dn == "Neelville" else "Dorfplatz"} ({dn}, Entwurf) -->')
    for art, R in D["einr"]:
        w(f'<path d="{poly_d(R)}" fill="{P["papier"]}" fill-opacity="{0.9 if art == "Kita" else 0.0}" stroke="{P["kontur"]}" stroke-width="1" stroke-dasharray="4 3"/><!-- {art} ({dn}), ca. {area(R):.0f} m² (vorgehaltene Fläche, Entwurf) -->')
        c_ = R.mean(0); txt(c_[0], c_[1] + 2, {"Kirche mit Kirchhof": "Kirche", "Café und Restaurant": "Café", "Feuerwehrhaus (1–2 Fahrzeuge)": "Feuerwehr", "Tante-Emma-Laden": "Laden", "Gasthaus mit Frühstückspension": "Gasthaus"}.get(art, art), 4, P["schrift"])
    for i_, H in enumerate(D["hoefe"]):
        lab = "Bauernhof mit Hofladen" if i_ in D["hofladen"] else "Bauernhof"
        w(f'<path d="{poly_d(H["gelaende"])}" fill="{P["acker"]}" fill-opacity="0.5" stroke="{P["kontur"]}" stroke-width="0.6" stroke-dasharray="3 2"/><!-- {lab} ({dn}): Hofstelle 50 x 40 m (Entwurf) -->')
        w(f'<path d="{" ".join(poly_d(t) for t in H["teile"])}" fill="{P["bau"]}" fill-opacity="0.85" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- {lab}: Wohnhaus, Scheune, Stall -->')
        txt(H["mitte"][0], H["mitte"][1] - 24, lab, 5, P["schrift"])
    def _puffer(R, d=3.0):
        c_ = R.mean(0); return c_ + (R - c_) * (1 + 2 * d / np.hypot(*(R[1] - R[0])))
    _sp = [D["platz"]] + [_puffer(R) for _, R in D["einr"]] + [_puffer(H["gelaende"]) for H in D["hoefe"]]
    _sp += D.get("sperr", [])
    hs_, fr_, gl_, st_ = _bebauen(dn, ("poly", D["umriss"]), [(l_, b_ / 2) for l_, b_ in D["linien"]], _sp, [], D.get("typ_fn") or (lambda p, t_=D["typ"]: t_), D["typen"],
        [("Spielplatz", lambda p: True, 1, 12.0, 100.0, 15.0)], D["seed"])
    D["haeuser"] = hs_
    for art, R in D["einr"]: EINRICHTUNGEN.append((dn, art, R))
    DORF_STATS[dn] = dict(haeuser=st_["gesamt"], einr=[(a, round(area(R))) for a, R in D["einr"]], hoefe=len(D["hoefe"]), strassen_km=round(sum(length(l_) for l_, _ in D["linien"]) / 1000, 2))
strasse(_bw, 4, P["papier"], kommentar="Bergwerksweg 4 m (Candlewick, Entwurf)"); _BWEG = _bw.copy()
_KO = KS["Karsee Ost"]; _ue = [_ms[-1]]
for _k in range(1, 25):
    _q = _ms[-1] + np.array([-5.0 * _k, 0.0])
    _nb = _KO[np.argmin(np.hypot(*(_KO - _q).T))]
    _q = np.array([_q[0], min(_q[1], _nb[1] - 12.0)]) if abs(_nb[0] - _q[0]) < 40 else _q
    _ue.append(_q)
_UFERW = _dicht(np.array(_ue), 3.0)
strasse(_UFERW, 3, P["papier"], kommentar="Lakeshore Walk, Uferweg 3 m (Candlewick, Entwurf)")
w(f'<path d="{poly_d(BERGWERK)}" fill="{P["fels"]}" fill-opacity="0.35" stroke="{P["kontur"]}" stroke-width="1" stroke-dasharray="4 3"/><!-- Altes Bergwerk, heute Schaubergwerk, mit Förderturm, Zechenhaus und Museum (Candlewick, Entwurf) -->')
txt(_MINE[0], _MINE[1] + 2, "Altes Bergwerk", 5, P["schrift"])
w(f'<rect x="{_bh[0]-6:.1f}" y="{_bh[1]-2:.1f}" width="12" height="4" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Haltestelle Passbus Pilgrims Pass mit Wartehäuschen (Candlewick, Entwurf) -->')
txt(BERGS.mean(0)[0], BERGS[:, 1].min() - 25, "Candlewick", 9, P["schrift"], "bold")
_bi, _bj = int(round(_MINE[1] / G)), int(round(_MINE[0] / G))
print("BERGSIEDLUNG", json.dumps(dict(haeuser=DORF_STATS.get("Candlewick", {}).get("haeuser"), gemarkung_km2=round(area(BERGS_G) / 1e6, 2), main_street_m=round(length(_ms)), bergwerk_hoehe=int(hs[_bi, _bj]), ort_hoehe=int(hs[int(round(12260 / G)), int(round(20110 / G))]), see_abstand=round(float(min(np.hypot(*(KS["Karsee Ost"] - p_).T).min() for p_ in BERGS))))))
print("DOERFER", json.dumps(DORF_STATS, ensure_ascii=False))
# ---- Grundrisse der fertigen Bauwerke (Entwurf): Dörfer — Glenhaven (DK-02 bis DK-07), Neelville (DV-02 bis DV-05) ----
w('<!-- Grundrisse der fertigen Bauwerke in den Dörfern (Gebäudeführer DK-02 bis DK-07, DV-02 bis DV-05), 1 Einheit = 1 m (Entwurf) -->')
def _fr_(R):
    o = R[0]; u = (R[1] - R[0]) / np.hypot(*(R[1] - R[0])); v = (R[3] - R[0]) / np.hypot(*(R[3] - R[0]))
    return o, u, v, np.hypot(*(R[1] - R[0])), np.hypot(*(R[3] - R[0]))
def _lq(F, a0, a1, s0, s1): o, u, v = F[:3]; return np.array([o + u * a + v * s for a, s in ((a0, s0), (a1, s0), (a1, s1), (a0, s1))])
def _lp(F, a, s): return F[0] + F[1] * a + F[2] * s
def _lpoly(F, lst): return np.array([_lp(F, a, s) for a, s in lst])
def _kr_(F, a, s, r, n=14): return np.array([_lp(F, a + r * math.cos(t), s + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])
def _graeber(F, a0, a1, s0, s1, frei, dx=3.0, ds=3.0, kom="Grab"):
    for a in np.arange(a0, a1 + 0.01, dx):
        for s in np.arange(s0, s1 + 0.01, ds):
            if not any(x0 <= a <= x1 and y0 <= s <= y1 for x0, x1, y0, y1 in frei): _GG(_lq(F, a - 0.3, a + 0.3, s - 0.5, s + 0.5), P["fels"], kom, 1.0, 0.1)
_DE = {(dn, art): R for dn, D in DOERFER.items() for art, R in D["einr"]}
_DG = [(dn, art, R) for dn, D in DOERFER.items() for art, R in D["einr"]]
# Glenhaven
F = _fr_(_DE[("Glenhaven", "Kirche mit Kirchhof")]); L_, T_ = F[3], F[4]; c = L_ / 2
_GL(np.r_[_lq(F, 0, L_, 0, T_), _lq(F, 0, L_, 0, T_)[:1]], P["fels"], 0.9, "DK-02 Mauer aus Feldstein (1,2 m) mit Abdeckung aus Holz um den Kirchhof")
_GG(_lq(F, c - 3, c + 3, -0.5, 2.5), P["acker"], "DK-02 Tor mit Satteldach aus Schindeln auf Rundholzpfosten zur Straße", 1.0, 0.3)
_GL(np.array([_lp(F, c, 0), _lp(F, c, 4)]), P["weg"], 2.0, "DK-02 Weg vom Tor zum Turm")
_graeber(F, 4, L_ - 4, 8, T_ - 3, [(c - 10, c + 10, 0, T_)], 3.0, 3.0, "DK-02 Grab mit Holzkreuz oder Stein aus Feldstein")
for a, s in ((6, 12), (6, 30), (L_ - 6, 12), (L_ - 6, 30), (c - 14, 40), (c + 14, 40)): _pkt(_lp(F, a, s), 3.0, P["gruen"], "DK-02 Kiefer am Kirchhof", 0.85)
_GG(_lq(F, c - 3, c + 3, 4, 10), P["bau"], "DK-02 Turm 6 x 6 m, unten Feldstein mit spitzbogigem Portal, Glockenstube aus Holz, Helm bis ca. 28 m", 1.0, 0.5)
_GG(_lq(F, c - 5.5, c + 5.5, 10, 30), P["acker"], "DK-02 Langhaus 20 x 11 m aus honigbraunen Rundstämmen auf Feldsteinsockel", 1.0, 0.6)
_GG(_lq(F, c - 4, c + 4, 30, 37), P["acker"], "DK-02 eingezogener Chor 7 x 8 m", 1.0, 0.6)
_GG(_lq(F, c + 4, c + 8, 31, 35), P["acker"], "DK-02 Sakristei 4 x 4 m am Chor", 1.0, 0.5)
for s in (14, 20, 26):
    for sg in (-1, 1): _GG(_lq(F, c + sg * 5.5 - (1.0 if sg < 0 else 0), c + sg * 5.5 + (0 if sg < 0 else 1.0), s - 0.6, s + 0.6), P["fels"], "DK-02 Strebepfeiler aus Feldstein", 1.0, 0.2)
GRUNDRISSE.append(("DK-02", "Kirche", _lq(F, c - 6.5, c + 8, 4, 37)))
F = _fr_(_DE[("Glenhaven", "Rathaus")]); L_, T_ = F[3], F[4]
_GG(_lq(F, 0, L_, 0, T_), P["fels"], "DK-03 Rathaus 25 x 15 m, Erdgeschoss aus Feldstein, Obergeschoss aus Rundstämmen", 1.0, 0.6)
_GG(_lq(F, L_ / 2 - 3.5, L_ / 2 + 3.5, -3, 0), P["acker"], "DK-03 Vorbau auf vier Rundholzstützen mit Giebel und Balkon (Dach)", 0.5, 0.4, "1.5 1")
_GG(_lq(F, L_, L_ + 1.5, T_ / 2 - 1.5, T_ / 2 + 1.5), P["fels"], "DK-03 Kamin aus Feldstein an der Giebelseite", 1.0, 0.3)
_GG(_lq(F, L_ / 2 - 1.5, L_ / 2 + 1.5, T_ / 2 - 1.5, T_ / 2 + 1.5), P["papier"], "DK-03 Uhrtürmchen 3 x 3 m auf dem First (Dach)", 0.0, 0.4, "1 0.7")
_pkt(_lp(F, L_ / 2 + 6, -2.5), 0.3, P["kontur"], "DK-03 Fahnenmast vor dem Haus")
GRUNDRISSE.append(("DK-03", "Rathaus", _lq(F, 0, L_, -3, T_)))
F = _fr_(_DE[("Glenhaven", "Feuerwehrhaus (1–2 Fahrzeuge)")]); L_, T_ = F[3], F[4]
_GG(_lq(F, L_ / 2 - 7, L_ / 2 + 7, 0, 12), P["weg"], "DK-04 gepflasterte Ausfahrt 12 m", 0.95, 0.3)
_GG(_lq(F, L_ / 2 - 7, L_ / 2 + 7, 12, 30), P["fels"], "DK-04 Feuerwehrhaus 14 x 18 m, Erdgeschoss aus hellem Kalkstein, Obergeschosse aus rotem Backstein", 1.0, 0.6)
for sg in (-1, 1): _GL(np.array([_lp(F, L_ / 2 + sg * 3.5 - 2, 12.2), _lp(F, L_ / 2 + sg * 3.5 + 2, 12.2)]), P["rot"], 0.5, "DK-04 rotes Falttor aus Holz, 4 m")
GRUNDRISSE.append(("DK-04", "Feuerwehrhaus", _lq(F, L_ / 2 - 7, L_ / 2 + 7, 12, 30)))
F = _fr_(_DE[("Glenhaven", "Café und Restaurant")]); L_, T_ = F[3], F[4]
_GG(np.r_[[_lp(F, -3, -3), _lp(F, L_, -3), _lp(F, L_, 0), _lp(F, 0, 0), _lp(F, 0, 4), _lp(F, -3, 4)]], P["acker"], "DK-05 Veranda 3 m an Straßen- und Platzseite auf Rundholzstützen (Dach)", 0.5, 0.4, "1.5 1")
_GG(_lq(F, 0, L_, 0, T_), P["acker"], "DK-05 Café und Restaurant 20 x 15 m aus honigbraunen Rundstämmen auf Feldsteinsockel", 1.0, 0.6)
_GG(_lq(F, -6, 0, 5, 13), P["wasser"], "DK-05 Wintergarten 6 x 8 m zum Dorfplatz, Pultdach aus Glas", 0.45, 0.4)
_GG(_lq(F, L_, L_ + 1.5, T_ / 2 - 1.5, T_ / 2 + 1.5), P["fels"], "DK-05 Kamin aus Feldstein", 1.0, 0.3)
GRUNDRISSE.append(("DK-05", "Café und Restaurant", _lq(F, -6, L_, -3, T_)))
F = _fr_(_DE[("Glenhaven", "Tante-Emma-Laden")]); L_, T_ = F[3], F[4]
_GG(_lq(F, 0, L_, -3, 0), P["acker"], "DK-06 Vordach 3 m über einem Gehweg aus Holzbohlen", 0.6, 0.4, "1.5 1")
_GG(_lq(F, 0, L_, 0, T_), P["acker"], "DK-06 Tante-Emma-Laden 15 x 12 m mit Scheinfassade, Stülpschalung cremeweiß", 1.0, 0.6)
_GG(_lq(F, L_, L_ + 1.2, T_ - 4, T_ - 2), P["fels"], "DK-06 Kamin aus Feldstein", 1.0, 0.3)
GRUNDRISSE.append(("DK-06", "Tante-Emma-Laden", _lq(F, 0, L_, -3, T_)))
for k_, R in enumerate([R for dn, art, R in _DG if dn == "Glenhaven" and art.startswith("Gasthaus")]):
    F = _fr_(R); L_, T_ = F[3], F[4]
    _GG(_lq(F, 0, L_, -3, 0), P["acker"], "DK-07 Veranda 3 m über zwei Geschosse auf Rundholzstützen (Dach)", 0.5, 0.4, "1.5 1")
    _GG(_lq(F, 0, L_, 0, T_), P["fels"], f"DK-07 Gasthaus {k_ + 1} mit Frühstückspension 25 x 18 m, Erdgeschoss aus Feldstein, Obergeschoss aus Rundstämmen", 1.0, 0.6)
    for a in (-1.5, L_): _GG(_lq(F, a, a + 1.5, T_ / 2 - 1.5, T_ / 2 + 1.5), P["fels"], "DK-07 Kamin aus Feldstein am Giebel", 1.0, 0.3)
    GRUNDRISSE.append(("DK-07", f"Gasthaus {k_ + 1}", _lq(F, -1.5, L_ + 1.5, -3, T_)))
# Neelville
F = _fr_(_DE[("Neelville", "Kirche mit Kirchhof")]); L_, T_ = F[3], F[4]; m = T_ / 2
if F[1][0] < 0: F = (F[0] + F[1] * L_, -F[1], F[2], L_, T_)          # Chor nach Osten
_nord = 1.0 if (_lp(F, 0, 1) - _lp(F, 0, 0))[1] < 0 else -1.0          # Richtung, in der s nach Norden zeigt
_GL(np.r_[_lq(F, 0, L_, 0, T_), _lq(F, 0, L_, 0, T_)[:1]], P["papier"], 1.0, "DV-02 Mauer aus Bruchstein (1,8 m), weiß verputzt, mit Schindeldach")
for q in (_lq(F, 1, L_ - 1, T_ - 3.5, T_ - 1), _lq(F, 1, 3.5, 1, T_ - 1), _lq(F, L_ - 3.5, L_ - 1, 1, T_ - 1)):
    _GG(q, P["papier"], "DV-02 überdachter Arkadengang mit Grabnischen an der Innenseite der Mauer (Dach)", 0.0, 0.4, "1.5 1")
_GG(_lq(F, 4, 9, -0.5, 1.5), P["papier"], "DV-02 Tor mit Rundbogen und Schindeldach", 1.0, 0.3)
_graeber(F, 6, L_ - 6, 4, T_ - 6, [(8, 47, m - 9, m + 9), (4, 10, 0, 6), (27, 33, T_ - 14, T_ - 8)], 3.0, 3.0, "DV-02 Grab mit schmiedeeisernem Grabkreuz unter kleinem Blechdach")
_GG(_lq(F, 29.5, 30.5, T_ - 12, T_ - 10), P["acker"], "DV-02 großes Holzkreuz in der Mitte des Kirchhofs", 1.0, 0.2)
_GL(np.array([_lp(F, 6.5, 1.5), _lp(F, 6.5, m), _lp(F, 9, m)]), P["weg"], 2.0, "DV-02 Weg vom Tor zum Westportal")
_GG(_lq(F, 9, 12, m - 2, m + 2), P["papier"], "DV-02 Vorzeichen auf zwei Säulen vor dem Westportal", 1.0, 0.4)
_GG(_lq(F, 12, 34, m - 6, m + 6), P["papier"], "DV-02 Langhaus 22 x 12 m, weiß verputzt, Lisenen in Ocker", 1.0, 0.7)
_GG(_lpoly(F, [(34, m - 4.5), (39.4, m - 4.5), (43, m - 1.5), (43, m + 1.5), (39.4, m + 4.5), (34, m + 4.5)]), P["papier"], "DV-02 Chor 9 x 9 m mit dreiseitigem Schluss", 1.0, 0.7)
_GG(_lq(F, 35, 42, m + _nord * 4.5, m + _nord * 11.5), P["bau"], "DV-02 Turm 7 x 7 m an der Nordseite des Chors, doppelte Zwiebelhaube aus Kupfer, Kreuz auf ca. 46 m", 1.0, 0.6)
_GG(_lq(F, 36, 41, m - _nord * 4.5, m - _nord * 8.5), P["papier"], "DV-02 Sakristei 5 x 4 m an der Südseite", 1.0, 0.6)
GRUNDRISSE.append(("DV-02", "Kirche", _lq(F, 9, 43, m - 11.5, m + 11.5)))
F = _fr_(_DE[("Neelville", "Rathaus")]); L_, T_ = F[3], F[4]
_GG(_lq(F, 0, L_, 0, T_), P["papier"], "DV-03 Rathaus 25 x 15 m, weiß verputzt mit Lüftlmalerei, Zwerchgiebel mit Sonnenuhr", 1.0, 0.7)
_GG(_lq(F, -1, 1.5, -1, 1.5), P["papier"], "DV-03 zweigeschossiger Eckerker 2,5 m mit Kupferhaube", 1.0, 0.5)
_GG(_lq(F, L_ / 2 - 1.5, L_ / 2 + 1.5, -0.4, 0), P["fels"], "DV-03 Rundbogenportal aus Bruchstein, beiderseits eine Bank", 1.0, 0.2)
_GG(_lq(F, -2, L_ + 2, -2, T_ + 2), P["papier"], "DV-03 Dachüberstand 2 m (Dach)", 0.0, 0.3, "1.5 1")
GRUNDRISSE.append(("DV-03", "Rathaus", _lq(F, -1, L_, -1, T_)))
F = _fr_(_DE[("Neelville", "Feuerwehrhaus (1–2 Fahrzeuge)")]); L_, T_ = F[3], F[4]
_GG(_lq(F, 1, 20, 0, 12), P["weg"], "DV-04 gepflasterte Ausfahrt 12 m zum Anger", 0.95, 0.3)
_GG(_lq(F, 1, 20, 12, 26), P["papier"], "DV-04 Feuerwehrhaus 19 x 14 m, Erdgeschoss weiß verputzt, Obergeschoss aus Lärchenbohlen", 1.0, 0.7)
for x in (3.5, 8.5): _GL(np.array([_lp(F, x, 12.2), _lp(F, x + 4, 12.2)]), P["rot"], 0.5, "DV-04 Korbbogentor 4 m, Rautenmuster rot-weiß")
_GG(_lq(F, 20, 24, 12, 16), P["bau"], "DV-04 Schlauchturm 4 x 4 m mit Wandbild, Glockenlaube und Zwiebel aus Kupfer, ca. 22 m", 1.0, 0.5)
_pkt(_lp(F, 2, 1), 0.3, P["kontur"], "DV-04 Fahnenmast an der Ausfahrt")
GRUNDRISSE.append(("DV-04", "Feuerwehrhaus", _lq(F, 1, 24, 12, 26)))
F = _fr_(_DE[("Neelville", "Café und Restaurant")]); L_, T_ = F[3], F[4]
_GG(_lq(F, 20, L_, 0, T_), P["weg"], "DV-05 Gastgarten 12 x 15 m mit Kies und Lattenzaun", 0.9, 0.3)
_GL(np.array([_lp(F, 20, 0), _lp(F, L_, 0), _lp(F, L_, T_), _lp(F, 20, T_)]), P["acker"], 0.3, "DV-05 Lattenzaun")
for a, s in ((23.5, 3.5), (28.5, 3.5), (23.5, 11.5), (28.5, 11.5)): _pkt(_lp(F, a, s), 2.5, P["gruen"], "DV-05 Kastanie im Gastgarten", 0.85)
_GG(_lq(F, 24, 28, 6, 9), P["acker"], "DV-05 Pavillon aus Holz mit Schindeldach", 1.0, 0.3)
_GG(_lq(F, 0, 20, 0, T_), P["papier"], "DV-05 Café und Restaurant 20 x 15 m, Erdgeschoss mit Lüftlmalerei, Obergeschoss aus Lärchenbohlen", 1.0, 0.7)
_GG(_lq(F, -1, 2, -1, 2), P["papier"], "DV-05 Stubenerker 3 m an der vorderen Ecke mit Kupferdach", 1.0, 0.5)
_GG(_lq(F, -2, 22, -2, T_ + 2), P["papier"], "DV-05 Dachüberstand 2 m und umlaufender Balkon (Dach)", 0.0, 0.3, "1.5 1")
GRUNDRISSE.append(("DV-05", "Café und Restaurant", _lq(F, -1, L_, -1, T_)))
# ---- Busnetz (Entwurf): alle Linien ab dem Busbahnhof am Bahnhofsplatz ----
BUSBAHNHOF = np.array([BAHNHOF[0] - 58.0, BHF_STR_Y])               # Einfahrt des Busbahnhofs im Weststreifen des Bahnhofsplatzes (ST-23)
def _erster_aussen(pts, ab_innen=True):
    pts = np.asarray(pts, float)
    for k_, p_ in enumerate(pts):
        if not _cityP.contains_point(p_) and not _ringP.contains_point(p_): return k_
    return len(pts) - 1
_wa_b = _dicht(np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float), 10.0)
_kw_ = _erster_aussen(_wa_b)
_oa_b = _dicht(np.r_[np.asarray(HAUPT["Ostachse (Altstadt – Stadion – Glenhaven)"], float), LANDSTR_O[1:]], 10.0)
_ko_ = [k_ for k_, p_ in enumerate(_oa_b) if p_[0] > 13000 and not _cityP.contains_point(p_)][0]
_sa_b = _dicht(np.asarray(HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"], float), 10.0)[::-1]      # vom Bahnhof nach Süden
_ks_ = int(np.argmin(np.hypot(*(_sa_b - np.array([12050.0, 12950.0])).T)))
_soa_b = _dicht(np.asarray(HAUPT["Südostachse (Bahnhof – Rennstrecke)"], float), 10.0)
_kn_ = _erster_aussen(PASS_N)
_na_b = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 10.0)
_kt_ = [k_ for k_, p_ in enumerate(_na_b) if p_[1] < 9000 and not _cityP.contains_point(p_)][0]
# Weg über die Hauptachsen: Südachse vom Bahnhof bis zum Aubry-Ring, auf dem Ring zur Zielachse, dann auf der Achse hinaus
_mr_b = _dicht(MRING, 10.0); _mr_t = cKDTree(_mr_b)
def _kreuz(ax):
    d_, i_ = _mr_t.query(ax); k_ = int(np.argmin(d_)); return k_, int(i_[k_])
def _ringbogen(i, j):
    n = len(_mr_b)
    a1 = _mr_b[i:j + 1] if i <= j else np.r_[_mr_b[i:], _mr_b[:j + 1]]
    a2 = (_mr_b[j:i + 1] if j <= i else np.r_[_mr_b[j:], _mr_b[:i + 1]])[::-1]
    return a1 if length(a1) <= length(a2) else a2
_sa_n = _dicht(np.asarray(HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"], float), 10.0)                # nach Norden
_kb_ = int(np.argmin(np.hypot(*(_sa_n - np.array([12050.0, 12950.0])).T)))
_ksr, _isr = _kreuz(_sa_n[_kb_:]); _ksr += _kb_
_SA_RING = np.concatenate([_strassenweg(BUSBAHNHOF, _sa_n[_kb_]), _sa_n[_kb_:_ksr + 1]])
_wa_o = _dicht(np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float), 10.0)
_oa_o = _dicht(np.r_[np.asarray(HAUPT["Ostachse (Altstadt – Stadion – Glenhaven)"], float), LANDSTR_O[1:]], 10.0)
_na_o = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 10.0)
def _ueber_ring(ax):
    k_, i_ = _kreuz(ax); return np.concatenate([_SA_RING, _ringbogen(_isr, i_), ax[k_:]]), k_
_W_, _ = _ueber_ring(_wa_o); _O_, _ko2 = _ueber_ring(_oa_o); _N_, _kn2 = _ueber_ring(_na_o)
def _bis_nahe(l_, p_): k_ = int(np.argmin(np.hypot(*(l_ - p_).T))); return l_[:k_ + 1], k_
_N_pass, _ = _bis_nahe(_N_, PASS_N[_kn_])
_N_arena, _ = _bis_nahe(_N_, ARENA.mean(0))
_O_stadion, _ = _bis_nahe(_O_, STADION.mean(0))
BUSLINIEN = {   # Name: (Linie, Art)
    "Regionalbus Warmes Land": (np.concatenate([_strassenweg(BUSBAHNHOF, _sa_b[_ks_]), _sa_b[_ks_:], BUNDESSTR[::-1]]), "linie"),
    "Passbus West": (np.concatenate([_W_, PASS_W]), "linie"),
    "Passbus Ost": (np.concatenate([_O_, PASS]), "linie"),
    "Wanderbus Nord (Sommer)": (np.concatenate([_N_pass, PASS_N[_kn_:]]), "saison"),
    "Wanderbus Süd (Sommer)": (np.concatenate([_strassenweg(BUSBAHNHOF, _soa_b[0]), _soa_b, PASS_S]), "saison"),
    "Skibus (Winter)": (_N_, "saison"),
    "Shuttle Arena (Spieltage)": (_N_arena, "shuttle"),
    "Shuttle Stadion (Spieltage)": (_O_stadion, "shuttle"),
}
BUS_FARBE = "#c25e00"
w('<!-- Busnetz (Entwurf): Linien ab dem Busbahnhof; in der Stadt halten die Busse nur an Straßenbahnhaltestellen -->')
for nm, (l_, art) in BUSLINIEN.items():
    dash = {"linie": "", "saison": f' stroke-dasharray="{30 * LS:.0f} {15 * LS:.0f}"', "shuttle": f' stroke-dasharray="{6 * LS:.0f} {8 * LS:.0f}"'}[art]
    w(f'<path d="{poly_d(l_[::2], False)}" fill="none" stroke="{BUS_FARBE}" stroke-width="{4 * LS:.0f}" stroke-opacity="0.85" stroke-linejoin="round" stroke-linecap="round"{dash}/><!-- Bus: {nm}, ca. {length(l_) / 1000:.1f} km (Entwurf) -->')
    p_ = l_[int(len(l_) * (0.8 if art != "shuttle" else 0.97))]
    txt(p_[0] + 30, p_[1] - 20, {"Passbus Ost": "Passbus Pilgrims Pass", "Passbus West": "Passbus Salzpass"}.get(nm, nm), 40 if art != "shuttle" else 16, BUS_FARBE, anchor="start")
print("BUS", json.dumps({k: round(length(v[0]) / 1000, 1) for k, v in BUSLINIEN.items()}, ensure_ascii=False))
w('<!-- Stufe d: Grenzen der sechs Stadtteile (bebaute Stadt) und der vier Außengebiete -->')
for nm, l in GRENZEN_ST.items():
    for seg in _abschnitte(l, _in_bebaut):
        w(f'<path d="{poly_d(seg[::3], False)}" fill="none" stroke="#6b3fa0" stroke-width="{10 * LS:.0f}" stroke-dasharray="{70 * LS:.0f} {30 * LS:.0f} {15 * LS:.0f} {30 * LS:.0f}" stroke-opacity="0.85"/><!-- Stadtteilgrenze {nm} -->')
w(f'<path d="{poly_d(ring_pts)}" fill="none" stroke="#6b3fa0" stroke-width="{10 * LS:.0f}" stroke-dasharray="{70 * LS:.0f} {30 * LS:.0f} {15 * LS:.0f} {30 * LS:.0f}" stroke-opacity="0.85"/><!-- Stadtteilgrenze Altstadt (Rhiannonring) -->')
for nm, l in GRENZEN_AUSSEN.items():
    for seg in _abschnitte(l, lambda p: _stadtP.contains_point(p) and not _cityP.contains_point(p)):
        w(f'<path d="{poly_d(seg[::5], False)}" fill="none" stroke="#6b3fa0" stroke-width="{14 * LS:.0f}" stroke-dasharray="{120 * LS:.0f} {60 * LS:.0f}" stroke-opacity="0.6"/><!-- Grenze der Außengebiete {nm} -->')
# ---- Hütten im Gebirge: Almhütten, Alpenvereinshütten Kategorie I–III, Teehäuser mit Höhenweg, Biwakschachteln, Unterstände an der Ringstraße ----
_hs_str = np.zeros_like(hs, dtype=bool)
for _l in (RING, PASS, PASS_N, PASS_S, PASS_W): _hs_str |= rasterize_line(_l, 50)
_hd_str = ndimage.distance_transform_edt(~_hs_str) * G
_hd_ring = ndimage.distance_transform_edt(~rasterize_line(RING, 50)) * G
_hgy, _hgx = np.gradient(hs, G); _hneig = np.hypot(_hgx, _hgy)
_hice = ice_field >= 2650
_hwasser = lake_t | lake_b
for _v in KS.values(): _hwasser |= poly_mask(_v)
def _hpkt(i, j): return (float(X[i, j]), float(Y[i, j]))
def _hverteilt(mask, n, abst, start=None, score=None):
    """n Punkte aus der Maske, möglichst weit voneinander (mind. abst m); bei Gleichstand der flachere Punkt"""
    ii, jj = np.where(mask); pts = np.c_[X[ii, jj], Y[ii, jj]].astype(float)
    if not len(pts): return []
    sc = score[ii, jj] if score is not None else np.zeros(len(pts))
    gew = list(start or []); out = []
    for _ in range(n):
        if gew: d = np.min(np.hypot(pts[:, None, 0] - np.array(gew)[None, :, 0], pts[:, None, 1] - np.array(gew)[None, :, 1]), axis=1)
        else: d = np.full(len(pts), 1e9)
        ok = d >= abst
        if not ok.any(): break
        k = int(np.argmax(np.where(ok, np.minimum(d, 6000) - 2000 * sc, -1e18)))
        gew.append(tuple(pts[k])); out.append(tuple(pts[k]))
    return out
HUETTEN = []                                                         # (Art, (x, y), Breite, Tiefe, Höhe)
def _hneu(art, p, b, t): HUETTEN.append((art, (float(p[0]), float(p[1])), b, t, float(hs[int(p[1] / G), int(p[0] / G)])))
# 1 Almhütten: auf den beweideten Almen (bis 1,5 km von den Straßen), 1.950–2.200 m, 150–600 m von der Ringstraße, flach
_halm = (almen > 0) & (hs >= 1950) & (hs <= 2200) & (_hd_ring >= 150) & (_hd_ring <= 600) & (_hneig < 0.35) & ~_hice & ~_hwasser & m_np
for p in _hverteilt(_halm, 8, 2500, score=_hneig): _hneu("Almhütte mit Stall", p, 18, 12)
# 3 Kategorie III: Bergstation der Seilbahn, Passhöhen Ost und West
_hb = np.array(BERG) + (np.array(PK[:2]) - np.array(BERG)) / np.hypot(*(np.array(PK[:2]) - np.array(BERG))) * 60
_hneu("Berggasthaus an der Bergstation (Kategorie III), rund 16 Zimmer und 40 Betten", _hb, 30, 20)
for _l, _z in ((PASS, pass_z), (PASS_W, pw_z)):
    _k = int(np.argmax(_z)); _t = _l[min(_k + 2, len(_l) - 1)] - _l[max(_k - 2, 0)]; _t = _t / np.hypot(*_t)
    _hneu("Berggasthaus auf der Passhöhe (Kategorie III), rund 16 Zimmer und 40 Betten", _l[_k] + np.array([-_t[1], _t[0]]) * 40, 30, 20)
# 2 Kategorie II: am Ufer des Bergsees
_bc = BERGSEE.mean(0); _hufer = BERGSEE[np.argmax(BERGSEE[:, 1])]       # Südufer
_hneu("Hütte am Bergsee (Kategorie II)", _bc + (_hufer - _bc) * 1.25, 25, 15)
# Teehäuser an den Karseen Nordost und Ost, verbunden durch einen Höhenweg
_tee = []
for _kn in ("Karsee Nordost", "Karsee Ost"):
    _kp = KS[_kn]; _c = _kp.mean(0); _r = _kp[np.argmin(np.hypot(*(_kp - np.array([12000.0, 10400.0])).T))]   # Ufer zum Kessel hin
    _p = _c + (_r - _c) * 1.35; _tee.append(_p); _hneu("Teehaus am Karsee", _p, 10, 8)
HOEHENWEG = route(tuple(_tee[0]), tuple(_tee[1]), 0.35, _hwasser, climb_w=1.0, step=1)
# 1 Kategorie I: hoch unter den Gipfeln, 2.300–2.600 m, mind. 1,5 km von den Straßen, eisfrei, flach, weit voneinander und von den übrigen Hütten
_hk1 = (hs >= 2300) & (hs <= 2600) & (_hd_str >= 1500) & ~_hice & (_hneig < 0.4) & ~_hwasser
for p in _hverteilt(_hk1, 2, 5000, start=[h[1] for h in HUETTEN], score=_hneig): _hneu("Schutzhütte (Kategorie I)", p, 15, 10)
# Biwakschachteln: am höchsten Punkt der beiden höchsten Gipfel, etwas unterhalb
for _px, _py, _ph in sorted(peaks, key=lambda q: -hs[int(q[1] / G), int(q[0] / G)])[:2]:
    _m = (np.hypot(X - _px, Y - _py) < 700) & (np.hypot(X - _px, Y - _py) > 250)
    _i, _j = np.unravel_index(np.argmax(np.where(_m, hs, -1)), hs.shape); _hneu("Biwakschachtel", _hpkt(_i, _j), 3, 2.5)
# Unterstände an der Ringstraße: etwa alle 5 km, nicht näher als 1 km an anderen Hütten
_rd = np.r_[0, np.cumsum(np.hypot(*np.diff(RING, axis=0).T))]
for _s in np.arange(2500, _rd[-1], 5000):
    _p = np.array([np.interp(_s, _rd, RING[:, 0]), np.interp(_s, _rd, RING[:, 1])])
    if min(np.hypot(*(np.array(h[1]) - _p)) for h in HUETTEN) < 1000 or hs[int(_p[1] / G), int(_p[0] / G)] < 1300: continue
    _hneu("Unterstand an der Ringstraße", _p + np.array([15.0, 15.0]), 6, 4)
HUETTEN_STATS = {}
for _a, _p, _b, _t, _z in HUETTEN: HUETTEN_STATS.setdefault(_a, []).append(round(_z))
HUETTEN_STATS["Höhenweg km"] = round(length(HOEHENWEG) / 1000, 1)
HUETTEN_STATS["Teehaus Abstand Ringstraße m"] = [round(float(_hd_ring[int(p[1] / G), int(p[0] / G)])) for p in _tee]
HUETTEN_STATS["Kat I Abstand Straße m"] = [round(float(_hd_str[int(h[1][1] / G), int(h[1][0] / G)])) for h in HUETTEN if h[0].startswith("Schutzhütte")]
w('<!-- Hütten im Gebirge -->')
w(f'<path d="{poly_d(HOEHENWEG, False)}" fill="none" stroke="{P["rot"]}" stroke-width="{8 * LS:.0f}" stroke-dasharray="{30 * LS:.0f} {20 * LS:.0f}" stroke-opacity="0.8"/><!-- Höhenweg zwischen den Teehäusern, ca. {length(HOEHENWEG) / 1000:.1f} km -->')
# Rodelweg des SC Firbrook: Mittelstation – Talstation, Gefälle höchstens 18 % (Entwurf)
RODELWEG = route(tuple(MITTE), tuple(TAL), 0.18, _hwasser, climb_w=1.0, step=1)
HUETTEN_STATS["Rodelweg km"] = round(length(RODELWEG) / 1000, 1)
w(f'<path d="{poly_d(RODELWEG, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="{7 * LS:.0f}" stroke-dasharray="{12 * LS:.0f} {12 * LS:.0f}" stroke-opacity="0.85"/><!-- Rodelweg des SC Firbrook, Mittelstation – Talstation, ca. {length(RODELWEG) / 1000:.1f} km, Gefälle höchstens 18 % (Entwurf) -->')
w(f'<text x="{RODELWEG[len(RODELWEG)//2][0]:.0f}" y="{RODELWEG[len(RODELWEG)//2][1]:.0f}" font-size="{60 * LS:.0f}" fill="{P["schrift2"]}">Rodelweg</text>')
for _a, (_x, _y), _b, _t, _z in HUETTEN:
    w(f'<rect x="{_x - _b / 2:.1f}" y="{_y - _t / 2:.1f}" width="{_b}" height="{_t}" fill="{P["bau"]}"/><g transform="translate({_x:.0f},{_y:.0f})"><path d="M-130,85 L0,-120 L130,85 Z" fill="{P["papier"]}" stroke="{P["rot"]}" stroke-width="22"/></g><!-- {_a}, ca. {f"{_z:,.0f}".replace(",", ".")} m, Grundfläche ca. {_b} x {_t} m -->')
print("HUETTEN", json.dumps(HUETTEN_STATS, ensure_ascii=False))
# ---- Quellen am Schieferband und Tümpel auf den Almen ----
# Quellen: an der Oberkante des Schieferbands (Kontakt zur oberen Kalkbank), in Hangmulden, mind. 1,5 km voneinander.
# Das Schieferband wird wie in der Gesteinsebene berechnet (gleicher Zufallsgenerator 7001, gleiche Reihenfolge), die übrige Karte bleibt unberührt.
_qrng = np.random.default_rng(7001)
def _qnoise(sigma_m, amp):
    n = ndimage.gaussian_filter(_qrng.standard_normal(hs.shape), sigma_m / G)
    return n / n.std() * amp
_qGQ = floor | (vorland & (hs < 1150))
_qZB = 1720 + 0.03 * (-(X - 12000)) + _qnoise(1500, 70); _qTH = 480 + _qnoise(1200, 50)
_qfels = ~_qGQ; _qschi = _qfels & (hs >= _qZB) & (hs < _qZB + _qTH); _qko = _qfels & (hs >= _qZB + _qTH); _qku = _qfels & (hs < _qZB)
_qlap = ndimage.laplace(ndimage.gaussian_filter(hs, 2))                # > 0: Mulde
_qkontakt = _qschi & ndimage.binary_dilation(_qko) & ~_hice & ~_hwasser
_qc = _qkontakt & (_qlap > np.percentile(_qlap[_qkontakt], 70))
def _qpunkte(mask, score, abst, fern=(), fern_abst=0):
    ii, jj = np.where(mask); o = np.argsort(-score[ii, jj]); out = []
    for k in o:
        p = np.array([X[ii[k], jj[k]], Y[ii[k], jj[k]]], float)
        if all(np.hypot(*(p - q)) >= abst for q in out) and min(np.hypot(*(p - np.array(h[1]))) for h in HUETTEN) > 150 \
           and all(np.hypot(*(p - q)) > fern_abst for q in fern): out.append(p)
    return out
QUELLEN = _qpunkte(_qc, _qlap, 1500)
# Rinnsal jeder Quelle: steilster Abstieg über das Schieferband, bis es ein Gewässer erreicht (Anschluss),
# in der unteren Kalkbank versickert oder in einer Mulde endet.
_qwasser = _hwasser.copy()
for _b in BAECHE: _qwasser |= rasterize_line(_b, 20)
for _l, _bw in ((FLUSS, 30), (GEBIRGSFLUSS, 20), (KANAL, 20)): _qwasser |= rasterize_line(_l, _bw)
RINNSALE, QUELL_ENDE = [], []
for _p in QUELLEN:
    i, j = int(_p[1] / G), int(_p[0] / G); _pfad = [(i, j)]; _ende = "Mulde"
    for _ in range(400):
        if len(_pfad) > 1 and _qwasser[i, j]: _ende = "Anschluss"; break
        if _qku[i, j] or _qGQ[i, j]: _ende = "versickert"; break
        _best = None
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if (di or dj) and 0 <= a < hs.shape[0] and 0 <= b < hs.shape[1] and hs[a, b] < hs[i, j]:
                    g_ = (hs[a, b] - hs[i, j]) / math.hypot(di, dj)
                    if _best is None or g_ < _best[0]: _best = (g_, a, b)
        if _best is None: break
        i, j = _best[1], _best[2]; _pfad.append((i, j))
    _lin = np.array([(float(X[a, b]), float(Y[a, b])) for a, b in _pfad]); _lin[0] = _p
    RINNSALE.append(_chaikin(_lin, 2) if len(_lin) > 2 else _lin); QUELL_ENDE.append(_ende)
# Tümpel: flache Mulden auf den Almen (1.950–2.300 m, unter 8 % Hang), mind. 1 km voneinander, 200 m von Hütten, 300 m von Quellen
_trng = np.random.default_rng(7002)
_tc = (almen > 0) & (hs >= 1950) & (hs < 2300) & (_hneig < 0.08) & ~_hice & ~_qwasser & (_hd_ring >= 100) & (_qlap > 0)
TUEMPEL = [(p, float(_trng.uniform(10, 30))) for p in _qpunkte(_tc, _qlap, 1000, QUELLEN, 300)]
QUELL_STATS = dict(quellen=len(QUELLEN), hoehe=[round(float(hs[int(p[1] / G), int(p[0] / G)])) for p in QUELLEN],
                   ende={e: QUELL_ENDE.count(e) for e in ("Anschluss", "versickert", "Mulde")},
                   rinnsale_km=round(sum(length(r_) for r_ in RINNSALE) / 1000, 1),
                   tuempel=len(TUEMPEL), tuempel_hoehe=[round(float(np.min([hs[int(p[1] / G), int(p[0] / G)] for p, _ in TUEMPEL]))), round(float(np.max([hs[int(p[1] / G), int(p[0] / G)] for p, _ in TUEMPEL])))],
                   tuempel_d=[round(min(d for _, d in TUEMPEL)), round(max(d for _, d in TUEMPEL))])
w('<!-- Quellen am Schieferband mit Rinnsal, Tümpel auf den Almen -->')
for _r in RINNSALE:
    w(f'<path d="{poly_d(_r, False)}" fill="none" stroke="{P["wasser"]}" stroke-width="{3 * LS:.0f}" stroke-linejoin="round" stroke-linecap="round" stroke-opacity="0.9"/>')
for _x, _y in QUELLEN:
    w(f'<g transform="translate({_x:.0f},{_y:.0f})"><circle r="{45 * LS:.0f}" fill="{P["papier"]}" stroke="{P["wasser"]}" stroke-width="{12 * LS:.0f}"/><circle r="{15 * LS:.0f}" fill="{P["wasser"]}"/></g>')
for (_x, _y), _d in TUEMPEL:
    w(f'<ellipse cx="{_x:.0f}" cy="{_y:.0f}" rx="{_d / 2:.1f}" ry="{_d / 2 * 0.7:.1f}" fill="{P["wasser"]}" fill-opacity="0.85"/><circle cx="{_x:.0f}" cy="{_y:.0f}" r="{40 * LS:.0f}" fill="none" stroke="{P["wasser"]}" stroke-width="{8 * LS:.0f}" stroke-dasharray="{12 * LS:.0f} {10 * LS:.0f}"/>')
print("QUELLEN", json.dumps(QUELL_STATS, ensure_ascii=False))
# ---- Lawinen: Anrissgebiete, Sturzbahnen und Lawinenschutz ----
# Anrissgebiet: Hang 30–50°, ohne Wald, ohne Firn und Gletscher. Sturzbahn: steilster Abstieg (D8) von jeder Anrisszelle,
# bis das Gelände die Energielinie mit dem Pauschalgefälle ALPHA vom Anrisspunkt erreicht (Modell nach Lied und Bakkehøi).
LAW_ALPHA = 22.0
_lgrad = np.degrees(np.arctan(_hneig))
_lwald = (bergwald > 0.5) | (talwald >= 0.95)
_lsied = poly_mask(CITY) | poly_mask(DORF_O) | poly_mask(DORF_V) | poly_mask(RENN)
L_ANRISS = (_lgrad >= 30) & (_lgrad <= 50) & ~_lwald & ~(ice_field >= 2650) & ~_hwasser & ~_lsied
_lforst = (_lgrad >= 30) & (_lgrad <= 50) & _lwald & ~(ice_field >= 2650) & ~_hwasser & ~_lsied   # Waldhänge, die ohne Wald anreißen würden
# Empfänger jeder Zelle (D8, steilster Abstieg)
_lny, _lnx = hs.shape
_lrec = -np.ones(hs.size, int); _lbest = np.zeros(hs.shape)
for _di in (-1, 0, 1):
    for _dj in (-1, 0, 1):
        if not (_di or _dj): continue
        _sh = np.full(hs.shape, np.inf)
        _r0, _r1, _c0, _c1 = max(0, -_di), _lny - max(0, _di), max(0, -_dj), _lnx - max(0, _dj)
        _sh[_r0:_r1, _c0:_c1] = hs[_r0 + _di:_r1 + _di, _c0 + _dj:_c1 + _dj]
        _g = (_sh - hs) / (G * math.hypot(_di, _dj))
        _upd = _g < _lbest
        _ii, _jj = np.where(_upd)
        _lrec[_ii * _lnx + _jj] = (_ii + _di) * _lnx + (_jj + _dj); _lbest[_upd] = _g[_upd]
_lflat = hs.ravel(); _lX = X.ravel().astype(float); _lY = Y.ravel().astype(float)
# Schützenswertes, im Winter genutzt (Id-Raster): Straßen und Bahn im Winter, Seilbahnstationen, Hütten, Orte und Anlagen
L_OBJ = {}
def _lobj(name, m): L_OBJ[name] = m
_lobj("Passstraße Ost", rasterize_line(PASS, 50)); _lobj("Passstraße West", rasterize_line(PASS_W, 50))
_lobj("Bundesstraße", rasterize_line(BUNDESSTR, 50)); _lobj("Bahn", rasterize_line(BAHN, 50) | rasterize_line(BAHN_SCHLEIFE, 50))
_lobj("Landstraße Glenhaven", rasterize_line(LANDSTR_O, 50))
for _nm, _p in (("Talstation", TAL), ("Mittelstation", MITTE), ("Bergstation", BERG)): _lobj(_nm, np.hypot(X - _p[0], Y - _p[1]) <= 75)
for _k, (_a, _p, _b, _t, _z) in enumerate(HUETTEN): _lobj(f"Hütte {_k + 1}: {_a}", np.hypot(X - _p[0], Y - _p[1]) <= 75)
_lobj("Stadt", ndimage.binary_dilation(poly_mask(CITY), iterations=1)); _lobj("Glenhaven", ndimage.binary_dilation(poly_mask(DORF_O), iterations=1))
_lobj("Neelville", ndimage.binary_dilation(poly_mask(DORF_V), iterations=1)); _lobj("Rennstrecke", poly_mask(RENN))
_anl = np.zeros_like(hs, bool)
for _p in [WERTSTOFFHOF, UMSPANNWERK, HEIZKRAFTWERK, WASSERWERK, FORSTHAUS, GEWERBEGEBIET] + list(BETRIEB.values()): _anl |= poly_mask(_p)
_lobj("Anlagen am Stadtrand", ndimage.binary_dilation(_anl, iterations=1))
# nur gezählt, ohne Schutzbauten (im Winter gesperrt bzw. nicht festgelegt)
L_NUR = {"Ringstraße": rasterize_line(RING, 50), "Passstraße Nord": rasterize_line(PASS_N, 50), "Passstraße Süd": rasterize_line(PASS_S, 50)}
_lnames = list(L_OBJ) + list(L_NUR)
_lid = np.full(hs.size, -1, int)
_lidm = [np.zeros(hs.size, bool) for _ in _lnames]
for _k, _nm in enumerate(_lnames): _lidm[_k] = (L_OBJ.get(_nm) if _nm in L_OBJ else L_NUR[_nm]).ravel()
_lobjany = np.zeros(hs.size, bool)
for _m in _lidm: _lobjany |= _m
_ltan = math.tan(math.radians(LAW_ALPHA))
_lwald_f = _lwald.ravel()
def _lbahn(starts, zug=None, wald_m=100.0):
    """Sturzbahnen von allen Startzellen; zurück: Zählraster der Bahnen, je Start die getroffenen Objekte, Eintrittspunkte (Objekt, Zelle, Vorgänger)"""
    cnt = np.zeros(hs.size, np.int32); hits = {}; ein = []
    for s0 in starts:
        z0 = _lflat[s0]; c = s0; d = 0.0; seen = set(); prev = s0; dw = 0.0
        while True:
            cnt[c] += 1
            if _lobjany[c]:
                for k in range(len(_lnames)):
                    if _lidm[k][c] and k not in seen: seen.add(k); ein.append((k, c, prev, s0))
            n = _lrec[c]
            if n < 0: break
            d += G * (1.4142 if (n - c) not in (1, -1, _lnx, -_lnx) else 1.0)
            if zug is not None and _lwald_f[n] and zug[n] < LAW_ZUG:         # im Wald bremst der Bestand; nur Lawinenzüge laufen durch (Lawinenstriche)
                dw += G * (1.4142 if (n - c) not in (1, -1, _lnx, -_lnx) else 1.0)
                if dw > wald_m: break
            if _lflat[n] >= z0 - d * _ltan: break
            prev = c; c = n
        if seen: hits[s0] = seen
    return cnt, hits, ein
_ls_a = np.flatnonzero(L_ANRISS.ravel()); _ls_f = np.flatnonzero(_lforst.ravel())
LAW_ZUG = 25                                                          # Lawinenzug: Bahn, durch die mindestens 25 Anrisszellen (ca. 6 ha Anrissfläche) laufen
_lcnt0, _, _ = _lbahn(_ls_a)                                          # erster Durchgang ohne Wald, für die Lawinenzüge
L_CNT, L_HITS, L_EIN = _lbahn(_ls_a, zug=_lcnt0)
L_CNT_F, L_HITS_F, _ = _lbahn(_ls_f)
L_STURZ = (L_CNT.reshape(hs.shape) > 0) & ~L_ANRISS
_lschutz_ids = set(range(len(L_OBJ)))
# Stützverbau: Anrisszellen, deren Bahn einen Ort oder eine Seilbahnstation trifft (Straßen bekommen Galerien, Hütten einen Spaltkeil)
_lpunkt = {k for k, nm in enumerate(_lnames) if nm in ("Talstation", "Mittelstation", "Bergstation", "Stadt", "Glenhaven", "Neelville", "Rennstrecke", "Anlagen am Stadtrand")}
L_VERBAU = np.zeros(hs.size, bool)
for s0, ks in L_HITS.items():
    if ks & _lpunkt: L_VERBAU[s0] = True
L_VERBAU = L_VERBAU.reshape(hs.shape)
# Schutzwald: Waldhänge 30–50°, deren Bahn ohne Wald etwas Schützenswertes träfe
L_SCHUTZWALD = np.zeros(hs.size, bool)
for s0, ks in L_HITS_F.items():
    if ks & _lschutz_ids: L_SCHUTZWALD[s0] = True
L_SCHUTZWALD = ndimage.binary_closing(L_SCHUTZWALD.reshape(hs.shape), iterations=1) & _lwald
# Galerien: Abschnitte der Winterstraßen und der Bahn, die in einer Sturzbahn liegen
_lcnt2 = L_CNT.reshape(hs.shape)
_lsturz_all = ndimage.binary_dilation(_lcnt2 >= LAW_ZUG)
L_GAL_TEST = {}
for _t in (1, 10, 25, 50, 100):
    _m = ndimage.binary_dilation(_lcnt2 >= _t); L_GAL_TEST[_t] = {}
    for _nm, _line in (("Passstraße Ost", PASS), ("Passstraße West", PASS_W), ("Bundesstraße", BUNDESSTR), ("Bahn", BAHN)):
        _d = _dicht(np.asarray(_line, float), 5.0)
        L_GAL_TEST[_t][_nm] = int(5 * sum(_m[int(np.clip(round(q[1] / G), 0, ny - 1)), int(np.clip(round(q[0] / G), 0, nx - 1))] for q in _d))
GALERIEN = []
for _nm, _line in (("Passstraße Ost", PASS), ("Passstraße West", PASS_W), ("Bundesstraße", BUNDESSTR), ("Bahn", BAHN), ("Bahn (Schleife)", BAHN_SCHLEIFE), ("Landstraße Glenhaven", LANDSTR_O)):
    _d = _dicht(np.asarray(_line, float), 5.0)
    _in = np.array([_lsturz_all[int(np.clip(round(q[1] / G), 0, ny - 1)), int(np.clip(round(q[0] / G), 0, nx - 1))] for q in _d])
    _in = ndimage.binary_closing(_in, iterations=12) | _in           # Lücken unter 60 m schließen
    _lab, _n = ndimage.label(_in)
    for _c in range(1, _n + 1):
        _k = np.where(_lab == _c)[0]; _k0, _k1 = max(_k[0] - 4, 0), min(_k[-1] + 4, len(_d) - 1)
        if (_k1 - _k0) * 5 >= 40: GALERIEN.append((_nm, _d[_k0:_k1 + 1]))
# Dämme: wo Sturzbahnen in einen Ort oder an eine Anlage reichen, ein Damm quer zur Fallrichtung 40 m vor dem Eintritt
DAEMME = []
_lsied_ids = {k for k, nm in enumerate(_lnames) if nm in ("Stadt", "Glenhaven", "Neelville", "Rennstrecke", "Anlagen am Stadtrand")}
_lein = [(k, c, p) for k, c, p, s in L_EIN if k in _lsied_ids]
if _lein:
    _pts = np.array([(_lX[c], _lY[c]) for k, c, p in _lein]); _dir = np.array([(_lX[c] - _lX[p], _lY[c] - _lY[p]) for k, c, p in _lein], float)
    _lab = ndimage.label(np.isin(np.arange(hs.size), [c for k, c, p in _lein]).reshape(hs.shape), structure=np.ones((3, 3)))[0]
    _labd = ndimage.label(ndimage.binary_dilation(_lab > 0, iterations=3), structure=np.ones((3, 3)))[0]
    for _c in range(1, _labd.max() + 1):
        _sel = [i for i, (k, c, p) in enumerate(_lein) if _labd.ravel()[c] == _c]
        if not _sel: continue
        _m = _pts[_sel].mean(0); _v = _dir[_sel].sum(0); _nv = np.hypot(*_v)
        _v = _v / _nv if _nv > 0 else np.array([0.0, 1.0]); _u = np.array([-_v[1], _v[0]])
        _w = np.abs((_pts[_sel] - _m) @ _u).max() + 60
        _c0 = _m - _v * 40
        DAEMME.append((_lnames[_lein[_sel[0]][0]], np.array([_c0 - _u * _w, _c0 + _u * _w])))
SPALTKEILE = []                                                      # Hütten in einer Sturzbahn: Spaltkeil an der Bergseite
for _k, (_a, _p, _b, _t, _z) in enumerate(HUETTEN):
    _i, _j = int(round(_p[1] / G)), int(round(_p[0] / G))
    if (_lcnt2[max(_i - 1, 0):_i + 2, max(_j - 1, 0):_j + 2] > 0).any():
        _gy, _gx = _hgy[_i, _j], _hgx[_i, _j]; _n = math.hypot(_gx, _gy) or 1.0
        SPALTKEILE.append((_a, np.array(_p), np.array([_gx / _n, _gy / _n])))   # Richtung bergauf
L_STRICHE = (_lcnt2 >= LAW_ZUG) & _lwald
_lsb = (_lcnt2 > 0)
L_STATS_H = dict(sturz_min=round(float(hs[_lsb & ~L_ANRISS].min())), sturz_p5=round(float(np.percentile(hs[_lsb & ~L_ANRISS], 5))), anriss_hoehe=[int(np.percentile(hs[L_ANRISS], q)) for q in (5, 50, 95)],
                 striche_min=round(float(hs[L_STRICHE].min())) if L_STRICHE.any() else None, schutzwald_hoehe=[int(np.percentile(hs[L_SCHUTZWALD], q)) for q in (5, 95)] if L_SCHUTZWALD.any() else None,
                 galerie_hoehe=[round(float(np.mean([hs[int(round(q[1] / G)), int(round(q[0] / G))] for q in l]))) for _, l in GALERIEN],
                 spaltkeil_hoehe=[round(float(p_[1] * 0) + float(hs[int(round(p_[1] / G)), int(round(p_[0] / G))])) for _, p_, _ in SPALTKEILE],
                 anriss_np=round(float((L_ANRISS & S_NP).sum()) * G * G / 1e6, 1) if "S_NP" in globals() else None)
L_STATS = dict(hoehen=L_STATS_H, alpha=LAW_ALPHA, zug=LAW_ZUG, lawinenstriche_km2=round(float(L_STRICHE.sum()) * G * G / 1e6, 2), sturz_km2_ohne_wald=round(float(((_lcnt0.reshape(hs.shape) > 0) & ~L_ANRISS).sum()) * G * G / 1e6, 1), gal_test=L_GAL_TEST, spaltkeile=[a for a, _, _ in SPALTKEILE], anriss_km2=round(float(L_ANRISS.sum()) * G * G / 1e6, 1), sturzbahn_km2=round(float(L_STURZ.sum()) * G * G / 1e6, 1),
               treffer={nm: len({s for s, ks in L_HITS.items() if k in ks}) for k, nm in enumerate(_lnames) if any(k in ks for ks in L_HITS.values())},
               verbau_km2=round(float(L_VERBAU.sum()) * G * G / 1e6, 2), schutzwald_km2=round(float(L_SCHUTZWALD.sum()) * G * G / 1e6, 1),
               galerien=[(nm, round(length(l))) for nm, l in GALERIEN], daemme=[(nm, round(length(l))) for nm, l in DAEMME])
w('<!-- Lawinenschutz: Stützverbau in den Anrissgebieten über Orten, Seilbahnstationen und Hütten, Galerien an Winterstraßen und Bahn, Dämme vor den Orten -->')
_fig = plt.figure(); _cs = plt.contourf(xs, ys, ndimage.gaussian_filter(L_VERBAU.astype(float), 0.6), [0.35, 9]); plt.close(_fig)
_vd = []
for _pth in _cs.get_paths():
    for _poly in _pth.to_polygons():
        if len(_poly) >= 3: _vd.append("M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in _poly) + " Z")
if _vd: w(f'<path d="{" ".join(_vd)}" fill="#4a3f35" fill-opacity="0.35" stroke="#4a3f35" stroke-width="{6 * LS:.0f}" stroke-dasharray="{20 * LS:.0f} {12 * LS:.0f}" fill-rule="evenodd"/><!-- Stützverbau (Schneebrücken, Schneenetze), ca. {L_STATS["verbau_km2"]} km² -->')
# ---- Grundrisse der fertigen Bauwerke (Entwurf): außerhalb der Ortslage — Heizkraftwerk (ST-45), Seilbahnstationen (ST-46), Lawinengalerien (ST-47) ----
w('<!-- Grundrisse der fertigen Bauwerke außerhalb der Ortslage (Gebäudeführer ST-45 bis ST-47), 1 Einheit = 1 m (Entwurf) -->')
def _hk(u0, u1, v0, v1): return _rechteck(*HKW_FRAME, u0, u1, v0, v1)
def _hkp(u, v): return HKW_FRAME[0] + HKW_FRAME[1] * u + HKW_FRAME[2] * v
# ST-45 Heizkraftwerk: Vorhof mit Gitter, Maschinenhaus mit Ecktürmen, Kesselhaus, Schornstein, Verwaltung, Wohnhaus, Hof mit Tor
_GG(_hk(-150, -40, 15, 30), P["weg"], "ST-45 Vorhof 15 m", 0.95, 0.3)
_GG(_hk(-66, -56, 30, 95), P["weg"], "ST-45 gepflasterter Hof zwischen Verwaltung und Wohnhaus", 0.95, 0.3)
_GL(np.array([_hkp(-150, 15), _hkp(-66, 15)]), P["kontur"], 0.6, "ST-45 Gitter mit Spitzen auf niedriger Backsteinmauer zur Straße")
_GL(np.array([_hkp(-56, 15), _hkp(-40, 15)]), P["kontur"], 0.6, "ST-45 Gitter zur Straße")
for _u in (-67, -55): _GG(_hk(_u - 1, _u + 1, 14, 16), P["ziegel_h"], "ST-45 Torpfeiler aus Backstein mit Spitzhelm", 1.0, 0.3)
_GL(np.array([_hkp(-66, 15), _hkp(-56, 15)]), P["kontur"], 0.3, "ST-45 Tor aus Schmiedeeisen mit Stadtwappen und Blitzbündel")
_GG(_hk(-148, -126, 30, 90), P["ziegel_h"], "ST-45 Maschinenhaus 22 x 60 m, roter Backstein, Strebepfeiler, Spitzbogenfenster, Schaugiebel mit Fensterrose zur Achse", 1.0, 0.7)
for _uu, _vv in ((-148, 30), (-130, 30), (-148, 86), (-130, 86)): _GG(_hk(_uu - 0.5, _uu + 3.5, _vv - 1, _vv + 3), P["bau"], "ST-45 Eckturm 4 x 4 m mit Kegeldach aus Schiefer, ca. 27 m", 1.0, 0.4)
for _v in np.linspace(36, 84, 9):
    for _uu in (-149.2, -126): _GG(_hk(_uu, _uu + 1.2, _v - 0.5, _v + 0.5), P["ziegel_h"], "ST-45 Strebepfeiler", 1.0, 0.2)
_GG(_hk(-126, -100, 30, 90), P["ziegel_h"], "ST-45 Kesselhaus 26 x 60 m mit Lüftungsreiter, Blendnischen mit weißen Putzfeldern", 1.0, 0.7)
_GL(np.array([_hkp(-113, 31), _hkp(-113, 89)]), P["kontur"], 0.5, "ST-45 Lüftungsreiter über die ganze Länge des Kesselhauses")
_sc = _hkp(-113, 92.5)
_GG(np.array([_sc + 2.6 * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False) + np.pi / 8]), P["ziegel_h"], "ST-45 Schornstein achteckig, am Fuß ca. 5 m, ca. 60 m hoch", 1.0, 0.5)
_GG(_hk(-96, -66, 30, 44), P["ziegel_h"], "ST-45 Verwaltungsgebäude 30 x 14 m mit Staffelgiebel und Uhr über dem Portal", 1.0, 0.6)
_GG(_hk(-56, -40, 30, 42), P["ziegel_h"], "ST-45 Wohnhaus für Betriebsleiter und Maschinenmeister 16 x 12 m", 1.0, 0.6)
_GG(np.array([_hkp(-40, 36) + 1.5 * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)]), P["bau"], "ST-45 kleiner Treppenturm am Wohnhaus", 1.0, 0.3)
_GG(_hk(-56, -40, 42, 70), P["gruen"], "ST-45 Garten des Wohnhauses", 0.6, 0.2)
_GL(np.array([_hkp(-56, 42), _hkp(-56, 70), _hkp(-40, 70), _hkp(-40, 42)]), P["ziegel_h"], 0.5, "ST-45 Backsteinmauer um den Garten")
GRUNDRISSE.append(("ST-45", "Heizkraftwerk", _hk(-150, -40, 14, 95)))
# ST-46 Seilbahn: Stationen in Seilrichtung, Stützen aus Stahlfachwerk auf Sockeln aus Feldstein
_sb = np.array(SEILBAHN, float)
def _station(p, r, L, B, nm, kom, fill):
    u = r / np.hypot(*r); v = np.array([-u[1], u[0]])
    poly = np.array([p + u * a + v * b for a, b in ((-L / 2, -B / 2), (L / 2, -B / 2), (L / 2, B / 2), (-L / 2, B / 2))])
    _GG(poly, fill, f"ST-46 {nm} {kom}", 1.0, 0.6); GRUNDRISSE.append(("ST-46", nm, poly)); return u, v
_u, _v = _station(_sb[0], _sb[1] - _sb[0], 40, 18, "Talstation", "40 x 18 m, Erdgeschoss aus Feldstein, Seilhalle aus Rundholz, First ca. 16 m", P["fels"])
_p0 = _sb[0] - _u * 20
_GG(np.array([_p0 + _v * -6, _p0 + _v * 6, _p0 - _u * 8 + _v * 6, _p0 - _u * 8 + _v * -6]), P["acker"], "ST-46 Halle auf Rundholzstützen als Eingang zur Stadt (Dach)", 0.6, 0.4, "1.5 1")
_GG(np.array([_sb[0] + _u * 5 + _v * 9, _sb[0] + _u * 8 + _v * 9, _sb[0] + _u * 8 + _v * 10.5, _sb[0] + _u * 5 + _v * 10.5]), P["fels"], "ST-46 Kamin aus Feldstein", 1.0, 0.3)
# Bergrettungswache der Bergwacht neben der Talstation, Ategnatastraße 39: 30 x 14 m, Feldstein und Rundholz wie die Talstation, Vorplatz zur Zufahrt
_bw = _sb[0] - _u * 30 + _v * 32
_GG(np.array([_sb[0] + _u * a_ + _v * b_ for a_, b_ in ((-46, 9), (-14, 9), (-14, 25), (-46, 25))]), P["weg"], "Bergrettungswache: Vorplatz und Zufahrt (32 x 16 m)", 0.8, 0.3)
_GG(np.array([_bw + _u * a_ + _v * b_ for a_, b_ in ((-15, -7), (15, -7), (15, 7), (-15, 7))]), P["fels"], "Bergrettungswache (ST-66) 30 x 14 m: Fahrzeughalle mit vier Toren zum Vorplatz, Erdgeschoss aus Feldstein, Obergeschoss aus Rundholz, Satteldach 45 Grad mit Zedernschindeln", 1.0, 0.6)
txt(_bw[0], _bw[1] + 3, "Bergwacht", 6, P["schrift"])
_u, _v = _station(_sb[1], _sb[2] - _sb[1], 30, 15, "Mittelstation", "30 x 15 m, wie die Talstation, kleiner", P["fels"])
_m0 = _sb[1]
_GG(np.array([_m0 + _u * -17 + _v * -9.5, _m0 + _u * 17 + _v * -9.5, _m0 + _u * 17 + _v * 9.5, _m0 + _u * -17 + _v * 9.5]), P["acker"], "ST-46 umlaufende Veranda auf Rundholzstützen, 2 m (Dach)", 0.0, 0.5, "1.5 1")
# Garage der Pistenraupen der Bergbahnen neben der Mittelstation: 32 x 16 m, Feldstein und Rundholz, vier Stellplätze, Raupenwerkstatt, Dieseltankstelle, Lager (Organisationsband Bergbahnen Kap. 4)
_rg = _m0 - _u * 10 + _v * 75
_GG(np.array([_rg + _u * a_ + _v * b_ for a_, b_ in ((-16, 8), (16, 8), (16, 26), (-16, 26))]), P["weg"], "Garage der Pistenraupen: Vorplatz 32 x 18 m mit Dieseltankstelle", 0.8, 0.3)
_GG(np.array([_rg + _u * a_ + _v * b_ for a_, b_ in ((-16, -8), (16, -8), (16, 8), (-16, 8))]), P["fels"], "Garage der Pistenraupen 32 x 16 m: vier Stellplätze mit Toren zum Vorplatz, Raupenwerkstatt, Lager für Pistenstangen und Netze; Erdgeschoss aus Feldstein, Dach aus Rundholz mit Zedernschindeln", 1.0, 0.6)
txt(_rg[0], _rg[1] + 3, "Garage der Pistenraupen", 5, P["schrift"])
_u, _v = _station(_sb[2], _sb[2] - _sb[1], 30, 15, "Bergstation", "30 x 15 m, ganz aus Feldstein, Dach 30° mit Schneefang", P["fels"])
_t0 = _sb[2] - _u * 15
_GG(np.array([_t0 + _v * -12, _t0 + _v * 12, _t0 - _u * 12 + _v * 12, _t0 - _u * 12 + _v * -12]), P["weg"], "ST-46 Aussichtsterrasse mit Brüstung aus Feldstein", 0.95, 0.3)
_GL(np.array([_t0 + _v * -12, _t0 - _u * 12 + _v * -12, _t0 - _u * 12 + _v * 12, _t0 + _v * 12]), P["fels"], 0.8, "ST-46 Brüstung aus Feldstein")
for _a, _b in ((_sb[0], _sb[1]), (_sb[1], _sb[2])):
    _d = _b - _a; _uu = _d / np.hypot(*_d); _vv = np.array([-_uu[1], _uu[0]])
    for _f in (1 / 3, 2 / 3):
        _q = _a + _d * _f
        _GG(np.array([_q + _uu * a + _vv * b for a, b in ((-4, -4), (4, -4), (4, 4), (-4, 4))]), P["fels"], "ST-46 Sockel aus Feldstein", 1.0, 0.3)
        _GG(np.array([_q + _uu * a + _vv * b for a, b in ((-3, -3), (3, -3), (3, 3), (-3, 3))]), P["bau"], "ST-46 Stütze aus Stahlfachwerk, 30–40 m, dunkelgrün", 1.0, 0.3)
# ST-47 Lawinengalerien: Fahrbahn 7 m, Bankette, bergseits Stützmauer, talseits Arkade aus Rundbögen (Achsmaß 6 m), Portale
for _nm, _l in GALERIEN:
    if not _nm.startswith("Passstraße"): continue
    _d = _dicht(np.asarray(_l, float), 1.0); _s = np.r_[0, np.cumsum(np.hypot(*np.diff(_d, axis=0).T))]
    _t = np.gradient(_d, axis=0); _t /= np.hypot(*_t.T)[:, None]; _n = np.c_[-_t[:, 1], _t[:, 0]]
    _hm = lambda q: float(hs[int(np.clip(q[1] / G, 0, hs.shape[0] - 1)), int(np.clip(q[0] / G, 0, hs.shape[1] - 1))])
    _berg = np.sign(sum(_hm(_d[k] + _n[k] * 40) - _hm(_d[k] - _n[k] * 40) for k in range(0, len(_d), 20))) or 1.0
    _nb = _n * _berg                                                   # zeigt zur Bergseite
    _off = lambda o: _d + _nb * o
    _GG(np.r_[_off(-6.0), _off(5.5)[::-1]], P["gruen"], f"ST-47 Lawinengalerie {_nm.split()[-1]}: Gewölbe aus Bruchstein mit Erde und Rasen, in Hangneigung (Dach)", 0.0, 0.6, "3 2")
    _GG(np.r_[_off(-4.5), _off(4.5)[::-1]], P["fels"], "ST-47 Bankette je 1 m", 1.0, 0.2)
    _GG(np.r_[_off(-3.5), _off(3.5)[::-1]], P["weg"], "ST-47 Fahrbahn 7 m in der Galerie", 1.0, 0.2)
    _GG(np.r_[_off(4.5), _off(5.5)[::-1]], P["fels"], "ST-47 bergseitige Stützmauer aus Bruchstein mit Sickeröffnungen", 1.0, 0.4)
    _L = _s[-1]; _np = int(round(_L / 6)) + 1
    for _k in range(_np):
        _x = 1.5 + _k * (_L - 3) / max(_np - 1, 1); _i0 = int(np.searchsorted(_s, _x - 1.5)); _i1 = min(int(np.searchsorted(_s, _x + 1.5)), len(_d) - 1)
        _GG(np.r_[_d[_i0:_i1 + 1] + _nb[_i0:_i1 + 1] * -6.0, (_d[_i0:_i1 + 1] + _nb[_i0:_i1 + 1] * -4.5)[::-1]], P["fels"], "ST-47 talseitiger Pfeiler 3 m, Ecken und Bogensteine aus hellem Granit", 1.0, 0.3)
    for _i in (0, len(_d) - 1):
        _GG(np.array([_d[_i] + _nb[_i] * -6.5, _d[_i] + _nb[_i] * 6.0, _d[_i] + _nb[_i] * 6.0 + _t[_i] * (1.5 if _i == 0 else -1.5), _d[_i] + _nb[_i] * -6.5 + _t[_i] * (1.5 if _i == 0 else -1.5)]),
           P["fels"], "ST-47 Portal: Stirnmauer mit Gesims und Inschrifttafel aus Granit" + (", Treppengiebel aus Kalkstein" if "West" in _nm else ", Vordach aus Rundholz und Zedernschindeln"), 1.0, 0.5)
        if "Ost" in _nm:
            _GG(np.array([_d[_i] + _nb[_i] * -6, _d[_i] + _nb[_i] * 6, _d[_i] + _nb[_i] * 6 + _t[_i] * (-3 if _i == 0 else 3), _d[_i] + _nb[_i] * -6 + _t[_i] * (-3 if _i == 0 else 3)]), P["acker"], "ST-47 Vordach aus Rundholz und Zedernschindeln am Portal (Dach)", 0.0, 0.5, "1.5 1")
    GRUNDRISSE.append(("ST-47", f"Lawinengalerie {_nm.split()[-1]}", np.r_[_off(-6.5), _off(6.0)[::-1]]))
    print("GALERIE", _nm, round(_L), "Pfeiler", _np, "Bögen", _np - 1, "Bergseite", int(_berg))
for _a, _p, _u in SPALTKEILE:
    _q = np.array([-_u[1], _u[0]]); _tip = _p + _u * 30; _l1 = _p + _u * 8 + _q * 16; _l2 = _p + _u * 8 - _q * 16
    w(f'<path d="M{_l1[0]:.1f},{_l1[1]:.1f} L{_tip[0]:.1f},{_tip[1]:.1f} L{_l2[0]:.1f},{_l2[1]:.1f}" fill="none" stroke="#8a5a2b" stroke-width="{6 * LS:.0f}"/><!-- Spaltkeil bergseits an der Hütte: {_a} -->')
for _nm, _l in DAEMME:
    w(f'<path d="{poly_d(_l, False)}" fill="none" stroke="#8a5a2b" stroke-width="{16 * LS:.0f}" stroke-linecap="round"/><!-- Lawinendamm vor {_nm}, ca. {length(_l):.0f} m -->')
print("LAWINEN", json.dumps(L_STATS, ensure_ascii=False))
# ---------------------------------------------------------------- Skigebiet am Hausberg
# Seilbahn als Zubringer, 2 Sessellifte auf den Almen über der Mittelstation, 2 Schlepplifte (Übungslift Talstation, Mittelstation).
# Pisten nur Naturschnee, außerhalb von Lawinenanrissen und Sturzbahnen und innerhalb des Skigebiets.
_ski_av = ~SKI_ZONE | L_ANRISS | ndimage.binary_dilation(L_STURZ, iterations=1) | _hwasser
_mi = np.array(MITTE); _ax = (np.array(BERG) - np.array(TAL)) / np.hypot(*(np.array(BERG) - np.array(TAL)))
_side = (X - _mi[0]) * _ax[1] - (Y - _mi[1]) * _ax[0]
_dm = np.hypot(X - _mi[0], Y - _mi[1])
_cand = SKI_ZONE & ~_ski_av & (hs >= 2320) & (hs <= 2420) & (_dm > 1000) & (_dm < 2200)
SKI_LIFTE, SKI_PISTEN, SKI_STATS = [], [], dict(lifte=[], pisten=[])
def _ski_frei(q, av):
    _ff = ~av; _ii, _jj = int(round(q[1] / G)), int(round(q[0] / G))
    if _ff[_ii, _jj]: return np.array(q, float)
    _ys, _xs = np.nonzero(_ff); _k = np.argmin((_xs - _jj) ** 2 + (_ys - _ii) ** 2); return np.array([_xs[_k] * G, _ys[_k] * G], float)
def _ski_route(a, b, g, cw, via=(), extra=None):
    for _ia, av in enumerate((_ski_av, ~SKI_ZONE | L_ANRISS | _hwasser)):
        if extra is not None: av = av | extra
        av = av & ~((np.hypot(X - a[0], Y - a[1]) < 200) | (np.hypot(X - b[0], Y - b[1]) < 200))
        pts = [np.array(a, float)] + [_ski_frei(v, av) for v in via] + [np.array(b, float)]
        try: return np.vstack([route(tuple(pts[k]), tuple(pts[k + 1]), g, av, climb_w=cw, step=1)[(1 if k else 0):] for k in range(len(pts) - 1)]), _ia == 0
        except RuntimeError: pass
    return None, False
def _ski_anstieg(r):
    z = np.array([hs[int(np.clip(round(q[1] / G), 0, hs.shape[0] - 1)), int(np.clip(round(q[0] / G), 0, hs.shape[1] - 1))] for q in _dicht(np.asarray(r, float), 25.0)])
    return float(np.clip(np.diff(ndimage.uniform_filter1d(z, 5)), 0, None).sum())
for _sg, _nm in ((1, "Sessellift Nordalm"), (-1, "Sessellift Südalm")):
    _c = _cand & (np.sign(_side) == _sg)
    if not _c.any(): SKI_STATS["lifte"].append((_nm, "kein Bergpunkt")); continue
    _i, _j = np.unravel_index(np.argmax(np.where(_c, -np.abs(_dm - 1600), -1e9)), hs.shape)
    _top = np.array([_j * G, _i * G], float); _u = _top - _mi; _u /= np.hypot(*_u)
    _bot = _mi + _u * 120
    SKI_LIFTE.append((_nm, np.array([_bot, _top])))
    _n = np.array([-_u[1], _u[0]]); _mid = (_top + _bot) / 2
    for _farbe, _g, _cw, _off in (("blau", 0.25, 4.0, 550), ("rot", 0.45, 0.5, -300)):
        for _o in (_off, _off * 0.6, _off * 0.3, 0):
            _r, _ok = _ski_route(_top, _bot, _g, _cw, via=((_mid + _n * _o,) if _o else ()))
            if _r is not None and _ski_anstieg(_r) <= 25: break
        if _r is not None and _ski_anstieg(_r) > 25:          # Gegenanstieg: Piste endet am tiefsten Punkt, die Talstation des Lifts rückt dorthin
            _zr = np.array([hs[int(round(q[1] / G)), int(round(q[0] / G))] for q in _r]); _r = _r[:int(np.argmin(_zr)) + 1]
            if _farbe == "blau": SKI_LIFTE[-1] = (_nm, np.array([_r[-1], _top]))
            else:
                _bl = SKI_LIFTE[-1][1][0]; _rv, _ = _ski_route(_r[-1], _bl, 0.45, 0.5)
                if _rv is not None and _ski_anstieg(_rv) <= 25: _r = np.vstack([_r, _rv[1:]])
        if _r is not None: SKI_PISTEN.append((_farbe, f"{_nm}, {_farbe}", _r, _ok))
# Schlepplifte
for _nm, _p0, _len in (("Übungslift Talstation", np.array(TAL), 350), ("Schlepplift Mittelstation", _mi, 700)):
    _i0, _j0 = int(round(_p0[1] / G)), int(round(_p0[0] / G)); _best = None
    for _a in np.linspace(0, 2 * np.pi, 36, endpoint=False):
        _q = _p0 + _len * np.array([np.cos(_a), np.sin(_a)]); _ii, _jj = int(round(_q[1] / G)), int(round(_q[0] / G))
        if not (0 <= _ii < hs.shape[0] and 0 <= _jj < hs.shape[1]) or _ski_av[_ii, _jj]: continue
        _gr = (hs[_ii, _jj] - hs[_i0, _j0]) / _len
        if 0.10 <= _gr <= (0.20 if _nm.startswith("Übung") else 0.35) and (_best is None or _gr > _best[0]): _best = (_gr, _q)
    if _best is None: SKI_STATS["lifte"].append((_nm, "keine Trasse")); continue
    _bot = _p0 + (_best[1] - _p0) / _len * 60
    SKI_LIFTE.append((_nm, np.array([_bot, _best[1]])))
    _r, _ok = _ski_route(_best[1], _bot, 0.20 if _nm.startswith("Übung") else 0.25, 4.0)
    if _r is not None: SKI_PISTEN.append(("blau", f"{_nm}, blau", _r, _ok))
_r, _ok = _ski_route(BERG, MITTE, 0.9, 0.3, extra=ndimage.binary_dilation(_hice, iterations=3))
if _r is not None: SKI_PISTEN.append(("schwarz", "Gipfelabfahrt", _r, _ok))
_rodel = np.zeros(hs.shape, bool)
for q in _dicht(np.asarray(RODELWEG, float), 25.0): _rodel[int(np.clip(round(q[1] / G), 0, hs.shape[0] - 1)), int(np.clip(round(q[0] / G), 0, hs.shape[1] - 1))] = True
for _gt in (0.16, 0.20, 0.25):
    _r, _ok = _ski_route(MITTE, TAL, _gt, 0.3, extra=ndimage.binary_dilation(_rodel, iterations=2))
    if _r is not None: SKI_STATS["talabfahrt_gefaelle"] = _gt; break
if _r is not None: SKI_PISTEN.append(("rot", "Talabfahrt", _r, _ok))
_SKI_FARBE = dict(blau="#2f6bd0", rot="#c8202a", schwarz="#111111")
w('<!-- Skigebiet am Hausberg -->')
w(f'<path d="{poly_d(outline(SKI_ZONE, eps=100), True)}" fill="none" stroke="{P["kontur"]}" stroke-width="{6 * LS:.0f}" stroke-dasharray="{40 * LS:.0f} {20 * LS:.0f} {6 * LS:.0f} {20 * LS:.0f}" stroke-opacity="0.6"/><!-- Grenze Skigebiet, ca. {SKI_ZONE.sum() * G * G / 1e6:.1f} km², aus dem Nationalpark ausgenommen -->')
for _f, _nm, _r, _ok in SKI_PISTEN:
    _l = length(_r); _z = [round(float(hs[int(round(q[1] / G)), int(round(q[0] / G))])) for q in (_r[0], _r[-1])]
    SKI_STATS["pisten"].append((_nm, _f, round(_l), _z, "frei" if _ok else "quert Sturzbahn", round(_ski_anstieg(_r))))
    w(f'<path d="{poly_d(_r, False)}" fill="none" stroke="{_SKI_FARBE[_f]}" stroke-width="{14 * LS:.0f}" stroke-opacity="0.85" stroke-linecap="round"/><!-- Piste {_nm}, {_f}, ca. {_l / 1000:.1f} km, {_z[0]} – {_z[1]} m -->')
for _nm, _l in SKI_LIFTE:
    _z = [round(float(hs[int(round(q[1] / G)), int(round(q[0] / G))])) for q in _l]; _len = length(_l)
    SKI_STATS["lifte"].append((_nm, round(_len), _z))
    w(f'<line x1="{_l[0][0]:.0f}" y1="{_l[0][1]:.0f}" x2="{_l[1][0]:.0f}" y2="{_l[1][1]:.0f}" stroke="{P["kontur"]}" stroke-width="{8 * LS:.0f}"/><circle cx="{_l[0][0]:.0f}" cy="{_l[0][1]:.0f}" r="{22 * LS:.0f}" fill="{P["kontur"]}"/><circle cx="{_l[1][0]:.0f}" cy="{_l[1][1]:.0f}" r="{22 * LS:.0f}" fill="{P["kontur"]}"/><!-- {_nm}, ca. {_len:.0f} m, {_z[0]} – {_z[1]} m -->')
    _mp = _l.mean(0); w(f'<text x="{_mp[0] + 40:.0f}" y="{_mp[1]:.0f}" font-size="{55 * LS:.0f}" fill="{P["schrift2"]}">{_nm}</text>')
SKI_STATS["flaeche_km2"] = round(float(SKI_ZONE.sum()) * G * G / 1e6, 1)
SKI_STATS["km"] = {f: round(sum(length(r) for ff, _, r, _ in SKI_PISTEN if ff == f) / 1000, 1) for f in _SKI_FARBE}
print("SKIGEBIET", json.dumps(SKI_STATS, ensure_ascii=False))
# ---- Grundriss ST-44 Rennstrecke mit ihren Bauten (Entwurf): Strecke 5,8 km im Uhrzeigersinn, Bauten im Art déco, Fahrerlager, Eisbahn, Camping, Hotel, Parkwiesen ----
# Daten aus der gemeinsam ausgearbeiteten 3D-Fassung (Lage 278°, Mitte 15.440 / 14.060), 1 Einheit = 1 m; G = Flächen (Füllung, Kommentar, Deckkraft, Linie, Strich, Umriss),
# NA = Anzahl der Geländeflächen vor den Bauten, TRACK = Fahrbahnränder außen/innen (12 m, Start-Ziel-Gerade 15 m), EIS = Eisbahn außen/innen, KP = Kurvennummern, STICH = Stichstraße zum Hotel
_RG = json.loads(r'''{"NA":24,"G":[["#c9cfa6","ST-44 Parkwiese Nord S1, 20 ha, rund 8.200 Pkw, Schotterrasen, nicht asphaltiert",0.9,3,"12 6",[[14730.0,12522.5],[14772.5,12545.0],[14770.0,12572.5],[14752.5,12570.0],[14727.5,12525.0],[14730.0,12522.5]]],["#c9cfa6","ST-44 Parkwiese Nord S1, 20 ha, rund 8.200 Pkw, Schotterrasen, nicht asphaltiert",0.9,3,"12 6",[[14775.0,12572.5],[14872.5,12595.0],[14875.0,12622.5],[14972.5,12650.0],[14872.5,12675.0],[14865.0,12707.5],[14845.0,12717.5],[14820.0,12622.5],[14777.5,12610.0],[14775.0,12572.5]]],["#c9cfa6","ST-44 Parkwiese Nord S1, 20 ha, rund 8.200 Pkw, Schotterrasen, nicht asphaltiert",0.9,3,"12 6",[[15305.0,12872.5],[15422.5,12890.0],[15425.0,12922.5],[15522.5,12950.0],[15525.0,12972.5],[15622.5,13010.0],[15625.0,13022.5],[15672.5,13040.0],[15675.0,13072.5],[15772.5,13105.0],[15775.0,13122.5],[15822.5,13135.0],[15825.0,13172.5],[15922.5,13195.0],[15925.0,13222.5],[16022.5,13260.0],[16025.0,13272.5],[16072.5,13290.0],[16070.0,13422.5],[15922.5,13400.0],[15920.0,13372.5],[15822.5,13365.0],[15820.0,13322.5],[15672.5,13310.0],[15670.0,13272.5],[15522.5,13255.0],[15520.0,13222.5],[15422.5,13220.0],[15420.0,13172.5],[15372.5,13170.0],[15370.0,13122.5],[15272.5,13120.0],[15270.0,13072.5],[15172.5,13075.0],[15170.0,13122.5],[15122.5,13110.0],[15120.0,13072.5],[15077.5,13055.0],[15075.0,13037.5],[15172.5,13020.0],[15175.0,13012.5],[15272.5,12970.0],[15305.0,12872.5]]],["#c9cfa6","ST-44 Parkwiese West S2 an der Zufahrt, 7 ha, rund 2.900 Pkw, Überlauf, Schotterrasen",0.9,3,"12 6",[[14675.0,12822.5],[14762.5,12830.0],[14775.0,12922.5],[14802.5,12935.0],[14825.0,12972.5],[14872.5,12995.0],[14875.0,13022.5],[14957.5,13035.0],[14940.0,13072.5],[14922.5,13075.0],[14905.0,13172.5],[14722.5,13170.0],[14720.0,13122.5],[14622.5,13120.0],[14625.0,12872.5],[14672.5,12870.0],[14675.0,12822.5]]],["#cfc6ad","ST-44 Busparkplatz S3 am Eingang, 1,1 ha, rund 100 Reisebusse, Schotterrasen",0.95,3,"12 6",[[15175.0,13072.5],[15272.5,13075.0],[15270.0,13122.5],[15172.5,13120.0],[15175.0,13072.5]]],["#cfc6ad","ST-44 Busparkplatz S3 am Eingang, 1,1 ha, rund 100 Reisebusse, Schotterrasen",0.95,3,"12 6",[[15275.0,13122.5],[15372.5,13125.0],[15370.0,13172.5],[15272.5,13165.0],[15275.0,13122.5]]],["#cfc6ad","ST-44 Busparkplatz S3 am Eingang, 1,1 ha, rund 100 Reisebusse, Schotterrasen",0.95,3,"12 6",[[15375.0,13172.5],[15422.5,13175.0],[15415.0,13217.5],[15372.5,13200.0],[15375.0,13172.5]]],["#b7c49a","ST-44 Campingplatz R für Wohnmobile und Camper von Zuschauern und Teams, rund 24 ha, rund 1.200 Stellplätze",0.9,2,"8 4",[[15930.0,13848.8],[16068.8,13850.0],[16070.0,13868.8],[16128.8,13870.0],[16130.0,13888.8],[16168.8,13890.0],[16170.0,13908.8],[16188.8,13910.0],[16190.0,13928.8],[16208.8,13930.0],[16210.0,13948.8],[16228.8,13950.0],[16230.0,13968.8],[16248.8,13970.0],[16250.0,14008.8],[16268.8,14010.0],[16270.0,14048.8],[16288.8,14050.0],[16287.5,14248.8],[16268.8,14250.0],[16267.5,14288.8],[16208.8,14290.0],[16207.5,14308.8],[16068.8,14310.0],[16067.5,14328.8],[15988.8,14330.0],[15987.5,14348.8],[15908.8,14350.0],[15907.5,14368.8],[15868.8,14370.0],[15867.5,14388.8],[15808.8,14387.5],[15807.5,14368.8],[15788.8,14367.5],[15787.5,14348.8],[15768.8,14347.5],[15767.5,14328.8],[15748.8,14327.5],[15747.5,14288.8],[15728.8,14287.5],[15727.5,14248.8],[15708.8,14247.5],[15710.0,14048.8],[15728.8,14047.5],[15730.0,14008.8],[15748.8,14007.5],[15750.0,13968.8],[15768.8,13967.5],[15770.0,13948.8],[15788.8,13947.5],[15790.0,13928.8],[15808.8,13927.5],[15810.0,13908.8],[15828.8,13907.5],[15830.0,13888.8],[15868.8,13887.5],[15870.0,13868.8],[15928.8,13867.5],[15930.0,13848.8]]],["#bdbab2","ST-44 Fahrerlager, durchgehend befestigt, rund 16 ha",0.95,1.5,null,[[15030.0,13528.8],[15088.8,13530.0],[15090.0,13568.8],[15108.8,13570.0],[15110.0,13628.8],[15128.8,13630.0],[15130.0,13688.8],[15148.8,13690.0],[15150.0,13728.8],[15168.8,13730.0],[15170.0,13788.8],[15188.8,13790.0],[15190.0,13828.8],[15208.8,13830.0],[15207.5,13888.8],[15188.8,13890.0],[15190.0,13908.8],[15228.8,13910.0],[15230.0,13928.8],[15248.8,13930.0],[15250.0,13988.8],[15268.8,13990.0],[15270.0,14008.8],[15288.8,14010.0],[15290.0,14068.8],[15308.8,14070.0],[15310.0,14128.8],[15328.8,14130.0],[15327.5,14168.8],[15288.8,14170.0],[15287.5,14188.8],[15228.8,14190.0],[15227.5,14208.8],[15168.8,14207.5],[15167.5,14188.8],[15148.8,14187.5],[15147.5,14128.8],[15128.8,14127.5],[15127.5,14088.8],[15108.8,14087.5],[15107.5,14048.8],[15088.8,14047.5],[15087.5,14008.8],[15048.8,14010.0],[15047.5,14028.8],[15028.8,14030.0],[15027.5,14048.8],[14988.8,14050.0],[14987.5,14068.8],[14908.8,14067.5],[14907.5,14008.8],[14888.8,14007.5],[14887.5,13968.8],[14848.8,13967.5],[14847.5,13948.8],[14828.8,13947.5],[14827.5,13908.8],[14808.8,13907.5],[14810.0,13828.8],[14828.8,13827.5],[14830.0,13808.8],[14848.8,13807.5],[14850.0,13788.8],[14888.8,13787.5],[14890.0,13768.8],[14908.8,13767.5],[14910.0,13748.8],[14948.8,13747.5],[14950.0,13728.8],[14968.8,13727.5],[14970.0,13708.8],[14988.8,13707.5],[14990.0,13688.8],[15008.8,13687.5],[15010.0,13668.8],[15028.8,13667.5],[15030.0,13588.8],[15048.8,13587.5],[15047.5,13548.8],[15028.8,13547.5],[15030.0,13528.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16441.0,14464.8],[16509.8,14473.5],[16508.5,14497.2],[16439.8,14488.5],[16441.0,14464.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16436.0,14494.8],[16502.2,14503.5],[16501.0,14527.2],[16496.0,14554.8],[16444.8,14551.0],[16489.8,14561.0],[16488.5,14584.8],[16467.2,14586.0],[16482.2,14591.0],[16481.0,14614.8],[16462.2,14616.0],[16474.8,14621.0],[16473.5,14642.2],[16439.8,14641.0],[16469.8,14648.5],[16468.5,14672.2],[16434.8,14671.0],[16462.2,14678.5],[16461.0,14699.8],[16454.8,14701.0],[16453.5,14719.8],[16444.8,14721.0],[16443.5,14734.8],[16419.8,14733.5],[16418.5,14722.2],[16409.8,14721.0],[16408.5,14709.8],[16402.2,14708.5],[16401.0,14697.2],[16392.2,14696.0],[16396.0,14667.2],[16429.8,14668.5],[16402.2,14661.0],[16403.5,14637.2],[16437.2,14638.5],[16407.2,14631.0],[16408.5,14609.8],[16459.8,14613.5],[16429.8,14606.0],[16414.8,14601.0],[16416.0,14579.8],[16464.8,14583.5],[16422.2,14573.5],[16423.5,14549.8],[16442.2,14548.5],[16429.8,14543.5],[16431.0,14519.8],[16436.0,14494.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16453.5,14519.8],[16453.5,14524.8],[16464.8,14523.5],[16453.5,14519.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16468.5,14524.8],[16468.5,14524.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[15968.5,14537.2],[15992.2,14538.5],[15993.5,14604.8],[15972.2,14603.5],[15968.5,14537.2]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16013.5,14537.2],[16037.2,14538.5],[16031.0,14604.8],[16009.8,14603.5],[16013.5,14537.2]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16056.0,14544.8],[16079.8,14546.0],[16078.5,14569.8],[16071.0,14597.2],[16066.0,14612.2],[16044.8,14611.0],[16048.5,14574.8],[16056.0,14544.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[15926.0,14547.2],[15947.2,14548.5],[15948.5,14559.8],[15953.5,14574.8],[15958.5,14589.8],[15961.0,14612.2],[15937.2,14611.0],[15936.0,14599.8],[15931.0,14584.8],[15926.0,14547.2]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16088.5,14554.8],[16112.2,14556.0],[16111.0,14579.8],[16106.0,14594.8],[16101.0,14607.2],[16096.0,14622.2],[16072.2,14621.0],[16073.5,14597.2],[16078.5,14584.8],[16083.5,14569.8],[16088.5,14554.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[15883.5,14564.8],[15907.2,14566.0],[15908.5,14577.2],[15914.8,14578.5],[15916.0,14589.8],[15922.2,14591.0],[15923.5,14602.2],[15929.8,14603.5],[15928.5,14627.2],[15904.8,14628.5],[15903.5,14639.8],[15882.2,14641.0],[15881.0,14647.2],[15834.8,14648.5],[15836.0,14579.8],[15862.2,14578.5],[15882.2,14573.5],[15883.5,14564.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16116.0,14564.8],[16139.8,14566.0],[16138.5,14589.8],[16133.5,14604.8],[16128.5,14617.2],[16123.5,14632.2],[16102.2,14631.0],[16103.5,14607.2],[16108.5,14594.8],[16116.0,14564.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16146.0,14574.8],[16169.8,14576.0],[16168.5,14599.8],[16163.5,14614.8],[16158.5,14627.2],[16153.5,14642.2],[16129.8,14641.0],[16131.0,14617.2],[16136.0,14604.8],[16141.0,14589.8],[16146.0,14574.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[16176.0,14584.8],[16197.2,14586.0],[16196.0,14609.8],[16191.0,14624.8],[16186.0,14637.2],[16181.0,14652.2],[16159.8,14651.0],[16161.0,14627.2],[16166.0,14614.8],[16171.0,14599.8],[16176.0,14584.8]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[15888.5,14587.2],[15888.5,14587.2]]],["#c7b98c","ST-44 Zuschauerhang L, Erdterrassen im natürlichen Hang, 16.000 Plätze",0.9,1,"6 3",[[15893.5,14599.8],[15893.5,14599.8]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15101.0,13582.4],[15115.1,13620.4],[15101.0,13625.6],[15086.9,13587.6]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15115.0,13619.4],[15129.1,13657.4],[15115.0,13662.6],[15100.9,13624.6]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15129.0,13657.4],[15143.1,13695.4],[15129.0,13700.6],[15114.9,13662.6]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15143.0,13694.4],[15157.1,13732.4],[15143.0,13737.6],[15128.9,13699.6]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15156.6,13733.5],[15173.1,13770.4],[15159.4,13776.5],[15142.9,13739.6]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15173.2,13770.5],[15190.4,13807.2],[15176.8,13813.5],[15159.6,13776.8]]],["#e8dfca","ST-44 Boxengebäude A, Art déco, 40 Boxen à 7 x 15 m, Terrasse über den Boxen",1.0,0.5,null,[[15190.2,13806.5],[15211.9,13852.7],[15198.3,13859.0],[15176.6,13812.8]]],["#e8dfca","ST-44 Rennleitung und Zielturm B, Art déco, gestaffelt mit Uhr, ca. 36 m",1.0,0.5,null,[[15125.9,13650.1],[15131.0,13663.7],[15114.1,13669.9],[15109.0,13656.3]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15094.9,13530.9],[15108.4,13569.1],[15097.1,13573.1],[15083.6,13534.9]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15108.6,13568.9],[15122.7,13606.9],[15111.4,13611.1],[15097.3,13573.1]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15122.6,13605.9],[15136.7,13643.9],[15125.4,13648.1],[15111.3,13610.1]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15136.6,13642.9],[15150.7,13680.9],[15139.4,13685.1],[15125.3,13647.1]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15150.6,13680.9],[15164.7,13718.9],[15153.4,13723.1],[15139.3,13685.1]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15164.1,13719.0],[15179.1,13756.6],[15167.9,13761.0],[15152.9,13723.4]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15179.9,13756.1],[15197.0,13792.8],[15186.1,13797.9],[15169.0,13761.2]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15196.9,13792.1],[15214.0,13828.8],[15203.1,13833.9],[15186.0,13797.2]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15213.9,13829.1],[15231.0,13865.8],[15220.1,13870.9],[15203.0,13834.2]]],["#6b6c70","ST-44 Boxengasse 12 m",0.95,0.3,null,[[15230.9,13865.1],[15248.0,13901.8],[15237.1,13906.9],[15220.0,13870.2]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15148.6,13532.7],[15161.8,13568.3],[15137.4,13577.3],[15124.2,13541.7]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15161.6,13567.7],[15174.8,13603.3],[15150.4,13612.3],[15137.2,13576.7]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15174.6,13602.7],[15187.8,13638.3],[15163.4,13647.3],[15150.2,13611.7]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15187.6,13637.7],[15200.8,13673.3],[15176.4,13682.3],[15163.2,13646.7]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15200.6,13673.7],[15213.8,13709.3],[15189.4,13718.3],[15176.2,13682.7]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15212.6,13707.4],[15227.4,13742.4],[15203.4,13752.6],[15188.6,13717.6]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15226.8,13739.3],[15242.8,13773.7],[15219.2,13784.7],[15203.2,13750.3]]],["#d9cfba","ST-44 Haupttribüne E, 12.000 Plätze, geschwungenes Dach",1.0,0.5,null,[[15242.8,13773.3],[15258.8,13807.7],[15235.2,13818.7],[15219.2,13784.3]]],["#d9cfba","ST-44 Tribüne F an Kurve 13, 6.000 Plätze",1.0,0.5,null,[[15094.3,13343.9],[15104.6,13380.5],[15080.6,13387.3],[15070.3,13350.7]]],["#d9cfba","ST-44 Tribüne F an Kurve 13, 6.000 Plätze",1.0,0.5,null,[[15104.3,13379.9],[15114.6,13416.5],[15090.6,13423.3],[15080.3,13386.7]]],["#d9cfba","ST-44 Tribüne F an Kurve 13, 6.000 Plätze",1.0,0.5,null,[[15114.3,13415.9],[15124.6,13452.5],[15100.6,13459.3],[15090.3,13422.7]]],["#d9cfba","ST-44 Tribüne F an Kurve 13, 6.000 Plätze",1.0,0.5,null,[[15124.3,13451.9],[15134.6,13488.5],[15110.6,13495.3],[15100.3,13458.7]]],["#e8dfca","ST-44 Clubhaus G mit Restaurant, Art déco",1.0,0.5,null,[[15229.1,13377.9],[15237.4,13407.3],[15198.9,13418.1],[15190.6,13388.7]]],["#e8dfca","ST-44 Clubhaus G mit Restaurant, Art déco",1.0,0.5,null,[[15237.1,13406.9],[15245.4,13436.3],[15206.9,13447.1],[15198.6,13417.7]]],["#e8dfca","ST-44 Eingangstor H, Art déco",1.0,0.5,null,[[15254.3,13319.3],[15262.6,13348.6],[15233.7,13356.7],[15225.4,13327.4]]],["#cbb790","ST-44 Fußgängerbrücke I über die Strecke",1.0,0.5,null,[[15137.0,13493.4],[15139.3,13501.6],[15043.0,13528.6],[15040.7,13520.4]]],["#d9cfba","ST-44 Tribüne J an Kurve 1/2, 6.000 Plätze",1.0,0.5,null,[[15427.7,13933.5],[15538.6,13859.9],[15554.1,13883.2],[15443.2,13956.8]]],["#d9cfba","ST-44 Tribüne K am Busstop, 5.000 Plätze",1.0,0.5,null,[[15143.9,14229.3],[15073.7,14122.8],[15094.6,14109.0],[15164.8,14215.5]]],["#cbb790","ST-44 Fußgängerbrücke I über die Strecke",1.0,0.5,null,[[16494.6,14727.3],[16490.7,14734.9],[16435.4,14706.7],[16439.3,14699.1]]],["#cbb790","ST-44 Fußgängerbrücke I über die Strecke",1.0,0.5,null,[[15843.8,13748.5],[15851.9,13745.8],[15890.2,13859.5],[15882.1,13862.2]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15086.3,13589.9],[15087.2,13592.4],[15071.7,13598.1],[15070.8,13595.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15089.3,13596.9],[15090.2,13599.4],[15074.7,13605.1],[15073.8,13602.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15091.3,13602.9],[15092.2,13605.4],[15076.7,13611.1],[15075.8,13608.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15093.3,13609.9],[15094.2,13612.4],[15078.7,13618.1],[15077.8,13615.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15096.3,13615.9],[15097.2,13618.4],[15081.7,13624.1],[15080.8,13621.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15098.3,13622.9],[15099.2,13625.4],[15083.7,13631.1],[15082.8,13628.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15101.3,13629.9],[15102.2,13632.4],[15086.7,13638.1],[15085.8,13635.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15103.3,13635.9],[15104.2,13638.4],[15088.7,13644.1],[15087.8,13641.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15106.3,13642.9],[15107.2,13645.4],[15091.7,13651.1],[15090.8,13648.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15108.3,13648.9],[15109.2,13651.4],[15093.7,13657.1],[15092.8,13654.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15110.3,13655.9],[15111.2,13658.4],[15095.7,13664.1],[15094.8,13661.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15113.3,13661.9],[15114.2,13664.4],[15098.7,13670.1],[15097.8,13667.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15115.3,13668.9],[15116.2,13671.4],[15100.7,13677.1],[15099.8,13674.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15118.3,13675.9],[15119.2,13678.4],[15103.7,13684.1],[15102.8,13681.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15120.3,13681.9],[15121.2,13684.4],[15105.7,13690.1],[15104.8,13687.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15123.3,13688.9],[15124.2,13691.4],[15108.7,13697.1],[15107.8,13694.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15125.3,13694.9],[15126.2,13697.4],[15110.7,13703.1],[15109.8,13700.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15127.3,13701.9],[15128.2,13704.4],[15112.7,13710.1],[15111.8,13707.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15130.3,13707.9],[15131.2,13710.4],[15115.7,13716.1],[15114.8,13713.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15132.3,13714.9],[15133.2,13717.4],[15117.7,13723.1],[15116.8,13720.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15135.3,13721.9],[15136.2,13724.4],[15120.7,13730.1],[15119.8,13727.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15137.3,13727.9],[15138.2,13730.4],[15122.7,13736.1],[15121.8,13733.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15140.3,13734.9],[15141.2,13737.4],[15125.7,13743.1],[15124.8,13740.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15142.3,13740.9],[15143.2,13743.4],[15127.7,13749.1],[15126.8,13746.6]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15145.2,13748.7],[15146.1,13751.2],[15130.8,13757.3],[15129.9,13754.8]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15148.1,13755.6],[15149.1,13758.0],[15133.9,13764.4],[15132.9,13762.0]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15151.9,13763.3],[15153.0,13765.7],[15138.1,13772.7],[15137.0,13770.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15154.9,13769.3],[15156.0,13771.7],[15141.1,13778.7],[15140.0,13776.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15157.9,13776.3],[15159.0,13778.7],[15144.1,13785.7],[15143.0,13783.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15160.9,13782.3],[15162.0,13784.7],[15147.1,13791.7],[15146.0,13789.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15162.9,13788.3],[15164.0,13790.7],[15149.1,13797.7],[15148.0,13795.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15165.9,13795.3],[15167.0,13797.7],[15152.1,13804.7],[15151.0,13802.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15168.9,13801.3],[15170.0,13803.7],[15155.1,13810.7],[15154.0,13808.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15171.9,13807.3],[15173.0,13809.7],[15158.1,13816.7],[15157.0,13814.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15174.9,13814.3],[15176.0,13816.7],[15161.1,13823.7],[15160.0,13821.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15177.9,13820.3],[15179.0,13822.7],[15164.1,13829.7],[15163.0,13827.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15180.9,13826.3],[15182.0,13828.7],[15167.1,13835.7],[15166.0,13833.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15183.9,13833.3],[15185.0,13835.7],[15170.1,13842.7],[15169.0,13840.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15186.9,13839.3],[15188.0,13841.7],[15173.1,13848.7],[15172.0,13846.3]]],["#a9a396","ST-44 Truck eines Boxenteams P2, Heck an der Rückseite der Box",1.0,0.5,null,[[15189.9,13846.3],[15191.0,13848.7],[15176.1,13855.7],[15175.0,13853.3]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15085.8,13593.5],[15087.3,13597.6],[15074.2,13602.5],[15072.7,13598.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15090.8,13606.5],[15092.3,13610.6],[15079.2,13615.5],[15077.7,13611.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15095.8,13619.5],[15097.3,13623.6],[15084.2,13628.5],[15082.7,13624.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15100.8,13632.5],[15102.3,13636.6],[15089.2,13641.5],[15087.7,13637.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15105.8,13645.5],[15107.3,13649.6],[15094.2,13654.5],[15092.7,13650.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15110.8,13658.5],[15112.3,13662.6],[15099.2,13667.5],[15097.7,13663.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15114.8,13671.5],[15116.3,13675.6],[15103.2,13680.5],[15101.7,13676.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15119.8,13684.5],[15121.3,13688.6],[15108.2,13693.5],[15106.7,13689.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15124.8,13698.5],[15126.3,13702.6],[15113.2,13707.5],[15111.7,13703.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15129.8,13711.5],[15131.3,13715.6],[15118.2,13720.5],[15116.7,13716.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15134.8,13724.5],[15136.3,13728.6],[15123.2,13733.5],[15121.7,13729.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15139.8,13737.5],[15141.3,13741.6],[15128.2,13746.5],[15126.7,13742.4]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15145.6,13752.2],[15147.3,13756.3],[15134.4,13761.8],[15132.7,13757.7]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15151.4,13766.0],[15153.3,13770.0],[15140.6,13776.0],[15138.7,13772.0]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15157.4,13779.0],[15159.3,13783.0],[15146.6,13789.0],[15144.7,13785.0]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15163.4,13792.0],[15165.3,13796.0],[15152.6,13802.0],[15150.7,13798.0]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15169.4,13804.0],[15171.3,13808.0],[15158.6,13814.0],[15156.7,13810.0]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15175.4,13817.0],[15177.3,13821.0],[15164.6,13827.0],[15162.7,13823.0]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15181.4,13830.0],[15183.3,13834.0],[15170.6,13840.0],[15168.7,13836.0]]],["#f3eee2","ST-44 Vorzelt zwischen den Trucks",1.0,0.5,null,[[15187.4,13842.0],[15189.3,13846.0],[15176.6,13852.0],[15174.7,13848.0]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15059.7,13611.1],[15064.9,13625.2],[15044.3,13632.9],[15039.1,13618.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15064.7,13627.1],[15069.9,13641.2],[15049.3,13648.9],[15044.1,13634.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15070.7,13643.1],[15075.9,13657.2],[15055.3,13664.9],[15050.1,13650.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15098.7,13717.1],[15103.9,13731.2],[15083.3,13738.9],[15078.1,13724.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15104.7,13733.1],[15109.9,13747.2],[15089.3,13754.9],[15084.1,13740.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15110.7,13749.1],[15115.9,13763.2],[15095.3,13770.9],[15090.1,13756.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15136.8,13810.6],[15143.1,13824.1],[15123.2,13833.4],[15116.9,13819.9]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15144.8,13825.6],[15151.1,13839.1],[15131.2,13848.4],[15124.9,13834.9]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15151.8,13840.6],[15158.1,13854.1],[15138.2,13863.4],[15131.9,13849.9]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15066.6,13534.8],[15070.6,13549.2],[15049.4,13555.2],[15045.4,13540.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15074.7,13561.1],[15079.9,13575.2],[15059.3,13582.9],[15054.1,13568.8]]],["#e8dfca","ST-44 Abnahmehalle P6, 50 x 30 m, Tonnendach",1.0,0.5,null,[[15171.0,13893.0],[15192.2,13938.3],[15165.0,13951.0],[15143.8,13905.7]]],["#bdbab2","ST-44 Parc fermé",0.95,0.3,null,[[15157.7,13869.6],[15167.9,13891.4],[15144.3,13902.4],[15134.1,13880.6]]],["#e8dfca","ST-44 Sanitätszentrum D",1.0,0.5,null,[[15185.1,13939.2],[15200.4,13971.8],[15176.9,13982.8],[15161.6,13950.2]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15043.0,13700.6],[15046.4,13710.0],[15037.0,13713.4],[15033.6,13704.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15024.4,13703.8],[15030.1,13719.3],[15027.6,13720.2],[15021.9,13704.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15052.0,13723.6],[15055.4,13733.0],[15046.0,13736.4],[15042.6,13727.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15033.4,13726.8],[15039.1,13742.3],[15036.6,13743.2],[15030.9,13727.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15060.0,13745.6],[15063.4,13755.0],[15054.0,13758.4],[15050.6,13749.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15041.4,13748.8],[15047.1,13764.3],[15044.6,13765.2],[15038.9,13749.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15068.9,13768.6],[15072.4,13777.9],[15063.1,13781.4],[15059.6,13772.1]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15050.3,13771.8],[15056.1,13787.3],[15053.7,13788.2],[15047.9,13772.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15081.4,13799.4],[15085.6,13808.4],[15076.6,13812.6],[15072.4,13803.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15062.7,13804.0],[15069.7,13818.9],[15067.3,13820.0],[15060.3,13805.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15091.4,13821.4],[15095.6,13830.4],[15086.6,13834.6],[15082.4,13825.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15072.7,13826.0],[15079.7,13840.9],[15077.3,13842.0],[15070.3,13827.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15101.4,13842.4],[15105.6,13851.4],[15096.6,13855.6],[15092.4,13846.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15083.7,13848.0],[15090.7,13862.9],[15088.3,13864.0],[15081.3,13849.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15111.4,13864.4],[15115.6,13873.4],[15106.6,13877.6],[15102.4,13868.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15093.7,13869.0],[15100.7,13883.9],[15098.3,13885.0],[15091.3,13870.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15122.4,13886.4],[15126.6,13895.4],[15117.6,13899.6],[15113.4,13890.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15103.7,13891.0],[15110.7,13905.9],[15108.3,13907.0],[15101.3,13892.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15132.4,13908.4],[15136.6,13917.4],[15127.6,13921.6],[15123.4,13912.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15113.7,13913.0],[15120.7,13927.9],[15118.3,13929.0],[15111.3,13914.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15142.4,13929.4],[15146.6,13938.4],[15137.6,13942.6],[15133.4,13933.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15123.7,13935.0],[15130.7,13949.9],[15128.3,13951.0],[15121.3,13936.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15006.0,13714.6],[15009.4,13724.0],[15000.0,13727.4],[14996.6,13718.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14987.4,13717.8],[14993.1,13733.3],[14990.6,13734.2],[14984.9,13718.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15014.0,13737.6],[15017.4,13747.0],[15008.0,13750.4],[15004.6,13741.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14995.4,13740.8],[15001.1,13756.3],[14998.6,13757.2],[14992.9,13741.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15023.0,13759.6],[15026.4,13769.0],[15017.0,13772.4],[15013.6,13763.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15004.4,13762.8],[15010.1,13778.3],[15007.6,13779.2],[15001.9,13763.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15030.9,13782.6],[15034.4,13791.9],[15025.1,13795.4],[15021.6,13786.1]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15012.3,13785.8],[15018.1,13801.3],[15015.7,13802.2],[15009.9,13786.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15045.4,13816.4],[15049.6,13825.4],[15040.6,13829.6],[15036.4,13820.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15026.7,13821.0],[15033.7,13835.9],[15031.3,13837.0],[15024.3,13822.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15055.4,13837.4],[15059.6,13846.4],[15050.6,13850.6],[15046.4,13841.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15036.7,13843.0],[15043.7,13857.9],[15041.3,13859.0],[15034.3,13844.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15065.4,13859.4],[15069.6,13868.4],[15060.6,13872.6],[15056.4,13863.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15046.7,13865.0],[15053.7,13879.9],[15051.3,13881.0],[15044.3,13866.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15075.4,13881.4],[15079.6,13890.4],[15070.6,13894.6],[15066.4,13885.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15057.7,13886.0],[15064.7,13900.9],[15062.3,13902.0],[15055.3,13887.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15085.4,13903.4],[15089.6,13912.4],[15080.6,13916.6],[15076.4,13907.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15067.7,13908.0],[15074.7,13922.9],[15072.3,13924.0],[15065.3,13909.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15095.4,13924.4],[15099.6,13933.4],[15090.6,13937.6],[15086.4,13928.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15077.7,13930.0],[15084.7,13944.9],[15082.3,13946.0],[15075.3,13931.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15106.4,13946.4],[15110.6,13955.4],[15101.6,13959.6],[15097.4,13950.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15087.7,13952.0],[15094.7,13966.9],[15092.3,13968.0],[15085.3,13953.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14977.0,13750.6],[14980.4,13760.0],[14971.0,13763.4],[14967.6,13754.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14958.4,13754.8],[14964.1,13770.3],[14961.6,13771.2],[14955.9,13755.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14985.0,13773.6],[14988.4,13783.0],[14979.0,13786.4],[14975.6,13777.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14966.4,13776.8],[14972.1,13792.3],[14969.6,13793.2],[14963.9,13777.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14993.9,13796.6],[14997.4,13805.9],[14988.1,13809.4],[14984.6,13800.1]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14975.3,13800.8],[14981.1,13816.3],[14978.7,13817.2],[14972.9,13801.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15008.4,13833.4],[15012.6,13842.4],[15003.6,13846.6],[14999.4,13837.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14990.7,13838.0],[14997.7,13852.9],[14995.3,13854.0],[14988.3,13839.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15019.4,13854.4],[15023.6,13863.4],[15014.6,13867.6],[15010.4,13858.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15000.7,13860.0],[15007.7,13874.9],[15005.3,13876.0],[14998.3,13861.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15029.4,13876.4],[15033.6,13885.4],[15024.6,13889.6],[15020.4,13880.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15010.7,13881.0],[15017.7,13895.9],[15015.3,13897.0],[15008.3,13882.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15039.4,13898.4],[15043.6,13907.4],[15034.6,13911.6],[15030.4,13902.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15020.7,13903.0],[15027.7,13917.9],[15025.3,13919.0],[15018.3,13904.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15049.4,13920.4],[15053.6,13929.4],[15044.6,13933.6],[15040.4,13924.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15030.7,13925.0],[15037.7,13939.9],[15035.3,13941.0],[15028.3,13926.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15059.4,13941.4],[15063.6,13950.4],[15054.6,13954.6],[15050.4,13945.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15041.7,13947.0],[15048.7,13961.9],[15046.3,13963.0],[15039.3,13948.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15069.4,13963.4],[15073.6,13972.4],[15064.6,13976.6],[15060.4,13967.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15051.7,13968.0],[15058.7,13982.9],[15056.3,13984.0],[15049.3,13969.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14939.0,13764.6],[14942.4,13774.0],[14933.0,13777.4],[14929.6,13768.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14920.4,13768.8],[14926.1,13784.3],[14923.6,13785.2],[14917.9,13769.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14948.0,13787.6],[14951.4,13797.0],[14942.0,13800.4],[14938.6,13791.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14929.4,13790.8],[14935.1,13806.3],[14932.6,13807.2],[14926.9,13791.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14955.9,13810.6],[14959.4,13819.9],[14950.1,13823.4],[14946.6,13814.1]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14937.3,13814.8],[14943.1,13830.3],[14940.7,13831.2],[14934.9,13815.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14972.4,13850.4],[14976.6,13859.4],[14967.6,13863.6],[14963.4,13854.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14954.7,13855.0],[14961.7,13869.9],[14959.3,13871.0],[14952.3,13856.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14982.4,13871.4],[14986.6,13880.4],[14977.6,13884.6],[14973.4,13875.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14964.7,13877.0],[14971.7,13891.9],[14969.3,13893.0],[14962.3,13878.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14992.4,13893.4],[14996.6,13902.4],[14987.6,13906.6],[14983.4,13897.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14974.7,13898.0],[14981.7,13912.9],[14979.3,13914.0],[14972.3,13899.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15003.4,13915.4],[15007.6,13924.4],[14998.6,13928.6],[14994.4,13919.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14984.7,13920.0],[14991.7,13934.9],[14989.3,13936.0],[14982.3,13921.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15013.4,13937.4],[15017.6,13946.4],[15008.6,13950.6],[15004.4,13941.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14994.7,13942.0],[15001.7,13956.9],[14999.3,13958.0],[14992.3,13943.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15023.4,13958.4],[15027.6,13967.4],[15018.6,13971.6],[15014.4,13962.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15004.7,13964.0],[15011.7,13978.9],[15009.3,13980.0],[15002.3,13965.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15033.4,13980.4],[15037.6,13989.4],[15028.6,13993.6],[15024.4,13984.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15014.7,13985.0],[15021.7,13999.9],[15019.3,14001.0],[15012.3,13986.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14914.0,13812.6],[14917.4,13822.0],[14908.0,13825.4],[14904.6,13816.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14895.4,13815.8],[14901.1,13831.3],[14898.6,13832.2],[14892.9,13816.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14929.5,13851.4],[14933.6,13860.5],[14924.5,13864.6],[14920.4,13855.5]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14910.8,13855.9],[14917.5,13871.0],[14915.2,13872.1],[14908.5,13857.0]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14941.4,13877.4],[14945.6,13886.4],[14936.6,13890.6],[14932.4,13881.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14922.7,13883.0],[14929.7,13897.9],[14927.3,13899.0],[14920.3,13884.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14951.4,13899.4],[14955.6,13908.4],[14946.6,13912.6],[14942.4,13903.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14933.7,13904.0],[14940.7,13918.9],[14938.3,13920.0],[14931.3,13905.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14961.4,13921.4],[14965.6,13930.4],[14956.6,13934.6],[14952.4,13925.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14943.7,13926.0],[14950.7,13940.9],[14948.3,13942.0],[14941.3,13927.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14971.4,13943.4],[14975.6,13952.4],[14966.6,13956.6],[14962.4,13947.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14953.7,13948.0],[14960.7,13962.9],[14958.3,13964.0],[14951.3,13949.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14982.4,13964.4],[14986.6,13973.4],[14977.6,13977.6],[14973.4,13968.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14963.7,13970.0],[14970.7,13984.9],[14968.3,13986.0],[14961.3,13971.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14992.4,13986.4],[14996.6,13995.4],[14987.6,13999.6],[14983.4,13990.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14973.7,13991.0],[14980.7,14005.9],[14978.3,14007.0],[14971.3,13992.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[15002.4,14008.4],[15006.6,14017.4],[14997.6,14021.6],[14993.4,14012.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14983.7,14013.0],[14990.7,14027.9],[14988.3,14029.0],[14981.3,14014.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14877.0,13826.6],[14880.4,13836.0],[14871.0,13839.4],[14867.6,13830.0]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14858.4,13829.8],[14864.1,13845.3],[14861.6,13846.2],[14855.9,13830.7]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14892.5,13868.4],[14896.6,13877.5],[14887.5,13881.6],[14883.4,13872.5]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14874.8,13872.9],[14881.5,13888.0],[14879.2,13889.1],[14872.5,13874.0]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14905.4,13894.4],[14909.6,13903.4],[14900.6,13907.6],[14896.4,13898.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14886.7,13900.0],[14893.7,13914.9],[14891.3,13916.0],[14884.3,13901.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14915.4,13916.4],[14919.6,13925.4],[14910.6,13929.6],[14906.4,13920.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14896.7,13921.0],[14903.7,13935.9],[14901.3,13937.0],[14894.3,13922.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14925.4,13938.4],[14929.6,13947.4],[14920.6,13951.6],[14916.4,13942.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14906.7,13943.0],[14913.7,13957.9],[14911.3,13959.0],[14904.3,13944.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14935.4,13959.4],[14939.6,13968.4],[14930.6,13972.6],[14926.4,13963.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14917.7,13965.0],[14924.7,13979.9],[14922.3,13981.0],[14915.3,13966.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14945.4,13981.4],[14949.6,13990.4],[14940.6,13994.6],[14936.4,13985.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14927.7,13987.0],[14934.7,14001.9],[14932.3,14003.0],[14925.3,13988.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14955.4,14003.4],[14959.6,14012.4],[14950.6,14016.6],[14946.4,14007.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14937.7,14008.0],[14944.7,14022.9],[14942.3,14024.0],[14935.3,14009.1]]],["#f3f1ea","ST-44 Zelt einer Rahmenserie P3",1.0,0.5,null,[[14966.4,14025.4],[14970.6,14034.4],[14961.6,14038.6],[14957.4,14029.6]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[14947.7,14030.0],[14954.7,14044.9],[14952.3,14046.0],[14945.3,14031.1]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[14848.4,13858.0],[14854.0,13871.9],[14833.6,13880.0],[14828.0,13866.1]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[14877.8,13922.6],[14884.1,13936.1],[14864.2,13945.4],[14857.9,13931.9]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15113.7,13999.1],[15118.9,14013.2],[15098.3,14020.9],[15093.1,14006.8]]],["#efe7d4","ST-44 Hospitality-Bau P1 eines Teams",1.0,0.5,null,[[15118.7,14015.1],[15123.9,14029.2],[15103.3,14036.9],[15098.1,14022.8]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15280.2,14024.3],[15286.3,14040.8],[15283.8,14041.7],[15277.7,14025.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15289.2,14049.3],[15295.3,14065.8],[15292.8,14066.7],[15286.7,14050.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15298.2,14073.3],[15304.3,14089.8],[15301.8,14090.7],[15295.7,14074.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15307.2,14097.3],[15313.3,14113.8],[15310.8,14114.7],[15304.7,14098.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15316.2,14122.3],[15322.3,14138.8],[15319.8,14139.7],[15313.7,14123.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15256.2,14033.3],[15262.3,14049.8],[15259.8,14050.7],[15253.7,14034.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15265.2,14058.3],[15271.3,14074.8],[15268.8,14075.7],[15262.7,14059.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15274.2,14082.3],[15280.3,14098.8],[15277.8,14099.7],[15271.7,14083.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15283.2,14106.3],[15289.3,14122.8],[15286.8,14123.7],[15280.7,14107.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15292.2,14131.3],[15298.3,14147.8],[15295.8,14148.7],[15289.7,14132.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15232.2,14042.3],[15238.3,14058.8],[15235.8,14059.7],[15229.7,14043.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15241.2,14067.3],[15247.3,14083.8],[15244.8,14084.7],[15238.7,14068.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15250.2,14091.3],[15256.3,14107.8],[15253.8,14108.7],[15247.7,14092.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15259.2,14115.3],[15265.3,14131.8],[15262.8,14132.7],[15256.7,14116.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15268.2,14140.3],[15274.3,14156.8],[15271.8,14157.7],[15265.7,14141.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15207.2,14051.3],[15213.3,14067.8],[15210.8,14068.7],[15204.7,14052.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15216.2,14076.3],[15222.3,14092.8],[15219.8,14093.7],[15213.7,14077.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15225.2,14100.3],[15231.3,14116.8],[15228.8,14117.7],[15222.7,14101.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15234.2,14124.3],[15240.3,14140.8],[15237.8,14141.7],[15231.7,14125.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15243.2,14149.3],[15249.3,14165.8],[15246.8,14166.7],[15240.7,14150.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15183.2,14060.3],[15189.3,14076.8],[15186.8,14077.7],[15180.7,14061.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15192.2,14085.3],[15198.3,14101.8],[15195.8,14102.7],[15189.7,14086.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15201.2,14109.3],[15207.3,14125.8],[15204.8,14126.7],[15198.7,14110.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15210.2,14133.3],[15216.3,14149.8],[15213.8,14150.7],[15207.7,14134.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15219.2,14158.3],[15225.3,14174.8],[15222.8,14175.7],[15216.7,14159.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15158.2,14069.3],[15164.3,14085.8],[15161.8,14086.7],[15155.7,14070.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15167.2,14094.3],[15173.3,14110.8],[15170.8,14111.7],[15164.7,14095.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15176.2,14118.3],[15182.3,14134.8],[15179.8,14135.7],[15173.7,14119.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15185.2,14142.3],[15191.3,14158.8],[15188.8,14159.7],[15182.7,14143.2]]],["#a9a396","ST-44 Truck P4 auf der LKW-Aufstellfläche oder der Rahmenserien",1.0,0.5,null,[[15194.2,14167.3],[15200.3,14183.8],[15197.8,14184.7],[15191.7,14168.2]]],["#4a4038","ST-44 Tunnel T ins Fahrerlager, Portal",0.9,0.5,null,[[15281.2,13863.5],[15285.5,13872.6],[15272.8,13878.5],[15268.5,13869.4]]],["#4a4038","ST-44 Tunnel, Portal",0.9,0.5,null,[[15227.2,13889.5],[15231.5,13898.6],[15218.8,13904.5],[15214.5,13895.4]]],["#e8dfca","ST-44 Sanitärhaus Q am Campingplatz",1.0,0.5,null,[[15823.3,14037.9],[15842.1,14044.7],[15838.7,14054.1],[15819.9,14047.3]]],["#e8dfca","ST-44 Sanitärhaus Q am Campingplatz",1.0,0.5,null,[[15813.3,14250.9],[15832.1,14257.7],[15828.7,14267.1],[15809.9,14260.3]]],["#e8dfca","ST-44 Sanitärhaus Q am Campingplatz",1.0,0.5,null,[[16178.3,14205.9],[16197.1,14212.7],[16193.7,14222.1],[16174.9,14215.3]]],["#e8dfca","ST-44 Sanitärhaus Q am Campingplatz",1.0,0.5,null,[[15994.3,13943.9],[16013.1,13950.7],[16009.7,13960.1],[15990.9,13953.3]]],["#e8dfca","ST-44 Sanitärhaus Q am Campingplatz",1.0,0.5,null,[[15989.3,14207.9],[16008.1,14214.7],[16004.7,14224.1],[15985.9,14217.3]]],["#e8dfca","ST-44 Sanitärhaus Q am Campingplatz",1.0,0.5,null,[[16161.3,14027.9],[16180.1,14034.7],[16176.7,14044.1],[16157.9,14037.3]]],["#e8dfca","ST-44 Hotel O, Sockel 60 x 36 x 10 m mit Lobby, Ballsaal und Restaurant; darunter Tiefgarage 2 Ebenen, rund 150 Stellplätze",1.0,0.5,null,[[14927.2,13578.0],[14906.7,13634.3],[14872.8,13622.0],[14893.3,13565.7]]],["#e8dfca","ST-44 Hotel O, Turm 40 x 24 m, Art déco mit 4 Rücksprüngen und Lisenen, 66 m, mit Spitze rund 80 m, rund 17 Geschosse, 210 Zimmer und Suiten (Umriss über dem Sockel)",0.0,0.8,"3 2",[[14918.1,13585.3],[14904.4,13622.9],[14881.9,13614.7],[14895.6,13577.1]]],["#cbbfa2","ST-44 Vorfahrt des Hotels 50 x 30 m",0.95,0.3,null,[[14886.6,13568.6],[14869.5,13615.6],[14841.4,13605.4],[14858.5,13558.4]]],["#cbb790","ST-44 Fußgängerbrücke I über die Strecke vom Hotel zwischen Kurve 12 und 13, 70 m",1.0,0.5,null,[[15046.1,13652.9],[15043.0,13660.8],[14977.9,13635.1],[14981.0,13627.2]]],["#4a4038","ST-44 Tunnel T2 zum Campingplatz, 14 m, Portal",0.9,0.5,null,[[15978.2,13790.7],[15987.8,13787.9],[15991.8,13801.3],[15982.2,13804.1]]],["#4a4038","ST-44 Tunnel, Portal",0.9,0.5,null,[[15961.2,13732.7],[15970.8,13729.9],[15974.8,13743.3],[15965.2,13746.1]]],["#e6dcc0","ST-44 Treppenturm der Haupttribüne E hinter Block 2, 6 x 6 m, Zikkurat bis ca. 22 m, Glasbausteine, Flaggenmast",1.0,0.5,null,[[15174.9,13586.2],[15172.8,13580.6],[15167.1,13582.7],[15169.2,13588.3]]],["#e6dcc0","ST-44 Treppenturm der Haupttribüne E hinter Block 4, 6 x 6 m, Zikkurat bis ca. 22 m, Glasbausteine, Flaggenmast",1.0,0.5,null,[[15200.9,13656.2],[15198.8,13650.6],[15193.1,13652.7],[15195.2,13658.3]]],["#e6dcc0","ST-44 Treppenturm der Haupttribüne E hinter Block 5, 6 x 6 m, Zikkurat bis ca. 22 m, Glasbausteine, Flaggenmast",1.0,0.5,null,[[15213.9,13692.2],[15211.8,13686.6],[15206.1,13688.7],[15208.2,13694.3]]],["#e6dcc0","ST-44 Treppenturm der Haupttribüne E hinter Block 7, 6 x 6 m, Zikkurat bis ca. 22 m, Glasbausteine, Flaggenmast",1.0,0.5,null,[[15241.5,13756.7],[15239.0,13751.3],[15233.5,13753.8],[15236.1,13759.2]]],["#ddd3bd","ST-44 Terrasse des Restaurants im Clubhaus G vor der runden Glasfront, unter Markisen",1.0,0.4,null,[[15198.8,13417.6],[15204.5,13437.8],[15204.5,13437.8],[15204.9,13439.2],[15205.6,13440.5],[15206.5,13441.6],[15207.5,13442.6],[15208.6,13443.5],[15209.8,13444.2],[15211.2,13444.7],[15212.6,13445.0],[15214.0,13445.1],[15215.4,13445.0],[15216.8,13444.8],[15230.3,13441.0],[15231.6,13445.8],[15218.2,13449.6],[15216.1,13450.0],[15213.9,13450.1],[15211.8,13450.0],[15209.7,13449.5],[15207.7,13448.7],[15205.8,13447.7],[15204.1,13446.4],[15202.6,13444.8],[15201.4,13443.1],[15200.4,13441.2],[15199.6,13439.2],[15193.9,13419.0]]],["#f3ecd8","ST-44 Kiosk-Pavillon am oberen Rand des Zuschauerhangs L, 6 x 4 m, Kiosk und WC",1.0,0.4,null,[[16412.6,14615.1],[16415.2,14609.7],[16411.6,14608.0],[16409.0,14613.4]]],["#f3ecd8","ST-44 Kiosk-Pavillon am oberen Rand des Zuschauerhangs L, 6 x 4 m, Kiosk und WC",1.0,0.4,null,[[15882.5,14571.4],[15888.2,14569.6],[15887.0,14565.8],[15881.2,14567.6]]],["#f3ecd8","ST-44 Kiosk-Pavillon am oberen Rand des Zuschauerhangs L, 6 x 4 m, Kiosk und WC",1.0,0.4,null,[[16074.2,14549.6],[16079.3,14552.7],[16081.4,14549.2],[16076.2,14546.2]]],["#f3ecd8","ST-44 Kiosk-Pavillon am oberen Rand des Zuschauerhangs L, 6 x 4 m, Kiosk und WC",1.0,0.4,null,[[16191.4,14589.4],[16196.5,14592.7],[16198.7,14589.3],[16193.6,14586.1]]]],"L":[["#ffffff",1.5,"ST-44 Start- und Ziellinie, 15 m, mit Zielturm B an der Boxenseite",[[15142.3,13652.4],[15156.3,13647.2]]],["#ffffff",0.6,"ST-44 Startplatz 1, versetzt, 8 m Abstand",[[15145.7,13645.8],[15142.9,13646.9]]],["#ffffff",0.6,"ST-44 Startplatz 2, versetzt, 8 m Abstand",[[15148.8,13634.0],[15146.0,13635.1]]],["#ffffff",0.6,"ST-44 Startplatz 3, versetzt, 8 m Abstand",[[15140.5,13631.8],[15137.6,13632.8]]],["#ffffff",0.6,"ST-44 Startplatz 4, versetzt, 8 m Abstand",[[15143.6,13620.0],[15140.7,13621.0]]],["#ffffff",0.6,"ST-44 Startplatz 5, versetzt, 8 m Abstand",[[15133.5,13613.0],[15130.7,13614.0]]],["#ffffff",0.6,"ST-44 Startplatz 6, versetzt, 8 m Abstand",[[15138.3,13605.9],[15135.5,13606.9]]],["#ffffff",0.6,"ST-44 Startplatz 7, versetzt, 8 m Abstand",[[15128.3,13598.9],[15125.5,13600.0]]],["#ffffff",0.6,"ST-44 Startplatz 8, versetzt, 8 m Abstand",[[15133.1,13591.8],[15130.3,13592.9]]],["#ffffff",0.6,"ST-44 Startplatz 9, versetzt, 8 m Abstand",[[15123.1,13584.9],[15120.3,13585.9]]],["#ffffff",0.6,"ST-44 Startplatz 10, versetzt, 8 m Abstand",[[15126.2,13573.1],[15123.4,13574.1]]],["#ffffff",0.6,"ST-44 Startplatz 11, versetzt, 8 m Abstand",[[15117.9,13570.8],[15115.1,13571.8]]],["#ffffff",0.6,"ST-44 Startplatz 12, versetzt, 8 m Abstand",[[15121.0,13559.0],[15118.2,13560.0]]],["#ffffff",0.6,"ST-44 Startplatz 13, versetzt, 8 m Abstand",[[15112.7,13556.7],[15109.9,13557.8]]],["#ffffff",0.6,"ST-44 Startplatz 14, versetzt, 8 m Abstand",[[15115.8,13544.9],[15113.0,13546.0]]],["#ffffff",0.6,"ST-44 Startplatz 15, versetzt, 8 m Abstand",[[15106.0,13537.8],[15103.1,13538.6]]],["#ffffff",0.6,"ST-44 Startplatz 16, versetzt, 8 m Abstand",[[15111.4,13531.0],[15108.5,13531.8]]],["#ffffff",0.6,"ST-44 Startplatz 17, versetzt, 8 m Abstand",[[15101.9,13523.3],[15099.0,13524.1]]],["#ffffff",0.6,"ST-44 Startplatz 18, versetzt, 8 m Abstand",[[15107.3,13516.6],[15104.4,13517.4]]],["#ffffff",0.6,"ST-44 Startplatz 19, versetzt, 8 m Abstand",[[15097.9,13508.8],[15095.0,13509.7]]],["#ffffff",0.6,"ST-44 Startplatz 20, versetzt, 8 m Abstand",[[15101.9,13497.3],[15099.0,13498.1]]],["#ffffff",0.6,"ST-44 Startplatz 21, versetzt, 8 m Abstand",[[15093.8,13494.4],[15090.9,13495.2]]],["#ffffff",0.6,"ST-44 Startplatz 22, versetzt, 8 m Abstand",[[15097.9,13482.9],[15095.0,13483.7]]],["#ffffff",0.6,"ST-44 Startplatz 23, versetzt, 8 m Abstand",[[15089.8,13480.0],[15086.9,13480.8]]],["#ffffff",0.6,"ST-44 Startplatz 24, versetzt, 8 m Abstand",[[15093.8,13468.4],[15090.9,13469.3]]],["#ffffff",0.6,"ST-44 Startplatz 25, versetzt, 8 m Abstand",[[15084.4,13460.7],[15081.5,13461.5]]],["#ffffff",0.6,"ST-44 Startplatz 26, versetzt, 8 m Abstand",[[15089.8,13454.0],[15086.9,13454.8]]],["#ffffff",0.6,"ST-44 Startplatz 27, versetzt, 8 m Abstand",[[15080.3,13446.3],[15077.5,13447.1]]],["#ffffff",0.6,"ST-44 Startplatz 28, versetzt, 8 m Abstand",[[15085.7,13439.6],[15082.8,13440.4]]],["#ffffff",0.6,"ST-44 Startplatz 29, versetzt, 8 m Abstand",[[15076.3,13431.8],[15073.4,13432.6]]],["#ffffff",0.6,"ST-44 Startplatz 30, versetzt, 8 m Abstand",[[15080.3,13420.3],[15077.5,13421.1]]],["#cbbfa2",4,"ST-44 Fußweg vom Hotel zur Fußgängerbrücke, 4 m, ca. 65 m",[[14918.6,13607.3],[14979.5,13631.1]]]],"TRACK":[[[16576.0,14176.5],[16574.5,14186.0],[16572.9,14195.9],[16571.3,14205.7],[16569.8,14215.6],[16568.2,14225.5],[16566.6,14235.4],[16565.1,14245.3],[16563.5,14255.1],[16562.0,14265.0],[16560.4,14274.9],[16558.8,14284.8],[16557.3,14294.6],[16555.7,14304.5],[16554.1,14314.4],[16552.6,14324.3],[16551.0,14334.1],[16549.4,14344.0],[16547.9,14353.8],[16546.0,14363.5],[16544.1,14373.3],[16542.2,14383.1],[16540.3,14393.0],[16538.3,14402.8],[16536.4,14412.6],[16534.5,14422.4],[16532.6,14432.2],[16530.7,14442.0],[16528.8,14451.9],[16526.9,14461.7],[16525.0,14471.5],[16523.1,14481.3],[16521.2,14491.1],[16519.3,14500.9],[16517.4,14510.7],[16515.5,14520.6],[16513.5,14530.2],[16511.3,14539.9],[16509.0,14549.7],[16506.8,14559.4],[16504.5,14569.1],[16502.3,14578.9],[16500.0,14588.6],[16497.8,14598.4],[16495.5,14608.1],[16493.3,14617.9],[16491.0,14627.6],[16488.8,14637.3],[16486.5,14647.1],[16484.3,14656.8],[16482.0,14666.6],[16479.8,14676.3],[16477.5,14686.1],[16475.3,14695.8],[16473.0,14705.2],[16469.9,14713.9],[16465.7,14722.1],[16460.5,14729.7],[16454.3,14736.5],[16447.3,14742.4],[16439.6,14747.4],[16431.2,14751.2],[16422.4,14754.0],[16413.4,14755.6],[16404.2,14755.9],[16395.0,14755.1],[16386.0,14753.0],[16377.3,14749.8],[16368.1,14745.9],[16358.9,14742.0],[16349.7,14738.1],[16340.5,14734.2],[16331.3,14730.3],[16322.1,14726.4],[16312.9,14722.4],[16303.7,14718.5],[16294.5,14714.6],[16285.3,14710.7],[16276.0,14706.8],[16266.6,14703.0],[16257.3,14699.4],[16247.9,14695.8],[16238.6,14692.2],[16229.2,14688.7],[16219.9,14685.1],[16210.6,14681.5],[16201.2,14677.9],[16191.9,14674.3],[16182.6,14670.7],[16173.2,14667.2],[16163.8,14663.5],[16154.2,14660.2],[16144.8,14657.0],[16135.3,14653.7],[16125.9,14650.5],[16116.4,14647.2],[16107.0,14643.9],[16097.5,14640.7],[16088.1,14637.4],[16078.6,14634.2],[16069.2,14630.9],[16059.7,14627.7],[16049.9,14624.5],[16039.9,14621.9],[16029.7,14619.9],[16019.4,14618.6],[16009.0,14618.0],[15998.6,14618.1],[15988.2,14618.9],[15978.0,14620.4],[15967.8,14622.5],[15957.8,14625.3],[15948.0,14628.8],[15938.4,14632.9],[15929.2,14637.6],[15920.4,14642.6],[15911.9,14647.3],[15903.3,14651.4],[15894.3,14654.8],[15885.2,14657.6],[15875.9,14659.6],[15866.4,14661.1],[15856.9,14661.8],[15847.3,14661.8],[15837.8,14661.2],[15828.3,14659.9],[15818.9,14657.8],[15809.8,14655.2],[15800.8,14651.8],[15792.1,14647.8],[15783.7,14643.2],[15775.7,14638.1],[15768.0,14632.3],[15760.8,14626.0],[15754.1,14619.2],[15747.9,14612.0],[15742.2,14604.3],[15737.0,14596.2],[15732.3,14587.6],[15727.3,14578.7],[15721.6,14570.0],[15715.4,14561.7],[15708.8,14553.8],[15701.6,14546.2],[15694.0,14539.1],[15686.1,14532.5],[15677.7,14526.4],[15669.0,14520.8],[15659.9,14515.8],[15650.6,14511.4],[15641.0,14507.5],[15631.1,14504.2],[15621.1,14501.4],[15611.0,14499.3],[15600.7,14497.9],[15590.4,14497.1],[15580.1,14496.9],[15569.9,14497.1],[15559.9,14497.5],[15549.9,14497.8],[15540.0,14498.2],[15530.1,14498.2],[15520.2,14498.2],[15510.6,14497.8],[15500.6,14497.1],[15491.0,14496.1],[15481.2,14494.7],[15471.6,14493.3],[15462.0,14491.2],[15452.3,14489.1],[15443.0,14486.4],[15433.4,14483.6],[15424.3,14480.5],[15415.0,14477.0],[15406.0,14473.4],[15397.0,14469.3],[15388.2,14465.2],[15379.5,14460.5],[15370.9,14455.7],[15362.7,14450.6],[15354.3,14445.2],[15346.4,14439.6],[15338.4,14433.6],[15330.9,14427.7],[15323.4,14421.2],[15315.9,14414.7],[15308.7,14407.9],[15301.4,14401.1],[15294.1,14394.3],[15286.8,14387.5],[15279.4,14380.6],[15272.1,14373.8],[15264.8,14367.0],[15257.5,14360.2],[15250.2,14353.4],[15242.6,14346.5],[15235.0,14340.0],[15227.4,14333.5],[15219.8,14326.9],[15212.2,14320.4],[15204.3,14313.8],[15196.1,14307.8],[15188.0,14301.9],[15179.9,14296.1],[15171.8,14290.2],[15163.6,14284.2],[15154.9,14278.8],[15146.3,14273.6],[15137.8,14268.4],[15129.2,14263.2],[15120.7,14258.0],[15113.0,14253.0],[15107.5,14246.9],[15103.8,14239.4],[15102.4,14231.3],[15103.3,14223.0],[15105.8,14212.7],[15105.7,14201.0],[15102.3,14189.9],[15095.9,14180.1],[15087.1,14172.6],[15078.0,14167.4],[15069.3,14162.6],[15060.5,14157.7],[15051.8,14152.9],[15043.0,14148.1],[15034.3,14143.2],[15025.5,14138.4],[15016.3,14133.4],[15005.3,14130.0],[14993.6,14129.8],[14982.3,14132.9],[14972.4,14139.0],[14965.1,14146.6],[14958.5,14151.7],[14950.8,14154.8],[14942.6,14155.6],[14934.4,14154.0],[14926.4,14150.1],[14917.7,14145.3],[14908.9,14140.4],[14900.2,14135.6],[14891.4,14130.7],[14882.7,14125.9],[14874.1,14121.1],[14865.6,14116.0],[14857.4,14110.8],[14849.3,14105.1],[14841.7,14099.3],[14834.0,14093.1],[14826.8,14086.6],[14819.7,14079.9],[14813.0,14072.7],[14806.5,14065.5],[14800.3,14057.8],[14794.5,14050.2],[14788.9,14042.1],[14783.7,14033.8],[14778.7,14025.5],[14774.2,14016.7],[14770.0,14008.0],[14766.1,13998.9],[14762.7,13990.0],[14759.5,13980.6],[14756.8,13971.3],[14754.2,13961.9],[14752.4,13952.3],[14750.6,13942.7],[14749.4,13932.9],[14748.6,13923.4],[14748.0,13913.5],[14748.0,13903.9],[14748.6,13894.3],[14749.8,13884.8],[14751.7,13875.4],[14754.1,13866.1],[14757.2,13857.0],[14760.8,13848.1],[14765.0,13839.5],[14769.8,13831.2],[14775.2,13823.2],[14781.1,13815.6],[14787.4,13808.4],[14794.2,13801.6],[14801.5,13795.3],[14809.1,13789.5],[14817.1,13784.3],[14825.5,13779.5],[14834.1,13775.3],[14843.1,13771.5],[14852.4,13767.9],[14861.7,13764.3],[14871.0,13760.6],[14880.3,13757.0],[14889.6,13753.4],[14899.0,13749.7],[14908.3,13746.1],[14917.7,13742.2],[14927.1,13737.7],[14936.2,13732.8],[14945.0,13727.4],[14953.4,13721.4],[14961.5,13715.0],[14969.2,13708.1],[14976.6,13700.8],[14983.5,13693.2],[14990.0,13685.1],[14995.9,13676.7],[15001.4,13667.9],[15006.4,13658.9],[15011.0,13649.6],[15014.9,13640.0],[15018.3,13630.3],[15021.1,13620.4],[15023.4,13610.2],[15025.1,13600.0],[15026.3,13589.8],[15026.8,13579.5],[15026.7,13569.1],[15026.0,13558.8],[15024.8,13548.5],[15023.2,13538.5],[15021.4,13528.7],[15019.7,13518.8],[15018.0,13509.0],[15016.2,13499.1],[15014.5,13489.3],[15012.8,13479.4],[15011.3,13469.8],[15010.1,13459.9],[15008.8,13450.0],[15007.5,13440.0],[15006.3,13430.1],[15005.0,13420.2],[15003.8,13410.4],[15003.0,13400.6],[15002.2,13390.6],[15001.3,13380.7],[15000.5,13370.7],[14999.7,13360.7],[14998.9,13350.8],[14998.8,13342.1],[15001.2,13334.5],[15006.0,13328.1],[15012.5,13323.6],[15020.2,13321.4],[15028.2,13321.9],[15035.4,13325.1],[15041.1,13330.5],[15044.8,13337.4],[15047.1,13346.5],[15049.5,13356.2],[15052.1,13365.9],[15054.8,13375.5],[15057.5,13385.2],[15060.2,13394.8],[15062.9,13404.4],[15065.6,13414.0],[15068.3,13423.7],[15071.0,13433.3],[15073.7,13442.9],[15076.4,13452.6],[15079.1,13462.2],[15081.8,13471.8],[15084.5,13481.4],[15087.2,13491.1],[15089.9,13500.7],[15092.6,13510.3],[15095.3,13520.0],[15098.0,13529.6],[15100.7,13539.3],[15104.0,13549.3],[15107.5,13558.7],[15111.0,13568.0],[15114.5,13577.4],[15117.9,13586.8],[15121.4,13596.2],[15124.9,13605.5],[15128.4,13614.9],[15131.8,13624.3],[15135.3,13633.7],[15138.8,13643.0],[15142.3,13652.4],[15145.7,13661.8],[15149.2,13671.2],[15152.7,13680.6],[15156.1,13689.9],[15159.6,13699.3],[15163.1,13708.7],[15166.6,13718.1],[15170.0,13727.4],[15173.5,13736.9],[15177.7,13746.6],[15181.9,13755.6],[15186.1,13764.7],[15190.3,13773.8],[15194.6,13782.8],[15198.8,13791.9],[15203.0,13801.0],[15207.2,13810.0],[15211.5,13819.1],[15215.7,13828.2],[15219.9,13837.2],[15224.1,13846.3],[15228.4,13855.3],[15232.6,13864.4],[15236.8,13873.5],[15241.0,13882.5],[15245.3,13891.6],[15249.5,13900.7],[15253.8,13909.7],[15258.3,13918.6],[15262.8,13927.6],[15267.9,13936.8],[15273.7,13945.6],[15280.2,13953.8],[15287.1,13961.7],[15294.6,13969.0],[15302.7,13975.6],[15311.3,13981.6],[15320.3,13986.9],[15329.8,13991.5],[15339.5,13995.3],[15349.5,13998.4],[15359.7,14000.6],[15370.1,14002.1],[15380.6,14002.6],[15391.0,14002.3],[15401.4,14001.3],[15411.7,13999.4],[15421.8,13996.7],[15431.5,13993.5],[15441.0,13990.3],[15450.4,13987.1],[15459.9,13983.9],[15469.4,13980.7],[15478.9,13977.5],[15488.3,13974.3],[15498.1,13971.0],[15508.1,13965.7],[15516.7,13958.1],[15523.1,13948.6],[15526.9,13938.7],[15530.8,13931.0],[15536.4,13924.6],[15543.4,13919.8],[15551.9,13916.5],[15561.3,13913.3],[15570.8,13910.1],[15580.3,13906.9],[15589.7,13903.7],[15599.2,13900.5],[15608.7,13897.3],[15618.2,13894.1],[15627.6,13890.9],[15637.1,13887.7],[15646.6,13884.5],[15656.1,13881.3],[15665.5,13878.1],[15675.0,13874.9],[15684.5,13871.7],[15693.9,13868.5],[15703.4,13865.3],[15712.9,13862.1],[15722.4,13858.9],[15731.8,13855.7],[15741.3,13852.5],[15750.8,13849.3],[15760.3,13846.1],[15769.7,13842.9],[15779.2,13839.7],[15788.7,13836.5],[15798.2,13833.3],[15807.6,13830.1],[15817.1,13826.9],[15826.6,13823.7],[15836.0,13820.4],[15845.5,13817.2],[15855.0,13814.0],[15864.5,13810.8],[15873.9,13807.6],[15883.4,13804.4],[15892.9,13801.2],[15902.4,13798.0],[15911.8,13794.8],[15921.3,13791.6],[15930.8,13788.4],[15940.3,13785.2],[15949.7,13782.0],[15959.2,13778.8],[15968.5,13775.8],[15978.1,13772.9],[15987.7,13770.0],[15997.2,13767.2],[16006.8,13764.3],[16016.1,13762.0],[16025.9,13759.8],[16035.6,13757.6],[16045.4,13755.4],[16054.9,13753.2],[16064.6,13751.8],[16074.5,13750.3],[16084.4,13748.8],[16094.3,13747.2],[16104.0,13745.9],[16113.9,13744.7],[16123.8,13743.6],[16133.8,13742.4],[16143.7,13741.3],[16153.5,13740.2],[16163.4,13739.4],[16173.3,13738.6],[16182.9,13738.3],[16192.9,13738.1],[16202.8,13738.0],[16212.5,13738.5],[16222.5,13739.1],[16232.2,13739.8],[16241.9,13741.1],[16251.9,13742.3],[16261.4,13743.8],[16271.1,13745.8],[16280.9,13747.8],[16290.2,13750.1],[16299.8,13752.8],[16309.3,13755.4],[16318.5,13758.6],[16328.0,13761.9],[16337.1,13765.3],[16346.1,13769.2],[16355.3,13773.2],[16364.0,13777.3],[16372.8,13781.9],[16381.6,13786.5],[16390.0,13791.3],[16398.5,13796.6],[16406.8,13801.7],[16414.8,13807.3],[16422.9,13813.2],[16430.8,13818.9],[16438.4,13825.2],[16446.1,13831.6],[16453.3,13837.9],[16460.5,13844.8],[16467.7,13851.7],[16474.3,13858.6],[16481.1,13866.0],[16487.7,13873.3],[16493.7,13880.9],[16499.9,13888.8],[16505.9,13896.5],[16511.4,13904.6],[16517.0,13912.9],[16522.2,13921.0],[16527.2,13929.6],[16532.2,13938.2],[16536.7,13946.7],[16541.1,13955.7],[16545.4,13964.5],[16549.1,13973.6],[16552.9,13982.8],[16556.4,13991.8],[16559.5,14001.2],[16562.6,14010.7],[16565.3,14019.9],[16567.8,14029.6],[16570.2,14039.2],[16572.1,14048.7],[16573.8,14058.5],[16575.5,14068.2],[16576.6,14077.9],[16577.7,14087.9],[16578.5,14097.5],[16578.9,14107.4],[16579.2,14117.4],[16579.3,14127.0],[16578.9,14136.9],[16578.6,14146.8],[16577.7,14156.5],[16576.7,14166.4],[16575.6,14176.8]],[[16587.9,14177.6],[16586.3,14187.9],[16584.8,14197.7],[16583.2,14207.6],[16581.6,14217.5],[16580.1,14227.4],[16578.5,14237.3],[16576.9,14247.1],[16575.4,14257.0],[16573.8,14266.9],[16572.2,14276.8],[16570.7,14286.6],[16569.1,14296.5],[16567.6,14306.4],[16566.0,14316.3],[16564.4,14326.1],[16562.9,14336.0],[16561.3,14345.9],[16559.7,14355.9],[16557.8,14365.8],[16555.9,14375.6],[16553.9,14385.4],[16552.0,14395.2],[16550.1,14405.1],[16548.2,14414.9],[16546.3,14424.7],[16544.4,14434.5],[16542.5,14444.3],[16540.6,14454.1],[16538.7,14464.0],[16536.8,14473.8],[16534.9,14483.6],[16533.0,14493.4],[16531.0,14503.2],[16529.1,14513.0],[16527.2,14522.9],[16525.2,14532.8],[16523.0,14542.6],[16520.7,14552.4],[16518.5,14562.1],[16516.2,14571.8],[16514.0,14581.6],[16511.7,14591.3],[16509.5,14601.1],[16507.2,14610.8],[16505.0,14620.6],[16502.7,14630.3],[16500.5,14640.0],[16498.2,14649.8],[16496.0,14659.5],[16493.7,14669.3],[16491.5,14679.0],[16489.2,14688.8],[16487.0,14698.5],[16484.5,14708.5],[16480.9,14718.7],[16476.0,14728.3],[16469.9,14737.1],[16462.7,14745.1],[16454.4,14752.1],[16445.3,14757.9],[16435.5,14762.4],[16425.3,14765.6],[16414.6,14767.5],[16403.9,14767.9],[16393.1,14766.9],[16382.6,14764.5],[16372.7,14760.9],[16363.4,14756.9],[16354.2,14753.0],[16345.0,14749.1],[16335.8,14745.2],[16326.6,14741.3],[16317.4,14737.4],[16308.2,14733.5],[16299.0,14729.6],[16289.8,14725.7],[16280.6,14721.8],[16271.4,14717.9],[16262.3,14714.2],[16253.0,14710.6],[16243.6,14707.0],[16234.3,14703.4],[16224.9,14699.9],[16215.6,14696.3],[16206.3,14692.7],[16196.9,14689.1],[16187.6,14685.5],[16178.3,14681.9],[16168.9,14678.4],[16159.7,14674.8],[16150.3,14671.6],[16140.9,14668.3],[16131.4,14665.1],[16122.0,14661.8],[16112.5,14658.5],[16103.1,14655.3],[16093.6,14652.0],[16084.2,14648.8],[16074.7,14645.5],[16065.2,14642.3],[16055.8,14639.0],[16046.5,14636.0],[16037.2,14633.6],[16027.8,14631.7],[16018.3,14630.5],[16008.7,14630.0],[15999.1,14630.1],[15989.5,14630.8],[15980.0,14632.2],[15970.6,14634.2],[15961.4,14636.8],[15952.4,14639.9],[15943.5,14643.7],[15935.0,14648.1],[15926.4,14653.0],[15917.4,14658.0],[15908.0,14662.4],[15898.2,14666.2],[15888.2,14669.2],[15878.1,14671.4],[15867.7,14673.0],[15857.3,14673.8],[15846.9,14673.8],[15836.5,14673.1],[15826.2,14671.7],[15816.0,14669.5],[15806.0,14666.5],[15796.2,14662.9],[15786.7,14658.6],[15777.6,14653.6],[15768.8,14647.9],[15760.5,14641.6],[15752.6,14634.8],[15745.3,14627.4],[15738.5,14619.5],[15732.3,14611.1],[15726.7,14602.3],[15721.8,14593.4],[15717.0,14584.9],[15711.7,14576.8],[15706.0,14569.1],[15699.8,14561.7],[15693.2,14554.7],[15686.2,14548.2],[15678.7,14542.0],[15671.0,14536.3],[15662.8,14531.1],[15654.4,14526.5],[15645.7,14522.3],[15636.8,14518.7],[15627.7,14515.7],[15618.4,14513.1],[15609.0,14511.1],[15599.4,14509.8],[15589.8,14509.1],[15580.1,14508.9],[15570.3,14509.1],[15560.3,14509.5],[15550.3,14509.8],[15540.3,14510.2],[15530.1,14510.2],[15520.1,14510.2],[15509.7,14509.8],[15499.7,14509.0],[15489.4,14508.0],[15479.5,14506.6],[15469.3,14505.1],[15459.4,14502.9],[15449.5,14500.7],[15439.6,14497.9],[15430.0,14495.1],[15420.1,14491.8],[15410.8,14488.3],[15401.2,14484.4],[15392.0,14480.2],[15382.7,14475.9],[15373.8,14471.0],[15364.9,14466.1],[15356.2,14460.7],[15347.7,14455.2],[15339.2,14449.2],[15331.2,14443.2],[15323.1,14436.8],[15315.5,14430.2],[15307.9,14423.6],[15300.5,14416.7],[15293.2,14409.9],[15285.9,14403.1],[15278.6,14396.2],[15271.3,14389.4],[15263.9,14382.6],[15256.6,14375.8],[15249.3,14369.0],[15242.0,14362.1],[15234.7,14355.6],[15227.2,14349.1],[15219.6,14342.6],[15212.0,14336.0],[15204.4,14329.5],[15197.0,14323.3],[15189.1,14317.5],[15181.0,14311.6],[15172.9,14305.8],[15164.8,14299.9],[15156.9,14294.1],[15148.6,14289.0],[15140.1,14283.8],[15131.5,14278.6],[15123.0,14273.4],[15114.5,14268.2],[15105.4,14262.2],[15097.5,14253.6],[15092.4,14243.2],[15090.4,14231.7],[15091.6,14220.2],[15093.9,14211.1],[15093.8,14202.9],[15091.4,14195.0],[15086.9,14188.0],[15080.5,14182.6],[15072.2,14177.9],[15063.4,14173.1],[15054.7,14168.2],[15045.9,14163.4],[15037.2,14158.5],[15028.5,14153.7],[15019.7,14148.9],[15011.3,14144.3],[15003.4,14141.8],[14995.1,14141.7],[14987.1,14143.9],[14980.1,14148.2],[14973.6,14155.0],[14964.5,14162.1],[14953.6,14166.4],[14942.0,14167.5],[14930.6,14165.4],[14920.6,14160.6],[14911.9,14155.8],[14903.1,14150.9],[14894.4,14146.1],[14885.6,14141.2],[14876.9,14136.4],[14868.0,14131.4],[14859.4,14126.2],[14850.6,14120.7],[14842.4,14114.9],[14834.1,14108.6],[14826.2,14102.3],[14818.6,14095.4],[14811.2,14088.4],[14804.2,14080.9],[14797.3,14073.2],[14791.0,14065.4],[14784.7,14057.1],[14778.9,14048.8],[14773.4,14040.0],[14768.2,14031.3],[14763.6,14022.2],[14759.0,14012.9],[14755.1,14003.6],[14751.3,13993.9],[14748.1,13984.4],[14745.2,13974.4],[14742.6,13964.6],[14740.6,13954.6],[14738.8,13944.4],[14737.5,13934.4],[14736.6,13924.0],[14736.1,13913.9],[14736.0,13903.6],[14736.7,13893.2],[14738.0,13882.9],[14740.0,13872.7],[14742.6,13862.6],[14745.9,13852.8],[14749.9,13843.2],[14754.5,13833.8],[14759.6,13824.8],[14765.4,13816.2],[14771.8,13808.0],[14778.7,13800.2],[14786.0,13792.9],[14793.9,13786.1],[14802.2,13779.8],[14810.8,13774.0],[14819.9,13768.9],[14829.2,13764.3],[14838.7,13760.4],[14848.0,13756.7],[14857.3,13753.1],[14866.6,13749.5],[14876.0,13745.8],[14885.3,13742.2],[14894.6,13738.6],[14903.9,13734.9],[14912.9,13731.1],[14921.6,13727.0],[14930.1,13722.4],[14938.4,13717.4],[14946.2,13711.8],[14953.8,13705.8],[14961.0,13699.4],[14967.8,13692.6],[14974.4,13685.4],[14980.4,13677.9],[14986.0,13670.0],[14991.1,13661.8],[14995.8,13653.4],[15000.0,13644.7],[15003.7,13635.8],[15006.8,13626.6],[15009.5,13617.3],[15011.6,13608.0],[15013.2,13598.4],[15014.3,13588.8],[15014.8,13579.1],[15014.7,13569.5],[15014.1,13559.9],[15013.0,13550.3],[15011.4,13540.6],[15009.6,13530.7],[15007.9,13520.9],[15006.2,13511.0],[15004.4,13501.2],[15002.7,13491.3],[15000.9,13481.5],[14999.4,13471.3],[14998.2,13461.4],[14996.9,13451.5],[14995.6,13441.6],[14994.3,13431.7],[14993.1,13421.7],[14991.8,13411.6],[14991.0,13401.6],[14990.2,13391.6],[14989.4,13381.6],[14988.6,13371.7],[14987.8,13361.7],[14986.9,13351.7],[14986.9,13340.4],[14990.5,13329.1],[14997.6,13319.5],[15007.4,13312.7],[15018.9,13309.5],[15030.8,13310.2],[15042.0,13314.5],[15051.3,13322.2],[15057.5,13332.6],[15060.8,13342.7],[15063.7,13352.3],[15066.6,13361.8],[15069.3,13371.5],[15072.0,13381.1],[15074.7,13390.7],[15077.3,13400.4],[15080.0,13410.0],[15082.7,13419.6],[15085.4,13429.3],[15088.1,13438.9],[15090.8,13448.5],[15093.5,13458.1],[15096.2,13467.8],[15098.9,13477.4],[15101.6,13487.0],[15104.3,13496.7],[15107.0,13506.3],[15109.7,13515.9],[15112.4,13525.5],[15115.1,13535.1],[15118.1,13544.1],[15121.6,13553.4],[15125.1,13562.8],[15128.5,13572.2],[15132.0,13581.6],[15135.5,13591.0],[15139.0,13600.3],[15142.4,13609.7],[15145.9,13619.1],[15149.4,13628.5],[15152.8,13637.8],[15156.3,13647.2],[15159.8,13656.6],[15163.3,13666.0],[15166.7,13675.4],[15170.2,13684.7],[15173.7,13694.1],[15177.2,13703.5],[15180.6,13712.9],[15184.1,13722.2],[15187.6,13731.6],[15191.3,13740.2],[15195.5,13749.3],[15199.7,13758.4],[15203.9,13767.4],[15208.2,13776.5],[15212.4,13785.6],[15216.6,13794.6],[15220.8,13803.7],[15225.1,13812.8],[15229.3,13821.8],[15233.5,13830.9],[15237.7,13839.9],[15242.0,13849.0],[15246.2,13858.1],[15250.4,13867.1],[15254.6,13876.2],[15258.9,13885.3],[15263.1,13894.3],[15267.2,13903.4],[15271.2,13912.6],[15275.1,13921.8],[15279.2,13930.3],[15284.1,13938.4],[15289.5,13946.2],[15295.8,13953.4],[15302.6,13960.0],[15310.0,13966.1],[15317.8,13971.5],[15326.0,13976.4],[15334.5,13980.5],[15343.4,13984.0],[15352.5,13986.8],[15361.8,13988.8],[15371.3,13990.1],[15380.8,13990.6],[15390.3,13990.4],[15399.8,13989.4],[15409.1,13987.7],[15418.3,13985.2],[15427.7,13982.2],[15437.1,13978.9],[15446.6,13975.7],[15456.1,13972.5],[15465.6,13969.3],[15475.0,13966.1],[15484.5,13962.9],[15493.7,13959.8],[15501.3,13955.8],[15507.6,13950.2],[15512.4,13943.1],[15515.7,13934.4],[15520.9,13924.3],[15528.4,13915.7],[15537.9,13909.2],[15548.0,13905.2],[15557.5,13902.0],[15566.9,13898.8],[15576.4,13895.6],[15585.9,13892.3],[15595.4,13889.1],[15604.8,13885.9],[15614.3,13882.7],[15623.8,13879.5],[15633.3,13876.3],[15642.7,13873.1],[15652.2,13869.9],[15661.7,13866.7],[15671.2,13863.5],[15680.6,13860.3],[15690.1,13857.1],[15699.6,13853.9],[15709.0,13850.7],[15718.5,13847.5],[15728.0,13844.3],[15737.5,13841.1],[15746.9,13837.9],[15756.4,13834.7],[15765.9,13831.5],[15775.4,13828.3],[15784.8,13825.1],[15794.3,13821.9],[15803.8,13818.7],[15813.3,13815.5],[15822.7,13812.3],[15832.2,13809.1],[15841.7,13805.9],[15851.1,13802.7],[15860.6,13799.5],[15870.1,13796.3],[15879.6,13793.1],[15889.0,13789.9],[15898.5,13786.7],[15908.0,13783.5],[15917.5,13780.3],[15926.9,13777.1],[15936.4,13773.9],[15945.9,13770.7],[15955.4,13767.4],[15965.0,13764.3],[15974.6,13761.4],[15984.2,13758.5],[15993.8,13755.7],[16003.4,13752.8],[16013.5,13750.3],[16023.2,13748.1],[16033.0,13745.9],[16042.7,13743.7],[16052.7,13741.5],[16062.8,13739.9],[16072.7,13738.4],[16082.6,13736.9],[16092.5,13735.4],[16102.5,13734.0],[16112.5,13732.8],[16122.4,13731.7],[16132.4,13730.5],[16142.3,13729.3],[16152.4,13728.3],[16162.4,13727.5],[16172.4,13726.6],[16182.8,13726.3],[16192.8,13726.1],[16202.9,13726.0],[16213.2,13726.5],[16223.2,13727.1],[16233.4,13727.8],[16243.5,13729.2],[16253.4,13730.4],[16263.6,13732.1],[16273.5,13734.1],[16283.4,13736.1],[16293.4,13738.6],[16303.0,13741.2],[16312.8,13743.9],[16322.5,13747.3],[16332.0,13750.6],[16341.6,13754.2],[16350.9,13758.2],[16360.1,13762.2],[16369.5,13766.6],[16378.4,13771.3],[16387.3,13775.9],[16396.2,13781.1],[16404.8,13786.3],[16413.4,13791.7],[16421.8,13797.6],[16429.9,13803.4],[16438.2,13809.5],[16446.0,13816.0],[16453.7,13822.3],[16461.5,13829.2],[16468.8,13836.1],[16476.1,13843.1],[16483.2,13850.6],[16489.9,13858.0],[16496.8,13865.5],[16503.2,13873.5],[16509.4,13881.3],[16515.6,13889.5],[16521.3,13897.9],[16527.0,13906.1],[16532.5,13914.9],[16537.6,13923.6],[16542.7,13932.3],[16547.4,13941.4],[16551.8,13950.4],[16556.3,13959.6],[16560.2,13969.0],[16564.0,13978.3],[16567.8,13987.9],[16570.9,13997.5],[16574.0,14007.0],[16577.0,14017.0],[16579.4,14026.7],[16581.9,14036.5],[16583.9,14046.6],[16585.6,14056.4],[16587.4,14066.5],[16588.5,14076.6],[16589.6,14086.6],[16590.5,14096.9],[16590.9,14107.0],[16591.2,14116.9],[16591.3,14127.4],[16590.9,14137.4],[16590.6,14147.5],[16589.7,14157.7],[16588.6,14167.7],[16587.6,14177.2]]],"EIS":[[[15606.9,14365.6],[15612.6,14368.1],[15617.8,14371.3],[15622.5,14375.2],[15626.7,14379.7],[15630.2,14384.8],[15633.0,14390.3],[15635.0,14396.1],[15636.2,14402.1],[15636.6,14408.2],[15636.1,14414.3],[15634.8,14420.4],[15632.7,14426.1],[15629.8,14431.6],[15626.2,14436.5],[15622.0,14441.0],[15617.2,14444.8],[15612.0,14448.0],[15606.3,14450.4],[15600.4,14452.0],[15594.3,14452.8],[15588.1,14452.8],[15582.1,14451.9],[15576.2,14450.2],[15313.1,14354.4],[15307.4,14351.9],[15302.2,14348.7],[15297.5,14344.8],[15293.3,14340.3],[15289.8,14335.2],[15287.0,14329.7],[15285.0,14323.9],[15283.8,14317.9],[15283.4,14311.8],[15283.9,14305.7],[15285.2,14299.6],[15287.3,14293.9],[15290.2,14288.4],[15293.8,14283.5],[15298.0,14279.0],[15302.8,14275.2],[15308.0,14272.0],[15313.7,14269.6],[15319.6,14268.0],[15325.7,14267.2],[15331.9,14267.2],[15337.9,14268.1],[15343.8,14269.8]],[[15603.5,14375.0],[15607.9,14376.9],[15612.0,14379.4],[15615.6,14382.5],[15618.9,14386.0],[15621.6,14389.9],[15623.8,14394.2],[15625.3,14398.7],[15626.3,14403.4],[15626.6,14408.1],[15626.2,14412.9],[15625.2,14417.6],[15623.6,14422.1],[15621.3,14426.3],[15618.5,14430.2],[15615.3,14433.6],[15611.5,14436.6],[15607.4,14439.1],[15603.0,14440.9],[15598.4,14442.2],[15593.7,14442.8],[15588.9,14442.8],[15584.2,14442.1],[15579.6,14440.8],[15316.5,14345.0],[15312.1,14343.1],[15308.0,14340.6],[15304.4,14337.5],[15301.1,14334.0],[15298.4,14330.1],[15296.2,14325.8],[15294.7,14321.3],[15293.7,14316.6],[15293.4,14311.9],[15293.8,14307.1],[15294.8,14302.4],[15296.4,14297.9],[15298.7,14293.7],[15301.5,14289.8],[15304.7,14286.4],[15308.5,14283.4],[15312.6,14280.9],[15317.0,14279.1],[15321.6,14277.8],[15326.3,14277.2],[15331.1,14277.2],[15335.8,14277.9],[15340.4,14279.2]]],"KP":{"1":[15321.0,14011.7],"2":[15493.6,13931.3],"3":[16079.2,13715.1],"4":[16364.3,13740.0],"5":[16461.8,14773.7],"6":[15987.9,14653.2],"7":[15840.2,14695.5],"8":[15695.9,14592.9],"9":[15417.9,14514.4],"10":[15068.4,14232.4],"11":[14725.4,13985.5],"12":[14936.3,13691.7],"13":[15016.6,13287.6]},"NAMES":[["A",[15101.0,13604.0]],["A",[15115.0,13641.0]],["A",[15129.0,13679.0]],["A",[15143.0,13716.0]],["A",[15158.0,13755.0]],["A",[15175.0,13792.0]],["A",[15192.0,13828.0]],["B",[15120.0,13660.0]],["E",[15143.0,13555.0]],["E",[15156.0,13590.0]],["E",[15169.0,13625.0]],["E",[15182.0,13660.0]],["E",[15195.0,13696.0]],["E",[15208.0,13730.0]],["E",[15223.0,13762.0]],["E",[15239.0,13796.0]],["F",[15086.0,13366.0]],["F",[15096.0,13402.0]],["F",[15106.0,13438.0]],["F",[15116.0,13474.0]],["G",[15214.0,13398.0]],["G",[15222.0,13427.0]],["H",[15244.0,13338.0]],["I",[15090.0,13511.0]],["J",[15492.0,13910.0]],["K",[15118.0,14170.0]],["I",[16465.0,14717.0]],["I",[15867.0,13804.0]],["P2",[15128.0,13726.0]],["P1",[15097.0,13744.0]],["P5",[15058.0,13545.0]],["P6",[15168.0,13922.0]],["D",[15181.0,13961.0]],["P3",[15017.0,13861.0]],["P4",[15227.0,14109.0]],["T",[15277.0,13871.0]],["Q",[15831.0,14046.0]],["O",[14900.0,13600.0]],["I",[15012.0,13644.0]],["T2",[15985.0,13796.0]]],"STICH":[[14850.2,13581.9],[14795.3,13561.9],[14781.3,13556.7],[14960.8,13064.8],[15002.9,12969.2]],"RENN":[[14974.9,13069.9],[16853.6,13755.7],[16425.0,14930.0],[14546.3,14244.2]]}''')
w('<!-- ST-44 Rennstrecke mit ihren Bauten (Gebäudeführer ST-44), 1 Einheit = 1 m (Entwurf) -->')
w(f'<path d="{poly_d(np.array(_RG["RENN"]))}" fill="none" stroke="{P["kontur"]}" stroke-width="{6 * LS:.0f}" stroke-dasharray="{30 * LS:.0f} {15 * LS:.0f}"/><!-- ST-44 Geländegrenze mit Zaun, ca. {area(np.array(_RG["RENN"])) / 1e6:.2f} km² (Entwurf) -->')
for _f, _k, _o, _sw, _da, _p in _RG["G"][:_RG["NA"]]: _GG(np.array(_p), _f, _k, _o, _sw, _da)
strasse(np.array(_RG["STICH"]), 6, P["weg"], kommentar="ST-44 Stichstraße von der Zufahrt an der Geländegrenze entlang zur Vorfahrt des Hotels, 6 m, ca. 0,7 km (Entwurf)")
# Auslaufzonen (Entwurf): RO = VR Leitplankenlinien rechts/links (Grünstreifen bis dorthin), G Kiesbetten, LANES Boxenein- und -ausfahrt, L Linien, KB Randsteine
_RO = json.loads(r'''{"VR":[[[16571.0,14176.1],[16570.3,14180.3],[16569.5,14185.2],[16568.8,14190.1],[16568.0,14195.1],[16567.2,14200.0],[16566.4,14205.0],[16565.6,14209.9],[16564.8,14214.8],[16564.1,14219.8],[16563.3,14224.7],[16562.5,14229.7],[16561.7,14234.6],[16560.9,14239.5],[16560.1,14244.5],[16559.4,14249.4],[16558.6,14254.3],[16557.8,14259.3],[16557.0,14264.2],[16556.2,14269.2],[16555.5,14274.1],[16554.7,14279.0],[16553.9,14284.0],[16553.1,14288.9],[16552.3,14293.9],[16551.5,14298.8],[16550.8,14303.7],[16550.0,14308.7],[16549.2,14313.6],[16548.4,14318.5],[16547.6,14323.5],[16546.8,14328.4],[16546.1,14333.4],[16545.3,14338.3],[16544.5,14343.2],[16543.7,14348.2],[16542.9,14352.9],[16542.0,14357.6],[16541.1,14362.6],[16540.1,14367.5],[16539.2,14372.4],[16538.2,14377.3],[16537.3,14382.2],[16536.3,14387.1],[16535.3,14392.0],[16534.4,14396.9],[16533.4,14401.8],[16532.5,14406.7],[16531.5,14411.6],[16530.6,14416.5],[16529.6,14421.4],[16528.7,14426.4],[16527.7,14431.3],[16526.8,14436.2],[16525.8,14441.1],[16524.9,14446.0],[16523.9,14450.9],[16522.9,14455.8],[16522.0,14460.7],[16521.0,14465.6],[16520.1,14470.5],[16519.1,14475.4],[16518.2,14480.3],[16517.6,14485.3],[16516.7,14490.2],[16515.7,14495.1],[16514.8,14500.1],[16513.8,14505.0],[16512.4,14509.8],[16511.9,14514.8],[16510.9,14519.7],[16510.0,14524.5],[16509.0,14529.3],[16507.9,14534.0],[16506.4,14538.8],[16505.7,14543.7],[16504.6,14548.6],[16503.4,14553.5],[16502.3,14558.4],[16501.2,14563.2],[16500.1,14568.1],[16499.3,14573.1],[16498.6,14578.0],[16497.5,14582.9],[16496.3,14587.8],[16494.8,14592.6],[16493.3,14597.3],[16492.2,14602.2],[16491.1,14607.1],[16489.7,14611.9],[16488.3,14616.7],[16487.1,14621.6],[16486.0,14626.4],[16485.3,14631.4],[16484.8,14636.4],[16483.6,14641.3],[16482.4,14646.1],[16480.9,14650.9],[16479.8,14655.8],[16479.1,14660.8],[16478.7,14665.8],[16477.6,14670.7],[16476.1,14675.5],[16474.6,14680.2],[16472.7,14684.9],[16471.5,14689.8],[16470.4,14694.7],[16469.3,14699.4],[16468.2,14703.8],[16467.3,14708.1],[16466.1,14712.3],[16464.6,14716.4],[16463.2,14720.6],[16460.5,14724.1],[16457.8,14727.6],[16455.0,14730.9],[16452.3,14734.3],[16449.0,14737.3],[16445.8,14740.3],[16441.7,14742.1],[16437.1,14743.0],[16432.6,14743.3],[16428.2,14743.6],[16424.1,14744.0],[16420.1,14744.5],[16416.2,14745.2],[16412.3,14745.9],[16408.4,14746.6],[16404.4,14747.0],[16400.4,14747.4],[16396.2,14747.4],[16392.1,14747.2],[16388.0,14746.6],[16383.8,14745.8],[16379.4,14744.5],[16374.8,14742.9],[16370.1,14741.2],[16365.5,14739.3],[16360.8,14737.4],[16356.2,14735.4],[16351.6,14733.5],[16347.0,14731.5],[16342.4,14729.6],[16337.8,14727.6],[16333.2,14725.7],[16328.6,14723.7],[16324.0,14721.8],[16319.4,14719.8],[16314.8,14717.8],[16310.2,14715.9],[16305.6,14713.9],[16301.0,14712.0],[16296.4,14710.0],[16291.8,14708.1],[16287.2,14706.1],[16282.6,14704.2],[16278.0,14702.2],[16273.2,14700.2],[16268.4,14698.3],[16263.7,14696.5],[16259.0,14694.7],[16254.4,14692.9],[16249.7,14691.2],[16245.0,14689.4],[16240.4,14687.6],[16235.7,14685.8],[16231.0,14684.0],[16226.4,14682.2],[16221.7,14680.4],[16217.0,14678.6],[16212.4,14676.8],[16207.7,14675.0],[16203.0,14673.2],[16198.4,14671.4],[16193.7,14669.7],[16189.0,14667.9],[16184.4,14666.1],[16179.7,14664.3],[16174.9,14662.9],[16170.1,14661.4],[16165.3,14659.6],[16160.4,14657.9],[16155.6,14656.2],[16151.0,14654.2],[16146.3,14652.6],[16141.4,14651.4],[16136.7,14649.7],[16132.0,14648.1],[16127.3,14646.5],[16122.7,14644.5],[16117.9,14642.8],[16113.1,14641.6],[16108.3,14640.0],[16103.6,14638.3],[16098.9,14636.7],[16094.3,14634.7],[16089.6,14633.1],[16084.7,14631.8],[16080.0,14630.2],[16075.5,14627.8],[16070.9,14625.8],[16066.3,14623.8],[16061.6,14622.2],[16056.5,14620.9],[16051.3,14619.7],[16046.4,14617.5],[16041.2,14616.2],[16036.0,14614.7],[16030.6,14613.8],[16025.2,14613.9],[16019.8,14614.0],[16014.5,14612.9],[16009.1,14612.6],[16003.7,14612.6],[15998.4,14612.7],[15993.0,14613.5],[15987.8,14614.7],[15982.3,14614.2],[15977.0,14614.6],[15971.6,14615.6],[15966.4,14616.9],[15961.1,14617.8],[15956.1,14619.8],[15950.2,14619.5],[15945.0,14621.1],[15940.1,14623.5],[15935.4,14626.5],[15930.8,14629.2],[15926.5,14632.8],[15921.8,14635.1],[15917.5,14637.6],[15913.3,14640.0],[15909.7,14642.9],[15905.9,14645.6],[15901.6,14647.5],[15897.2,14648.9],[15892.9,14650.4],[15888.4,14651.8],[15884.0,14653.1],[15879.6,14654.6],[15875.0,14655.1],[15870.3,14655.1],[15865.7,14655.3],[15861.2,14655.7],[15856.6,14656.0],[15852.1,14656.5],[15847.5,14656.8],[15842.9,14656.2],[15838.4,14654.8],[15834.0,14653.3],[15829.8,14651.6],[15825.6,14649.7],[15821.4,14648.3],[15817.0,14647.3],[15812.7,14646.3],[15808.4,14645.2],[15804.0,14644.1],[15799.6,14642.8],[15795.3,14641.4],[15791.1,14639.8],[15786.8,14638.0],[15783.2,14635.2],[15780.2,14631.6],[15777.9,14627.1],[15776.5,14621.9],[15776.0,14615.9],[15775.8,14610.1],[15775.9,14604.3],[15776.4,14598.7],[15777.1,14593.1],[15777.5,14588.3],[15777.5,14584.1],[15776.9,14580.5],[15775.9,14577.3],[15774.2,14574.5],[15772.3,14571.1],[15769.9,14566.7],[15767.4,14562.2],[15764.0,14556.4],[15760.5,14550.8],[15757.0,14545.6],[15753.0,14540.1],[15749.3,14535.2],[15745.1,14530.0],[15740.4,14525.9],[15734.7,14522.0],[15728.3,14519.3],[15721.6,14517.4],[15714.0,14516.3],[15706.8,14515.7],[15699.5,14515.2],[15692.4,14515.2],[15685.3,14515.3],[15678.8,14515.1],[15672.9,14514.3],[15667.3,14513.1],[15662.2,14511.4],[15657.4,14509.0],[15652.6,14506.8],[15647.7,14504.6],[15642.7,14502.8],[15637.7,14500.9],[15632.5,14499.4],[15627.5,14497.9],[15622.3,14496.6],[15617.1,14495.5],[15611.8,14494.4],[15606.6,14493.6],[15601.3,14492.9],[15595.9,14492.4],[15590.7,14492.1],[15585.3,14491.9],[15580.1,14491.9],[15574.9,14491.9],[15569.7,14492.1],[15564.7,14492.3],[15559.7,14492.5],[15554.7,14492.6],[15549.7,14492.7],[15544.7,14492.7],[15539.9,14492.5],[15535.1,14492.1],[15530.1,14491.5],[15525.1,14491.0],[15520.2,14490.4],[15515.8,14489.8],[15511.2,14488.9],[15506.3,14488.1],[15501.3,14487.4],[15496.7,14486.9],[15492.3,14486.2],[15487.6,14485.5],[15482.6,14484.8],[15477.8,14484.1],[15473.4,14483.4],[15469.0,14482.5],[15464.1,14481.4],[15459.2,14480.3],[15454.7,14479.4],[15450.4,14478.2],[15445.8,14476.8],[15441.0,14475.4],[15436.3,14474.0],[15432.1,14472.7],[15427.8,14471.2],[15423.2,14469.4],[15418.5,14467.7],[15414.1,14466.0],[15410.1,14464.3],[15405.7,14462.3],[15401.2,14460.2],[15396.7,14458.2],[15392.7,14456.3],[15388.7,14454.1],[15384.3,14451.7],[15379.9,14449.4],[15375.7,14447.4],[15371.8,14445.3],[15367.5,14443.1],[15363.0,14440.9],[15358.6,14438.7],[15354.5,14436.6],[15350.4,14434.3],[15346.1,14431.8],[15341.8,14429.1],[15337.9,14426.5],[15334.2,14423.8],[15330.4,14420.7],[15326.7,14417.4],[15322.9,14414.1],[15319.3,14411.0],[15315.8,14407.7],[15312.1,14404.3],[15308.5,14400.8],[15304.8,14397.4],[15301.1,14394.0],[15297.5,14390.6],[15293.8,14387.2],[15290.2,14383.8],[15286.5,14380.4],[15282.9,14377.0],[15279.2,14373.6],[15275.5,14370.2],[15271.9,14366.7],[15268.2,14363.3],[15264.6,14359.9],[15260.9,14356.5],[15257.3,14353.1],[15253.6,14349.7],[15249.8,14346.2],[15245.9,14342.7],[15242.1,14339.4],[15238.3,14336.2],[15234.5,14332.9],[15230.7,14329.7],[15226.9,14326.4],[15223.1,14323.1],[15219.3,14319.9],[15215.5,14316.6],[15212.2,14312.6],[15208.9,14307.8],[15206.1,14302.6],[15204.0,14296.9],[15202.5,14290.6],[15200.9,14284.2],[15199.3,14277.9],[15197.8,14271.5],[15196.2,14265.2],[15194.1,14259.5],[15191.6,14254.5],[15187.3,14249.3],[15181.8,14244.9],[15177.2,14242.0],[15172.9,14239.4],[15168.7,14236.8],[15164.2,14234.6],[15158.5,14234.4],[15152.9,14233.8],[15147.4,14233.3],[15142.3,14232.0],[15137.2,14230.8],[15134.7,14227.9],[15134.3,14227.2],[15135.0,14227.3],[15135.0,14228.0],[15135.3,14228.5],[15135.6,14229.1],[15136.1,14229.6],[15136.6,14230.2],[15135.7,14230.8],[15133.4,14230.2],[15130.9,14224.8],[15127.9,14215.5],[15123.2,14206.6],[15118.1,14199.1],[15113.8,14192.4],[15109.7,14186.4],[15105.9,14180.5],[15102.0,14174.7],[15098.1,14168.6],[15093.3,14163.0],[15089.1,14158.1],[15085.0,14154.8],[15080.4,14152.7],[15075.1,14152.0],[15069.8,14151.4],[15064.2,14151.2],[15059.0,14150.2],[15054.2,14148.5],[15049.8,14146.1],[15045.4,14143.7],[15041.1,14141.3],[15036.7,14138.8],[15032.3,14136.4],[15027.9,14134.0],[15023.5,14131.5],[15018.4,14128.8],[15012.4,14126.5],[15006.0,14125.0],[14999.5,14124.4],[14993.0,14124.8],[14986.5,14126.1],[14980.4,14128.3],[14974.5,14131.3],[14969.2,14135.1],[14964.7,14139.4],[14961.5,14143.0],[14958.8,14145.4],[14956.0,14147.4],[14952.9,14148.9],[14949.6,14149.9],[14946.2,14150.5],[14942.8,14150.6],[14939.4,14150.2],[14936.1,14149.3],[14932.7,14147.8],[14928.8,14145.7],[14924.5,14143.3],[14920.1,14140.9],[14915.7,14138.5],[14911.4,14136.0],[14907.0,14133.6],[14902.6,14131.2],[14898.2,14128.8],[14893.9,14126.3],[14889.5,14123.9],[14885.1,14121.5],[14880.8,14119.1],[14876.6,14116.7],[14872.4,14114.2],[14868.1,14111.7],[14864.1,14109.2],[14860.3,14106.6],[14856.4,14103.6],[14852.6,14100.5],[14849.1,14097.5],[14845.8,14094.1],[14842.3,14090.6],[14839.0,14087.2],[14836.0,14083.8],[14832.9,14080.1],[14829.5,14076.4],[14826.5,14073.1],[14823.6,14069.6],[14820.3,14065.9],[14817.1,14062.5],[14814.2,14059.1],[14811.2,14055.4],[14808.1,14051.5],[14805.3,14048.1],[14802.7,14044.4],[14799.9,14040.3],[14797.2,14036.5],[14794.7,14032.8],[14792.3,14028.7],[14789.7,14024.4],[14787.4,14020.6],[14785.4,14016.6],[14783.2,14012.2],[14781.0,14008.0],[14779.1,14004.0],[14777.3,13999.6],[14775.3,13995.0],[14773.6,13990.9],[14772.1,13986.7],[14770.5,13982.0],[14769.0,13977.5],[14767.7,13973.3],[14766.4,13968.7],[14765.1,13963.9],[14764.0,13959.6],[14763.1,13955.2],[14762.2,13950.4],[14761.3,13945.7],[14760.5,13941.3],[14760.0,13936.7],[14759.4,13931.7],[14758.8,13927.2],[14758.5,13922.8],[14758.3,13917.9],[14758.0,13913.1],[14757.9,13908.7],[14758.0,13904.1],[14758.0,13899.7],[14758.2,13895.2],[14758.3,13890.7],[14758.6,13886.2],[14758.8,13881.6],[14759.2,13877.1],[14759.7,13872.5],[14760.5,13868.0],[14761.3,13863.4],[14762.5,13859.0],[14763.9,13854.5],[14765.5,13850.2],[14767.4,13846.0],[14769.4,13841.9],[14771.8,13837.8],[14774.1,13833.8],[14776.7,13830.0],[14779.2,13826.1],[14782.0,13822.5],[14784.9,13818.8],[14787.9,13815.3],[14791.1,13811.8],[14794.3,13808.5],[14797.6,13805.3],[14801.1,13802.2],[14804.7,13799.2],[14808.2,13796.3],[14812.0,13793.6],[14815.8,13790.9],[14819.7,13788.5],[14823.7,13786.1],[14827.8,13783.9],[14831.9,13781.8],[14836.1,13779.9],[14840.5,13778.0],[14845.0,13776.2],[14849.5,13774.4],[14854.2,13772.6],[14859.2,13771.8],[14864.7,13771.9],[14870.5,13773.1],[14875.7,13772.8],[14880.8,13772.1],[14885.5,13770.4],[14890.0,13768.1],[14894.1,13764.7],[14897.9,13760.7],[14901.6,13756.6],[14905.4,13752.6],[14909.3,13748.5],[14913.3,13744.7],[14918.4,13743.8],[14924.1,13743.5],[14929.9,13743.2],[14935.0,13741.5],[14939.5,13738.5],[14943.4,13734.7],[14947.3,13730.9],[14951.2,13727.2],[14955.2,13723.8],[14959.1,13720.3],[14962.9,13716.7],[14966.4,13712.7],[14969.6,13708.5],[14973.7,13705.3],[14977.3,13701.5],[14980.8,13697.7],[14984.3,13693.8],[14987.8,13690.0],[14991.7,13686.5],[14995.8,13682.9],[14999.4,13679.1],[15003.4,13675.2],[15007.1,13671.3],[15010.1,13666.8],[15012.6,13662.0],[15015.3,13657.5],[15017.6,13652.5],[15018.5,13647.2],[15019.6,13641.8],[15021.0,13636.6],[15022.3,13631.6],[15023.1,13626.2],[15023.2,13620.9],[15023.4,13615.5],[15023.6,13610.2],[15023.7,13605.1],[15024.1,13599.9],[15025.5,13594.9],[15027.3,13589.9],[15028.7,13584.7],[15030.2,13579.6],[15031.4,13574.2],[15031.7,13569.0],[15030.3,13563.7],[15028.6,13558.5],[15026.9,13553.5],[15025.0,13548.5],[15023.4,13543.6],[15023.8,13538.4],[15024.1,13533.3],[15024.4,13528.1],[15024.7,13523.0],[15024.6,13517.9],[15023.8,13513.0],[15022.9,13508.1],[15022.0,13503.2],[15021.2,13498.2],[15020.3,13493.3],[15019.4,13488.4],[15018.6,13483.5],[15017.7,13478.6],[15016.9,13473.9],[15016.3,13469.2],[15015.7,13464.2],[15015.0,13459.2],[15014.4,13454.3],[15013.8,13449.3],[15013.1,13444.4],[15012.5,13439.4],[15012.0,13434.4],[15011.5,13429.4],[15011.2,13424.4],[15011.0,13419.4],[15011.0,13414.5],[15011.0,13409.7],[15011.1,13404.9],[15011.3,13399.9],[15011.4,13394.9],[15011.5,13389.9],[15011.4,13384.9],[15011.2,13379.9],[15010.9,13374.9],[15010.5,13369.9],[15010.1,13364.9],[15009.7,13359.9],[15009.3,13354.9],[15008.9,13350.0],[15008.6,13346.2],[15008.7,13343.5],[15009.2,13341.2],[15010.1,13339.1],[15011.4,13337.0],[15012.9,13335.3],[15014.7,13333.8],[15016.8,13332.6],[15019.0,13331.8],[15021.3,13331.4],[15023.6,13331.4],[15025.9,13331.8],[15028.1,13332.6],[15030.2,13333.6],[15032.1,13334.9],[15033.9,13336.5],[15035.5,13338.2],[15037.0,13340.4],[15038.4,13343.9],[15040.2,13348.5],[15042.0,13353.2],[15043.8,13357.9],[15045.5,13362.6],[15047.1,13367.3],[15048.6,13372.1],[15050.0,13376.9],[15051.4,13381.7],[15052.7,13386.5],[15054.0,13391.3],[15055.4,13396.1],[15056.7,13400.9],[15058.1,13405.8],[15059.4,13410.6],[15060.8,13415.4],[15062.1,13420.2],[15063.5,13425.0],[15064.8,13429.8],[15066.2,13434.6],[15067.5,13439.5],[15068.9,13444.3],[15070.2,13449.1],[15071.6,13453.9],[15072.9,13458.7],[15074.3,13463.5],[15075.6,13468.4],[15077.0,13473.2],[15078.3,13478.0],[15079.7,13482.8],[15081.0,13487.6],[15082.4,13492.4],[15083.7,13497.2],[15085.1,13502.1],[15086.4,13506.9],[15087.8,13511.7],[15089.5,13516.4],[15092.0,13520.9],[15094.5,13525.4],[15097.0,13529.9],[15099.5,13534.4],[15101.7,13539.0],[15103.2,13544.0],[15105.0,13548.9],[15106.7,13553.6],[15108.5,13558.3],[15110.2,13563.0],[15111.9,13567.7],[15113.7,13572.4],[15115.4,13577.1],[15117.1,13581.7],[15118.9,13586.4],[15120.6,13591.1],[15122.4,13595.8],[15124.1,13600.5],[15125.8,13605.2],[15127.6,13609.9],[15129.3,13614.6],[15131.0,13619.3],[15132.8,13623.9],[15134.5,13628.6],[15136.2,13633.3],[15138.0,13638.0],[15139.7,13642.7],[15141.5,13647.4],[15143.2,13652.1],[15144.9,13656.8],[15146.7,13661.5],[15148.4,13666.1],[15150.1,13670.8],[15151.9,13675.5],[15153.6,13680.2],[15155.3,13684.9],[15157.1,13689.6],[15158.8,13694.3],[15160.6,13699.0],[15162.3,13703.7],[15164.0,13708.3],[15165.8,13713.0],[15167.5,13717.7],[15169.2,13722.4],[15171.0,13727.1],[15172.7,13731.8],[15174.5,13736.5],[15176.4,13741.4],[15178.6,13746.2],[15180.7,13750.7],[15182.8,13755.2],[15184.9,13759.8],[15187.0,13764.3],[15189.1,13768.8],[15191.2,13773.3],[15193.4,13777.9],[15195.5,13782.4],[15197.6,13786.9],[15199.7,13791.5],[15201.8,13796.0],[15203.9,13800.5],[15206.0,13805.1],[15208.1,13809.6],[15210.3,13814.1],[15212.4,13818.7],[15214.5,13823.2],[15216.6,13827.7],[15218.7,13832.3],[15220.8,13836.8],[15222.9,13841.3],[15225.0,13845.9],[15227.2,13850.4],[15229.3,13854.9],[15231.4,13859.5],[15233.5,13864.0],[15235.6,13868.5],[15237.7,13873.1],[15239.8,13877.6],[15241.9,13882.1],[15244.0,13886.6],[15246.2,13891.2],[15248.3,13895.7],[15247.1,13901.8],[15245.7,13908.0],[15245.7,13913.5],[15246.5,13918.6],[15247.6,13923.6],[15251.7,13927.2],[15255.4,13931.1],[15257.2,13936.4],[15258.0,13942.6],[15258.0,13949.2],[15258.1,13956.4],[15258.1,13963.7],[15259.5,13970.6],[15262.3,13976.3],[15266.1,13981.7],[15270.2,13986.8],[15274.5,13991.4],[15279.7,13995.4],[15284.1,13999.9],[15288.5,14005.1],[15292.1,14011.3],[15295.2,14019.4],[15297.3,14029.7],[15300.4,14039.9],[15304.6,14049.3],[15309.9,14056.3],[15317.0,14060.6],[15324.3,14062.9],[15332.2,14065.2],[15339.7,14066.9],[15347.7,14068.6],[15355.6,14069.8],[15363.6,14069.6],[15371.9,14068.0],[15379.5,14064.9],[15387.3,14060.4],[15394.2,14054.6],[15401.1,14048.5],[15407.3,14042.9],[15413.5,14037.9],[15419.5,14033.3],[15425.5,14030.5],[15431.8,14029.1],[15437.7,14028.9],[15443.7,14029.6],[15449.6,14031.4],[15455.5,14033.2],[15461.0,14034.1],[15466.4,14034.2],[15471.4,14033.5],[15476.2,14032.0],[15480.7,14029.8],[15485.3,14027.6],[15489.8,14025.4],[15494.3,14023.2],[15498.9,14021.1],[15503.5,14019.0],[15508.3,14016.9],[15515.1,14014.2],[15524.3,14009.1],[15533.7,14002.6],[15542.1,13995.1],[15549.5,13986.8],[15555.9,13977.5],[15561.4,13968.0],[15565.5,13958.8],[15567.0,13954.1],[15566.9,13954.3],[15566.4,13955.1],[15565.7,13956.0],[15564.9,13956.8],[15563.7,13956.7],[15562.0,13955.7],[15561.2,13953.4],[15563.1,13949.2],[15566.3,13943.7],[15569.7,13938.1],[15573.1,13932.5],[15576.4,13926.9],[15579.8,13921.3],[15583.5,13916.5],[15587.4,13912.5],[15591.6,13909.3],[15596.1,13906.9],[15600.8,13905.3],[15605.5,13903.6],[15610.3,13902.0],[15615.0,13900.4],[15619.8,13898.8],[15624.5,13897.2],[15629.2,13895.6],[15634.0,13894.0],[15638.7,13892.4],[15643.4,13890.8],[15648.2,13889.2],[15652.9,13887.6],[15657.7,13886.0],[15662.4,13884.4],[15667.1,13882.8],[15671.9,13881.2],[15676.6,13879.6],[15681.3,13878.0],[15686.1,13876.4],[15690.8,13874.8],[15695.5,13873.2],[15700.3,13871.6],[15705.0,13870.0],[15709.8,13868.4],[15714.5,13866.8],[15719.2,13865.2],[15724.0,13863.6],[15728.7,13862.0],[15733.4,13860.4],[15738.2,13858.8],[15742.9,13857.2],[15747.6,13855.6],[15752.4,13854.0],[15757.1,13852.4],[15761.9,13850.8],[15766.6,13849.2],[15771.3,13847.6],[15776.1,13846.0],[15780.8,13844.4],[15785.5,13842.8],[15790.3,13841.2],[15795.0,13839.6],[15799.8,13838.0],[15804.5,13836.4],[15809.2,13834.8],[15814.0,13833.2],[15818.7,13831.6],[15823.4,13830.0],[15828.2,13828.4],[15832.9,13826.8],[15837.6,13825.2],[15842.4,13823.6],[15847.1,13822.0],[15851.9,13820.4],[15856.6,13818.8],[15861.3,13817.2],[15866.1,13815.6],[15870.8,13814.0],[15875.5,13812.4],[15880.3,13810.8],[15885.0,13809.2],[15889.7,13807.6],[15894.5,13806.0],[15899.2,13804.4],[15904.0,13802.8],[15908.7,13801.2],[15913.4,13799.6],[15918.2,13798.0],[15922.9,13796.4],[15927.6,13794.8],[15932.4,13793.2],[15937.1,13791.6],[15941.9,13790.0],[15946.6,13788.4],[15951.3,13786.8],[15956.1,13785.2],[15960.8,13783.6],[15965.4,13782.0],[15970.0,13780.5],[15974.7,13779.1],[15979.5,13777.7],[15984.3,13776.3],[15989.1,13774.8],[15993.9,13773.4],[15998.7,13772.1],[16003.6,13771.0],[16008.4,13770.0],[16013.0,13769.4],[16017.7,13769.1],[16022.8,13768.8],[16027.8,13768.4],[16032.9,13768.1],[16037.9,13767.8],[16042.9,13767.3],[16047.9,13766.6],[16052.8,13765.8],[16057.1,13765.0],[16061.5,13764.4],[16066.4,13763.6],[16071.4,13762.9],[16076.3,13762.1],[16081.2,13761.4],[16086.2,13760.6],[16091.1,13759.9],[16096.1,13759.1],[16100.8,13758.4],[16105.4,13757.8],[16110.3,13757.2],[16115.3,13756.7],[16120.2,13755.9],[16125.2,13755.0],[16130.1,13754.0],[16135.0,13752.8],[16139.8,13751.4],[16144.7,13750.1],[16149.4,13748.7],[16154.1,13747.5],[16158.9,13746.4],[16163.9,13745.3],[16168.8,13744.5],[16173.7,13743.8],[16178.3,13743.3],[16183.0,13743.3],[16188.0,13743.2],[16193.0,13743.1],[16198.0,13743.1],[16202.7,13743.0],[16207.3,13743.2],[16212.2,13743.5],[16217.2,13743.8],[16222.2,13744.1],[16227.1,13744.5],[16231.6,13745.1],[16236.3,13746.0],[16241.2,13747.1],[16246.0,13748.3],[16250.9,13749.5],[16255.4,13750.6],[16259.8,13752.0],[16264.5,13753.5],[16269.3,13755.0],[16274.1,13756.3],[16278.8,13757.5],[16283.1,13758.5],[16287.5,13759.8],[16292.4,13761.1],[16297.2,13762.4],[16302.0,13763.8],[16306.4,13765.0],[16310.6,13766.4],[16315.2,13768.0],[16319.9,13769.7],[16324.6,13771.4],[16329.2,13773.0],[16333.3,13774.5],[16337.5,13776.4],[16342.1,13778.4],[16346.7,13780.4],[16351.3,13782.4],[16355.5,13784.2],[16359.4,13786.2],[16363.8,13788.4],[16368.2,13790.8],[16372.6,13793.1],[16376.9,13795.3],[16380.8,13797.4],[16384.7,13799.9],[16389.0,13802.5],[16393.3,13805.0],[16397.7,13807.4],[16401.7,13809.5],[16405.6,13811.7],[16410.0,13814.1],[16414.3,13816.6],[16418.7,13819.0],[16423.0,13821.4],[16427.0,13823.7],[16430.9,13826.4],[16435.0,13829.3],[16439.0,13832.3],[16442.9,13835.4],[16446.5,13838.4],[16449.8,13841.6],[16453.4,13845.0],[16457.0,13848.4],[16460.7,13851.9],[16464.2,13855.2],[16467.4,13858.5],[16470.6,13862.0],[16474.0,13865.7],[16477.4,13869.4],[16480.7,13873.1],[16483.9,13876.5],[16486.8,13880.1],[16489.8,13884.0],[16492.9,13888.0],[16496.0,13891.9],[16499.0,13895.7],[16501.8,13899.4],[16504.5,13903.3],[16507.3,13907.4],[16510.1,13911.6],[16512.9,13915.7],[16515.5,13919.6],[16517.9,13923.5],[16520.4,13927.8],[16522.9,13932.1],[16525.4,13936.4],[16527.9,13940.6],[16530.1,13944.7],[16532.2,13949.0],[16534.4,13953.4],[16536.6,13957.9],[16538.8,13962.4],[16540.9,13966.6],[16542.6,13970.8],[16544.5,13975.4],[16546.4,13980.1],[16548.3,13984.7],[16550.1,13989.2],[16551.7,13993.5],[16553.2,13998.0],[16554.8,14002.8],[16556.3,14007.5],[16557.9,14012.3],[16559.3,14016.7],[16560.5,14021.2],[16561.7,14026.0],[16562.9,14030.8],[16564.1,14035.7],[16565.3,14040.4],[16566.3,14044.9],[16567.1,14049.6],[16568.0,14054.5],[16568.9,14059.4],[16569.8,14064.3],[16570.6,14068.9],[16571.1,14073.5],[16571.6,14078.4],[16572.2,14083.4],[16572.7,14088.4],[16573.2,14093.2],[16573.5,14097.8],[16573.7,14102.6],[16573.9,14107.6],[16574.1,14112.6],[16574.2,14117.6],[16574.4,14122.2],[16574.3,14126.8],[16574.1,14131.8],[16573.9,14136.8],[16573.7,14141.8],[16573.6,14146.6],[16573.3,14151.2],[16572.8,14156.0],[16572.2,14160.9],[16571.7,14165.9],[16571.2,14170.9],[16570.6,14176.6]],[[16592.9,14178.0],[16592.0,14183.7],[16591.3,14188.7],[16590.5,14193.6],[16589.7,14198.5],[16588.9,14203.5],[16588.1,14208.4],[16587.4,14213.3],[16586.6,14218.3],[16585.8,14223.2],[16585.0,14228.2],[16584.2,14233.1],[16583.4,14238.0],[16582.7,14243.0],[16581.9,14247.9],[16581.1,14252.9],[16580.3,14257.8],[16579.5,14262.7],[16578.7,14267.7],[16578.0,14272.6],[16577.2,14277.5],[16576.4,14282.5],[16575.6,14287.4],[16574.8,14292.4],[16574.1,14297.3],[16573.3,14302.2],[16572.5,14307.2],[16571.7,14312.1],[16570.9,14317.1],[16570.1,14322.0],[16569.4,14326.9],[16568.6,14331.9],[16567.8,14336.8],[16567.0,14341.7],[16566.2,14346.7],[16565.4,14351.6],[16564.6,14356.8],[16563.6,14361.8],[16562.7,14366.7],[16561.7,14371.7],[16560.8,14376.6],[16559.8,14381.5],[16558.9,14386.4],[16557.9,14391.3],[16556.9,14396.2],[16556.0,14401.1],[16555.0,14406.0],[16554.1,14410.9],[16553.1,14415.8],[16552.2,14420.7],[16551.2,14425.6],[16550.3,14430.6],[16549.3,14435.5],[16548.4,14440.4],[16547.4,14445.3],[16546.4,14450.2],[16545.5,14455.1],[16544.5,14460.0],[16543.6,14464.9],[16542.6,14469.8],[16541.7,14474.7],[16540.7,14479.6],[16539.8,14484.5],[16538.8,14489.5],[16537.9,14494.4],[16536.9,14499.3],[16536.0,14504.2],[16535.0,14509.1],[16534.0,14514.0],[16533.1,14518.9],[16532.1,14523.8],[16531.2,14528.8],[16530.1,14533.9],[16529.0,14538.9],[16527.8,14543.7],[16526.7,14548.6],[16525.6,14553.5],[16524.5,14558.3],[16523.3,14563.2],[16522.2,14568.1],[16521.1,14573.0],[16520.0,14577.8],[16518.8,14582.7],[16517.7,14587.6],[16516.6,14592.5],[16515.5,14597.3],[16514.4,14602.2],[16513.2,14607.1],[16513.7,14612.3],[16515.7,14617.9],[16518.5,14623.7],[16521.3,14629.4],[16523.6,14635.1],[16524.4,14640.4],[16523.3,14645.3],[16521.8,14650.1],[16519.9,14654.8],[16518.3,14659.6],[16516.4,14664.3],[16514.9,14669.0],[16513.0,14673.7],[16511.1,14678.4],[16509.2,14683.1],[16507.7,14687.9],[16506.2,14692.7],[16504.3,14697.4],[16502.8,14702.2],[16501.2,14707.2],[16499.3,14712.8],[16496.7,14718.5],[16494.4,14724.4],[16492.0,14730.4],[16489.6,14736.4],[16487.4,14742.7],[16485.4,14749.4],[16483.2,14756.4],[16480.6,14763.7],[16478.1,14771.9],[16475.1,14780.3],[16472.0,14789.7],[16468.5,14800.1],[16464.5,14812.0],[16458.8,14822.5],[16451.6,14831.6],[16443.0,14838.7],[16433.0,14841.8],[16422.4,14840.2],[16412.0,14836.1],[16402.3,14829.7],[16393.6,14821.0],[16386.0,14811.9],[16379.5,14802.4],[16374.2,14792.6],[16370.2,14782.7],[16367.0,14774.5],[16364.2,14768.0],[16360.8,14763.0],[16356.9,14759.6],[16352.3,14757.6],[16347.6,14755.7],[16343.0,14753.7],[16338.4,14751.8],[16333.8,14749.8],[16329.2,14747.9],[16324.6,14745.9],[16320.0,14744.0],[16315.4,14742.0],[16310.8,14740.1],[16306.2,14738.1],[16301.6,14736.1],[16297.0,14734.2],[16292.4,14732.2],[16287.8,14730.3],[16283.2,14728.3],[16278.6,14726.4],[16274.0,14724.4],[16269.4,14722.5],[16265.0,14720.6],[16260.5,14718.9],[16255.8,14717.1],[16251.2,14715.3],[16246.5,14713.5],[16241.8,14711.7],[16237.2,14709.9],[16232.5,14708.1],[16227.8,14706.3],[16223.2,14704.5],[16218.5,14702.7],[16213.8,14700.9],[16209.1,14699.1],[16204.5,14697.4],[16199.8,14695.6],[16195.1,14693.8],[16190.5,14692.0],[16185.8,14690.2],[16181.1,14688.4],[16176.5,14686.6],[16171.8,14684.8],[16167.1,14683.0],[16162.5,14681.2],[16158.0,14679.5],[16153.4,14677.9],[16148.7,14676.3],[16144.0,14674.7],[16139.3,14673.0],[16134.5,14671.4],[16129.8,14669.8],[16125.1,14668.2],[16120.3,14666.5],[16115.6,14664.9],[16110.9,14663.3],[16106.2,14661.6],[16101.4,14660.0],[16096.7,14658.4],[16092.0,14656.8],[16087.3,14655.1],[16082.5,14653.5],[16077.8,14651.9],[16073.1,14650.2],[16068.3,14648.7],[16063.5,14647.3],[16058.7,14646.0],[16053.8,14644.8],[16049.1,14643.8],[16044.5,14643.0],[16039.9,14642.2],[16035.4,14641.7],[16030.8,14641.3],[16026.4,14641.0],[16021.8,14640.7],[16017.4,14640.4],[16012.9,14640.2],[16008.5,14640.0],[16004.0,14640.0],[15999.5,14640.1],[15995.1,14640.4],[15990.6,14640.8],[15986.2,14641.3],[15981.7,14642.0],[15977.4,14642.8],[15973.0,14643.9],[15968.7,14644.9],[15964.3,14646.2],[15960.0,14647.3],[15955.8,14648.6],[15951.4,14649.9],[15947.1,14651.3],[15942.7,14652.7],[15938.5,14654.4],[15934.5,14657.0],[15930.7,14660.5],[15927.2,14664.9],[15923.7,14670.3],[15920.2,14676.4],[15916.5,14682.6],[15912.4,14688.7],[15908.0,14694.9],[15903.2,14700.8],[15897.9,14705.9],[15892.0,14709.9],[15885.8,14712.9],[15879.3,14714.8],[15872.6,14715.7],[15865.8,14715.9],[15859.0,14715.2],[15852.3,14713.7],[15845.7,14712.0],[15839.2,14709.7],[15833.0,14707.1],[15826.7,14705.1],[15820.5,14703.4],[15814.5,14701.3],[15808.4,14699.5],[15802.3,14697.8],[15796.3,14695.8],[15790.6,14692.8],[15785.5,14688.8],[15780.9,14683.9],[15776.9,14678.1],[15773.6,14671.6],[15770.7,14665.1],[15767.6,14659.3],[15764.3,14654.4],[15760.7,14650.0],[15756.6,14646.4],[15752.1,14643.3],[15747.7,14640.1],[15743.4,14636.6],[15739.1,14633.0],[15735.1,14629.3],[15731.2,14625.3],[15727.5,14621.1],[15724.1,14616.7],[15721.0,14612.1],[15718.1,14607.3],[15715.5,14602.6],[15713.0,14598.3],[15710.6,14593.9],[15708.5,14590.1],[15706.0,14586.3],[15703.5,14582.5],[15700.9,14578.9],[15698.1,14575.2],[15695.3,14571.8],[15692.4,14568.2],[15689.6,14564.8],[15686.6,14561.4],[15683.7,14557.8],[15680.7,14554.4],[15677.5,14551.0],[15674.3,14547.7],[15670.9,14544.5],[15667.5,14541.3],[15663.9,14538.5],[15660.1,14535.7],[15656.2,14533.3],[15652.1,14530.9],[15648.0,14528.8],[15643.7,14526.9],[15639.4,14525.0],[15635.1,14523.4],[15630.7,14521.8],[15626.3,14520.4],[15621.7,14519.1],[15617.3,14518.0],[15612.6,14517.0],[15608.1,14516.1],[15603.5,14515.4],[15598.9,14514.7],[15594.3,14514.4],[15589.5,14514.0],[15584.9,14513.9],[15580.2,14513.9],[15575.3,14513.9],[15570.5,14514.1],[15565.5,14514.3],[15560.5,14514.5],[15555.5,14514.6],[15550.6,14515.9],[15545.6,14518.2],[15540.5,14521.6],[15535.2,14525.9],[15530.1,14531.2],[15525.1,14536.5],[15519.9,14541.9],[15513.3,14547.1],[15506.7,14552.0],[15501.4,14555.9],[15496.2,14558.7],[15489.6,14560.4],[15482.5,14560.6],[15476.8,14559.8],[15471.9,14559.1],[15466.6,14558.3],[15459.6,14557.2],[15453.0,14555.7],[15448.1,14554.7],[15443.2,14553.6],[15436.9,14552.2],[15430.1,14550.4],[15424.6,14548.8],[15419.8,14547.4],[15414.7,14545.9],[15407.9,14543.7],[15401.6,14541.4],[15396.9,14539.7],[15392.2,14537.9],[15386.2,14535.6],[15379.7,14532.8],[15374.5,14530.5],[15369.9,14528.4],[15365.1,14526.2],[15358.6,14523.1],[15352.7,14519.9],[15348.3,14517.5],[15344.5,14514.2],[15339.9,14509.2],[15335.7,14502.9],[15333.3,14496.3],[15331.9,14489.1],[15330.4,14481.7],[15328.2,14473.9],[15326.7,14466.0],[15325.9,14458.8],[15324.4,14452.4],[15322.1,14446.6],[15319.2,14441.5],[15316.0,14437.3],[15312.2,14434.0],[15308.4,14430.7],[15304.5,14427.3],[15300.8,14423.8],[15297.1,14420.3],[15293.4,14416.9],[15289.8,14413.5],[15286.1,14410.1],[15282.5,14406.7],[15278.8,14403.3],[15275.2,14399.9],[15271.5,14396.5],[15267.8,14393.1],[15264.2,14389.7],[15260.5,14386.2],[15256.9,14382.8],[15253.2,14379.4],[15249.6,14376.0],[15245.9,14372.6],[15242.3,14369.2],[15238.6,14365.8],[15235.1,14362.5],[15231.5,14359.4],[15227.7,14356.1],[15223.9,14352.9],[15220.1,14349.6],[15216.3,14346.4],[15212.5,14343.1],[15208.8,14339.8],[15205.0,14336.6],[15201.2,14333.3],[15196.9,14330.8],[15192.4,14329.3],[15187.2,14328.6],[15181.2,14328.4],[15174.6,14328.9],[15168.1,14329.4],[15161.6,14329.8],[15155.1,14330.3],[15148.5,14330.8],[15142.5,14330.6],[15137.0,14329.7],[15133.2,14329.0],[15130.2,14328.1],[15126.3,14325.7],[15122.0,14323.1],[15117.7,14320.5],[15113.4,14317.9],[15109.2,14315.3],[15104.9,14312.7],[15100.6,14310.1],[15096.4,14307.5],[15092.1,14305.0],[15086.4,14301.4],[15078.1,14295.4],[15069.4,14287.2],[15062.0,14277.9],[15056.0,14267.6],[15051.5,14256.5],[15048.6,14244.9],[15047.4,14233.1],[15047.9,14221.2],[15049.8,14210.1],[15051.4,14204.9],[15051.3,14205.6],[15051.2,14207.6],[15052.1,14209.4],[15053.5,14210.9],[15054.9,14212.1],[15057.1,14212.5],[15059.8,14211.9],[15062.2,14210.6],[15063.9,14208.0],[15063.7,14203.1],[15061.6,14197.1],[15059.2,14191.0],[15056.9,14184.9],[15054.2,14179.5],[15051.0,14174.8],[15047.5,14170.9],[15043.5,14167.8],[15039.1,14165.3],[15034.8,14162.9],[15030.4,14160.5],[15026.0,14158.1],[15021.7,14155.6],[15017.3,14153.2],[15013.0,14150.8],[15009.2,14148.8],[15005.9,14147.5],[15002.6,14146.7],[14999.2,14146.4],[14995.7,14146.6],[14992.4,14147.3],[14989.1,14148.4],[14986.1,14150.0],[14983.3,14152.0],[14980.6,14154.7],[14977.1,14158.5],[14972.4,14162.8],[14966.9,14166.4],[14961.0,14169.3],[14954.8,14171.3],[14948.3,14172.4],[14941.8,14172.5],[14935.3,14171.8],[14928.9,14170.1],[14923.1,14167.7],[14918.2,14165.0],[14913.8,14162.6],[14909.4,14160.1],[14905.1,14157.7],[14900.7,14155.3],[14896.3,14152.9],[14891.9,14150.4],[14887.6,14148.0],[14883.2,14145.6],[14878.8,14143.2],[14874.4,14140.7],[14870.0,14138.3],[14865.5,14135.8],[14861.1,14133.1],[14856.8,14130.5],[14852.3,14127.8],[14847.1,14125.9],[14841.4,14125.1],[14835.0,14125.3],[14827.3,14126.1],[14818.8,14127.5],[14810.8,14129.4],[14802.2,14130.7],[14793.0,14131.2],[14784.4,14132.0],[14777.1,14132.2],[14769.2,14130.1],[14762.5,14126.6],[14758.1,14123.9],[14753.8,14119.2],[14749.0,14113.6],[14745.1,14108.9],[14741.9,14104.9],[14737.3,14099.2],[14733.1,14093.2],[14730.2,14089.1],[14726.6,14084.0],[14722.6,14077.7],[14719.4,14072.5],[14716.9,14068.2],[14713.1,14061.8],[14709.7,14055.2],[14707.4,14050.8],[14704.6,14045.3],[14701.5,14038.6],[14699.0,14032.8],[14697.1,14028.2],[14694.3,14021.5],[14691.8,14014.5],[14690.1,14009.7],[14688.2,14003.9],[14686.0,13996.9],[14684.3,13990.7],[14683.0,13985.9],[14681.2,13978.9],[14679.7,13971.7],[14678.7,13966.6],[14677.6,13960.7],[14676.4,13953.4],[14675.6,13947.0],[14675.0,13942.1],[14674.2,13935.0],[14674.1,13927.5],[14674.6,13922.3],[14675.5,13916.3],[14677.3,13909.0],[14679.8,13902.1],[14682.1,13895.0],[14684.7,13888.4],[14688.0,13881.7],[14692.2,13875.4],[14697.3,13869.6],[14703.9,13864.3],[14711.4,13859.8],[14719.3,13855.6],[14727.2,13852.0],[14734.0,13848.3],[14739.6,13844.6],[14744.2,13840.6],[14747.6,13836.3],[14750.1,13831.5],[14752.7,13826.8],[14755.4,13822.2],[14758.4,13817.7],[14761.4,13813.3],[14764.6,13809.0],[14767.9,13804.8],[14771.5,13800.7],[14775.0,13796.8],[14778.8,13792.9],[14782.6,13789.2],[14786.6,13785.6],[14790.7,13782.2],[14794.9,13778.8],[14799.3,13775.7],[14803.7,13772.6],[14808.2,13769.8],[14812.8,13767.0],[14817.6,13764.5],[14822.3,13762.0],[14827.2,13759.8],[14832.0,13757.7],[14836.8,13755.7],[14841.5,13753.9],[14846.2,13752.1],[14850.8,13750.2],[14855.4,13748.1],[14859.9,13746.0],[14864.4,13743.8],[14868.9,13741.4],[14873.3,13739.1],[14877.8,13736.8],[14882.2,13734.4],[14886.7,13732.1],[14891.2,13729.9],[14895.7,13727.7],[14900.2,13725.8],[14904.5,13723.9],[14909.0,13722.0],[14913.1,13720.2],[14917.0,13718.2],[14921.2,13716.0],[14925.0,13713.8],[14929.1,13711.4],[14932.8,13709.0],[14936.5,13706.4],[14940.3,13703.8],[14943.8,13701.0],[14947.4,13698.1],[14950.8,13695.2],[14954.1,13692.1],[14957.5,13688.9],[14960.6,13685.7],[14963.8,13682.3],[14966.8,13679.1],[14969.8,13675.6],[14973.0,13672.2],[14975.9,13668.9],[14979.1,13665.3],[14982.0,13661.8],[14984.9,13658.1],[14987.7,13654.4],[14990.3,13650.6],[14992.9,13646.6],[14995.1,13642.5],[14997.1,13638.2],[14999.0,13634.0],[15000.5,13629.6],[15002.1,13625.1],[15003.4,13620.7],[15004.6,13616.0],[15005.8,13611.6],[15006.7,13607.0],[15007.6,13602.3],[15008.3,13597.8],[15008.8,13593.0],[15009.3,13588.4],[15009.5,13583.8],[15009.8,13579.0],[15009.8,13574.4],[15009.7,13569.6],[15009.5,13565.0],[15009.1,13560.4],[15008.7,13555.6],[15008.0,13551.1],[15007.2,13546.3],[15006.4,13541.4],[15005.6,13536.5],[15004.7,13531.6],[15003.8,13526.7],[15003.0,13521.8],[15002.1,13516.8],[15001.2,13511.9],[15000.4,13507.0],[14999.5,13502.1],[14998.6,13497.1],[14997.8,13492.2],[14996.9,13487.3],[14996.0,13482.3],[14995.2,13477.1],[14994.5,13472.0],[14993.9,13467.0],[14993.2,13462.0],[14992.6,13457.1],[14991.9,13452.1],[14991.3,13447.2],[14990.7,13442.2],[14988.4,13437.5],[14984.6,13432.9],[14979.1,13428.6],[14972.0,13424.4],[14963.3,13420.3],[14954.6,13415.4],[14946.0,13410.2],[14937.5,13405.9],[14929.0,13401.6],[14922.2,13397.1],[14916.9,13392.6],[14913.3,13387.8],[14911.2,13383.0],[14910.8,13378.0],[14910.4,13373.0],[14910.0,13368.0],[14909.6,13363.0],[14909.2,13357.6],[14908.6,13346.8],[14909.7,13329.5],[14913.9,13311.0],[14921.1,13293.6],[14930.9,13277.6],[14943.5,13263.3],[14958.0,13251.4],[14974.3,13242.1],[14992.1,13235.4],[15010.6,13231.9],[15029.4,13231.4],[15048.3,13234.0],[15066.2,13239.6],[15082.2,13249.5],[15095.3,13263.0],[15104.1,13278.9],[15108.4,13296.4],[15107.7,13313.5],[15098.7,13326.4],[15088.2,13335.0],[15079.2,13342.7],[15071.7,13350.0],[15065.7,13356.9],[15065.6,13362.1],[15067.3,13366.8],[15068.7,13371.6],[15070.0,13376.5],[15071.8,13381.2],[15073.1,13386.0],[15074.1,13390.9],[15075.8,13395.6],[15077.2,13400.4],[15078.1,13405.3],[15079.9,13410.0],[15081.2,13414.9],[15082.2,13419.8],[15083.5,13424.6],[15084.9,13429.4],[15085.8,13434.3],[15087.6,13439.0],[15088.9,13443.9],[15090.3,13448.7],[15092.0,13453.4],[15093.3,13458.2],[15094.3,13463.1],[15096.0,13467.8],[15097.4,13472.6],[15098.4,13477.6],[15100.1,13482.3],[15101.4,13487.1],[15102.8,13491.9],[15105.3,13496.4],[15107.8,13500.9],[15109.9,13505.5],[15112.4,13510.0],[15114.5,13514.6],[15115.9,13519.4],[15117.2,13524.2],[15118.6,13529.0],[15118.8,13534.0],[15118.9,13538.8],[15119.4,13543.6],[15120.0,13548.7],[15121.0,13553.7],[15123.1,13558.2],[15124.9,13562.9],[15126.6,13567.6],[15128.3,13572.3],[15129.7,13577.1],[15131.1,13581.9],[15132.8,13586.6],[15134.9,13591.2],[15137.0,13595.7],[15138.8,13600.4],[15140.5,13605.1],[15142.2,13609.8],[15143.6,13614.6],[15145.0,13619.4],[15146.7,13624.1],[15148.8,13628.7],[15150.9,13633.2],[15152.7,13637.9],[15154.4,13642.6],[15156.1,13647.3],[15157.5,13652.1],[15158.9,13656.9],[15161.0,13661.5],[15163.1,13666.0],[15164.8,13670.7],[15166.5,13675.4],[15168.3,13680.1],[15169.6,13684.9],[15171.0,13689.8],[15172.7,13694.5],[15174.5,13699.1],[15176.6,13703.7],[15178.3,13708.4],[15180.1,13713.1],[15181.8,13717.8],[15183.5,13722.4],[15184.9,13727.3],[15186.6,13731.9],[15188.3,13736.3],[15190.4,13740.7],[15192.5,13745.2],[15194.6,13749.7],[15196.7,13754.3],[15198.8,13758.8],[15200.9,13763.3],[15203.4,13767.7],[15205.5,13772.2],[15207.6,13776.8],[15209.7,13781.3],[15212.2,13785.6],[15214.3,13790.2],[15216.8,13794.5],[15219.3,13798.9],[15221.7,13803.3],[15223.5,13808.0],[15225.2,13812.7],[15227.3,13817.2],[15230.2,13821.4],[15233.0,13825.6],[15236.2,13829.6],[15239.4,13833.6],[15242.3,13837.8],[15244.4,13842.4],[15246.5,13846.9],[15248.6,13851.4],[15250.7,13856.0],[15252.8,13860.5],[15254.9,13865.0],[15257.1,13869.5],[15259.5,13873.9],[15261.9,13878.3],[15264.4,13882.7],[15267.0,13887.0],[15269.5,13891.3],[15272.1,13895.6],[15274.6,13900.0],[15277.2,13904.3],[15279.6,13908.7],[15281.9,13913.1],[15284.0,13917.5],[15285.9,13921.5],[15287.9,13925.2],[15290.1,13929.1],[15292.3,13932.7],[15294.8,13936.4],[15297.4,13939.8],[15300.2,13943.2],[15303.1,13946.5],[15306.1,13949.5],[15309.3,13952.6],[15312.6,13955.4],[15316.1,13958.1],[15319.5,13960.7],[15323.2,13963.1],[15326.9,13965.4],[15330.7,13967.5],[15334.6,13969.6],[15338.5,13971.3],[15342.6,13973.1],[15346.7,13974.5],[15350.9,13975.9],[15355.0,13977.1],[15359.3,13978.1],[15363.5,13979.0],[15367.9,13979.6],[15372.2,13980.3],[15376.5,13980.8],[15380.9,13981.3],[15385.3,13981.7],[15389.8,13982.1],[15394.2,13982.3],[15398.6,13981.4],[15402.8,13979.6],[15406.6,13976.8],[15410.1,13972.9],[15413.0,13968.0],[15416.2,13962.8],[15419.3,13957.4],[15423.6,13954.4],[15429.0,13954.9],[15434.8,13956.5],[15440.7,13958.2],[15446.7,13960.3],[15452.0,13960.6],[15456.5,13958.2],[15460.6,13954.8],[15465.0,13952.0],[15469.5,13949.7],[15473.8,13946.9],[15478.0,13943.8],[15482.4,13941.5],[15485.7,13939.5],[15487.2,13938.0],[15488.2,13936.9],[15489.6,13936.3],[15490.9,13935.6],[15492.5,13934.9],[15494.4,13934.0],[15497.5,13932.8],[15501.7,13929.0],[15507.5,13923.8],[15513.7,13919.5],[15519.7,13915.6],[15525.1,13911.9],[15530.1,13908.0],[15535.4,13904.4],[15540.7,13901.1],[15545.7,13898.5],[15550.0,13895.4],[15554.2,13892.3],[15558.5,13889.5],[15563.1,13887.4],[15568.1,13886.6],[15573.4,13886.5],[15578.7,13886.8],[15584.0,13886.8],[15589.0,13886.0],[15593.8,13884.4],[15598.5,13882.8],[15603.2,13881.2],[15608.0,13879.6],[15612.7,13878.0],[15617.5,13876.4],[15622.2,13874.8],[15626.9,13873.2],[15631.7,13871.6],[15636.4,13870.0],[15641.1,13868.4],[15645.9,13866.8],[15650.6,13865.2],[15655.3,13863.6],[15660.1,13862.0],[15664.8,13860.4],[15669.6,13858.8],[15674.3,13857.2],[15679.0,13855.6],[15683.8,13854.0],[15688.5,13852.4],[15693.2,13850.8],[15698.0,13849.2],[15702.7,13847.6],[15707.4,13846.0],[15712.2,13844.4],[15716.9,13842.8],[15721.7,13841.2],[15726.4,13839.6],[15731.1,13838.0],[15735.9,13836.4],[15740.6,13834.8],[15745.3,13833.2],[15750.1,13831.6],[15754.8,13830.0],[15759.6,13828.4],[15764.3,13826.8],[15769.0,13825.2],[15773.8,13823.6],[15778.5,13822.0],[15783.2,13820.4],[15788.0,13818.8],[15792.7,13817.2],[15797.4,13815.6],[15802.2,13814.0],[15806.9,13812.4],[15811.7,13810.7],[15816.4,13809.1],[15821.1,13807.5],[15825.9,13805.9],[15830.6,13804.3],[15835.3,13802.7],[15840.1,13801.1],[15844.8,13799.5],[15849.5,13797.9],[15854.3,13796.3],[15859.0,13794.7],[15863.8,13793.1],[15868.5,13791.5],[15873.2,13789.9],[15878.0,13788.3],[15882.7,13786.7],[15887.4,13785.1],[15892.2,13783.5],[15896.9,13781.9],[15901.6,13780.3],[15906.4,13778.7],[15911.1,13777.1],[15915.9,13775.5],[15920.6,13773.9],[15925.3,13772.3],[15930.1,13770.7],[15934.8,13769.1],[15939.5,13767.5],[15944.3,13765.9],[15949.0,13764.3],[15953.8,13762.7],[15958.6,13761.1],[15963.5,13759.5],[15968.4,13758.0],[15973.2,13756.6],[15978.0,13755.2],[15982.8,13753.7],[15987.6,13752.3],[15992.3,13750.7],[15997.0,13749.0],[16001.8,13747.1],[16006.9,13745.0],[16011.9,13743.1],[16016.6,13741.2],[16021.3,13739.4],[16026.0,13737.5],[16030.7,13735.7],[16035.4,13734.0],[16040.2,13732.4],[16045.1,13731.0],[16050.5,13729.7],[16056.0,13728.8],[16061.0,13728.0],[16065.9,13727.3],[16070.9,13726.5],[16075.8,13725.8],[16080.8,13725.0],[16085.7,13724.3],[16090.6,13723.5],[16095.8,13722.7],[16101.1,13722.1],[16106.1,13721.5],[16111.1,13720.9],[16116.1,13720.5],[16121.1,13720.2],[16126.1,13720.1],[16131.1,13720.1],[16136.2,13720.3],[16141.3,13720.5],[16146.5,13720.7],[16151.8,13721.0],[16156.9,13721.3],[16161.9,13721.6],[16167.0,13721.6],[16172.1,13721.5],[16177.4,13721.3],[16182.7,13721.3],[16187.7,13721.2],[16192.7,13721.1],[16197.7,13721.1],[16203.0,13721.0],[16208.4,13721.3],[16213.5,13721.6],[16218.5,13721.9],[16223.5,13722.1],[16228.6,13721.4],[16234.3,13719.7],[16240.0,13717.2],[16245.5,13713.6],[16251.2,13709.0],[16256.8,13704.3],[16263.5,13699.8],[16270.7,13695.7],[16277.0,13691.6],[16282.7,13688.4],[16288.3,13686.2],[16294.2,13685.3],[16301.3,13685.8],[16307.5,13687.5],[16312.4,13688.8],[16317.2,13690.1],[16322.0,13691.5],[16328.4,13693.3],[16335.1,13695.5],[16340.2,13697.3],[16344.9,13699.0],[16349.6,13700.7],[16355.0,13702.5],[16361.6,13705.1],[16367.5,13707.6],[16372.1,13709.6],[16376.6,13711.6],[16381.2,13713.6],[16387.3,13716.3],[16393.7,13719.5],[16398.4,13721.9],[16402.9,13724.3],[16407.3,13726.6],[16412.3,13729.2],[16418.5,13732.6],[16424.0,13736.0],[16428.2,13738.6],[16431.9,13742.1],[16435.1,13746.5],[16439.0,13752.7],[16442.1,13760.1],[16443.3,13767.5],[16444.3,13774.8],[16445.2,13782.0],[16446.5,13789.4],[16447.9,13797.2],[16449.4,13804.0],[16451.2,13809.6],[16453.7,13814.5],[16456.9,13818.5],[16461.0,13821.9],[16464.9,13825.6],[16468.6,13829.1],[16472.2,13832.5],[16475.8,13836.0],[16479.6,13839.5],[16483.4,13843.3],[16486.9,13847.2],[16490.3,13850.9],[16493.6,13854.6],[16497.0,13858.3],[16500.6,13862.2],[16504.0,13866.4],[16507.1,13870.4],[16510.2,13874.3],[16513.3,13878.2],[16516.5,13882.3],[16519.7,13886.6],[16522.6,13890.9],[16525.5,13895.1],[16528.3,13899.2],[16531.1,13903.3],[16534.1,13907.7],[16536.9,13912.4],[16539.4,13916.7],[16541.9,13921.0],[16544.4,13925.4],[16547.0,13929.8],[16549.6,13934.5],[16551.9,13939.2],[16554.1,13943.7],[16556.3,13948.2],[16558.5,13952.7],[16560.9,13957.5],[16563.0,13962.5],[16564.9,13967.1],[16566.8,13971.8],[16568.6,13976.4],[16570.6,13981.2],[16572.5,13986.2],[16574.1,13991.2],[16575.7,13995.9],[16577.2,14000.7],[16578.8,14005.4],[16580.5,14010.5],[16581.8,14015.7],[16583.0,14020.6],[16584.2,14025.5],[16585.5,14030.3],[16586.7,14035.3],[16587.9,14040.6],[16588.8,14045.7],[16589.7,14050.6],[16590.6,14055.6],[16591.4,14060.5],[16592.4,14065.8],[16593.0,14071.1],[16593.5,14076.1],[16594.0,14081.1],[16594.6,14086.1],[16595.1,14091.2],[16595.5,14096.6],[16595.7,14101.8],[16595.9,14106.8],[16596.1,14111.8],[16596.2,14116.8],[16596.4,14122.1],[16596.2,14127.5],[16596.1,14132.5],[16595.9,14137.5],[16595.7,14142.5],[16595.6,14147.7],[16595.2,14153.1],[16594.6,14158.3],[16594.1,14163.2],[16593.6,14168.2],[16593.1,14173.2],[16592.6,14177.4]]],"G":[["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 35 m tief",1.0,0.3,null,[[15769.9,14630.0],[15766.4,14627.0],[15762.9,14623.8],[15759.5,14620.6],[15756.3,14617.2],[15753.2,14613.7],[15750.2,14610.1],[15747.4,14606.4],[15744.6,14602.6],[15742.1,14598.7],[15739.6,14594.7],[15737.3,14590.5],[15734.9,14586.1],[15732.4,14581.7],[15729.8,14577.1],[15726.9,14572.7],[15724.1,14568.3],[15720.9,14564.0],[15717.8,14559.8],[15714.5,14555.7],[15711.0,14551.8],[15707.5,14547.8],[15703.7,14544.1],[15700.0,14540.4],[15696.0,14536.9],[15692.1,14533.5],[15687.9,14530.1],[15683.7,14527.0],[15679.4,14523.9],[15682.5,14519.4],[15689.5,14519.2],[15696.4,14519.1],[15703.6,14519.5],[15710.7,14520.0],[15718.2,14521.0],[15724.8,14522.8],[15731.0,14525.5],[15736.6,14529.2],[15741.2,14533.2],[15745.4,14538.3],[15749.0,14543.1],[15752.9,14548.4],[15756.3,14553.6],[15759.8,14559.0],[15763.0,14564.7],[15765.5,14569.1],[15767.9,14573.5],[15769.9,14577.0],[15771.6,14579.9],[15772.8,14583.3],[15773.5,14587.1],[15773.6,14591.4],[15773.3,14596.4],[15772.7,14602.1],[15772.4,14607.8],[15772.4,14613.7],[15772.7,14619.7],[15773.3,14625.8]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 35 m tief",1.0,0.3,null,[[15197.9,14305.4],[15193.8,14302.5],[15189.8,14299.5],[15185.7,14296.6],[15181.7,14293.6],[15177.7,14290.7],[15173.6,14287.8],[15169.6,14284.8],[15165.3,14281.7],[15160.8,14278.8],[15156.4,14276.2],[15152.1,14273.6],[15147.9,14271.0],[15143.6,14268.4],[15139.3,14265.8],[15135.1,14263.2],[15130.8,14260.6],[15126.5,14258.0],[15122.2,14255.4],[15118.2,14253.0],[15114.9,14250.7],[15112.2,14248.1],[15109.9,14245.2],[15108.1,14242.0],[15106.7,14238.5],[15105.8,14234.9],[15105.4,14231.2],[15105.5,14227.5],[15106.2,14223.7],[15107.6,14219.0],[15108.8,14213.1],[15109.2,14206.8],[15108.7,14200.6],[15113.2,14199.8],[15118.2,14206.7],[15122.9,14214.9],[15126.1,14223.6],[15128.6,14229.1],[15130.8,14230.3],[15131.6,14230.4],[15131.2,14230.4],[15130.8,14230.6],[15130.8,14230.8],[15130.9,14230.9],[15131.3,14230.7],[15131.1,14231.0],[15132.0,14232.1],[15134.6,14235.1],[15139.7,14236.3],[15144.8,14237.5],[15150.3,14238.1],[15155.9,14238.6],[15161.6,14238.8],[15166.1,14241.1],[15170.3,14243.7],[15174.6,14246.3],[15179.2,14249.1],[15184.5,14253.5],[15188.6,14258.6],[15191.2,14263.5],[15193.3,14269.2],[15194.8,14275.6],[15196.4,14281.9],[15198.0,14288.3],[15199.5,14294.6],[15201.1,14301.0]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 6 m tief",1.0,0.3,null,[[15083.9,14167.3],[15079.5,14164.8],[15075.1,14162.4],[15070.7,14160.0],[15072.7,14156.4],[15078.0,14157.1],[15082.6,14159.2],[15086.6,14162.5]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 6 m tief",1.0,0.3,null,[[14872.1,13763.4],[14876.8,13761.6],[14881.4,13759.8],[14886.1,13758.0],[14890.7,13756.2],[14892.3,13760.1],[14888.2,13763.4],[14883.7,13765.7],[14879.0,13767.4],[14873.9,13768.1]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 50 m tief",1.0,0.3,null,[[15265.8,13958.0],[15269.3,13962.6],[15273.1,13967.0],[15276.9,13971.4],[15281.1,13975.5],[15285.3,13979.4],[15289.7,13983.2],[15294.2,13986.7],[15298.9,13990.2],[15303.7,13993.4],[15308.6,13996.5],[15313.7,13999.2],[15318.8,14002.0],[15324.2,14004.4],[15329.4,14006.6],[15334.9,14008.6],[15340.4,14010.3],[15346.0,14011.9],[15351.6,14013.2],[15357.3,14014.4],[15363.0,14015.3],[15368.8,14016.0],[15374.6,14016.4],[15380.3,14016.6],[15386.2,14016.6],[15391.9,14016.3],[15397.7,14015.9],[15403.4,14015.1],[15409.2,14014.3],[15414.9,14013.0],[15420.4,14011.7],[15425.9,14010.1],[15431.0,14008.4],[15435.9,14006.6],[15440.6,14004.7],[15445.2,14002.7],[15449.8,14000.7],[15454.3,13998.6],[15458.9,13996.4],[15463.4,13994.2],[15467.9,13991.9],[15472.4,13989.7],[15477.0,13987.5],[15481.5,13985.3],[15486.1,13983.2],[15490.6,13981.1],[15495.3,13979.0],[15500.4,13976.9],[15506.0,13974.1],[15511.6,13970.6],[15514.6,13964.4],[15518.9,13960.0],[15522.7,13955.2],[15525.8,13949.9],[15528.1,13944.5],[15529.7,13939.8],[15531.3,13936.0],[15533.3,13932.7],[15535.6,13929.6],[15538.4,13926.9],[15541.5,13924.5],[15544.8,13922.5],[15548.5,13920.9],[15552.8,13919.4],[15557.5,13917.8],[15562.3,13916.2],[15567.0,13914.6],[15571.8,13913.0],[15576.5,13911.4],[15578.2,13916.5],[15574.8,13922.1],[15571.5,13927.7],[15568.1,13933.3],[15564.7,13938.9],[15561.5,13944.5],[15559.4,13948.7],[15559.7,13951.3],[15560.9,13952.6],[15561.6,13953.1],[15561.9,13952.7],[15562.3,13952.3],[15562.5,13952.0],[15562.4,13952.3],[15560.8,13957.0],[15557.0,13965.8],[15551.7,13974.7],[15545.3,13983.1],[15537.9,13990.5],[15530.9,13998.5],[15522.0,14004.7],[15513.2,14009.4],[15506.6,14012.1],[15501.8,14014.2],[15497.3,14016.3],[15492.7,14018.5],[15488.2,14020.7],[15483.6,14022.9],[15479.1,14025.1],[15474.6,14027.3],[15469.8,14028.8],[15464.8,14029.5],[15459.4,14029.3],[15453.9,14028.4],[15448.0,14026.7],[15442.1,14024.9],[15435.8,14023.2],[15429.3,14021.2],[15423.9,14024.6],[15418.2,14027.6],[15412.2,14030.6],[15406.5,14037.1],[15400.6,14043.5],[15393.9,14049.6],[15387.2,14055.5],[15379.5,14059.9],[15372.1,14063.0],[15364.1,14064.7],[15356.3,14064.8],[15348.6,14063.7],[15340.8,14062.1],[15333.5,14060.4],[15325.8,14058.2],[15318.7,14055.9],[15311.7,14051.6],[15306.6,14044.7],[15302.5,14035.4],[15299.6,14025.3],[15297.7,14015.1],[15294.8,14007.1],[15291.4,14001.0],[15287.2,13995.9],[15282.9,13991.5],[15277.8,13987.7],[15273.6,13983.2],[15269.7,13978.3],[15266.1,13973.1],[15263.4,13967.5],[15262.1,13960.7]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 68 m tief",1.0,0.3,null,[[16507.9,14621.2],[16506.8,14626.1],[16505.7,14631.0],[16504.5,14635.8],[16503.4,14640.7],[16502.3,14645.6],[16501.2,14650.5],[16500.0,14655.3],[16498.9,14660.2],[16497.8,14665.1],[16496.7,14670.0],[16495.5,14674.8],[16494.4,14679.7],[16493.3,14684.6],[16492.2,14689.4],[16491.0,14694.3],[16489.9,14699.2],[16488.8,14704.2],[16487.4,14709.4],[16485.7,14714.6],[16483.7,14719.8],[16481.3,14724.9],[16478.6,14729.8],[16475.6,14734.5],[16472.3,14739.0],[16468.7,14743.3],[16464.8,14747.3],[16460.6,14751.0],[16456.2,14754.5],[16451.6,14757.7],[16446.8,14760.5],[16441.8,14763.0],[16436.6,14765.2],[16431.4,14767.1],[16426.0,14768.6],[16420.5,14769.7],[16415.0,14770.5],[16409.4,14770.9],[16403.8,14770.9],[16398.2,14770.6],[16392.7,14769.9],[16387.2,14768.8],[16381.8,14767.4],[16376.5,14765.6],[16371.5,14763.6],[16368.9,14769.9],[16371.9,14778.0],[16375.7,14787.9],[16380.6,14797.5],[16386.8,14807.0],[16394.0,14816.1],[16402.4,14824.7],[16411.8,14831.1],[16421.8,14835.2],[16432.1,14836.9],[16441.8,14833.9],[16450.1,14826.8],[16457.0,14817.8],[16462.4,14807.5],[16466.1,14795.8],[16469.3,14785.5],[16472.2,14776.3],[16474.9,14768.0],[16477.1,14760.1],[16479.5,14753.1],[16481.5,14746.3],[16483.3,14739.8],[16485.3,14733.8],[16487.6,14728.1],[16489.8,14722.5],[16492.0,14716.8],[16494.5,14711.4],[16496.3,14706.0],[16497.9,14701.0],[16499.4,14696.2],[16501.3,14691.6],[16502.8,14686.8],[16504.3,14682.0],[16506.2,14677.3],[16508.2,14672.6],[16510.1,14667.9],[16511.6,14663.1],[16513.5,14658.4],[16515.0,14653.7],[16516.9,14649.0],[16518.4,14644.2],[16519.6,14639.3],[16518.8,14634.0],[16516.4,14628.3],[16513.6,14622.6]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 35 m tief",1.0,0.3,null,[[15918.8,14660.7],[15914.0,14663.0],[15909.1,14665.2],[15904.2,14667.2],[15899.2,14669.0],[15894.1,14670.6],[15889.0,14672.1],[15883.8,14673.3],[15878.6,14674.4],[15873.3,14675.3],[15868.1,14676.0],[15862.8,14676.4],[15857.5,14676.8],[15852.1,14676.9],[15846.8,14676.8],[15841.5,14676.5],[15836.2,14676.1],[15830.9,14675.4],[15825.7,14674.6],[15820.4,14673.6],[15815.2,14672.4],[15810.1,14671.0],[15805.0,14669.4],[15800.0,14667.6],[15795.1,14665.7],[15790.2,14663.5],[15785.4,14661.3],[15780.7,14658.8],[15776.0,14656.1],[15773.3,14660.8],[15776.0,14667.2],[15779.1,14673.7],[15782.9,14679.4],[15787.4,14684.2],[15792.4,14688.1],[15797.8,14691.1],[15803.7,14693.0],[15809.6,14694.7],[15815.5,14696.4],[15821.4,14698.4],[15827.4,14700.2],[15833.5,14702.2],[15839.6,14704.7],[15845.9,14707.0],[15852.3,14708.7],[15858.8,14710.2],[15865.4,14710.9],[15872.0,14710.7],[15878.5,14709.9],[15884.9,14708.0],[15890.9,14705.0],[15896.6,14701.0],[15901.8,14696.0],[15906.4,14690.1],[15910.6,14684.1],[15914.5,14678.0],[15918.1,14671.9],[15921.4,14665.8]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 45 m tief",1.0,0.3,null,[[15535.2,14513.2],[15530.1,14513.2],[15525.1,14513.2],[15520.1,14513.2],[15514.8,14513.1],[15509.5,14512.8],[15504.5,14512.4],[15499.5,14512.0],[15494.3,14511.7],[15489.0,14511.0],[15484.0,14510.3],[15479.0,14509.6],[15474.0,14508.8],[15468.8,14508.0],[15463.6,14506.9],[15458.8,14505.8],[15453.9,14504.8],[15448.8,14503.6],[15443.6,14502.3],[15438.7,14500.8],[15433.9,14499.4],[15429.1,14498.0],[15424.0,14496.4],[15419.1,14494.6],[15414.4,14492.8],[15409.7,14491.1],[15404.8,14489.2],[15399.9,14487.1],[15395.3,14485.0],[15390.8,14482.9],[15386.2,14480.8],[15381.3,14478.6],[15376.7,14476.0],[15372.3,14473.6],[15368.0,14471.2],[15363.4,14468.7],[15358.8,14465.9],[15354.6,14463.2],[15350.3,14460.5],[15346.1,14457.7],[15341.7,14454.8],[15337.5,14451.6],[15333.4,14448.6],[15328.9,14454.8],[15329.7,14462.0],[15331.1,14469.8],[15333.2,14477.6],[15334.7,14484.9],[15336.0,14492.1],[15338.3,14498.6],[15342.4,14504.9],[15346.9,14509.8],[15350.7,14513.1],[15355.1,14515.5],[15360.9,14518.6],[15367.2,14521.6],[15372.0,14523.9],[15376.6,14525.9],[15381.7,14528.3],[15388.1,14531.0],[15394.0,14533.2],[15398.6,14535.0],[15403.3,14536.7],[15409.5,14539.0],[15416.1,14541.1],[15421.2,14542.6],[15426.0,14544.0],[15431.4,14545.6],[15438.1,14547.4],[15444.3,14548.7],[15449.2,14549.8],[15454.0,14550.9],[15460.5,14552.2],[15467.3,14553.3],[15472.6,14554.1],[15477.6,14554.8],[15483.1,14555.6],[15490.1,14555.4],[15496.5,14553.7],[15501.7,14550.9],[15507.0,14547.0],[15513.5,14542.1],[15519.9,14536.9],[15525.1,14531.5],[15530.1,14526.2],[15535.2,14520.9]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 35 m tief",1.0,0.3,null,[[15187.3,14320.0],[15183.3,14317.0],[15179.2,14314.1],[15175.2,14311.1],[15171.1,14308.2],[15167.1,14305.3],[15163.0,14302.3],[15159.0,14299.4],[15155.2,14296.6],[15151.3,14294.1],[15147.1,14291.6],[15142.8,14289.0],[15138.5,14286.4],[15134.2,14283.8],[15130.0,14281.2],[15125.7,14278.6],[15121.4,14276.0],[15117.2,14273.4],[15112.9,14270.8],[15108.4,14268.0],[15103.5,14264.6],[15099.0,14260.2],[15095.1,14255.3],[15091.9,14249.9],[15089.5,14244.1],[15088.0,14238.0],[15087.4,14231.8],[15087.6,14225.5],[15088.7,14219.5],[15090.2,14214.6],[15091.0,14210.8],[15091.2,14207.0],[15090.9,14203.3],[15090.0,14199.7],[15088.7,14196.2],[15086.9,14193.0],[15084.6,14190.0],[15082.0,14187.4],[15078.9,14185.1],[15075.0,14183.0],[15070.7,14180.6],[15066.4,14178.1],[15062.0,14175.7],[15059.3,14180.5],[15061.7,14186.6],[15064.0,14192.7],[15066.1,14198.7],[15066.7,14203.8],[15065.4,14206.8],[15063.5,14208.6],[15061.3,14209.8],[15059.4,14210.0],[15058.3,14209.4],[15057.0,14208.6],[15056.2,14207.5],[15056.3,14206.3],[15056.2,14206.1],[15054.7,14211.3],[15052.8,14221.7],[15052.4,14232.9],[15053.6,14244.1],[15056.3,14255.0],[15060.5,14265.4],[15066.2,14275.1],[15073.1,14283.9],[15081.3,14291.6],[15089.1,14297.3],[15094.7,14300.7],[15099.0,14303.3],[15103.2,14305.9],[15107.5,14308.5],[15111.8,14311.1],[15116.0,14313.7],[15120.3,14316.3],[15124.6,14318.9],[15128.9,14321.5],[15132.8,14323.9],[15136.0,14324.9],[15139.9,14325.6],[15145.4,14326.5],[15151.5,14326.7],[15158.0,14326.3],[15164.5,14325.8],[15171.0,14325.3],[15177.6,14324.8],[15184.1,14324.4]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 55 m tief",1.0,0.3,null,[[14840.6,14117.4],[14836.3,14114.3],[14832.2,14111.0],[14828.3,14107.8],[14824.3,14104.6],[14820.3,14101.0],[14816.6,14097.5],[14812.9,14094.1],[14809.0,14090.5],[14805.4,14086.6],[14802.0,14083.0],[14798.5,14079.2],[14795.0,14075.1],[14791.8,14071.1],[14788.6,14067.3],[14785.3,14063.1],[14782.2,14058.8],[14779.4,14054.7],[14776.4,14050.4],[14773.5,14046.0],[14770.9,14041.6],[14768.3,14037.3],[14765.6,14032.7],[14763.2,14028.0],[14760.9,14023.5],[14758.5,14018.9],[14756.3,14014.1],[14754.3,14009.4],[14752.3,14004.8],[14750.3,13999.9],[14748.5,13994.9],[14746.9,13990.1],[14745.2,13985.3],[14743.6,13980.2],[14742.3,13975.2],[14741.0,13970.4],[14739.6,13965.3],[14738.6,13960.1],[14737.6,13955.1],[14736.7,13950.1],[14735.8,13944.9],[14735.2,13939.7],[14734.5,13934.7],[14733.9,13929.5],[14733.6,13924.2],[14733.3,13919.2],[14733.1,13914.1],[14732.9,13908.8],[14733.0,13903.5],[14733.2,13898.2],[14733.7,13892.9],[14734.2,13887.6],[14735.0,13882.4],[14735.9,13877.2],[14737.0,13872.0],[14738.3,13866.9],[14739.8,13861.7],[14741.3,13856.7],[14743.1,13851.7],[14738.7,13850.0],[14732.0,13853.6],[14724.1,13857.0],[14716.2,13861.0],[14708.8,13865.4],[14702.2,13870.6],[14697.1,13876.2],[14693.0,13882.4],[14689.6,13888.9],[14687.1,13895.3],[14684.8,13902.2],[14682.3,13908.9],[14680.5,13916.1],[14679.6,13922.0],[14679.1,13927.3],[14679.1,13934.5],[14680.0,13941.4],[14680.6,13946.4],[14681.4,13952.7],[14682.5,13959.8],[14683.6,13965.6],[14684.6,13970.7],[14686.1,13977.8],[14687.9,13984.6],[14689.2,13989.4],[14690.8,13995.5],[14692.9,14002.4],[14694.9,14008.1],[14696.5,14012.8],[14698.9,14019.7],[14701.7,14026.3],[14703.7,14030.9],[14706.1,14036.5],[14709.1,14043.1],[14711.9,14048.5],[14714.1,14053.0],[14717.5,14059.4],[14721.2,14065.6],[14723.7,14069.9],[14726.9,14075.1],[14730.8,14081.2],[14734.3,14086.2],[14737.2,14090.3],[14741.3,14096.1],[14745.8,14101.8],[14749.0,14105.8],[14752.8,14110.4],[14757.5,14115.9],[14761.8,14120.5],[14766.1,14123.2],[14772.8,14126.5],[14780.6,14128.6],[14787.8,14128.3],[14796.4,14127.5],[14805.4,14126.9],[14814.0,14125.5],[14821.9,14123.7],[14830.3,14122.2],[14837.9,14121.2]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 70 m tief",1.0,0.3,null,[[14990.7,13427.1],[14990.1,13422.1],[14989.5,13417.1],[14988.8,13411.9],[14988.4,13406.8],[14988.0,13401.8],[14987.6,13396.8],[14987.2,13391.8],[14986.8,13386.9],[14986.4,13381.9],[14986.0,13376.9],[14985.6,13371.9],[14985.2,13366.9],[14984.8,13361.9],[14984.4,13357.0],[14984.0,13351.9],[14983.6,13346.3],[14984.0,13340.0],[14985.4,13333.7],[14987.9,13327.7],[14991.3,13322.2],[14995.5,13317.3],[15000.6,13313.2],[15006.2,13310.0],[15012.3,13307.7],[15018.6,13306.5],[15025.1,13306.4],[15031.5,13307.3],[15037.7,13309.1],[15043.6,13311.9],[15048.9,13315.7],[15053.6,13320.3],[15057.4,13325.7],[15060.3,13331.5],[15062.1,13337.0],[15063.7,13341.9],[15065.1,13346.7],[15074.4,13344.1],[15083.4,13336.4],[15093.9,13327.8],[15103.0,13315.3],[15104.1,13298.9],[15100.2,13282.1],[15092.0,13266.8],[15079.6,13253.7],[15064.2,13244.3],[15047.1,13239.0],[15029.1,13236.5],[15011.1,13236.9],[14993.5,13240.3],[14976.5,13246.6],[14960.8,13255.6],[14946.9,13266.9],[14935.0,13280.6],[14925.5,13295.9],[14918.7,13312.5],[14914.6,13330.2],[14913.6,13346.7],[14914.2,13357.2],[14914.6,13362.6],[14915.0,13367.6],[14915.4,13372.6],[14915.8,13377.6],[14916.2,13382.6],[14918.2,13387.4],[14921.9,13392.1],[14927.1,13396.7],[14934.0,13401.2],[14942.5,13405.5],[14951.0,13409.8],[14959.5,13414.9],[14968.3,13419.7],[14977.0,13423.8],[14984.1,13427.9]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 20 m tief",1.0,0.3,null,[[15413.0,13983.7],[15417.4,13982.3],[15422.1,13980.9],[15426.7,13979.3],[15431.4,13977.7],[15436.2,13976.1],[15440.9,13974.5],[15445.6,13972.9],[15450.4,13971.3],[15455.1,13969.7],[15459.9,13968.1],[15464.6,13966.5],[15469.3,13964.9],[15474.1,13963.3],[15478.8,13961.7],[15483.5,13960.1],[15488.2,13958.5],[15492.6,13957.0],[15496.3,13955.4],[15499.6,13953.4],[15502.6,13951.0],[15505.4,13948.2],[15507.7,13945.1],[15509.7,13941.8],[15511.3,13938.0],[15512.9,13933.3],[15506.4,13930.8],[15502.2,13934.5],[15498.8,13936.3],[15496.6,13937.7],[15494.7,13938.8],[15492.9,13940.1],[15491.0,13941.1],[15489.5,13942.4],[15487.5,13944.2],[15484.0,13946.2],[15479.6,13948.5],[15475.4,13951.7],[15471.1,13954.4],[15466.6,13956.8],[15462.2,13959.5],[15458.1,13963.0],[15453.6,13965.3],[15448.3,13965.0],[15442.3,13962.9],[15436.4,13961.3],[15430.6,13959.6],[15425.2,13959.2],[15420.9,13962.2],[15417.7,13967.6],[15414.5,13972.8],[15411.4,13977.8]]],["#e3d3a8","ST-44 Kiesbett, Rundkies, bis ca. 45 m tief",1.0,0.3,null,[[16243.9,13726.2],[16248.8,13726.8],[16253.8,13727.5],[16259.0,13728.1],[16264.2,13729.1],[16269.2,13730.1],[16274.1,13731.1],[16279.0,13732.1],[16284.0,13733.1],[16289.2,13734.3],[16294.2,13735.7],[16299.0,13737.0],[16303.8,13738.3],[16308.7,13739.7],[16313.7,13741.1],[16318.8,13742.8],[16323.5,13744.5],[16328.2,13746.1],[16333.0,13747.8],[16337.8,13749.5],[16342.7,13751.4],[16347.5,13753.5],[16352.1,13755.5],[16356.7,13757.5],[16361.3,13759.4],[16366.1,13761.5],[16370.8,13763.9],[16375.3,13766.3],[16379.8,13768.6],[16384.2,13770.9],[16388.7,13773.3],[16393.4,13775.8],[16397.8,13778.6],[16402.1,13781.2],[16406.3,13783.8],[16410.6,13786.4],[16415.1,13789.2],[16419.4,13792.2],[16423.5,13795.2],[16427.6,13798.1],[16431.7,13801.0],[16435.8,13803.9],[16440.1,13807.1],[16444.8,13801.1],[16443.5,13793.5],[16442.3,13786.1],[16441.4,13778.8],[16440.4,13771.6],[16439.3,13764.2],[16436.2,13756.9],[16432.5,13750.8],[16429.3,13746.4],[16425.6,13742.8],[16421.4,13740.2],[16416.0,13736.9],[16410.0,13733.6],[16405.0,13731.0],[16400.6,13728.7],[16396.1,13726.4],[16391.4,13723.9],[16385.2,13720.8],[16379.2,13718.2],[16374.6,13716.2],[16370.1,13714.2],[16365.5,13712.2],[16359.7,13709.7],[16353.2,13707.2],[16348.0,13705.4],[16343.3,13703.7],[16338.5,13702.0],[16333.5,13700.2],[16326.9,13698.1],[16320.7,13696.3],[16315.8,13695.0],[16311.0,13693.6],[16306.2,13692.3],[16300.1,13690.6],[16293.1,13690.1],[16287.3,13691.1],[16281.7,13693.3],[16276.0,13696.5],[16269.7,13700.6],[16262.7,13704.8],[16256.2,13709.3],[16250.5,13713.9],[16244.9,13718.6]]]],"LANES":[["#6b6c70","ST-44 Boxeneinfahrt als Bogen auf der Geraden zwischen Kurve 12 und 13, 8 m, Radius ca. 31 m, Tempolimit ab der Linie",[[15013.7,13650.8],[15015.8,13646.1],[15018.1,13641.4],[15020.2,13636.5],[15022.3,13631.8],[15024.4,13626.8],[15026.3,13622.0],[15028.3,13616.9],[15030.0,13611.8],[15031.6,13606.7],[15033.2,13601.4],[15034.5,13596.3],[15035.7,13590.8],[15036.6,13585.4],[15037.4,13580.0],[15037.9,13574.4],[15038.2,13569.0],[15038.3,13563.3],[15038.0,13557.7],[15037.9,13557.1],[15037.9,13556.6],[15037.9,13556.0],[15037.8,13555.5],[15037.8,13554.9],[15037.8,13554.4],[15037.8,13553.9],[15037.9,13553.3],[15037.9,13552.8],[15038.0,13552.3],[15038.0,13551.7],[15038.1,13551.2],[15038.2,13550.7],[15038.3,13550.1],[15038.4,13549.6],[15038.5,13549.1],[15038.6,13548.6],[15038.7,13548.0],[15038.9,13547.5],[15039.0,13547.0],[15039.2,13546.5],[15039.3,13546.0],[15039.5,13545.5],[15039.7,13545.0],[15039.9,13544.5],[15040.1,13544.0],[15040.4,13543.5],[15040.6,13543.0],[15040.8,13542.5],[15041.1,13542.1],[15041.3,13541.6],[15041.6,13541.1],[15041.9,13540.7],[15042.2,13540.2],[15042.5,13539.8],[15042.8,13539.3],[15043.1,13538.9],[15043.4,13538.5],[15043.8,13538.0],[15044.1,13537.6],[15044.4,13537.2],[15044.8,13536.8],[15045.2,13536.4],[15045.5,13536.0],[15045.9,13535.6],[15046.3,13535.3],[15046.7,13534.9],[15047.1,13534.6],[15047.5,13534.2],[15047.9,13533.9],[15048.4,13533.5],[15048.8,13533.2],[15049.2,13532.9],[15049.7,13532.6],[15050.1,13532.3],[15050.6,13532.0],[15051.0,13531.7],[15051.5,13531.5],[15052.0,13531.2],[15052.4,13531.0],[15052.9,13530.7],[15053.4,13530.5],[15053.9,13530.3],[15054.4,13530.0],[15054.9,13529.8],[15055.4,13529.7],[15055.9,13529.5],[15056.4,13529.3],[15056.9,13529.1],[15057.4,13529.0],[15058.0,13528.9],[15058.5,13528.7],[15059.0,13528.6],[15059.5,13528.5],[15060.1,13528.4],[15060.6,13528.3],[15061.1,13528.2],[15061.7,13528.2],[15062.2,13528.1],[15062.7,13528.1],[15063.3,13528.0],[15063.8,13528.0],[15064.3,13528.0],[15064.9,13528.0],[15065.4,13528.0],[15065.9,13528.0],[15066.5,13528.1],[15067.0,13528.1],[15067.6,13528.1],[15068.1,13528.2],[15068.6,13528.3],[15069.2,13528.4],[15069.7,13528.5],[15070.2,13528.6],[15070.7,13528.7],[15071.3,13528.8],[15071.8,13528.9],[15072.3,13529.1],[15072.8,13529.2],[15073.3,13529.4],[15073.8,13529.6],[15074.3,13529.8],[15074.8,13530.0],[15075.3,13530.2],[15075.8,13530.4],[15076.3,13530.6],[15076.8,13530.9],[15077.3,13531.1],[15077.7,13531.4],[15078.2,13531.6],[15078.7,13531.9],[15079.1,13532.2],[15079.6,13532.5],[15080.0,13532.8],[15080.5,13533.1],[15080.9,13533.4],[15081.3,13533.7],[15081.7,13534.1],[15082.1,13534.4],[15082.5,13534.8],[15082.9,13535.1],[15083.3,13535.5],[15083.7,13535.9],[15084.1,13536.3],[15084.5,13536.7],[15084.8,13537.1],[15085.2,13537.5],[15085.5,13537.9],[15085.9,13538.3],[15086.2,13538.7],[15086.5,13539.2],[15086.8,13539.6],[15087.1,13540.0],[15087.4,13540.5],[15087.7,13540.9],[15088.0,13541.4],[15088.2,13541.9],[15088.5,13542.3],[15088.7,13542.8],[15089.0,13543.3],[15089.2,13543.8],[15089.4,13544.3],[15089.6,13544.8],[15089.8,13545.3],[15090.0,13545.8],[15090.2,13546.3],[15090.3,13546.8],[15090.5,13547.4],[15098.2,13545.0],[15098.0,13544.4],[15097.8,13543.7],[15097.5,13543.1],[15097.3,13542.4],[15097.0,13541.8],[15096.8,13541.1],[15096.5,13540.5],[15096.2,13539.9],[15095.9,13539.2],[15095.6,13538.6],[15095.2,13538.0],[15094.9,13537.4],[15094.5,13536.8],[15094.2,13536.2],[15093.8,13535.6],[15093.4,13535.0],[15093.0,13534.5],[15092.6,13533.9],[15092.2,13533.4],[15091.7,13532.8],[15091.3,13532.3],[15090.8,13531.8],[15090.3,13531.2],[15089.9,13530.7],[15089.4,13530.2],[15088.9,13529.7],[15088.4,13529.3],[15087.9,13528.8],[15087.3,13528.3],[15086.8,13527.9],[15086.3,13527.5],[15085.7,13527.0],[15085.1,13526.6],[15084.6,13526.2],[15084.0,13525.8],[15083.4,13525.4],[15082.8,13525.1],[15082.2,13524.7],[15081.6,13524.4],[15081.0,13524.0],[15080.4,13523.7],[15079.8,13523.4],[15079.1,13523.1],[15078.5,13522.8],[15077.8,13522.6],[15077.2,13522.3],[15076.5,13522.1],[15075.9,13521.8],[15075.2,13521.6],[15074.6,13521.4],[15073.9,13521.2],[15073.2,13521.0],[15072.5,13520.9],[15071.8,13520.7],[15071.2,13520.6],[15070.5,13520.5],[15069.8,13520.4],[15069.1,13520.3],[15068.4,13520.2],[15067.7,13520.1],[15067.0,13520.1],[15066.3,13520.0],[15065.6,13520.0],[15064.9,13520.0],[15064.2,13520.0],[15063.5,13520.0],[15062.8,13520.0],[15062.1,13520.1],[15061.4,13520.1],[15060.7,13520.2],[15060.1,13520.3],[15059.4,13520.4],[15058.7,13520.5],[15058.0,13520.6],[15057.3,13520.8],[15056.6,13520.9],[15056.0,13521.1],[15055.3,13521.3],[15054.6,13521.5],[15053.9,13521.7],[15053.3,13521.9],[15052.6,13522.2],[15052.0,13522.4],[15051.3,13522.7],[15050.7,13522.9],[15050.0,13523.2],[15049.4,13523.5],[15048.8,13523.8],[15048.2,13524.2],[15047.6,13524.5],[15047.0,13524.8],[15046.4,13525.2],[15045.8,13525.6],[15045.2,13526.0],[15044.6,13526.4],[15044.1,13526.8],[15043.5,13527.2],[15042.9,13527.6],[15042.4,13528.1],[15041.9,13528.5],[15041.4,13529.0],[15040.8,13529.4],[15040.3,13529.9],[15039.8,13530.4],[15039.4,13530.9],[15038.9,13531.4],[15038.4,13531.9],[15038.0,13532.5],[15037.5,13533.0],[15037.1,13533.6],[15036.7,13534.1],[15036.3,13534.7],[15035.9,13535.3],[15035.5,13535.8],[15035.1,13536.4],[15034.7,13537.0],[15034.4,13537.6],[15034.1,13538.2],[15033.7,13538.9],[15033.4,13539.5],[15033.1,13540.1],[15032.8,13540.7],[15032.5,13541.4],[15032.3,13542.0],[15032.0,13542.7],[15031.8,13543.3],[15031.6,13544.0],[15031.4,13544.7],[15031.2,13545.3],[15031.0,13546.0],[15030.8,13546.7],[15030.6,13547.4],[15030.5,13548.0],[15030.4,13548.7],[15030.3,13549.4],[15030.2,13550.1],[15030.1,13550.8],[15030.0,13551.5],[15029.9,13552.2],[15029.9,13552.9],[15029.9,13553.6],[15029.8,13554.3],[15029.8,13555.0],[15029.8,13555.7],[15029.9,13556.4],[15029.9,13557.1],[15029.9,13557.8],[15030.0,13558.4],[15030.5,13563.6],[15030.7,13568.9],[15030.6,13574.0],[15030.3,13579.3],[15029.8,13584.4],[15029.2,13589.7],[15028.2,13594.9],[15027.1,13600.0],[15025.9,13605.1],[15024.5,13610.1],[15023.0,13615.2],[15021.3,13620.1],[15019.6,13625.0],[15017.8,13629.9],[15015.9,13634.7],[15014.1,13639.6],[15012.0,13644.4],[15010.0,13649.2]]],["#6b6c70","ST-44 Boxenausfahrt außen an Kurve 1, 8 m, durch weiße Linie von der Strecke getrennt, Einmündung nach Kurve 1",[[15239.1,13911.4],[15241.7,13915.7],[15244.3,13920.0],[15246.9,13924.3],[15249.5,13928.6],[15252.2,13932.9],[15255.2,13937.8],[15258.5,13942.6],[15261.8,13947.0],[15264.9,13951.7],[15268.2,13956.2],[15271.7,13960.8],[15275.3,13965.0],[15279.1,13969.3],[15283.2,13973.3],[15287.3,13977.2],[15291.6,13980.9],[15296.0,13984.4],[15300.6,13987.7],[15305.3,13990.8],[15310.2,13993.9],[15315.1,13996.6],[15320.1,13999.3],[15325.4,14001.6],[15330.5,14003.8],[15335.9,14005.7],[15341.2,14007.5],[15346.8,14009.0],[15352.2,14010.3],[15357.8,14011.5],[15363.4,14012.3],[15369.0,14013.0],[15374.8,14013.4],[15380.4,14013.6],[15386.1,14013.6],[15391.7,14013.3],[15397.4,14012.9],[15403.0,14012.2],[15408.6,14011.3],[15414.2,14010.1],[15419.7,14008.8],[15425.1,14007.2],[15430.1,14005.5],[15435.1,14003.7],[15439.8,14001.8],[15444.4,13999.8],[15449.0,13997.7],[15453.6,13995.6],[15458.2,13993.4],[15462.7,13991.2],[15467.2,13989.0],[15471.7,13986.8],[15476.2,13984.6],[15480.7,13982.4],[15485.2,13980.3],[15489.8,13978.2],[15494.4,13976.2],[15499.4,13974.0],[15504.7,13971.4],[15509.8,13968.2],[15508.2,13965.7],[15503.2,13968.7],[15498.1,13971.1],[15493.1,13973.0],[15488.4,13974.7],[15483.7,13976.5],[15479.0,13978.4],[15474.3,13980.2],[15469.6,13982.0],[15464.9,13983.9],[15460.3,13985.7],[15455.6,13987.6],[15450.9,13989.4],[15446.3,13991.2],[15441.6,13992.9],[15437.0,13994.6],[15432.3,13996.3],[15427.6,13998.0],[15422.7,13999.5],[15417.6,14001.1],[15412.4,14002.3],[15407.2,14003.4],[15401.8,14004.2],[15396.6,14004.9],[15391.2,14005.3],[15385.9,14005.6],[15380.5,14005.6],[15375.2,14005.4],[15369.8,14005.0],[15364.5,14004.4],[15359.2,14003.6],[15353.9,14002.5],[15348.8,14001.3],[15343.6,13999.8],[15338.5,13998.2],[15333.5,13996.3],[15328.6,13994.3],[15323.6,13992.1],[15318.9,13989.6],[15314.2,13987.0],[15309.7,13984.1],[15305.2,13981.2],[15300.9,13978.0],[15296.7,13974.7],[15292.6,13971.2],[15288.8,13967.5],[15284.9,13963.8],[15281.3,13959.7],[15277.9,13955.7],[15274.6,13951.4],[15271.5,13947.1],[15268.5,13942.5],[15265.6,13937.9],[15262.9,13933.2],[15260.5,13928.4],[15258.3,13923.8],[15256.1,13919.3],[15254.0,13914.7],[15251.8,13910.2],[15249.6,13905.7]]]],"L":[["#ffffff",0.5,"ST-44 weiße Linie an der Boxenausfahrt, nicht zu überfahren",[[15251.0,13905.5],[15253.3,13909.9],[15255.5,13914.4],[15257.8,13918.9],[15260.0,13923.3],[15262.2,13927.9],[15264.7,13932.6],[15267.4,13937.1],[15270.2,13941.6],[15273.2,13945.9],[15276.4,13950.1],[15279.7,13954.2],[15283.1,13958.2],[15286.7,13962.1],[15290.4,13965.8],[15294.2,13969.4],[15298.3,13972.8],[15302.3,13976.1],[15306.6,13979.2],[15311.0,13982.1],[15315.4,13984.9],[15320.0,13987.4],[15324.7,13989.9],[15329.5,13992.1],[15334.3,13994.1],[15339.3,13995.9],[15344.3,13997.5],[15349.4,13999.0],[15354.5,14000.2],[15359.6,14001.2],[15364.8,14002.0],[15370.0,14002.7],[15375.3,14003.0],[15380.5,14003.2],[15385.8,14003.2],[15391.1,14002.9],[15396.3,14002.5],[15401.5,14001.9],[15406.7,14001.1],[15411.9,13999.9],[15417.0,13998.7],[15422.0,13997.2],[15426.9,13995.7],[15431.7,13994.1],[15436.4,13992.5],[15441.2,13990.9],[15445.9,13989.3],[15450.6,13987.7],[15455.4,13986.1],[15460.1,13984.5],[15464.9,13982.9],[15469.6,13981.3],[15474.3,13979.7],[15479.1,13978.1],[15483.8,13976.5],[15488.5,13974.9]]],["#ffffff",0.5,"ST-44 weiße Linie an der Boxeneinfahrt",[[15011.5,13649.8],[15013.5,13645.1],[15015.5,13640.3],[15017.2,13635.3],[15018.8,13630.5],[15020.4,13625.5],[15021.7,13620.5],[15023.0,13615.4],[15024.0,13610.3],[15024.9,13605.3],[15025.7,13600.1],[15026.3,13595.0],[15026.9,13589.8],[15027.1,13584.6],[15027.4,13579.5],[15027.4,13574.3],[15027.3,13569.1],[15027.1,13563.9],[15026.6,13558.7],[15026.1,13553.6],[15025.4,13548.4],[15024.6,13543.4],[15023.8,13538.4],[15022.9,13533.5],[15022.0,13528.5],[15021.2,13523.6]]],["#9a958a",1.2,"ST-44 Boxenmauer aus Beton mit Fangzaun",[[15097.0,13529.9],[15098.4,13534.7],[15099.8,13539.7],[15101.3,13544.6],[15103.1,13549.5],[15104.8,13554.3],[15106.6,13559.0],[15108.3,13563.7],[15110.1,13568.4],[15111.8,13573.1],[15113.5,13577.8],[15115.3,13582.4],[15117.0,13587.1],[15118.7,13591.8],[15120.5,13596.5],[15122.2,13601.2],[15123.9,13605.9],[15125.7,13610.6],[15127.4,13615.3],[15129.2,13620.0],[15130.9,13624.6],[15132.6,13629.3],[15134.4,13634.0],[15136.1,13638.7],[15137.8,13643.4],[15139.6,13648.1],[15141.3,13652.8],[15143.0,13657.5],[15144.8,13662.2],[15146.5,13666.8],[15148.3,13671.5],[15150.0,13676.2],[15151.7,13680.9],[15153.5,13685.6],[15155.2,13690.3],[15156.9,13695.0],[15158.7,13699.7],[15160.4,13704.4],[15162.2,13709.0],[15163.9,13713.7],[15165.6,13718.4],[15167.4,13723.1],[15169.1,13727.8],[15170.8,13732.5],[15172.6,13737.4],[15174.5,13742.2],[15176.7,13746.9],[15178.9,13751.5],[15181.0,13756.1],[15183.1,13760.6],[15185.2,13765.1],[15187.3,13769.7],[15189.4,13774.2],[15191.5,13778.7],[15193.7,13783.3],[15195.8,13787.8],[15197.9,13792.3],[15200.0,13796.9],[15202.1,13801.4],[15204.2,13805.9],[15206.3,13810.4],[15208.4,13815.0],[15210.6,13819.5],[15212.7,13824.0],[15214.8,13828.6],[15216.9,13833.1],[15219.0,13837.6],[15221.1,13842.2],[15223.2,13846.7],[15225.3,13851.2],[15227.5,13855.8],[15229.6,13860.3],[15231.7,13864.8],[15233.8,13869.4],[15235.9,13873.9],[15238.0,13878.4],[15240.1,13883.0],[15242.2,13887.5],[15244.3,13892.0],[15246.5,13896.6],[15248.6,13901.1]]],["#7d848c",0.9,"ST-44 Leitplanke, doppelt (Fangzaun an Tribünen und Zuschauerhang)",[[15245.7,13913.5],[15246.5,13918.6],[15247.6,13923.6],[15251.7,13927.2],[15255.4,13931.1],[15257.2,13936.4],[15258.0,13942.6],[15258.0,13949.2],[15258.1,13956.4],[15258.1,13963.7],[15259.5,13970.6],[15262.3,13976.3],[15266.1,13981.7],[15270.2,13986.8],[15274.5,13991.4],[15279.7,13995.4],[15284.1,13999.9],[15288.5,14005.1],[15292.1,14011.3],[15295.2,14019.4],[15297.3,14029.7],[15300.4,14039.9],[15304.6,14049.3],[15309.9,14056.3],[15317.0,14060.6],[15324.3,14062.9],[15332.2,14065.2],[15339.7,14066.9],[15347.7,14068.6],[15355.6,14069.8],[15363.6,14069.6],[15371.9,14068.0],[15379.5,14064.9],[15387.3,14060.4],[15394.2,14054.6],[15401.1,14048.5],[15407.3,14042.9],[15413.5,14037.9],[15419.5,14033.3],[15425.5,14030.5],[15431.8,14029.1],[15437.7,14028.9],[15443.7,14029.6],[15449.6,14031.4],[15455.5,14033.2],[15461.0,14034.1],[15466.4,14034.2],[15471.4,14033.5],[15476.2,14032.0],[15480.7,14029.8],[15485.3,14027.6],[15489.8,14025.4],[15494.3,14023.2],[15498.9,14021.1],[15503.5,14019.0],[15508.3,14016.9],[15515.1,14014.2],[15524.3,14009.1],[15533.7,14002.6],[15542.1,13995.1],[15549.5,13986.8],[15555.9,13977.5],[15561.4,13968.0],[15565.5,13958.8],[15567.0,13954.1],[15566.9,13954.3],[15566.4,13955.1],[15565.7,13956.0],[15564.9,13956.8],[15563.7,13956.7],[15562.0,13955.7],[15561.2,13953.4],[15563.1,13949.2],[15566.3,13943.7],[15569.7,13938.1],[15573.1,13932.5],[15576.4,13926.9],[15579.8,13921.3],[15583.5,13916.5],[15587.4,13912.5],[15591.6,13909.3],[15596.1,13906.9],[15600.8,13905.3],[15605.5,13903.6],[15610.3,13902.0],[15615.0,13900.4],[15619.8,13898.8],[15624.5,13897.2],[15629.2,13895.6],[15634.0,13894.0],[15638.7,13892.4],[15643.4,13890.8],[15648.2,13889.2],[15652.9,13887.6],[15657.7,13886.0],[15662.4,13884.4],[15667.1,13882.8],[15671.9,13881.2],[15676.6,13879.6],[15681.3,13878.0],[15686.1,13876.4],[15690.8,13874.8],[15695.5,13873.2],[15700.3,13871.6],[15705.0,13870.0],[15709.8,13868.4],[15714.5,13866.8],[15719.2,13865.2],[15724.0,13863.6],[15728.7,13862.0],[15733.4,13860.4],[15738.2,13858.8],[15742.9,13857.2],[15747.6,13855.6],[15752.4,13854.0],[15757.1,13852.4],[15761.9,13850.8],[15766.6,13849.2],[15771.3,13847.6],[15776.1,13846.0],[15780.8,13844.4],[15785.5,13842.8],[15790.3,13841.2],[15795.0,13839.6],[15799.8,13838.0],[15804.5,13836.4],[15809.2,13834.8],[15814.0,13833.2],[15818.7,13831.6],[15823.4,13830.0],[15828.2,13828.4],[15832.9,13826.8],[15837.6,13825.2],[15842.4,13823.6],[15847.1,13822.0],[15851.9,13820.4],[15856.6,13818.8],[15861.3,13817.2],[15866.1,13815.6],[15870.8,13814.0],[15875.5,13812.4],[15880.3,13810.8],[15885.0,13809.2],[15889.7,13807.6],[15894.5,13806.0],[15899.2,13804.4],[15904.0,13802.8],[15908.7,13801.2],[15913.4,13799.6],[15918.2,13798.0],[15922.9,13796.4],[15927.6,13794.8],[15932.4,13793.2],[15937.1,13791.6],[15941.9,13790.0],[15946.6,13788.4],[15951.3,13786.8],[15956.1,13785.2],[15960.8,13783.6],[15965.4,13782.0],[15970.0,13780.5],[15974.7,13779.1],[15979.5,13777.7],[15984.3,13776.3],[15989.1,13774.8],[15993.9,13773.4],[15998.7,13772.1],[16003.6,13771.0],[16008.4,13770.0],[16013.0,13769.4],[16017.7,13769.1],[16022.8,13768.8],[16027.8,13768.4],[16032.9,13768.1],[16037.9,13767.8],[16042.9,13767.3],[16047.9,13766.6],[16052.8,13765.8],[16057.1,13765.0],[16061.5,13764.4],[16066.4,13763.6],[16071.4,13762.9],[16076.3,13762.1],[16081.2,13761.4],[16086.2,13760.6],[16091.1,13759.9],[16096.1,13759.1],[16100.8,13758.4],[16105.4,13757.8],[16110.3,13757.2],[16115.3,13756.7],[16120.2,13755.9],[16125.2,13755.0],[16130.1,13754.0],[16135.0,13752.8],[16139.8,13751.4],[16144.7,13750.1],[16149.4,13748.7],[16154.1,13747.5],[16158.9,13746.4],[16163.9,13745.3],[16168.8,13744.5],[16173.7,13743.8],[16178.3,13743.3],[16183.0,13743.3],[16188.0,13743.2],[16193.0,13743.1],[16198.0,13743.1],[16202.7,13743.0],[16207.3,13743.2],[16212.2,13743.5],[16217.2,13743.8],[16222.2,13744.1],[16227.1,13744.5],[16231.6,13745.1],[16236.3,13746.0],[16241.2,13747.1],[16246.0,13748.3],[16250.9,13749.5],[16255.4,13750.6],[16259.8,13752.0],[16264.5,13753.5],[16269.3,13755.0],[16274.1,13756.3],[16278.8,13757.5],[16283.1,13758.5],[16287.5,13759.8],[16292.4,13761.1],[16297.2,13762.4],[16302.0,13763.8],[16306.4,13765.0],[16310.6,13766.4],[16315.2,13768.0],[16319.9,13769.7],[16324.6,13771.4],[16329.2,13773.0],[16333.3,13774.5],[16337.5,13776.4],[16342.1,13778.4],[16346.7,13780.4],[16351.3,13782.4],[16355.5,13784.2],[16359.4,13786.2],[16363.8,13788.4],[16368.2,13790.8],[16372.6,13793.1],[16376.9,13795.3],[16380.8,13797.4],[16384.7,13799.9],[16389.0,13802.5],[16393.3,13805.0],[16397.7,13807.4],[16401.7,13809.5],[16405.6,13811.7],[16410.0,13814.1],[16414.3,13816.6],[16418.7,13819.0],[16423.0,13821.4],[16427.0,13823.7],[16430.9,13826.4],[16435.0,13829.3],[16439.0,13832.3],[16442.9,13835.4],[16446.5,13838.4],[16449.8,13841.6],[16453.4,13845.0],[16457.0,13848.4],[16460.7,13851.9],[16464.2,13855.2],[16467.4,13858.5],[16470.6,13862.0],[16474.0,13865.7],[16477.4,13869.4],[16480.7,13873.1],[16483.9,13876.5],[16486.8,13880.1],[16489.8,13884.0],[16492.9,13888.0],[16496.0,13891.9],[16499.0,13895.7],[16501.8,13899.4],[16504.5,13903.3],[16507.3,13907.4],[16510.1,13911.6],[16512.9,13915.7],[16515.5,13919.6],[16517.9,13923.5],[16520.4,13927.8],[16522.9,13932.1],[16525.4,13936.4],[16527.9,13940.6],[16530.1,13944.7],[16532.2,13949.0],[16534.4,13953.4],[16536.6,13957.9],[16538.8,13962.4],[16540.9,13966.6],[16542.6,13970.8],[16544.5,13975.4],[16546.4,13980.1],[16548.3,13984.7],[16550.1,13989.2],[16551.7,13993.5],[16553.2,13998.0],[16554.8,14002.8],[16556.3,14007.5],[16557.9,14012.3],[16559.3,14016.7],[16560.5,14021.2],[16561.7,14026.0],[16562.9,14030.8],[16564.1,14035.7],[16565.3,14040.4],[16566.3,14044.9],[16567.1,14049.6],[16568.0,14054.5],[16568.9,14059.4],[16569.8,14064.3],[16570.6,14068.9],[16571.1,14073.5],[16571.6,14078.4],[16572.2,14083.4],[16572.7,14088.4],[16573.2,14093.2],[16573.5,14097.8],[16573.7,14102.6],[16573.9,14107.6],[16574.1,14112.6],[16574.2,14117.6],[16574.4,14122.2],[16574.3,14126.8],[16574.1,14131.8],[16573.9,14136.8],[16573.7,14141.8],[16573.6,14146.6],[16573.3,14151.2],[16572.8,14156.0],[16572.2,14160.9],[16571.7,14165.9],[16571.2,14170.9],[16570.6,14176.6],[16571.0,14176.1],[16570.3,14180.3],[16569.5,14185.2],[16568.8,14190.1],[16568.0,14195.1],[16567.2,14200.0],[16566.4,14205.0],[16565.6,14209.9],[16564.8,14214.8],[16564.1,14219.8],[16563.3,14224.7],[16562.5,14229.7],[16561.7,14234.6],[16560.9,14239.5],[16560.1,14244.5],[16559.4,14249.4],[16558.6,14254.3],[16557.8,14259.3],[16557.0,14264.2],[16556.2,14269.2],[16555.5,14274.1],[16554.7,14279.0],[16553.9,14284.0],[16553.1,14288.9],[16552.3,14293.9],[16551.5,14298.8],[16550.8,14303.7],[16550.0,14308.7],[16549.2,14313.6],[16548.4,14318.5],[16547.6,14323.5],[16546.8,14328.4],[16546.1,14333.4],[16545.3,14338.3],[16544.5,14343.2],[16543.7,14348.2],[16542.9,14352.9],[16542.0,14357.6],[16541.1,14362.6],[16540.1,14367.5],[16539.2,14372.4],[16538.2,14377.3],[16537.3,14382.2],[16536.3,14387.1],[16535.3,14392.0],[16534.4,14396.9],[16533.4,14401.8],[16532.5,14406.7],[16531.5,14411.6],[16530.6,14416.5],[16529.6,14421.4],[16528.7,14426.4],[16527.7,14431.3],[16526.8,14436.2],[16525.8,14441.1],[16524.9,14446.0],[16523.9,14450.9],[16522.9,14455.8],[16522.0,14460.7],[16521.0,14465.6],[16520.1,14470.5],[16519.1,14475.4],[16518.2,14480.3],[16517.6,14485.3],[16516.7,14490.2],[16515.7,14495.1],[16514.8,14500.1],[16513.8,14505.0],[16512.4,14509.8],[16511.9,14514.8],[16510.9,14519.7],[16510.0,14524.5],[16509.0,14529.3],[16507.9,14534.0],[16506.4,14538.8],[16505.7,14543.7],[16504.6,14548.6],[16503.4,14553.5],[16502.3,14558.4],[16501.2,14563.2],[16500.1,14568.1],[16499.3,14573.1],[16498.6,14578.0],[16497.5,14582.9],[16496.3,14587.8],[16494.8,14592.6],[16493.3,14597.3],[16492.2,14602.2],[16491.1,14607.1],[16489.7,14611.9],[16488.3,14616.7],[16487.1,14621.6],[16486.0,14626.4],[16485.3,14631.4],[16484.8,14636.4],[16483.6,14641.3],[16482.4,14646.1],[16480.9,14650.9],[16479.8,14655.8],[16479.1,14660.8],[16478.7,14665.8],[16477.6,14670.7],[16476.1,14675.5],[16474.6,14680.2],[16472.7,14684.9],[16471.5,14689.8],[16470.4,14694.7],[16469.3,14699.4],[16468.2,14703.8],[16467.3,14708.1],[16466.1,14712.3],[16464.6,14716.4],[16463.2,14720.6],[16460.5,14724.1],[16457.8,14727.6],[16455.0,14730.9],[16452.3,14734.3],[16449.0,14737.3],[16445.8,14740.3],[16441.7,14742.1],[16437.1,14743.0],[16432.6,14743.3],[16428.2,14743.6],[16424.1,14744.0],[16420.1,14744.5],[16416.2,14745.2],[16412.3,14745.9],[16408.4,14746.6],[16404.4,14747.0],[16400.4,14747.4],[16396.2,14747.4],[16392.1,14747.2],[16388.0,14746.6],[16383.8,14745.8],[16379.4,14744.5],[16374.8,14742.9],[16370.1,14741.2],[16365.5,14739.3],[16360.8,14737.4],[16356.2,14735.4],[16351.6,14733.5],[16347.0,14731.5],[16342.4,14729.6],[16337.8,14727.6],[16333.2,14725.7],[16328.6,14723.7],[16324.0,14721.8],[16319.4,14719.8],[16314.8,14717.8],[16310.2,14715.9],[16305.6,14713.9],[16301.0,14712.0],[16296.4,14710.0],[16291.8,14708.1],[16287.2,14706.1],[16282.6,14704.2],[16278.0,14702.2],[16273.2,14700.2],[16268.4,14698.3],[16263.7,14696.5],[16259.0,14694.7],[16254.4,14692.9],[16249.7,14691.2],[16245.0,14689.4],[16240.4,14687.6],[16235.7,14685.8],[16231.0,14684.0],[16226.4,14682.2],[16221.7,14680.4],[16217.0,14678.6],[16212.4,14676.8],[16207.7,14675.0],[16203.0,14673.2],[16198.4,14671.4],[16193.7,14669.7],[16189.0,14667.9],[16184.4,14666.1],[16179.7,14664.3],[16174.9,14662.9],[16170.1,14661.4],[16165.3,14659.6],[16160.4,14657.9],[16155.6,14656.2],[16151.0,14654.2],[16146.3,14652.6],[16141.4,14651.4],[16136.7,14649.7],[16132.0,14648.1],[16127.3,14646.5],[16122.7,14644.5],[16117.9,14642.8],[16113.1,14641.6],[16108.3,14640.0],[16103.6,14638.3],[16098.9,14636.7],[16094.3,14634.7],[16089.6,14633.1],[16084.7,14631.8],[16080.0,14630.2],[16075.5,14627.8],[16070.9,14625.8],[16066.3,14623.8],[16061.6,14622.2],[16056.5,14620.9],[16051.3,14619.7],[16046.4,14617.5],[16041.2,14616.2],[16036.0,14614.7],[16030.6,14613.8],[16025.2,14613.9],[16019.8,14614.0],[16014.5,14612.9],[16009.1,14612.6],[16003.7,14612.6],[15998.4,14612.7],[15993.0,14613.5],[15987.8,14614.7],[15982.3,14614.2],[15977.0,14614.6],[15971.6,14615.6],[15966.4,14616.9],[15961.1,14617.8],[15956.1,14619.8],[15950.2,14619.5],[15945.0,14621.1],[15940.1,14623.5],[15935.4,14626.5],[15930.8,14629.2],[15926.5,14632.8],[15921.8,14635.1],[15917.5,14637.6],[15913.3,14640.0],[15909.7,14642.9],[15905.9,14645.6],[15901.6,14647.5],[15897.2,14648.9],[15892.9,14650.4],[15888.4,14651.8],[15884.0,14653.1],[15879.6,14654.6],[15875.0,14655.1],[15870.3,14655.1],[15865.7,14655.3],[15861.2,14655.7],[15856.6,14656.0],[15852.1,14656.5],[15847.5,14656.8],[15842.9,14656.2],[15838.4,14654.8],[15834.0,14653.3],[15829.8,14651.6],[15825.6,14649.7],[15821.4,14648.3],[15817.0,14647.3],[15812.7,14646.3],[15808.4,14645.2],[15804.0,14644.1],[15799.6,14642.8],[15795.3,14641.4],[15791.1,14639.8],[15786.8,14638.0],[15783.2,14635.2],[15780.2,14631.6],[15777.9,14627.1],[15776.5,14621.9],[15776.0,14615.9],[15775.8,14610.1],[15775.9,14604.3],[15776.4,14598.7],[15777.1,14593.1],[15777.5,14588.3],[15777.5,14584.1],[15776.9,14580.5],[15775.9,14577.3],[15774.2,14574.5],[15772.3,14571.1],[15769.9,14566.7],[15767.4,14562.2],[15764.0,14556.4],[15760.5,14550.8],[15757.0,14545.6],[15753.0,14540.1],[15749.3,14535.2],[15745.1,14530.0],[15740.4,14525.9],[15734.7,14522.0],[15728.3,14519.3],[15721.6,14517.4],[15714.0,14516.3],[15706.8,14515.7],[15699.5,14515.2],[15692.4,14515.2],[15685.3,14515.3],[15678.8,14515.1],[15672.9,14514.3],[15667.3,14513.1],[15662.2,14511.4],[15657.4,14509.0],[15652.6,14506.8],[15647.7,14504.6],[15642.7,14502.8],[15637.7,14500.9],[15632.5,14499.4],[15627.5,14497.9],[15622.3,14496.6],[15617.1,14495.5],[15611.8,14494.4],[15606.6,14493.6],[15601.3,14492.9],[15595.9,14492.4],[15590.7,14492.1],[15585.3,14491.9],[15580.1,14491.9],[15574.9,14491.9],[15569.7,14492.1],[15564.7,14492.3],[15559.7,14492.5],[15554.7,14492.6],[15549.7,14492.7],[15544.7,14492.7],[15539.9,14492.5],[15535.1,14492.1],[15530.1,14491.5],[15525.1,14491.0],[15520.2,14490.4],[15515.8,14489.8],[15511.2,14488.9],[15506.3,14488.1],[15501.3,14487.4],[15496.7,14486.9],[15492.3,14486.2],[15487.6,14485.5],[15482.6,14484.8],[15477.8,14484.1],[15473.4,14483.4],[15469.0,14482.5],[15464.1,14481.4],[15459.2,14480.3],[15454.7,14479.4],[15450.4,14478.2],[15445.8,14476.8],[15441.0,14475.4],[15436.3,14474.0],[15432.1,14472.7],[15427.8,14471.2],[15423.2,14469.4],[15418.5,14467.7],[15414.1,14466.0],[15410.1,14464.3],[15405.7,14462.3],[15401.2,14460.2],[15396.7,14458.2],[15392.7,14456.3],[15388.7,14454.1],[15384.3,14451.7],[15379.9,14449.4],[15375.7,14447.4],[15371.8,14445.3],[15367.5,14443.1],[15363.0,14440.9],[15358.6,14438.7],[15354.5,14436.6],[15350.4,14434.3],[15346.1,14431.8],[15341.8,14429.1],[15337.9,14426.5],[15334.2,14423.8],[15330.4,14420.7],[15326.7,14417.4],[15322.9,14414.1],[15319.3,14411.0],[15315.8,14407.7],[15312.1,14404.3],[15308.5,14400.8],[15304.8,14397.4],[15301.1,14394.0],[15297.5,14390.6],[15293.8,14387.2],[15290.2,14383.8],[15286.5,14380.4],[15282.9,14377.0],[15279.2,14373.6],[15275.5,14370.2],[15271.9,14366.7],[15268.2,14363.3],[15264.6,14359.9],[15260.9,14356.5],[15257.3,14353.1],[15253.6,14349.7],[15249.8,14346.2],[15245.9,14342.7],[15242.1,14339.4],[15238.3,14336.2],[15234.5,14332.9],[15230.7,14329.7],[15226.9,14326.4],[15223.1,14323.1],[15219.3,14319.9],[15215.5,14316.6],[15212.2,14312.6],[15208.9,14307.8],[15206.1,14302.6],[15204.0,14296.9],[15202.5,14290.6],[15200.9,14284.2],[15199.3,14277.9],[15197.8,14271.5],[15196.2,14265.2],[15194.1,14259.5],[15191.6,14254.5],[15187.3,14249.3],[15181.8,14244.9],[15177.2,14242.0],[15172.9,14239.4],[15168.7,14236.8],[15164.2,14234.6],[15158.5,14234.4],[15152.9,14233.8],[15147.4,14233.3],[15142.3,14232.0],[15137.2,14230.8],[15134.7,14227.9],[15134.3,14227.2],[15135.0,14227.3],[15135.0,14228.0],[15135.3,14228.5],[15135.6,14229.1],[15136.1,14229.6],[15136.6,14230.2],[15135.7,14230.8],[15133.4,14230.2],[15130.9,14224.8],[15127.9,14215.5],[15123.2,14206.6],[15118.1,14199.1],[15113.8,14192.4],[15109.7,14186.4],[15105.9,14180.5],[15102.0,14174.7],[15098.1,14168.6],[15093.3,14163.0],[15089.1,14158.1],[15085.0,14154.8],[15080.4,14152.7],[15075.1,14152.0],[15069.8,14151.4],[15064.2,14151.2],[15059.0,14150.2],[15054.2,14148.5],[15049.8,14146.1],[15045.4,14143.7],[15041.1,14141.3],[15036.7,14138.8],[15032.3,14136.4],[15027.9,14134.0],[15023.5,14131.5],[15018.4,14128.8],[15012.4,14126.5],[15006.0,14125.0],[14999.5,14124.4],[14993.0,14124.8],[14986.5,14126.1],[14980.4,14128.3],[14974.5,14131.3],[14969.2,14135.1],[14964.7,14139.4],[14961.5,14143.0],[14958.8,14145.4],[14956.0,14147.4],[14952.9,14148.9],[14949.6,14149.9],[14946.2,14150.5],[14942.8,14150.6],[14939.4,14150.2],[14936.1,14149.3],[14932.7,14147.8],[14928.8,14145.7],[14924.5,14143.3],[14920.1,14140.9],[14915.7,14138.5],[14911.4,14136.0],[14907.0,14133.6],[14902.6,14131.2],[14898.2,14128.8],[14893.9,14126.3],[14889.5,14123.9],[14885.1,14121.5],[14880.8,14119.1],[14876.6,14116.7],[14872.4,14114.2],[14868.1,14111.7],[14864.1,14109.2],[14860.3,14106.6],[14856.4,14103.6],[14852.6,14100.5],[14849.1,14097.5],[14845.8,14094.1],[14842.3,14090.6],[14839.0,14087.2],[14836.0,14083.8],[14832.9,14080.1],[14829.5,14076.4],[14826.5,14073.1],[14823.6,14069.6],[14820.3,14065.9],[14817.1,14062.5],[14814.2,14059.1],[14811.2,14055.4],[14808.1,14051.5],[14805.3,14048.1],[14802.7,14044.4],[14799.9,14040.3],[14797.2,14036.5],[14794.7,14032.8],[14792.3,14028.7],[14789.7,14024.4],[14787.4,14020.6],[14785.4,14016.6],[14783.2,14012.2],[14781.0,14008.0],[14779.1,14004.0],[14777.3,13999.6],[14775.3,13995.0],[14773.6,13990.9],[14772.1,13986.7],[14770.5,13982.0],[14769.0,13977.5],[14767.7,13973.3],[14766.4,13968.7],[14765.1,13963.9],[14764.0,13959.6],[14763.1,13955.2],[14762.2,13950.4],[14761.3,13945.7],[14760.5,13941.3],[14760.0,13936.7],[14759.4,13931.7],[14758.8,13927.2],[14758.5,13922.8],[14758.3,13917.9],[14758.0,13913.1],[14757.9,13908.7],[14758.0,13904.1],[14758.0,13899.7],[14758.2,13895.2],[14758.3,13890.7],[14758.6,13886.2],[14758.8,13881.6],[14759.2,13877.1],[14759.7,13872.5],[14760.5,13868.0],[14761.3,13863.4],[14762.5,13859.0],[14763.9,13854.5],[14765.5,13850.2],[14767.4,13846.0],[14769.4,13841.9],[14771.8,13837.8],[14774.1,13833.8],[14776.7,13830.0],[14779.2,13826.1],[14782.0,13822.5],[14784.9,13818.8],[14787.9,13815.3],[14791.1,13811.8],[14794.3,13808.5],[14797.6,13805.3],[14801.1,13802.2],[14804.7,13799.2],[14808.2,13796.3],[14812.0,13793.6],[14815.8,13790.9],[14819.7,13788.5],[14823.7,13786.1],[14827.8,13783.9],[14831.9,13781.8],[14836.1,13779.9],[14840.5,13778.0],[14845.0,13776.2],[14849.5,13774.4],[14854.2,13772.6],[14859.2,13771.8],[14864.7,13771.9],[14870.5,13773.1],[14875.7,13772.8],[14880.8,13772.1],[14885.5,13770.4],[14890.0,13768.1],[14894.1,13764.7],[14897.9,13760.7],[14901.6,13756.6],[14905.4,13752.6],[14909.3,13748.5],[14913.3,13744.7],[14918.4,13743.8],[14924.1,13743.5],[14929.9,13743.2],[14935.0,13741.5],[14939.5,13738.5],[14943.4,13734.7],[14947.3,13730.9],[14951.2,13727.2],[14955.2,13723.8],[14959.1,13720.3],[14962.9,13716.7],[14966.4,13712.7],[14969.6,13708.5],[14973.7,13705.3],[14977.3,13701.5],[14980.8,13697.7],[14984.3,13693.8],[14987.8,13690.0],[14991.7,13686.5],[14995.8,13682.9],[14999.4,13679.1],[15003.4,13675.2],[15007.1,13671.3],[15010.1,13666.8],[15012.6,13662.0],[15015.3,13657.5],[15017.6,13652.5],[15018.5,13647.2],[15019.6,13641.8],[15021.0,13636.6],[15022.3,13631.6],[15023.1,13626.2],[15023.2,13620.9],[15023.4,13615.5],[15023.6,13610.2],[15023.7,13605.1]]],["#7d848c",0.9,"ST-44 Leitplanke, doppelt (Fangzaun an Tribünen und Zuschauerhang)",[[16592.9,14178.0],[16592.0,14183.7],[16591.3,14188.7],[16590.5,14193.6],[16589.7,14198.5],[16588.9,14203.5],[16588.1,14208.4],[16587.4,14213.3],[16586.6,14218.3],[16585.8,14223.2],[16585.0,14228.2],[16584.2,14233.1],[16583.4,14238.0],[16582.7,14243.0],[16581.9,14247.9],[16581.1,14252.9],[16580.3,14257.8],[16579.5,14262.7],[16578.7,14267.7],[16578.0,14272.6],[16577.2,14277.5],[16576.4,14282.5],[16575.6,14287.4],[16574.8,14292.4],[16574.1,14297.3],[16573.3,14302.2],[16572.5,14307.2],[16571.7,14312.1],[16570.9,14317.1],[16570.1,14322.0],[16569.4,14326.9],[16568.6,14331.9],[16567.8,14336.8],[16567.0,14341.7],[16566.2,14346.7],[16565.4,14351.6],[16564.6,14356.8],[16563.6,14361.8],[16562.7,14366.7],[16561.7,14371.7],[16560.8,14376.6],[16559.8,14381.5],[16558.9,14386.4],[16557.9,14391.3],[16556.9,14396.2],[16556.0,14401.1],[16555.0,14406.0],[16554.1,14410.9],[16553.1,14415.8],[16552.2,14420.7],[16551.2,14425.6],[16550.3,14430.6],[16549.3,14435.5],[16548.4,14440.4],[16547.4,14445.3],[16546.4,14450.2],[16545.5,14455.1],[16544.5,14460.0],[16543.6,14464.9],[16542.6,14469.8],[16541.7,14474.7],[16540.7,14479.6],[16539.8,14484.5],[16538.8,14489.5],[16537.9,14494.4],[16536.9,14499.3],[16536.0,14504.2],[16535.0,14509.1],[16534.0,14514.0],[16533.1,14518.9],[16532.1,14523.8],[16531.2,14528.8],[16530.1,14533.9],[16529.0,14538.9],[16527.8,14543.7],[16526.7,14548.6],[16525.6,14553.5],[16524.5,14558.3],[16523.3,14563.2],[16522.2,14568.1],[16521.1,14573.0],[16520.0,14577.8],[16518.8,14582.7],[16517.7,14587.6],[16516.6,14592.5],[16515.5,14597.3],[16514.4,14602.2],[16513.2,14607.1],[16513.7,14612.3],[16515.7,14617.9],[16518.5,14623.7],[16521.3,14629.4],[16523.6,14635.1],[16524.4,14640.4],[16523.3,14645.3],[16521.8,14650.1],[16519.9,14654.8],[16518.3,14659.6],[16516.4,14664.3],[16514.9,14669.0],[16513.0,14673.7],[16511.1,14678.4],[16509.2,14683.1],[16507.7,14687.9],[16506.2,14692.7],[16504.3,14697.4],[16502.8,14702.2],[16501.2,14707.2],[16499.3,14712.8],[16496.7,14718.5],[16494.4,14724.4],[16492.0,14730.4],[16489.6,14736.4],[16487.4,14742.7],[16485.4,14749.4],[16483.2,14756.4],[16480.6,14763.7],[16478.1,14771.9],[16475.1,14780.3],[16472.0,14789.7],[16468.5,14800.1],[16464.5,14812.0],[16458.8,14822.5],[16451.6,14831.6],[16443.0,14838.7],[16433.0,14841.8],[16422.4,14840.2],[16412.0,14836.1],[16402.3,14829.7],[16393.6,14821.0],[16386.0,14811.9],[16379.5,14802.4],[16374.2,14792.6],[16370.2,14782.7],[16367.0,14774.5],[16364.2,14768.0],[16360.8,14763.0],[16356.9,14759.6],[16352.3,14757.6],[16347.6,14755.7],[16343.0,14753.7],[16338.4,14751.8],[16333.8,14749.8],[16329.2,14747.9],[16324.6,14745.9],[16320.0,14744.0],[16315.4,14742.0],[16310.8,14740.1],[16306.2,14738.1],[16301.6,14736.1],[16297.0,14734.2],[16292.4,14732.2],[16287.8,14730.3],[16283.2,14728.3],[16278.6,14726.4],[16274.0,14724.4],[16269.4,14722.5],[16265.0,14720.6],[16260.5,14718.9],[16255.8,14717.1],[16251.2,14715.3],[16246.5,14713.5],[16241.8,14711.7],[16237.2,14709.9],[16232.5,14708.1],[16227.8,14706.3],[16223.2,14704.5],[16218.5,14702.7],[16213.8,14700.9],[16209.1,14699.1],[16204.5,14697.4],[16199.8,14695.6],[16195.1,14693.8],[16190.5,14692.0],[16185.8,14690.2],[16181.1,14688.4],[16176.5,14686.6],[16171.8,14684.8],[16167.1,14683.0],[16162.5,14681.2],[16158.0,14679.5],[16153.4,14677.9],[16148.7,14676.3],[16144.0,14674.7],[16139.3,14673.0],[16134.5,14671.4],[16129.8,14669.8],[16125.1,14668.2],[16120.3,14666.5],[16115.6,14664.9],[16110.9,14663.3],[16106.2,14661.6],[16101.4,14660.0],[16096.7,14658.4],[16092.0,14656.8],[16087.3,14655.1],[16082.5,14653.5],[16077.8,14651.9],[16073.1,14650.2],[16068.3,14648.7],[16063.5,14647.3],[16058.7,14646.0],[16053.8,14644.8],[16049.1,14643.8],[16044.5,14643.0],[16039.9,14642.2],[16035.4,14641.7],[16030.8,14641.3],[16026.4,14641.0],[16021.8,14640.7],[16017.4,14640.4],[16012.9,14640.2],[16008.5,14640.0],[16004.0,14640.0],[15999.5,14640.1],[15995.1,14640.4],[15990.6,14640.8],[15986.2,14641.3],[15981.7,14642.0],[15977.4,14642.8],[15973.0,14643.9],[15968.7,14644.9],[15964.3,14646.2],[15960.0,14647.3],[15955.8,14648.6],[15951.4,14649.9],[15947.1,14651.3],[15942.7,14652.7],[15938.5,14654.4],[15934.5,14657.0],[15930.7,14660.5],[15927.2,14664.9],[15923.7,14670.3],[15920.2,14676.4],[15916.5,14682.6],[15912.4,14688.7],[15908.0,14694.9],[15903.2,14700.8],[15897.9,14705.9],[15892.0,14709.9],[15885.8,14712.9],[15879.3,14714.8],[15872.6,14715.7],[15865.8,14715.9],[15859.0,14715.2],[15852.3,14713.7],[15845.7,14712.0],[15839.2,14709.7],[15833.0,14707.1],[15826.7,14705.1],[15820.5,14703.4],[15814.5,14701.3],[15808.4,14699.5],[15802.3,14697.8],[15796.3,14695.8],[15790.6,14692.8],[15785.5,14688.8],[15780.9,14683.9],[15776.9,14678.1],[15773.6,14671.6],[15770.7,14665.1],[15767.6,14659.3],[15764.3,14654.4],[15760.7,14650.0],[15756.6,14646.4],[15752.1,14643.3],[15747.7,14640.1],[15743.4,14636.6],[15739.1,14633.0],[15735.1,14629.3],[15731.2,14625.3],[15727.5,14621.1],[15724.1,14616.7],[15721.0,14612.1],[15718.1,14607.3],[15715.5,14602.6],[15713.0,14598.3],[15710.6,14593.9],[15708.5,14590.1],[15706.0,14586.3],[15703.5,14582.5],[15700.9,14578.9],[15698.1,14575.2],[15695.3,14571.8],[15692.4,14568.2],[15689.6,14564.8],[15686.6,14561.4],[15683.7,14557.8],[15680.7,14554.4],[15677.5,14551.0],[15674.3,14547.7],[15670.9,14544.5],[15667.5,14541.3],[15663.9,14538.5],[15660.1,14535.7],[15656.2,14533.3],[15652.1,14530.9],[15648.0,14528.8],[15643.7,14526.9],[15639.4,14525.0],[15635.1,14523.4],[15630.7,14521.8],[15626.3,14520.4],[15621.7,14519.1],[15617.3,14518.0],[15612.6,14517.0],[15608.1,14516.1],[15603.5,14515.4],[15598.9,14514.7],[15594.3,14514.4],[15589.5,14514.0],[15584.9,14513.9],[15580.2,14513.9],[15575.3,14513.9],[15570.5,14514.1],[15565.5,14514.3],[15560.5,14514.5],[15555.5,14514.6],[15550.6,14515.9],[15545.6,14518.2],[15540.5,14521.6],[15535.2,14525.9],[15530.1,14531.2],[15525.1,14536.5],[15519.9,14541.9],[15513.3,14547.1],[15506.7,14552.0],[15501.4,14555.9],[15496.2,14558.7],[15489.6,14560.4],[15482.5,14560.6],[15476.8,14559.8],[15471.9,14559.1],[15466.6,14558.3],[15459.6,14557.2],[15453.0,14555.7],[15448.1,14554.7],[15443.2,14553.6],[15436.9,14552.2],[15430.1,14550.4],[15424.6,14548.8],[15419.8,14547.4],[15414.7,14545.9],[15407.9,14543.7],[15401.6,14541.4],[15396.9,14539.7],[15392.2,14537.9],[15386.2,14535.6],[15379.7,14532.8],[15374.5,14530.5],[15369.9,14528.4],[15365.1,14526.2],[15358.6,14523.1],[15352.7,14519.9],[15348.3,14517.5],[15344.5,14514.2],[15339.9,14509.2],[15335.7,14502.9],[15333.3,14496.3],[15331.9,14489.1],[15330.4,14481.7],[15328.2,14473.9],[15326.7,14466.0],[15325.9,14458.8],[15324.4,14452.4],[15322.1,14446.6],[15319.2,14441.5],[15316.0,14437.3],[15312.2,14434.0],[15308.4,14430.7],[15304.5,14427.3],[15300.8,14423.8],[15297.1,14420.3],[15293.4,14416.9],[15289.8,14413.5],[15286.1,14410.1],[15282.5,14406.7],[15278.8,14403.3],[15275.2,14399.9],[15271.5,14396.5],[15267.8,14393.1],[15264.2,14389.7],[15260.5,14386.2],[15256.9,14382.8],[15253.2,14379.4],[15249.6,14376.0],[15245.9,14372.6],[15242.3,14369.2],[15238.6,14365.8],[15235.1,14362.5],[15231.5,14359.4],[15227.7,14356.1],[15223.9,14352.9],[15220.1,14349.6],[15216.3,14346.4],[15212.5,14343.1],[15208.8,14339.8],[15205.0,14336.6],[15201.2,14333.3],[15196.9,14330.8],[15192.4,14329.3],[15187.2,14328.6],[15181.2,14328.4],[15174.6,14328.9],[15168.1,14329.4],[15161.6,14329.8],[15155.1,14330.3],[15148.5,14330.8],[15142.5,14330.6],[15137.0,14329.7],[15133.2,14329.0],[15130.2,14328.1],[15126.3,14325.7],[15122.0,14323.1],[15117.7,14320.5],[15113.4,14317.9],[15109.2,14315.3],[15104.9,14312.7],[15100.6,14310.1],[15096.4,14307.5],[15092.1,14305.0],[15086.4,14301.4],[15078.1,14295.4],[15069.4,14287.2],[15062.0,14277.9],[15056.0,14267.6],[15051.5,14256.5],[15048.6,14244.9],[15047.4,14233.1],[15047.9,14221.2],[15049.8,14210.1],[15051.4,14204.9],[15051.3,14205.6],[15051.2,14207.6],[15052.1,14209.4],[15053.5,14210.9],[15054.9,14212.1],[15057.1,14212.5],[15059.8,14211.9],[15062.2,14210.6],[15063.9,14208.0],[15063.7,14203.1],[15061.6,14197.1],[15059.2,14191.0],[15056.9,14184.9],[15054.2,14179.5],[15051.0,14174.8],[15047.5,14170.9],[15043.5,14167.8],[15039.1,14165.3],[15034.8,14162.9],[15030.4,14160.5],[15026.0,14158.1],[15021.7,14155.6],[15017.3,14153.2],[15013.0,14150.8],[15009.2,14148.8],[15005.9,14147.5],[15002.6,14146.7],[14999.2,14146.4],[14995.7,14146.6],[14992.4,14147.3],[14989.1,14148.4],[14986.1,14150.0],[14983.3,14152.0],[14980.6,14154.7],[14977.1,14158.5],[14972.4,14162.8],[14966.9,14166.4],[14961.0,14169.3],[14954.8,14171.3],[14948.3,14172.4],[14941.8,14172.5],[14935.3,14171.8],[14928.9,14170.1],[14923.1,14167.7],[14918.2,14165.0],[14913.8,14162.6],[14909.4,14160.1],[14905.1,14157.7],[14900.7,14155.3],[14896.3,14152.9],[14891.9,14150.4],[14887.6,14148.0],[14883.2,14145.6],[14878.8,14143.2],[14874.4,14140.7],[14870.0,14138.3],[14865.5,14135.8],[14861.1,14133.1],[14856.8,14130.5],[14852.3,14127.8],[14847.1,14125.9],[14841.4,14125.1],[14835.0,14125.3],[14827.3,14126.1],[14818.8,14127.5],[14810.8,14129.4],[14802.2,14130.7],[14793.0,14131.2],[14784.4,14132.0],[14777.1,14132.2],[14769.2,14130.1],[14762.5,14126.6],[14758.1,14123.9],[14753.8,14119.2],[14749.0,14113.6],[14745.1,14108.9],[14741.9,14104.9],[14737.3,14099.2],[14733.1,14093.2],[14730.2,14089.1],[14726.6,14084.0],[14722.6,14077.7],[14719.4,14072.5],[14716.9,14068.2],[14713.1,14061.8],[14709.7,14055.2],[14707.4,14050.8],[14704.6,14045.3],[14701.5,14038.6],[14699.0,14032.8],[14697.1,14028.2],[14694.3,14021.5],[14691.8,14014.5],[14690.1,14009.7],[14688.2,14003.9],[14686.0,13996.9],[14684.3,13990.7],[14683.0,13985.9],[14681.2,13978.9],[14679.7,13971.7],[14678.7,13966.6],[14677.6,13960.7],[14676.4,13953.4],[14675.6,13947.0],[14675.0,13942.1],[14674.2,13935.0],[14674.1,13927.5],[14674.6,13922.3],[14675.5,13916.3],[14677.3,13909.0],[14679.8,13902.1],[14682.1,13895.0],[14684.7,13888.4],[14688.0,13881.7],[14692.2,13875.4],[14697.3,13869.6],[14703.9,13864.3],[14711.4,13859.8],[14719.3,13855.6],[14727.2,13852.0],[14734.0,13848.3],[14739.6,13844.6],[14744.2,13840.6],[14747.6,13836.3],[14750.1,13831.5],[14752.7,13826.8],[14755.4,13822.2],[14758.4,13817.7],[14761.4,13813.3],[14764.6,13809.0],[14767.9,13804.8],[14771.5,13800.7],[14775.0,13796.8],[14778.8,13792.9],[14782.6,13789.2],[14786.6,13785.6],[14790.7,13782.2],[14794.9,13778.8],[14799.3,13775.7],[14803.7,13772.6],[14808.2,13769.8],[14812.8,13767.0],[14817.6,13764.5],[14822.3,13762.0],[14827.2,13759.8],[14832.0,13757.7],[14836.8,13755.7],[14841.5,13753.9],[14846.2,13752.1],[14850.8,13750.2],[14855.4,13748.1],[14859.9,13746.0],[14864.4,13743.8],[14868.9,13741.4],[14873.3,13739.1],[14877.8,13736.8],[14882.2,13734.4],[14886.7,13732.1],[14891.2,13729.9],[14895.7,13727.7],[14900.2,13725.8],[14904.5,13723.9],[14909.0,13722.0],[14913.1,13720.2],[14917.0,13718.2],[14921.2,13716.0],[14925.0,13713.8],[14929.1,13711.4],[14932.8,13709.0],[14936.5,13706.4],[14940.3,13703.8],[14943.8,13701.0],[14947.4,13698.1],[14950.8,13695.2],[14954.1,13692.1],[14957.5,13688.9],[14960.6,13685.7],[14963.8,13682.3],[14966.8,13679.1],[14969.8,13675.6],[14973.0,13672.2],[14975.9,13668.9],[14979.1,13665.3],[14982.0,13661.8],[14984.9,13658.1],[14987.7,13654.4],[14990.3,13650.6],[14992.9,13646.6],[14995.1,13642.5],[14997.1,13638.2],[14999.0,13634.0],[15000.5,13629.6],[15002.1,13625.1],[15003.4,13620.7],[15004.6,13616.0],[15005.8,13611.6],[15006.7,13607.0],[15007.6,13602.3],[15008.3,13597.8],[15008.8,13593.0],[15009.3,13588.4],[15009.5,13583.8],[15009.8,13579.0],[15009.8,13574.4],[15009.7,13569.6],[15009.5,13565.0],[15009.1,13560.4],[15008.7,13555.6],[15008.0,13551.1],[15007.2,13546.3],[15006.4,13541.4],[15005.6,13536.5],[15004.7,13531.6],[15003.8,13526.7],[15003.0,13521.8],[15002.1,13516.8],[15001.2,13511.9],[15000.4,13507.0],[14999.5,13502.1],[14998.6,13497.1],[14997.8,13492.2],[14996.9,13487.3],[14996.0,13482.3],[14995.2,13477.1],[14994.5,13472.0],[14993.9,13467.0],[14993.2,13462.0],[14992.6,13457.1],[14991.9,13452.1],[14991.3,13447.2],[14990.7,13442.2],[14988.4,13437.5],[14984.6,13432.9],[14979.1,13428.6],[14972.0,13424.4],[14963.3,13420.3],[14954.6,13415.4],[14946.0,13410.2],[14937.5,13405.9],[14929.0,13401.6],[14922.2,13397.1],[14916.9,13392.6],[14913.3,13387.8],[14911.2,13383.0],[14910.8,13378.0],[14910.4,13373.0],[14910.0,13368.0],[14909.6,13363.0],[14909.2,13357.6],[14908.6,13346.8],[14909.7,13329.5],[14913.9,13311.0],[14921.1,13293.6],[14930.9,13277.6],[14943.5,13263.3],[14958.0,13251.4],[14974.3,13242.1],[14992.1,13235.4],[15010.6,13231.9],[15029.4,13231.4],[15048.3,13234.0],[15066.2,13239.6],[15082.2,13249.5],[15095.3,13263.0],[15104.1,13278.9],[15108.4,13296.4],[15107.7,13313.5],[15098.7,13326.4],[15088.2,13335.0],[15079.2,13342.7],[15071.7,13350.0],[15065.7,13356.9],[15065.6,13362.1],[15067.3,13366.8],[15068.7,13371.6],[15070.0,13376.5],[15071.8,13381.2],[15073.1,13386.0],[15074.1,13390.9],[15075.8,13395.6],[15077.2,13400.4],[15078.1,13405.3],[15079.9,13410.0],[15081.2,13414.9],[15082.2,13419.8],[15083.5,13424.6],[15084.9,13429.4],[15085.8,13434.3],[15087.6,13439.0],[15088.9,13443.9],[15090.3,13448.7],[15092.0,13453.4],[15093.3,13458.2],[15094.3,13463.1],[15096.0,13467.8],[15097.4,13472.6],[15098.4,13477.6],[15100.1,13482.3],[15101.4,13487.1],[15102.8,13491.9],[15105.3,13496.4],[15107.8,13500.9],[15109.9,13505.5],[15112.4,13510.0],[15114.5,13514.6],[15115.9,13519.4],[15117.2,13524.2],[15118.6,13529.0],[15118.8,13534.0],[15118.9,13538.8],[15119.4,13543.6],[15120.0,13548.7],[15121.0,13553.7],[15123.1,13558.2],[15124.9,13562.9],[15126.6,13567.6],[15128.3,13572.3],[15129.7,13577.1],[15131.1,13581.9],[15132.8,13586.6],[15134.9,13591.2],[15137.0,13595.7],[15138.8,13600.4],[15140.5,13605.1],[15142.2,13609.8],[15143.6,13614.6],[15145.0,13619.4],[15146.7,13624.1],[15148.8,13628.7],[15150.9,13633.2],[15152.7,13637.9],[15154.4,13642.6],[15156.1,13647.3],[15157.5,13652.1],[15158.9,13656.9],[15161.0,13661.5],[15163.1,13666.0],[15164.8,13670.7],[15166.5,13675.4],[15168.3,13680.1],[15169.6,13684.9],[15171.0,13689.8],[15172.7,13694.5],[15174.5,13699.1],[15176.6,13703.7],[15178.3,13708.4],[15180.1,13713.1],[15181.8,13717.8],[15183.5,13722.4],[15184.9,13727.3],[15186.6,13731.9],[15188.3,13736.3],[15190.4,13740.7],[15192.5,13745.2],[15194.6,13749.7],[15196.7,13754.3],[15198.8,13758.8],[15200.9,13763.3],[15203.4,13767.7],[15205.5,13772.2],[15207.6,13776.8],[15209.7,13781.3],[15212.2,13785.6],[15214.3,13790.2],[15216.8,13794.5],[15219.3,13798.9],[15221.7,13803.3],[15223.5,13808.0],[15225.2,13812.7],[15227.3,13817.2],[15230.2,13821.4],[15233.0,13825.6],[15236.2,13829.6],[15239.4,13833.6],[15242.3,13837.8],[15244.4,13842.4],[15246.5,13846.9],[15248.6,13851.4],[15250.7,13856.0],[15252.8,13860.5],[15254.9,13865.0],[15257.1,13869.5],[15259.5,13873.9],[15261.9,13878.3],[15264.4,13882.7],[15267.0,13887.0],[15269.5,13891.3],[15272.1,13895.6],[15274.6,13900.0],[15277.2,13904.3],[15279.6,13908.7],[15281.9,13913.1],[15284.0,13917.5],[15285.9,13921.5],[15287.9,13925.2],[15290.1,13929.1],[15292.3,13932.7],[15294.8,13936.4],[15297.4,13939.8],[15300.2,13943.2],[15303.1,13946.5],[15306.1,13949.5],[15309.3,13952.6],[15312.6,13955.4],[15316.1,13958.1],[15319.5,13960.7],[15323.2,13963.1],[15326.9,13965.4],[15330.7,13967.5],[15334.6,13969.6],[15338.5,13971.3],[15342.6,13973.1],[15346.7,13974.5],[15350.9,13975.9],[15355.0,13977.1],[15359.3,13978.1],[15363.5,13979.0],[15367.9,13979.6],[15372.2,13980.3],[15376.5,13980.8],[15380.9,13981.3],[15385.3,13981.7],[15389.8,13982.1],[15394.2,13982.3],[15398.6,13981.4],[15402.8,13979.6],[15406.6,13976.8],[15410.1,13972.9],[15413.0,13968.0],[15416.2,13962.8],[15419.3,13957.4],[15423.6,13954.4],[15429.0,13954.9],[15434.8,13956.5],[15440.7,13958.2],[15446.7,13960.3],[15452.0,13960.6],[15456.5,13958.2],[15460.6,13954.8],[15465.0,13952.0],[15469.5,13949.7],[15473.8,13946.9],[15478.0,13943.8],[15482.4,13941.5],[15485.7,13939.5],[15487.2,13938.0],[15488.2,13936.9],[15489.6,13936.3],[15490.9,13935.6],[15492.5,13934.9],[15494.4,13934.0],[15497.5,13932.8],[15501.7,13929.0],[15507.5,13923.8],[15513.7,13919.5],[15519.7,13915.6],[15525.1,13911.9],[15530.1,13908.0],[15535.4,13904.4],[15540.7,13901.1],[15545.7,13898.5],[15550.0,13895.4],[15554.2,13892.3],[15558.5,13889.5],[15563.1,13887.4],[15568.1,13886.6],[15573.4,13886.5],[15578.7,13886.8],[15584.0,13886.8],[15589.0,13886.0],[15593.8,13884.4],[15598.5,13882.8],[15603.2,13881.2],[15608.0,13879.6],[15612.7,13878.0],[15617.5,13876.4],[15622.2,13874.8],[15626.9,13873.2],[15631.7,13871.6],[15636.4,13870.0],[15641.1,13868.4],[15645.9,13866.8],[15650.6,13865.2],[15655.3,13863.6],[15660.1,13862.0],[15664.8,13860.4],[15669.6,13858.8],[15674.3,13857.2],[15679.0,13855.6],[15683.8,13854.0],[15688.5,13852.4],[15693.2,13850.8],[15698.0,13849.2],[15702.7,13847.6],[15707.4,13846.0],[15712.2,13844.4],[15716.9,13842.8],[15721.7,13841.2],[15726.4,13839.6],[15731.1,13838.0],[15735.9,13836.4],[15740.6,13834.8],[15745.3,13833.2],[15750.1,13831.6],[15754.8,13830.0],[15759.6,13828.4],[15764.3,13826.8],[15769.0,13825.2],[15773.8,13823.6],[15778.5,13822.0],[15783.2,13820.4],[15788.0,13818.8],[15792.7,13817.2],[15797.4,13815.6],[15802.2,13814.0],[15806.9,13812.4],[15811.7,13810.7],[15816.4,13809.1],[15821.1,13807.5],[15825.9,13805.9],[15830.6,13804.3],[15835.3,13802.7],[15840.1,13801.1],[15844.8,13799.5],[15849.5,13797.9],[15854.3,13796.3],[15859.0,13794.7],[15863.8,13793.1],[15868.5,13791.5],[15873.2,13789.9],[15878.0,13788.3],[15882.7,13786.7],[15887.4,13785.1],[15892.2,13783.5],[15896.9,13781.9],[15901.6,13780.3],[15906.4,13778.7],[15911.1,13777.1],[15915.9,13775.5],[15920.6,13773.9],[15925.3,13772.3],[15930.1,13770.7],[15934.8,13769.1],[15939.5,13767.5],[15944.3,13765.9],[15949.0,13764.3],[15953.8,13762.7],[15958.6,13761.1],[15963.5,13759.5],[15968.4,13758.0],[15973.2,13756.6],[15978.0,13755.2],[15982.8,13753.7],[15987.6,13752.3],[15992.3,13750.7],[15997.0,13749.0],[16001.8,13747.1],[16006.9,13745.0],[16011.9,13743.1],[16016.6,13741.2],[16021.3,13739.4],[16026.0,13737.5],[16030.7,13735.7],[16035.4,13734.0],[16040.2,13732.4],[16045.1,13731.0],[16050.5,13729.7],[16056.0,13728.8],[16061.0,13728.0],[16065.9,13727.3],[16070.9,13726.5],[16075.8,13725.8],[16080.8,13725.0],[16085.7,13724.3],[16090.6,13723.5],[16095.8,13722.7],[16101.1,13722.1],[16106.1,13721.5],[16111.1,13720.9],[16116.1,13720.5],[16121.1,13720.2],[16126.1,13720.1],[16131.1,13720.1],[16136.2,13720.3],[16141.3,13720.5],[16146.5,13720.7],[16151.8,13721.0],[16156.9,13721.3],[16161.9,13721.6],[16167.0,13721.6],[16172.1,13721.5],[16177.4,13721.3],[16182.7,13721.3],[16187.7,13721.2],[16192.7,13721.1],[16197.7,13721.1],[16203.0,13721.0],[16208.4,13721.3],[16213.5,13721.6],[16218.5,13721.9],[16223.5,13722.1],[16228.6,13721.4],[16234.3,13719.7],[16240.0,13717.2],[16245.5,13713.6],[16251.2,13709.0],[16256.8,13704.3],[16263.5,13699.8],[16270.7,13695.7],[16277.0,13691.6],[16282.7,13688.4],[16288.3,13686.2],[16294.2,13685.3],[16301.3,13685.8],[16307.5,13687.5],[16312.4,13688.8],[16317.2,13690.1],[16322.0,13691.5],[16328.4,13693.3],[16335.1,13695.5],[16340.2,13697.3],[16344.9,13699.0],[16349.6,13700.7],[16355.0,13702.5],[16361.6,13705.1],[16367.5,13707.6],[16372.1,13709.6],[16376.6,13711.6],[16381.2,13713.6],[16387.3,13716.3],[16393.7,13719.5],[16398.4,13721.9],[16402.9,13724.3],[16407.3,13726.6],[16412.3,13729.2],[16418.5,13732.6],[16424.0,13736.0],[16428.2,13738.6],[16431.9,13742.1],[16435.1,13746.5],[16439.0,13752.7],[16442.1,13760.1],[16443.3,13767.5],[16444.3,13774.8],[16445.2,13782.0],[16446.5,13789.4],[16447.9,13797.2],[16449.4,13804.0],[16451.2,13809.6],[16453.7,13814.5],[16456.9,13818.5],[16461.0,13821.9],[16464.9,13825.6],[16468.6,13829.1],[16472.2,13832.5],[16475.8,13836.0],[16479.6,13839.5],[16483.4,13843.3],[16486.9,13847.2],[16490.3,13850.9],[16493.6,13854.6],[16497.0,13858.3],[16500.6,13862.2],[16504.0,13866.4],[16507.1,13870.4],[16510.2,13874.3],[16513.3,13878.2],[16516.5,13882.3],[16519.7,13886.6],[16522.6,13890.9],[16525.5,13895.1],[16528.3,13899.2],[16531.1,13903.3],[16534.1,13907.7],[16536.9,13912.4],[16539.4,13916.7],[16541.9,13921.0],[16544.4,13925.4],[16547.0,13929.8],[16549.6,13934.5],[16551.9,13939.2],[16554.1,13943.7],[16556.3,13948.2],[16558.5,13952.7],[16560.9,13957.5],[16563.0,13962.5],[16564.9,13967.1],[16566.8,13971.8],[16568.6,13976.4],[16570.6,13981.2],[16572.5,13986.2],[16574.1,13991.2],[16575.7,13995.9],[16577.2,14000.7],[16578.8,14005.4],[16580.5,14010.5],[16581.8,14015.7],[16583.0,14020.6],[16584.2,14025.5],[16585.5,14030.3],[16586.7,14035.3],[16587.9,14040.6],[16588.8,14045.7],[16589.7,14050.6],[16590.6,14055.6],[16591.4,14060.5],[16592.4,14065.8],[16593.0,14071.1],[16593.5,14076.1],[16594.0,14081.1],[16594.6,14086.1],[16595.1,14091.2],[16595.5,14096.6],[16595.7,14101.8],[16595.9,14106.8],[16596.1,14111.8],[16596.2,14116.8],[16596.4,14122.1],[16596.2,14127.5],[16596.1,14132.5],[16595.9,14137.5],[16595.7,14142.5],[16595.6,14147.7],[16595.2,14153.1],[16594.6,14158.3],[16594.1,14163.2],[16593.6,14168.2],[16593.1,14173.2],[16592.6,14177.4]]],["#7d848c",0.9,"ST-44 Leitplanke zwischen Strecke und Boxeneinfahrt",[[15023.9,13604.6],[15025.2,13599.5],[15026.2,13594.5],[15027.2,13589.3],[15027.8,13584.2],[15028.3,13579.1],[15028.6,13573.9],[15028.7,13568.8],[15028.5,13563.7],[15028.0,13558.5],[15028.0,13557.9],[15027.9,13557.2],[15027.9,13556.4],[15027.8,13555.7],[15027.8,13555.0],[15027.8,13554.2],[15027.9,13553.5],[15027.9,13552.8],[15027.9,13552.0],[15028.0,13551.3],[15028.1,13550.6],[15028.2,13549.8],[15028.3,13549.1],[15028.4,13548.4],[15028.5,13547.6],[15028.7,13546.9],[15028.9,13546.2],[15029.0,13545.5],[15029.2,13544.8],[15029.4,13544.1],[15029.7,13543.4],[15029.9,13542.7],[15030.2,13542.0],[15030.4,13541.3],[15030.7,13540.6],[15031.0,13539.9],[15031.3,13539.3],[15031.6,13538.6],[15031.9,13537.9],[15032.3,13537.3],[15032.7,13536.6],[15033.0,13536.0],[15033.4,13535.4],[15033.8,13534.7],[15034.2,13534.1],[15034.6,13533.5],[15035.1,13532.9],[15035.5,13532.3],[15036.0,13531.8],[15036.4,13531.2],[15036.9,13530.6],[15037.4,13530.1],[15037.9,13529.5],[15038.4,13529.0],[15038.9,13528.5],[15039.5,13528.0],[15040.0,13527.5],[15040.6,13527.0],[15041.1,13526.5],[15041.7,13526.0],[15042.3,13525.6],[15042.9,13525.2],[15043.5,13524.7],[15044.1,13524.3],[15044.7,13523.9],[15045.3,13523.5],[15045.9,13523.1],[15046.6,13522.8],[15047.2,13522.4],[15047.9,13522.1],[15048.5,13521.7],[15049.2,13521.4],[15049.9,13521.1],[15050.6,13520.8],[15051.2,13520.5],[15051.9,13520.3],[15052.6,13520.0],[15053.3,13519.8],[15054.0,13519.6],[15054.7,13519.4],[15055.4,13519.2],[15056.2,13519.0],[15056.9,13518.8],[15057.6,13518.7],[15058.3,13518.5],[15059.1,13518.4],[15059.8,13518.3],[15060.5,13518.2],[15061.3,13518.2],[15062.0,13518.1],[15062.7,13518.0],[15063.5,13518.0],[15064.2,13518.0],[15064.9,13518.0],[15065.7,13518.0],[15066.4,13518.0],[15067.1,13518.1],[15067.9,13518.1],[15068.6,13518.2],[15069.3,13518.3],[15070.1,13518.4],[15070.8,13518.5],[15071.5,13518.6],[15072.3,13518.8],[15073.0,13518.9],[15073.7,13519.1],[15074.4,13519.3],[15075.1,13519.5],[15075.8,13519.7],[15076.5,13519.9],[15077.2,13520.2],[15077.9,13520.4],[15078.6,13520.7],[15079.3,13521.0],[15080.0,13521.3],[15080.6,13521.6],[15081.3,13521.9],[15081.9,13522.3],[15082.6,13522.6],[15083.2,13523.0],[15083.9,13523.4],[15084.5,13523.7],[15085.1,13524.2],[15085.7,13524.6],[15086.3,13525.0],[15086.9,13525.4],[15087.5,13525.9],[15088.1,13526.3],[15088.6,13526.8],[15089.2,13527.3],[15089.7,13527.8],[15090.3,13528.3],[15090.8,13528.8],[15091.3,13529.3],[15091.8,13529.9],[15092.3,13530.4],[15092.8,13531.0],[15093.3,13531.6],[15093.7,13532.1],[15094.2,13532.7],[15094.6,13533.3],[15095.0,13533.9],[15095.5,13534.5],[15095.9,13535.1],[15096.2,13535.8],[15096.6,13536.4],[15097.0,13537.0],[15097.3,13537.7],[15097.7,13538.3],[15098.0,13539.0],[15098.3,13539.7],[15098.6,13540.4],[15098.9,13541.0],[15099.2,13541.7],[15099.4,13542.4],[15099.7,13543.1],[15099.9,13543.8],[15100.1,13544.5]]]],"KB":[[[15314.2,13968.3],[15318.2,13970.9],[15322.2,13973.4],[15326.4,13975.7],[15330.5,13977.9],[15334.8,13979.8],[15339.2,13981.7],[15343.6,13983.3],[15348.2,13984.8],[15352.7,13986.0],[15357.3,13987.1],[15361.9,13988.1],[15366.6,13988.8]],[[15344.2,13997.7],[15349.3,13999.1],[15354.4,14000.3],[15359.6,14001.4],[15364.8,14002.1],[15370.0,14002.8],[15375.3,14003.1],[15380.5,14003.4],[15385.8,14003.3],[15391.1,14003.1],[15396.3,14002.7]],[[15508.6,13966.3],[15513.1,13962.7],[15517.2,13958.6],[15520.8,13953.9],[15523.7,13948.9],[15526.0,13943.7],[15527.6,13938.9],[15529.3,13935.0],[15531.4,13931.4],[15534.0,13928.1],[15536.9,13925.2],[15540.2,13922.6],[15543.7,13920.5]],[[15520.2,13923.9],[15523.8,13919.2],[15527.9,13915.1],[15532.5,13911.5],[15537.5,13908.5],[15542.7,13906.2],[15547.7,13904.5],[15552.5,13902.8],[15557.2,13901.2],[15562.0,13899.6],[15566.7,13898.0]],[[16323.0,13761.0],[16327.7,13762.6],[16332.3,13764.3],[16336.8,13766.0],[16341.2,13767.9],[16345.8,13769.9],[16350.4,13771.9],[16355.0,13773.9],[16359.4,13775.8],[16363.6,13778.0],[16368.0,13780.2],[16372.5,13782.6],[16376.9,13784.9]],[[16365.1,13763.6],[16369.8,13765.9],[16374.3,13768.3],[16378.7,13770.6],[16383.1,13772.9],[16387.6,13775.2],[16392.2,13777.8],[16396.6,13780.5],[16400.9,13783.1],[16405.1,13785.7],[16409.4,13788.3]],[[16459.9,14729.2],[16457.0,14732.7],[16453.8,14736.0],[16450.4,14739.0],[16446.9,14741.8],[16443.1,14744.4],[16439.2,14746.7],[16435.1,14748.8],[16430.9,14750.5],[16426.6,14752.0],[16422.3,14753.3],[16417.8,14754.2],[16413.3,14754.8]],[[16435.8,14763.1],[16430.7,14764.9],[16425.4,14766.4],[16420.1,14767.5],[16414.7,14768.2],[16409.3,14768.6],[16403.8,14768.7],[16398.4,14768.3],[16393.0,14767.7],[16387.7,14766.6],[16382.4,14765.3]],[[16013.4,14631.0],[16008.7,14630.7],[16003.9,14630.8],[15999.1,14630.8],[15994.4,14631.1],[15989.6,14631.6],[15984.9,14632.2],[15980.1,14632.9],[15975.5,14633.8],[15970.8,14634.9],[15966.2,14636.0],[15961.6,14637.5],[15957.1,14638.9]],[[15972.7,14620.6],[15967.6,14621.8],[15962.5,14623.0],[15957.6,14624.6],[15952.6,14626.2],[15947.7,14628.1],[15942.9,14630.0],[15938.1,14632.2],[15933.4,14634.4],[15928.8,14636.9],[15924.4,14639.5]],[[15871.0,14659.7],[15866.3,14660.3],[15861.6,14660.7],[15856.8,14661.0],[15852.1,14661.1],[15847.3,14661.1],[15842.6,14660.8],[15837.8,14660.4],[15833.1,14659.8],[15828.4,14659.1],[15823.8,14658.2],[15819.1,14657.1],[15814.5,14655.8]],[[15831.2,14673.2],[15826.0,14672.4],[15820.9,14671.4],[15815.8,14670.2],[15810.7,14668.8],[15805.7,14667.3],[15800.8,14665.5],[15795.9,14663.6],[15791.1,14661.5],[15786.4,14659.2],[15781.7,14656.8]],[[15728.8,14607.1],[15726.0,14602.7],[15723.5,14598.2],[15721.1,14593.8],[15718.7,14589.4],[15716.4,14585.3],[15713.8,14581.3],[15711.1,14577.2],[15708.3,14573.4],[15705.4,14569.5],[15702.4,14565.8],[15699.2,14562.2],[15696.1,14558.6]],[[15719.1,14565.3],[15716.0,14561.2],[15712.7,14557.1],[15709.3,14553.3],[15705.9,14549.4],[15702.1,14545.7],[15698.5,14542.0],[15694.5,14538.6],[15690.6,14535.2],[15686.5,14531.9],[15682.4,14528.8]],[[15452.5,14488.3],[15447.9,14487.1],[15443.2,14485.7],[15438.4,14484.3],[15433.6,14482.9],[15429.1,14481.5],[15424.6,14479.8],[15419.9,14478.1],[15415.2,14476.3],[15410.7,14474.6],[15406.3,14472.7],[15401.9,14470.7],[15397.3,14468.6]],[[15410.5,14489.0],[15405.7,14487.2],[15400.9,14485.1],[15396.2,14483.0],[15391.7,14480.9],[15387.1,14478.8],[15382.4,14476.5],[15377.8,14474.1],[15373.4,14471.7],[15369.0,14469.3],[15364.5,14466.8]],[[15110.6,14249.6],[15108.1,14246.4],[15106.0,14243.0],[15104.5,14239.2],[15103.5,14235.3],[15103.1,14231.3],[15103.3,14227.2],[15104.0,14223.2],[15105.5,14218.4],[15106.6,14212.8],[15106.9,14206.8],[15106.4,14200.9],[15105.1,14195.1]],[[15092.4,14215.2],[15093.2,14211.0],[15093.4,14207.0],[15093.1,14203.0],[15092.2,14199.0],[15090.7,14195.3],[15088.8,14191.8],[15086.3,14188.5],[15083.4,14185.7],[15080.1,14183.3],[15076.1,14181.0]],[[14766.8,13998.6],[14765.0,13994.2],[14763.4,13989.7],[14761.8,13985.0],[14760.2,13980.4],[14758.8,13975.8],[14757.5,13971.1],[14756.2,13966.3],[14755.0,13961.7],[14754.0,13957.0],[14753.1,13952.1],[14752.2,13947.3],[14751.4,13942.6]],[[14741.8,13964.8],[14740.8,13959.6],[14739.8,13954.7],[14738.9,13949.7],[14738.0,13944.5],[14737.4,13939.4],[14736.8,13934.5],[14736.2,13929.3],[14735.8,13924.1],[14735.6,13919.1],[14735.3,13914.0]],[[14925.6,13724.1],[14929.7,13721.8],[14933.9,13719.3],[14937.9,13716.8],[14941.8,13714.0],[14945.8,13711.2],[14949.6,13708.3],[14953.3,13705.2],[14957.0,13702.1],[14960.5,13698.8],[14964.0,13695.5],[14967.3,13692.1],[14970.6,13688.5]],[[14966.0,13712.2],[14969.7,13708.7],[14973.5,13705.1],[14977.1,13701.3],[14980.6,13697.6],[14984.1,13693.7],[14987.3,13689.6],[14990.6,13685.6],[14993.6,13681.3],[14996.5,13677.1],[14999.4,13672.8]],[[15003.9,13331.5],[15006.5,13328.6],[15009.5,13326.2],[15012.9,13324.2],[15016.5,13322.9],[15020.3,13322.2],[15024.2,13322.1],[15028.0,13322.6],[15031.7,13323.9],[15035.0,13325.8],[15038.0,13328.2],[15040.6,13331.0],[15042.6,13334.2]],[[15036.9,13311.2],[15042.4,13313.8],[15047.5,13317.4],[15051.8,13321.8],[15055.5,13326.8],[15058.2,13332.3],[15060.0,13337.7],[15061.5,13342.5],[15063.0,13347.3],[15064.4,13352.1],[15065.9,13356.8]],[[16055.1,13754.0],[16059.8,13753.3],[16064.7,13752.5],[16069.7,13751.8],[16074.6,13751.0],[16079.6,13750.2],[16084.5,13749.5],[16089.4,13748.7],[16094.4,13748.0],[16099.2,13747.2],[16104.1,13746.6],[16109.0,13746.1],[16114.0,13745.5]],[[16092.3,13734.6],[16097.4,13733.9],[16102.5,13733.2],[16107.4,13732.7],[16112.4,13732.1],[16117.4,13731.5],[16122.3,13730.9],[16127.3,13730.3],[16132.3,13729.8],[16137.2,13729.2],[16142.2,13728.6]]]}''')
_vr, _vl = np.array(_RO["VR"][0]), np.array(_RO["VR"][1])
w(f'<path d="{poly_d(_vr)} {poly_d(_vl)}" fill="#8fb070" fill-rule="evenodd" stroke="none"/><!-- ST-44 Grünstreifen und Auslaufzonen aus Gras bis zur Leitplanke, an den Geraden schmal (ca. 5 m), keine befestigten Auslaufzonen (Entwurf) -->')
for _f, _k, _o, _sw, _da, _p in _RO["G"]: _GG(np.array(_p), _f, _k, _o, _sw, _da)
for _f, _k, _p in _RO["LANES"]: _GG(np.array(_p), _f, _k, 1.0, 0.3)
_to, _ti = np.array(_RG["TRACK"][0]), np.array(_RG["TRACK"][1])
w(f'<path d="{poly_d(_to)} {poly_d(_ti)}" fill="#55565a" fill-rule="evenodd" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- ST-44 Rennstrecke, 5,8 km im Uhrzeigersinn, Fahrbahn 12 m, Start-Ziel-Gerade 15 m, Asphalt, Höhen 990–1.062 m nach dem natürlichen Gelände; im Winter mit geräumter Schneedecke für Rallye- und Schneerennen (Entwurf) -->')
for _p in _RO["KB"]:
    _GL(np.array(_p), "#ffffff", 1.5, "ST-44 Randstein (Kerb) 1,5 m, rot-weiß")
    w(f'<path d="{_pd(np.array(_p), False)}" fill="none" stroke="#b02a2a" stroke-width="1.5" stroke-dasharray="3 3"/>')
for _c, _b, _k, _p in _RO["L"]: _GL(np.array(_p), _c, _b, _k)
_eo, _ei = np.array(_RG["EIS"][0]), np.array(_RG["EIS"][1])
w(f'<path d="{poly_d(_eo)} {poly_d(_ei)}" fill="#e6f6fc" fill-rule="evenodd" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- ST-44 Eisbahn M, ca. 0,8 km, 10 m breit, Geraden 280 m, Kehren r 40 m, an Kurve 9 (Entwurf) -->')
for _f, _k, _o, _sw, _da, _p in _RG["G"][_RG["NA"]:]:
    _GG(np.array(_p), _f, _k, _o, _sw, _da)
    if _k.startswith("ST-44 Hotel O, Sockel"): GRUNDRISSE.append(("ST-44", "Hotel", np.array(_p)))
    if _k.startswith("ST-44 Rennleitung"): GRUNDRISSE.append(("ST-44", "Rennleitung und Zielturm", np.array(_p)))
for _c, _b, _k, _p in _RG["L"]: _GL(np.array(_p), _c, _b, _k)
# Technische Infrastruktur (Entwurf): Reifenstapel und SAFER-Barrieren, Serviceweg, Streckenposten, Startbrücke mit LED-Anzeige, Bögen mit Werbung, Bogen mit Uhr über der Boxenausfahrt, Boxenampel, Bremspunkttafeln,
# Stellplätze Safety- und Medical-Car, Bergestationen, Lager, Hubschrauberlandeplatz. Sektoren (nur schriftlich): S1 Start bis Ende Kurve 4 (ca. 1,6 km),
# S2 Bergauf-Gerade bis Kurve 9 (ca. 2,1 km), S3 Kurve 9 bis Ziel (ca. 2,1 km)
_IN = json.loads(r'''{"G":[["#f2f2f2","ST-44 Streckenposten MP0.5: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15244.9,13839.9],[15246.6,13843.5],[15249.3,13842.3],[15247.6,13838.7]]],["#f2f2f2","ST-44 Streckenposten MP1.3: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15423.9,14032.4],[15427.8,14031.4],[15428.5,14034.3],[15424.7,14035.3]]],["#f2f2f2","ST-44 Streckenposten MP2.3: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15703.6,13872.1],[15707.4,13870.8],[15708.4,13873.6],[15704.6,13874.9]]],["#f2f2f2","ST-44 Streckenposten MP2.8: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16006.9,13772.0],[16010.7,13770.9],[16011.6,13773.8],[16007.7,13774.9]]],["#f2f2f2","ST-44 Streckenposten MP3.8: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16317.5,13770.4],[16321.3,13771.8],[16320.3,13774.6],[16316.5,13773.3]]],["#f2f2f2","ST-44 Streckenposten MP4.2: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16563.6,13960.1],[16565.1,13963.8],[16567.9,13962.6],[16566.4,13958.9]]],["#f2f2f2","ST-44 Streckenposten MP4.5: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16579.0,14275.8],[16578.4,14279.8],[16581.3,14280.2],[16581.9,14276.3]]],["#f2f2f2","ST-44 Streckenposten MP4.8: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16517.4,14595.7],[16516.5,14599.6],[16519.4,14600.3],[16520.3,14596.4]]],["#f2f2f2","ST-44 Streckenposten MP5.3: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16302.9,14738.3],[16299.2,14736.7],[16298.0,14739.5],[16301.7,14741.1]]],["#f2f2f2","ST-44 Streckenposten MP5.9: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[16001.6,14641.5],[15997.6,14641.6],[15997.7,14644.6],[16001.7,14644.5]]],["#f2f2f2","ST-44 Streckenposten MP7.9: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15766.4,14557.3],[15764.3,14553.9],[15766.9,14552.3],[15768.9,14555.8]]],["#f2f2f2","ST-44 Streckenposten MP8.9: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15409.3,14545.8],[15405.5,14544.5],[15404.5,14547.4],[15408.3,14548.6]]],["#f2f2f2","ST-44 Streckenposten MP9.7: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15149.3,14333.2],[15146.0,14330.8],[15144.3,14333.3],[15147.5,14335.6]]],["#f2f2f2","ST-44 Streckenposten MP10.4: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[14943.7,14174.1],[14939.7,14173.9],[14939.6,14176.9],[14943.6,14177.1]]],["#f2f2f2","ST-44 Streckenposten MP11.1: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[14761.1,13933.5],[14760.6,13929.5],[14763.6,13929.2],[14764.1,13933.1]]],["#f2f2f2","ST-44 Streckenposten MP11.9: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[14938.5,13740.8],[14942.0,13738.8],[14943.5,13741.4],[14940.1,13743.4]]],["#f2f2f2","ST-44 Streckenposten MP12.7: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15013.0,13426.2],[15012.5,13422.3],[15015.4,13421.9],[15016.0,13425.9]]],["#f2f2f2","ST-44 Streckenposten MP13.5: Hütte 4 x 3 m hinter der Leitplanke, Lichtpaneel (FIA), Flaggen, Feuerlöscher, Funk",1.0,0.4,null,[[15079.0,13486.1],[15080.1,13489.9],[15077.2,13490.7],[15076.2,13486.9]]],["#3b3b3b","ST-44 Startbrücke über der Start- und Ziellinie, Spannweite ca. 22 m von der Stütze hinter der Leitplanke bis zur Stütze auf der Boxenmauer, mit LED-Anzeige als Startampel, auf der auch Grafiken eingeblendet werden können, Wiederholer an beiden Seiten",1.0,0.4,null,[[15161.9,13649.4],[15162.6,13651.3],[15142.5,13658.7],[15141.8,13656.9]]],["#3b3b3b","ST-44 Ampel an der Boxenausfahrt, rot und grün, mit blauer Warnleuchte",1.0,0.3,null,[[15250.4,13904.7],[15251.2,13906.5],[15250.1,13907.0],[15249.3,13905.2]]],["#ffffff","ST-44 Bremspunkttafel 300 m vor Kurve 1",1.0,0.3,null,[[15147.8,13676.0],[15148.5,13677.9],[15148.1,13678.0],[15147.4,13676.1]]],["#ffffff","ST-44 Bremspunkttafel 200 m vor Kurve 1",1.0,0.3,null,[[15185.1,13769.6],[15185.9,13771.4],[15185.6,13771.6],[15184.7,13769.8]]],["#ffffff","ST-44 Bremspunkttafel 100 m vor Kurve 1",1.0,0.3,null,[[15227.3,13860.2],[15228.2,13862.1],[15227.8,13862.2],[15227.0,13860.4]]],["#ffffff","ST-44 Bremspunkttafel 300 m vor Kurve 5",1.0,0.3,null,[[16551.4,14414.5],[16551.0,14416.4],[16551.4,14416.5],[16551.7,14414.5]]],["#ffffff","ST-44 Bremspunkttafel 200 m vor Kurve 5",1.0,0.3,null,[[16532.3,14512.6],[16531.9,14514.6],[16532.3,14514.7],[16532.7,14512.7]]],["#ffffff","ST-44 Bremspunkttafel 100 m vor Kurve 5",1.0,0.3,null,[[16510.4,14610.5],[16509.9,14612.5],[16510.3,14612.6],[16510.8,14610.6]]],["#ffffff","ST-44 Bremspunkttafel 300 m vor Kurve 10",1.0,0.3,null,[[15359.7,14466.5],[15358.0,14465.4],[15357.8,14465.8],[15359.5,14466.8]]],["#ffffff","ST-44 Bremspunkttafel 200 m vor Kurve 10",1.0,0.3,null,[[15280.9,14402.5],[15279.5,14401.2],[15279.2,14401.4],[15280.6,14402.8]]],["#ffffff","ST-44 Bremspunkttafel 100 m vor Kurve 10",1.0,0.3,null,[[15207.0,14335.7],[15205.5,14334.4],[15205.2,14334.7],[15206.8,14336.0]]],["#ffffff","ST-44 Bremspunkttafel 300 m vor Kurve 13",1.0,0.3,null,[[14994.8,13648.6],[14995.7,13646.8],[14995.3,13646.6],[14994.5,13648.4]]],["#ffffff","ST-44 Bremspunkttafel 200 m vor Kurve 13",1.0,0.3,null,[[15010.8,13556.4],[15010.5,13554.4],[15010.1,13554.5],[15010.4,13556.4]]],["#ffffff","ST-44 Bremspunkttafel 100 m vor Kurve 13",1.0,0.3,null,[[14994.7,13457.8],[14994.4,13455.8],[14994.0,13455.9],[14994.3,13457.9]]],["#e8dfca","ST-44 Bogen am Fuß der Bergauf-Geraden: Fußgängerbrücke als Bogen über die Strecke, Spannweite ca. 24 m, Steg 3 m, lichte Höhe mind. 5,5 m, Werbeflächen an beiden Seiten, Art déco",1.0,0.6,null,[[16537.2,13961.5],[16538.6,13964.2],[16560.1,13953.6],[16558.8,13950.9]]],["#e8dfca","ST-44 Treppenturm des Bogens hinter der Leitplanke",1.0,0.5,null,[[16536.8,13960.6],[16539.0,13965.1],[16534.5,13967.3],[16532.3,13962.8]]],["#e8dfca","ST-44 Treppenturm des Bogens hinter der Leitplanke",1.0,0.5,null,[[16562.8,13947.8],[16565.0,13952.3],[16560.5,13954.5],[16558.3,13950.0]]],["#e8dfca","ST-44 Bogen zwischen Kurve 5 und 6: Fußgängerbrücke als Bogen über die Strecke, Spannweite ca. 24 m, Steg 3 m, lichte Höhe mind. 5,5 m, Werbeflächen an beiden Seiten, Art déco",1.0,0.6,null,[[16195.5,14669.3],[16192.7,14668.2],[16184.0,14690.6],[16186.9,14691.7]]],["#e8dfca","ST-44 Treppenturm des Bogens hinter der Leitplanke",1.0,0.5,null,[[16196.4,14669.6],[16191.7,14667.8],[16193.5,14663.2],[16198.2,14664.9]]],["#e8dfca","ST-44 Treppenturm des Bogens hinter der Leitplanke",1.0,0.5,null,[[16186.0,14696.7],[16181.3,14694.9],[16183.1,14690.2],[16187.8,14692.0]]],["#e8dfca","ST-44 Bogen zwischen Kurve 9 und 10: Fußgängerbrücke als Bogen über die Strecke, Spannweite ca. 24 m, Steg 3 m, lichte Höhe mind. 5,5 m, Werbeflächen an beiden Seiten, Art déco",1.0,0.6,null,[[15270.0,14363.6],[15267.8,14361.6],[15251.4,14379.1],[15253.6,14381.2]]],["#e8dfca","ST-44 Treppenturm des Bogens hinter der Leitplanke",1.0,0.5,null,[[15270.7,14364.3],[15267.1,14360.9],[15270.5,14357.2],[15274.1,14360.7]]],["#e8dfca","ST-44 Treppenturm des Bogens hinter der Leitplanke",1.0,0.5,null,[[15251.0,14385.5],[15247.3,14382.1],[15250.7,14378.5],[15254.4,14381.9]]],["#e8dfca","ST-44 Bogen über der Boxenausfahrt wie in Le Mans oder am Nürburgring: digitale Uhr, LED-Werbeflächen, Stütze auf der Boxenmauer, Spannweite ca. 14,5 m",1.0,0.6,null,[[15243.7,13890.7],[15245.0,13893.4],[15231.8,13899.5],[15230.6,13896.8]]],["#d9d4c8","ST-44 Stellplatz Safety-Car am Ende der Boxengasse vor der Ausfahrt, 12 x 6 m",1.0,0.4,null,[[15216.8,13867.3],[15221.9,13878.2],[15216.5,13880.7],[15211.4,13869.9]]],["#d9d4c8","ST-44 Stellplatz Medical-Car am Ende der Boxengasse vor der Ausfahrt, 12 x 6 m",1.0,0.4,null,[[15223.6,13881.8],[15228.7,13892.7],[15223.2,13895.2],[15218.2,13884.4]]],["#cbbfa2","ST-44 Bergestation Kurve 1/2: Schotterplatz 32 x 16 m für Abschleppwagen, Kran und Streckenfahrzeuge",0.95,0.4,"3 2",[[15436.4,14042.3],[15466.7,14032.0],[15471.8,14047.2],[15441.5,14057.4]]],["#8a8f96","ST-44 Abschleppwagen",1.0,0.3,null,[[15440.9,14047.8],[15449.4,14044.9],[15450.2,14047.4],[15441.7,14050.3]]],["#8a8f96","ST-44 Kranwagen",1.0,0.3,null,[[15450.4,14044.6],[15460.8,14041.1],[15461.6,14043.5],[15451.2,14047.1]]],["#8a8f96","ST-44 Streckenfahrzeug",1.0,0.3,null,[[15462.7,14040.4],[15467.4,14038.8],[15468.2,14041.3],[15463.5,14042.9]]],["#cbbfa2","ST-44 Bergestation Kurve 5: Schotterplatz 32 x 16 m für Abschleppwagen, Kran und Streckenfahrzeuge",0.95,0.4,"3 2",[[16386.1,14808.7],[16355.5,14799.6],[16350.9,14814.9],[16381.6,14824.1]]],["#8a8f96","ST-44 Abschleppwagen",1.0,0.3,null,[[16381.8,14814.4],[16373.2,14811.9],[16372.5,14814.3],[16381.1,14816.9]]],["#8a8f96","ST-44 Kranwagen",1.0,0.3,null,[[16372.2,14811.6],[16361.7,14808.4],[16361.0,14810.9],[16371.5,14814.1]]],["#8a8f96","ST-44 Streckenfahrzeug",1.0,0.3,null,[[16359.8,14807.9],[16355.0,14806.4],[16354.3,14808.9],[16359.0,14810.3]]],["#cbbfa2","ST-44 Bergestation Kurve 8/9: Schotterplatz 32 x 16 m für Abschleppwagen, Kran und Streckenfahrzeuge",0.95,0.4,"3 2",[[15596.0,14479.8],[15564.0,14480.0],[15564.0,14464.0],[15596.0,14463.8]]],["#8a8f96","ST-44 Abschleppwagen",1.0,0.3,null,[[15593.5,14473.1],[15584.5,14473.2],[15584.5,14470.6],[15593.5,14470.5]]],["#8a8f96","ST-44 Kranwagen",1.0,0.3,null,[[15583.5,14473.2],[15572.5,14473.2],[15572.5,14470.6],[15583.5,14470.6]]],["#8a8f96","ST-44 Streckenfahrzeug",1.0,0.3,null,[[15570.5,14473.2],[15565.5,14473.2],[15565.5,14470.6],[15570.5,14470.6]]],["#cbbfa2","ST-44 Bergestation Kurve 10/11: Schotterplatz 32 x 16 m für Abschleppwagen, Kran und Streckenfahrzeuge",0.95,0.4,"3 2",[[14939.9,14138.1],[14911.9,14122.6],[14919.7,14108.6],[14947.7,14124.2]]],["#8a8f96","ST-44 Abschleppwagen",1.0,0.3,null,[[14941.0,14131.1],[14933.1,14126.7],[14934.4,14124.4],[14942.2,14128.8]]],["#8a8f96","ST-44 Kranwagen",1.0,0.3,null,[[14932.2,14126.2],[14922.6,14120.9],[14923.9,14118.6],[14933.5,14124.0]]],["#8a8f96","ST-44 Streckenfahrzeug",1.0,0.3,null,[[14920.9,14119.9],[14916.5,14117.5],[14917.7,14115.2],[14922.1,14117.7]]],["#cbbfa2","ST-44 Bergestation Kurve 13: Schotterplatz 32 x 16 m für Abschleppwagen, Kran und Streckenfahrzeuge",0.95,0.4,"3 2",[[15021.1,13459.5],[15017.0,13427.7],[15032.9,13425.7],[15037.0,13457.4]]],["#8a8f96","ST-44 Abschleppwagen",1.0,0.3,null,[[15027.4,13456.1],[15026.3,13447.2],[15028.9,13446.9],[15030.0,13455.8]]],["#8a8f96","ST-44 Kranwagen",1.0,0.3,null,[[15026.2,13446.2],[15024.8,13435.3],[15027.3,13435.0],[15028.7,13445.9]]],["#8a8f96","ST-44 Streckenfahrzeug",1.0,0.3,null,[[15024.5,13433.3],[15023.9,13428.4],[15026.5,13428.0],[15027.1,13433.0]]],["#cbbfa2","ST-44 Freilager für Reifenstapel, Leitplanken, SAFER-Teile und Kies, Schotter",0.95,0.5,"4 2",[[15420.0,14064.4],[15447.3,14139.5],[15353.4,14173.7],[15326.0,14098.6]]],["#e8dfca","ST-44 Lagerhalle 60 x 30 m für Ersatzteile der Strecke, Art déco, Werkstatt und Fahrzeughalle",1.0,0.6,null,[[15418.7,14075.5],[15439.2,14131.8],[15411.0,14142.1],[15390.5,14085.7]]],["#a9a7a1","ST-44 Hubschrauberlandeplatz 40 x 40 m mit Aufsetzfläche, am Sanitätszentrum, Rasengittersteine am Rand",0.95,0.5,null,[[15337.6,13814.0],[15354.5,13850.3],[15318.3,13867.2],[15301.4,13830.9]]],["#f2f2f2","ST-44 Aufsetzkreis mit H",1.0,0.6,null,[[15332.2,13849.6],[15329.7,13850.4],[15327.1,13850.5],[15324.6,13850.0],[15322.2,13848.8],[15320.3,13847.0],[15318.9,13844.8],[15318.1,13842.3],[15318.0,13839.7],[15318.6,13837.2],[15319.8,13834.9],[15321.5,13832.9],[15323.7,13831.5],[15326.2,13830.7],[15328.8,13830.6],[15331.4,13831.2],[15333.7,13832.4],[15335.6,13834.2],[15337.0,13836.4],[15337.8,13838.9],[15337.9,13841.5],[15337.4,13844.0],[15336.2,13846.3],[15334.4,13848.2]]]],"L":[["#262626",2.0,"ST-44 Reifenstapel an Kurve 1, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15259.3,13955.5],[15259.3,13962.8],[15260.7,13969.7],[15263.5,13975.4],[15267.2,13980.7],[15271.2,13985.8],[15275.5,13990.3],[15280.7,13994.2],[15285.0,13998.7],[15289.4,14003.9],[15292.9,14010.1],[15295.9,14018.1],[15298.0,14028.4],[15301.0,14038.6],[15305.2,14047.9],[15310.5,14054.9],[15317.5,14059.2],[15324.8,14061.5],[15332.6,14063.7],[15340.0,14065.5],[15348.0,14067.1],[15355.8,14068.3],[15363.7,14068.1],[15371.9,14066.5],[15379.5,14063.4],[15387.2,14058.9],[15394.1,14053.1],[15401.0,14047.0],[15407.1,14041.4],[15413.2,14036.4],[15419.1,14031.8],[15425.1,14029.0]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 2, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15489.3,14024.0],[15493.8,14021.8],[15498.4,14019.7],[15503.0,14017.6],[15507.8,14015.5],[15514.6,14012.8],[15523.6,14007.8],[15532.9,14001.3],[15541.1,13994.0],[15548.4,13985.8],[15554.6,13976.7],[15560.1,13967.3],[15564.1,13958.3],[15565.6,13953.6],[15565.6,13953.6],[15565.2,13954.3],[15564.6,13955.0],[15563.9,13955.7],[15562.9,13955.5],[15561.3,13954.4],[15560.7,13952.0],[15562.6,13947.8],[15565.8,13942.2],[15569.2,13936.6],[15572.6,13931.0],[15576.0,13925.4],[15579.4,13919.8],[15583.0,13915.0]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 2, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15465.5,13953.4],[15469.9,13951.1],[15474.3,13948.3],[15478.5,13945.2],[15482.9,13942.9],[15486.2,13940.9],[15487.9,13939.3],[15489.0,13938.2],[15490.6,13937.4],[15492.1,13936.5],[15493.7,13935.7],[15495.7,13934.7],[15498.9,13933.3],[15503.1,13929.5],[15508.8,13924.5],[15515.0,13920.3],[15520.9,13916.6],[15526.1,13913.0],[15530.9,13909.3],[15536.1,13905.7],[15541.3,13902.5],[15546.2,13900.0],[15550.5,13896.8],[15554.7,13893.7],[15559.0,13890.9],[15563.6,13888.9],[15568.6,13888.0],[15573.8,13887.9]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 4, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[16312.0,13690.3],[16316.8,13691.6],[16321.6,13692.9],[16328.0,13694.7],[16334.6,13696.9],[16339.7,13698.7],[16344.4,13700.4],[16349.1,13702.1],[16354.4,13704.0],[16361.0,13706.5],[16366.9,13709.0],[16371.5,13711.0],[16376.0,13713.0],[16380.6,13715.0],[16386.7,13717.6],[16393.0,13720.8],[16397.7,13723.3],[16402.2,13725.6],[16406.6,13727.9],[16411.6,13730.5],[16417.8,13733.9],[16423.2,13737.2],[16427.5,13739.9],[16431.2,13743.4],[16434.3,13747.8],[16438.2,13754.0],[16441.3,13761.3],[16442.5,13768.7],[16443.4,13776.0],[16444.4,13783.2],[16445.6,13790.6],[16447.0,13798.4],[16448.5,13805.1]]],["#c9ced4",1.6,"ST-44 SAFER-Barriere an Kurve 5: Stahlrohrwand vor Schaumstoffblöcken vor Betonwand",[[16504.7,14692.3],[16502.8,14697.0],[16501.3,14701.8],[16499.7,14706.8],[16497.9,14712.4],[16495.3,14718.0],[16493.0,14723.8],[16490.7,14729.7],[16488.3,14735.6],[16486.2,14741.8],[16484.3,14748.5],[16482.1,14755.4],[16479.5,14762.6],[16477.1,14770.7],[16474.2,14779.1],[16471.2,14788.4],[16467.8,14798.8],[16463.9,14810.6],[16458.3,14821.1],[16451.1,14830.1],[16442.6,14837.3],[16432.7,14840.3],[16422.2,14838.7],[16411.9,14834.6],[16402.3,14828.2],[16393.7,14819.5],[16386.2,14810.4],[16379.9,14801.0],[16374.7,14791.2],[16370.7,14781.3],[16367.6,14773.1]]],["#c9ced4",1.6,"ST-44 SAFER-Barriere an Kurve 6: Stahlrohrwand vor Schaumstoffblöcken vor Betonwand",[[16019.7,14615.5],[16014.4,14614.4],[16009.1,14614.1],[16003.7,14614.1],[15998.4,14614.2],[15993.1,14614.9],[15988.0,14616.2],[15982.5,14615.7],[15977.2,14616.1],[15972.0,14617.1],[15966.8,14618.3],[15961.5,14619.2],[15956.5,14621.2],[15950.7,14620.9],[15945.5,14622.5],[15940.7,14624.9],[15936.1,14627.9],[15931.4,14630.6],[15927.3,14634.2],[15922.6,14636.4],[15918.3,14638.9],[15914.0,14641.3]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 7, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15885.5,14711.4],[15879.0,14713.3],[15872.4,14714.2],[15865.7,14714.4],[15858.9,14713.7],[15852.3,14712.2],[15845.7,14710.5],[15839.3,14708.2],[15833.1,14705.6],[15826.9,14703.7],[15820.8,14701.9],[15814.8,14699.9],[15808.7,14698.1],[15802.7,14696.4],[15796.7,14694.4],[15791.2,14691.4],[15786.0,14687.4],[15781.5,14682.5],[15777.6,14676.8],[15774.3,14670.3],[15771.5,14663.8],[15768.4,14658.1]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 8, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15775.7,14581.3],[15774.6,14578.1],[15772.9,14575.3],[15771.0,14571.8],[15768.5,14567.4],[15766.1,14563.0],[15762.8,14557.2],[15759.2,14551.7],[15755.8,14546.4],[15751.8,14541.0],[15748.1,14536.1],[15743.9,14530.9],[15739.2,14526.9],[15733.6,14523.1],[15727.3,14520.3],[15720.5,14518.5],[15713.0,14517.4],[15705.9,14516.8],[15698.5,14516.4],[15691.5,14516.4],[15684.5,14516.5],[15678.0,14516.4]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 9, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15472.1,14557.6],[15466.8,14556.8],[15459.8,14555.7],[15453.3,14554.3],[15448.4,14553.2],[15443.5,14552.1],[15437.3,14550.8],[15430.5,14548.9],[15425.0,14547.3],[15420.2,14545.9],[15415.1,14544.4],[15408.4,14542.3],[15402.1,14540.0],[15397.4,14538.2],[15392.7,14536.5],[15386.7,14534.2],[15380.3,14531.5],[15375.1,14529.1],[15370.6,14527.0],[15365.7,14524.8],[15359.3,14521.8],[15353.5,14518.6],[15349.1,14516.2],[15345.2,14512.8],[15340.7,14507.9],[15336.5,14501.6],[15334.1,14495.0],[15332.8,14487.8],[15331.2,14480.5],[15329.1,14472.6],[15327.6,14464.8],[15326.8,14457.6],[15325.3,14451.2]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 10, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15167.9,14238.1],[15163.4,14235.9],[15157.7,14235.7],[15152.2,14235.1],[15146.7,14234.6],[15141.5,14233.3],[15136.4,14232.1],[15133.9,14229.2],[15133.3,14228.3],[15133.9,14228.3],[15133.8,14228.9],[15134.0,14229.2],[15134.1,14229.5],[15134.6,14229.8],[15135.1,14230.3],[15134.2,14230.6],[15132.0,14229.9],[15129.5,14224.5],[15126.4,14215.3],[15121.7,14206.6],[15116.7,14199.3],[15112.3,14192.9],[15108.3,14187.0],[15104.7,14181.3],[15100.9,14175.7],[15097.1,14169.7],[15092.5,14164.3],[15088.3,14159.4],[15084.3,14156.1],[15079.7,14154.0],[15074.4,14153.4],[15069.0,14152.7]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 10, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[15118.5,14319.3],[15114.2,14316.7],[15110.0,14314.1],[15105.7,14311.5],[15101.4,14308.9],[15097.1,14306.3],[15092.9,14303.7],[15087.2,14300.2],[15079.0,14294.3],[15070.5,14286.2],[15063.3,14277.0],[15057.4,14266.9],[15052.9,14256.1],[15050.1,14244.7],[15048.9,14233.0],[15049.4,14221.3],[15051.3,14210.5],[15052.8,14205.3],[15052.8,14205.8],[15052.7,14207.5],[15053.6,14209.1],[15055.0,14210.4],[15056.3,14211.5],[15058.3,14211.7],[15060.9,14210.9],[15063.2,14209.5],[15064.8,14206.8],[15064.4,14201.8],[15062.3,14195.8],[15060.0,14189.7],[15057.6,14183.5],[15054.9,14178.2]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 11, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[14734.3,14092.3],[14731.5,14088.2],[14727.9,14083.1],[14723.9,14076.9],[14720.7,14071.7],[14718.2,14067.4],[14714.4,14061.1],[14711.0,14054.6],[14708.8,14050.1],[14706.0,14044.6],[14702.9,14038.0],[14700.4,14032.2],[14698.5,14027.6],[14695.7,14020.9],[14693.2,14014.0],[14691.6,14009.2],[14689.6,14003.5],[14687.4,13996.4],[14685.8,13990.4],[14684.5,13985.5],[14682.7,13978.6],[14681.2,13971.4],[14680.2,13966.3],[14679.1,13960.4],[14677.9,13953.2],[14677.1,13946.8],[14676.5,13941.9],[14675.7,13934.8],[14675.6,13927.5],[14676.1,13922.2],[14677.0,13916.3],[14678.8,13909.0],[14681.3,13902.2],[14683.6,13895.1],[14686.2,13888.6],[14689.5,13881.9],[14693.7,13875.7],[14698.7,13869.9],[14705.4,13864.6],[14712.9,13860.1],[14720.8,13856.0],[14728.6,13852.5],[14735.4,13848.8]]],["#c9ced4",1.6,"ST-44 SAFER-Barriere an Kurve 12: Stahlrohrwand vor Schaumstoffblöcken vor Betonwand",[[14917.8,13742.4],[14923.4,13742.2],[14929.3,13741.9],[14934.3,13740.2],[14938.8,13737.2],[14942.6,13733.5],[14946.5,13729.7],[14950.3,13726.0],[14954.3,13722.6],[14958.2,13719.1],[14961.9,13715.5],[14965.4,13711.6],[14968.6,13707.5],[14972.6,13704.2],[14976.2,13700.5],[14979.7,13696.7],[14983.1,13692.9],[14986.7,13689.1],[14990.5,13685.6],[14994.6,13682.0],[14998.1,13678.2],[15002.1,13674.4],[15005.8,13670.5],[15008.7,13666.1],[15011.2,13661.3],[15013.9,13656.8]]],["#262626",2.0,"ST-44 Reifenstapel an Kurve 13, mehrreihig verschraubt, mit Förderband davor, vor der Leitplanke",[[14911.5,13367.9],[14911.1,13362.9],[14910.7,13357.4],[14910.1,13346.8],[14911.2,13329.7],[14915.3,13311.5],[14922.4,13294.3],[14932.1,13278.5],[14944.5,13264.4],[14958.9,13252.7],[14975.0,13243.4],[14992.6,13236.9],[15010.7,13233.4],[15029.3,13232.9],[15047.9,13235.5],[15065.6,13241.0],[15081.4,13250.7],[15094.3,13264.1],[15102.9,13279.9],[15107.1,13297.2],[15106.3,13314.0],[15097.3,13326.8],[15086.8,13335.4],[15077.7,13343.1],[15070.2,13350.4],[15064.3,13357.3]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[16561.6,14184.0],[16560.8,14188.9],[16560.1,14193.8],[16559.3,14198.8],[16558.5,14203.7],[16557.7,14208.7],[16556.9,14213.6],[16556.2,14218.5],[16555.4,14223.5],[16554.6,14228.4],[16553.8,14233.3],[16553.0,14238.3],[16552.2,14243.2],[16551.5,14248.2],[16550.7,14253.1],[16549.9,14258.0],[16549.1,14263.0],[16548.3,14267.9],[16547.6,14272.9],[16546.8,14277.8],[16546.0,14282.7],[16545.2,14287.7],[16544.4,14292.6],[16543.6,14297.5],[16542.9,14302.5],[16542.1,14307.4],[16541.3,14312.4],[16540.5,14317.3],[16539.7,14322.2],[16538.9,14327.2],[16538.2,14332.1],[16537.4,14337.1],[16536.6,14342.0],[16535.8,14346.9],[16535.1,14351.5],[16534.2,14356.1],[16533.2,14361.0],[16532.3,14365.9],[16531.3,14370.8],[16530.4,14375.7],[16529.4,14380.7],[16528.4,14385.6],[16527.5,14390.5],[16526.5,14395.4],[16525.6,14400.3],[16524.6,14405.2],[16523.7,14410.1],[16522.7,14415.0],[16521.8,14419.9],[16520.8,14424.8],[16519.9,14429.7],[16518.9,14434.6],[16518.0,14439.6],[16517.0,14444.5],[16516.0,14449.4],[16515.1,14454.3],[16514.1,14459.2]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[16408.1,14738.6],[16404.6,14739.0],[16401.1,14739.4],[16397.5,14739.5],[16393.9,14739.4],[16390.2,14739.0],[16386.6,14738.3],[16382.5,14737.2],[16377.9,14735.6],[16373.2,14733.8],[16368.6,14732.0],[16364.0,14730.0],[16359.4,14728.1],[16354.8,14726.1],[16350.2,14724.2],[16345.6,14722.2],[16341.0,14720.2],[16336.4,14718.3],[16331.8,14716.3],[16327.2,14714.4],[16322.6,14712.4],[16317.9,14710.5],[16313.3,14708.5],[16308.7,14706.6],[16304.1,14704.6],[16299.5,14702.7],[16294.9,14700.7],[16290.3,14698.8],[16285.7,14696.8],[16281.1,14694.9],[16276.2,14692.8],[16271.3,14690.9],[16266.6,14689.1],[16261.9,14687.3],[16257.2,14685.5],[16252.6,14683.7],[16247.9,14681.9],[16243.2,14680.1],[16238.6,14678.3],[16233.9,14676.5],[16229.2,14674.7],[16224.6,14672.9],[16219.9,14671.1],[16215.2,14669.4],[16210.6,14667.6],[16205.9,14665.8],[16201.2,14664.0],[16196.6,14662.2]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15823.3,14640.5],[15819.3,14639.6],[15815.2,14638.7],[15811.1,14637.7],[15807.0,14636.7],[15803.0,14635.5],[15798.9,14634.2],[15794.9,14632.7],[15790.9,14631.1],[15787.5,14628.5],[15784.7,14625.1],[15782.7,14620.7],[15781.5,14615.7],[15781.3,14609.9],[15781.3,14604.2],[15781.6,14598.7],[15782.3,14593.2],[15783.2,14587.9],[15783.8,14583.3],[15783.9,14579.3],[15783.5,14575.9],[15782.6,14573.0],[15781.1,14570.5],[15779.3,14567.2],[15776.8,14562.8],[15774.3,14558.3],[15770.9,14552.2],[15767.2,14546.5],[15763.6,14541.0],[15759.5,14535.3],[15755.6,14530.3],[15751.2,14524.8],[15746.4,14520.6],[15740.5,14516.5],[15733.9,14513.6],[15727.0,14511.5],[15719.2,14510.2],[15711.9,14509.5],[15704.4,14508.9],[15697.2,14508.8],[15689.8,14508.7],[15683.1,14508.4],[15677.0,14507.5],[15671.1,14506.1],[15665.9,14504.3],[15660.9,14501.8],[15655.9,14499.5],[15650.7,14497.2],[15645.5,14495.3],[15640.3,14493.4],[15634.8,14491.7],[15629.6,14490.2],[15624.1,14488.8],[15618.8,14487.6],[15613.2,14486.5],[15607.7,14485.7],[15602.2,14484.9],[15596.5,14484.5],[15591.1,14484.1],[15585.4,14483.9],[15580.0,14483.9],[15574.7,14483.9],[15569.5,14484.1],[15564.5,14484.3],[15559.5,14484.5],[15554.5,14484.6],[15549.5,14484.7],[15544.5,14484.7],[15539.7,14484.5],[15535.0,14484.1],[15530.2,14483.5],[15525.2,14483.0],[15520.3,14482.4],[15516.1,14481.8],[15511.8,14480.9],[15506.8,14480.1],[15501.9,14479.4],[15497.5,14478.9],[15493.4,14478.3],[15488.7,14477.6],[15483.8,14476.9],[15479.0,14476.2],[15474.9,14475.6],[15470.7,14474.7],[15465.8,14473.6],[15460.9,14472.5],[15456.6,14471.6],[15452.6,14470.5],[15448.1,14469.2],[15443.3,14467.8],[15438.6,14466.4],[15434.7,14465.2],[15430.6,14463.7],[15426.0,14461.9],[15421.3,14460.2],[15417.1,14458.6],[15413.3,14457.0],[15409.0,14455.0],[15404.5,14452.9],[15400.1,14450.9],[15396.3,14449.1],[15392.6,14447.1],[15388.2,14444.7],[15383.7,14442.4],[15379.8,14440.5],[15376.0,14438.6],[15371.8,14436.4],[15367.3,14434.1],[15362.9,14432.0],[15359.1,14430.1],[15355.2,14427.9],[15350.9,14425.4],[15346.6,14422.7],[15342.8,14420.3],[15339.4,14417.7],[15335.7,14414.6],[15331.9,14411.4],[15328.2,14408.1],[15324.7,14405.0],[15321.2,14401.8],[15317.6,14398.4],[15313.9,14395.0],[15310.3,14391.6],[15306.6,14388.2],[15302.9,14384.8],[15299.3,14381.4],[15295.6,14377.9],[15292.0,14374.5],[15288.3,14371.1],[15284.7,14367.7],[15281.0,14364.3],[15277.3,14360.9],[15273.7,14357.5],[15270.0,14354.1],[15266.4,14350.7],[15262.7,14347.3],[15259.1,14343.8],[15255.2,14340.2],[15251.1,14336.7],[15247.3,14333.4],[15243.5,14330.1],[15239.7,14326.9],[15235.9,14323.6],[15232.1,14320.3],[15228.3,14317.1],[15224.5,14313.8],[15220.7,14310.6],[15217.3,14306.5],[15213.8,14301.5],[15210.8,14296.1],[15208.7,14290.5],[15207.2,14284.1],[15205.6,14277.8],[15204.0,14271.4],[15202.5,14265.1],[15200.9,14258.7],[15198.8,14253.0],[15196.3,14248.0],[15191.8,14242.7],[15186.1,14238.1],[15181.4,14235.2],[15177.1,14232.6],[15172.8,14230.0]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15062.8,14143.2],[15058.1,14141.5],[15053.7,14139.1],[15049.3,14136.7],[15044.9,14134.3],[15040.6,14131.8],[15036.2,14129.4],[15031.8,14127.0],[15027.3,14124.5],[15021.8,14121.6],[15014.8,14118.9],[15007.3,14117.1],[14999.6,14116.4],[14992.0,14116.9],[14984.4,14118.4],[14977.2,14120.9],[14970.4,14124.5],[14964.1,14129.0],[14958.9,14133.9],[14955.8,14137.4],[14953.9,14139.1],[14952.0,14140.4],[14949.9,14141.4],[14947.7,14142.1],[14945.5,14142.5],[14943.2,14142.6],[14940.9,14142.3],[14938.6,14141.7],[14936.1,14140.6],[14932.7,14138.7],[14928.3,14136.3],[14924.0,14133.9],[14919.6,14131.5],[14915.2,14129.0],[14910.9,14126.6],[14906.5,14124.2],[14902.1,14121.8],[14897.7,14119.3],[14893.4,14116.9],[14889.0,14114.5],[14884.7,14112.1],[14880.6,14109.8],[14876.5,14107.4],[14872.3,14104.8],[14868.3,14102.5],[14864.8,14100.0],[14861.0,14097.1],[14857.2,14094.0],[14853.9,14091.1],[14850.9,14087.9],[14847.3,14084.3],[14844.2,14081.0],[14841.4,14077.8],[14838.3,14074.2],[14835.0,14070.5],[14832.2,14067.4],[14829.5,14064.2],[14826.1,14060.4],[14823.0,14057.1],[14820.3,14054.0],[14817.4,14050.4],[14814.3,14046.5],[14811.7,14043.3],[14809.3,14039.8],[14806.4,14035.7],[14803.8,14032.0],[14801.5,14028.5],[14799.2,14024.6],[14796.6,14020.3],[14794.4,14016.7],[14792.6,14013.0],[14790.3,14008.6],[14788.2,14004.5],[14786.4,14000.7],[14784.7,13996.5],[14782.7,13991.9],[14781.1,13988.0],[14779.7,13984.1],[14778.1,13979.4],[14776.6,13975.0],[14775.3,13971.1],[14774.2,13966.7],[14772.9,13961.8],[14771.8,13957.8],[14771.0,13953.7],[14770.0,13948.8],[14769.1,13944.3],[14768.5,13940.2],[14767.9,13935.7],[14767.3,13930.7],[14766.8,13926.5],[14766.5,13922.4],[14766.3,13917.4],[14766.0,13912.8],[14765.9,13908.6],[14766.0,13904.3],[14766.0,13900.2],[14766.2,13895.9],[14766.2,13891.7],[14766.5,13887.5],[14766.6,13883.2],[14767.0,13879.0],[14767.5,13874.6],[14768.1,13870.4],[14768.9,13866.0],[14770.0,13861.8],[14771.3,13857.6],[14772.8,13853.5],[14774.6,13849.5],[14776.5,13845.6],[14778.7,13841.8],[14780.9,13838.0],[14783.3,13834.4],[14785.7,13830.8],[14788.4,13827.3],[14791.1,13823.9],[14793.9,13820.6],[14796.9,13817.3],[14799.9,13814.2],[14803.1,13811.1],[14806.3,13808.2],[14809.7,13805.4],[14813.1,13802.7],[14816.7,13800.1],[14820.2,13797.6],[14823.9,13795.3],[14827.7,13793.0],[14831.5,13791.0],[14835.4,13789.0],[14839.3,13787.2],[14843.6,13785.4],[14847.9,13783.6],[14852.4,13781.8],[14857.1,13780.0],[14862.1,13779.2],[14867.6,13779.4]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15338.0,14074.8],[15346.4,14076.5],[15354.5,14077.7],[15362.8,14077.6],[15371.4,14076.0],[15379.3,14072.9],[15387.5,14068.4],[15394.7,14062.6],[15401.9,14056.4],[15408.4,14050.8],[15415.0,14045.7],[15421.2,14041.1],[15427.5,14038.2],[15434.1,14036.8],[15440.2,14036.5],[15446.3,14037.2],[15452.2,14039.0],[15458.0,14040.8],[15463.6,14041.7],[15468.9,14041.8],[15474.0,14041.1],[15478.8,14039.6],[15483.3,14037.4],[15487.8,14035.2],[15492.3,14033.0],[15496.9,14030.8],[15501.4,14028.7],[15506.0,14026.6],[15510.9,14024.5],[15518.1,14021.6],[15528.0,14016.2],[15538.3,14009.1],[15547.4,14001.1],[15555.5,13992.0],[15562.5,13982.0],[15568.6,13971.6],[15572.9,13961.7],[15574.5,13957.0],[15574.1,13957.9],[15573.1,13959.6],[15571.7,13961.3],[15570.2,13962.8],[15568.3,13963.3],[15565.7,13962.8],[15564.2,13960.8],[15565.7,13956.8],[15568.9,13951.2],[15572.2,13945.6],[15575.6,13940.0],[15579.0,13934.4],[15582.4,13928.8],[15586.1,13924.0],[15590.0,13920.0],[15594.2,13916.8],[15598.6,13914.4],[15603.4,13912.8],[15608.1,13911.2],[15612.8,13909.6],[15617.6,13908.0],[15622.3,13906.4],[15627.1,13904.8],[15631.8,13903.2],[15636.5,13901.6],[15641.3,13900.0],[15646.0,13898.4],[15650.7,13896.8],[15655.5,13895.2],[15660.2,13893.6],[15665.0,13892.0],[15669.7,13890.4],[15674.4,13888.8],[15679.2,13887.2],[15683.9,13885.6],[15688.6,13884.0],[15693.4,13882.4],[15698.1,13880.8],[15702.8,13879.2],[15707.6,13877.6],[15712.3,13876.0],[15717.1,13874.4],[15721.8,13872.8],[15726.5,13871.2],[15731.3,13869.6],[15736.0,13868.0],[15740.7,13866.4],[15745.5,13864.8],[15750.2,13863.2],[15754.9,13861.6],[15759.7,13860.0],[15764.4,13858.4],[15769.2,13856.8],[15773.9,13855.2],[15778.6,13853.6],[15783.4,13852.0],[15788.1,13850.4],[15792.8,13848.8],[15797.6,13847.2],[15802.3,13845.6],[15807.1,13844.0],[15811.8,13842.4],[15816.5,13840.8],[15821.3,13839.2],[15826.0,13837.6],[15830.7,13836.0],[15835.5,13834.4],[15840.2,13832.8],[15844.9,13831.2],[15849.7,13829.6],[15854.4,13828.0],[15859.2,13826.4],[15863.9,13824.8],[15868.6,13823.2],[15873.4,13821.6],[15878.1,13820.0],[15882.8,13818.4],[15887.6,13816.8],[15892.3,13815.2],[15897.0,13813.5],[15901.8,13811.9],[15906.5,13810.3],[15911.3,13808.7],[15916.0,13807.1],[15920.7,13805.5],[15925.5,13803.9],[15930.2,13802.3],[15934.9,13800.7],[15939.7,13799.1],[15944.4,13797.5],[15949.2,13795.9],[15953.9,13794.3],[15958.6,13792.7],[15963.4,13791.1],[15967.9,13789.6],[15972.4,13788.2],[15977.0,13786.8],[15981.8,13785.3],[15986.6,13783.9],[15991.4,13782.5],[15996.2,13781.0],[16001.0,13779.8],[16005.9,13778.6],[16010.6,13777.7],[16014.9,13777.1],[16019.5,13776.9],[16024.5,13776.6],[16029.6,13776.2],[16034.6,13775.9],[16039.7,13775.6],[16044.7,13775.1],[16049.7,13774.4],[16054.6,13773.7],[16058.6,13772.9],[16062.7,13772.3],[16067.6,13771.5],[16072.6,13770.8],[16077.5,13770.0],[16082.5,13769.3],[16087.4,13768.5],[16092.3,13767.8],[16097.3,13767.0],[16101.9,13766.3],[16106.4,13765.8],[16111.3,13765.2],[16116.2,13764.6],[16121.2,13763.9],[16126.1,13763.0],[16131.0,13761.9],[16135.9,13760.7],[16140.8,13759.4],[16145.7,13758.0],[16150.2,13756.7],[16154.8,13755.5],[16159.6,13754.3],[16164.5,13753.3],[16169.5,13752.4],[16174.3,13751.7],[16178.6,13751.3],[16183.1,13751.3],[16188.1,13751.2],[16193.1,13751.1],[16198.1,13751.1],[16202.6,13751.0],[16206.9,13751.2],[16211.7,13751.5],[16216.7,13751.8],[16221.7,13752.1],[16226.5,13752.5],[16230.8,13753.0],[16235.2,13754.0],[16240.1,13755.0],[16245.0,13756.2],[16249.9,13757.4],[16254.2,13758.6],[16258.2,13759.9],[16262.9,13761.4],[16267.7,13762.8],[16272.5,13764.1],[16277.1,13765.3],[16281.2,13766.3],[16285.4,13767.5],[16290.2,13768.8],[16295.0,13770.1],[16299.9,13771.5],[16304.0,13772.6],[16308.0,13774.0],[16312.5,13775.6],[16317.2,13777.2],[16321.9,13778.9],[16326.4,13780.5],[16330.3,13782.0],[16334.3,13783.7],[16338.9,13785.7],[16343.5,13787.7],[16348.1,13789.7],[16352.1,13791.4],[16355.8,13793.3],[16360.1,13795.5],[16364.5,13797.9],[16368.9,13800.2],[16373.1,13802.3],[16376.8,13804.3],[16380.5,13806.7],[16384.8,13809.3],[16389.1,13811.8],[16393.5,13814.2],[16397.3,13816.2],[16401.0,13818.2],[16405.3,13820.6],[16409.7,13823.1],[16414.1,13825.5],[16418.3,13827.9],[16422.0,13830.0],[16425.8,13832.5],[16429.9,13835.5],[16433.9,13838.5],[16437.8,13841.6],[16441.2,13844.4],[16444.3,13847.4],[16447.9,13850.8],[16451.5,13854.2],[16455.1,13857.7],[16458.6,13860.9],[16461.6,13864.0],[16464.7,13867.4],[16468.1,13871.1],[16471.4,13874.8],[16474.8,13878.5],[16477.8,13881.7],[16480.5,13885.1],[16483.5,13889.0],[16486.6,13892.9],[16489.7,13896.8],[16492.7,13900.6],[16495.3,13904.0],[16497.9,13907.8],[16500.7,13912.0],[16503.5,13916.1],[16506.3,13920.2],[16508.8,13923.8],[16511.0,13927.6],[16513.5,13931.8],[16516.0,13936.2],[16518.5,13940.5],[16520.9,13944.6],[16523.0,13948.4],[16525.0,13952.5],[16527.2,13957.0],[16529.4,13961.5],[16531.6,13965.9],[16533.6,13969.9],[16535.2,13973.9],[16537.1,13978.5],[16539.0,13983.1],[16540.9,13987.7],[16542.7,13992.1],[16544.2,13996.1],[16545.6,14000.5],[16547.2,14005.3],[16548.7,14010.0],[16550.3,14014.8],[16551.7,14018.9],[16552.7,14023.1],[16553.9,14027.9],[16555.2,14032.8],[16556.4,14037.6],[16557.5,14042.2],[16558.5,14046.4],[16559.3,14051.0],[16560.1,14055.9],[16561.0,14060.8],[16561.9,14065.8],[16562.7,14070.0],[16563.1,14074.4],[16563.7,14079.3],[16564.2,14084.3],[16564.7,14089.2],[16565.2,14093.9],[16565.5,14098.2],[16565.7,14102.9],[16565.9,14107.9],[16566.1,14112.9],[16566.3,14117.9],[16566.4,14122.2],[16566.3,14126.5],[16566.1,14131.5],[16565.9,14136.5],[16565.8,14141.5],[16565.6,14146.2],[16565.3,14150.5],[16564.8,14155.1],[16564.3,14160.1],[16563.8,14165.1]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[16599.2,14189.9],[16598.4,14194.8],[16597.6,14199.8],[16596.8,14204.7],[16596.0,14209.7],[16595.3,14214.6],[16594.5,14219.5],[16593.7,14224.5],[16592.9,14229.4],[16592.1,14234.3],[16591.3,14239.3],[16590.6,14244.2],[16589.8,14249.2],[16589.0,14254.1],[16588.2,14259.0],[16587.4,14264.0],[16586.6,14268.9],[16585.9,14273.9],[16585.1,14278.8],[16584.3,14283.7],[16583.5,14288.7],[16582.7,14293.6],[16582.0,14298.5],[16581.2,14303.5],[16580.4,14308.4],[16579.6,14313.4],[16578.8,14318.3],[16578.0,14323.2],[16577.3,14328.2],[16576.5,14333.1],[16575.7,14338.1],[16574.9,14343.0],[16574.1,14347.9],[16573.3,14352.9],[16572.5,14358.2],[16571.5,14363.4],[16570.5,14368.3],[16569.6,14373.2],[16568.6,14378.1],[16567.7,14383.0],[16566.7,14387.9],[16565.7,14392.8],[16564.8,14397.7],[16563.8,14402.6],[16562.9,14407.5],[16561.9,14412.4],[16561.0,14417.4],[16560.0,14422.3],[16559.1,14427.2],[16558.1,14432.1],[16557.2,14437.0],[16556.2,14441.9],[16555.3,14446.8],[16554.3,14451.7],[16553.3,14456.6],[16552.4,14461.5],[16551.4,14466.4],[16550.5,14471.3],[16549.5,14476.3],[16548.6,14481.2],[16547.6,14486.1],[16546.7,14491.0],[16545.7,14495.9],[16544.8,14500.8],[16543.8,14505.7],[16542.9,14510.6],[16541.9,14515.5],[16540.9,14520.4],[16540.0,14525.3],[16539.0,14530.3],[16537.9,14535.6],[16536.8,14540.7],[16535.6,14545.5],[16534.5,14550.4],[16533.4,14555.3],[16532.3,14560.1],[16531.1,14565.0],[16530.0,14569.9],[16528.9,14574.8],[16527.8,14579.6],[16526.6,14584.5],[16525.5,14589.4],[16524.4,14594.3],[16523.3,14599.1],[16522.1,14604.0],[16521.0,14608.9],[16521.5,14614.1]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[16423.2,14848.2],[16412.3,14844.1],[16402.0,14837.7],[16392.8,14829.0],[16384.7,14819.8],[16377.7,14810.2],[16372.0,14800.3],[16367.4,14790.2],[16363.9,14781.9],[16361.0,14775.3],[16357.7,14770.4],[16353.7,14767.0],[16349.1,14765.0],[16344.5,14763.0],[16339.9,14761.1],[16335.3,14759.1],[16330.7,14757.2],[16326.1,14755.2],[16321.5,14753.3],[16316.9,14751.3],[16312.3,14749.4],[16307.7,14747.4],[16303.1,14745.5],[16298.5,14743.5],[16293.9,14741.6],[16289.3,14739.6],[16284.7,14737.6],[16280.1,14735.7],[16275.5,14733.7],[16270.9,14731.8],[16266.3,14729.8],[16262.0,14728.0],[16257.6,14726.3],[16253.0,14724.5],[16248.3,14722.7],[16243.6,14721.0],[16239.0,14719.2],[16234.3,14717.4],[16229.6,14715.6],[16225.0,14713.8],[16220.3,14712.0],[16215.6,14710.2],[16210.9,14708.4],[16206.3,14706.6],[16201.6,14704.8],[16196.9,14703.0],[16192.3,14701.2],[16187.6,14699.5],[16182.9,14697.7],[16178.3,14695.9],[16173.6,14694.1],[16168.9,14692.3],[16164.3,14690.5],[16159.6,14688.7],[16155.2,14687.0],[16150.8,14685.5],[16146.1,14683.9],[16141.4,14682.2],[16136.7,14680.6],[16131.9,14679.0],[16127.2,14677.3],[16122.5,14675.7],[16117.7,14674.1],[16113.0,14672.5],[16108.3,14670.8],[16103.6,14669.2],[16098.8,14667.6],[16094.1,14666.0],[16089.4,14664.3],[16084.7,14662.7],[16079.9,14661.1],[16075.2,14659.4],[16070.5,14657.8],[16065.7,14656.3],[16060.9,14654.9],[16056.1,14653.6],[16051.2,14652.4],[16046.7,14651.4],[16042.3,14650.6],[16037.9,14650.0],[16033.7,14649.5],[16029.3,14649.2],[16025.1,14648.9],[16020.8,14648.6],[16016.7,14648.3],[16012.4,14648.2],[16008.3,14648.0],[16004.1,14648.0],[15999.8,14648.1],[15995.7,14648.3],[15991.4,14648.7],[15987.3,14649.2],[15983.1,14649.9],[15979.0,14650.7],[15974.8,14651.7],[15970.8,14652.6],[15966.7,14653.8],[15962.7,14654.8],[15958.7,14656.1],[15954.5,14657.2],[15950.5,14658.5],[15946.3,14659.9],[15942.4,14661.4],[15938.5,14664.0],[15934.7,14667.4],[15931.1,14671.9],[15927.3,14677.4],[15923.6,14683.6],[15919.6,14689.9],[15915.3,14696.2],[15910.6,14702.4],[15905.5,14708.5],[15899.9,14713.6],[15893.8,14717.7]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15763.3,14666.1],[15759.7,14660.9],[15755.9,14656.4],[15751.6,14652.6],[15746.9,14649.3],[15742.2,14645.9],[15737.7,14642.2],[15733.3,14638.5],[15729.0,14634.5],[15724.9,14630.3],[15721.1,14625.8],[15717.5,14621.2],[15714.2,14616.4],[15711.1,14611.4],[15708.5,14606.5],[15706.0,14602.2],[15703.6,14597.8],[15701.6,14594.2],[15699.3,14590.7],[15696.9,14587.0],[15694.5,14583.7],[15691.8,14580.2],[15689.2,14576.9],[15686.4,14573.5],[15683.8,14570.3],[15681.0,14567.1],[15678.2,14563.7],[15675.4,14560.5],[15672.4,14557.1],[15669.4,14554.1],[15666.2,14550.9],[15663.0,14548.0],[15659.6,14545.2],[15656.0,14542.6],[15652.3,14540.3],[15648.4,14538.0],[15644.5,14536.1],[15640.4,14534.2],[15636.4,14532.4],[15632.3,14530.9],[15628.1,14529.4],[15624.0,14528.1],[15619.6,14526.8],[15615.4,14525.8],[15611.0,14524.8],[15606.8,14524.0],[15602.3,14523.3],[15598.0,14522.7],[15593.7,14522.4],[15589.1,14522.0],[15584.8,14521.9],[15580.2,14521.9],[15575.5,14521.9],[15570.8,14522.1],[15565.8,14522.3],[15560.8,14522.4],[15555.8,14522.6],[15550.8,14523.9],[15545.9,14526.2],[15540.7,14529.6],[15535.3,14533.9],[15530.1,14539.2],[15525.1,14544.5],[15519.8,14549.9],[15513.0,14555.1],[15506.1,14560.0],[15500.8,14563.9],[15495.6,14566.7],[15488.9,14568.3],[15481.4,14568.5],[15475.7,14567.7],[15470.7,14567.0],[15465.4,14566.2]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15344.5,14524.5],[15340.6,14521.2],[15335.9,14516.1],[15331.4,14509.6],[15328.9,14503.0],[15327.6,14495.8],[15326.0,14488.4],[15323.6,14480.4],[15321.9,14472.4],[15321.1,14465.2],[15319.6,14458.8],[15317.1,14452.9],[15314.0,14447.6],[15310.8,14443.3],[15307.0,14440.1],[15303.2,14436.7],[15299.2,14433.2],[15295.3,14429.6],[15291.6,14426.2],[15288.0,14422.8],[15284.3,14419.4],[15280.7,14416.0],[15277.0,14412.6],[15273.4,14409.1],[15269.7,14405.7],[15266.1,14402.3],[15262.4,14398.9],[15258.7,14395.5],[15255.1,14392.1],[15251.4,14388.7],[15247.8,14385.3],[15244.1,14381.9],[15240.5,14378.5],[15236.8,14375.0],[15233.1,14371.6],[15229.7,14368.4],[15226.2,14365.4],[15222.5,14362.2],[15218.7,14358.9],[15214.9,14355.7],[15211.1,14352.4],[15207.3,14349.2],[15203.5,14345.9],[15199.7,14342.6],[15196.0,14339.4],[15191.8,14336.9],[15187.5,14335.6],[15182.5,14335.1],[15176.5,14334.9],[15169.9,14335.4],[15163.4,14335.8],[15156.9,14336.3],[15150.3,14336.8],[15143.8,14337.3],[15137.8,14337.1],[15132.3,14336.2],[15128.7,14335.6],[15125.9,14334.9],[15122.1,14332.6],[15117.8,14330.0],[15113.6,14327.4],[15109.3,14324.8],[15105.0,14322.2],[15100.7,14319.6],[15096.5,14317.0],[15092.2,14314.4],[15088.0,14311.8],[15082.0,14308.1],[15073.0,14301.6],[15063.5,14292.6],[15055.4,14282.4],[15048.8,14271.1],[15043.9,14259.0],[15040.7,14246.3],[15039.4,14233.3],[15039.9,14220.3],[15042.0,14208.3],[15043.6,14202.9],[15043.4,14204.6],[15043.2,14207.7],[15044.2,14210.6],[15045.9,14213.2],[15047.7,14215.5],[15050.4,14216.9],[15053.8,14217.2],[15057.0,14216.7],[15059.6,14214.7],[15059.8,14210.1],[15057.7,14204.1],[15055.4,14198.0],[15053.0,14191.8],[15050.3,14186.5],[15047.2,14181.8],[15043.6,14177.9],[15039.6,14174.8],[15035.3,14172.3],[15030.9,14169.9],[15026.5,14167.5],[15022.1,14165.1],[15017.8,14162.6],[15013.4,14160.2],[15009.2,14157.9],[15005.9,14156.1],[15003.6,14155.2],[15001.3,14154.6],[14999.0,14154.4],[14996.7,14154.6],[14994.5,14155.0],[14992.3,14155.8],[14990.2,14156.9],[14988.4,14158.2],[14986.3,14160.2],[14982.8,14164.1],[14977.3,14169.1],[14970.9,14173.4],[14964.0,14176.7],[14956.7,14179.1],[14949.1,14180.3],[14941.4,14180.5],[14933.8,14179.6],[14926.4,14177.7],[14919.7,14174.9],[14914.4,14172.0],[14909.9,14169.5],[14905.6,14167.1],[14901.2,14164.7],[14896.8,14162.3],[14892.4,14159.9],[14888.1,14157.4],[14883.7,14155.0],[14879.3,14152.6],[14874.9,14150.2],[14870.6,14147.7],[14866.2,14145.3],[14861.5,14142.7],[14857.0,14140.0],[14852.7,14137.4],[14848.0,14134.6],[14842.6,14132.5],[14836.8,14131.6],[14830.4,14131.9],[14822.5,14132.5],[14813.8,14133.8],[14805.8,14135.6],[14797.0,14136.8],[14787.6,14137.1],[14779.0,14137.9],[14771.7,14138.1],[14763.5,14135.7],[14756.6,14132.1],[14752.3,14129.3],[14747.8,14124.6],[14742.8,14118.7],[14738.9,14113.9],[14735.7,14110.0],[14730.9,14104.0],[14726.5,14097.8],[14723.7,14093.7],[14720.0,14088.4],[14715.8,14082.0],[14712.6,14076.6],[14710.0,14072.3],[14706.1,14065.7],[14702.6,14058.9],[14700.3,14054.4],[14697.4,14048.8],[14694.2,14041.8],[14691.7,14036.0],[14689.7,14031.4],[14686.8,14024.3],[14684.2,14017.1],[14682.6,14012.3],[14680.6,14006.4],[14678.3,13999.1],[14676.6,13992.8],[14675.3,13988.0],[14673.4,13980.7],[14671.9,13973.2],[14670.9,13968.1],[14669.7,13962.1],[14668.5,13954.5]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[14711.7,13853.2],[14719.6,13849.4],[14726.5,13845.5],[14732.2,13841.5],[14736.9,13837.3],[14740.5,13832.8],[14743.0,13827.7],[14745.8,13822.9],[14748.6,13817.9],[14751.7,13813.3],[14754.9,13808.6],[14758.3,13804.1],[14761.7,13799.7],[14765.5,13795.4],[14769.2,13791.3],[14773.2,13787.2],[14777.2,13783.4],[14781.4,13779.6],[14785.7,13776.0],[14790.1,13772.4],[14794.6,13769.2],[14799.3,13765.9],[14804.0,13763.0],[14808.8,13760.0],[14813.9,13757.4],[14818.8,13754.8],[14824.0,13752.5],[14828.9,13750.3],[14833.8,13748.3],[14838.6,13746.4],[14843.3,13744.6],[14847.9,13742.7],[14852.5,13740.7],[14857.0,13738.6],[14861.5,13736.3],[14866.0,13734.0],[14870.4,13731.7],[14874.9,13729.3],[14879.3,13727.0],[14883.8,13724.6],[14888.3,13722.4],[14892.8,13720.3],[14897.2,13718.3],[14901.4,13716.5],[14905.8,13714.6],[14909.6,13713.0],[14913.3,13711.0],[14917.4,13709.0],[14921.0,13706.9],[14924.9,13704.5],[14928.4,13702.4],[14931.9,13699.9],[14935.5,13697.3],[14938.8,13694.8],[14942.3,13691.9],[14945.5,13689.2],[14948.6,13686.3],[14951.9,13683.3],[14954.8,13680.3],[14957.8,13676.9],[14960.7,13673.9],[14963.6,13670.6],[14966.6,13667.4],[14969.4,13664.3],[14972.4,13660.8],[14975.2,13657.6],[14978.0,13654.0],[14980.7,13650.5],[14983.2,13647.0],[14985.7,13643.1],[14987.8,13639.3],[14989.8,13635.2],[14991.6,13631.1],[14993.0,13627.0],[14994.5,13622.6],[14995.7,13618.5],[14996.9,13614.0],[14998.0,13609.8],[14998.8,13605.5],[14999.7,13601.0],[15000.3,13596.7],[15000.9,13592.1],[15001.4,13587.8],[15001.6,13583.4],[15001.8,13578.8],[15001.8,13574.5],[15001.7,13569.8],[15001.6,13565.5],[15001.1,13561.1],[15000.7,13556.6],[15000.1,13552.3],[14999.3,13547.6],[14998.5,13542.8],[14997.7,13537.9],[14996.8,13533.0],[14996.0,13528.1],[14995.1,13523.1],[14994.2,13518.2],[14993.3,13513.3],[14992.5,13508.4],[14991.6,13503.4],[14990.7,13498.5],[14989.9,13493.6],[14989.0,13488.7],[14988.1,13483.7],[14987.2,13478.3],[14986.6,13473.0],[14985.9,13468.0],[14985.3,13463.1],[14984.6,13458.1],[14984.0,13453.1],[14983.4,13448.2],[14982.7,13443.2],[14980.5,13438.5],[14976.6,13433.9],[14971.2,13429.6],[14964.1,13425.5],[14955.4,13421.3],[14946.6,13416.2],[14938.0,13410.9],[14929.5,13406.6],[14921.1,13402.2],[14914.2,13397.8],[14908.9,13393.2],[14905.3,13388.5],[14903.3,13383.6],[14902.9,13378.6],[14902.4,13373.7],[14902.0,13368.7],[14901.6,13363.7],[14901.2,13358.2],[14900.6,13346.8],[14901.8,13328.4],[14906.3,13308.6],[14913.9,13290.0],[14924.5,13272.9],[14937.9,13257.6],[14953.5,13244.9],[14970.9,13234.8],[14990.0,13227.7],[15009.7,13223.9],[15029.9,13223.4],[15050.1,13226.2],[15069.2,13232.2],[15086.4,13242.7],[15100.5,13257.0],[15110.3,13273.9],[15115.4,13292.4],[15115.2,13310.7]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15249.5,13834.5],[15251.6,13839.0],[15253.7,13843.5],[15255.8,13848.0],[15258.0,13852.6],[15260.1,13857.1],[15262.2,13861.6],[15264.4,13866.1],[15266.7,13870.6],[15269.1,13875.0],[15271.6,13879.3],[15274.2,13883.6],[15276.8,13887.9],[15279.3,13892.3],[15281.9,13896.6],[15284.4,13900.9],[15286.8,13905.3],[15289.1,13909.8],[15291.3,13914.1],[15293.0,13917.8],[15294.8,13921.2],[15296.8,13924.8],[15298.9,13928.2],[15301.3,13931.6],[15303.6,13934.8],[15306.3,13938.0],[15308.9,13941.0],[15311.7,13943.8],[15314.7,13946.6],[15317.7,13949.2],[15320.9,13951.8],[15324.1,13954.1],[15327.6,13956.4],[15330.9,13958.5],[15334.5,13960.5],[15338.1,13962.4],[15341.7,13964.0],[15345.5,13965.6],[15349.3,13967.0],[15353.2,13968.3],[15357.0,13969.3],[15361.1,13970.3],[15364.9,13971.1],[15368.9,13971.7],[15373.0,13972.3],[15376.9,13972.8],[15381.1,13973.3],[15385.1,13973.7],[15389.3,13974.1],[15393.4,13974.3],[15397.5,13973.5],[15401.3,13971.8],[15404.8,13969.0],[15408.0,13965.2],[15410.7,13960.3],[15413.7,13955.2],[15416.7,13949.8]]],["#cbbfa2",4,"ST-44 Serviceweg hinter der Leitplanke, Schotter, 4 m",[[15576.2,13879.2],[15581.5,13879.2],[15586.5,13878.4],[15591.2,13876.8],[15595.9,13875.2],[15600.7,13873.6],[15605.4,13872.0],[15610.2,13870.4],[15614.9,13868.8],[15619.6,13867.2],[15624.4,13865.6],[15629.1,13864.0],[15633.8,13862.4],[15638.6,13860.8],[15643.3,13859.2],[15648.0,13857.6],[15652.8,13856.0],[15657.5,13854.4],[15662.3,13852.8],[15667.0,13851.2],[15671.7,13849.6],[15676.5,13848.0],[15681.2,13846.4],[15685.9,13844.8],[15690.7,13843.2],[15695.4,13841.6],[15700.1,13840.0],[15704.9,13838.4],[15709.6,13836.8],[15714.4,13835.2],[15719.1,13833.6],[15723.8,13832.0],[15728.6,13830.4],[15733.3,13828.8],[15738.0,13827.2],[15742.8,13825.6],[15747.5,13824.0],[15752.3,13822.4],[15757.0,13820.8],[15761.7,13819.2],[15766.5,13817.6],[15771.2,13816.0],[15775.9,13814.4],[15780.7,13812.8],[15785.4,13811.2],[15790.1,13809.6],[15794.9,13808.0],[15799.6,13806.4],[15804.4,13804.8],[15809.1,13803.2],[15813.8,13801.6],[15818.6,13800.0],[15823.3,13798.4],[15828.0,13796.8],[15832.8,13795.2],[15837.5,13793.6],[15842.2,13792.0],[15847.0,13790.4],[15851.7,13788.8],[15856.5,13787.2],[15861.2,13785.6],[15865.9,13784.0],[15870.7,13782.4],[15875.4,13780.8],[15880.1,13779.2],[15884.9,13777.6],[15889.6,13775.9],[15894.4,13774.3],[15899.1,13772.7],[15903.8,13771.1],[15908.6,13769.5],[15913.3,13767.9],[15918.0,13766.3],[15922.8,13764.7],[15927.5,13763.1],[15932.2,13761.5],[15937.0,13759.9],[15941.7,13758.3],[15946.5,13756.7],[15951.2,13755.1],[15956.1,13753.5],[15961.2,13751.9],[15966.1,13750.4],[15970.9,13748.9],[15975.7,13747.5],[15980.5,13746.1],[15985.3,13744.6],[15990.0,13743.1],[15994.7,13741.3],[15999.6,13739.4],[16004.9,13737.3],[16010.1,13735.3],[16014.8,13733.4],[16019.5,13731.6],[16024.2,13729.7],[16028.9,13727.9],[16033.7,13726.2],[16038.5,13724.6],[16043.3,13723.2],[16049.1,13721.8],[16054.8,13720.9],[16059.8,13720.1],[16064.7,13719.4],[16069.7,13718.6],[16074.6,13717.9],[16079.6,13717.1],[16084.5,13716.4],[16089.4,13715.6],[16094.7,13714.8],[16100.2,13714.1],[16105.2,13713.5],[16110.2,13713.0],[16115.2,13712.5],[16120.2,13712.3],[16125.2,13712.1],[16130.2,13712.2],[16135.3,13712.4],[16140.3,13712.6],[16145.7,13712.7],[16151.1,13713.0],[16156.2,13713.4],[16161.3,13713.6],[16166.3,13713.6],[16171.5,13713.5],[16177.1,13713.3],[16182.6,13713.3],[16187.6,13713.2],[16192.6,13713.1],[16197.6,13713.1],[16203.2,13713.0],[16208.8,13713.3],[16214.0,13713.6],[16219.0,13713.9],[16223.9,13714.2],[16229.2,13713.4],[16235.1,13711.7],[16241.0,13709.3],[16246.5,13705.7],[16252.2,13701.0],[16257.8,13696.4],[16264.7,13691.9],[16272.2,13687.9],[16278.6,13683.7],[16284.3,13680.5],[16289.9,13678.4],[16295.8,13677.4],[16303.2,13678.0],[16309.7,13679.8],[16314.5,13681.1],[16319.3,13682.4],[16324.1,13683.8],[16330.7,13685.6],[16337.7,13688.0],[16342.9,13689.8],[16347.6,13691.5],[16352.3,13693.1],[16357.7,13695.0],[16364.6,13697.6],[16370.7,13700.3],[16375.2,13702.3],[16379.8,13704.3],[16384.4,13706.3],[16390.8,13709.1],[16397.3,13712.3],[16402.1,13714.9],[16406.6,13717.2],[16411.0,13719.5],[16416.1,13722.1],[16422.6,13725.7],[16428.2,13729.1],[16432.4,13731.8],[16436.1,13735.3],[16439.3,13739.7],[16443.4,13746.0],[16446.8,13753.6],[16448.0,13761.0],[16448.9,13768.2],[16449.9,13775.5],[16451.2,13783.0],[16452.9,13790.9],[16454.5,13797.8],[16456.3,13803.5],[16458.8,13808.3],[16462.0,13812.3],[16466.3,13815.9],[16470.4,13819.7],[16474.1,13823.3],[16477.7,13826.7],[16481.4,13830.2],[16485.2,13833.8],[16489.2,13837.8],[16492.8,13841.8],[16496.2,13845.5],[16499.5,13849.2],[16502.9,13852.9],[16506.7,13857.0],[16510.2,13861.4],[16513.4,13865.4],[16516.5,13869.4],[16519.6,13873.3],[16522.8,13877.4],[16526.2,13882.0],[16529.3,13886.4],[16532.1,13890.6],[16534.9,13894.7],[16537.7,13898.8],[16540.9,13903.4],[16543.7,13908.3],[16546.3,13912.7],[16548.8,13917.0],[16551.3,13921.3],[16554.0,13925.9],[16556.7,13930.9],[16559.1,13935.7],[16561.3,13940.2],[16563.5,13944.7],[16565.7,13949.2],[16568.2,13954.2],[16570.4,13959.4],[16572.3,13964.1],[16574.2,13968.7],[16576.1,13973.4],[16578.1,13978.3],[16580.0,13983.6],[16581.7,13988.7],[16583.3,13993.4],[16584.8,13998.2],[16586.4,14002.9],[16588.1,14008.3],[16589.6,14013.8],[16590.8,14018.7],[16592.0,14023.5],[16593.2,14028.4],[16594.5,14033.5],[16595.7,14039.0],[16596.7,14044.3],[16597.6,14049.2],[16598.4,14054.2],[16599.3,14059.1],[16600.3,14064.6],[16600.9,14070.3],[16601.5,14075.3],[16602.0,14080.2],[16602.5,14085.2],[16603.1,14090.5],[16603.5,14096.1],[16603.7,14101.5],[16603.9,14106.5],[16604.0,14111.5],[16604.2,14116.5],[16604.4,14122.1],[16604.2,14127.8],[16604.1,14132.8],[16603.9,14137.8],[16603.7,14142.8],[16603.5,14148.1],[16603.2,14153.8],[16602.6,14159.1],[16602.1,14164.1],[16601.6,14169.0]]]],"NM":[["MP0.5",[15254.3,13837.7]],["MP1.3",[15428.3,14041.1]],["MP2.3",[15708.5,13880.4]],["MP2.8",[16011.4,13780.6]],["MP3.8",[16316.2,13780.1]],["MP4.2",[16573.1,13958.3]],["MP4.5",[16588.0,14279.3]],["MP4.8",[16526.2,14599.8]],["MP5.3",[16297.3,14746.3]],["MP5.9",[16000.0,14651.1]],["MP7.9",[15773.4,14550.7]],["MP8.9",[15404.3,14554.2]],["MP9.7",[15142.1,14339.7]],["MP10.4",[14941.3,14183.5]],["MP11.1",[14770.3,13930.4]],["MP11.9",[14945.1,13748.0]],["MP12.7",[15022.1,13423.0]],["MP13.5",[15070.4,13490.6]],["Bg",[16554.0,13968.3]],["Bg",[16178.5,14675.6]],["Bg",[15251.9,14363.2]],["Uhr",[15224.9,13901.1]],["V",[15454.1,14044.7]],["V",[16368.5,14811.8]],["V",[15580.0,14471.9]],["V",[14929.8,14123.4]],["V",[15027.0,13442.6]],["W",[15414.9,14108.8]],["H",[15328.0,13840.6]]]}''')
for _c, _b, _k, _p in _IN["L"]: _GL(np.array(_p), _c, _b, _k)
for _f, _k, _o, _sw, _da, _p in _IN["G"]: _GG(np.array(_p), _f, _k, _o, _sw, _da)
for _n, _q in _IN["NM"]: txt(_q[0], _q[1] + 2, _n, 5 if _n.startswith("MP") else 9, P["kontur"], "bold")
for _n, _q in _RG["KP"].items(): txt(_q[0], _q[1] + 5, _n, 16, P["rot"], "bold")
for _n, _q in _RG["NAMES"]: txt(_q[0], _q[1] + 3, _n, 9, P["kontur"], "bold")
print("RENNSTRECKE", json.dumps(dict(flaechen=len(_RG["G"]), gelaende_km2=round(area(np.array(_RG["RENN"])) / 1e6, 2), stichstrasse_m=round(length(np.array(_RG["STICH"])))), ensure_ascii=False))
# ---- Videowände an der Rennstrecke (Bauwerksbuch Rennstrecke, Tribünen): Breite entlang der Wand, 1 m tief, Lage aus dem Band; die Blickrichtung steht im Kommentar
_VW = [("V1", 15113.0, 13619.0, 12.0, math.radians(69.5), "auf dem Dach des Boxengebäudes A, nach Osten, für Haupttribüne E und Tribüne F"),
       ("V2", 15360.0, 14060.0, 8.0, 0.0, "im Innenfeld hinter dem Kiesbett von Kurve 1, nach Norden, für Tribüne J und die südlichen Blöcke der Haupttribüne"),
       ("V3", 14930.0, 14215.0, 8.0, math.radians(-45), "westlich des Busstops, nach Nordosten, für Tribüne K"),
       ("V4", 16000.0, 14705.0, 8.0, 0.0, "südlich der S-Kurven, nach Norden, für den Zuschauerhang L"),
       ("V5", 16535.0, 14560.0, 8.0, math.radians(90), "östlich der Geraden vor Kurve 5, nach Westen, für den Zuschauerhang L"),
       ("V6", 15160.0, 13897.0, 4.0, math.radians(-23), "im Parc fermé an der Wand der Abnahmehalle"),
       ("V7", 15990.0, 14130.0, 6.0, 0.0, "auf dem Campingplatz am Hauptweg")]
for _n, _x, _y, _b, _r, _o in _VW:
    _GG(rect(_x, _y, _b, 1.2, _r), P["kontur"], f"ST-44 Videowand {_n}, {_b:g} m breit, {_o}", 1.0, 0.3)
    txt(_x, _y - 4, _n, 5, P["kontur"], "bold")
# ---- Grundriss ST-34 Burg (Entwurf): Zwinger mit Rondellen, innere Mauer, Bergfried, Wohntürme um einen schiefen Hof, Bauten im Zwinger mit überdachten Wehrgängen, Vorburg, Torhaus am Burgweg ----
_BG = json.loads(r'''{"G":[["#8a8170","ST-34 Halsgraben, 8 m breit, 5 m tief, quer zum Burgweg vor dem Torhaus",1.0,0.5,null,[[13786.0,9260.9],[13780.3,9284.2],[13772.5,9282.3],[13778.3,9259.0]]],["#a0522d","ST-34 Zugbrücke, 8 x 4 m, Eichenbohlen auf Eisenträgern",1.0,0.5,null,[[13783.6,9270.6],[13782.7,9274.5],[13774.9,9272.6],[13775.9,9268.7]]],["#a9a396","ST-34 Torhaus mit Zugbrücke über einen Graben am Burgweg, Bruchstein, Walmdach aus Schiefer",1.0,0.5,null,[[13785.1,9264.8],[13796.8,9267.7],[13792.9,9283.2],[13781.2,9280.3]]],["#a9a396","ST-34 Vorburgtor, Torturm mit Zeltdach",1.0,0.5,null,[[13763.5,9513.9],[13753.9,9521.1],[13745.5,9509.9],[13755.1,9502.7]]],["#cfc8b8","ST-34 Burgschenke",1.0,0.5,null,[[13804.6,9487.1],[13788.1,9514.5],[13777.8,9508.3],[13794.3,9480.9]]],["#cfc8b8","ST-34 Museumskasse",1.0,0.5,null,[[13776.7,9479.3],[13757.1,9489.3],[13752.1,9479.5],[13771.7,9469.5]]],["#cfc8b8","ST-34 Marstall",1.0,0.5,null,[[13797.2,9476.5],[13783.0,9469.3],[13788.0,9459.5],[13802.2,9466.7]]],["#a9a396","ST-34 Bergfried 14 x 14 m, ca. 48 m, Pyramidenhelm mit vier Ecktürmchen, oben das Trauzimmer",1.0,0.5,null,[[13837.8,9453.5],[13827.0,9462.3],[13818.2,9451.5],[13829.0,9442.7]]],["#a9a396","ST-34 Wohnturm, Bruchstein mit Fachwerkgeschoss, Erkertürmchen, steiles Schieferdach",1.0,0.5,null,[[13862.3,9449.9],[13854.7,9461.6],[13844.7,9455.1],[13852.3,9443.4]]],["#a9a396","ST-34 Wohnturm, Bruchstein mit Fachwerkgeschoss, Erkertürmchen, steiles Schieferdach",1.0,0.5,null,[[13880.3,9440.3],[13869.9,9448.1],[13863.3,9439.3],[13873.7,9431.5]]],["#a9a396","ST-34 Wohnturm, Bruchstein mit Fachwerkgeschoss, Erkertürmchen, steiles Schieferdach",1.0,0.5,null,[[13879.1,9412.9],[13876.0,9424.4],[13864.5,9421.3],[13867.6,9409.8]]],["#a9a396","ST-34 Wohnturm, Bruchstein mit Fachwerkgeschoss, Erkertürmchen, steiles Schieferdach",1.0,0.5,null,[[13848.0,9403.6],[13835.3,9409.5],[13830.6,9399.6],[13843.3,9393.7]]],["#a9a396","ST-34 Wohnturm, Bruchstein mit Fachwerkgeschoss, Erkertürmchen, steiles Schieferdach",1.0,0.5,null,[[13827.6,9414.5],[13820.0,9423.8],[13811.4,9416.9],[13819.0,9407.6]]],["#a9a396","ST-34 Wohnturm, Bruchstein mit Fachwerkgeschoss, Erkertürmchen, steiles Schieferdach",1.0,0.5,null,[[13837.4,9476.6],[13825.2,9481.1],[13821.4,9470.8],[13833.6,9466.3]]],["#9c968a","ST-34 Burghof, unregelmäßig, Kopfsteinpflaster aus Kalkstein",0.95,0.3,null,[[13865.7,9421.4],[13839.7,9436.4],[13832.7,9424.2],[13858.7,9409.2]]],["#a9a396","ST-34 Jugendherberge in einem Wohnhaus im Zwinger",1.0,0.5,null,[[13871.9,9477.7],[13869.5,9491.5],[13857.7,9489.5],[13860.1,9475.7]]],["#a9a396","ST-34 Kapelle mit Chorturm",1.0,0.5,null,[[13915.7,9396.9],[13914.3,9412.8],[13904.3,9411.9],[13905.7,9396.0]]],["#a9a396","ST-34 Festsaal auf der inneren Mauer",1.0,0.5,null,[[13868.1,9390.6],[13846.2,9388.7],[13847.3,9375.8],[13869.2,9377.7]]],["#cfc8b8","ST-34 Burgvogtei, bewohnt",1.0,0.5,null,[[13851.5,9502.0],[13846.0,9517.0],[13835.7,9513.2],[13841.2,9498.2]]],["#e9e2d2","ST-34 überdachter Gang zwischen den Bauten, Fachwerk auf Bruchsteinpfeilern, Satteldach aus Schiefer",1.0,0.4,null,[[13871.4,9415.7],[13909.5,9403.0],[13910.4,9405.9],[13872.3,9418.6]]],["#e9e2d2","ST-34 überdachter Gang zwischen den Bauten, Fachwerk auf Bruchsteinpfeilern, Satteldach aus Schiefer",1.0,0.4,null,[[13838.2,9400.5],[13856.6,9382.1],[13858.8,9384.3],[13840.4,9402.7]]],["#e9e2d2","ST-34 überdachter Gang zwischen den Bauten, Fachwerk auf Bruchsteinpfeilern, Satteldach aus Schiefer",1.0,0.4,null,[[13854.8,9451.9],[13866.2,9483.0],[13863.4,9484.1],[13852.0,9453.0]]],["#e9e2d2","ST-34 überdachter Gang zwischen den Bauten, Fachwerk auf Bruchsteinpfeilern, Satteldach aus Schiefer",1.0,0.4,null,[[13830.8,9473.1],[13845.0,9507.1],[13842.2,9508.3],[13828.0,9474.3]]],["#e9e2d2","ST-34 überdachter Gang zwischen den Bauten, Fachwerk auf Bruchsteinpfeilern, Satteldach aus Schiefer",1.0,0.4,null,[[13829.5,9452.4],[13830.9,9473.6],[13827.9,9473.8],[13826.5,9452.6]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13743.2,9535.8],[13742.9,9538.0],[13741.9,9539.9],[13740.3,9541.5],[13738.4,9542.5],[13736.2,9542.8],[13734.0,9542.5],[13732.1,9541.5],[13730.5,9539.9],[13729.5,9538.0],[13729.2,9535.8],[13729.5,9533.6],[13730.5,9531.7],[13732.1,9530.1],[13734.0,9529.1],[13736.2,9528.8],[13738.4,9529.1],[13740.3,9530.1],[13741.9,9531.7],[13742.9,9533.6]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13737.2,9452.3],[13736.9,9454.5],[13735.9,9456.4],[13734.3,9458.0],[13732.4,9459.0],[13730.2,9459.3],[13728.0,9459.0],[13726.1,9458.0],[13724.5,9456.4],[13723.5,9454.5],[13723.2,9452.3],[13723.5,9450.1],[13724.5,9448.2],[13726.1,9446.6],[13728.0,9445.6],[13730.2,9445.3],[13732.4,9445.6],[13734.3,9446.6],[13735.9,9448.2],[13736.9,9450.1]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13801.2,9369.0],[13800.9,9371.2],[13799.9,9373.1],[13798.3,9374.7],[13796.4,9375.7],[13794.2,9376.0],[13792.0,9375.7],[13790.1,9374.7],[13788.5,9373.1],[13787.5,9371.2],[13787.2,9369.0],[13787.5,9366.8],[13788.5,9364.9],[13790.1,9363.3],[13792.0,9362.3],[13794.2,9362.0],[13796.4,9362.3],[13798.3,9363.3],[13799.9,9364.9],[13800.9,9366.8]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13932.1,9395.1],[13931.8,9397.3],[13930.8,9399.2],[13929.2,9400.8],[13927.3,9401.8],[13925.1,9402.1],[13922.9,9401.8],[13921.0,9400.8],[13919.4,9399.2],[13918.4,9397.3],[13918.1,9395.1],[13918.4,9392.9],[13919.4,9391.0],[13921.0,9389.4],[13922.9,9388.4],[13925.1,9388.1],[13927.3,9388.4],[13929.2,9389.4],[13930.8,9391.0],[13931.8,9392.9]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13916.4,9480.7],[13916.1,9482.9],[13915.1,9484.8],[13913.5,9486.4],[13911.6,9487.4],[13909.4,9487.7],[13907.2,9487.4],[13905.3,9486.4],[13903.7,9484.8],[13902.7,9482.9],[13902.4,9480.7],[13902.7,9478.5],[13903.7,9476.6],[13905.3,9475.0],[13907.2,9474.0],[13909.4,9473.7],[13911.6,9474.0],[13913.5,9475.0],[13915.1,9476.6],[13916.1,9478.5]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13827.0,9538.2],[13826.7,9540.4],[13825.7,9542.3],[13824.1,9543.9],[13822.2,9544.9],[13820.0,9545.2],[13817.8,9544.9],[13815.9,9543.9],[13814.3,9542.3],[13813.3,9540.4],[13813.0,9538.2],[13813.3,9536.0],[13814.3,9534.1],[13815.9,9532.5],[13817.8,9531.5],[13820.0,9531.2],[13822.2,9531.5],[13824.1,9532.5],[13825.7,9534.1],[13826.7,9536.0]]],["#a9a396","ST-34 Rondell, rund, mit Kegeldach aus Schiefer",1.0,0.5,null,[[13905.0,9348.0],[13904.6,9350.5],[13903.5,9352.7],[13901.7,9354.5],[13899.5,9355.6],[13897.0,9356.0],[13894.5,9355.6],[13892.3,9354.5],[13890.5,9352.7],[13889.4,9350.5],[13889.0,9348.0],[13889.4,9345.5],[13890.5,9343.3],[13892.3,9341.5],[13894.5,9340.4],[13897.0,9340.0],[13899.5,9340.4],[13901.7,9341.5],[13903.5,9343.3],[13904.6,9345.5]]],["#a9a396","ST-34 Chorturm der Kapelle, rund, Ø 8 m, Kegelhelm",1.0,0.5,null,[[13914.0,9395.9],[13913.8,9397.1],[13913.2,9398.3],[13912.4,9399.1],[13911.2,9399.7],[13910.0,9399.9],[13908.8,9399.7],[13907.6,9399.1],[13906.8,9398.3],[13906.2,9397.1],[13906.0,9395.9],[13906.2,9394.7],[13906.8,9393.5],[13907.6,9392.7],[13908.8,9392.1],[13910.0,9391.9],[13911.2,9392.1],[13912.4,9392.7],[13913.2,9393.5],[13913.8,9394.7]]],["#c9c3a8","ST-34 Friedhof der Burg an der Ostseite der Kapelle, ca. 8 x 12 m, Mauer 1,2 m, noch belegt",1.0,0.5,null,[[13917,9404],[13926.5,9404],[13926.5,9418],[13917,9418]]],["#a9a396","ST-34 Schuppen des Burggärtners an der Streuobstwiese, ca. 6 x 4 m, Bruchstein, Schieferdach",1.0,0.5,null,[[13912.9,9463.8],[13908.6,9468.0],[13905.8,9465.2],[13910.0,9461.0]]],["#d8c99a","ST-34 Brunnenhaus, sechseckig, Seite 3 m, Sandstein, Schieferhelm; Brunnen ca. 90 m tief",1.0,0.5,null,[[13857.5,9421.0],[13854.9,9422.5],[13852.3,9421.0],[13852.3,9418.0],[13854.9,9416.5],[13857.5,9418.0]]]],"L":[["#7a756a",2.5,"ST-34 Mauer aus Bruchstein mit Zinnen",[[13736.2,9535.8],[13726.8,9528.0],[13721.5,9516.6],[13720.2,9502.9],[13721.7,9488.6],[13724.7,9474.6],[13727.9,9461.1],[13731.3,9447.9],[13735.5,9434.6],[13741.3,9421.3],[13749.4,9408.5],[13759.4,9396.9],[13770.8,9386.8],[13782.5,9377.8],[13794.2,9369.0],[13805.9,9359.7],[13818.4,9349.7],[13832.2,9339.9],[13847.1,9332.1],[13862.3,9328.1],[13876.2,9329.1],[13887.5,9335.0],[13895.7,9344.5],[13901.4,9355.5],[13905.9,9366.1],[13910.7,9375.4],[13916.5,9383.7],[13923.0,9392.1],[13928.8,9401.7],[13932.5,9413.1],[13932.9,9426.1],[13930.0,9439.9],[13924.5,9453.8],[13917.3,9467.4],[13909.4,9480.7],[13900.8,9494.0],[13891.0,9507.0],[13879.6,9519.1],[13866.4,9529.0],[13852.0,9535.7],[13837.6,9538.7],[13824.2,9538.6],[13812.1,9537.1],[13800.8,9535.9],[13789.3,9536.2],[13776.7,9537.8],[13762.9,9539.6],[13748.9,9539.4],[13736.2,9535.8]]],["#a0522d",1.8,"ST-34 überdachter Wehrgang an der Innenseite der Mauer, Bohlen 1,8 m, Pultdach aus roten Biberschwänzen",[[13737.6,9534.1],[13728.5,9526.7],[13723.6,9516.1],[13722.3,9502.9],[13723.8,9488.9],[13726.8,9475.1],[13730.0,9461.6],[13733.4,9448.5],[13737.5,9435.4],[13743.2,9422.3],[13751.1,9409.8],[13760.9,9398.4],[13772.2,9388.5],[13783.8,9379.5],[13795.5,9370.7],[13807.2,9361.4],[13819.7,9351.4],[13833.3,9341.7],[13847.9,9334.1],[13862.5,9330.2],[13875.6,9331.2],[13886.2,9336.7],[13893.9,9345.7],[13899.5,9356.4],[13904.0,9367.0],[13908.9,9376.5],[13914.8,9385.0],[13921.2,9393.3],[13926.8,9402.6],[13930.4,9413.5],[13930.8,9425.9],[13927.9,9439.3],[13922.5,9452.9],[13915.4,9466.3],[13907.6,9479.6],[13899.0,9492.8],[13889.4,9505.6],[13878.2,9517.5],[13865.3,9527.2],[13851.3,9533.7],[13837.4,9536.6],[13824.3,9536.5],[13812.3,9535.0],[13800.9,9533.8],[13789.1,9534.1],[13776.4,9535.7],[13762.8,9537.5],[13749.2,9537.3],[13736.8,9533.7]]],["#7a756a",2.5,"ST-34 Mauer aus Bruchstein mit Zinnen",[[13884.6,9398.7],[13894.5,9425.6],[13880.3,9453.9],[13856.3,9472.3],[13829.4,9485.0],[13816.7,9506.2],[13784.2,9519.0],[13757.3,9511.9],[13747.4,9485.0],[13764.4,9459.6],[13789.8,9448.2],[13796.9,9418.5],[13819.5,9393.1],[13847.8,9381.8],[13884.6,9398.7]]],["#a0522d",1.8,"ST-34 überdachter Wehrgang an der Innenseite der Mauer, Bohlen 1,8 m, Pultdach aus roten Biberschwänzen",[[13882.6,9399.4],[13892.4,9425.4],[13878.6,9452.5],[13855.2,9470.5],[13828.0,9483.4],[13815.4,9504.5],[13784.0,9516.9],[13758.8,9510.3],[13749.5,9485.3],[13765.8,9461.2],[13791.5,9449.5],[13798.8,9419.5],[13820.8,9394.8],[13847.6,9383.9],[13883.7,9400.7]]],["#d8c9a3",6,"ST-34 Rampe, Kopfsteinpflaster, 6 m, mit Brüstungsmauer",[[13789.0,9274.0],[13793.0,9275.0],[13797.0,9276.0],[13801.0,9276.0],[13805.0,9277.0],[13809.0,9278.0],[13812.0,9280.0],[13816.0,9281.0],[13820.0,9282.0],[13824.0,9284.0],[13827.0,9285.0],[13831.0,9287.0],[13835.0,9288.0],[13838.0,9290.0],[13842.0,9292.0],[13845.0,9294.0],[13849.0,9296.0],[13852.0,9298.0],[13855.0,9301.0],[13859.0,9303.0],[13862.0,9305.0],[13865.0,9308.0],[13868.0,9310.0],[13871.0,9313.0],[13874.0,9316.0],[13876.0,9319.0],[13879.0,9322.0],[13882.0,9325.0],[13884.0,9328.0],[13887.0,9331.0],[13889.0,9334.0],[13891.0,9338.0],[13893.0,9341.0],[13895.0,9345.0],[13897.0,9348.0]]],["#d8c9a3",6,"ST-34 Rampe, Kopfsteinpflaster, 6 m, mit Brüstungsmauer",[[13897.0,9348.0],[13863.4,9345.0],[13824.5,9362.7],[13788.4,9390.3],[13759.4,9424.9],[13743.1,9458.1],[13734.0,9484.3],[13736.1,9507.6],[13751.6,9520.4],[13753.8,9515.4]]]]}''')
w('<!-- ST-34 Burg (Gebäudeführer ST-34), 1 Einheit = 1 m (Entwurf) -->')
_GG(BURG_PH, P["hgruen"], "ST-34 Zwinger, Rasen und Wege", 0.6, 0.2)
for _c, _b, _k, _p in _BG["L"][:1]: pass
for _c, _b, _k, _p in _BG["L"]:
    if "Rampe" in _k: _GL(np.array(_p), _c, _b, _k)
for _f, _k, _o, _sw, _da, _p in _BG["G"]:
    _GG(np.array(_p), _f, _k, _o, _sw, _da)
for _c, _b, _k, _p in _BG["L"]:
    if "Rampe" not in _k: _GL(np.array(_p), _c, _b, _k)
# ST-34: Schalentürme zwischen den Rondellen und Bäume in Zwinger, Hof und Vorburg (Entwurf)
_bU = np.array([math.cos(math.radians(135)), math.sin(math.radians(135))]); _bV = np.array([-_bU[1], _bU[0]]); _bB = np.array([13828.0, 9444.0])
_bL = lambda u, v: _bB + u * _bU + v * _bV
for _a in (25, 77, 136, 186, 230, 282, 335):
    _t = math.radians(_a); _j = 1 + 0.07 * math.sin(3 * _t + 0.5) + 0.05 * math.sin(5 * _t + 1.3)
    _u, _v = 120 * _j * math.cos(_t), 85 * _j * math.sin(_t)
    _n = np.array([_u / 120 ** 2, _v / 85 ** 2]); _n /= np.hypot(*_n)
    _tg = np.array([-_n[1], _n[0]])
    _pts = [_bL(*(np.array([_u, _v]) + 4.5 * (math.cos(_w) * _tg + math.sin(_w) * _n))) for _w in np.linspace(0, math.pi, 13)]
    _GG(np.array(_pts), "#a9a59b", "ST-34 Schalenturm der Zwingermauer, Ø 9 m, zum Zwinger offen", 1.0, 0.5)
_BAEUME = [[26.4, -75.1, 4.4], [-27.7, -75.6, 4.8], [95.9, -21.1, 4.5], [-87.0, 33.7, 4.1], [22.4, 73.8, 3.9], [-92.4, -5.5, 4.6], [-0.0, -75.2, 4.6], [-81.1, 0.3, 4.3], [-63.5, -44.1, 3.9], [-40.0, -67.5, 3.8], [16.9, -50.7, 3.9], [39.7, 44.9, 3.6], [-28.7, -57.4, 5.2], [-77.7, 62.5, 4.2], [-27.6, 52.6, 4.9], [43.6, -70.5, 4.5], [12.8, 49.1, 4.8], [-13.8, -56.1, 3.7], [-83.3, 13.2, 3.6], [-50.4, -63.1, 5.0], [117.6, 13.2, 3.5], [118.0, -0.0, 5.1], [-43.7, -49.8, 5.4], [-43.6, 44.5, 3.6], [-99.2, 11.1, 5.4], [-74.2, -57.6, 3.6], [74.1, -46.5, 4.8], [86.0, -32.9, 4.0], [8.6, -70.7, 3.5], [-7.0, 48.9, 4.2], [29.2, 43.2, 4.1], [61.4, -52.4, 4.9], [-63.4, -64.5, 4.1], [-56.7, 42.5, 4.2], [-83.5, -10.6, 3.8], [40.3, 71.3, 5.1], [-83.4, -48.2, 4.6], [-15.2, -79.9, 3.8], [10.6, -82.7, 3.6], [55.3, -61.3, 3.9], [50.5, 43.7, 3.8], [-99.1, 27.9, 3.6], [113.2, -12.0, 4.1], [-18.3, -69.1, 3.9], [75.3, -35.3, 3.9], [-88.5, 23.1, 4.7], [-73.1, 42.3, 4.3], [-89.8, -17.0, 3.6], [-53.8, 67.9, 3.5], [-58.6, -53.4, 5.0], [61.5, 63.4, 5.1], [-64.7, 65.7, 4.0], [17.7, -64.1, 4.9], [-105.5, 46.1, 4.6], [36.6, -40.9, 4.4], [-93.9, 55.6, 4.2], [24.0, 53.1, 4.5], [64.9, -40.7, 4.4], [98.3, 20.2, 3.9], [-38, 5, 4.5], [76, 4, 4], [86, 9, 3.5]]
for _u, _v, _r in _BAEUME:
    _GG(np.array([_bL(_u + _r * math.cos(_w), _v + _r * math.sin(_w)) for _w in np.linspace(0, 2 * math.pi, 13)[:-1]]), P["gruen"], "ST-34 Baum (Linde, Obstbaum, Kastanie)", 0.85, 0.3)
GRUNDRISSE.append(("ST-34", "Burg", BURG_PH))
w('<!-- Beschriftung -->')
txt(9200, 16000, "Stadtgebiet", 260, P["schrift2"], italic=True)
txt(11520, 11430, "Neustadt", 130, P["schrift"], "bold")
txt(11000, 9750, "Klosterbrunn", 120, "#6b3fa0", italic=True)
txt(13300, 9900, "Unterstadt", 120, "#6b3fa0", italic=True)
txt(13950, 12150, "Kirchacker", 120, "#6b3fa0", italic=True)
txt(11050, 12000, "Gartenfeld", 120, "#6b3fa0", italic=True)
txt(10150, 11300, "Fischerwiek", 120, "#6b3fa0", italic=True)
txt(12300, 6200, "Außengebiet Nord", 160, "#6b3fa0", italic=True)
txt(17900, 11200, "Außengebiet Ost", 160, "#6b3fa0", italic=True)
txt(12300, 15400, "Außengebiet Süd", 160, "#6b3fa0", italic=True)
txt(6900, 12700, "Außengebiet West", 160, "#6b3fa0", italic=True)
txt(7350, 5650, "Kranichsee", 200, P["wasser"], italic=True)
txt(3900, 6450, "Blauer Karsee", 170, P["wasser"], italic=True)
txt(6900, 10300, "Firwater", 170, P["wasser"], italic=True)
txt(9000, 10050, "Mühlkanal", 140, P["wasser"], italic=True)
# ---- Landschaften nach dem Ortsnamenregister, Abschnitt 0: Name, gälisch, deutsche Übersetzung ----
for _x, _y, _n, _g, _s in ((12000, 480, "FIRGLEN", "Gleann a' Ghiuthais · Tannental", 420),
                            (15300, 7600, "Sommerweiden", "Na h-Àirighean", 260),
                            (12450, 18600, "Sonnenfenster", "Uinneag na Grèine", 200),
                            (13300, 20900, "Warmes Land", "Am Fonn Blàth", 260)):
    txt(_x, _y, _n, _s, P["schrift"], weight="bold" if _n == "FIRGLEN" else "normal")
    txt(_x, _y + _s * 0.75, _g, int(_s * 0.5), P["schrift"], italic=True)
txt(17150, 9700, "Glenhaven", 150)
txt(13300, 22100, "Neelville", 150)
txt(16100, 14250, "Rennstrecke", 150, P["schrift2"])
txt(15050, 11450, "Stadion", 120, P["schrift2"], anchor="start")
txt(12300, 8950, "Arena", 120, P["schrift2"])
txt(BURG[0] + 420, BURG[1] - 260, "Burghügel", 120, P["schrift2"])
txt(13900 + 250, 23300, "Bundesstraße", 140, P["rot"], anchor="start")
txt(11100, 23300, "Bahn", 140, P["kontur"], anchor="end")
txt(BAHNHOF[0], BAHNHOF[1] + 260, "Bahnhof", 120, P["rot"])
txt(PASS[np.argmax(pass_z)][0], PASS[np.argmax(pass_z)][1] - 180, f"Pilgrims Pass {pass_z.max():,.0f} m".replace(",", "."), 130, P["kontur"])
txt(MITTE[0] + 200, MITTE[1], "Seilbahn", 130, P["kontur"], anchor="start")
txt(PASS_W[np.argmax(pw_z)][0] + 150, PASS_W[np.argmax(pw_z)][1] - 180, f"Salzpass {pw_z.max():,.0f} m".replace(",", "."), 130, P["kontur"], anchor="start")
txt(RING[len(RING)//6][0], RING[len(RING)//6][1] - 150, "Ringstraße (Wintersperre)", 120, P["kontur"])
txt(12000, 1200, "Nationalpark", 320, P["gruen"], "bold", italic=True)
txt(2600, 20000, "Nationalpark", 260, P["gruen"], "bold", italic=True)
txt(7200, 21900, "Vorland (Nachbargemeinden)", 220, P["schrift3"], italic=True)
# ---- Namen der Gewässer und Hütten nach dem Ortsnamenregister (Entwurf) ----
_KSN = {"Karsee Nordost": "Edelweißsee", "Karsee Ost": "Miner's Lake", "Karsee Südwest": "Glaciertarn",
        "Weiher Nordost": "Seerosenweiher", "Weiher Ost": "Biberweiher", "Weiher Nord": "Froschweiher"}
for _k, _n in _KSN.items():
    _kp = KS[_k]; txt(_kp.mean(0)[0], _kp[:, 1].min() - 50, _n, 110, P["wasser"], italic=True)
for _b, _n in zip(BAECHE, ("Fallbrook", "Teapot Brook", "Glacierbrook", "Fir Brook", "Steinbach")):
    _m = _b[len(_b) // 2]; txt(_m[0] + 90, _m[1], _n, 80, P["wasser"], anchor="start", italic=True)
_m = GEBIRGSFLUSS[len(GEBIRGSFLUSS) // 2]; txt(_m[0] + 120, _m[1], "Whiterush", 120, P["wasser"], anchor="start", italic=True)
# Hütten: Zuordnung der Namen nach Art, Himmelsrichtung vom Kessel (Grad, Nord = 0) und Höhe
# Edelweißalm Nordosten ca. 2.160 m, Lärchenalm ca. 2.169 m (bestätigt 13.12.2026; vorher vertauscht)
_HN = [("Almhütte", "Nordalm", 0, 2026), ("Almhütte", "Edelweißalm", 45, 2160), ("Almhütte", "Lärchenalm", 67, 2169),
       ("Almhütte", "Ollersalm", 90, 1960), ("Almhütte", "Gletscheralm", 225, 2003), ("Almhütte", "Eaglerock-Alm", 270, 2197),
       ("Almhütte", "Schwarzturmalm", 315, 2148), ("Almhütte", "Klosteralm", 337, 2006),
       ("Berggasthaus an", "Berggasthaus Edelweißkopf", None, 2714), ("Berggasthaus auf", "Pilgerhaus", 90, 2242),
       ("Berggasthaus auf", "Berggasthaus Salzpass", 270, 2167), ("Hütte am Bergsee", "Karseehütte", None, 1876),
       ("Teehaus", "Teehaus am Edelweißsee", 45, 1788), ("Teehaus", "Teehaus an der Stillen Halde", 90, 1483),
       ("Schutzhütte", "Morgenfeuerhütte", 135, 2376), ("Schutzhütte", "Sturmkappenhütte", 225, 2312),
       ("Biwak", "Biwak Faire Àrd", None, 2986), ("Biwak", "Ravenpeak-Biwak", None, 2934)]
HUETTEN_NAMEN = {}
_frei = list(range(len(_HN)))
for _hi, (_a, (_x, _y), _b, _t, _z) in sorted(enumerate(HUETTEN), key=lambda q: q[1][4]):
    _kand = [i for i in _frei if _a.startswith(_HN[i][0])]
    if not _kand: continue
    _br = math.degrees(math.atan2(_x - 12000.0, -(_y - 10400.0))) % 360
    def _kost(i):
        _d = abs(_HN[i][3] - _z)
        if _HN[i][2] is not None: _d += min(abs(_br - _HN[i][2]), 360 - abs(_br - _HN[i][2])) * 2
        return _d
    _i = min(_kand, key=_kost); _frei.remove(_i); HUETTEN_NAMEN[_hi] = _HN[_i][1]
    txt(_x, _y + 230, _HN[_i][1], 80, P["rot"])
# ---- Namen der Hauptgassen und Plätze der Neustadt (Entwurf): Wege durch das Gassennetz zwischen festen Punkten ----
import networkx as _nx
_GG = _nx.Graph()
for _g, _b in GASSEN:
    _g = np.asarray(_g, float); _a1 = (round(_g[0][0]), round(_g[0][1])); _a2 = (round(_g[-1][0]), round(_g[-1][1]))
    _GG.add_edge(_a1, _a2, w=float(np.sum(np.hypot(*np.diff(_g, axis=0).T))), g=_g)
_GN = np.array(list(_GG.nodes), float)
def _gk(p, comp=None):
    _c = _GN if comp is None else np.array(list(comp), float)
    return tuple(int(v) for v in _c[np.argmin(np.hypot(*(_c - np.asarray(p, float)).T))])
_KPM = [np.asarray(k).mean(0) for k in KLEINPLAETZE]
def _kpn(p): return _KPM[int(np.argmin([np.hypot(*(c - np.asarray(p, float))) for c in _KPM]))]
LITUMARAPLATZ = _kpn((12250, 10530))                 # kleiner Platz im Nordosten, zum Burghügel hin
GASSEN_NAMEN = {"Iantumaragasse": ((12090, 10540), (12520, 10640)), "Isobelgasse": ((11900, 10600), (11640, 10650)),
                "Zunftgasse": ((11850, 10850), (11560, 11000)), "Ölsiedergasse": ((12280, 11250), (12560, 11020))}
GASSEN_WEGE = {}
for _nm, (_p1, _p2) in GASSEN_NAMEN.items():
    _a = _gk(_p1); _pfad = _nx.shortest_path(_GG, _a, _gk(_p2, _nx.node_connected_component(_GG, _a)), weight="w")
    _L = sum(_GG[u][v]["w"] for u, v in zip(_pfad[:-1], _pfad[1:]))
    GASSEN_WEGE[_nm] = np.array(_pfad, float)
    _mm = GASSEN_WEGE[_nm][len(_pfad) // 2]
    txt(_mm[0], _mm[1] - 8, _nm, 16, P["schrift"], italic=True)
    print("GASSE", _nm, "von", list(_pfad[0]), "bis", list(_pfad[-1]), "m", round(_L))
txt(LITUMARAPLATZ[0], LITUMARAPLATZ[1] + 5, "Litumaraplatz", 16, P["schrift"], italic=True)
txt(11901, 10883 + 5, "Rhiannonplatz", 16, P["schrift"], italic=True)          # ST-57
# ---- bestätigt 13.12.2026: Standbild der Fürstin am Nordende des Rhiannonplatzes (GF ST-57: Stufen 6 x 6 m, Sockel achteckig) und Sparkasse am Hauptplatz (GF ST-68) ----
w(f'<rect x="{11901 - 3}" y="{10866 - 3}" width="6" height="6" fill="{P["fels"]}" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- ST-57 Standbild der Fürstin Rhiannon, Stufen 6 x 6 m, Sockel achteckig, Figur 3,2 m -->')
w(f'<circle cx="11901" cy="10866" r="1.4" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- ST-57 Sockel achteckig -->')
w(f'<circle cx="11976" cy="10774" r="1.2" fill="{P["rot"]}"/><!-- ST-68 Sparkasse, Hauptplatz 10, Eckhaus an der Einmündung der Diviciacosstraße -->')
txt(11968, 10784, "Sparkasse", 4, P["schrift"], anchor="start", italic=True)
txt(11330, 11060, "Wallgarten", 22, P["schrift"], italic=True)
_um = UFER[len(UFER) // 2]; txt(_um[0], _um[1] - 10, "Speicherufer", 16, P["schrift"], italic=True)
print("LITUMARAPLATZ", [round(float(v)) for v in LITUMARAPLATZ], "SPEICHERUFER_m", round(float(np.sum(np.hypot(*np.diff(UFER, axis=0).T)))))
# ---- Güterbahnhof Gartenfeld (Entwurf): östlich der Hauptstrecke, südlich des Bahnhofs; Anschluss Gewerbe an der Bahn und Heizkraftwerk ----
_gb0 = np.array([11655.0, 13212.0]); _gb1 = np.array([11711.0, 13732.0])
_gbu = (_gb1 - _gb0) / np.hypot(*(_gb1 - _gb0)); _gbv = np.array([-_gbu[1], _gbu[0]])
if _gbv[0] < 0: _gbv = -_gbv                                           # nach Osten

def _gbg(poly, fill, kom, op=0.95, sw=0.5, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<path d="{poly_d(poly)}" fill="{fill}" fill-opacity="{op}" stroke="{P["kontur"]}" stroke-width="{sw}"{da}/><!-- {kom} (Entwurf) -->')
def _gbl(line, col, breite, kom):
    w(f'<path d="{poly_d(line, False)}" fill="none" stroke="{col}" stroke-width="{breite}"/><!-- {kom} (Entwurf) -->')
_gbo = np.array([11650.0, 13080.0])                                     # Nordende neben dem Bahnhof
def _gbp(a, b): return _gbo + _gbu * a + _gbv * b                       # a längs nach Süden, b quer nach Osten
def _gbr(a0, a1, b0, b1): return np.array([_gbp(a0, b0), _gbp(a1, b0), _gbp(a1, b1), _gbp(a0, b1)])
GUETERBAHNHOF = _gbr(0, 430, 47, 240)
_gbg(GUETERBAHNHOF, P["weg"], "Güterbahnhof Gartenfeld, ca. 430 x 193 m", 0.55, 0.8, "6 4")
for _i in range(6):                                                     # Rangier- und Abstellgleise, Abstand 4,5 m
    _b = 57 + _i * 4.5
    _gbl(np.array([_gbp(20, _b), _gbp(420, _b)]), P["kontur"], 1.2, f"Rangier- und Abstellgleis {_i + 1}")
_gbl(np.array([_gbp(420, 57), _gbp(520, 10), _gbp(600, 0)]), P["kontur"], 1.2, "Ausziehgleis und Weiche zur Hauptstrecke")
_gbl(np.array([_gbp(60, 135), _gbp(380, 135)]), P["kontur"], 1.2, "Freiladegleis")
_gbl(np.array([_gbp(380, 135), _gbp(420, 84)]), P["kontur"], 1.2, "Verbindung Freiladegleis")
_gbg(_gbr(60, 380, 139, 159), P["acker"], "Ladestraße, 20 m", 0.9, 0.5)
_gbg(_gbr(140, 260, 161, 181), P["ziegel_h"], "Güterschuppen aus Backstein mit Rampe, 120 x 20 m", 1.0, 0.6)
_gbg(_gbr(280, 296, 133, 161), P["bau"], "Portalkran über Freiladegleis und Ladestraße", 0.9, 0.4)
_gbg(_gbr(30, 130, 91, 117), P["bau"], "Wartungshalle für RE und RB, 100 x 26 m", 1.0, 0.6)
_gbl(np.array([_gbp(20, 95), _gbp(140, 95)]), P["kontur"], 1.2, "Gleis Wartungshalle")
_gbg(_gbr(330, 380, 185, 205), P["bau"], "Lokschuppen der Güterlok (Krokodil), 50 x 20 m", 1.0, 0.6)
_gbl(np.array([_gbp(310, 145), _gbp(330, 195), _gbp(380, 195)]), P["kontur"], 1.2, "Gleis Lokschuppen")
# ST-61 Lokschuppen des Dampfzugs mit Drehscheibe: südöstlich der Gleishalle am Ende des Gleisvorfelds an Gleis 4
LOKSCHUPPEN = _gbr(40, 114, 18, 33)
_gbg(LOKSCHUPPEN, P["bau"], "ST-61 Lokschuppen, Halle 74 x 15 m, zwei Stände, Kalkstein über Granit, Dach aus grünem Eisen und Glas", 1.0, 0.6)
_gbl(np.array([_gbp(30, 22), _gbp(114, 22)]), P["kontur"], 1.0, "ST-61 Stand der Lok")
_gbl(np.array([_gbp(30, 29), _gbp(114, 29)]), P["kontur"], 1.0, "ST-61 Stand des Wagenzugs")
_dsc = _gbp(20, 25.5); _dsk = np.array([_dsc + 10 * np.array([np.cos(t), np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 33)])
_gbg(_dsk, P["fels"], "ST-61 Drehscheibe, Durchmesser 20 m", 1.0, 0.6)
_gbl(np.array([_gbp(-15, 6), _dsc]), P["kontur"], 1.0, "ST-61 Zufahrt von Gleis 4")
_gbg(_gbr(8, 12, 36, 40), P["bau"], "ST-61 Wasserkran", 1.0, 0.3)
_gbg(_gbr(14, 26, 36, 44), P["kontur"], "ST-61 Kohlenbansen", 0.8, 0.3)
# Anschluss Gewerbe an der Bahn: vom Nordende nach Norden über die Straße am Bahnhof
GLEIS_GEWERBE = np.array([_gbp(20, 165), (11905.0, 12900.0), (11915.0, 12760.0), (11925.0, 12660.0)])
_gbl(GLEIS_GEWERBE, P["kontur"], 1.2, "Anschlussgleis Gewerbe an der Bahn")
# Anschluss Heizkraftwerk: entlang der Südostachse, 20 m südlich
_soa = np.asarray(HAUPT["Südostachse (Bahnhof – Rennstrecke)"], float)
_soa_d = _dicht(_soa, 10.0); _st = np.gradient(_soa_d, axis=0); _st /= np.hypot(*_st.T)[:, None]; _sn = np.c_[-_st[:, 1], _st[:, 0]]
_sn = np.where((_sn[:, 1] > 0)[:, None], _sn, -_sn)
GLEIS_HKW = np.vstack([_gbp(20, 215)[None, :], _soa_d + _sn * 20, HEIZKRAFTWERK.mean(0)[None, :]])
_gbl(GLEIS_HKW, P["kontur"], 1.2, "Anschlussgleis Heizkraftwerk entlang der Südostachse")
# Wagenhalle der Eisenbahnfreunde: Normalspur, auf dem Gelände des Straßenbahn-Betriebshofs, 160 x 8 m, Gleis vom Anschlussgleis Heizkraftwerk über die Südostachse
_wh = _rechteck(_bp, _bu, _bv, 30, 190, 92, 100)
_gbg(_wh, P["bau"], "Wagenhalle der Eisenbahnfreunde Firbrook für den Edelweiß-Express, 160 x 8 m, Normalspur, von den Verkehrsbetrieben gemietet", 0.95, 0.5)
_whe = _bp + _bu * 205 + _bv * 96
_hk = _soa_d + _sn * 20; _hk0 = _hk[np.argmin(np.hypot(*(_hk - (_bp + _bu * 215)).T))]
GLEIS_WAGENHALLE = np.array([_hk0, _bp + _bu * 210 + _bv * 40, _whe, _bp + _bu * 30 + _bv * 96])
_gbl(GLEIS_WAGENHALLE, P["kontur"], 1.0, "Gleis zur Wagenhalle der Eisenbahnfreunde, Normalspur, mit Bahnübergang über die Südostachse")
_c = (_bp + _bu * 110 + _bv * 96); txt(_c[0], _c[1] - 8, "Wagenhalle Eisenbahnfreunde", 10, P["schrift"], italic=True)
_c = _gbp(240, 145); txt(_c[0] + 120, _c[1], "Güterbahnhof", 18, P["schrift"], italic=True, anchor="start")
print("GUETERBAHNHOF", dict(ha=round(area(GUETERBAHNHOF) / 1e4, 2), gewerbe_m=round(float(np.sum(np.hypot(*np.diff(GLEIS_GEWERBE, axis=0).T)))), hkw_m=round(float(np.sum(np.hypot(*np.diff(GLEIS_HKW, axis=0).T))))))
# Allee der Herluinstraße (Südachse in Gartenfeld): Linden beiderseits, Abstand 12 m
_her = np.asarray(HAUPT["Südachse (Bundesstraße – Bahnhof – Altstadt)"], float)
_her = _dicht(_her, 12.0); _her = _her[(_her[:, 1] > 11500) & (_her[:, 1] < 12930)]
_ht = np.gradient(_her, axis=0); _ht /= np.hypot(*_ht.T)[:, None]; _hn = np.c_[-_ht[:, 1], _ht[:, 0]]
for _sg in (-1, 1):
    for _p in _her + _hn * 9.0 * _sg:
        w(f'<circle cx="{_p[0]:.1f}" cy="{_p[1]:.1f}" r="3.2" fill="{P["gruen"]}" stroke="none"/>')
print("ALLEE_HERLUIN", len(_her) * 2)
# ---- Gartenfeld (Süd): Hauptstraßen und prägende Plätze (Viertelband Gartenfeld Kap. 3) ----
_gfin = np.array([p for p in _ksued if _inm(SUED_M, p)]); _gfm = _gfin[len(_gfin) // 2]
txt(12035, 12150, "Herluinstraße", 18, P["schrift"], italic=True)
for _fr in (0.06, 0.31, 0.56, 0.81):                                  # Name des Rings (Entwurf), an vier Stellen
    _pr = MRING[int(len(MRING) * _fr)]
    txt(float(_pr[0]), float(_pr[1]) - 14, "Aubry-Ring", 18, P["schrift"], italic=True)
# ---- Fischerwiek (West): Altwiek und Bunte Reihe, Sveinssonstraße (Viertelband Fischerwiek, Entwurf) ----
_st_w = np.zeros_like(WEST_M)
for _l in [np.asarray(_e[0], float) for _e in NET_WEST] + [np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float), MRING]:
    for _p in _dicht(_l, 3.0):
        _i, _j = int((_p[1] - _y0s) / _rs), int((_p[0] - _x0s) / _rs)
        if 0 <= _i < _nys and 0 <= _j < _nxs: _st_w[_i, _j] = True
_st_w = ndimage.binary_dilation(_st_w, iterations=1)
_labw, _nlw = ndimage.label(WEST_M & ~_st_w)
_kirw = np.array([10875.0, 11615.0]); _c0w = np.array([12000.0, 10900.0])
_thr = np.arctan2(MRING[:, 1] - _c0w[1], MRING[:, 0] - _c0w[0])
_selw = []
for _k, (_ci, _cj) in enumerate(ndimage.center_of_mass(np.ones_like(_labw), _labw, range(1, _nlw + 1)), 1):
    _cx, _cy = _x0s + _cj * _rs, _y0s + _ci * _rs
    _th = np.arctan2(_cy - _c0w[1], _cx - _c0w[0])
    _rrw = np.hypot(*(MRING[np.argmin(np.abs(np.angle(np.exp(1j * (_thr - _th)))))] - _c0w))
    if np.hypot(_cx - _kirw[0], _cy - _kirw[1]) < 300 and (_labw == _k).sum() * _rs * _rs > 3000 and np.hypot(_cx - _c0w[0], _cy - _c0w[1]) > _rrw:
        _selw.append(_k)
ALTWIEK_M = np.isin(_labw, _selw)
ALTWIEK_M = ndimage.binary_closing(ALTWIEK_M | (_st_w & ndimage.binary_dilation(ALTWIEK_M, iterations=2)), iterations=2) & WEST_M
for _sg in _umriss(ALTWIEK_M):
    w(f'<path d="{poly_d(_glatt(np.asarray(_sg, float)), True)}" fill="none" stroke="#6b3fa0" stroke-width="3" stroke-dasharray="18,10"/>')
_awc = np.array(ndimage.center_of_mass(ALTWIEK_M))[::-1] * _rs + np.array([_x0s, _y0s])
txt(float(_awc[0]) - 60, float(_awc[1]) + 70, "Altwiek", 40, "#6b3fa0", italic=True)
txt(9950, 10650, "Bunte Reihe", 40, "#6b3fa0", italic=True)
txt(10250, 11640, "Bunte Reihe", 40, "#6b3fa0", italic=True)
_sv = np.asarray(HAUPT["Westachse (Altstadt – Fluss)"], float)
txt(10150, 10932, "Sveinssonstraße", 18, P["schrift"], italic=True)
# Bootsweg (Entwurf): von der Altwiek über die Wohnstraßen nach Westen, dann als Feldweg 4 m über die Felder an die Firwater, wo die Bucht der Fischer gewesen sein soll
_bw0 = np.array([9799.7, 11584.7])
_fl = np.asarray(FLUSS, float); _flk = _fl[(_fl[:, 1] > 11400) & (_fl[:, 1] < 11800)]
_bw1 = _flk[np.argmin(np.abs(_flk[:, 1] - 11600) + np.abs(_flk[:, 0] - 7700) * 0.1)]
_bw1 = _bw1 + (_bw0 - _bw1) / np.hypot(*(_bw0 - _bw1)) * 22.0
_tb = np.linspace(0, 1, 60)[:, None]
BOOTSWEG = _bw0 + (_bw1 - _bw0) * _tb + np.c_[np.zeros(60), 45.0 * np.sin(np.pi * _tb[:, 0] * 2)]
w(f'<path d="{poly_d(BOOTSWEG, False)}" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><!-- Bootsweg, Feldweg 4 m, ca. {round(float(np.sum(np.hypot(*np.diff(BOOTSWEG, axis=0).T))))} m (Entwurf) -->')
_bm = BOOTSWEG[25]
txt(float(_bm[0]), float(_bm[1]) - 30, "Bootsweg", 18, P["schrift"], italic=True)
_wa = BOOTSWEG[-1] + (BOOTSWEG[-2] - BOOTSWEG[-1]) / np.hypot(*(BOOTSWEG[-2] - BOOTSWEG[-1])) * 14.0 + np.array([0.0, -14.0])
w(f'<circle cx="{_wa[0]:.1f}" cy="{_wa[1]:.1f}" r="11" fill="{P["gruen"]}" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- Wiekenahorn, alter Bergahorn mit Bank, Krone ca. 22 m (Entwurf) -->')
txt(float(_wa[0]) + 30, float(_wa[1]) - 20, "Wiekenahorn", 15, P["schrift"], italic=True, anchor="start")
_ur = [np.asarray(_e[0], float) for _e in NET_WEST if _e[2] == "Randstraße"]
_ur = max(_ur, key=lambda l_: float(np.sum(np.hypot(*np.diff(l_, axis=0).T))))
for _fr in (0.3, 0.7):
    _pu = _ur[int(len(_ur) * _fr)]
    txt(float(_pu[0]), float(_pu[1]) - 12, "Ulfsring", 18, P["schrift"], italic=True)
_urall = np.vstack([np.asarray(_e[0], float) for _e in NET_WEST if _e[2] == "Randstraße"])
_urw = _urall[_urall[:, 0] < _urall[:, 0].min() + 60]
_puw = _urw[np.argsort(_urw[:, 1])[len(_urw) // 2]]
txt(float(_puw[0]) + 16, float(_puw[1]), "Ulfsring", 18, P["schrift"], italic=True, anchor="start")
print("ULFSRING_WEST", [round(float(x)) for x in _puw])
# Klosterbrunn: Straßennamen
_kbn = {"Randstraße": "Fionnánring", "Straße an Stadion und Kloster": "Islastraße", "Straße am Krankenhaus": "Ó-Ceallaigh-Straße", "Straße am Friedhof": "Haworthstraße", "Uferweg am Kanal": "Mönchsufer"}
_kbpos = {}
for _alt, _neu in _kbn.items():
    _ls = [np.asarray(_e[0], float) for _e in NET_NW if _e[2] == _alt]
    if not _ls:
        continue
    _l = max(_ls, key=lambda l_: float(np.sum(np.hypot(*np.diff(l_, axis=0).T))))
    for _fr in ((0.3, 0.7) if _alt == "Randstraße" else (0.5,)):
        _p = _l[int(len(_l) * _fr)]
        txt(float(_p[0]), float(_p[1]) - 12, _neu, 18, P["schrift"], italic=True)
        _kbpos.setdefault(_neu, []).append([round(float(_p[0])), round(float(_p[1]))])
print("KLOSTERBRUNN_LABELS", _kbpos)
# Unterstadt: Straßennamen
_usn = {"Randstraße": "Ambigatosring", "Straße um Arenapark, Hallenbad und Freibad": "MacIlwraithstraße", "Straße an der Grundschule": "Nualastraße", "Straße an der Polizeiinspektion": "Mostynstraße", "Burgweg zur Burg": "Burgweg"}
_uspos = {}
for _alt, _neu in _usn.items():
    _ls = [np.asarray(_e[0], float) for _e in NET_N if _e[2] == _alt]
    if not _ls:
        continue
    _l = max(_ls, key=lambda l_: float(np.sum(np.hypot(*np.diff(l_, axis=0).T))))
    for _fr in ((0.3, 0.7) if _alt == "Randstraße" else (0.5,)):
        _p = _l[int(len(_l) * _fr)]
        txt(float(_p[0]), float(_p[1]) - 12, _neu, 18, P["schrift"], italic=True)
        _uspos.setdefault(_neu, []).append([round(float(_p[0])), round(float(_p[1]))])
_naa = _dicht(np.asarray(HAUPT["Nordachse (Altstadt – Arena – Seilbahn)"], float), 5.0)
for _fr in (0.25, 0.6):
    _p = _naa[int(len(_naa) * _fr)]
    txt(float(_p[0]) + 22, float(_p[1]), "Ategnatastraße", 20, P["schrift"], italic=True, anchor="start")
    _uspos.setdefault("Ategnatastraße", []).append([round(float(_p[0])), round(float(_p[1]))])
print("UNTERSTADT_LABELS", _uspos)
w(f'<path d="{poly_d(DONALSPLATZ)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Dónalsplatz 60 x 30 m, grobes Kalksteinpflaster, Bänke vor der Kirche (Entwurf) -->')
_dbc = DONALSPLATZ.mean(0)
w(f'<circle cx="{_dbc[0]:.1f}" cy="{_dbc[1]:.1f}" r="3" fill="{P["wasser"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Brunnen auf dem Dónalsplatz, Becken Ø 6 m aus grauem Kalkstein (Entwurf) -->')
txt(float(_dbc[0]), float(DONALSPLATZ[:, 1].max()) + 22, "Dónalsplatz", 15, P["schrift"], italic=True)
print("DONALSPLATZ", [round(float(v)) for v in _dbc])
# Gartenfeld: Gärtnerring; Betriebshöfe: Am Betriebshof
_gfr = sorted([np.asarray(_e[0], float) for _e in NET_SUED if _e[2] == "Randstraße"], key=lambda l_: -float(np.sum(np.hypot(*np.diff(l_, axis=0).T))))
for _l in _gfr[:2]:
    _p = _l[len(_l) // 2]
    txt(float(_p[0]), float(_p[1]) - 12, "Gärtnerring", 18, P["schrift"], italic=True)
_bsl = max(BETRIEB_STR, key=lambda l_: float(np.sum(np.hypot(*np.diff(np.asarray(l_, float), axis=0).T))))
_bsl = np.asarray(_bsl, float); _p = _bsl[len(_bsl) // 2]
txt(float(_p[0]), float(_p[1]) - 10, "Am Betriebshof", 16, P["schrift"], italic=True)
for _alt, _neu in (("Erschließungsstraße im Bogen um das Gewerbe", "Am Güterbahnhof"), ("Gewerbestraße", "Lagerhausstraße")):
    _ls = [np.asarray(_e[0], float) for _e in NET_SUED if _e[2] == _alt]
    if _ls:
        _l = max(_ls, key=lambda l_: float(np.sum(np.hypot(*np.diff(l_, axis=0).T)))); _p = _l[len(_l) // 2]
        txt(float(_p[0]), float(_p[1]) - 10, _neu, 14, P["schrift"], italic=True)
print("GAERTNERRING", len(_gfr), "BETRIEBSHOF", [round(float(v)) for v in _p])
# Kirchacker: Straßennamen und Plätze
_kan = {"Randstraße": "Gebhardtring", "Straße um das Stadion": "Maletstraße", "Straße an der Feuerwache": "Ó-Floinn-Straße"}
_kapos = {}
for _alt, _neu in _kan.items():
    _ls = [np.asarray(_e[0], float) for _e in NET_O if _e[2] == _alt]
    if not _ls:
        continue
    _l = max(_ls, key=lambda l_: float(np.sum(np.hypot(*np.diff(l_, axis=0).T))))
    for _fr in ((0.3, 0.7) if _alt == "Randstraße" else (0.5,)):
        _p = _l[int(len(_l) * _fr)]
        txt(float(_p[0]), float(_p[1]) - 12, _neu, 18, P["schrift"], italic=True)
        _kapos.setdefault(_neu, []).append([round(float(_p[0])), round(float(_p[1]))])
for _hk, _neu, _frs in (("Ostachse (Altstadt – Stadion – Glenhaven)", "Senovirastraße", (0.3, 0.6)), ("Südostachse (Bahnhof – Rennstrecke)", "Isabeaustraße", (0.35, 0.7))):
    _ha = _dicht(np.asarray(HAUPT[_hk], float), 5.0)
    for _fr in _frs:
        _p = _ha[int(len(_ha) * _fr)]
        txt(float(_p[0]), float(_p[1]) - 16, _neu, 20, P["schrift"], italic=True)
        _kapos.setdefault(_neu, []).append([round(float(_p[0])), round(float(_p[1]))])
# Namen der Feldwege zu den Einzelhöfen und der Betriebsstraße Ost (freigegeben 09.12.2026): Hofweg nach der Familie des Hofs
for _hn, _fwn in zip(EINZELHOEFE, ("MacPherson-Hofweg", "Munro-Hofweg", "Boudreau-Hofweg", "Lindberg-Hofweg")):
    _wd = _dicht(np.asarray(_hn["weg"], float), 5.0); _pw = _wd[len(_wd) // 2]
    txt(float(_pw[0]), float(_pw[1]) - 10, _fwn, 15, P["schrift"], italic=True)
for _bl in (np.asarray(BETRIEB_STR[3], float), np.asarray(BETRIEB_STR[0], float)):   # Nordseite und Westseite; die Mittelstraße heißt „Am Betriebshof“, die Südseite ist die Isabeaustraße
    _bd = _dicht(_bl, 5.0); _pb = _bd[len(_bd) // 2]
    txt(float(_pb[0]), float(_pb[1]) - 10, "Wagnerstraße", 14, P["schrift"], italic=True)
_rr = _dicht(np.asarray(HAUPT["Rhiannonring"], float), 5.0)   # Beschriftung Rhiannonring (Entwurf)
for _fr in (0.125, 0.375, 0.625, 0.875):
    _p = _rr[int(len(_rr) * _fr)]
    txt(float(_p[0]), float(_p[1]) - 16, "Rhiannonring", 20, P["schrift"], italic=True)
    _kapos.setdefault("Rhiannonring", []).append([round(float(_p[0])), round(float(_p[1]))])
_bjw = [np.asarray(_e[0], float) for _e in NET_O if _e[2] == "Wohnstraße" and not _MRP.contains_point(np.asarray(_e[0], float).mean(0))]
_bjl = max(_bjw, key=lambda l_: float(np.sum(np.hypot(*np.diff(l_, axis=0).T))))
_p = _bjl[len(_bjl) // 2]; txt(float(_p[0]), float(_p[1]) - 10, "Bjarnasonweg", 15, P["schrift"], italic=True); _kapos["Bjarnasonweg"] = [[round(float(_p[0])), round(float(_p[1]))]]
w(f'<path d="{poly_d(EANNAPLATZ)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Eannaplatz 60 x 30 m vor der Feldkirche, Kalksteinpflaster im Fischgrät (Entwurf) -->')
_ec = EANNAPLATZ.mean(0); txt(float(_ec[0]), float(_ec[1]) + 4, "Eannaplatz", 13, P["schrift"], italic=True)
_cp = _sc_ + _su_ * -160.0; txt(float(_cp[0]), float(_cp[1]) + 4, "Cadocplatz", 15, P["schrift"], italic=True)
print("KIRCHACKER_LABELS", _kapos, "EANNA", [round(float(v)) for v in _ec], "CADOC", [round(float(v)) for v in _cp])
print("BOOTSWEG", dict(feld_m=round(float(np.sum(np.hypot(*np.diff(BOOTSWEG, axis=0).T)))), ende=[round(float(x)) for x in _bw1]))
print("ALTWIEK", dict(ha=round(float(ALTWIEK_M.sum()) * _rs * _rs / 1e4, 1), bloecke=len(_selw)))
txt(11790, 12060, "Gervaiskai", 15, P["schrift"], italic=True, anchor="end")
txt(11890, 12030, "Idriskai", 15, P["schrift"], italic=True, anchor="start")
txt(BAHNHOF[0], BAHNHOF[1] - 260, "De-la-Haye-Straße", 15, P["schrift"], italic=True)
txt(11880, 12872, "Thibodeaustraße", 15, P["schrift"], italic=True)
_krm = np.asarray(next(R for st, a, R in EINRICHTUNGEN if st == "Süd" and a == "Kirche"), float).mean(0)
txt(_krm[0], _krm[1] - 45, "Proinsiasplatz", 15, P["schrift"], italic=True)
txt(_krm[0], _krm[1] + 70, "Gärtnergasse", 14, P["schrift"], italic=True)
txt(11520, 11860, "FitzHamonstraße", 15, P["schrift"], italic=True)
print("GARTENFELD_NAMEN", [round(float(v)) for v in _gfm], [round(float(v)) for v in _krm], "kirche_in_sued", bool(_inm(SUED_M, _krm)), "n_kanal", len(_gfin))
print("HUETTEN_NAMEN", json.dumps({HUETTEN_NAMEN[k]: [round(HUETTEN[k][1][0]), round(HUETTEN[k][1][1]), round(HUETTEN[k][4])] for k in HUETTEN_NAMEN}, ensure_ascii=False))
for px, py, ph in peaks:
    hh = hs[int(py / G), int(px / G)]
    w(f'<path d="M{px-90},{py+60} L{px},{py-90} L{px+90},{py+60} Z" fill="{P["kontur"]}"/>')
    txt(px, py + 260, f"{hh:,.0f} m".replace(",", "."), 130, P["kontur"])
# NKTW-Gebäude des Rettungsdienstes am Ortsrand von Glenhaven und Candlewick, je ca. 14 x 12 m (Entwurf)
for _nk_, (_x0, _y0) in (("Glenhaven, Ostrand an der Hauptstraße", (17453.75, 10031.25)), ("Candlewick, Ostende der Main Street am See", (20302.5, 12338.0))):
    _r_ = np.array([[_x0, _y0], [_x0 + 14, _y0], [_x0 + 14, _y0 + 12], [_x0, _y0 + 12]])
    w(f'<path d="{poly_d(_r_)}" fill="{P["papier"]}" fill-opacity="0.95" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- NKTW-Gebäude Rettungsdienst ({_nk_}), Garage und Aufenthaltsraum, ca. 14 x 12 m (Entwurf) -->')
strasse(np.array([[20309.5, 12338.0], [20309.5, 12321.0]]), 4, P["papier"], kommentar="Zufahrt 4 m zum NKTW-Gebäude (Candlewick)")
# Luftrettungsstation der DRF am Westrand von Nordwest, nördlich des Kanals, ca. 80 x 60 m (Entwurf)
_rth_ = np.array([[9640.0, 10150.0], [9720.0, 10150.0], [9720.0, 10210.0], [9640.0, 10210.0]])
strasse(np.array([[9720.0, 10180.0], [9830.0, 10180.0]]), 5, P["papier"], kommentar="Zufahrt 5 m zur Luftrettungsstation")
w(f'<path d="{poly_d(_rth_)}" fill="{P["weg"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="1.5"/><!-- Luftrettungsstation (DRF), Landeplatz, Hangar, Tankstelle, Besatzungsgebäude, ca. 80 x 60 m (Entwurf) -->')
w(f'<path d="{poly_d(np.array([[9685.0, 10155.0], [9715.0, 10155.0], [9715.0, 10185.0], [9685.0, 10185.0]]))}" fill="{P["bau"]}" fill-opacity="0.4" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Landeplatz 30 x 30 m -->')
_ln(np.array([[9700 + 10 * math.cos(t), 10170 + 10 * math.sin(t)] for t in np.linspace(0, 2 * np.pi, 40)]), P["papier"], 1.5, "Aufsetzkreis 20 m der Luftrettungsstation")
w(f'<path d="{poly_d(np.array([[9645.0, 10155.0], [9675.0, 10155.0], [9675.0, 10180.0], [9645.0, 10180.0]]))}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Hangar ca. 30 x 25 m -->')
w(f'<path d="{poly_d(np.array([[9645.0, 10188.0], [9675.0, 10188.0], [9675.0, 10205.0], [9645.0, 10205.0]]))}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Besatzungsgebäude ca. 30 x 17 m -->')
txt(9680, 10140, "Luftrettung", 12, P["schrift"])

# ---- ST-58 Kurpark, ST-59 Kuranlage, ST-60 Kurhotel vor dem Westrand von Nordwest (Entwurf; Lageplan: Plaene/Lageplan_Kurpark.svg) ----
_kx, _ky = 9700.0, 9480.0     # Nordwestecke des Kurparks; Park 175 x 260 m, Norden oben
strasse(np.array([[_kx - 20, _ky - 88.0], [_kx + 191.0, _ky - 88.0], [_kx + 191.0, _ky + 114.0], [10040.0, _ky + 114.0]]), 8, P["papier"], kommentar="Kurstraße 8 m: nördlich am Kurhotel vorbei, an der Ostseite des Parks hinab und am Osttor zum Stadtrand")
_beschrift(np.array([[_kx - 20, _ky - 88.0], [_kx + 191.0, _ky - 88.0]]), "Kurstraße", 10)   # nachgetragen 05.12.2026
_beschrift(np.array([[10930.0, 11121.0], [11220.0, 11111.0]]), "MacCorquodalestraße", 10)   # drei Straßen um das Schulzentrum (Viertelband Fischerwiek); nachgetragen 05.12.2026
_beschrift(np.array([[10901.0, 11060.0], [10897.0, 10930.0]]), "MacCorquodalestraße", 10)   # Westseite am Jugendzentrum (Nr. 41); nachgetragen 05.12.2026
_beschrift(np.array([[10960.0, 11665.0], [10700.0, 11682.0]]), "Netzgasse", 10)   # vom Steinarplatz nach Westen durch die Altwiek; nachgetragen 05.12.2026
txt(10912.0, 11618.0, "Steinarplatz", 11, P["schrift"], anchor="start", italic=True)   # Platz vor der weißen Kirche ST-28 (Viertelband Fischerwiek); nachgetragen 05.12.2026
# Speicherplatz und Kornspeicher in der alten Unterstadt, an der Bláthnaidgasse (Viertelband Unterstadt; Geschichtsbuch 540)
_sp0 = np.array([13320.0, 9426.0]); _su_ = np.array([193.0, 41.0]) / np.hypot(193.0, 41.0); _sn_ = np.array([-_su_[1], _su_[0]])
def _sprect(c, l, b): return np.array([c + _su_ * l / 2 * i + _sn_ * b / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
_spl = _sprect(_sp0 + _sn_ * 14.0, 30.0, 20.0); _spk = _sprect(_sp0 + _sn_ * 30.0, 24.0, 12.0)
w(f'<path d="{poly_d(_spl, True)}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Speicherplatz 30 x 20 m, grobes Kalksteinpflaster mit Rinne -->')
w(f'<path d="{poly_d(_spk, True)}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- Kornspeicher 24 x 12 m, grauer Stein, 2 Geschosse und steiles Dach mit Ladeluken, an der Stelle von Litumaras Speicher von 540; im Erdgeschoss die Bäckerei, Speicherplatz 1 -->')
txt(*(_sp0 + _sn_ * 30.0 + np.array([0, 2.0])), "1", 5, P["schrift"])
txt(*(_sp0 + _sn_ * 14.0 + np.array([0, 3.0])), "Speicherplatz", 3.5, P["schrift"], italic=True)
def _kr(x, y, b, h, f, op=1.0, k=""): w(f'<rect x="{_kx + x:.1f}" y="{_ky + y:.1f}" width="{b}" height="{h}" fill="{f}" fill-opacity="{op}" stroke="{P["kontur"]}" stroke-width="1"/><!-- {k} -->')
_kr(0, 0, 175, 260, P["gruen"], 0.75, "ST-58 Kurpark, 175 x 260 m, Gitter mit drei Toren")
_kr(81.5, 0, 12, 222, P["papier"], 0.8, "Mittelallee mit Linden, 12 m")
_kr(57.5, 163, 60, 45, "#c7d6a9", 1, "Parterre 60 x 45 m mit Springbrunnen")
_kr(53.5, 208, 68, 10, P["papier"], 0.9, "Terrasse des Kurhauses 68 x 10 m")
_kr(55.5, 222, 64, 28, P["weg"], 0.95, "ST-59 Kurhaus 64 x 28 m mit Kuppel")
_kr(6, 70, 10, 120, P["weg"], 0.95, "ST-59 Trinkhalle mit Wandelhalle 120 m")
_kr(2, 120, 20, 20, "#cfe0e6", 1, "ST-59 Mittelpavillon der Trinkhalle 20 x 20 m mit Brunnen")
_kr(149, 90, 18, 40, P["weg"], 0.95, "ST-59 Badehaus 1834, 40 x 18 m")
w(f'<ellipse cx="{_kx + 122}" cy="{_ky + 45}" rx="30" ry="18" fill="#9ec3da" stroke="{P["kontur"]}" stroke-width="1"/><!-- Teich im Kurpark -->')
w(f'<circle cx="{_kx + 40}" cy="{_ky + 70}" r="6" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Musikpavillon -->')
_kr(15, -75, 132.5, 60, P["papier"], 0.7, "ST-60 Grundstück des Kurhotels 132,5 x 60 m")
_kr(37.5, -45, 100, 18, P["weg"], 0.95, "ST-60 Hauptbau 100 x 18 m")
_kr(37.5, -69, 14, 24, P["weg"], 0.95, "ST-60 Westflügel 14 x 24 m"); _kr(123.5, -69, 14, 24, P["weg"], 0.95, "ST-60 Ostflügel 14 x 24 m")
_kr(32.5, -37, 10, 10, P["weg"], 1, "ST-60 Westturm"); _kr(132.5, -37, 10, 10, P["weg"], 1, "ST-60 Ostturm")
_kr(21.5, -49, 16, 12, "#cfe0e6", 1, "ST-60 Wintergarten")
txt(_kx + 87.5, _ky + 130, "Kurpark", 14, P["schrift"])
txt(_kx + 87.5, _ky - 50, "Kurhotel", 11, P["schrift"])
# ---- 25.12.2026 (Simon bestätigt): Villa Kurstraße 5 (Hausbuch Kurstraße 5; Lageplan Plaene/Kurstrasse_5/Kurstrasse_5_Lageplan.py, Plan (x|z) = Stadtplan (x + 9632 | z + 9380,5))
#      und ST-70 Studio am Kurpark, Kurstraße 4 (Gebäudeführer: Grundstück 48 x 40 m an der Nordseite der Kurstraße östlich des Bannasteigs,
#      Pavillon 26 x 16 m mit der Langseite zur Straße, Eingang 6 m vorgezogen in der Mitte der Südseite)
def _k5(pts): return np.array([[x + 9632.0, z + 9380.5] for x, z in pts])
w(f'<path d="{poly_d(_k5([(-54, -22), (46, -22), (46, 60), (-54, 60)]))}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Kurstraße 5, Grundstück der Villa O\'Halloran 100 x 82 m mit Garten, Einfriedung aus Kalkstein und Eisengitter -->')
w(f'<path d="{poly_d(_k5([(-0.6, -0.6), (16.6, -0.6), (16.6, 8.5), (17.1, 8.5), (17.1, 14.5), (16.6, 14.5), (16.6, 21.6), (-0.6, 21.6)]))}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Kurstraße 5, Villa O\'Halloran 1906–1908, Hauptbau 17,2 x 22,2 m, Mansarddach aus Schiefer -->')
w(f'<circle cx="{16 + 9632.0:.1f}" cy="{21 + 9380.5:.1f}" r="3.2" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- Kurstraße 5, Eckturm Ø 6,4 m mit Kupferkuppel -->')
w(f'<path d="{poly_d(_k5([(27, -2), (40.5, -2), (40.5, 5.5), (27, 5.5)]))}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Kurstraße 5, Remise 1908, 13,5 x 7,5 m, Garage für vier Autos, oben die Gästewohnung -->')
w(f'<path d="{poly_d(_k5([(41, -1.5), (45, -1.5), (45, 4.5), (41, 4.5)]))}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Kurstraße 5, Geräteschuppen 4 x 6 m -->')
_kr(92.0, -132.0, 48, 40, P["gruen"], 0.55, "ST-70 Grundstück des Studios am Kurpark 48 x 40 m mit Garten")
_kr(103.0, -114.0, 26, 16, P["weg"], 0.95, "ST-70 Studio am Kurpark, Pavillon von 1905, 26 x 16 m, Mansarddach mit Laterne")
_kr(113.0, -98.0, 6, 2, P["weg"], 0.95, "ST-70 Eingang des Studios, 6 m vorgezogen unter einem Giebel")
# ---- Bannasteig und Brunnenhaus an der Quelle (bestätigt 13.12.2026): Fußweg 3 m von der Kurstraße gegenüber dem Kurhotel
#      durch die Felder, westlich am Waldhügel vorbei, zum Brunnenhaus (GF ST-59, Rundtempel Ø 8 m) neben den Mauerresten des ersten Klosters
BRUNNENHAUS_QUELLE = np.array([8700.0, 4700.0])
BANNASTEIG = _chaikin(np.array([[_kx + 87.5, _ky - 92.0], [9550.0, 8200.0], [9050.0, 6900.0], [8650.0, 5700.0], BRUNNENHAUS_QUELLE + np.array([-2.0, 6.0])]), 3)
_bl = round(float(np.sum(np.hypot(*np.diff(BANNASTEIG, axis=0).T))))
w(f'<path d="{poly_d(BANNASTEIG, False)}" fill="none" stroke="{P["weg"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="12 6"/><!-- Bannasteig, Fußweg 3 m, ca. {_bl} m -->')
w(f'<circle cx="{BRUNNENHAUS_QUELLE[0]:.0f}" cy="{BRUNNENHAUS_QUELLE[1]:.0f}" r="4" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="1"/><!-- ST-59 Brunnenhaus an der Quelle, Rundtempel Ø 8 m -->')
txt(BRUNNENHAUS_QUELLE[0] + 12, BRUNNENHAUS_QUELLE[1] + 4, "Brunnenhaus", 11, P["schrift"], anchor="start", italic=True)
_bm = BANNASTEIG[len(BANNASTEIG) // 2]; txt(_bm[0] + 14, _bm[1], "Bannasteig", 12, P["schrift"], anchor="start", italic=True)
print("BANNASTEIG_M", _bl)
# ---- bestätigt 13.12.2026: Lovels Garten, kleiner Platz vor dem Badehaus am Osttor des Kurparks (VB Klosterbrunn), Kalksteinpflaster, ca. 11 x 30 m ----
w(f'<rect x="{_kx + 176:.1f}" y="{_ky + 95:.1f}" width="11" height="30" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.6"/><!-- Lovels Garten, Platz vor dem Badehaus, ca. 11 x 30 m, Kalksteinpflaster -->')
# ---- bestätigt 20.12.2026: Bars der Stadt (Viertelbände, Kapitel 9), roter Punkt am Haus und Name ----
for _barx, _bary, _barn, _bark in ((11769, 10753, "Säumerstube", "Whiskybar, Salzstraße 13"), (11941, 10739, "Zum Kuppelblick", "Bar, Hauptplatz 6"),
                           (12922, 9397, "Uisge", "Whiskybar, Bláthnaidgasse 5"), (10691, 10092, "Die Buchecke", "Kneipe der Studierenden, Islastraße 12"),
                           (11276, 10500, "Am Mönchsufer", "Kneipe, Mönchsufer 14"), (11932, 12612, "Der Haken", "Rockkneipe, Lagerhausstraße 5"),
                           (_kx + 151.0, _ky + 110.0, "Am Kurpark", "Weinbar im Badehaus der Kuranlage, Tische in der Loggia")):
    w(f'<circle cx="{_barx:.1f}" cy="{_bary:.1f}" r="1.2" fill="{P["rot"]}"/><!-- Bar {_barn}: {_bark} -->')
    txt(_barx + 2.0, _bary - 2.5, _barn, 4, P["schrift"], anchor="start", italic=True)
txt(_kx + 200, _ky + 112, "Lovels Garten", 7, P["schrift"], anchor="start", italic=True)
# Benannte Orte der Geschichte (Geschichtsbuch, Anhang „Benannte Orte“) (Entwurf)
ORTE_GESCHICHTE = [("Witwenbühl", 17300, 9000), ("Andekamsbrücke", 20300, 10300), ("Grenzsteine des Moritasgos", 18000, 16000),
    ("Galgenalm", 18500, 15600), ("Mauerreste des ersten Klosters", 8600, 4600), ("Ruine des Schwarzen Turms", 3000, 7900),
    ("Alte Unterstadt", 13200, 9400), ("Untertor (Nordtor)", 12050, 10320), ("Totenmatten", 12000, 15000),
    ("Monument der Totenmatten", 14350, 11150), ("Ollersgrund / Stille Halde", 19800, 11800)]
for _n, _x, _y in ORTE_GESCHICHTE:
    w(f'<path d="M{_x},{_y-110} L{_x+110},{_y} L{_x},{_y+110} L{_x-110},{_y} Z" fill="{P["rot"]}" stroke="{P["papier"]}" stroke-width="24"/><!-- Benannter Ort: {_n}, x {_x} m, y {_y} m (Entwurf) -->')
    txt(_x + 150, _y + 50, _n, 130, P["rot"], italic=True, anchor="start")
# ---- Straßennamen Glenhaven (Entwurf): zuletzt gezeichnet, über den Häusern; Quergassen von West nach Ost, senkrecht ----
_dpc = np.asarray(_DPLATZ_O, float).mean(0); txt(_dpc[0], _dpc[1] - 22, "Esunertosplatz", 12, P["schrift"], italic=True)
_hdx = _ho[:, 0]; _mh = _ho[int(np.argmin(np.abs(_hdx - 17370)))]; txt(_mh[0], _mh[1] + 16, "Blandovikastraße", 13, P["schrift"], italic=True)
_hgs = [np.asarray(l_) for l_, b_ in _lin_do[1:] if abs(np.asarray(l_)[0][1] - np.asarray(l_)[-1][1]) < abs(np.asarray(l_)[0][0] - np.asarray(l_)[-1][0])]
_qgs = [np.asarray(l_) for l_, b_ in _lin_do[1:] if abs(np.asarray(l_)[0][1] - np.asarray(l_)[-1][1]) >= abs(np.asarray(l_)[0][0] - np.asarray(l_)[-1][0])]
for l_ in _hgs:
    m_ = l_[int(len(l_) * 0.62)]; txt(m_[0], m_[1] - 7, "Steinwallgasse" if m_[1] < _ho[:, 1].mean() else "Morvengasse", 12, P["schrift"], italic=True)
_QN = ["Niallgasse", "MacIvergasse", "Hirtengasse", "Schindelgasse"]
for k_, l_ in enumerate(sorted(_qgs, key=lambda q: q[:, 0].mean())):
    l_ = l_[np.argsort(l_[:, 1])]; m_ = l_[int(len(l_) * 0.8)]
    w(f'<text x="0" y="0" transform="translate({m_[0] - 6:.0f},{m_[1]:.0f}) rotate(-90)" font-family="Georgia, serif" font-size="10" fill="{P["schrift"]}" text-anchor="middle" font-style="italic" stroke="{P["papier"]}" stroke-width="1" paint-order="stroke">{_QN[k_] if k_ < len(_QN) else ""}</text>')
print("GLENHAVEN_GASSEN Hintergassen", len(_hgs), "Quergassen", len(_qgs))
# ---- Straßennamen Neelville (Entwurf): zuletzt gezeichnet, über den Häusern ----
txt(_cv[0], _cv[1] + 4, "Matugenaplatz", 12, P["schrift"], italic=True)
_rt = _ring_v[45]; txt(_rt[0], _rt[1] - 4, "Néelring", 11, P["schrift"], italic=True)
_dsm = np.array([_ring_v[0], _bk]).mean(0); txt(_dsm[0], _dsm[1] - 8, "Dagodubnosstraße", 12, P["schrift"], italic=True)
_bwm = np.array([_ring_v[30], np.array(HP_DORF)]).mean(0); txt(_bwm[0], _bwm[1] - 8, "Bahnweg", 11, P["schrift"], italic=True)
_sw = _ring2_v[[i for i in range(len(_ring2_v)) if _PDV.contains_point(_ring2_v[i]) and _dseg_pt(_ring2_v[i], _DV_R) > 40]]
_s0 = _ring2_v[int(np.argmin(np.abs(_tt - np.pi / 2)))]; txt(_s0[0], _s0[1] + 14, "Schneisenweg", 11, P["schrift"], italic=True)   # im Süden zwischen Brand- und Sigríðgasse
_GW = [10, 60, 120, 170, 215, 265, 320]
_rdir = np.degrees(np.arctan2(*(np.asarray(RUINE_NEEL["mauer"], float).mean(0) - _cv)[::-1])) % 360 if RUINE_NEEL else 270.0
_ib = int(np.argmin([min(abs(a - _rdir), 360 - abs(a - _rdir)) for a in _GW]))
_GN = ["Eyvindgasse", "Sigríðgasse", "Brandgasse", "Käsergasse", "Rabengasse", "Turoldgasse"]
_k = 0
for i_, a in enumerate(_GW):
    nm = "Burggasse" if i_ == _ib else _GN[_k]; _k += (i_ != _ib)
    q_ = _cv + np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) * 175
    print("NEELVILLE_GASSE", a, nm, "Punkt", np.round(q_).tolist(), "innen", _PDV.contains_point(q_))
    txt(q_[0], q_[1] - 5, nm, 10, P["schrift"], italic=True)
_kita = [r_ for a_, r_ in _E_V if a_ == "Kita"][0]
print("NEELVILLE Kita Mitte", np.round(np.asarray(_kita).mean(0)).tolist(), "Anger", np.round(_cv).tolist(), "Ruine Richtung", round(_rdir))
# ---- Straßennamen Candlewick (Entwurf) ----
_m1 = _ms[int(len(_ms) * 0.3)]; txt(_m1[0], _m1[1] + 12, "Main Street", 9, P["schrift"], italic=True)
_bp = np.asarray(_BPLATZ, float).mean(0); txt(_bp[0], _bp[1] + 2, "Fenwick Square", 5, P["schrift"], italic=True)
_t1 = _tr[len(_tr) // 2]; txt(_t1[0], _t1[1] - 5, "Cathal Street", 7, P["schrift"], italic=True)
_h1 = _hg2[len(_hg2) // 2]; w(f'<text x="0" y="0" transform="translate({_h1[0] + 6:.0f},{_h1[1]:.0f}) rotate(-90)" font-family="Georgia, serif" font-size="6" fill="{P["schrift"]}" text-anchor="middle" font-style="italic" stroke="{P["papier"]}" stroke-width="0.8" paint-order="stroke">Miners&#39; Step</text>')
_b1 = _BWEG[len(_BWEG) // 2]; txt(_b1[0] + 8, _b1[1], "Glück-auf-Weg", 7, P["schrift"], italic=True, anchor="start")
_u1 = _UFERW[len(_UFERW) // 2]; txt(_u1[0], _u1[1] - 5, "Lakeshore Walk", 6, P["schrift"], italic=True)

# Wohnstraßen: Namen (Entwurf), Ketten aus geraden Fortsetzungen, Anker = Mitte des längsten Stücks
def _wohnketten(net):
    _UN = {"Wohnstraße", "Querstraße Kanalviertel", "Straße Bahnhofsviertel", "Erschließungsstraße"}
    _sg = [np.asarray(_e[0], float) for _e in net if _e[2] in _UN]
    _en = []
    for _i, _p in enumerate(_sg):
        for _a, _b in ((_p[0], _p[min(3, len(_p) - 1)]), (_p[-1], _p[-min(4, len(_p))])):
            _v = _b - _a; _en.append((_i, _a, _v / (np.hypot(*_v) + 1e-9)))
    _P = np.array([_e[1] for _e in _en]); _par = list(range(len(_sg)))
    def _f(x):
        while _par[x] != x:
            _par[x] = _par[_par[x]]; x = _par[x]
        return x
    _cand = []
    for _a in range(len(_en)):
        for _b in np.where(np.hypot(*(_P - _P[_a]).T) < 15)[0]:
            if _b <= _a or _en[_a][0] == _en[_b][0]: continue
            _c = -float(np.dot(_en[_a][2], _en[_b][2]))
            if _c > np.cos(np.radians(30)): _cand.append((_c, _a, _b))
    _us = set()
    for _c, _a, _b in sorted(_cand, reverse=True):
        if _a in _us or _b in _us: continue
        _us |= {_a, _b}; _par[_f(_en[_a][0])] = _f(_en[_b][0])
    _g = {}
    for _i, _p in enumerate(_sg): _g.setdefault(_f(_i), []).append(_p)
    return list(_g.values())
def _wohnnamen(net, anker, groesse=12):
    _out = {}
    for _v in _wohnketten(net):
        _l = max(_v, key=len); _m = _l[len(_l) // 2]
        _k = (int(_m[0]), int(_m[1]))
        _n = anker.get(_k)
        if _n is None:
            _d = {abs(k[0] - _k[0]) + abs(k[1] - _k[1]): v for k, v in anker.items()}
            if min(_d) > 3: continue
            _n = _d[min(_d)]
        _j = len(_l) // 2; _t = _l[min(_j + 3, len(_l) - 1)] - _l[max(_j - 3, 0)]
        _w = float(np.degrees(np.arctan2(_t[1], _t[0])))
        if _w > 90: _w -= 180
        if _w < -90: _w += 180
        w(f'<text x="{_m[0]:.1f}" y="{_m[1]:.1f}" transform="rotate({_w:.1f} {_m[0]:.1f} {_m[1]:.1f})" dy="-6" font-size="{groesse}" font-style="italic" text-anchor="middle" fill="{P["schrift"]}" font-family="serif" stroke="{P["papier"]}" stroke-width="2.5" paint-order="stroke">{_n}</text>')
        _out[_n] = [int(_m[0]), int(_m[1])]
    print("WOHNNAMEN", len(_out), "von", len(anker))
WOHN_KB = {(11666, 9085): 'Kamillenweg', (11864, 9021): 'Minzweg', (11867, 9065): 'Thymianweg', (11383, 9273): 'Adrienstraße', (11399, 9364): 'Ilbertstraße', (11534, 9174): 'Arnikaweg', (10307, 9538): 'Lavendelweg', (10896, 9623): 'Seonagstraße', (11066, 9535): 'Étiennestraße', (11269, 9459): 'Ignacestraße', (11546, 9582): 'Morvenstraße', (11987, 9444): 'Holunderweg', (10043, 9817): 'MacPhailstraße', (10449, 9834): 'Hannostraße', (10502, 9690): 'Ithelweg', (10564, 9764): 'Ludgerstraße', (10668, 9842): 'Salbeiweg', (10727, 9699): 'Declanstraße', (11089, 9705): 'Melissenweg', (11328, 9643): 'Baldrianweg', (11937, 9816): 'Johanniskrautweg', (10156, 10109): 'Mairistraße', (10163, 10030): 'Ringelblumenweg', (10357, 9954): 'Rowntreestraße', (10825, 9987): 'Odermennigweg', (11216, 10070): 'Wermutweg', (11270, 9930): 'Malvenweg', (11843, 10091): 'Schafgarbenweg', (11876, 9943): 'Beinwellweg', (11889, 10031): 'Kincaidstraße', (12066, 10027): 'Eibischweg', (10134, 10249): 'Fenchelweg', (10170, 10182): 'Liebstöckelweg', (10792, 10206): 'Pembertonweg', (10820, 10372): 'Crowtherweg', (10825, 10279): 'Borretschweg', (10889, 10167): 'Rautenweg', (11021, 10143): 'Augentrostweg', (11402, 10296): 'Rosmarinweg', (11424, 10156): 'Ogilvystraße', (11576, 10370): 'Ysopweg', (11769, 10132): 'Engelwurzweg', (11277, 10482): 'Quendelgasse', (11343, 10443): 'Spitzwegerichweg', (11402, 10376): 'Mädesüßweg'}
_wohnnamen(NET_NW, WOHN_KB)
WOHN_KI = {(13721, 11123): 'Roggengasse', (14708, 11045): 'Hafergasse', (12700, 11161): 'Gerstenweg', (12845, 11320): 'Dinkelweg', (12896, 11248): 'Merfynstraße', (13122, 11273): 'Togirixstraße', (13539, 11369): 'Emmergasse', (13880, 11275): 'Peverelstraße', (13896, 11222): 'Flachsweg', (13972, 11218): 'Hanfweg', (14165, 11205): 'Rübengasse', (14191, 11193): 'Kleegasse', (14456, 11162): 'Wickengasse', (14487, 11131): 'Pfluggasse', (14685, 11196): 'Eggenweg', (14718, 11134): 'Sensengasse', (14808, 11368): 'Sichelweg', (12568, 11423): 'MacLachlanstraße', (12666, 11545): 'Dreschflegelweg', (12905, 11586): 'Garbenweg', (12994, 11560): 'Ährenweg', (13887, 11437): 'Atepomarosstraße', (14183, 11508): 'Stoppelgasse', (14726, 11613): 'Furchengasse', (14735, 11377): 'Schollengasse', (14763, 11517): 'Anwandgasse', (12813, 11705): 'Senovirosstraße', (13344, 11634): 'Feldrainweg', (13834, 11654): 'Iantumarosstraße', (14105, 11649): 'Totenmattenstraße', (14228, 11795): 'MacIverstraße', (14488, 11740): 'Grummetweg', (14541, 11695): 'Landfriedenstraße', (14633, 11697): 'Tennenweg', (12871, 12056): 'Scheunenweg', (12872, 11966): 'Hofstattweg', (13470, 12052): 'Kornblumenweg', (13802, 12040): 'Mohnweg', (14069, 12032): 'Lerchenweg', (13081, 12322): 'Wachtelweg', (13191, 12205): 'Kiebitzweg', (13799, 12190): 'Buchweizenweg', (13029, 12542): 'Hirseweg', (13044, 12452): 'Ochsenweg', (13764, 12754): 'Gespannweg', (13930, 12663): 'Jochgasse', (13105, 13040): 'Mühlsteinweg', (13123, 12966): 'Heugasse', (13200, 12890): 'Luzernegasse', (13254, 12981): 'Hufenweg', (13357, 12943): 'Linsenweg', (13507, 12932): 'Wiesenknopfweg'}
_wohnnamen(NET_O, WOHN_KI)
# ---- bestätigt 13.12.2026: Muirnes Trift = östliches Stück der Togirixstraße vom Lerchenweg an der Ziegenweide vorbei bis an den Gebhardtring, ca. 344 m (Viertelband Kirchacker) ----
w(f'<text x="14245.0" y="12101.0" transform="rotate(31.1 14245.0 12101.0)" dy="-6" font-size="12" font-style="italic" text-anchor="middle" fill="{P["schrift"]}" font-family="serif" stroke="{P["papier"]}" stroke-width="2.5" paint-order="stroke">Muirnes Trift</text><!-- Muirnes Trift, Stück der Wohnstraße vom Lerchenweg zum Gebhardtring, ca. 344 m -->')
WOHN_US = {(12344, 8838): 'Schiefergasse', (12963, 8850): 'Kalkgasse', (12140, 8890): 'Granitgasse', (12636, 9086): 'Basaltgasse', (12741, 9048): 'Flintweg', (12933, 9068): 'Segomarastraße', (12987, 8950): 'Quaderweg', (13350, 9071): 'Trockenmauerweg', (13060, 9321): 'Bláthnaidgasse', (13429, 9364): 'Schafweideweg', (12309, 9552): 'Pferchweg', (12357, 9493): 'Hürdengasse', (12760, 9565): 'Riganastraße', (12975, 9522): 'Lämmerweg', (13010, 9448): 'Bláthnaidgasse', (13682, 9559): 'Widdergasse', (12457, 9808): 'Wollweg', (12663, 9761): 'Vliesweg', (12905, 9800): 'Cingetorixstraße', (13094, 9869): 'Schergasse', (13110, 9763): 'Hirtenweg', (13578, 9689): 'Schellenweg', (13852, 9849): 'Steinbruchweg', (13913, 9635): 'Bellovesosstraße', (12322, 9902): 'Mörtelweg', (12378, 10090): 'Mallisastraße', (12565, 10109): 'Smertulastraße', (12875, 10087): 'Kieselweg', (13282, 9935): 'Sandsteinweg', (13569, 9981): 'Gobannitiosstraße', (14060, 10048): 'Ginsterweg', (12498, 10319): 'Cammiagasse', (12516, 10250): 'MacRorystraße', (13135, 10352): 'Heideweg', (13363, 10323): 'Weißdorngasse', (13459, 10185): 'Gráinnestraße', (13701, 10151): 'MacNicolstraße', (13813, 10239): 'Lamontstraße', (12691, 10427): 'Schlehenweg', (13032, 10624): 'Urquhartstraße', (13236, 10439): 'Maxwellstraße', (13755, 10378): 'McQueenstraße', (13944, 10560): 'Dunnestraße', (13945, 10404): 'Gaillardstraße', (14322, 10537): 'Haselweg', (12772, 10802): 'Sweeneystraße', (13179, 10790): 'Ó-Riain-Straße', (13213, 10728): 'Schlackenweg', (13546, 10663): 'Plattenweg', (14257, 10817): 'MacAulaystraße', (14497, 10702): 'Bruchsteingasse', (12798, 10885): 'Mauerkronenweg', (13257, 10914): 'Lesesteinweg', (13349, 10905): 'Steinmetzweg', (13538, 10966): 'Hammergasse', (13963, 10999): 'Meißelweg', (14200, 10958): 'Wetzsteinweg', (14512, 11041): 'Kalkofengasse', (14545, 11025): 'Schafbrückengasse', (14600, 10912): 'Stallgasse', (14642, 10885): 'Tränkegasse', (14649, 10954): 'Weidegattergasse'}
_wohnnamen(NET_N, WOHN_US)
WOHN_FW = {(9973, 10392): 'Reusenweg', (10081, 10546): 'Forellenstraße', (10174, 10596): 'Saiblingstraße', (10197, 10489): 'Äschenweg', (10481, 10519): 'Ruderweg', (10683, 10619): 'Kielstraße', (11082, 10594): 'Paddelweg', (10118, 10834): 'Eddastraße', (10147, 10697): 'Hechtstraße', (10283, 10642): 'Barbenweg', (10912, 10715): 'Kahnweg', (11311, 10688): 'Bojenweg', (9696, 10938): 'Ankerweg', (9931, 11079): 'Netzmacherinnenstraße', (10257, 11022): 'Renkenstraße', (11285, 11075): 'Floßgasse', (10097, 11136): 'Stellnetzweg', (10125, 11275): 'Lachsstraße', (10164, 11352): 'Treibnetzstraße', (10952, 11374): 'Nachenweg', (11129, 11256): 'Mastweg', (11351, 11347): 'Segelweg', (10241, 11477): 'Räucherweg', (10352, 11591): 'Groppenstraße', (10488, 11790): 'Maschenweg', (10514, 11897): 'Kescherweg', (10526, 12004): 'Schleienweg'}
_wohnnamen(NET_WEST, WOHN_FW)
WOHN_GF = {(11341, 11527): 'Bohnenstraße', (11663, 11588): 'Dahlienweg', (11838, 11545): 'Kressegasse', (12106, 11613): 'Hafengasse', (12176, 11550): 'Senfgasse', (12299, 11624): 'Krangasse', (12335, 11541): 'Kranbalkengasse', (11231, 11668): 'Endiviengasse', (11582, 11724): 'Kürbisweg', (11599, 11794): 'Tomatenweg', (11751, 11731): 'Zwiebelweg', (11808, 11727): 'Kohlstraße', (11854, 11675): 'Lauchgasse', (11906, 11676): 'Rotkohlstraße', (11961, 11841): 'Ländestraße', (12041, 11784): 'Stakengasse', (12063, 11692): 'Zillengasse', (12154, 11852): 'Pegelgasse', (12200, 11775): 'Sellerieweg', (12243, 11695): 'Fährgasse', (12528, 11863): 'Rosenstraße', (12598, 11827): 'Kohlrabiweg', (10984, 11976): 'Kartoffelstraße', (11048, 12024): 'Möhrenstraße', (11160, 12099): 'Rhabarberweg', (11749, 12109): 'Taugasse', (11930, 11910): 'Pollergasse', (12054, 12022): 'Schleusengasse', (12104, 11927): 'Steggasse', (12128, 12012): 'Treidelstraße', (12167, 12054): 'Kerbelgasse', (12683, 12052): 'Lupinenweg', (12687, 11944): 'Krautgasse', (10827, 12153): 'Mangoldweg', (11190, 12280): 'Pastinakenweg', (11286, 12147): 'Wirsingstraße', (11376, 12174): 'Rote-Bete-Weg', (11426, 12221): 'Saubohnenweg', (11470, 12285): 'Sonnenblumenstraße', (11490, 12298): 'Leinpfad', (11567, 12309): 'Lastkahngasse', (11628, 12243): 'Windengasse', (11679, 12168): 'Pantulfstraße', (11743, 12347): 'Lotsengasse', (11804, 12281): 'Bordgasse', (11873, 12222): 'Frachtgasse', (11925, 12148): 'Bootsmannsgasse', (12176, 12314): 'Spinatstraße', (12524, 12183): 'Zucchiniweg', (12785, 12333): 'Asterngasse', (11404, 12518): 'Pfahlgasse', (11447, 12441): 'Kaigasse', (11463, 12584): 'Prahmgasse', (11507, 12376): 'Ballastgasse', (11558, 12545): 'Lagergasse', (11622, 12481): 'Ladegasse', (11670, 12589): 'Schutengasse', (11683, 12414): 'Ufergasse', (11751, 12432): 'Schifferstraße', (11779, 12504): 'Erbsenstraße', (11833, 12479): 'Gurkenstraße', (11981, 12581): 'Ghislainestraße', (12134, 12506): 'Crespinstraße', (12180, 12444): 'Lemairestraße', (12235, 12534): 'Greenwoodstraße', (12291, 12545): 'Spargelstraße', (12461, 12586): 'Tulpenstraße', (12552, 12579): 'Erdbeerstraße', (12616, 12572): 'Johannisbeerweg', (12768, 12533): 'Himbeerstraße', (12887, 12487): 'Stachelbeerweg', (12072, 12838): 'Melonengasse', (12189, 12704): 'Rettichgasse', (12346, 12691): 'Ritterspornweg', (12768, 12721): 'Pfingstrosenweg', (11733, 12880): 'Quittengasse', (13004, 13069): 'Radieschengasse'}
_wohnnamen(NET_SUED, WOHN_GF)
GASSEN_ZUENFTE = [('Bäckergasse', [[12303, 10481], [12242, 10495], [12235, 10505], [12195, 10501]]), ('Brauergasse', [[12314, 10512], [12303, 10481]]), ('Metzgergasse', [[11898, 10629], [11825, 10552]]), ('Gerbergasse', [[11986, 10472], [11948, 10549]]), ('Webergasse', [[11951, 10565], [12024, 10593]]), ('Färbergasse', [[11986, 10472], [12059, 10546]]), ('Tuchmachergasse', [[12126, 10562], [12104, 10649]]), ('Schneidergasse', [[12160, 10561], [12195, 10501]]), ('Schustergasse', [[12235, 10505], [12250, 10532], [12236, 10579]]), ('Sattlergasse', [[12318, 10579], [12295, 10539], [12250, 10532]]), ('Seilergasse', [[12295, 10539], [12314, 10512], [12360, 10515]]), ('Böttchergasse', [[12306, 10615], [12318, 10579], [12351, 10563], [12360, 10515], [12383, 10495]]), ('Drechslergasse', [[12324, 10635], [12390, 10596]]), ('Tischlergasse', [[12351, 10563], [12386, 10578], [12390, 10596], [12413, 10622]]), ('Zimmermanngasse', [[11640, 10655], [11571, 10691], [11572, 10745], [11562, 10753], [11576, 10824], [11601, 10843]]), ('Maurergasse', [[11626, 10745], [11660, 10705]]), ('Bildhauergasse', [[11640, 10655], [11660, 10705], [11705, 10716], [11714, 10728]]), ('Dachdeckergasse', [[11815, 10678], [11755, 10621], [11742, 10588]]), ('Glasergasse', [[11898, 10629], [11815, 10678]]), ('Töpfergasse', [[12104, 10649], [12027, 10607]]), ('Hafnergasse', [[12140, 10673], [12150, 10764]]), ('Zieglergasse', [[12197, 10596], [12192, 10646]]), ('Kupferschmiedgasse', [[12250, 10708], [12233, 10668], [12192, 10646], [12140, 10659], [12106, 10653]]), ('Goldschmiedgasse', [[12150, 10764], [12183, 10766], [12250, 10708], [12305, 10726]]), ('Silberschmiedgasse', [[12233, 10668], [12289, 10616]]), ('Zinngießergasse', [[12311, 10720], [12335, 10660]]), ('Glockengießergasse', [[12311, 10720], [12402, 10731], [12421, 10720], [12461, 10746]]), ('Messerschmiedgasse', [[12447, 10610], [12413, 10622], [12397, 10663]]), ('Nagelschmiedgasse', [[12421, 10720], [12418, 10692]]), ('Hufschmiedgasse', [[12469, 10661], [12447, 10610]]), ('Schlossergasse', [[12467, 10746], [12497, 10709]]), ('Sporergasse', [[11606, 10843], [11655, 10804]]), ('Plattnergasse', [[11572, 10745], [11626, 10745], [11655, 10804]]), ('Harnischmachergasse', [[11664, 10806], [11714, 10728]]), ('Bognergasse', [[11697, 10843], [11681, 10815]]), ('Pfeilmachergasse', [[11726, 10790], [11681, 10815], [11664, 10806]]), ('Armbrustergasse', [[11772, 10807], [11726, 10790], [11715, 10729]]), ('Kürschnergasse', [[11774, 10838], [11772, 10807], [11800, 10749]]), ('Hutmachergasse', [[11800, 10749], [11869, 10835]]), ('Handschuhmachergasse', [[11872, 10835], [11898, 10799], [11876, 10741]]), ('Beutlergasse', [[11979, 10827], [11959, 10870]]), ('Riemergasse', [[12076, 10775], [12048, 10834]]), ('Gürtlergasse', [[12147, 10769], [12076, 10776]]), ('Knopfmachergasse', [[12147, 10766], [12148, 10868]]), ('Nadlergasse', [[12245, 10842], [12153, 10870]]), ('Kammmachergasse', [[12183, 10766], [12244, 10817]]), ('Bürstenbindergasse', [[12305, 10726], [12308, 10769], [12244, 10817]]), ('Korbmachergasse', [[12308, 10769], [12356, 10810]]), ('Besenbindergasse', [[12331, 10868], [12356, 10816]]), ('Wagnergasse', [[12356, 10810], [12375, 10796], [12402, 10731]]), ('Stellmachergasse', [[12375, 10796], [12433, 10796], [12461, 10746]]), ('Müllergasse', [[12449, 10840], [12433, 10796]]), ('Kerzenziehergasse', [[12449, 10840], [12498, 10831]]), ('Seifensiedergasse', [[12467, 10746], [12488, 10765], [12498, 10831], [12549, 10861]]), ('Lebzeltergasse', [[11576, 10824], [11514, 10842], [11504, 10898], [11456, 10929]]), ('Zuckerbäckergasse', [[11577, 10991], [11456, 10929]]), ('Wurstmachergasse', [[11504, 10898], [11559, 10910], [11594, 10959]]), ('Salzsiedergasse', [[11559, 10910], [11601, 10843]]), ('Krämergasse', [[11642, 10891], [11606, 10843]]), ('Gewürzkrämergasse', [[11713, 10935], [11648, 10916]]), ('Apothekergasse', [[11713, 10935], [11722, 10860]]), ('Badergasse', [[11715, 10938], [11736, 10941], [11801, 10992], [11798, 11013], [11754, 11057]]), ('Barbiergasse', [[11736, 10941], [11801, 10891], [11799, 10857]]), ('Uhrmachergasse', [[11855, 10947], [11801, 10891]]), ('Buchbindergasse', [[11855, 10947], [11801, 10992]]), ('Buchdruckergasse', [[11901, 10883], [11857, 10947]]), ('Papiermachergasse', [[11857, 10947], [11907, 10990]]), ('Schreibergasse', [[11966, 10957], [11907, 10990], [11908, 11017]]), ('Kartenmachergasse', [[12086, 10977], [12011, 10990], [11988, 10962], [11966, 10957], [11935, 10886], [11901, 10883], [11872, 10835]]), ('Bildschnitzergasse', [[11935, 10886], [11959, 10870], [12019, 10906]]), ('Malergasse', [[12075, 11164], [12104, 11080], [12099, 11069], [12109, 11033], [12086, 10977], [12096, 10955], [12087, 10898], [12068, 10885], [12019, 10906], [11988, 10962]]), ('Vergoldergasse', [[12190, 10919], [12153, 10870]]), ('Orgelbauergasse', [[12190, 10919], [12267, 10887]]), ('Lautenmachergasse', [[12241, 10971], [12268, 10894]]), ('Geigenbauergasse', [[12268, 10882], [12245, 10842]]), ('Pfeifenmachergasse', [[12241, 10971], [12313, 10971]]), ('Siebmachergasse', [[12268, 10894], [12317, 10964]]), ('Spenglergasse', [[12384, 10934], [12317, 10964]]), ('Kesselflickergasse', [[12268, 10882], [12331, 10868], [12384, 10934]]), ('Feilenhauergasse', [[12385, 10934], [12400, 11011], [12442, 11038]]), ('Schwertfegergasse', [[12430, 10864], [12428, 10913]]), ('Leinewebergasse', [[12549, 10861], [12458, 10924], [12428, 10913], [12385, 10934]]), ('Wollwebergasse', [[11662, 11085], [11574, 11100], [11562, 11089], [11541, 11043], [11577, 10991]]), ('Walkergasse', [[11662, 11085], [11651, 11015], [11591, 10980]]), ('Tuchscherergasse', [[11698, 10982], [11651, 11015]]), ('Bleichergasse', [[11663, 11085], [11732, 11080]]), ('Filzergasse', [[11715, 10938], [11698, 10982], [11754, 11057]]), ('Posamentierergasse', [[11751, 11067], [11825, 11123]]), ('Seidenstickergasse', [[11798, 11013], [11851, 11052], [11851, 11091]]), ('Perlenstickergasse', [[11907, 11020], [11851, 11052]]), ('Bortenwirkergasse', [[11921, 11094], [11851, 11091], [11829, 11122]]), ('Strumpfwirkergasse', [[11926, 11084], [11907, 11020]]), ('Säcklergasse', [[12000, 11038], [11908, 11017]]), ('Taschnergasse', [[11926, 11084], [12006, 11068]]), ('Pergamentergasse', [[12099, 11069], [12008, 11070]]), ('Weißgerbergasse', [[12189, 11017], [12109, 11033]]), ('Rotgerbergasse', [[12268, 11063], [12215, 11060], [12189, 11017], [12199, 10979], [12184, 10958], [12096, 10955]]), ('Lohgerbergasse', [[12176, 11112], [12215, 11060]]), ('Schindelmachergasse', [[12313, 11003], [12278, 11036]]), ('Zirkelschmiedgasse', [[12370, 11119], [12343, 11088], [12280, 11079]]), ('Kannengießergasse', [[12313, 10971], [12313, 11003], [12360, 11030]]), ('Rotgießergasse', [[12400, 11011], [12360, 11030], [12343, 11088]]), ('Gelbgießergasse', [[11574, 11100], [11574, 11144], [11607, 11176]]), ('Brunnenbauergasse', [[11611, 11176], [11668, 11147]]), ('Pflasterergasse', [[11704, 11192], [11668, 11147], [11663, 11085]]), ('Kalkbrennergasse', [[11743, 11167], [11787, 11172], [11806, 11216], [11871, 11223]]), ('Köhlergasse', [[11787, 11172], [11825, 11123]]), ('Küfergasse', [[11829, 11122], [11886, 11169], [11873, 11222]]), ('Holzschuhmachergasse', [[11886, 11169], [11928, 11149]]), ('Pantoffelmachergasse', [[11921, 11094], [11928, 11149], [11972, 11164]]), ('Flickschustergasse', [[12086, 11185], [12058, 11249]]), ('Wachsziehergasse', [[12190, 11305], [12199, 11286], [12147, 11187], [12086, 11185], [12075, 11164], [12004, 11140]]), ('Metsiedergasse', [[12184, 11140], [12147, 11187]]), ('Mälzergasse', [[12253, 11166], [12184, 11140], [12176, 11112], [12104, 11080]]), ('Branntweinbrennergasse', [[12199, 11286], [12243, 11254], [12253, 11166], [12263, 11159], [12338, 11171]]), ('Essigbrauergasse', [[11611, 11176], [11648, 11220], [11671, 11223], [11702, 11204]]), ('Senfmachergasse', [[11666, 11263], [11671, 11223]]), ('Kuttlergasse', [[11716, 11288], [11666, 11263]]), ('Pastetenbäckergasse', [[11927, 11316], [11864, 11307], [11856, 11294], [11791, 11288], [11775, 11260], [11743, 11256], [11702, 11204], [11704, 11192], [11743, 11167], [11732, 11080], [11751, 11067]]), ('Hosenmachergasse', [[11716, 11288], [11743, 11256]]), ('Wappenstickergasse', [[11806, 11216], [11775, 11260]]), ('Siegelschneidergasse', [[11871, 11223], [11856, 11294]]), ('Steinschneidergasse', [[11873, 11222], [11941, 11251]]), ('Glasmalergasse', [[12067, 11298], [12047, 11302], [11946, 11283]]), ('Spiegelmachergasse', [[12047, 11302], [11973, 11356]]), ('Brillenmachergasse', [[12067, 11298], [12058, 11249], [11977, 11210]]), ('Laternenmachergasse', [[12071, 11302], [12190, 11305]]), ('Wollkämmergasse', [[12243, 11254], [12272, 11257]])]
for _n, _p in GASSEN_ZUENFTE:
    _p = np.array(_p, float); _sg = np.hypot(*np.diff(_p, axis=0).T); _c = np.cumsum(_sg); _k = int(np.searchsorted(_c, _c[-1] / 2))
    _m = (_p[_k] + _p[_k + 1]) / 2; _t = _p[_k + 1] - _p[_k]
    _w = float(np.degrees(np.arctan2(_t[1], _t[0])))
    if _w > 90: _w -= 180
    if _w < -90: _w += 180
    w(f'<text x="{_m[0]:.1f}" y="{_m[1]:.1f}" transform="rotate({_w:.1f} {_m[0]:.1f} {_m[1]:.1f})" dy="-3" font-size="6" font-style="italic" text-anchor="middle" fill="{P["schrift"]}" font-family="serif" stroke="{P["papier"]}" stroke-width="1.5" paint-order="stroke">{_n}</text>')
print("ZUNFTGASSEN", len(GASSEN_ZUENFTE))
# ---- Hausnummern (Entwurf): festgeschrieben nach der Bestätigung der Adressen, wechselseitig, an Plätzen fortlaufend ----
import zlib as _zl, base64 as _b64
# Geändert 05.12.2026 (bestätigt): Kurhotel Fionnánring 66 -> Kurstraße 1, Kuranlage 70 -> Kurstraße 3, Pflegeheim Aubry-Ring 310 -> Feldrainweg 27a, Hof Neelville Schneisenweg 30 -> Burggasse 11
# Geändert 24.12.2026 (Entwurf): Thibodeaustraße in Gartenfeld (Querstraße Bahnhofsplatz–Herluinstraße, nur Nordseite bebaut) vom Bahnhofsplatz aus neu gezählt, 414–398 -> 1–9; Frischemarkt Yılmaz Thibodeaustraße 5
# Geändert 24.12.2026 (Entwurf): Haus 13098,12296 am Eannaplatz 12 -> 5 (Dorfladen Eannaplatz 5; im Straßenregister vorher Kiebitzweg 12)
# Geändert 18.12.2026 (bestätigt): Hausnummern am Rhiannonring um zwei weitergezählt, 1–249 -> 3–251; die 1 trägt allein ST-65 Spital der Nuala
_HN = _zl.decompress(_b64.b64decode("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")).decode().split(";")
_HN += ["9725,9510,2", "15240,13330,33", "20440,12128,1", "12946,12931,78"]
_HN += ["9641,9391,5", "9817,9374,4"]   # 25.12.2026: Villa Kurstraße 5 und ST-70 Studio am Kurpark, Kurstraße 4  # Kurpark Kurstraße 2, Vereinsheim Kleingärten Tulpenstraße 78 (05.12.2026), Rennstrecke Isabeaustraße 33, Bergwerk Glück-auf-Weg 1 (aus der Lage abgeleitet)
_gs3_poly = _MP(GRUNDSCHULE_GF3)
def _gs3_nah(x_, y_):
    q_ = np.array([x_, y_]); g_ = GRUNDSCHULE_GF3; h_ = np.r_[g_, g_[:1]]
    d_ = min(np.hypot(*(q_ - (a_ + np.clip(np.dot(q_ - a_, b_ - a_) / max(np.dot(b_ - a_, b_ - a_), 1e-9), 0, 1) * (b_ - a_)))) for a_, b_ in zip(h_[:-1], h_[1:]))
    return _gs3_poly.contains_point((x_, y_)) or d_ < 18.0
_HN = [e_ for e_ in _HN if not _gs3_nah(float(e_.split(",")[0]), float(e_.split(",")[1]))]   # Block der dritten Grundschule Gartenfeld ohne Wohnhäuser (Entwurf)
_l9_p = _MP(LAGER9)
_HN = [e_ for e_ in _HN if not _l9_p.contains_point((float(e_.split(",")[0]), float(e_.split(",")[1]))) and not any(np.hypot(float(e_.split(",")[0]) - q_[0], float(e_.split(",")[1]) - q_[1]) < 4.0 for q_ in ERSETZT_WEG)]   # ST-69 Lager 9 = Idriskai 13–14; Idriskai 13, 14 und Krangasse 1–9 entfallen
_f9 = _l9p - _l9u * 11.0 + _l9n * 4.0; _HN.append(f"{_f9[0]:.0f},{_f9[1]:.0f},13–14")
_m71_p = _MP(_m71r(2.0, 123.0, 2.0, 88.0))                        # Grundstück mit 4–5 m Rand: Nummern der entfallenen Häuser an Ring und Lauchgasse
_HN = [e_ for e_ in _HN if not _m71_p.contains_point((float(e_.split(",")[0]), float(e_.split(",")[1])))]   # ST-71 Naturkundemuseum = Herluinstraße 2–12; die Häuser des Blocks entfallen (Entwurf)
_f71 = _m71(35.0, 12.0); _HN.append(f"{_f71[0]:.0f},{_f71[1]:.0f},2–12")
_kino_p = _MP(KINO)
_HN = [e_ for e_ in _HN if not (_kino_p.contains_point((float(e_.split(",")[0]), float(e_.split(",")[1]))) and e_.split(",")[2] != "1")]   # ST-67 Lichtspielhaus = Bahnhofsplatz 1; De-la-Haye-Straße 15 und 17 entfallen
for _e in _HN:
    _x, _y, _n = _e.split(",")
    w(f'<text x="{_x}" y="{int(_y) + 1}" font-size="3.2" fill="{P["schrift"]}" font-family="sans-serif" text-anchor="middle" opacity="0.85">{_n}</text>')
print("HAUSNUMMERN", len(_HN))
# ---- ST-65 Spital der Nuala, Rhiannonring 1: Anlage ca. 42 x 36 m im Wallgarten vor dem Untertor ----
_rr2 = _dicht(np.asarray(HAUPT["Rhiannonring"], float), 2.0)
_ut = np.array([12067.0, 10351.0])
_ik = int(np.argmin(np.hypot(*(_rr2 - _ut).T)))
_ik = (_ik - 95) % len(_rr2)                                   # ca. 190 m am Ring entlang westlich vom Untertor
_tg = _rr2[(_ik + 1) % len(_rr2)] - _rr2[_ik - 1]; _tg = _tg / np.hypot(*_tg)
_nn = np.array([-_tg[1], _tg[0]])
if np.dot(_nn, np.array([12000.0, 10800.0]) - _rr2[_ik]) < 0: _nn = -_nn   # zur Altstadt hin
_sc = _rr2[_ik] + _nn * 40.0
SPITAL = np.array([_sc + 21 * _tg + 18 * _nn, _sc - 21 * _tg + 18 * _nn, _sc - 21 * _tg - 18 * _nn, _sc + 21 * _tg - 18 * _nn])
_hof = np.array([_sc + 9 * _tg + 4 * _nn, _sc - 9 * _tg + 4 * _nn, _sc - 9 * _tg - 10 * _nn, _sc + 9 * _tg - 10 * _nn])
w(f'<path d="{poly_d(SPITAL)}" fill="{P["kontur"]}" fill-opacity="0.75"/><!-- ST-65 Spital der Nuala, Anlage ca. 42 x 36 m, vier Flügel um den Kreuzgang -->')
w(f'<path d="{poly_d(_hof)}" fill="{P["hgruen"]}"/><!-- ST-65 Kreuzganghof mit Kräutergarten, ca. 18 x 14 m -->')
_ptx = _sc - _nn * 18 - _nn * 4
w(f'<text x="{_ptx[0]:.0f}" y="{_ptx[1] + 1:.0f}" font-size="3.2" fill="{P["schrift"]}" font-family="sans-serif" text-anchor="middle" opacity="0.85">1</text>')
txt(float(_sc[0]), float(_sc[1]) + 30, "Spital der Nuala", 9, P["schrift"], italic=True)
print("SPITAL", [round(float(v)) for v in _sc])
# ---- Alte Kommende des Ordens, um 1170, gegenüber der Nordmauer des Klosters, heute Pfarrhaus des Klosters: Haus ca. 30 x 14 m mit Hof ----
_kmc = np.array([10520.0, 10062.0])
w(f'<path d="{poly_d(rechteck(_kmc, np.array([0.0, -1.0]), 30, 14))}" fill="{P["kontur"]}" fill-opacity="0.75"/><!-- Alte Kommende, Steinhaus ca. 30 x 14 m, um 1170 -->')
w(f'<path d="{poly_d(rechteck(_kmc + np.array([0.0, -14.0]), np.array([0.0, -1.0]), 18, 12))}" fill="{P["hgruen"]}" fill-opacity="0.8"/><!-- Hof der Alten Kommende -->')
txt(float(_kmc[0]), float(_kmc[1]) - 30, "Alte Kommende", 7, P["schrift"], italic=True)
# ---- Nachgetragene Straßennamen zuletzt zeichnen, damit sie über Häusern und Linien liegen ----
for _p_, _n_, _g_ in _SPAET_NAMEN: _beschrift_jetzt(_p_, _n_, _g_)
# ---- ST-64 Trainingszentrum Firbrook Athletic, Eisenbahnerweg 1 (Entwurf) ----
w(f'<path d="{poly_d(TRAIN)}" fill="{P["hgruen"]}" fill-opacity="0.6" stroke="{P["kontur"]}" stroke-width="2" stroke-dasharray="8 5"/><!-- ST-64 Trainingszentrum, Gelände ca. 320 x 220 m = 7 ha (Entwurf) -->')
for _nm, (_x0, _y0, _x1, _y1), _f in (("Rasenplatz 1, beheizt, 105 x 68 m", (11712, 8672, 11832, 8752), P["gruen"]),
                                      ("Rasenplatz 2, 105 x 68 m", (11844, 8672, 11964, 8752), P["gruen"]),
                                      ("Kunstrasenplatz, 105 x 68 m, mit Flutlicht", (11712, 8788, 11832, 8868), P["gruen"])):
    w(f'<rect x="{_x0}" y="{_y0}" width="{_x1 - _x0}" height="{_y1 - _y0}" fill="{_f}" fill-opacity="0.8" stroke="{P["papier"]}" stroke-width="2"/><!-- ST-64 {_nm} (Entwurf) -->')
    w(f'<rect x="{(_x0 + _x1) / 2 - 52.5:.1f}" y="{(_y0 + _y1) / 2 - 34:.1f}" width="105" height="68" fill="none" stroke="{P["papier"]}" stroke-width="1"/><line x1="{(_x0 + _x1) / 2:.1f}" y1="{(_y0 + _y1) / 2 - 34:.1f}" x2="{(_x0 + _x1) / 2:.1f}" y2="{(_y0 + _y1) / 2 + 34:.1f}" stroke="{P["papier"]}" stroke-width="1"/>')
for _nm, (_x0, _y0, _x1, _y1) in (("Trainingshalle, 60 x 40 m", (11846, 8774, 11906, 8814)),
                                  ("Atrium: Eingang, Kabinen, Kraftraum, Physiotherapie, Büros", (11846, 8814, 11906, 8830)),
                                  ("Nachwuchszentrum mit Internat, 20 Plätze", (11846, 8834, 11956, 8862)),
                                  ("Tor an der Zufahrt", (11912, 8774, 11930, 8788))):
    w(f'<rect x="{_x0}" y="{_y0}" width="{_x1 - _x0}" height="{_y1 - _y0}" fill="#b5523a" fill-opacity="0.85" stroke="{P["kontur"]}" stroke-width="1.2"/><!-- ST-64 {_nm}, roter Sandstein, neogotisch wie das Atrium des Stadions (Entwurf) -->')
w(f'<rect x="11966" y="8774" width="48" height="96" fill="{P["papier"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="1" stroke-dasharray="6 4"/><!-- ST-64 Parkplatz, ca. 120 Stellplätze (Entwurf) -->')
_ezw = np.array([(12020, 9000), (12010, 8940), (11990, 8890), (11990, 8870)])
w(f'<path d="{poly_d(_ezw, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="8" stroke-linecap="round"/><path d="{poly_d(_ezw, False)}" fill="none" stroke="{P["papier"]}" stroke-width="6" stroke-linecap="round"/><!-- Eisenbahnerweg, Zufahrt von der Nordachse, ca. 135 m, 6 m (Entwurf) -->')
w(f'<text x="12000" y="8930" transform="rotate(-72 12000 8930)" font-size="6" font-style="italic" text-anchor="middle" fill="{P["schrift"]}" font-family="serif" stroke="{P["papier"]}" stroke-width="1.5" paint-order="stroke">Eisenbahnerweg</text>')
w(f'<text x="11935" y="8812" font-size="6" text-anchor="middle" fill="{P["schrift"]}" font-family="sans-serif" stroke="{P["papier"]}" stroke-width="1.5" paint-order="stroke">1</text><!-- Hausnummer Eisenbahnerweg 1 -->')
txt(11860, 8650, "Trainingszentrum Firbrook Athletic", 14, P["schrift"])

# Rahmen, Nordpfeil, Maßstab, Legende
w(f'<rect x="0" y="0" width="{W}" height="{H}" fill="none" stroke="{P["kontur"]}" stroke-width="40"/>')
w(f'<g transform="translate(22800,1700)"><path d="M0,-700 L260,250 L0,80 L-260,250 Z" fill="{P["kontur"]}"/>')
w(f'<text x="0" y="-800" font-family="Georgia, serif" font-size="320" text-anchor="middle" fill="{P["schrift"]}">N</text></g>')
w(f'<g transform="translate(700,23000)"><!-- Maßstabsleiste 0–5 km -->')
for i in range(5):
    w(f'<rect x="{i*1000}" y="0" width="1000" height="120" fill="{P["kontur"] if i%2==0 else P["papier"]}" stroke="{P["kontur"]}" stroke-width="12"/>')
for i in range(6):
    w(f'<text x="{i*1000}" y="-60" font-family="Georgia, serif" font-size="150" text-anchor="middle" fill="{P["schrift"]}">{i} km</text>')
w(f'<text x="0" y="340" font-family="Georgia, serif" font-size="130" fill="{P["schrift2"]}">Maßstab 1 : 1 · 1 Einheit = 1 m · Höhenlinien 100 m (Tal 50 m)</text></g>')
leg = [("ort", P["rot"], "Benannter Ort der Geschichte"), ("rect", P["hgruen"], "Wiesen, Almen"), ("rect", P["gruen"], "Wald"), ("rect", P["acker"], "Felder"),
       ("rect", P["fels"], "Fels, Geröll"), ("rect", P["firn"], "Firn, Gletscher"), ("rect", P["wasser"], "Gewässer"), ("wf", P["wasser"], "Wasserfall"),
       ("rect", P["ziegel_h"], "bebaute Fläche"), ("rect", P["weg"], "Platzhalter (Sonderbauten, vorgehaltene Gebäudeflächen)"), ("rect", P["papier"], "Platz"),
       ("line", P["kontur"], "Gemeinde- bzw. Gemarkungsgrenze"), ("dash", P["schrift2"], "Gemarkung innerhalb der Stadt"),
       ("line", P["fels"], "Stadtmauer der Altstadt mit Türmen und Toren (Grundriss 1:1)"), ("line", P["bau"], "Höhenlinie"), ("str", P["ziegel_h"], "Bundesstraße"), ("str", P["weg"], "Land-, Pass- und Ringstraße"), ("str", P["papier"], "Hauptstraße (vorläufig)"), ("bahn", P["kontur"], "Bahn, zweigleisig"), ("seil", P["kontur"], "Seilbahn"), ("np", P["gruen"], "Nationalparkgrenze"), ("stg", "#6b3fa0", "Grenze Stadtteil / Außengebiet"), ("tram", P["rot"], "Straßenbahn mit Haltestelle"), ("bus", "#c25e00", "Bus: Linie · Saison · Shuttle"), ("huette", P["rot"], "Hütte; ohne Namen: Unterstand an der Ringstraße; Höhenweg gestrichelt"), ("quelle", P["wasser"], "Quelle mit Rinnsal"), ("tuempel", P["wasser"], "Tümpel"), ("verbau", "#4a3f35", "Lawinen-Stützverbau"), ("galerie", P["kontur"], "Lawinengalerie; Lawinendamm braun")]
print("KLEINGAERTEN", KG_PARZELLEN, sum(x[2] for x in KG_PARZELLEN))
# ---- Vereinsheim des Kleingartenvereins Firbrook (Entwurf, Buch der kleinen Vereine): in der größten Kleingartenanlage in Gartenfeld (ca. 2,2 ha), nördlich der Mitte ----
w(f'<path d="{poly_d(rect(12946, 12950, 18, 10, 0.0))}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Vereinsheim Kleingartenverein Firbrook 18 x 10 m, Fachwerk wie die Lauben (Entwurf) -->')
txt(12946, 12938, "Vereinsheim", 7, P["schrift"])
# ---- Bootshaus des Ruderclubs Firwater (Entwurf, Buch der kleinen Vereine): Ostufer der Firwater westlich der Fischerwiek, auf Höhe des Ulfsrings ----
_bf = _dicht(np.asarray(FLUSS, float), 5.0); _bk = int(np.argmin(np.abs(_bf[:, 1] - 11290))); _bp = _bf[_bk]                       # am Ostufer, rund 100 m nördlich des Feldwegs über den Fluss
_bt = _bf[min(_bk + 3, len(_bf) - 1)] - _bf[max(_bk - 3, 0)]; _bt = _bt / np.hypot(*_bt)
_bn = np.array([-_bt[1], _bt[0]]); _bn = _bn if _bn[0] > 0 else -_bn             # Normale nach Osten
_bw = float(np.degrees(np.arctan2(_bt[1], _bt[0])))
_bc = _bp + _bn * (14 + 4 + 6)                                                   # Flussmitte + halbe Breite + Uferstreifen + halbe Tiefe
w(f'<path d="{poly_d(rect(_bc[0], _bc[1], 30, 12, np.radians(_bw)))}" fill="#b5442e" stroke="{P["kontur"]}" stroke-width="1"/><!-- Bootshaus Ruderclub Firwater 30 x 12 m (Entwurf), Holzhaus rot gestrichen, Bootshalle mit zwei Toren zum Steg, Vereinsraum mit Veranda -->')
_bs0 = _bp + _bn * 14; _bs1 = _bs0 - _bn * 6
_bs2 = _bs1 + _bt * 10; _bs3 = _bs1 - _bt * 10
w(f'<path d="M{_bs2[0]:.1f},{_bs2[1]:.1f} L{_bs3[0]:.1f},{_bs3[1]:.1f}" stroke="#8a6a44" stroke-width="2.5"/><!-- Steg Ruderclub Firwater ca. 20 m (Entwurf) -->')
txt(_bc[0] + 25, _bc[1] - 18, "Bootshaus Ruderclub", 11, P["schrift"], anchor="start")
print("BOOTSHAUS", round(_bc[0]), round(_bc[1]))
# ---- Sportplätze der Dörfer (bestätigt 10.12.2026): je ein Platz mit Vereinsheim (Umkleiden und Gaststätte) am Dorfrand; Glenhaven Rasen, Neelville rote Erde ----
SPORTPLAETZE = {}
def _sportplatz(nm, cx, cy, rot, feld_l, feld_b, belag, f_belag, heim_c, heim_rot, zuf):
    _an = rect(cx, cy, feld_l + 10, feld_b + 10, rot)
    w(f'<path d="{poly_d(_an)}" fill="{P["hgruen"]}" fill-opacity="0.9" stroke="{P["kontur"]}" stroke-width="0.8" stroke-dasharray="4 3"/><!-- Sportplatz {nm}, Anlage ca. {feld_l + 10} x {feld_b + 10} m (Entwurf) -->')
    _fd = rect(cx, cy, feld_l, feld_b, rot)
    w(f'<path d="{poly_d(_fd)}" fill="{f_belag}" fill-opacity="0.9" stroke="{P["papier"]}" stroke-width="1"/><!-- Sportplatz {nm}, Spielfeld {feld_l} x {feld_b} m, {belag} (Entwurf) -->')
    c, s = math.cos(rot), math.sin(rot)
    _m0 = (cx - s * feld_b / 2, cy + c * feld_b / 2); _m1 = (cx + s * feld_b / 2, cy - c * feld_b / 2)
    w(f'<line x1="{_m0[0]:.1f}" y1="{_m0[1]:.1f}" x2="{_m1[0]:.1f}" y2="{_m1[1]:.1f}" stroke="{P["papier"]}" stroke-width="0.8"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="9.15" fill="none" stroke="{P["papier"]}" stroke-width="0.8"/><!-- Sportplatz {nm}, Mittellinie und Anstoßkreis (Entwurf) -->')
    _h = rect(heim_c[0], heim_c[1], 30, 14, heim_rot)
    w(f'<path d="{poly_d(_h)}" fill="{P["bau"]}" stroke="{P["kontur"]}" stroke-width="0.8"/><!-- Vereinsheim {nm} 30 x 14 m: Umkleiden für Heim und Gäste, Schiedsrichterraum, Gaststätte mit Terrasse zum Platz (Entwurf) -->')
    _z = np.asarray(zuf, float)
    w(f'<path d="{poly_d(_z, False)}" fill="none" stroke="{P["kontur"]}" stroke-width="5" stroke-linecap="round"/><path d="{poly_d(_z, False)}" fill="none" stroke="{P["weg"]}" stroke-width="3.5" stroke-linecap="round"/><!-- Zufahrt Sportplatz {nm}, ca. {round(float(np.sum(np.hypot(*np.diff(_z, axis=0).T))))} m (Entwurf) -->')
    txt(cx, cy - feld_b / 2 - 10, "Sportplatz", 9, P["schrift"])
    SPORTPLAETZE[nm] = dict(mitte=[round(cx), round(cy)], hoehe=round(float(hs[int(cy / G), int(cx / G)])), heim=[round(heim_c[0]), round(heim_c[1])])
# Glenhaven: Wiese nordöstlich des Dorfs, jenseits des Waldgürtels, nördlich der Blandovikastraße Richtung Pilgrims Pass; Platz längs West-Ost, Vereinsheim zur Straße
_sportplatz("SG Glenhaven-Candlewick", 17764, 9885, 0.0, 105, 68, "Rasen", P["gruen"], (17764, 9945), 0.0,
            [(17764, 9975), (17764, 9952)])
# Neelville: Wiese nordwestlich des Dorfs am Ende der Rabengasse, Platz längs West-Ost, rote Erde (Tenne)
_sportplatz("SV Neelville", 12965, 22255, 0.0, 100, 64, "rote Erde (Tenne)", "#b0553a", (13035, 22255), math.pi / 2,
            [(13033, 22346), (13035, 22270)])
for _x, _y, _nr, _str in ((17764, 9947, "35", "Blandovikastraße"), (13035, 22257, "24", "Rabengasse")):
    w(f'<text x="{_x}" y="{_y}" font-size="6" text-anchor="middle" fill="{P["papier"]}" font-family="sans-serif">{_nr}</text><!-- Hausnummer {_str} {_nr}, Vereinsheim -->')
print("SPORTPLAETZE", SPORTPLAETZE)
# Hütte von Steven Krapp: genau 10 x 10 m an der Passstraße West, im Bergwald, ohne Beschriftung (Entwurf)
_kpw = _dicht(np.asarray(PASS_W, float), 5.0)
_kidx = [i for i in range(len(_kpw) // 2, len(_kpw) - 2) if bergwald[int(_kpw[i][1] / G), int(_kpw[i][0] / G)] > 0.5]
_ki = _kidx[len(_kidx) // 3]
_kd = _kpw[_ki + 1] - _kpw[_ki - 1]; _kd = _kd / np.hypot(*_kd); _kn = np.array([-_kd[1], _kd[0]])
_kc = _kpw[_ki] + _kn * 13.0
_kq = np.array([_kc + 5 * _kd + 5 * _kn, _kc - 5 * _kd + 5 * _kn, _kc - 5 * _kd - 5 * _kn, _kc + 5 * _kd - 5 * _kn])
HUETTEN_STATS["Krapp"] = [round(float(_kc[0])), round(float(_kc[1]))]
print("KRAPP", HUETTEN_STATS["Krapp"])
w(f'<path d="{poly_d(_kq)}" fill="{P["kontur"]}" fill-opacity="0.85"/><!-- Hütte 10 x 10 m an der Passstraße West, im Bergwald (Entwurf) -->')
w(f'<g transform="translate(24500,1200)"><rect x="-200" y="-450" width="6600" height="{len(leg)*300+650}" fill="{P["papier"]}" fill-opacity="0.92" stroke="{P["kontur"]}" stroke-width="12"/>')
w(f'<text x="0" y="-130" font-family="Georgia, serif" font-size="200" font-weight="bold" fill="{P["schrift"]}">Legende · Stufen a–c · Stufe d (Grenzen)</text>')
for i, (k, c, t_) in enumerate(leg):
    yy = 120 + i * 300
    if k == "rect": w(f'<rect x="0" y="{yy-110}" width="420" height="220" fill="{c}" stroke="{P["kontur"]}" stroke-width="8"/>')
    elif k == "line": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="40"/>')
    elif k == "str": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{P["kontur"]}" stroke-width="90"/><line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="60"/>')
    elif k == "bahn": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="70"/><line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{P["papier"]}" stroke-width="30" stroke-dasharray="70 70"/>')
    elif k == "seil": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="20" stroke-dasharray="60 40"/><rect x="-30" y="{yy-30}" width="60" height="60" fill="{c}"/><rect x="390" y="{yy-30}" width="60" height="60" fill="{c}"/>')
    elif k == "wf": w(f'<g transform="translate(210,{yy})"><circle r="90" fill="{P["papier"]}" stroke="{c}" stroke-width="16"/><path d="M-40,-45 L-40,45 M0,-45 L0,45 M40,-45 L40,45" stroke="{c}" stroke-width="14"/></g>')
    elif k == "stg": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="40" stroke-dasharray="90 40 20 40"/>')
    elif k == "bus": w(f'<line x1="0" y1="{yy - 60}" x2="420" y2="{yy - 60}" stroke="{c}" stroke-width="24"/><line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="24" stroke-dasharray="70 35"/><line x1="0" y1="{yy + 60}" x2="420" y2="{yy + 60}" stroke="{c}" stroke-width="24" stroke-dasharray="15 20"/>')
    elif k == "tram": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="30"/><circle cx="210" cy="{yy}" r="55" fill="{P["papier"]}" stroke="{c}" stroke-width="18"/>')
    elif k == "huette": w(f'<path d="M60,{yy+90} L210,{yy-110} L360,{yy+90} Z" fill="{P["papier"]}" stroke="{c}" stroke-width="24"/>')
    elif k == "quelle": w(f'<line x1="210" y1="{yy}" x2="420" y2="{yy+60}" stroke="{c}" stroke-width="12"/><circle cx="210" cy="{yy}" r="70" fill="{P["papier"]}" stroke="{c}" stroke-width="16"/><circle cx="210" cy="{yy}" r="25" fill="{c}"/>')
    elif k == "verbau": w(f'<rect x="0" y="{yy-110}" width="420" height="220" fill="{c}" fill-opacity="0.35" stroke="{c}" stroke-width="12" stroke-dasharray="40 24"/>')
    elif k == "galerie": w(f'<line x1="0" y1="{yy-40}" x2="420" y2="{yy-40}" stroke="{c}" stroke-width="70"/><line x1="0" y1="{yy-40}" x2="420" y2="{yy-40}" stroke="{P["papier"]}" stroke-width="30"/><line x1="0" y1="{yy+70}" x2="420" y2="{yy+70}" stroke="#8a5a2b" stroke-width="50"/>')
    elif k == "ort": w(f'<path d="M210,{yy-110} L320,{yy} L210,{yy+110} L100,{yy} Z" fill="{c}" stroke="{P["papier"]}" stroke-width="20"/>')
    elif k == "tuempel": w(f'<ellipse cx="210" cy="{yy}" rx="110" ry="75" fill="{c}" fill-opacity="0.85"/>')
    elif k == "np": w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="60" stroke-opacity="0.55" stroke-dasharray="250 80"/>')
    else: w(f'<line x1="0" y1="{yy}" x2="420" y2="{yy}" stroke="{c}" stroke-width="20" stroke-dasharray="20 60"/>')
    w(f'<text x="560" y="{yy+55}" font-family="Georgia, serif" font-size="160" fill="{P["schrift"]}">{t_}</text>')
w('</g></svg>')
import os as _os
open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "Stadtplan.svg"), "w").write("\n".join(out))

stats = dict(kleinseen={k: round(area(p_)/1e4, 1) for k, p_ in KS.items()}, wasserfaelle=len(WASSERFAELLE), stadtgebiet=area(STADT)/1e6, grenzhoehe=L, dorf_ost=area(DORFO_G)/1e6, dorf_vorland=area(DORFV_G)/1e6,
             bebaut=area(CITY)/1e6, altstadt=area(ALTSTADT)/1e6, mauer=perimeter(ALTSTADT)/1000,
             talsee=area(TALSEE)/1e6, bergsee=area(BERGSEE)/1e6, rennstrecke=area(RENN)/1e6,
             fluss_km=np.sum(np.hypot(*np.diff(FLUSS, axis=0).T))/1000, kanal_km=np.sum(np.hypot(*np.diff(KANAL, axis=0).T))/1000,
             dorf_ost_bebaut=area(DORF_O)/1e6, dorf_v_bebaut=area(DORF_V)/1e6,
             gipfel=[round(float(hs[int(py/G), int(px/G)])) for px, py, _ in peaks],
             talboden_stadt=float(np.median(hs[poly_mask(CITY)])), altstadt_h=float(np.median(hs[poly_mask(ALTSTADT)])),
             burg_h=float(hs[int(BURG[1]/G), int(BURG[0]/G)]))
stats['verkehr'] = VERKEHR_STATS
print(json.dumps(stats, indent=1, default=float))

# Prüfung Stufe c Hauptplatz
from matplotlib.path import Path as _P
def _dseg(p, L):
    a, b = L[:-1], L[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
    return np.min(np.hypot(*(a + ab * t[:, None] - p).T))
_alt = _P(ALTSTADT)
pr = dict(platz_m2=area(PLATZ), kath_m2=area(KATH), rath_m2=area(RATH),
          kanal_min_platz=min(_dseg(p, KANAL) for p in PLATZ), kanal_min_kath=min(_dseg(p, KANAL) for p in KATH),
          kanal_min_rath=min(_dseg(p, KANAL) for p in RATH), kanal_ecke_so=_dseg(np.array([X0, YC + PL_B]), KANAL), kanal_min_tram=min(_dseg(p, KANAL) for p in TRAM),
          in_altstadt=bool(all(_alt.contains_point(p) for p in np.r_[PLATZ, KATH, RATH])),
          ring_min=min(_dseg(p, HAUPT["Rhiannonring"]) for p in np.r_[PLATZ, KATH, RATH]),
          hoehe=[float(hs[int(p[1]/G), int(p[0]/G)]) for p in np.r_[PLATZ[::10], KATH]])
pr.update(gassen=len(GASSEN), gassen_km=sum(length(g) for g, _ in GASSEN)/1000, haupt_km=sum(length(h_) for h_ in ALT_HAUPT.values())/1000,
          ufer_km=length(UFER)/1000 if len(UFER) > 2 else 0, kleinplaetze=[round(area(k)) for k in KLEINPLAETZE], platz_abstaende=PLATZ_ABST, bruecken=len(BRUECKEN), stege=len(STEGE), tore=len(TORE),
          bloecke_mittel_m2=area(ALTSTADT)/max(1, len(_pts)))
print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in pr.items() if k != 'hoehe'}, ensure_ascii=False))
print(json.dumps({k: (round(float(v), 2) if not isinstance(v, list) else v) for k, v in SUED_STATS.items()}))
print(json.dumps({k: (round(float(v), 2) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in WEST_STATS.items()}, ensure_ascii=False))
print(json.dumps({k: (round(float(v), 2) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in NW_STATS.items()}, ensure_ascii=False))
print(json.dumps({k: (round(float(v), 2) if isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool) else v) for k, v in N_STATS.items()}, ensure_ascii=False))
print(json.dumps({k: (round(float(v), 2) if isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool) else v) for k, v in O_STATS.items()}, ensure_ascii=False))
print(json.dumps({k: (round(float(v), 2) if isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool) else v) for k, v in RING_STATS.items()}, ensure_ascii=False))

# ---------------------------------------------------------------- Gesteinskarte — eigene Datei Gesteinskarte.svg, der Stadtplan bleibt unverändert
# Gebirge nach dem Vorbild der Front Ranges um Banff: untere Kalkbank, weiches dunkles Schieferband, obere Kalkbank; Schichten nach Westen ansteigend.
# Tal und Vorland: Lockergestein über dem Kalk (Talschotter, Auenablagerungen, Seeton, Schuttkegel, Moränen).
_GW = _GH = 24000                                                     # Blattgröße (W und H werden weiter oben überschrieben)
_grng = np.random.default_rng(7001)
def _gnoise(sigma_m, amp):
    n = ndimage.gaussian_filter(_grng.standard_normal(hs.shape), sigma_m / G)
    return n / n.std() * amp
GQ = floor | (vorland & (hs < 1150))                                   # Lockergestein: Talboden und Vorland
_u = -(X - 12000)                                                     # Schichten steigen nach Westen an
G_ZB = 1720 + 0.03 * _u + _gnoise(1500, 70)                          # Unterkante des Schieferbands
G_TH = 480 + _gnoise(1200, 50)                                        # Mächtigkeit des Schieferbands
_fels = ~GQ
G_KALK_U = _fels & (hs < G_ZB)
G_SCHIEFER = _fels & (hs >= G_ZB) & (hs < G_ZB + G_TH)
G_KALK_O = _fels & (hs >= G_ZB + G_TH)
_lakes = lake_t | lake_b
for _k, _v in KS.items(): _lakes |= poly_mask(_v)
_rest = GQ & ~_lakes
G_SEETON = _rest & ndimage.binary_dilation(lake_t, iterations=7); _rest &= ~G_SEETON
G_AUE = _rest & ndimage.binary_dilation(rasterize_line(FLUSS, 30), iterations=6); _rest &= ~G_AUE
# Schuttkegel: wo ein Bach aus dem Hang in den Talboden tritt
G_KEGEL_PKT = []
for _b in BAECHE:
    for (_x, _y) in _b:
        _i, _j = int(np.clip(_y, 0, _GH - 1) / G), int(np.clip(_x, 0, _GW - 1) / G)
        if GQ[_i, _j]:
            G_KEGEL_PKT.append((float(_x), float(_y))); break
G_KEGEL = np.zeros_like(GQ)
for _x, _y in G_KEGEL_PKT: G_KEGEL |= np.hypot(X - _x, Y - _y) < 450
G_KEGEL &= _rest; _rest &= ~G_KEGEL
_dq = ndimage.distance_transform_edt(GQ) * G                          # Abstand zum Hang
G_MORAENE = _rest & ((_dq < 450) | (vorland & ~floor)); _rest &= ~G_MORAENE
G_SCHOTTER = _rest
G_KLASSEN = [("Untere Kalkbank (Kalk und Dolomit, graue Wände)", G_KALK_U, "#9db6cf"),
             ("Schieferband (dunkler, kalkhaltiger Schiefer)", G_SCHIEFER, "#77707f"),
             ("Obere Kalkbank (Kalk und Dolomit, Grate und Gipfel)", G_KALK_O, "#c6d5e4"),
             ("Moränen", G_MORAENE, "#d8c38c"),
             ("Schuttkegel der Bäche", G_KEGEL, "#e2b483"),
             ("Talschotter (Kies, Sand, Schotter)", G_SCHOTTER, "#f1e7a6"),
             ("Auenablagerungen (Flusskies, Auelehm)", G_AUE, "#e6cf6e"),
             ("Seeton", G_SEETON, "#bcd2b4")]
_A = G * G / 1e6
_tal = (floor & ~vorland) | lake_t; _vl = vorland & (hs < 1150) & ~_tal; _geb = ~(_tal | _vl)
GESTEIN_STATS = {}
for _n, _m, _c in G_KLASSEN:
    GESTEIN_STATS[_n] = dict(gesamt=round(_m.sum() * _A, 1), tal=round((_m & _tal).sum() * _A, 1), vorland=round((_m & _vl).sum() * _A, 1),
                             gebirge=round((_m & _geb).sum() * _A, 1), stadtgebiet=round((_m & m_stadt).sum() * _A, 1))
GESTEIN_STATS["Gewässer"] = round(_lakes.sum() * _A, 1)
GESTEIN_STATS["Schieferband Höhe"] = [int(np.percentile(hs[G_SCHIEFER], q)) for q in (5, 50, 95)]
GESTEIN_STATS["Schuttkegel"] = len(G_KEGEL_PKT)
GESTEIN_STATS["unter Eis"] = {_n.split(" (")[0]: round((_m & (ice_field >= 2650)).sum() * _A, 1) for _n, _m, _c in G_KLASSEN[:3]}

def _gfill(mask, fill, extra=""):
    fig = plt.figure(); cs = plt.contourf(xs, ys, ndimage.gaussian_filter(mask.astype(float), 0.8), [0.5, 9]); plt.close(fig)
    d = []
    for pth in cs.get_paths():
        for poly in pth.to_polygons():
            if len(poly) < 3: continue
            d.append("M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in poly) + " Z")
    return f'<path d="{" ".join(d)}" fill="{fill}" fill-rule="evenodd" {extra}/>'
_g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{_GW}" height="{_GH}" viewBox="0 0 {_GW} {_GH}">',
      '<!-- Gesteinskarte · Maßstab 1 : 1, 1 Einheit = 1 m, Blatt 24 x 24 km wie der Stadtplan; erzeugt vom selben Skript -->',
      f'<rect width="{_GW}" height="{_GH}" fill="#f4f1ea"/>']
for _n, _m, _c in G_KLASSEN: _g.append(_gfill(_m, _c))
_g.append(_gfill(ice_field >= 2650, "#ffffff", 'fill-opacity="0.55" stroke="#2f6b9e" stroke-width="6" stroke-opacity="0.5"'))
fig = plt.figure(); _cs = plt.contour(xs, ys, hs, np.arange(1000, 3000, 200)); plt.close(fig)
_d = []
for _seg_list in _cs.allsegs:
    for _s in _seg_list:
        if len(_s) > 2: _d.append("M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in _s[::2]))
_g.append(f'<path d="{" ".join(_d)}" fill="none" stroke="#2a2622" stroke-width="5" stroke-opacity="0.35"/>')
_g.append(_gfill(_lakes, "#2f6b9e"))
_g.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in FLUSS)}" fill="none" stroke="#2f6b9e" stroke-width="40"/>')
for _ln, _wd in ((KANAL, 16), (GEBIRGSFLUSS, 20)): _g.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in _ln)}" fill="none" stroke="#2f6b9e" stroke-width="{_wd}"/>')
for _b in BAECHE: _g.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in _b)}" fill="none" stroke="#2f6b9e" stroke-width="14"/>')
for _r in RINNSALE: _g.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in _r)}" fill="none" stroke="#2f6b9e" stroke-width="8"/>')
for _x, _y in QUELLEN: _g.append(f'<circle cx="{_x:.0f}" cy="{_y:.0f}" r="60" fill="#f4f1ea" stroke="#2f6b9e" stroke-width="16"/><circle cx="{_x:.0f}" cy="{_y:.0f}" r="22" fill="#2f6b9e"/>')
_g.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in CITY)} Z" fill="none" stroke="#2a2622" stroke-width="18" stroke-dasharray="80 40"/>')
_g.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in STADT)} Z" fill="none" stroke="#8a1216" stroke-width="22" stroke-dasharray="200 80"/>')
_g.append('<g font-family="Georgia, serif" fill="#1a1a1a"><rect x="300" y="300" width="6900" height="5000" fill="#f4f1ea" fill-opacity="0.92" stroke="#2a2622" stroke-width="8"/>')
_g.append('<text x="500" y="700" font-size="320">Gesteinskarte</text>')
for _k, (_n, _m, _c) in enumerate(G_KLASSEN + [("Firn und Gletscher (über dem Fels)", None, "#ffffff"), ("Gewässer", None, "#2f6b9e")]):
    _yy = 1000 + _k * 300
    _g.append(f'<rect x="500" y="{_yy}" width="420" height="220" fill="{_c}" stroke="#2a2622" stroke-width="6"/><text x="1050" y="{_yy+170}" font-size="170">{_n}</text>')
_g.append(f'<line x1="500" y1="{1000+10*300+110}" x2="920" y2="{1000+10*300+110}" stroke="#2a2622" stroke-width="18" stroke-dasharray="80 40"/><text x="1050" y="{1000+10*300+170}" font-size="170">bebaute Stadt</text>')
_g.append(f'<line x1="500" y1="{1000+11*300+110}" x2="920" y2="{1000+11*300+110}" stroke="#8a1216" stroke-width="22" stroke-dasharray="200 80"/><text x="1050" y="{1000+11*300+170}" font-size="170">Stadtgebiet</text>')
_g.append(f'<circle cx="710" cy="{1000+12*300+110}" r="70" fill="#f4f1ea" stroke="#2f6b9e" stroke-width="16"/><circle cx="710" cy="{1000+12*300+110}" r="25" fill="#2f6b9e"/><text x="1050" y="{1000+12*300+170}" font-size="170">Quelle am Schieferband mit Rinnsal</text>')
_g.append('</g></svg>')
open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "Gesteinskarte.svg"), "w").write("\n".join(_g))
print(json.dumps(GESTEIN_STATS, ensure_ascii=False))

ALM_DIST = 1500.0                                                     # Pflegezone: beweidete Almen bis 1,5 km von den Straßen
# ---------------------------------------------------------------- Schutzgebietskarte — eigene Datei Schutzgebietskarte.svg, der Stadtplan bleibt unverändert
# Schutzgebiete nach deutschem Recht (BNatSchG): Nationalpark mit Zonen, Naturschutzgebiete, Landschaftsschutzgebiet, Natura 2000, Naturdenkmale.
_SG = globals()
_ohne = poly_mask(CITY) | poly_mask(DORF_O) | poly_mask(DORF_V) | poly_mask(RENN)
for _nm in ("WERTSTOFFHOF", "UMSPANNWERK", "HEIZKRAFTWERK", "WASSERWERK"):
    if _nm in _SG: _ohne |= poly_mask(_SG[_nm])
if "BETRIEB" in _SG:
    for _p in BETRIEB.values(): _ohne |= poly_mask(_p)
_ohne = ndimage.binary_dilation(_ohne, iterations=2)                 # Orte mit Umkreis von rund 100 m ausgenommen
_wasser = lake_t | lake_b
for _v in KS.values(): _wasser |= poly_mask(_v)
_tal = (floor & ~vorland) | lake_t; _vl = vorland & (hs < 1150) & ~_tal; _geb = ~(_tal | _vl)
S_NP = m_np & ~_ohne
_lab_np, _ = ndimage.label(S_NP); S_NP_INSEL = S_NP & (_lab_np != np.bincount(_lab_np.ravel())[1:].argmax() + 1)
S_NP &= ~S_NP_INSEL                                                   # Inseln im Tal (Burghügel) gehören nicht zum Nationalpark, sondern werden Naturschutzgebiet
# Nationalpark-Zonen: Erholungszone an Straßen, Seilbahnstationen und Bergsee; Pflegezone auf den beweideten Almen nahe den Straßen und am Rand zum Tal; Rest Kernzone
_str = np.zeros_like(S_NP)
for _l in (RING, PASS, PASS_N, PASS_S, PASS_W): _str |= rasterize_line(_l, 50)
_dstr = ndimage.distance_transform_edt(~_str) * G
_erh = _dstr <= 100
for _x, _y in (MITTE, BERG): _erh |= np.hypot(X - _x, Y - _y) < 300
_erh |= ndimage.binary_dilation(lake_b, iterations=3)
for _a, (_x, _y), _b, _t, _z in HUETTEN: _erh |= np.hypot(X - _x, Y - _y) <= 100            # Erholungsbereich um jede Hütte
S_NP_ERH = S_NP & _erh
_dnp = ndimage.distance_transform_edt(S_NP) * G                     # Abstand zum Rand des Nationalparks
S_NP_PFL = S_NP & ~S_NP_ERH & (((almen > 0) & (_dstr <= ALM_DIST)) | (_dnp <= 250))
S_NP_KERN = S_NP & ~S_NP_ERH & ~S_NP_PFL
# Naturschutzgebiete außerhalb des Nationalparks
_aussen = ~S_NP & ~_ohne
_aue = ndimage.binary_dilation(rasterize_line(FLUSS, 30), iterations=6)
S_NSG_SEE = _aussen & ndimage.binary_dilation(lake_t, iterations=8)
S_NSG_AUE = _aussen & _aue & ~S_NSG_SEE
_weiher = np.zeros_like(S_NP)
for _k, _v in KS.items():
    if _k.startswith("Weiher"): _weiher |= poly_mask(_v)
S_NSG_WEIHER = _aussen & ndimage.binary_dilation(_weiher, iterations=5) & ~S_NSG_SEE & ~S_NSG_AUE
S_NSG_HANG = _aussen & (_geb | S_NP_INSEL) & ~S_NSG_SEE & ~S_NSG_AUE & ~S_NSG_WEIHER          # Bergwald und Kalkhänge am Talrand außerhalb des Nationalparks
S_NSG = S_NSG_SEE | S_NSG_AUE | S_NSG_WEIHER | S_NSG_HANG
S_LSG = _aussen & ~S_NSG
S_OHNE = _ohne
# Natura 2000 (über den nationalen Gebieten)
S_FFH = S_NP | S_NSG
S_SPA = S_NP | S_NSG_SEE | S_NSG_WEIHER | ((S_LSG | S_NSG) & _vl)
SCHUTZ_KLASSEN = [("Nationalpark, Kernzone", S_NP_KERN, "#3f6b35"), ("Nationalpark, Pflegezone", S_NP_PFL, "#7fa865"),
                  ("Nationalpark, Erholungszone", S_NP_ERH, "#c4d89a"), ("Naturschutzgebiet", S_NSG, "#c07a52"),
                  ("Landschaftsschutzgebiet", S_LSG, "#e9dfa8"), ("ohne Schutz (Orte mit Umkreis, Rennstrecke, Anlagen)", S_OHNE, "#d9d4c8")]
_A = G * G / 1e6
SCHUTZ_STATS = {}
for _n, _m, _c in SCHUTZ_KLASSEN + [("NSG See", S_NSG_SEE, ""), ("NSG Auen", S_NSG_AUE, ""), ("NSG Weiher", S_NSG_WEIHER, ""), ("NSG Hang", S_NSG_HANG, ""), ("NP-Insel", S_NP_INSEL, ""),
                                    ("FFH", S_FFH, ""), ("Vogelschutz", S_SPA, ""), ("Nationalpark", S_NP, "")]:
    SCHUTZ_STATS[_n] = dict(gesamt=round(_m.sum() * _A, 1), tal=round((_m & _tal).sum() * _A, 1), vorland=round((_m & _vl).sum() * _A, 1), gebirge=round((_m & _geb).sum() * _A, 1))
SCHUTZ_STATS["Kernzone Anteil"] = round(S_NP_KERN.sum() / S_NP.sum() * 100, 1)
SCHUTZ_STATS["Zonen"] = dict(tal=round(_tal.sum() * _A, 1), vorland=round(_vl.sum() * _A, 1), gebirge=round(_geb.sum() * _A, 1))
SCHUTZ_STATS["Summe Klassen"] = round(sum(_m.sum() for _, _m, _ in SCHUTZ_KLASSEN) * _A, 1)
def _sfill(mask, fill, extra=""):
    return _gfill(mask, fill, extra)
def _umr(mask, stroke, w, dash):
    fig = plt.figure(); cs = plt.contour(xs, ys, ndimage.gaussian_filter(mask.astype(float), 0.8), [0.5]); plt.close(fig)
    d = ["M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in s[::2]) for s in cs.allsegs[0] if len(s) > 4]
    return f'<path d="{" ".join(d)}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
_s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{_GW}" height="{_GH}" viewBox="0 0 {_GW} {_GH}">',
      '<!-- Schutzgebietskarte · Maßstab 1 : 1, 1 Einheit = 1 m, Blatt 24 x 24 km wie der Stadtplan; erzeugt vom selben Skript; Recht: Bundesnaturschutzgesetz -->',
      f'<rect width="{_GW}" height="{_GH}" fill="#f4f1ea"/>']
for _n, _m, _c in SCHUTZ_KLASSEN: _s.append(_sfill(_m, _c))
_s.append(_sfill(ice_field >= 2650, "#ffffff", 'fill-opacity="0.45"'))
_s.append(_d and f'<path d="{" ".join(_d)}" fill="none" stroke="#2a2622" stroke-width="5" stroke-opacity="0.3"/>')
_s.append(_sfill(_wasser, "#2f6b9e"))
_s.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in FLUSS)}" fill="none" stroke="#2f6b9e" stroke-width="40"/>')
for _ln, _wd in ((KANAL, 16), (GEBIRGSFLUSS, 20)): _s.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in _ln)}" fill="none" stroke="#2f6b9e" stroke-width="{_wd}"/>')
for _b in BAECHE: _s.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in _b)}" fill="none" stroke="#2f6b9e" stroke-width="14"/>')
_s.append(_umr(S_NP, "#1f3d1a", 60, "300 90"))                                      # Grenze des Nationalparks
_s.append(_umr(S_SPA, "#6b3fa0", 30, "60 60"))                                      # Vogelschutzgebiet (Natura 2000)
for _x, _y, _dz in WASSERFAELLE:
    _s.append(f'<g transform="translate({_x:.0f},{_y:.0f})"><circle r="90" fill="#f4f1ea" stroke="#8a1216" stroke-width="16"/><text y="45" font-family="Georgia, serif" font-size="120" text-anchor="middle" fill="#8a1216">N</text></g><!-- Naturdenkmal: Wasserfall, ca. {_dz:.0f} m Fall auf 100 m -->')
_s.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in STADT)} Z" fill="none" stroke="#8a1216" stroke-width="22" stroke-dasharray="200 80"/>')
_s.append('<g font-family="Georgia, serif" fill="#1a1a1a"><rect x="300" y="300" width="7600" height="4100" fill="#f4f1ea" fill-opacity="0.92" stroke="#2a2622" stroke-width="8"/>')
_s.append('<text x="500" y="700" font-size="320">Schutzgebietskarte</text>')
for _k, (_n, _m, _c) in enumerate(SCHUTZ_KLASSEN):
    _yy = 1000 + _k * 300
    _s.append(f'<rect x="500" y="{_yy}" width="420" height="220" fill="{_c}" stroke="#2a2622" stroke-width="6"/><text x="1050" y="{_yy+170}" font-size="170">{_n}</text>')
for _k, (_t, _st, _w, _da) in enumerate((("Grenze des Nationalparks", "#1f3d1a", 60, "300 90"), ("Vogelschutzgebiet (Natura 2000); FFH-Gebiet = Nationalpark und Naturschutzgebiete", "#6b3fa0", 30, "60 60"), ("Stadtgebiet", "#8a1216", 22, "200 80"))):
    _yy = 1000 + (6 + _k) * 300 + 110
    _s.append(f'<line x1="500" y1="{_yy}" x2="920" y2="{_yy}" stroke="{_st}" stroke-width="{_w}" stroke-dasharray="{_da}"/><text x="1050" y="{_yy+60}" font-size="170">{_t}</text>')
_yy = 1000 + 9 * 300 + 110
_s.append(f'<circle cx="710" cy="{_yy}" r="90" fill="#f4f1ea" stroke="#8a1216" stroke-width="16"/><text x="710" y="{_yy+45}" font-size="120" text-anchor="middle" fill="#8a1216">N</text><text x="1050" y="{_yy+60}" font-size="170">Naturdenkmal (Wasserfall)</text>')
_s.append('</g></svg>')
open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "Schutzgebietskarte.svg"), "w").write("\n".join(_s))
print("SCHUTZ", json.dumps(SCHUTZ_STATS, ensure_ascii=False))

# ---------------------------------------------------------------- Messblock (Natur- und Klimaband, Kapitel 4) — ändert keine Karte
# Jede Zelle des Höhenrasters zählt genau einmal, in der Klasse, die die Karte zuoberst zeigt; Randzellen halb, Eckzellen ein Viertel.
_MW = np.ones(hs.shape); _MW[0, :] *= 0.5; _MW[-1, :] *= 0.5; _MW[:, 0] *= 0.5; _MW[:, -1] *= 0.5
_MA = G * G / 1e6
def _fl(m): return float((_MW * m).sum() * _MA)
# Zonen mit Randstücken unter 0,25 km² zur umschließenden Zone
_Z = np.where(((floor & ~vorland) | lake_t), 0, np.where(vorland & (hs < 1150), 1, 2))
_ZN = ("Tal", "Vorland", "Gebirge"); _rand_st = {n: [] for n in _ZN}
for _k in range(3):
    _lab, _n = ndimage.label(_Z == _k)
    for _c in range(1, _n + 1):
        _m = _lab == _c; _a = _fl(_m)
        if _a < 0.25:
            _nb = _Z[ndimage.binary_dilation(_m) & ~_m]
            if len(_nb):
                _neu = int(np.bincount(_nb, minlength=3).argmax()); _Z[_m] = _neu; _rand_st[_ZN[_k]].append((round(_a, 3), _ZN[_neu]))
ZONEN = {n: _Z == k for k, n in enumerate(_ZN)}
# Klassen in der Reihenfolge der Karte
_sied = poly_mask(CITY) | poly_mask(DORF_O) | poly_mask(DORF_V) | poly_mask(RENN)
for _p in [WERTSTOFFHOF, UMSPANNWERK, HEIZKRAFTWERK, WASSERWERK, FORSTHAUS, GEWERBEGEBIET] + list(BETRIEB.values()): _sied |= poly_mask(_p)
_steh = lake_t | lake_b
for _v in KS.values(): _steh |= poly_mask(_v)
_KL = [("Siedlung", _sied), ("stehende Gewässer", _steh), ("Talwald und Gehölze", talwald >= 0.95), ("Felder", m_felder),
       ("Firn und Gletscher", ice_field >= 2650), ("Fels und Geröll", _FELSFELD >= 2300), ("Bergwald", bergwald > 0.5),
       ("Almen und Matten", almen > 0.5), ("Wiesen, Weiden und Brachen", np.ones_like(hs, bool))]
_frei = np.ones_like(hs, bool); KLASSE = {}
for _n, _m in _KL: KLASSE[_n] = _m & _frei; _frei &= ~_m
ZAHLEN = dict(blatt_km2=round(_fl(np.ones_like(hs, bool)), 3), randstuecke=_rand_st)
ZAHLEN["zonen"] = {}
_neig = _hneig * 100
for _n, _m in ZONEN.items():
    _i = np.unravel_index(np.argmax(np.where(_m, hs, -1e9)), hs.shape); _j = np.unravel_index(np.argmin(np.where(_m, hs, 1e9)), hs.shape)
    ZAHLEN["zonen"][_n] = dict(km2=round(_fl(_m), 2), anteil=round(_fl(_m) / 576 * 100, 1), median=round(float(np.median(hs[_m]))), mittel=round(float(hs[_m].mean())),
        max=[round(float(hs[_i])), round(_i[1] * G / 1000, 2), round(_i[0] * G / 1000, 2)], min=[round(float(hs[_j])), round(_j[1] * G / 1000, 2), round(_j[0] * G / 1000, 2)],
        hang_median=round(float(np.median(_neig[_m]))), steiler30=round(_fl(_m & (_neig > 30)) / _fl(_m) * 100, 1))
_g = ZONEN["Gebirge"]
ZAHLEN["gebirge_stufen"] = {_s: dict(km2=round(_fl(_g & _mm), 2), median=round(float(np.median(hs[_g & _mm]))))
                            for _s, _mm in (("unter 1950", hs < 1950), ("1950-2300", (hs >= 1950) & (hs < 2300)), ("ueber 2300", hs >= 2300))}
ZAHLEN["gipfel"] = []
for _px, _py, _ in peaks:
    _m = np.hypot(X - _px, Y - _py) < 700; _i = np.unravel_index(np.argmax(np.where(_m, hs, -1)), hs.shape)
    ZAHLEN["gipfel"].append(dict(punkt=round(float(hs[int(_py / G), int(_px / G)])), hoechst=round(float(hs[_i])), x=round(_i[1] * G / 1000, 2), y=round(_i[0] * G / 1000, 2)))
ZAHLEN["flaeche"] = {_k: {_n: round(_fl(_m & ZONEN[_n]), 2) for _n in _ZN} | dict(gesamt=round(_fl(_m), 2)) for _k, _m in KLASSE.items()}
ZAHLEN["summe_klassen"] = round(sum(_fl(_m) for _m in KLASSE.values()), 3)
# Wald
_wald = KLASSE["Talwald und Gehölze"] | KLASSE["Bergwald"]
ZAHLEN["wald"] = {_n: dict(km2=round(_fl(_wald & ZONEN[_n]), 2), anteil=round(_fl(_wald & ZONEN[_n]) / _fl(ZONEN[_n]) * 100, 1)) for _n in _ZN}
ZAHLEN["wald"]["auwald_km2"] = {_n: round(_fl(_wald & G_AUE & ZONEN[_n]), 2) for _n in _ZN}
ZAHLEN["wald"]["bergwald_stufen"] = {_s: round(_fl(KLASSE["Bergwald"] & _mm), 2) for _s, _mm in (("unter 1500", hs < 1500), ("1500-1800", (hs >= 1500) & (hs < 1800)), ("ab 1800", hs >= 1800))}
ZAHLEN["wald"]["bergwald_hoehe"] = [int(np.percentile(hs[KLASSE["Bergwald"]], q)) for q in (5, 50, 95)]
ZAHLEN["wald"]["waldgrenze_median"] = round(float(np.median(hs[KLASSE["Bergwald"] & ndimage.binary_dilation(KLASSE["Almen und Matten"])])))
ZAHLEN["wald"]["gehoelze_vorland_km2"] = round(_fl(KLASSE["Talwald und Gehölze"] & ZONEN["Vorland"]), 2)
# Linien je Zone
def _lz(line):
    d_ = _dicht(np.asarray(line, float), 5.0); out = {n: 0.0 for n in _ZN}
    for _a, _b in zip(d_[:-1], d_[1:]):
        _q = (_a + _b) / 2; _i, _j = int(np.clip(round(_q[1] / G), 0, ny - 1)), int(np.clip(round(_q[0] / G), 0, nx - 1))
        out[_ZN[_Z[_i, _j]]] += float(np.hypot(*(_b - _a)))
    return {k: round(v / 1000, 2) for k, v in out.items()} | dict(gesamt=round(sum(out.values()) / 1000, 2))
ZAHLEN["linien"] = {"Fluss": _lz(FLUSS), "Kanal": _lz(KANAL), "Gebirgsfluss": _lz(GEBIRGSFLUSS), "Bäche": _lz(np.concatenate(BAECHE)) if False else None,
                    "Rinnsale": None, "Ringstraße": _lz(RING), "Passstraße Ost": _lz(PASS), "Passstraße West": _lz(PASS_W), "Passstraße Nord": _lz(PASS_N),
                    "Passstraße Süd": _lz(PASS_S), "Bundesstraße": _lz(BUNDESSTR), "Bahn": _lz(BAHN), "Bahnschleife": _lz(BAHN_SCHLEIFE), "Höhenweg": _lz(HOEHENWEG), "Seilbahn": _lz(SEILBAHN)}
def _lzs(lines):
    t = {n: 0.0 for n in _ZN + ("gesamt",)}
    for l_ in lines:
        for k, v in _lz(l_).items(): t[k] += v
    return {k: round(v, 2) for k, v in t.items()}
ZAHLEN["linien"]["Bäche"] = _lzs(BAECHE); ZAHLEN["linien"]["Rinnsale"] = _lzs(RINNSALE)
# Wasser
ZAHLEN["wasser"] = dict(seen={"See": round(area(TALSEE) / 1e6, 3), "Bergsee": round(area(BERGSEE) / 1e6, 3)} | {k: round(area(v) / 1e6, 4) for k, v in KS.items()},
    seen_zone={_n: round(_fl(KLASSE["stehende Gewässer"] & ZONEN[_n]), 2) for _n in _ZN},
    baeche=len(BAECHE), wasserfaelle=len(WASSERFAELLE), wasserfaelle_zone={_n: sum(1 for x_, y_, _ in WASSERFAELLE if _Z[int(round(y_ / G)), int(round(x_ / G))] == k) for k, _n in enumerate(_ZN)},
    wasserfall_fall=[round(min(d for _, _, d in WASSERFAELLE)), round(max(d for _, _, d in WASSERFAELLE))],
    quellen=len(QUELLEN), quell_ende=QUELL_STATS["ende"], quellen_hoehe=[min(QUELL_STATS["hoehe"]), int(np.median(QUELL_STATS["hoehe"])), max(QUELL_STATS["hoehe"])],
    tuempel=len(TUEMPEL), tuempel_d=QUELL_STATS["tuempel_d"], tuempel_wasser_m2=round(sum(math.pi * (d / 2) * (d / 2 * 0.7) for _, d in TUEMPEL)),
    auen_km2={_n: round(_fl(G_AUE & ZONEN[_n]), 2) for _n in _ZN})
# Gestein und Schutz je Zone (gewichtet)
ZAHLEN["gestein"] = {_n.split(" (")[0]: {_z: round(_fl(_m & ZONEN[_z]), 2) for _z in _ZN} | dict(gesamt=round(_fl(_m), 2)) for _n, _m, _c in G_KLASSEN}
ZAHLEN["gestein"]["Gewässer"] = round(_fl(_lakes), 2)
ZAHLEN["gestein"]["Schieferband_hoehe"] = GESTEIN_STATS["Schieferband Höhe"]
ZAHLEN["schutz"] = {_n: {_z: round(_fl(_m & ZONEN[_z]), 2) for _z in _ZN} | dict(gesamt=round(_fl(_m), 2)) for _n, _m in
                    [(k, m) for k, m, _ in SCHUTZ_KLASSEN] + [("NSG Auen", S_NSG_AUE), ("NSG Hang", S_NSG_HANG), ("NSG Weiher", S_NSG_WEIHER), ("NSG See", S_NSG_SEE), ("FFH", S_FFH), ("Vogelschutz", S_SPA), ("Nationalpark", S_NP)]}
ZAHLEN["schutz_summe"] = round(sum(_fl(_m) for _, _m, _ in SCHUTZ_KLASSEN), 3)
# Siedlung und Besonderheiten
ZAHLEN["siedlung"] = dict(bebaute_stadt=round(_fl(poly_mask(CITY)), 2), dorf_kessel=round(_fl(poly_mask(DORF_O)), 3), dorf_vorland=round(_fl(poly_mask(DORF_V)), 3),
    rennstrecke=round(_fl(poly_mask(RENN)), 2), anlagen=round(_fl(_sied & ~(poly_mask(CITY) | poly_mask(DORF_O) | poly_mask(DORF_V) | poly_mask(RENN))), 3),
    stadtgebiet=round(area(STADT) / 1e6, 2))
ZAHLEN["huetten"] = {k: len(v) for k, v in HUETTEN_STATS.items() if isinstance(v, list) and not k.startswith(("Teehaus Abstand", "Kat I Abstand"))}
ZAHLEN["huetten_zone"] = {_n: sum(1 for h in HUETTEN if _Z[int(round(h[1][1] / G)), int(round(h[1][0] / G))] == k) for k, _n in enumerate(_ZN)}
print("ZAHLEN", json.dumps(ZAHLEN, ensure_ascii=False))
# ---- Sonne: Lage ca. 47,4° N, 11° O (Mitteleuropäische Zeit); Sonnenstunden mit dem Horizont aus der Karte ----
BREITE, LAENGE = 47.4, 11.0
def _horizont(px, py, h0):
    az = np.arange(0, 360, 1.0); out = np.zeros(len(az))
    for k, a in enumerate(az):
        ar = math.radians(a); best = -90.0
        for r in np.arange(100, 20000, 50.0):
            x, y = px + r * math.sin(ar), py - r * math.cos(ar)       # Azimut ab Norden im Uhrzeigersinn, y nach Süden
            if not (0 <= x <= 24000 and 0 <= y <= 24000): break
            best = max(best, math.degrees(math.atan2(float(hs[int(round(y / G)), int(round(x / G))]) - h0, r)))
        out[k] = best
    return out
def _sonne(px, py, tag):
    h0 = float(hs[int(round(py / G)), int(round(px / G))]) + 2.0; hor = _horizont(px, py, h0)
    g = 2 * math.pi / 365 * (tag - 1)
    dek = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    zgl = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    phi = math.radians(BREITE); sonne = frei = 0.0; erst = letzt = None
    for m in np.arange(0, 1440, 2.0):                                 # Minuten Ortszeit (wahre Sonnenzeit)
        ha = math.radians((m - 720) / 4)
        alt = math.degrees(math.asin(math.sin(phi) * math.sin(dek) + math.cos(phi) * math.cos(dek) * math.cos(ha)))
        if alt <= -0.833: continue
        frei += 2
        az = (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(phi) - math.tan(dek) * math.cos(phi))) + 180) % 360
        if alt > hor[int(round(az)) % 360]:
            sonne += 2; mez = m - zgl + (15 - LAENGE) * 4
            erst = mez if erst is None else erst; letzt = mez
    f = lambda t: None if t is None else f"{int(t // 60)}:{int(t % 60):02d}"
    return dict(sonne_h=round(sonne / 60, 1), tag_h=round(frei / 60, 1), erste=f(erst), letzte=f(letzt), horizont_sued=round(float(hor[180]), 1))
SONNE = {}
for _nm, (_x, _y) in (("Hauptplatz", (X0 - 30, YC)), ("Glenhaven", tuple(DORF_O.mean(0)))):
    SONNE[_nm] = {_t: _sonne(_x, _y, _d) for _t, _d in (("21. Dezember", 355), ("20. März", 79), ("21. Juni", 172))}
print("SONNE", json.dumps(SONNE, ensure_ascii=False))
# ---------------------------------------------------------------- Lawinenkarte — eigene Datei Lawinenkarte.svg, der Stadtplan bleibt sonst unverändert
_lv = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{_GW}" height="{_GH}" viewBox="0 0 {_GW} {_GH}">',
       f'<!-- Lawinenkarte · Maßstab 1 : 1, 1 Einheit = 1 m, Blatt 24 x 24 km wie der Stadtplan; erzeugt vom selben Skript; Pauschalgefälle {LAW_ALPHA:.0f}° -->',
       f'<rect width="{_GW}" height="{_GH}" fill="#f4f1ea"/>']
_lv.append(_gfill(_lwald, "#8fa87a", 'fill-opacity="0.5"'))
_lv.append(_gfill(L_SCHUTZWALD, "#3f6b35", 'fill-opacity="0.85"'))
_lv.append(_gfill(ice_field >= 2650, "#ffffff", 'fill-opacity="0.8" stroke="#2f6b9e" stroke-width="6" stroke-opacity="0.5"'))
_lv.append(_gfill(L_STURZ, "#f0b27a", 'fill-opacity="0.75"'))
_lv.append(_gfill(L_ANRISS, "#c0392b", 'fill-opacity="0.75"'))
_lv.append(_gfill(L_VERBAU, "#2a2622", 'fill-opacity="0.8"'))
_lv.append(f'<path d="{" ".join(_d)}" fill="none" stroke="#2a2622" stroke-width="5" stroke-opacity="0.3"/>')
_lv.append(_gfill(_lakes, "#2f6b9e"))
_lv.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in FLUSS)}" fill="none" stroke="#2f6b9e" stroke-width="40"/>')
for _ln in (CITY, DORF_O, DORF_V, RENN):
    _lv.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in _ln)} Z" fill="#c07a52" fill-opacity="0.35" stroke="#c07a52" stroke-width="12"/>')
for _ln, _wd, _c, _da in ((RING, 20, "#7a766a", "60 40"), (PASS_N, 24, "#7a766a", "60 40"), (PASS_S, 24, "#7a766a", "60 40"), (PASS, 30, "#2a2622", ""), (PASS_W, 30, "#2a2622", ""),
                          (BUNDESSTR, 34, "#8a1216", ""), (LANDSTR_O, 28, "#2a2622", ""), (BAHN, 26, "#2a2622", "80 40"), (BAHN_SCHLEIFE, 20, "#2a2622", "80 40"), (SEILBAHN, 14, "#2a2622", "40 25")):
    _lv.append(f'<path d="{poly_d(_ln, False)}" fill="none" stroke="{_c}" stroke-width="{_wd}"' + (f' stroke-dasharray="{_da}"' if _da else "") + '/>')
for _nm, _l in GALERIEN: _lv.append(f'<path d="{poly_d(_l, False)}" fill="none" stroke="#2a2622" stroke-width="110"/><path d="{poly_d(_l, False)}" fill="none" stroke="#f4f1ea" stroke-width="50"/><!-- Galerie {_nm} -->')
for _nm, _l in DAEMME: _lv.append(f'<path d="{poly_d(_l, False)}" fill="none" stroke="#8a5a2b" stroke-width="90" stroke-linecap="round"/><!-- Damm vor {_nm} -->')
for _a, (_x, _y), _b, _t, _z in HUETTEN:
    _lv.append(f'<g transform="translate({_x:.0f},{_y:.0f})"><path d="M-130,85 L0,-120 L130,85 Z" fill="#f4f1ea" stroke="#8a1216" stroke-width="22"/></g>')
_lv.append(f'<path d="M{" L".join(f"{x:.0f},{y:.0f}" for x, y in STADT)} Z" fill="none" stroke="#8a1216" stroke-width="22" stroke-dasharray="200 80"/>')
_lleg = [("rect", "#c0392b", "Anrissgebiet (Hang 30–50°, ohne Wald, ohne Gletscher)"), ("rect", "#f0b27a", f"Sturzbahn und Auslauf (Pauschalgefälle {LAW_ALPHA:.0f}°)"),
         ("rect", "#2a2622", "Stützverbau (Schneebrücken, Schneenetze)"), ("rect", "#3f6b35", "Schutzwald"), ("rect", "#8fa87a", "übriger Wald"),
         ("gal", "#2a2622", "Lawinengalerie"), ("damm", "#8a5a2b", "Lawinendamm"), ("line", "#2a2622", "Winterstraße, Bahn (gestrichelt)"),
         ("dash", "#7a766a", "Ring- und Passstraßen zur Ringstraße"), ("huette", "#8a1216", "Hütte"), ("rect", "#c07a52", "Stadt, Dörfer, Rennstrecke")]
_lv.append(f'<g font-family="Georgia, serif" fill="#1a1a1a" transform="translate(0,{_GH - len(_lleg) * 300 - 1700})"><rect x="300" y="300" width="8200" height="{len(_lleg) * 300 + 1000}" fill="#f4f1ea" fill-opacity="0.92" stroke="#2a2622" stroke-width="8"/>')
_lv.append('<text x="500" y="700" font-size="320">Lawinenkarte</text>')
for _k, (_t, _c, _n) in enumerate(_lleg):
    _yy = 1000 + _k * 300
    if _t == "rect": _lv.append(f'<rect x="500" y="{_yy}" width="420" height="220" fill="{_c}" stroke="#2a2622" stroke-width="6"/>')
    elif _t == "gal": _lv.append(f'<line x1="500" y1="{_yy + 110}" x2="920" y2="{_yy + 110}" stroke="{_c}" stroke-width="110"/><line x1="500" y1="{_yy + 110}" x2="920" y2="{_yy + 110}" stroke="#f4f1ea" stroke-width="50"/>')
    elif _t == "damm": _lv.append(f'<line x1="500" y1="{_yy + 110}" x2="920" y2="{_yy + 110}" stroke="{_c}" stroke-width="90"/>')
    elif _t == "line": _lv.append(f'<line x1="500" y1="{_yy + 110}" x2="920" y2="{_yy + 110}" stroke="{_c}" stroke-width="30"/>')
    elif _t == "dash": _lv.append(f'<line x1="500" y1="{_yy + 110}" x2="920" y2="{_yy + 110}" stroke="{_c}" stroke-width="24" stroke-dasharray="60 40"/>')
    elif _t == "huette": _lv.append(f'<path d="M560,{_yy + 210} L710,{_yy + 10} L860,{_yy + 210} Z" fill="#f4f1ea" stroke="{_c}" stroke-width="22"/>')
    _lv.append(f'<text x="1050" y="{_yy + 170}" font-size="170">{_n}</text>')
_lv.append('</g></svg>')
open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "Lawinenkarte.svg"), "w").write("\n".join(_lv))

# ---- Messung: Straßenentfernungen ab Glenhaven (Dorfplatz am Westende) ----
try:
    from scipy.sparse import coo_matrix as _coo; from scipy.sparse.csgraph import dijkstra as _dij
    _rl = [np.asarray(l_, float) for l_ in list(HAUPT.values()) + [RING, PASS_N, PASS_S, PASS_W, PASS, LANDSTR_O, ZUF_RENN, BUNDESSTR, _ms, _ho] + [l_ for l_, _ in _lin_dv]]
    _nodes = np.concatenate([_dicht(l_, 5.0) for l_ in _rl]); _tr_ = cKDTree(_nodes); _pr = np.array(list(_tr_.query_pairs(30.0)))
    _dd_ = np.hypot(*(_nodes[_pr[:, 0]] - _nodes[_pr[:, 1]]).T); _G = _coo((_dd_, (_pr[:, 0], _pr[:, 1])), shape=(len(_nodes),) * 2).tocsr()
    _src = _tr_.query(np.asarray(LANDSTR_O, float)[-1])[1]; _dist = _dij(_G, directed=False, indices=_src)
    _pz = np.asarray(PASS, float)[int(np.argmax([hs[int(round(q[1] / G)), int(round(q[0] / G))] for q in np.asarray(PASS, float)]))]
    for _nm, _q in (("Rennstrecke Eingangstor", (15240.0, 13340.0)), ("Pilgrims Pass Passhoehe", _pz), ("Candlewick Main Street", _J), ("Neelville Anger", _cv)):
        print("ENTFERNUNG Glenhaven ->", "Knoten erreichbar", int(np.isfinite(_dist).sum()), "/", len(_nodes), _nm, round(float(_dist[_tr_.query(_q)[1]]) / 1000, 2), "km")
except Exception as _e: print("ENTFERNUNG Fehler", _e)

# ---- Messung 2: Wege ab dem Esunertosplatz über alle Straßen und Gassen ----
try:
    import networkx as _nx2
    _L2 = [np.asarray(l_, float) for l_ in _ALLE_STR] + [np.asarray(g_, float) for g_, _ in GASSEN] + [np.asarray(l_, float) for l_, _ in _lin_do] + [np.asarray(l_, float) for l_, _ in _lin_dv] + [np.asarray(l_, float) for l_ in list(HAUPT.values()) + [RING, PASS_N, PASS_S, PASS_W, PASS, LANDSTR_O, ZUF_RENN, BUNDESSTR]]
    _N2 = np.concatenate([_dicht(l_, 5.0) for l_ in _L2 if len(l_) > 1]); _T2 = cKDTree(_N2)
    _pr2 = np.array(list(_T2.query_pairs(9.0)))
    _d2 = np.hypot(*(_N2[_pr2[:, 0]] - _N2[_pr2[:, 1]]).T)
    _G2 = _coo((_d2, (_pr2[:, 0], _pr2[:, 1])), shape=(len(_N2),) * 2).tocsr()
    _s2 = _T2.query(_sd(95.0)[0])[1]; _D2 = _dij(_G2, directed=False, indices=_s2)
    for _nm, _q in (("Rennstrecke Eingangstor", (15240.0, 13340.0)), ("Neelville Anger", _cv), ("Rettungswache", RETTUNGSWACHE.mean(0)), ("Hauptwache", FEUERWACHE.mean(0)), ("Hauptplatz", PLATZ.mean(0))):
        _qq = _T2.query(_q); print("WEG Esunertosplatz ->", _nm, "Snap", round(float(_qq[0])), "m", round(float(_D2[_qq[1]]) / 1000, 2), "km")
    _l2 = _dicht(LINIE_2, 5.0); _c2 = np.r_[0, np.cumsum(np.hypot(*np.diff(_l2, axis=0).T))]
    _iG = int(np.argmin(np.hypot(*(_l2 - _sd(95.0)[0]).T))); _iH = int(np.argmin(np.hypot(*(_l2 - PLATZ.mean(0)).T)))
    print("LINIE2 Glenhaven -> Hauptplatz", round(abs(_c2[_iG] - _c2[_iH]) / 1000, 2), "km;", round(abs(_c2[_iG] - _c2[_iH]) / 1000 / 18 * 60), "min bei 18 km/h; Gesamtlänge", round(_c2[-1] / 1000, 2), "km")
    _rth_c = np.asarray(_rth_, float).mean(0); print("LUFTLINIE Luftrettungsstation -> Esunertosplatz", round(float(np.hypot(*(_rth_c - _sd(95.0)[0]))) / 1000, 2), "km")
except Exception as _e: print("WEG Fehler", repr(_e))

# ---- Messung 3: Wege ab dem Matugenaplatz (Neelville) ----
try:
    _s3 = _T2.query(_cv)[1]; _D3 = _dij(_G2, directed=False, indices=_s3)
    for _nm, _q in (("Rettungswache", RETTUNGSWACHE.mean(0)), ("Hauptwache", FEUERWACHE.mean(0)), ("Hauptplatz", PLATZ.mean(0)), ("Busbahnhof", BUSBAHNHOF), ("Bahnhof", BAHNHOF)):
        _qq = _T2.query(_q); print("WEG Matugenaplatz ->", _nm, "Snap", round(float(_qq[0])), "m", round(float(_D3[_qq[1]]) / 1000, 2), "km")
    print("LUFTLINIE Luftrettungsstation -> Matugenaplatz", round(float(np.hypot(*(np.asarray(_rth_, float).mean(0) - _cv))) / 1000, 2), "km")
    _bl = _dicht(BUSLINIEN["Regionalbus Warmes Land"][0], 5.0); _cb = np.r_[0, np.cumsum(np.hypot(*np.diff(_bl, axis=0).T))]
    _ib2 = int(np.argmin(np.hypot(*(_bl - _bk).T))); print("BUS Busbahnhof -> Abzweig Dagodubnosstraße", round(_cb[_ib2] / 1000, 2), "km, Abstand", round(float(np.hypot(*(_bl[_ib2] - _bk)))), "m")
    _bb = _dicht(BAHN, 5.0); _cbb = np.r_[0, np.cumsum(np.hypot(*np.diff(_bb, axis=0).T))]
    _sl = _dicht(BAHN_SCHLEIFE, 5.0); _csl = np.r_[0, np.cumsum(np.hypot(*np.diff(_sl, axis=0).T))]
    _ia = int(np.argmin(np.hypot(*(_bb - _sl[0]).T))); _ih = int(np.argmin(np.hypot(*(_sl - np.array(HP_DORF)).T)))
    _ibh = int(np.argmin(np.hypot(*(_bb - np.array(BAHNHOF)).T)))
    print("RB Bahnhof -> Abzweig Schleife", round(abs(_cbb[_ibh] - _cbb[_ia]) / 1000, 2), "km; Abzweig -> Haltepunkt", round(_csl[_ih] / 1000, 2), "km; Schleife gesamt", round(_csl[-1] / 1000, 2), "km")
except Exception as _e: print("NEEL Fehler", repr(_e))

# ---- Messung 4: Wege ab Candlewick (Einmündung der Main Street) ----
try:
    _s4 = _T2.query(_J)[1]; _D4 = _dij(_G2, directed=False, indices=_s4)
    for _nm, _q in (("Bahnhof", BAHNHOF), ("Esunertosplatz Glenhaven", _sd(95.0)[0]), ("Rettungswache", RETTUNGSWACHE.mean(0)), ("Hauptwache", FEUERWACHE.mean(0)), ("Pilgrims Pass Passhoehe", _pz), ("Neelville Matugenaplatz", _cv)):
        _qq = _T2.query(_q); print("WEG Candlewick ->", _nm, "Snap", round(float(_qq[0])), "m", round(float(_D4[_qq[1]]) / 1000, 2), "km")
    print("LUFTLINIE Luftrettungsstation -> Candlewick", round(float(np.hypot(*(np.asarray(_rth_, float).mean(0) - _J))) / 1000, 2), "km")
    _pb = _dicht(BUSLINIEN["Passbus Ost"][0], 5.0); _cp = np.r_[0, np.cumsum(np.hypot(*np.diff(_pb, axis=0).T))]
    _iC = int(np.argmin(np.hypot(*(_pb - _bh).T))); _iG = int(np.argmin(np.hypot(*(_pb - _sd(95.0)[0]).T)))
    print("PASSBUS Busbahnhof -> Candlewick", round(_cp[_iC] / 1000, 2), "km (Abstand", round(float(np.hypot(*(_pb[_iC] - _bh)))), "m); Glenhaven -> Candlewick", round((_cp[_iC] - _cp[_iG]) / 1000, 2), "km; Busbahnhof -> Glenhaven", round(_cp[_iG] / 1000, 2), "km")
    print("UFERWEG Laenge", round(length(_UFERW)), "m")
except Exception as _e: print("CANDLE Fehler", repr(_e))
