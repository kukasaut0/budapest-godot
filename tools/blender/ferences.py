"""The Franciscan church on Ferenciek tere, after photographs: the white and pale yellow front with its portal, niches,
curved middle and gable, the long sides with tall arched windows, the steep roof and the stone tower at the back."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe, tri, P
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.87, .86, .81), (.72, .70, .64), (.86, .77, .54), (.62, .59, .52)
classical.FRAME, classical.DOOR = (.30, .28, .24), (.13, .09, .06)
from classical import *

PLASTER, PALE, ROUGH = classical.STONE, classical.WHITE, classical.BASE
ROOF, TOWER, TOWERD, GILT, FIG = (.25, .21, .19), (.74, .69, .57), (.60, .56, .47), (.83, .66, .28), (.80, .77, .68)
F0, F1 = np.array((125.2, 461.7)), np.array((133.5, 482.0))          # the front, its north and south ends
B0, B1 = np.array((87.3, 476.4)), np.array((95.5, 496.5))
W = float(np.linalg.norm(F1-F0)); D = (F1-F0)/W
OUT = np.array((D[1], -D[0])); BACK = -OUT
EAVE, RIDGE = 13.5, 20.5


def at(u, v): return F0+D*u+BACK*v                                    # u across from the north corner, v back from the front


def cross(p, h, s=1.0, col=GILT):
    box(p, D, h, h+1.7*s, .16*s, .16*s, col); box(p, D, h+1.05*s, h+1.22*s, .9*s, .16*s, col)


def niche(w, u, sill, e):
    arch(w, u, sill, sill+1.7, .65, classical.SHADE, e+.04); archivolt(w, u, sill+1.7, .65, .18, e+.14)
    w.slab(u-.9, u+.9, sill-.25, sill, PALE, e+.4)
    for s in (-1, 1): w.slab(u+s*.65, u+s*.83, sill, sill+1.7, PALE, e+.12)
    statue(xz(w, u, e+.35), sill, .85, FIG)
    w.slab(u-1.0, u+1.0, sill+2.75, sill+2.95, PALE, e+.35)


def pilaster(w, u, h0, h1, e, wd=.8):
    w.slab(u-wd/2, u+wd/2, h0, h1, PALE, e+.2); w.slab(u-wd/2-.12, u+wd/2+.12, h0, h0+.5, PALE, e+.28)
    w.slab(u-wd/2-.15, u+wd/2+.15, h1-.55, h1, PALE, e+.3)


def cornice(w, u0, u1, h, e=0.0):
    w.slab(u0, u1, h, h+.35, PALE, e+.22); w.slab(u0, u1, h+.35, h+.75, PLASTER, e+.5); w.slab(u0, u1, h+.75, h+.9, ROOF, e+.55)


# the long sides and the back
for a, b, o in ((F0, B0, -D), (B1, F1, D), (B0, B1, BACK)):
    w = wall(a, b, o, .2); L = w.L
    w.rect(-.2, L+.2, -2.5, EAVE, PLASTER); w.slab(-.2, L+.2, -2.5, 1.3, ROUGH, .15)
    cornice(w, -.1, L+.1, EAVE-.9)
    n = max(2, int(L/6.0)); step = L/n
    for k in range(n+1): pilaster(w, min(max(k*step, .45), L-.45), 1.3, EAVE-.9, 0)
    for k in range(n):
        u = (k+.5)*step
        arched(w, u, 2.4, 2.2, 1.2); arched(w, u, 6.0, 5.0, 1.8)

# the front: below the main cornice three bays, the middle one a little forward
w = wall(F0, F1, OUT, .2)
w.rect(-.2, W+.2, -2.5, EAVE, PLASTER); w.slab(-.2, W+.2, -2.5, 1.3, ROUGH, .15)
m = W/2
w.slab(m-4.3, m+4.3, 1.3, EAVE-.9, PLASTER, .4)
for u in (.5, 4.2, W-4.2, W-.5): pilaster(w, u, 1.3, EAVE-.9, 0)
for u in (m-4.0, m+4.0): pilaster(w, u, 1.3, EAVE-.9, .4)
cornice(w, -.1, m-4.4, EAVE-.9); cornice(w, m+4.4, W+.1, EAVE-.9)
for u0, u1 in ((m-4.5, m-2.2), (m+2.2, m+4.5)): cornice(w, u0, u1, EAVE-.9, .4)
# the cornice bows up over the middle window
for k in range(12):
    a0, a1 = math.pi*k/12, math.pi*(k+1)/12
    q = lambda r, t, e: w(m-2.2*math.cos(t), EAVE-.9+1.5*math.sin(t)+r, e)
    quad(q(0, a0, .95), q(0, a1, .95), q(.75, a1, .95), q(.75, a0, .95), PALE, O(w))
    quad(q(.75, a0, .95), q(.75, a1, .95), q(.75, a1, .2), q(.75, a0, .2), ROOF, (0, 1, 0))
    quad(q(0, a0, .95), q(0, a1, .95), q(0, a1, .2), q(0, a0, .2), PALE, (0, -1, 0))
for u in (2.35, W-2.35):
    square(w, u, 2.6, 1.6, 1.1, hood=True); niche(w, u, 6.6, 0)
arched(w, m, 7.4, 4.9, 2.3, .4)
# the portal: door, iron fanlight, columns, broken pediment, three figures
w.rect(m-1.15, m+1.15, 0, 3.2, classical.DOOR, .46); arch(w, m, 3.2, 3.2, 1.15, (.09, .09, .09), .46)
w.rect(m-.05, m+.05, 0, 3.2, FRAME, .5); archivolt(w, m, 3.2, 1.15, .35, .6)
for u in (m-2.35, m-1.7, m+1.7, m+2.35): column(w, u, .9, 4.7, .2, .85)
for s in (-1, 1): w.slab(m+s*1.45, m+s*2.65, -2.5, .9, ROUGH, 1.2)
w.slab(m-2.8, m+2.8, 4.7, 5.1, PALE, 1.1); w.slab(m-2.95, m+2.95, 5.1, 5.35, PLASTER, 1.3)
w.slab(m-.5, m+.5, 4.45, 5.6, PALE, 1.35)
for u, h, s in ((m-2.0, 5.35, .85), (m, 5.6, 1.0), (m+2.0, 5.35, .85)): statue(xz(w, u, 1.0), h, s, FIG)

# the gable above: a middle piece with its own pediment, volutes down to the corners
g = wall(F0, F1, OUT, .2)
top = EAVE+5.6
g.rect(m-4.3, m+4.3, EAVE, top, PLASTER, .2)
for u in (m-3.9, m-2.3, m+2.3, m+3.9): pilaster(g, u, EAVE+.2, top-.7, .2, .6)
cornice(g, m-4.6, m+4.6, top-.7, .2)
niche(g, m, EAVE+1.4, .3)
for s in (-1, 1):
    pts = [(m+s*(4.3+(W/2-4.3)*k/10), EAVE+4.2*(1-k/10)**2.2+.35*math.sin(math.pi*k/10)) for k in range(11)]
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        quad(g(u0, EAVE, .2), g(u1, EAVE, .2), g(u1, h1, .2), g(u0, h0, .2), PLASTER, O(g))
        quad(g(u0, h0, .55), g(u1, h1, .55), g(u1, h1+.35, .55), g(u0, h0+.35, .55), PALE, O(g))
        quad(g(u0, h0+.35, .55), g(u1, h1+.35, .55), g(u1, h1+.35, 0), g(u0, h0+.35, 0), ROOF, (0, 1, 0))
    lathe(xz(g, m+s*4.55, .3), [(.1, EAVE+4.0), (.55, EAVE+4.4), (.6, EAVE+4.8), (.2, EAVE+5.15)], 10, PALE)
    statue(xz(g, m+s*(W/2-.6), .2), EAVE, .95, FIG); statue(xz(g, m+s*4.2, .3), top, .8, FIG)
peak = top+2.9
tri(g(m-3.2, top, .3), g(m+3.2, top, .3), g(m, peak, .3), PLASTER)
for s in (-1, 1):
    a, b = g(m+s*3.4, top, .7), g(m, peak+.15, .7); c, d = g(m, peak+.55, .7), g(m+s*3.4, top+.35, .7)
    quad(a, b, c, d, PALE, O(g)); quad(d, c, g(m, peak+.55, 0), g(m+s*3.4, top+.35, 0), ROOF, (0, 1, 0))
lathe(xz(g, m, .45), [(0, top+.8), (.4, top+1.15), (0, top+1.5)], 8, GILT)
cross(xz(g, m, .3), peak+.5)
for u in (m-4.2, m+4.2): urn(xz(g, u, .3), top, .6)

# the roof: two slopes, the gable at the back, a half hip over the chancel
o = .8
for side, sg in ((0.0, -1), (W, 1)):
    e0, e1 = at(side+sg*o, .2), at(side+sg*o, 40.7)
    r0, r1 = at(W/2, .2), at(W/2, 34.0)
    quad(P(e0[0], EAVE, e0[1]), P(e1[0], EAVE, e1[1]), P(r1[0], RIDGE, r1[1]), P(r0[0], RIDGE, r0[1]), ROOF, (D[0]*sg, .8, D[1]*sg))
    for v in (7.0, 14.0, 21.0, 28.0):                                  # small dormers
        p = at(W/2+sg*W*.33, v); h = EAVE+(RIDGE-EAVE)*.34
        box(p, BACK, h, h+.55, .7, .8, PLASTER); box(p, BACK, h+.55, h+.72, .95, 1.0, ROOF)
a, b, r1 = at(-o, 40.7), at(W+o, 40.7), at(W/2, 34.0)
tri(P(a[0], EAVE, a[1]), P(b[0], EAVE, b[1]), P(r1[0], RIDGE, r1[1]), ROOF)
a, b, r0 = at(0, .2), at(W, .2), at(W/2, .2)
tri(P(a[0], EAVE, a[1]), P(b[0], EAVE, b[1]), P(r0[0], RIDGE, r0[1]), PLASTER)

# the tower, on the south side by the chancel
C = at(W-3.6, 33.5)
box(C, D, -2.5, 23.0, 6.4, 6.4, PLASTER)


def stage(h0, h1, half, sill, wh, wd):
    box(C, D, h0, h1, half*2, half*2, TOWER)
    for o_, d_ in ((OUT, D), (-OUT, D), (D, BACK), (-D, BACK)):
        a = C+o_*half-d_*half; b = C+o_*half+d_*half
        s = wall(a, b, o_, .02)
        arched(s, half, sill, wh, wd)
        for u in (.35, half*2-.35): pilaster(s, u, h0, h1, 0, .55)
        cornice(s, -.3, half*2+.3, h1-.6)
    for sx in (-1, 1):
        for sz in (-1, 1): urn(tuple(C+D*sx*half+BACK*sz*half), h1+.2, .75)


stage(23.0, 30.0, 2.8, 24.2, 4.4, 1.7)
stage(30.2, 35.6, 2.1, 31.0, 3.3, 1.1)
c = tuple(C)
lathe(c, [(2.5, 35.6), (2.2, 36.3), (1.5, 37.2), (1.35, 37.6), (1.35, 40.4), (1.75, 40.6), (1.6, 41.0), (1.0, 42.0), (.8, 42.5)], 8, TOWER)
for k in range(8):
    t = math.tau*(k+.5)/8; q = C+np.array((math.cos(t), math.sin(t)))*1.3
    box(q, D, 37.9, 39.9, .3, .3, (.10, .10, .10))
lathe(c, [(.95, 42.5), (.55, 45.5), (.16, 49.5), (.1, 50.0)], 8, TOWERD)
lathe(c, [(0, 49.8), (.42, 50.2), (0, 50.6)], 10, GILT)
cross(c, 50.5, 1.2)

mid = at(W/2, 20)
save('ferences', [((175, 430, 14), (118, 476, 14)), ((165, 490, 4), (125, 472, 11)), ((100, 430, 30), (105, 478, 16))], centre=tuple(mid))
