"""St Stephen's Basilica: the body, colonnade, domes and lanterns of tools/blender/basilica.py (basilica_base.npz) in photographed
stone and copper, with the west front and the square stages of the towers built from front5.jpg (head-on). Plan and heights of the
domes from the map's building parts; heights of the front from two photographs. s runs south, e west out of the front, h over the square."""
from pathlib import Path
import numpy as np
import atlas
from sheet_kit import Model, STONE, ROOF, PLAIN, GLASS, LIGHT, DARK

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'
Q = atlas.config('basilica'); F = atlas.Frame(Q['frame']); PINK, COPPER, GOLD = (.66, .56, .50), (1, 1, 1), (.74, .57, .20)
z = np.load(MODELS/'basilica_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
ax = np.array(F.place(0, -32.7, 0))[[0, 2]]; q = v[..., [0, 2]]-ax; hi = (np.hypot(*np.moveaxis(q, -1, 0)).max(1) < 17) & (v[..., 1].min(1) > 35.5)
v[hi, :, 0] = ax[0]+q[hi, :, 0]*1.06; v[hi, :, 2] = ax[1]+q[hi, :, 1]*1.06      # the drum as wide as in the photographs
area = np.linalg.norm(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]), axis=1)/2
pale = (c[:, 0] > 130) & (c[:, 1] > c[:, 0]*.86) & (c[:, 2] > c[:, 0]*.66) & (c[:, 2] < c[:, 0]*.95); copper = (c[:, 1] > c[:, 0]*1.12) & (c[:, 1] > 70) & (c[:, 1] < 130)
glass = (c[:, 0] < 45) & (c[:, 2] > 25) & (c[:, 2] > c[:, 0]*1.25) & (c[:, 2] > c[:, 1]*1.15)
kind = np.where(copper, ROOF, np.where(pale & (area > .12), STONE, np.where(glass, GLASS, PLAIN))); c[copper] = 255

M = Model(F, Q['sheets'])


def ledge(name, a, b, u0, u1, y0, y1, out, step=.45):
    """a cornice: the drawing's own band standing forward in two steps, closed above and below"""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.hypot(*(b-a)); n = M.outward(a, b); m = y0+(y1-y0)*step; s = (u1-u0)/np.hypot(*(b-a))
    for lo, hi, o in ((y0, m, out*.45), (m, y1, out)):
        p, q = a-d*o, b+d*o; M.panel(name, p, q, u0, u1, lo, hi, o, False); f = n*o
        for y in (lo, hi): M.quad((*(p+f), y), (*(q+f), y), (*b, y), (*a, y))


def block(name, c0, half, u0, u1, y0, y1, faces=(0, 1, 2, 3)):
    """a square stage: every side shows the same drawing"""
    s, e = c0; K = [((s+half, e+half), (s-half, e+half)), ((s-half, e+half), (s-half, e-half)), ((s-half, e-half), (s+half, e-half)), ((s+half, e-half), (s+half, e+half))]
    for i in faces: yield (*K[i], u0, u1)


