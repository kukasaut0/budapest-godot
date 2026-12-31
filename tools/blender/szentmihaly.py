"""The church of Saint Michael on Váci utca, after photographs: a grey Baroque front with four white pilasters,
saints in niches, a group over the portal, a broken curved pediment, and the tower with its clock gables."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.72, .71, .68), (.60, .59, .57), (.90, .89, .85), (.62, .55, .42)
classical.FRAME, classical.DOOR = (.62, .60, .55), (.16, .11, .08)
from classical import *

TILE, CARVED, LOUVRE, IRON, DIAL = (.55, .30, .22), (.55, .53, .50), (.30, .20, .14), (.18, .17, .16), (.93, .91, .84)
A, B, C, D = np.array((-20.05, 770.05)), np.array((-12.15, 782.35)), np.array((-58.2, 806.1)), np.array((-64.3, 795.1))
MID = (A+B+C+D)/4
ST, WH = classical.STONE, classical.WHITE


def side(a, b, F=.35): return wall(a, b, (a+b)/2-MID, F)


def curve(w, pts, e0, e1, th, col):
    """a moulding along the points (u, h): its face at e1, its top reaching back to e0"""
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        quad(w(u0, h0, e1), w(u1, h1, e1), w(u1, h1+th, e1), w(u0, h0+th, e1), col, O(w))
        quad(w(u0, h0+th, e0), w(u1, h1+th, e0), w(u1, h1+th, e1), w(u0, h0+th, e1), col, (0, 1, 0))


def under(w, pts, base, e, col):
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        quad(w(u0, base, e), w(u1, base, e), w(u1, h1, e), w(u0, h0, e), col, O(w))


# the front
w = side(A, B); L = w.L; c = L/2
w.rect(0, L, -2.5, 14.2, ST, 0); w.slab(-.2, L+.2, -2.5, 1.4, classical.BASE, .35)
for u in (c-6.5, c-2.65, c+2.65, c+6.5):
    w.slab(u-.75, u+.75, 1.4, 2.6, WH, .42); w.slab(u-.55, u+.55, 2.6, 11.7, WH, .3)
    w.slab(u-.65, u+.65, 11.7, 12.3, CARVED, .42); w.slab(u-.8, u+.8, 12.3, 12.65, WH, .55)
entablature(w, -.3, L+.3, 12.6, 14.2)
# the portal and the group over it
arch(w, c, .1, 3.3, 1.1, classical.DOOR, .12); archivolt(w, c, 3.3, 1.1, .3, .3)
w.slab(c-.03, c+.03, .1, 3.9, IRON, .16)
for s in (-1, 1):
    column(w, c+s*1.65, .9, 4.6, .22, .4); w.slab(c+s*1.65-.4, c+s*1.65+.4, -.3, .9, classical.BASE, .8)
    w.slab(c+s*1.65-.45, c+s*1.65+.45, 4.6, 5.1, WH, .85)
    curve(w, [(c+s*2.1, 5.1), (c+s*1.4, 5.25), (c+s*.75, 5.8)], .1, .75, .25, WH)
    statue(xz(w, c+s*1.55, .65), 5.45, .95, WH)
w.slab(c-2.1, c+2.1, 4.75, 5.1, WH, .5)
box(xz(w, c, .45), w.d, 5.1, 5.8, .9, .6, WH); statue(xz(w, c, .55), 5.8, 2.0, WH)
# the tall middle niche
arch(w, c, 6.0, 9.9, 1.45, classical.SHADE, .08); archivolt(w, c, 9.9, 1.45, .28, .24)
for s in (-1, 1): w.slab(c+s*1.45-.14, c+s*1.45+.14, 5.1, 9.9, WH, .2)
# the saints either side
for u in (c-4.55, c+4.55):
    arch(w, u, 4.9, 7.6, .9, classical.SHADE, .1); archivolt(w, u, 7.6, .9, .22, .26)
    for s in (-1, 1): w.slab(u+s*.9, u+s*1.2, 4.9, 7.6, WH, .22)
    w.slab(u-1.35, u+1.35, 4.55, 4.9, WH, .6); statue(xz(w, u, .45), 4.9, 2.1, WH)
    for k, half in enumerate((.35, .65, .95, 1.15)): w.slab(u-half, u+half, 3.2+k*.34, 3.54+k*.34, CARVED, .2+k*.08)
    curve(w, [(u-1.3, 8.9), (u-.7, 8.95), (u, 9.45), (u+.7, 8.95), (u+1.3, 8.9)], 0, .45, .22, WH)
    statue(xz(w, u, .25), 9.7, .9, CARVED)
# the broken pediment with the arms, and the parapet with its angels
for s in (-1, 1):
    pts = [(c+s*x, 14.2+2.3*math.sqrt(max(0, 1-(x/4.3)**2))*.9+.25) for x in np.linspace(4.2, 1.0, 9)]
    curve(w, pts, -.2, .85, .42, WH); under(w, pts, 14.2, .25, ST)
    statue(xz(w, c+s*3.1, .5), pts[4][1]+.2, 1.25, WH)
w.rect(c-1.1, c+1.1, 14.2, 16.5, ST, .24)
w.slab(c-.75, c+.75, 14.6, 15.9, CARVED, .5); w.slab(c-.4, c+.4, 15.9, 16.4, CARVED, .45)
for u0, u1 in ((0, c-4.3), (c+4.3, L)): w.rect(u0, u1, 14.2, 15.9, ST, .1); w.slab(u0-.2, u1+.2, 15.9, 16.3, WH, .5)
for u in (.7, L-.7):
    box(xz(w, u, -.1), w.d, 14.2, 17.6, 1.3, 1.3, WH); box(xz(w, u, -.1), w.d, 17.6, 17.9, 1.7, 1.7, WH)
    statue(xz(w, u, -.1), 17.9, 1.7, WH)

# the tower over the front
f0, f1 = (A+B)/2, (C+D)/2; ax = (f1-f0)/np.linalg.norm(f1-f0); dx = (B-A)/np.linalg.norm(B-A)


def faces(half, depth):
    T = f0+ax*(half+depth)
    k = [T+dx*x*half+ax*y*half for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return T, [wall(k[i], k[(i+1) % 4], (k[i]+k[(i+1) % 4])/2-T, 0) for i in range(4)]


T, F = faces(2.9, .1)
for v in F:
    n = v.L; m = n/2
    v.rect(0, n, 12.0, 22.6, ST, 0)
    for u in (.4, n-.4): v.slab(u-.4, u+.4, 15.0, 21.6, WH, .2)
    v.rect(m-.8, m+.8, 17.0, 19.3, WH, .08); v.rect(m-.6, m+.6, 17.2, 19.1, LOUVRE, .12)
    for k, half in enumerate((.3, .7, .95, .7)): v.slab(m-half, m+half, 20.3+k*.32, 20.62+k*.32, CARVED, .28)
    v.slab(-.2, n+.2, 21.6, 22.1, WH, .25); v.slab(-.5, n+.5, 22.1, 22.6, WH, .55)
# the volutes from the parapet up to the tower
v = side(A, B, -.5)
for s in (-1, 1):
    pts = [(c+s*(2.85+3.0*t), 16.2+4.6*(1-t)**2.2) for t in np.linspace(1, 0, 9)]
    curve(v, pts, -.6, .15, .4, WH); under(v, pts, 14.2, 0, ST)

_, F = faces(2.55, .45)
for v in F:
    n = v.L; m = n/2
    v.rect(0, n, 22.6, 30.2, ST, 0)
    arched(v, m, 24.3, 4.2, 1.6, 0)
    for y in np.arange(24.4, 27.7, .28): v.slab(m-.75, m+.75, y, y+.16, LOUVRE, .14)
    for u in (.4, n-.4):
        v.slab(u-.35, u+.35, 22.6, 29.0, WH, .2); v.slab(u-.48, u+.48, 29.0, 29.6, CARVED, .32)
    v.slab(-.2, n+.2, 29.6, 30.2, WH, .3)
    # the gable with the clock
    pts = [(u, 30.2+.5+1.9*math.exp(-((u-m)/1.35)**4)) for u in np.linspace(-.2, n+.2, 15)]
    under(v, pts, 30.2, .12, ST); curve(v, pts, -.3, .5, .3, WH)
    ring = [(m+.85*math.cos(a), 31.15+.85*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)]
    for (u0, h0), (u1, h1) in zip(ring, ring[1:]):
        quad(v(m, 31.15, .24), v(u0, h0, .24), v(u1, h1, .24), v(u1, h1, .24), DIAL, O(v))
    v.slab(m-.05, m+.05, 31.15, 31.85, IRON, .28); v.slab(m, m+.5, 31.1, 31.2, IRON, .28)

# the cap and the cross
T = f0+ax*3.0; k = [T+dx*x*2.6+ax*y*2.6 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def V(p, h): return P(p[0], h, p[1])
for i in range(4):
    a, b = k[i], k[(i+1) % 4]; m = (a+b)/2-T
    quad(V(a, 30.6), V(b, 30.6), V(T, 33.0), V(T, 33.0), (.45, .44, .42), (m[0], 2, m[1]))
box(tuple(T), tuple(dx), 32.8, 34.6, .12, .12, IRON); box(tuple(T), tuple(dx), 33.9, 34.05, .8, .12, IRON)

# the nave: sides, back, roof
EAVE = 13.4
for a, b, n in ((B, C, 6), (C, D, 0), (D, A, 6)):
    v = side(a, b); n_ = v.L
    v.rect(0, n_, -2.5, EAVE, ST, 0); v.slab(0, n_, -2.5, 4.4, classical.SHADE, .1)
    v.slab(0, n_, 4.4, 4.7, WH, .25); v.slab(0, n_, EAVE-.5, EAVE, WH, .3); v.slab(0, n_, EAVE, EAVE+.35, WH, .6)
    for i in range(n):
        u = (i+.5)*n_/n
        arched(v, u, 5.6, 6.4, 1.9, 0)
        v.slab(i*n_/n+.15, i*n_/n+.75, 4.7, EAVE-.5, WH, .14)
r0, r1 = f0+ax*5.8, f1-ax*4.0
for a, b in ((B, C), (D, A)):
    ra, rb = (r0, r1) if a is B else (r1, r0); m = (a+b)/2-MID
    v = side(a, b, .8); ea, eb = v(0, 0, 0), v(v.L, 0, 0)
    quad(V((ea[0], ea[2]), EAVE+.35), V((eb[0], eb[2]), EAVE+.35), V(rb, 17.6), V(ra, 17.6), TILE, (m[0], 8, m[1]))
quad(V(C, EAVE+.35), V(D, EAVE+.35), V(r1, 17.6), V(r1, 17.6), TILE, (ax[0], 1, ax[1]))
quad(V(A, EAVE+.35), V(B, EAVE+.35), V(r0, 17.6), V(r0, 17.6), TILE, (-ax[0], 1, -ax[1]))

save('szentmihaly', [((48, 743, 14), (-18, 777, 17)), ((15, 830, 30), (-30, 788, 14)), ((8, 766, 3), (-17, 777, 17))], centre=(-38, 788))
