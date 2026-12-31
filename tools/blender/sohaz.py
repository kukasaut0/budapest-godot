"""The Salt House of Corvinus University, Fővám tér, after photographs: yellow brick with red brick bands and arches,
green windows, a pale plinth, a tiled hip roof with the glass ridge over the hall. Heights count from the pavement."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, save
import classical
from classical import wall, arch, O, xz

random.seed(31)
BRICK, RED, STONE, GREEN = (.76, .61, .38), (.60, .27, .18), (.78, .75, .68), (.10, .30, .24)
GLASS, TILE, SKY = classical.GLASS, (.45, .24, .17), (.30, .44, .48)
ring = [(295.4, 1368.9), (314.2, 1353.9), (352.3, 1401.7), (333.4, 1416.7)]
mid = np.mean(ring, 0); EAVE = 10.4


def window(w, u, sill, h, wd, e=0.0):
    r = wd/2; spring = sill+h-r*.55
    arch(w, u, sill-.1, spring, r+.28, RED, e+.06)
    arch(w, u, sill, spring, r, GREEN, e+.09); arch(w, u, sill+.12, spring-.05, r-.13, GLASS, e+.11)
    w.rect(u-.04, u+.04, sill, spring+r*.8, GREEN, e+.13); w.rect(u-r, u+r, spring-.05, spring+.05, GREEN, e+.13)
    w.slab(u-.13, u+.13, spring+r, spring+r+.4, STONE, e+.16); w.slab(u-r-.3, u+r+.3, sill-.3, sill-.1, STONE, e+.2)


for i in range(4):
    a, b = np.array(ring[i]), np.array(ring[(i+1) % 4]); w = wall(a, b, (a+b)/2-mid, .3); L = w.L
    w.rect(-.3, L+.3, -2.5, EAVE, BRICK, 0); w.slab(-.45, L+.45, -2.5, 1.2, STONE, .16)
    for h in np.arange(1.5, 5.0, .6): w.slab(0, L, h, h+.16, jit(RED, .06), .03)      # the banded ground floor
    for h, hh, c, d in ((5.35, .35, RED, .18), (5.7, .18, STONE, .28), (EAVE-1.1, .3, RED, .1), (EAVE-.45, .25, STONE, .35), (EAVE-.2, .25, STONE, .6)):
        w.slab(0, L, h, h+hh, c, d)
    for u in np.arange(.3, L-.2, .55): w.slab(u-.1, u+.1, EAVE-.75, EAVE-.45, RED, .3)
    n = max(3, int(round(L/3.4))); p = L/n
    for k in range(n):
        u = (k+.5)*p
        window(w, u, 1.9, 2.9, min(1.8, p-1.3)); window(w, u, 6.4, 2.6, min(1.35, p-1.5))
    for u in (.4, L-.4):                                    # quoins of red brick
        for h in np.arange(1.3, EAVE-1.3, .7): w.slab(u-.4, u+.4, h, h+.4, jit(RED, .05), .08)

# the roof: hips up to a ridge, the hall's glazing along it
A, B, C, D = [np.array(p, float) for p in ring]
for p in (0,):
    s = (A+D)/2; t = (B+C)/2; d = (t-s)/np.linalg.norm(t-s); r0, r1 = s+d*9, t-d*9
    H = EAVE+4.2; up = (0, 1, 0)
    out = lambda q: q+(q-mid)/np.linalg.norm(q-mid)*.9
    a, b, c, dd = out(A), out(B), out(C), out(D)
    X = lambda q, h=EAVE: P(q[0], h, q[1])
    quad(X(a), X(b), X(r1, H), X(r0, H), jit(TILE), up)
    quad(X(c), X(dd), X(r0, H), X(r1, H), jit(TILE), up)
    quad(X(b), X(c), X(r1, H), X(r1, H), jit(TILE), up)
    quad(X(dd), X(a), X(r0, H), X(r0, H), jit(TILE), up)
    n = np.array((-d[1], d[0])); g0, g1 = r0+d*2, r1-d*2
    for sg in (-1, 1):
        quad(X(g0+n*sg*3.2, H-.9), X(g1+n*sg*3.2, H-.9), X(g1, H+1.2), X(g0, H+1.2), SKY, up)
        for t_ in np.linspace(0, 1, 14):
            q = g0+(g1-g0)*t_
            quad(X(q+n*sg*3.2-d*.07, H-.86), X(q+n*sg*3.2+d*.07, H-.86), X(q+d*.07, H+1.24), X(q-d*.07, H+1.24), GREEN, up)
    for q, sg in ((g0, -1), (g1, 1)): quad(X(q-n*3.2, H-.9), X(q+n*3.2, H-.9), X(q, H+1.2), X(q, H+1.2), SKY, (d[0]*sg, 0, d[1]*sg))

save('sohaz', [((290, 1420, 30), (325, 1385, 6))], (323, 1385))
