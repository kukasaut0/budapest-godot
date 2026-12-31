"""The church of Saint Francis of Assisi on Bakáts tér (Ybl), after photographs: orange brick dressed with grey stone,
a tall front tower over a gabled porch with a slate spire between two turrets, aisles, transept and apse."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, save, jit, lathe, P
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.66, .66, .63), (.52, .52, .50), (.74, .73, .70), (.55, .55, .53)
classical.FRAME, classical.DOOR = (.25, .22, .20), (.14, .10, .07)
from classical import *

ST, WH = classical.STONE, classical.WHITE
BRICK, SLATE, ZINC, GOLD = (.74, .40, .22), (.30, .23, .25), (.50, .53, .56), (.80, .62, .22)
O0, U, V = np.array((886.0, 1590.0)), np.array((.866, -.5)), np.array((.5, .866))
C = 2.85


def L2(s, t): return O0+U*s+V*t
def H(s, t, h): p = L2(s, t); return P(p[0], h, p[1])
def out(ds, dt): v = U*ds+V*dt; return (v[0], 0, v[1])


def side(p0, p1, o):
    a, b = L2(*p0), L2(*p1); v = U*o[0]+V*o[1]
    return wall(a, b, tuple(v/np.linalg.norm(v)), .1)


def brickwall(p0, p1, o, eave, windows=True, sill=4.0):
    w = side(p0, p1, o); L = w.L
    w.rect(0, L, 0, eave, BRICK, 0)
    w.slab(0, L, 0, 1.4, ST, .22); w.slab(0, L, eave-.5, eave, WH, .3); w.slab(0, L, eave-1.0, eave-.8, WH, .14)
    for u in np.arange(.3, L-.2, .6): w.slab(u-.09, u+.09, eave-.8, eave-.5, WH, .2)
    n = int(round(L/5.0))
    if windows and n:
        p = L/n
        for i in range(n):
            u = (i+.5)*p
            arched(w, u, sill, min(eave-sill-2.0, 6.0), 1.7, 0); archivolt(w, u, sill+min(eave-sill-2.0, 6.0)-.85, 1.1, .3, .2)
        for i in range(n+1):
            u = min(max(i*p, .35), L-.35)
            w.slab(u-.35, u+.35, 0, eave-2.5, ST, .55); w.slab(u-.3, u+.3, eave-2.5, eave+.4, ST, .3)


def gable(p0, p1, o, eave, peak, wheel=True):
    w = side(p0, p1, o); L = w.L; c = L/2
    quad(w(0, eave, 0), w(L, eave, 0), w(c+.1, peak, 0), w(c-.1, peak, 0), BRICK, O(w))
    for s in (-1, 1):
        a = (c+s*c, eave)
        quad(w(a[0], a[1]-.35, .3), w(c, peak-.35, .3), w(c, peak+.35, .3), w(a[0], a[1]+.35, .3), WH, O(w))
    if wheel:
        for r, col, e in ((1.35, WH, .08), (1.0, classical.GLASS, .12)):
            for i in range(16):
                a, b = math.tau*i/16, math.tau*(i+1)/16; h = eave+(peak-eave)*.34
                quad(w(c, h, e), w(c+r*math.cos(a), h+r*math.sin(a), e), w(c+r*math.cos(b), h+r*math.sin(b), e), w(c, h, e), col, O(w))
    w.slab(c-.08, c+.08, peak, peak+1.6, GOLD, .15); w.slab(c-.45, c+.45, peak+1.0, peak+1.15, GOLD, .16)


def ridge_s(s0, s1, t0, t1, eave, peak):
    tm = (t0+t1)/2
    for t, sg in ((t0-.4, -1), (t1+.4, 1)):
        quad(H(s0, t, eave), H(s1, t, eave), H(s1, tm, peak), H(s0, tm, peak), ZINC, (out(0, sg)[0], 1, out(0, sg)[2]))


def ridge_t(t0, t1, s0, s1, eave, peak):
    sm = (s0+s1)/2
    for s, sg in ((s0-.4, -1), (s1+.4, 1)):
        quad(H(s, t0, eave), H(s, t1, eave), H(sm, t1, peak), H(sm, t0, peak), ZINC, (out(sg, 0)[0], 1, out(sg, 0)[2]))


# aisles with their lean-to roofs, and the front walls beside the tower
for t0, t1, sg in ((-8.6, -3.0, -1), (13.7, 8.6, 1)):
    brickwall((7.5, t0), (34, t0), (0, sg), 10.5, True, 3.0)
    quad(H(8, t0+sg*.4, 10.5), H(34, t0+sg*.4, 10.5), H(34, t1, 13.6), H(8, t1, 13.6), ZINC, (out(0, sg)[0], 1.6, out(0, sg)[2]))
    brickwall((7.5, t0), (7.5, t1), (-1, 0), 10.5, True, 3.0)
    w = side((7.5, t0), (7.5, t1), (-1, 0)); quad(w(0, 10.5, 0), w(w.L, 10.5, 0), w(w.L, 13.9, 0), w(w.L-.05, 13.9, 0), BRICK, O(w))
    brickwall((46, t0), (56, t0+(0 if sg < 0 else 0)), (0, sg), 9.0, True, 2.5)
    quad(H(46, t0+sg*.4, 9.0), H(56, t0+sg*.4, 9.0), H(56, t1, 12.0), H(46, t1, 12.0), ZINC, (out(0, sg)[0], 1.6, out(0, sg)[2]))
    brickwall((56, t0), (56, t1), (1, 0), 10.0, False)

# nave, transept and choir
for t, sg in ((-3.0, -1), (8.6, 1)):
    brickwall((8, t), (34, t), (0, sg), 18.0, True, 12.0)
    brickwall((46, t), (56, t), (0, sg), 17.0, True, 9.5)
gable((8, -3.0), (8, 8.6), (-1, 0), 18.0, 23.5, False)
brickwall((8, -3.0), (8, 8.6), (-1, 0), 18.0, False)
ridge_s(8, 40, -3.0, 8.6, 18.0, 23.5)
ridge_s(40, 56, -3.0, 8.6, 17.0, 22.0)
for t, sg in ((-11.5, -1), (16.8, 1)):
    brickwall((34, t), (46, t), (0, sg), 17.0, True, 4.5)
    gable((34, t), (46, t), (0, sg), 17.0, 23.0)
for s, sg in ((34, -1), (46, 1)):
    brickwall((s, -11.5), (s, -3.0), (sg, 0), 17.0, False)
    brickwall((s, 8.6), (s, 16.8), (sg, 0), 17.0, False)
ridge_t(-11.5, 16.8, 34, 46, 17.0, 23.0)

brickwall((56, -3.0), (56, 8.6), (1, 0), 17.0, False)
gable((56, -3.0), (56, 8.6), (1, 0), 17.0, 22.0, False)

# the apse, half an octagon with its half cone
pts = [(56+6.0*math.sin(a), 2.8-6.3*math.cos(a)) for a in np.linspace(0, math.pi, 6)]
for a, b in zip(pts, pts[1:]):
    brickwall(a, b, ((a[0]+b[0])/2-56, (a[1]+b[1])/2-2.8), 15.0, True, 6.0)
    quad(H(a[0], a[1], 15.0), H(b[0], b[1], 15.0), H(56, 2.8, 21.5), H(56, 2.8, 21.5), ZINC, (out(a[0]-56, a[1]-2.8)[0], 4, out(a[0]-56, a[1]-2.8)[2]))


def octagon(s, t, profile, col):
    p = L2(s, t); lathe((p[0], p[1]), profile, 8, col, -math.pi/6+math.pi/8, -math.pi/6+math.pi/8+math.tau)


def cross(s, t, h, k=1.0):
    w = side((s, t-1), (s, t+1), (-1, 0))
    w.slab(1-.09*k, 1+.09*k, h, h+2.2*k, GOLD, -.1); w.slab(1-.6*k, 1+.6*k, h+1.4*k, h+1.58*k, GOLD, -.08)


# the two turrets beside the tower
for t in (-3.0, 8.7):
    octagon(8.0, t, [(1.9, 0), (1.7, 3), (1.6, 23)], BRICK)
    for h in (3, 10.5, 18, 23): octagon(8.0, t, [(1.75, h), (2.0, h+.2), (2.0, h+.5), (1.6, h+.7)], ST)
    octagon(8.0, t, [(1.45, 23), (1.45, 28.4)], ST)
    octagon(8.0, t, [(1.85, 28.4), (1.85, 28.9), (1.5, 29.1), (0.0, 38.5)], SLATE)
    cross(8.0, t, 38.2, .7)

# the tower
T = ((-3.0, C-5.0), (8.5, C-5.0), (8.5, C+5.0), (-3.0, C+5.0))
for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
    a, b = T[i], T[(i+1) % 4]
    w = side(a, b, o); L = w.L; c = L/2; front = o == (-1, 0)
    w.rect(0, L, 0, 45.0, BRICK, 0)
    w.slab(0, L, 0, 1.4, ST, .3)
    for h, th, e in ((13.0, .4, .3), (24.0, .4, .35), (28.4, .7, .55), (38.6, .6, .5), (44.4, .6, .55)):
        w.slab(-.2, L+.2, h, h+th, WH, e)
    for u in np.arange(.9, L-.7, .9):
        w.slab(u-.16, u+.16, 25.4, 27.6, ST, .4); archivolt(w, u+.45, 27.6, .29, .16, .42)
    for u in (.6, L-.6):
        w.slab(u-.75, u+.75, 0, 13.0, ST, .7); w.slab(u-.65, u+.65, 13.0, 29.0, ST, .45); w.slab(u-.55, u+.55, 29.0, 45.0, ST, .25)
    # belfry, clock and gable
    for k in (-1, 0, 1):
        u = c+k*1.75
        arch(w, u, 30.0, 36.4, .65, (.16, .12, .10), .08); archivolt(w, u, 36.4, .65, .3, .25)
        for h in np.arange(30.3, 36.3, .5): w.slab(u-.65, u+.65, h, h+.18, (.45, .33, .25), .14)
        w.slab(u-.95, u-.7, 30.0, 36.4, WH, .3); w.slab(u+.7, u+.95, 30.0, 36.4, WH, .3)
    w.slab(c-2.8, c+2.8, 29.5, 30.0, WH, .4); w.rect(1.2, L-1.2, 39.2, 44.4, ST, .04)
    for r, col, e in ((1.7, WH, .1), (1.35, (.12, .12, .14), .14), (1.1, (.88, .86, .80), .18)):
        for j in range(20):
            x, y = math.tau*j/20, math.tau*(j+1)/20
            quad(w(c, 41.8, e), w(c+r*math.cos(x), 41.8+r*math.sin(x), e), w(c+r*math.cos(y), 41.8+r*math.sin(y), e), w(c, 41.8, e), col, O(w))
    w.slab(c-.07, c+.07, 41.8, 42.8, (.1, .1, .1), .2); w.slab(c, c+.7, 41.74, 41.88, (.1, .1, .1), .2)
    quad(w(.6, 45.0, .15), w(L-.6, 45.0, .15), w(c+.1, 50.0, .15), w(c-.1, 50.0, .15), ST, O(w))
    for s in (-1, 1):
        e0 = c+s*(c-.6)
        quad(w(e0, 44.7, .45), w(c, 49.7, .45), w(c, 50.4, .45), w(e0, 45.4, .45), WH, O(w))
    if front:
        arched(w, c, 15.0, 8.4, 3.0, .05); archivolt(w, c, 21.9, 1.9, .45, .35)
        # the porch: stone, a deep arch, its gable and the saint above
        for d_, half in ((1.5, 3.9),):
            w.slab(c-half, c-2.3, 0, 8.0, ST, d_); w.slab(c+2.3, c+half, 0, 8.0, ST, d_)
            w.rect(c-2.3, c+2.3, 0, 9.6, ST, .9)
        arch(w, c, -.3, 5.6, 2.3, classical.SHADE, .95); arch(w, c, -.3, 5.6, 1.6, classical.DOOR, 1.0)
        for r_, e in ((2.3, 1.55), (1.9, 1.3), (1.6, 1.1)): archivolt(w, c, 5.6, r_, .35, e)
        for u in (-3.3, -2.6, 2.6, 3.3): column(w, c+u, .3, 5.6, .22, 1.75)
        for s in (-1, 1):
            quad(w(c+s*3.9, 8.0, 1.55), w(c, 12.0, 1.55), w(c, 12.6, 1.55), w(c+s*3.9, 8.7, 1.55), WH, O(w))
            quad(w(c+s*3.9, 8.0, 1.45), w(c, 8.0, 1.45), w(c, 12.0, 1.45), w(c+s*3.9, 8.1, 1.45), ST, O(w))
        statue(xz(w, c, .9), 13.6, 2.4, WH)
    else:
        arched(w, c, 15.0, 8.0, 2.4, .05)
# the spire with its corner pinnacles
octagon(2.75, C, [(4.7, 45.0), (4.3, 47.0), (0.0, 66.0)], SLATE)
for a in T:
    s, t = 2.75+(a[0]-2.75)*.9, C+(a[1]-C)*.9
    octagon(s, t, [(.8, 44.8), (.8, 48.0), (1.0, 48.2), (0.0, 52.0)], ST)
cross(2.75, C, 65.6)

save('bakats', [((835, 1625, 28), (893, 1586, 24)), ((850, 1680, 60), (915, 1572, 18)), ((990, 1500, 60), (915, 1572, 14))], centre=(912, 1572))