# ---- the portico: giant pilasters, the arch with its mosaic, the entablature and the gable with its figures
E0, H = 7.4, 14.55
M.panel('mid', (H, E0), (-H, E0), H, -H, 3.4, 28.05); M.quad((H, E0+.25, 0), (-H, E0+.25, 0), (-H, E0+.25, 3.4), (H, E0+.25, 3.4), PINK, STONE)
for k in (-1, 1):
    M.quad((k*H, E0, 0), (k*H, 4.0, 0), (k*H, 4.0, 28.4), (k*H, E0, 28.4)); M.quad((k*H, 4.0, 0), (k*H, E0, 0), (k*H, E0, 28.4), (k*H, 4.0, 28.4))
    for u0, u1 in ((7.25, 9.4), (11.4, 13.5)):      # each pilaster stands forward
        u0, u1 = (u0, u1) if k > 0 else (-u1, -u0); M.panel('mid', (u1, E0), (u0, E0), u1, u0, 3.4, 24.0, .35, False)
        for s in (u0, u1):
            for a, b in ((E0, E0+.35), (E0+.35, E0)): M.quad((s, a, 3.4), (s, b, 3.4), (s, b, 24.0), (s, a, 24.0))
        u = (u0+u1)/2; M.panel('mid', (u+1.35, E0), (u-1.35, E0), u+1.35, u-1.35, 21.35, 24.0, .55, False); M.box((u, E0+.25), (1, 0), 21.3, 21.4, 2.7, .6); M.box((u, E0+.25), (1, 0), 24.0, 24.15, 2.8, .7)
        M.box((u, E0+.25), (1, 0), 2.2, 3.4, 2.7, .8, PINK); M.box((u, E0+.22), (1, 0), 3.4, 3.8, 2.6, .8)
    M.lathe((k*5.05, E0+.15), [(.85, 3.3), (.85, 4.9), (.62, 5.3), (.6, 6.6)], 20); M.lathe((k*5.05, E0+.15), [(.6, 6.6), (.55, 13.9), (.5, 13.9), (.75, 14.7)], 20, sheet=('mid', k*5.05)); M.box((k*5.75, E0+.1), (1, 0), 14.7, 17.3, 3.0, .9)
    M.panel('mid', (k*5.75+1.5, E0), (k*5.75-1.5, E0), k*5.75+1.5, k*5.75-1.5, 14.7, 17.3, .56, False)
for y0, y1, out in ((24.1, 25.4, .4), (25.4, 27.0, .36)): M.panel('mid', (H, E0), (-H, E0), H, -H, y0, y1, out, False)
for y in (24.1, 25.4, 27.0): M.quad((H, E0, y), (-H, E0, y), (-H, E0+.4, y), (H, E0+.4, y))
ledge('mid', (H, E0), (-H, E0), H, -H, 26.9, 28.4, 1.1)
G0, G1, GW = 28.4, 33.4, 15.1      # the gable: its field with the figures lies back, the raking cornice stands out
M.tri(((GW, E0+.1, G0), (-GW, E0+.1, G0), (0, E0+.1, G1)), LIGHT, M.names.index('mid'), ((GW, G0), (-GW, G0), (0, G1)))
for k in (-1, 1):
    n = np.array((k*(G1-G0), GW))/np.hypot(GW, G1-G0); at = lambda f, drop, e: (k*GW*(1-f)-n[0]*drop*0, e, G0+(G1-G0)*f-drop)
    for drop, e in ((0, 1.1), (.45, .7)):
        A, B = at(0, drop, E0+e), at(1, drop, E0+e); A2, B2 = at(0, drop+.45, E0+e), at(1, drop+.45, E0+e); q = [A2, B2, B, A]; uv = [(p[0], p[2]) for p in q]
        M.quad(*q, LIGHT, M.names.index('mid'), uv); M.quad(A2, B2, at(1, drop+.45, E0), at(0, drop+.45, E0))
    M.quad(at(0, -.05, E0+1.2), at(1, -.05, E0+1.2), at(1, -.05, 4.0), at(0, -.05, 4.0), COPPER, ROOF)
M.quad((4.6, E0-1.0, 2.35), (-4.6, E0-1.0, 2.35), (-4.6, E0-5, 2.35), (4.6, E0-5, 2.35)); M.box((0, E0-2.5), (1, 0), 0, 3.35, 14.6, 5.0)

M.box((0, E0-3.1), (1, 0), 3.3, 5.6, 3.1, .12, (.11, .08, .07), PLAIN); IRON = (.07, .08, .09)      # the door's foot and the iron fence: people stood here in the photograph
for x in (-1.5, 0, 1.5): M.box((x, E0-3.0), (1, 0), 3.3, 5.6, .12, .12, (.18, .13, .10), PLAIN)
for k in (-1, 1):
    M.box((k*2.95, E0-3.12), (1, 0), 3.3, 5.7, 2.8, .1, (.30, .27, .22), PLAIN); M.box((k*3.0, E0-1.5), (1, 0), 5.6, 5.7, 2.9, .07, IRON, PLAIN); M.box((k*3.0, E0-1.5), (1, 0), 3.6, 3.7, 2.9, .07, IRON, PLAIN)
    for i in range(18): M.box((k*(1.65+i*.16), E0-1.5), (1, 0), 3.35, 6.0, .04, .04, IRON, PLAIN)

