"""Krisztinaváros parish church (Our Lady of the Snows), after photographs: ochre walls with stone pilasters and arched
windows with green louvres, a rounded apse, a steep dark roof and one tower over the front with a clock and a green
onion spire. The walls are replaced; monuments.py keeps a low flat core inside."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, save
import classical
from classical import wall, arch

random.seed(53)
OCHRE, STONE, ROOF, ROOF2 = (.80, .62, .30), (.82, .76, .63), (.30, .20, .18), (.36, .25, .21)
GREEN, COPPER, DARK, GOLD, WHITE = (.20, .34, .26), (.30, .52, .44), (.14, .13, .14), (.80, .66, .28), (.90, .89, .84)
up = (0, 1, 0)
RING = [(-1792.8, 76.2), (-1792.6, 73.5), (-1791.6, 70.8), (-1789.7, 68.5), (-1787.4, 67.2), (-1784.5, 66.5), (-1782.5, 68.2),
        (-1769.1, 52.6), (-1754.1, 65.5), (-1765.2, 78.5), (-1763.6, 79.9), (-1765.2, 81.8), (-1765.3, 84.3), (-1766.3, 86.9),
        (-1768.2, 89.3), (-1770.8, 91.3), (-1773.2, 92.3), (-1774.1, 91.5), (-1775.1, 91.9), (-1776.2, 91.4), (-1780.7, 96.8),
        (-1782.6, 97.3), (-1784.9, 97.0), (-1787.4, 96.1), (-1789.9, 94.6), (-1792.0, 92.3), (-1793.1, 90.1), (-1793.1, 88.3),
        (-1792.6, 87.7), (-1800.5, 81.5), (-1796.7, 76.7), (-1794.5, 78.4)]
H = 13.0
A, B = np.array((-1769.1, 52.6)), np.array((-1754.1, 65.5))                     # the front
F = (A+B)/2; e = (B-A)/np.linalg.norm(B-A); d = np.array((e[1], -e[0])); d = d if d[1] < 0 else -d   # d looks out of the front


def inside(p):
    x, z = p; r = False
    for (ax, az), (bx, bz) in zip(RING, RING[1:]+RING[:1]):
        if (az > z) != (bz > z) and x < ax+(bx-ax)*(z-az)/(bz-az): r = not r
    return r


def outward(a, b):
    v = (b-a)/np.linalg.norm(b-a); n = np.array((v[1], -v[0]))
    return -n if inside((a+b)/2+n*.3) else n


def window(w, u, sill, spring, r):
    arch(w, u, sill-.25, spring, r+.28, STONE, .04); arch(w, u, sill, spring, r, GREEN, .08)
    for h in np.arange(sill+.3, spring, .42): w.rect(u-r+.08, u+r-.08, h, h+.07, DARK, .1)
    w.slab(u-r-.35, u+r+.35, sill-.45, sill-.2, STONE, .22)


def front(a, b):
    w = wall(a, b, outward(a, b), .2); L = w.L
    w.rect(-.2, L+.2, -2.0, H, OCHRE, 0); w.slab(-.2, L+.2, -2.0, 1.2, STONE, .12)
    w.slab(-.3, L+.3, H-1.0, H-.6, STONE, .2); w.slab(-.4, L+.4, H-.45, H+.1, STONE, .45)
    return w, L


def lathe(c, h0, prof, col, seg=8, turn=math.pi/8):
    """A round or many-sided body about the upright axis at c: prof = [(radius, height)]."""
    pt = lambda r, h, k: P(c[0]+r*math.cos(turn+k*2*math.pi/seg), h0+h, c[1]+r*math.sin(turn+k*2*math.pi/seg))
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for k in range(seg):
            m = turn+(k+.5)*2*math.pi/seg
            quad(pt(r0, y0, k), pt(r0, y0, k+1), pt(r1, y1, k+1), pt(r1, y1, k), col,
                 (math.cos(m)*(y1-y0)+1e-3*math.cos(m), r0-r1, math.sin(m)*(y1-y0)+1e-3*math.sin(m)))


pts = [np.array(q) for q in RING]
for a, b in zip(pts, pts[1:]+pts[:1]):
    w, L = front(a, b)
    if np.allclose(a, A) and np.allclose(b, B): continue
    n = max(1, int(L/3.6)) if L > 2.3 else 0
    for i in range(n):
        window(w, (i+.5)*L/n, 6.2, 9.6, .75); window(w, (i+.5)*L/n, 2.2, 3.4, .5)
    if L > 2.0:
        for u in [i*L/max(n, 1) for i in range(max(n, 1)+1)]:
            w.slab(u-.35, u+.35, 1.2, H-1.0, STONE, .18)

# the front: four pilasters, the door, two niches with statues, windows
w, L = front(A, B); m = L/2
for u in (.5, m-3.0, m+3.0, L-.5):
    w.slab(u-.5, u+.5, 1.2, H-1.0, STONE, .35); w.slab(u-.65, u+.65, H-1.6, H-1.0, STONE, .45)
arch(w, m, 0, 3.3, 1.6, STONE, .1); arch(w, m, 0, 3.0, 1.1, (.26, .16, .10), .15); w.slab(m-.04, m+.04, 0, 3.9, DARK, .18)
w.slab(m-2.0, m+2.0, 5.0, 5.4, STONE, .55)
window(w, m, 6.6, 9.8, .95)
for u in (m-5.2, m+5.2):
    arch(w, u, 6.4, 9.2, .85, STONE, .06); arch(w, u, 6.7, 9.0, .6, (.56, .47, .30), .1); w.slab(u-.7, u+.7, 6.0, 6.4, STONE, .55)
    w.slab(u-.3, u+.3, 6.4, 8.3, WHITE, .45); w.slab(u-.18, u+.18, 8.3, 8.75, WHITE, .42)
    window(w, u, 1.8, 3.2, .55)
for u in (.7, L-.7):                                                             # urns on the corners
    c = np.array((w(u, 0, -.4)[0], w(u, 0, -.4)[2])); lathe(c, H, [(.5, 0), (.5, .8), (.25, 1.1), (.55, 1.7), (.3, 2.2), (.02, 2.8)], STONE, 8)

# the roof: every eave edge rises to the nearest point of the ridge; over the front it becomes the gable
R0, R1 = F, F-d*30.0
def ridge(p): t = np.clip(np.dot(p-R0, R1-R0)/np.dot(R1-R0, R1-R0), 0, 1); return R0+(R1-R0)*t
for k, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
    ra, rb = ridge(a), ridge(b); n = outward(a, b); gable = np.allclose(a, A) and np.allclose(b, B)
    col = OCHRE if gable else (ROOF if k % 2 else ROOF2)
    quad(P(a[0], H, a[1]), P(b[0], H, b[1]), P(rb[0], H+6.5, rb[1]), P(ra[0], H+6.5, ra[1]), col, (n[0], 0 if gable else .9, n[1]))
for a, b in ((A, F), (F, B)):                                                   # stone coping up the gable
    pa, pb = (a, H+(6.5 if a is F else 0)), (b, H+(6.5 if b is F else 0))
    q = lambda p, h, o: P(p[0]+d[0]*o, h, p[1]+d[1]*o)
    quad(q(pa[0], pa[1], .5), q(pb[0], pb[1], .5), q(pb[0], pb[1]+.5, .5), q(pa[0], pa[1]+.5, .5), STONE, (d[0], 0, d[1]))
    quad(q(pa[0], pa[1]+.5, .5), q(pb[0], pb[1]+.5, .5), q(pb[0], pb[1]+.5, -.2), q(pa[0], pa[1]+.5, -.2), STONE, up)

# the tower
T = F-d*3.4; h_ = 3.3
C = [T+e*h_+d*h_, T-e*h_+d*h_, T-e*h_-d*h_, T+e*h_-d*h_]
for a, b in zip(C, C[1:]+C[:1]):
    n = (a+b)/2-T; n /= np.linalg.norm(n); w = wall(a, b, n, 0.0); L = w.L; m = L/2
    w.rect(0, L, 12.0, 25.5, OCHRE, 0)
    for u in (.45, L-.45): w.slab(u-.45, u+.45, 12.0, 24.6, STONE, .2)
    w.slab(-.3, L+.3, 17.4, 18.0, STONE, .35); w.slab(-.45, L+.45, 24.6, 25.5, STONE, .5)
    window(w, m, 19.0, 21.2, .9)
    seg = 24; ch = 23.4
    for r, col, o in ((1.05, GOLD, .25), (.9, WHITE, .28)):
        for i in range(seg):
            t0, t1 = 2*math.pi*i/seg, 2*math.pi*(i+1)/seg
            q = w(m+r*math.cos(t0), ch+r*math.sin(t0), o); s = w(m+r*math.cos(t1), ch+r*math.sin(t1), o)
            quad(w(m, ch, o), q, s, s, col, classical.O(w))
    w.rect(m-.05, m+.05, ch, ch+.7, DARK, .3); w.rect(m, m+.55, ch-.05, ch+.05, DARK, .3)
lathe(T, 25.5, [(4.6, 0), (3.6, .5), (3.0, 1.2), (3.3, 2.2), (3.0, 3.2), (1.9, 4.0), (1.5, 4.4)], COPPER, 8)
lathe(T, 29.9, [(1.35, 0), (1.35, 1.8)], OCHRE, 8); lathe(T, 30.2, [(1.4, 0), (1.4, .2)], STONE, 8)
for k in range(4):
    t = k*math.pi/2+math.atan2(d[1], d[0]); n = np.array((math.cos(t), math.sin(t))); s = np.array((-n[1], n[0]))
    q = T+n*1.3; w = wall(q-s*.4, q+s*.4, n, 0.0); arch(w, w.L/2, 30.3, 31.1, .32, DARK, .04)
lathe(T, 31.7, [(1.9, 0), (1.4, .4), (1.7, 1.1), (1.3, 1.9), (.45, 2.8), (.2, 4.0), (.06, 5.2)], COPPER, 8)
lathe(T, 36.9, [(.05, 0), (.32, .3), (.05, .6)], GOLD, 8)
lathe(T, 37.5, [(.07, 0), (.07, 1.6)], GOLD, 4)
q = lambda s, h: P(T[0]+e[0]*s, h, T[1]+e[1]*s)
for sgn in (1, -1): quad(q(-.55, 38.4), q(.55, 38.4), q(.55, 38.55), q(-.55, 38.55), GOLD, (sgn*d[0], 0, sgn*d[1]))

v = lambda a, b, h: (F[0]+d[0]*a+e[0]*b, F[1]+d[1]*a+e[1]*b, h)
save('havas', [(v(55, -30, 22), tuple(F-d*14)+(14,)), (v(-25, 50, 25), tuple(F-d*18)+(12,))], tuple(F-d*18))
