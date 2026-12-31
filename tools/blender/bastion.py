"""Fisherman's Bastion, modelled after photographs on its OSM footprint.
  Blender -b --factory-startup -P tools/blender/bastion.py [-- preview_folder]
writes tools/budapest/models/bastion_base.npz, which tools/hybrid/bastion_model.py dresses in photographed stone. Coordinates here are the city's
(x east, z south) with h the height over the courtyard."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *

FOOT = [(-1504.2, -459.4), (-1500.2, -462.4), (-1499.7, -465.8), (-1483.2, -475.9), (-1480.2, -474.4), (-1476.9, -475.4), (-1475.3, -477.5), (-1475.0, -479.8), (-1476.0, -482.1), (-1477.9, -483.6), (-1482.0, -483.3), (-1500.5, -511.1), (-1516.6, -508.0), (-1517.1, -515.0), (-1519.0, -522.1), (-1518.4, -522.6), (-1520.7, -528.7), (-1522.2, -528.8), (-1530.2, -541.0), (-1525.1, -544.2), (-1524.3, -542.7), (-1517.2, -547.2), (-1516.6, -552.4), (-1521.0, -594.4), (-1520.7, -597.9), (-1518.8, -601.5), (-1520.0, -607.8), (-1524.1, -611.0), (-1531.8, -609.9), (-1534.6, -606.2), (-1559.6, -600.5), (-1561.6, -598.0), (-1561.5, -595.8), (-1559.4, -593.6), (-1557.1, -593.3), (-1554.7, -595.0), (-1554.0, -597.1), (-1543.7, -599.3), (-1541.8, -594.1), (-1537.8, -589.5), (-1531.9, -586.6), (-1527.2, -585.9), (-1525.2, -551.4), (-1524.2, -548.7), (-1532.8, -543.8), (-1522.8, -527.5), (-1520.7, -521.8), (-1518.6, -514.4), (-1518.4, -503.8), (-1507.0, -504.7), (-1503.4, -501.6), (-1488.2, -479.9), (-1502.4, -469.9), (-1506.8, -470.8), (-1510.1, -468.8), (-1511.4, -466.2), (-1509.7, -460.6)]
MAIN, TURRET, ARM = (-1527.0, -600.0), (-1533.6, -599.6), (-1558.0, -597.0)
SMALL = [(-1525.6, -546.0), (-1518.8, -508.5)]
SOUTH = [(-1503.0, -505.5), (-1479.5, -479.3), (-1506.6, -464.8)]

# ---------------------------------------------------------------- the gallery round the footprint
area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(FOOT, FOOT[1:]+FOOT[:1]))/2
towers = [(MAIN, 6.6), (TURRET, 3.0), (ARM, 3.9)]+[(c, 2.5) for c in SMALL]+[(c, 3.9) for c in SOUTH]
UP = 4.6      # the walk on top of the gallery
for a, b in zip(FOOT, FOOT[1:]+FOOT[:1]):
    a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a)
    if L < .1: continue
    d = (b-a)/L; o = np.array((d[1], -d[0])) if area > 0 else np.array((-d[1], d[0])); mid = (a+b)/2
    hidden = any(np.linalg.norm(mid-np.array(c)) < r for c, r in towers)
    middle = -551 < mid[1] < -506      # in front of Matthias Church only an open balustrade on a high wall
    seg_wall(a, b, -14, 0, o, STONE, 1.5, .6); cornice(a, b, o, -.35, .22, .35)
    if hidden: continue
    for h in (-5.5,):
        for i in range(int(L/5)): window(a+d*(i+.5)*L/int(L/5), d, o, .8, h, 1.6)
    n = max(int(L/(3.6 if not middle else 2.6)+.5), 1)
    if L > 6 and o[1] > .7 and mid[1] < -590 and mid[0] < -1536:      # the wing between the two north towers: a wall with gates and doors
        seg_wall(a, b, 0, UP, o); cornice(a, b, o, UP, .38, .42); crenels(a, b, o, UP+.42)
        for x, w, h, col in ((L*.17, 1.0, 1.7, (.24, .12, .08)), (L*.42, 2.7, 2.2, GLASS), (L*.68, 2.7, 2.2, GLASS), (L*.9, 1.0, 1.7, (.24, .12, .08))):
            q = a+d*x; flat_arch(q, d, o, w, 0, h, col, .05, 14); archivolt(q, d, o, w, h, .32, .16, seg=14)
        continue
    if -1545 < mid[0] < -1526.5 and -600 < mid[1] < -585:      # the curved terrace under the main tower: a wall with small paired windows
        seg_wall(a, b, 0, 5.2, o); cornice(a, b, o, 5.2, .3, .42); crenels(a, b, o, 5.6); m = max(int(L/2.6), 1)
        for i in range(m):
            q = a+d*(i+.5)*L/m
            for s in (-.45, .45): flat_arch(q+d*s, d, o, .55, 2.4, 3.5, GLASS, .05, 8); archivolt(q+d*s, d, o, .55, 3.5, .1, .12)
            column(q+o*.1, 2.3, 3.5, .08)
        continue
    if L < 2.0:
        seg_wall(a, b, 0, UP if not middle else 1.1, o)
    elif middle:
        for i in range(n):
            p, q = a+d*L*i/n, a+d*L*(i+1)/n; arcade_bay(p, q, o, 0, 2.6, .45)
        cornice(a, b, o, 2.6, .2, .3)
    else:
        for i in range(n):
            p, q = a+d*L*i/n, a+d*L*(i+1)/n; arcade_bay(p, q, o, 0, UP)
            box(p+o*.22, d, 0, UP, .5, .45, TRIM); box(p+o*.1, d, UP+.4, UP+1.4, .5, .5, TRIM)
        cornice(a, b, o, UP, .38, .42); crenels(a, b, o, UP+.42)
for part in ([p for p in FOOT if p[1] < -548], [p for p in FOOT if -553 < p[1] < -503 and p[0] < -1514], [p for p in FOOT if p[1] > -512]): floor_poly(part, 0.02)
# the roofs of the north and south galleries, flat walks
for part in ([p for p in FOOT if p[1] < -548], [p for p in FOOT if p[1] > -512]):
    floor_poly(part, UP+.3, FLOOR, 1); floor_poly(part, UP-.02, SHADE, -1)

# ---------------------------------------------------------------- the main tower, measured on photographs (scale: the two north towers stand 31 m apart)
def flared(c, prof, n=36):
    """a stone roof whose foot swings outwards, laid in courses; prof: (radius, height)"""
    R, H = zip(*prof); k = int((H[-1]-H[0])/.5)
    for i in range(k):
        h0, h1 = (H[0]+(H[-1]-H[0])*j/k for j in (i, i+1)); lathe(c, [(float(np.interp(h0, H, R)), h0), (float(np.interp(h1, H, R)), h1)], n, ROOF, jitter=.045)


def spike(c, r, t, h, w, height, back):
    """a slim triangular dormer of stone at the foot of a cone; back: radius of the cone behind its tip"""
    p, d, o = on_round(c, r, t); D3 = (o[0], 0, o[1]); W = 2*w*.62/height
    def at(a, y, e): q = p+d*a+o*e; return P(q[0], y, q[1])
    L_, R_, T_ = (-w/2, h), (w/2, h), (0, h+height)
    quad(at(-w/2, h, 0), at(w/2, h, 0), at(0, h+height, 0), at(0, h+height, 0), jit(STONE), D3)
    for s in (-1, 1):
        quad(at(s*w/2, h, 0), at(0, h+height, 0), at(0, h+height, back-r-.15), at(s*w/2, h, -.8), STONE, (d[0]*s, .25, d[1]*s))
        quad(at(s*(w/2+.1), h, .1), at(0, h+height+.25, .1), at(0, h+height-.12, .1), at(s*(w/2-.1), h, .1), TRIM, D3)
        quad(at(s*(w/2+.1), h, .1), at(0, h+height+.25, .1), at(0, h+height+.25, -.35), at(s*(w/2+.1), h, -.35), TRIM, (d[0]*s, .25, d[1]*s))
    s0 = h+height*.27; ww = w*.42; flat_arch(p, d, o, ww, s0-height*.17, s0, GLASS, .04, 8); archivolt(p, d, o, ww, s0, .1, .1)
    flat_arch(p, d, o, w*.13, h+height*.53, h+height*.53, GLASS, .04, 8); lathe((p[0]+o[0]*.05, p[1]+o[1]*.05), [(.08, h+height), (.08, h+height+.3), (.17, h+height+.4), (.17, h+height+.5), (0, h+height+.6)], 8, TRIM)


def pair(c, r, t, w, sill, spring, gap=.62):
    """two round arches with a small column between"""
    p, d, o = on_round(c, r, t)
    for s in (-1, 1): flat_arch(p+d*s*gap, d, o, w, sill, spring, GLASS, .05, 10); archivolt(p+d*s*gap, d, o, w, spring, .16, .2); column(p+d*s*(gap*2-.02)+o*.1, sill, spring, .1)
    column(p+o*.14, sill, spring, .12)


TURRET = (-1532.0, -597.6); c = MAIN; TER = 5.9
lathe(c, [(8.4, -14), (8.4, .9), (7.9, 1.4)], 48, SHADE)
courses(c, 7.9, 1.4, 5.2, 48); ring_windows(c, 7.9, 22, .75, 2.2, 1.9)
moulding(c, 7.9, 5.2, .35, .5, 48); parapet(c, 8.15, TER-.2, 34, 1.05)
floor_poly([tuple(on_round(c, 8.0, TAU*i/40)[0]) for i in range(40)], TER)
courses(c, 5.05, TER, 14.6, 44); moulding(c, 5.05, 10.0, .12, .3, 44); ring_windows(c, 5.05, 14, .5, 7.0, 1.7)
for t in (-.35, .62, math.pi+.5):      # the round balconies
    p = on_round(c, 3.9, t)[0]; q = (p[0], p[1])
    lathe(q, [(2.75, TER), (2.75, 6.4), (2.6, 6.7)], 28, SHADE); courses(q, 2.6, 6.7, 9.6, 28); ring_windows(q, 2.6, 9, .55, 7.4, 1.4); corbels(q, 2.6, 9.7, 26); moulding(q, 2.6, 9.7, .2, .4, 28); parapet(q, 2.72, 10.1, 16, 1.25)
    floor_poly([tuple(on_round(q, 2.6, TAU*i/24)[0]) for i in range(24)], 10.3)
p, d, o = on_round(c, 5.05, math.pi/2+.12)      # the portal to the courtyard
flat_arch(p, d, o, 1.8, 10.3, 12.9, GLASS, .06, 14)
for w, e in ((1.8, .34), (2.3, .24), (2.8, .14)): archivolt(p, d, o, w, 12.9, .25, e, seg=14)
for s in (-1, 1):
    for x in (1.05, 1.32): column(p+d*s*x+o*.18, 10.3, 12.9, .1)
for i in range(1, 10): pair(c, 5.05, math.pi/2+.12+TAU*i/10, .92, 10.6, 13.1)
corbels(c, 5.05, 14.9, 44); moulding(c, 5.05, 14.6, .42, .6, 44); courses(c, 5.05, 14.6, 15.2, 44)
parapet(c, 5.35, 15.2, 28, 1.2)
floor_poly([tuple(on_round(c, 5.3, TAU*i/40)[0]) for i in range(40)], 15.35, STONE)
courses(c, 3.7, 15.3, 16.3, 36); flared(c, [(3.7, 16.3), (2.3, 20.6), (.24, 27.0)], 44)
for i in range(8): spike(c, 3.75, TAU*(i+.35)/8, 15.4, 1.55, 4.3, 2.55)
for f, m, off in ((.62, 5, .3), (.3, 5, .9)):      # slits
    for i in range(m): h = 16.3+10.7*f; rr = float(np.interp(h, (16.3, 20.6, 27.0), (3.7, 2.3, .24))); p, d, o = on_round(c, rr-.02, TAU*i/m+off); box(p, d, h, h+.95, .16, .16, GLASS, False)
lathe(c, [(.24, 26.8), (.34, 27.0), (.34, 27.15), (.2, 27.25), (.42, 27.5), (.42, 27.7), (.18, 27.95), (.16, 28.1), (.3, 28.25), (.3, 28.4), (.1, 28.6), (0, 28.7)], 12, TRIM)
for k in range(4): p, d, o = on_round(c, .3, TAU*k/4); box(p, d, 28.12, 28.42, .24, .24, TRIM)

c = TURRET      # the stair turret leaning on it
lathe(c, [(2.75, TER), (2.75, 9.9), (2.5, 10.2), (2.5, 10.45), (2.2, 10.8), (2.04, 11.4)], 32); moulding(c, 2.72, 9.7, .16, .35, 32); corbels(c, 2.72, 9.75, 28)
courses(c, 2.04, 11.4, 14.5, 32); ring_windows(c, 2.04, 7, .3, 12.4, .95, .2, TAU+.2, False)
for i in range(30):      # the zigzag band
    p, d, o = on_round(c, 2.06, TAU*(i+.5)/30); w = TAU*2.06/30
    for s in (-1, 1): a_ = p+d*s*w/2+o*.02; quad(P(a_[0], 14.42, a_[1]), P(p[0], 14.72, p[1]), P(p[0], 14.84, p[1]), P(a_[0], 14.54, a_[1]), SHADE, (o[0], 0, o[1]))
courses(c, 2.04, 14.4, 14.9, 32); moulding(c, 2.04, 14.9, .16, .28, 32)
courses(c, 2.06, 15.1, 17.9, 32)
for i in range(9): p, d, o = on_round(c, 2.06, TAU*(i+.5)/9); flat_arch(p, d, o, .5, 15.7, 16.9, GLASS, .05, 8); archivolt(p, d, o, .5, 16.9, .1, .1); archivolt(p, d, o, .86, 16.95, .12, .16); [column(p+d*s*.5+o*.06, 15.5, 16.95, .07) for s in (-1, 1)]
corbels(c, 2.06, 18.0, 30); moulding(c, 2.06, 17.9, .3, .45, 32); lathe(c, [(2.3, 18.35), (1.8, 18.7)], 32, ROOF)
for i in range(10): spike(c, 1.8, TAU*(i+.5)/10, 18.5, .95, 1.9, 1.05)
flared(c, [(1.75, 18.6), (.72, 21.3)], 24)
courses(c, .6, 21.3, 22.5, 16); ring_windows(c, .6, 5, .22, 21.65, .7, trim=False); moulding(c, .6, 21.3, .12, .16, 16); moulding(c, .6, 22.4, .16, .28, 16)
flared(c, [(.7, 22.65), (.1, 24.2)], 18); lathe(c, [(.1, 24.1), (.17, 24.25), (.17, 24.4), (0, 24.5)], 8, TRIM)


def bell(c, r, foot, walk, body, tip, windows, open_=False, dormers=4, turn=.4):
    """the other towers: a broader foot up to the walk, a drum with arches, a stone roof flaring out over the cornice"""
    courses(c, foot, -14, walk, 36); lathe(c, [(foot+.45, -14), (foot+.45, .9), (foot, 1.4)], 36, SHADE); moulding(c, foot, walk-.35, .22, .4, 36); floor_poly([tuple(on_round(c, foot, TAU*i/36)[0]) for i in range(36)], walk+.02)
    for i in range(windows): t = TAU*(i+turn)/windows; p, d, o = on_round(c, foot, t); flat_arch(p, d, o, foot*.3, 1.0, 2.7, GLASS, .05, 10); archivolt(p, d, o, foot*.3, 2.7, .2, .18)
    courses(c, r, walk, body, 36); s0 = walk+(1.0 if open_ else (body-walk)*.42); w = min(TAU*r/windows*.62, 1.15)
    for i in range(windows):
        t = TAU*(i+turn)/windows; p, d, o = on_round(c, r, t)
        if open_:
            flat_arch(p, d, o, w, s0, body-.75-w/2, GLASS, .05, 10); archivolt(p, d, o, w, body-.75-w/2, .17, .2); q = on_round(c, r+.1, t+TAU/windows/2)[0]; column(q, s0-.1, body-.75-w/2, .13)
        elif i % 2 == 0: pair(c, r, t, .62, s0, body-1.35, .48)
    moulding(c, r, s0-.32, .1, .22, 36); corbels(c, r, body, max(int(r*11), 18)); moulding(c, r, body, r*.09+.08, .45, 36); k = tip-body
    lathe(c, [(r*1.09+.08, body+.45), (r*.98, body+.75)], 36, ROOF); flared(c, [(r*.98, body+.75), (r*.8, body+.14*k), (r*.55, body+.4*k), (.1, tip-.3)])
    for i in range(dormers): spike(c, r*.86, TAU*(i+turn)/dormers, body+.09*k, 1.35, k*.3, r*.56)
    for i in range(4): h = body+.62*k; rr = float(np.interp(h, (body+.4*k, tip-.3), (r*.55, .1))); p, d, o = on_round(c, rr, TAU*i/4+.8); box(p, d, h, h+.55, .14, .14, GLASS, False)
    lathe(c, [(.1, tip-.35), (.2, tip-.2), (.2, tip-.05), (0, tip+.05)], 8, TRIM)


bell(ARM, 3.35, 3.4, 5.6, 10.1, 19.8, 10)
for s in SMALL: bell(s, 1.95, 2.4, 5.0, 8.2, 14.0, 7, True, 0)
for s in SOUTH: bell(s, 2.6, 3.4, 5.0, 8.9, 17.4, 9, True, 0)

# ---------------------------------------------------------------- the stairs before the main tower, facing the courtyard to the south
x, z = MAIN
CURVE = [p for p in FOOT if -1545 < p[0] < -1526.5 and -600 < p[1] < -585]
for u, v in zip(CURVE, CURVE[1:]): quad(P(u[0], TER-.28, u[1]), P(v[0], TER-.28, v[1]), P(x, TER-.28, z), P(x, TER-.28, z), stone.FLOOR if 'stone' in globals() else FLOOR, (0, 1, 0))
flight((-1528.4, -572.5), (-1528.8, -584.8), 0, TER-.3, 2.3, (-1, 0)); lamp(-1529.4, -571.6, 0)      # along the long gallery up to the terrace
flight((-1565.0, -592.3), (-1555.2, -592.3), 0, UP+.3, 2.0, (0, 1)); lamp(-1554.4, -592.0, UP+.9)      # up to the west tower
box((x-1.2, z+7.3), (1, 0), 5.9, 10.4, 3.4, 2.0, STONE); window(np.array((x-1.9, z+8.3)), np.array((1.0, 0)), np.array((0, 1.0)), .6, 7.3, 1.9); window(np.array((x-.5, z+8.3)), np.array((1.0, 0)), np.array((0, 1.0)), .6, 7.3, 1.9)
flight((x+4.9, z+8.3), (x+.5, z+8.3), 5.9, 10.3, 1.6, (0, 1)); flight((x-7.3, z+8.3), (x-2.9, z+8.3), 5.9, 10.3, 1.6, (0, 1))
for dx, h in ((-2.9, 10.3), (.5, 10.3)):
    lamp(x+dx, z+(10.0 if h < 7 else 8.2), h+1.2)

# lamps along the courtyards
for px, pz in ((-1540, -588), (-1530, -575), (-1530, -560), (-1506, -500), (-1494, -482), (-1504, -472)): lamp(px, pz, 0)

# the three parts stand on their own ground: the north courtyard lies lowest, so that its roof walk meets the terrace by the church
NORTH, MIDDLE, SOUTHERN = -7.0, -1.3, -2.6
for i in range(0, len(V), 3):
    x, z = sum(q[0] for q in V[i:i+3])/3, sum(q[2] for q in V[i:i+3])/3; small = any(math.hypot(x-c[0], z-c[1]) < 3.2 for c in SMALL)
    k = MIDDLE if small else NORTH if z < -550.5 else SOUTHERN if z > -511.5 and x > -1517.3 else MIDDLE
    V[i:i+3] = [(q[0], q[1]+k, q[2]) for q in V[i:i+3]]

save('bastion_base', (((-1548, -560, 14), (-1528, -598, 14)), ((-1440, -540, 45), (-1522, -540, 4)), ((-1560, -440, 40), (-1500, -500, 4))), (-1525, -540))