# ---- the towers and the walls beside the portico
for k in (-1, 1):
    U = lambda u: u*k; C0 = (k*23.9, 0.0); h = 4.95
    e = 4.8; a, b = ((k*18.9, e), (k*13.6, e)); u0, u1 = -18.95, -13.7
    if k < 0: a, b, u0, u1 = b, a, u1, u0
    # seen from the west s falls from left to right of the wall's own way: the southern half shows the same drawing mirrored
    M.panel('west', a if a[0] > b[0] else b, b if a[0] > b[0] else a, *((u0, u1) if a[0] > b[0] else (u1, u0)), 3.5, 28.4); lo, hi = sorted((k*18.95, k*13.6))
    M.quad((hi, e+.2, 0), (lo, e+.2, 0), (lo, e+.2, 3.5), (hi, e+.2, 3.5), PINK); M.box(((lo+hi)/2, e+.1), (1, 0), 3.3, 3.8, hi-lo, .5)
    ledge('west', (hi, e), (lo, e), *((-18.95, -13.7) if k > 0 else (-13.7, -18.95)), 26.9, 28.4, .9)
    for y0, y1 in ((23.5, 24.8),): M.panel('west', (hi, e), (lo, e), *((-18.95, -13.7) if k > 0 else (-13.7, -18.95)), y0, y1, .2, False)
    M.quad((lo, e+.9, 28.4), (hi, e+.9, 28.4), (hi, -5.4, 28.6), (lo, -5.4, 28.6), COPPER, ROOF)
    fl = lambda u0, u1: (u0, u1) if k > 0 else (u1, u0)      # the outer edge of the drawing to the outer edge of the tower
    for a, b, u0, u1 in block('west', C0, h, *fl(-28.8, -18.95), 0, 0):
        M.panel('west', a, b, u0, u1, 3.5, 28.4); ledge('west', a, b, u0, u1, 26.9, 28.4, 1.1); M.panel('west', a, b, u0, u1, 23.5, 24.8, .2, False)
        n = M.outward(a, b); m = np.add(a, b)/2; d = np.subtract(b, a); y = 24.8; M.box(m+n*.1, d, y-.1, y, 2*h+.4, .2)
        M.box(m+n*.05, d, -2, 3.2, 2*h+.7, .7, PINK); M.box(m+n*.05, d, 3.2, 3.5, 2*h+.55, .55)
        for u in (0, ):      # the gable and sill of the niche, the sills and heads of the windows
            M.box(m+n*.3, d, 13.55, 13.8, 4.6, .6); M.box(m+n*.1, d, 7.35, 7.6, 3.7, .4); M.box(m+n*.3, d, 21.9, 22.2, 3.7, .6); M.box(m+n*.12, d, 17.95, 18.2, 3.4, .4)
            dd = d/np.hypot(*d); p = [(*(m+dd*x+n*.55), y) for x, y in ((-2.4, 13.8), (2.4, 13.8), (0, 14.9))]; r = [(*(m+dd*x), y) for x, y in ((-2.4, 13.8), (2.4, 13.8), (0, 14.9))]
            M.tri(p, LIGHT, STONE); M.quad(p[0], p[2], r[2], r[0]); M.quad(p[2], p[1], r[1], r[2])
    M.box(C0, (1, 0), 28.35, 28.6, 2*h+1.4, 2*h+1.4)
    t = 4.1
    for a, b, u0, u1 in block('tier', C0, t, t, -t, 0, 0):
        n = M.outward(a, b); d = np.subtract(b, a)/(2*t); m = np.add(a, b)/2; M.panel('tier', a, b, u0, u1, 28.6, 44.9); ledge('tier', a, b, u0, u1, 43.2, 44.8, 1.0)
        M.panel('tier', a, b, u0, u1, 36.0, 36.9, .3, False); M.box(m+n*.15, d, 36.85, 36.95, 2*t+.5, .4); M.box(m+n*.15, d, 35.95, 36.05, 2*t+.5, .4)
        for x in (-1.95, 1.95): M.lathe(m+d*x+n*.3, [(.42, 29.8), (.32, 30.3), (.28, 35.2), (.46, 35.9)], 12)
        M.box(m+n*.35, d, 36.0, 37.0, 5.3, .8); p = [(*(m+d*x+n*.8), y) for x, y in ((-2.8, 37.0), (2.8, 37.0), (0, 38.3))]; r = [(*(m+d*x), y) for x, y in ((-2.8, 37.0), (2.8, 37.0), (0, 38.3))]
        M.tri(p, LIGHT, STONE); M.quad(p[0], p[2], r[2], r[0]); M.quad(p[2], p[1], r[1], r[2])
        M.box(m+n*.35, d, 28.6, 28.8, 2*t+.7, .7); M.box(m+n*.45, d, 29.65, 29.85, 2.6, .25)
        for i in range(9): M.lathe(m+d*(i-4)*.28+n*.45, [(.07, 28.8), (.11, 29.1), (.06, 29.65)], 6)
        for x in (-3.0, 3.0): M.box(m+d*x+n*.35, d, 28.6, 29.85, 2.2, .6)
    for x in (-1, 1):
        for y in (-1, 1): M.spire((C0[0]+x*4.45, C0[1]+y*4.45), 28.6, .95, 5.6, (1, 0))
    M.box(C0, (1, 0), 44.75, 45.0, 2*t+1.6, 2*t+1.6); g = 3.4
    for a, b, u0, u1 in block('belf', C0, g, 3.45, -3.45, 0, 0):
        n = M.outward(a, b); d = np.subtract(b, a)/(2*g); m = np.add(a, b)/2; M.panel('belf', a, b, u0, u1, 45.0, 55.3); M.box(m-n*.8, d, 46.9, 52.5, 2.6, .05, (.07, .065, .06), PLAIN)
        for x in (-2.15, 2.15, -3.2, 3.2):
            q = m+d*x+n*(.55 if abs(x) < 3 else .3); M.lathe(q, [(.42, 46.9), (.3, 47.3), (.27, 52.7)], 12); M.lathe(q, [(.27, 52.7), (.48, 53.6)], 10, (.17, .17, .17), PLAIN); M.box(q, d, 45.0, 46.9, .9, .8)
        M.box(m+n*.4, d, 53.6, 54.6, 2*g+.9, 1.2); M.box(m+n*.55, d, 54.6, 55.0, 2*g+1.6, 1.5); M.box(m+n*.65, d, 55.0, 55.4, 2*g+2.0, 1.8)
        M.box(m+n*.5, d, 46.6, 46.9, 3.4, .3)
        for i in range(9): M.lathe(m+d*(i-4)*.33+n*.5, [(.08, 45.1), (.13, 45.7), (.07, 46.6)], 6, (.60, .42, .38), PLAIN)
        p = [(*(m+d*x+n*1.3), y) for x, y in ((-3.0, 55.4), (3.0, 55.4), (0, 56.9))]; r = [(*(m+d*x-n*.4), y) for x, y in ((-3.0, 55.4), (3.0, 55.4), (0, 56.9))]
        M.tri(p, LIGHT, STONE); M.quad(p[0], p[2], r[2], r[0]); M.quad(p[2], p[1], r[1], r[2])
    for x in (-1, 1):
        for y in (-1, 1): q = (C0[0]+x*3.95, C0[1]+y*3.95); M.box(q, (1, 0), 45.0, 46.9, 1.0, 1.0); M.lathe(q, [(.3, 46.9), (.62, 48.2), (.4, 48.8), (.5, 49.2), (.08, 50.6)], 10)

V = np.concatenate([v.reshape(-1, 3), np.array(M.v, float).reshape(-1, 3)]).astype(np.float32); n = len(c)
np.savez_compressed(MODELS/'basilica.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c, (np.clip(M.c, 0, 1)*255+.5).astype(int)]).astype(np.uint8),
                    kind=np.concatenate([kind, M.k]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2)), np.array(M.uv, float)]).astype(np.float32), names=np.array(M.names))
print('basilica', len(V)//3, 'triangles; front and towers', len(M.c), 'top', V[:, 1].max().round(1))
