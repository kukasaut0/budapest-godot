"""Erkel Theatre on II. János Pál pápa tér, after photographs: a bowed travertine front with a long canopy over glass
doors, eight tall windows, a strip of small ones and the name above them; plain white wings and stage tower behind."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from stone import jit, quad, P, save
import classical
from classical import wall

random.seed(51)
TRAV, WHITE, FRAME, DARK = (.74, .70, .62), (.82, .81, .78), (.30, .31, .32), (.16, .18, .20)
GLASS, LEAD, POSTER = classical.GLASS, (.42, .43, .44), [(.20, .22, .30), (.34, .16, .15), (.14, .15, .17)]
up = (0, 1, 0)
TOWER = [(1634.2, 95.8), (1669.3, 82.9), (1682.9, 119.6), (1646.6, 132.7)]
ARC = [(1610.0, 44.5), (1631.2, 32.3), (1642.7, 28.8), (1655.3, 27.6)]
HOUSE = [(1655.3, 27.6), (1655.9, 30.9), (1663.8, 30.6), (1664.2, 35.5), (1666.6, 35.4), (1667.0, 41.4), (1672.6, 41.0),
         (1673.2, 53.1), (1669.3, 53.3), (1669.7, 59.6), (1662.9, 60.1), (1663.4, 76.5), (1672.8, 75.8), (1673.2, 82.5),
         (1634.1, 95.7), (1630.8, 98.4), (1626.4, 92.6), (1633.4, 87.7), (1623.3, 73.1), (1617.0, 77.5), (1614.9, 74.3),
         (1611.3, 76.7), (1605.2, 67.0), (1608.4, 64.9), (1605.0, 59.3), (1607.6, 57.6), (1604.5, 52.3), (1611.4, 47.5),
         (1610.0, 44.5)]


def cap(ring, h, col):
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in ring]]):
        a, b, c = (P(ring[i][0], h, ring[i][1]) for i in t); quad(a, b, c, c, col, up)


def inside(p, ring):
    x, z = p; r = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:]+ring[:1]):
        if (az > z) != (bz > z) and x < ax+(bx-ax)*(z-az)/(bz-az): r = not r
    return r


def plain(ring, a, b, h0, h1, col, rows):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); n = np.array((d[1], -d[0]))
    if inside((a+b)/2+n*.2, ring): n = -n
    w = wall(a, b, n, .3); L = w.L
    w.rect(-.3, L+.3, h0, h1, col, 0); w.slab(-.35, L+.35, h1-.35, h1+.15, LEAD if col is WHITE else WHITE, .12)
    n_ = int((L-1.0)/2.3)
    if n_ < 1: return
    p = L/n_
    for h in rows:
        for k in range(n_):
            u = (k+.5)*p; w.rect(u-.5, u+.5, h, h+1.5, FRAME, .03); w.rect(u-.42, u+.42, h+.08, h+1.42, GLASS, .05)


for ring, h, col, rows in ((HOUSE, 16.6, WHITE, (1.3, 5.0, 8.7, 12.4)), (TOWER, 22.6, WHITE, (17.6, 20.0))):
    for a, b in zip(ring, ring[1:]+ring[:1]):
        if a in ARC and b in ARC: continue
        stone_ = ring is HOUSE and (a[1]+b[1])/2 < 61
        plain(ring, a, b, -2.0, h, TRAV if stone_ else col, rows)
    cap(ring, h+.02, LEAD)
cap([(1610.0, 44.5), (1631.2, 32.3), (1642.7, 28.8), (1655.3, 27.6)], 16.6, LEAD)

# the bowed front: a circle through the mapped points, cut into ten bays
A = np.array(ARC); c = np.linalg.lstsq(np.c_[2*A, np.ones(len(A))], (A**2).sum(1), rcond=None)[0]
cx, cz = c[:2]; R = math.sqrt(c[2]+cx*cx+cz*cz)+.35
t0, t1 = (math.atan2(z-cz, x-cx) for x, z in (ARC[0], ARC[-1])); N = 10
pts = [np.array((cx+R*math.cos(t), cz+R*math.sin(t))) for t in np.linspace(t0, t1, N+1)]
LETTERS = {6: 'E', 5: 'R', 4: 'K', 3: 'E', 2: 'L'}                              # u runs right to left seen from the street
for k in range(N):
    a, b = pts[k], pts[k+1]; w = wall(a, b, (a+b)/2-np.array((cx, cz)), .05); L = w.L; m = L/2
    w.rect(-.02, L+.02, -2.0, 16.6, TRAV, 0); w.slab(-.05, L+.05, 16.25, 16.8, WHITE, .2)
    for h in (6.6, 9.0, 11.4, 13.8): w.rect(0, L, h, h+.03, (.60, .57, .50), .01)          # joints between the slabs
    # doors under the canopy
    w.rect(.35, L-.35, 0, 3.9, FRAME, .03); w.rect(.45, L-.45, .1, 3.8, DARK, .05)
    for u in np.linspace(.45, L-.45, 5): w.slab(u-.04, u+.04, .1, 3.8, WHITE, .09)
    w.slab(.45, L-.45, 2.6, 2.7, WHITE, .09); w.slab(-.2, .25, -2.0, 4.1, TRAV, .2)
    w.slab(-.12, L+.12, 4.2, 5.0, WHITE, 2.2)                                              # canopy
    if 1 <= k <= 8:
        w.slab(.45, L-.45, 5.7, 6.0, WHITE, .2); w.rect(.55, L-.55, 6.0, 11.8, FRAME, .03); w.rect(.65, L-.65, 6.1, 11.7, GLASS, .05)
        for u in np.linspace(.65, L-.65, 4)[1:-1]: w.rect(u-.04, u+.04, 6.1, 11.7, WHITE, .07)
        w.rect(m-.8, m+.8, 6.5, 10.9, POSTER[k % 3], .09); w.slab(-.14, .14, 5.7, 12.2, TRAV, .28)
        w.rect(.4, L-.4, 14.5, 15.7, FRAME, .03); w.rect(.5, L-.5, 14.6, 15.6, GLASS, .05)
        for u in np.linspace(.5, L-.5, 4)[1:-1]: w.rect(u-.04, u+.04, 14.6, 15.6, WHITE, .07)
    ch = LETTERS.get(k)
    if ch:
        def bar(x0, y0, x1, y1):
            d = np.array((x1-x0, y1-y0), float); n = np.array((-d[1], d[0]))/np.linalg.norm(d)*.11
            quad(w(m-x0+n[0], 12.5+y0+n[1], .12), w(m-x1+n[0], 12.5+y1+n[1], .12),
                 w(m-x1-n[0], 12.5+y1-n[1], .12), w(m-x0-n[0], 12.5+y0-n[1], .12), DARK, classical.O(w))
        x, X, Y = -.45, .45, 1.5
        bar(x, 0, x, Y)
        if ch == 'E': bar(x, Y, X, Y); bar(x, Y/2, X-.15, Y/2); bar(x, 0, X, 0)
        if ch == 'L': bar(x, 0, X, 0)
        if ch == 'K': bar(x, Y*.45, X, Y); bar(x+.25, Y*.65, X, 0)
        if ch == 'R': bar(x, Y, X, Y); bar(X, Y, X, Y/2); bar(X, Y/2, x, Y/2); bar(x+.3, Y/2, X, 0)

save('erkel', [((1600, -35, 14), (1636, 45, 7))], (1640, 75))
