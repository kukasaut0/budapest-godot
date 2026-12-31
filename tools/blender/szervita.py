"""The Servite church of Saint Anne on Szervita tér, after photographs: a banded cream front with statues in niches, a
relief over the door, a frieze on modillions, a curved pediment, balustrade and urns, one tower with a green helm."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, lathe, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.80, .73, .58), (.68, .61, .48), (.87, .82, .69), (.62, .57, .47)
classical.FRAME, classical.DOOR = (.55, .50, .40), (.22, .15, .10)
from classical import *

COPPER, TILE, TAN, LOUVRE = (.33, .52, .43), (.55, .30, .22), (.70, .58, .44), (.33, .20, .15)
A, B, C, D = np.array((-126.6, 246.9)), np.array((-115.2, 229.9)), np.array((-78.7, 256.4)), np.array((-88.7, 269.5))
MID = (A+B+C+D)/4


def side(a, b, F=.35): return wall(a, b, (a+b)/2-MID, F)


def louvre(w, u, sill, h, wd):
    arched(w, u, sill, h, wd, 0)
    for y in np.arange(sill+.1, sill+h-wd*.4, .28): w.slab(u-wd/2+.05, u+wd/2-.05, y, y+.16, LOUVRE, .14)


def niche(w, u, h):
    arch(w, u, h, h+2.7, .95, classical.SHADE, .1); archivolt(w, u, h+2.7, .95, .25, .28)
    w.slab(u-1.25, u+1.25, h-.3, h, classical.WHITE, .55)
    for s in (-1, 1): w.slab(u+s*.95, u+s*1.2, h, h+2.7, classical.WHITE, .22)
    statue(xz(w, u, .45), h, 1.25, TAN)


# the front
w = side(A, B); L = w.L; c = L/2
rusticated(w, 0, L, 15.0)
w.slab(-.2, L+.2, 7.2, 7.65, classical.WHITE, .5)
for u in (c-6.2, c+6.2): niche(w, u, 8.4)
w.rect(c-2.3, c+2.3, 8.6, 11.8, TAN, .16)      # the relief
for x, y, r in ((-1.3, 9.0, .9), (0, 9.4, 1.3), (1.3, 9.0, .9)): statue(xz(w, c+x, .28), y, r*.8, (.60, .47, .36))
for h0 in (8.35, 11.8): w.slab(c-2.55, c+2.55, h0, h0+.3, classical.WHITE, .4)
w.rect(c-1.9, c+1.9, -.3, 5.6, classical.WHITE, .14); w.rect(c-1.3, c+1.3, -.3, 5.0, classical.DOOR, .18)
w.slab(c-.04, c+.04, -.3, 5.0, (.10, .07, .05), .2)
for s in (-1, 1):
    for h0, h1 in ((.5, 2.2), (2.6, 4.4)): w.slab(c+s*.67-.4, c+s*.67+.4, h0, h1, (.29, .20, .13), .23)
w.slab(c-2.4, c+2.4, 5.6, 5.95, classical.WHITE, .7)
quad(w(c-2.3, 5.95, .4), w(c+2.3, 5.95, .4), w(c, 7.1, .4), w(c, 7.1, .4), classical.WHITE, O(w))
for u in (c-5.6, c+5.6): square(w, u, 1.6, 3.6, 2.2, .1)
square(w, c, 12.5, 2.3, 1.7, .1, hood=False)
for u in (c-8.6, c-3.7, c+3.7, c+8.6):      # pilasters of the upper storey
    w.slab(u-.45, u+.45, 7.65, 15.0, classical.WHITE, .3); w.slab(u-.65, u+.65, 14.3, 15.0, classical.WHITE, .45)
entablature(w, -.3, L+.3, 15.0, 17.3)
for u in np.arange(.8, L-.6, 1.45): w.slab(u-.45, u+.45, 15.65, 16.25, TAN, .22)
seg = [(c+x, 17.3+1.7*(1-(x/4.2)**2)) for x in np.linspace(-4.2, 4.2, 11)]      # the curved pediment
for (u0, h0), (u1, h1) in zip(seg, seg[1:]):
    quad(w(u0, 17.3, .35), w(u1, 17.3, .35), w(u1, h1, .35), w(u0, h0, .35), classical.STONE, O(w))
    quad(w(u0, h0, .95), w(u1, h1, .95), w(u1, h1+.4, .95), w(u0, h0+.4, .95), classical.WHITE, O(w))
    quad(w(u0, h0+.4, -.3), w(u1, h1+.4, -.3), w(u1, h1+.4, .95), w(u0, h0+.4, .95), classical.WHITE, (0, 1, 0))
for u0, u1 in ((0, c-4.4), (c+4.4, L)): balustrade(w, u0, u1, 17.3, .1, 1.0)
for u in (.35, L-.35): pier(w, u, 17.3, 0, 1.2); urn(xz(w, u, .05), 18.5, 1.5)
for s in (-1, 1): box(xz(w, c+s*3.9, -.2), w.d, 17.3, 19.0, 1.0, 1.0, classical.WHITE); statue(xz(w, c+s*3.9, -.2), 19.0, 1.45, TAN)

# the nave: sides, back, roof
EAVE = 15.0
for a, b, n in ((B, C, 5), (C, D, 0), (D, A, 5)):
    w = side(a, b); L = w.L
    w.rect(0, L, -2.5, EAVE, classical.STONE, 0); w.slab(0, L, -2.5, 1.0, classical.BASE, .18)
    w.slab(0, L, 7.2, 7.55, classical.WHITE, .25)
    entablature(w, 0, L, EAVE-1.2, EAVE+.3)
    for k in range(n):
        u = (k+.5)*L/n
        arched(w, u, 8.6, 4.4, 2.0, 0); square(w, u, 2.2, 2.8, 1.5, 0)
        w.slab((k*L/n)+.2, (k*L/n)+.8, 1.0, EAVE-1.2, classical.WHITE, .16)
    if not n: arched(w, L/2, 6.0, 6.0, 2.4, 0)
f0, f1 = (A+B)/2, (C+D)/2; ax = (f1-f0)/np.linalg.norm(f1-f0)
r0, r1 = f0+ax*1.0, f1-ax*4.0
def V(p, h): return P(p[0], h, p[1])
for a, b in ((B, C), (D, A)):
    ra, rb = (r0, r1) if a is B else (r1, r0); m = (a+b)/2-MID
    w = side(a, b, .9); ea, eb = w(0, 0, 0), w(w.L, 0, 0)
    quad(V((ea[0], ea[2]), EAVE+.3), V((eb[0], eb[2]), EAVE+.3), V(rb, 20.5), V(ra, 20.5), TILE, (m[0], 8, m[1]))
quad(V(C, EAVE+.3), V(D, EAVE+.3), V(r1, 20.5), V(r1, 20.5), TILE, (ax[0], 1, ax[1]))
quad(V(A, EAVE+.3), V(B, EAVE+.3), V(r0, 20.5), V(r0, 20.5), classical.STONE, (-ax[0], 0, -ax[1]))

# the tower, set back behind the pediment
T = f0+ax*4.0; dx = (B-A)/np.linalg.norm(B-A)
def stage(h0, h1, half, sill, wh, wd, cols):
    k = [T+dx*x*half+ax*y*half for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        a, b = k[i], k[(i+1) % 4]; w = wall(a, b, (a+b)/2-T, 0); L = w.L
        w.rect(0, L, h0, h1, classical.STONE, 0)
        louvre(w, L/2, sill, wh, wd)
        for u in (.45, L-.45):
            if cols: column(w, u, sill-.6, h1-1.0, .3, .15)
            else: w.slab(u-.4, u+.4, h0, h1-1.0, classical.WHITE, .2); w.slab(u-.52, u+.52, h1-1.6, h1-1.0, classical.WHITE, .35)
        w.slab(-.3, L+.3, sill-.9, sill-.6, classical.WHITE, .3)
        w.slab(-.2, L+.2, h1-1.0, h1-.45, classical.WHITE, .25); w.slab(-.55, L+.55, h1-.45, h1, classical.WHITE, .6)


stage(14.0, 26.0, 3.5, 20.0, 4.0, 1.9, False)
stage(26.0, 32.6, 3.0, 27.3, 3.3, 1.6, True)
c = (T[0], T[1]); r = math.atan2(dx[1], dx[0])
for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): urn(tuple(T+dx*x*2.9+ax*y*2.9), 32.6, 1.2)
lathe(c, [(3.1, 32.6), (3.2, 33.1), (2.5, 33.6), (2.9, 34.3), (2.2, 35.3), (1.45, 35.8), (1.35, 37.6), (1.75, 37.9), (1.6, 38.3), (.9, 39.1), (1.0, 39.6), (.45, 40.5), (.18, 41.3), (.3, 41.7), (0, 42.0)], 12, COPPER)
for k in range(4):      # openings in the lantern
    a = r+k*math.pi/2; o = np.array((math.cos(a), math.sin(a))); w = wall(T+np.array((-o[1], o[0]))*.6, T-np.array((-o[1], o[0]))*.6, o, 1.4)
    arch(w, w.L/2, 36.0, 37.0, .35, (.10, .14, .12), .02)
box(c, (dx[0], dx[1]), 41.9, 43.4, .14, .14, (.45, .42, .30)); box(c, (dx[0], dx[1]), 42.7, 42.86, .85, .14, (.45, .42, .30))

save('szervita', [((-170, 215, 14), (-112, 245, 18)), ((-150, 190, 40), (-105, 248, 18)), ((-135, 228, 3), (-118, 240, 24))], centre=(-103, 249))
