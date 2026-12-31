"""The House of the Seven Electors, Váci utca 9 (Hild József, 1840), after photographs: a plain beige classicist block,
shop doors in a grooved ground floor, hooded windows on three floors, the dark theatre entrance in the middle."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.77, .70, .54), (.62, .56, .44), (.86, .81, .68), (.55, .50, .41)
classical.FRAME, classical.DOOR = (.86, .84, .78), (.20, .13, .08)
from classical import *

BLACK, GOLD = (.07, .065, .06), (.62, .50, .26)
PTS = [(-262.5, 301.3), (-274.8, 308.1), (-295.2, 267.4), (-287.4, 263.2), (-284.2, 261.5), (-281.5, 266.5), (-263.9, 257.2),
       (-266.6, 252.1), (-255.6, 246.3), (-234.2, 285.8), (-245.5, 292.0)]
RING = list(zip(PTS, PTS[1:]+PTS[:1]))
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in RING)
TOP = 18.6


def pediment(w, u, h, half, rise):
    w.slab(u-half, u+half, h, h+.12, classical.WHITE, .34)
    for s in (-1, 1):
        a, b, c, d = w(u+s*half, h+.1, .3), w(u, h+rise, .3), w(u, h+rise+.14, .3), w(u+s*(half+.08), h+.2, .3)
        quad(a, b, c, d, classical.WHITE, O(w))
    quad(w(u-half, h+.1, .1), w(u+half, h+.1, .1), w(u, h+rise, .1), w(u, h+rise, .1), classical.SHADE, O(w))


def front(a, b):
    d = np.subtract(b, a)/np.linalg.norm(np.subtract(b, a))
    o = (d[1], -d[0]) if AREA > 0 else (-d[1], d[0])
    w = wall(a, b, o, .42); L = w.L; theatre = L > 40 and o[0] > 0
    w.rect(0, L, -2.5, TOP, classical.STONE, 0)
    rusticated(w, 0, L, 4.7, 0)
    n = max(int(L//2.9), 1); p = L/n; mid = (n-1)/2
    for i in range(n):
        u = (i+.5)*p
        if theatre and abs(i-mid) < 1.6:
            w.rect(u-p/2, u+p/2, 0, 4.1, BLACK, .34)
            w.rect(u-p/2+.3, u+p/2-.3, .1, 3.0, classical.GLASS, .37); w.slab(u-.05, u+.05, .1, 3.0, GOLD, .4)
            w.slab(u-p/2, u+p/2, 3.2, 3.32, GOLD, .42)
        else:
            arched(w, u, .3, 3.7, min(p-.9, 1.9), .12)
            archivolt(w, u, 4.0-min(p-.9, 1.9)/2, min(p-.9, 1.9)/2, .24, .3)
        for sill, h, kind in ((6.0, 2.5, 'ped'), (10.2, 2.2, 'hood'), (14.3, 1.9, 'plain')):
            square(w, u, sill, h, 1.25, .02, kind == 'hood')
            w.slab(u-.85, u+.85, sill-.2, sill, classical.WHITE, .25)
            if kind == 'ped':
                pediment(w, u, sill+h+.3, .95, .55)
                w.slab(u-.72, u+.72, sill-.95, sill-.35, classical.SHADE, .06)
    if theatre:
        u0, u1 = (mid-1.1)*p, (mid+2.1)*p
        w.slab(u0, u1, 4.1, 4.3, BLACK, 1.3)                       # the flat canopy
    w.slab(0, L, 4.7, 5.1, classical.WHITE, .42)
    w.slab(0, L, 9.55, 9.75, classical.WHITE, .22)
    w.slab(0, L, TOP-1.0, TOP-.7, classical.SHADE, .2)
    for u in np.arange(.3, L-.1, .55): w.slab(u-.1, u+.1, TOP-.7, TOP-.42, classical.WHITE, .5)
    w.slab(-.1, L+.1, TOP-.42, TOP-.15, classical.WHITE, .75); w.slab(-.1, L+.1, TOP-.15, TOP, classical.SHADE, .85)


for a, b in RING:
    front(a, b)

save('valaszto', [((-195, 285, 8), (-245, 268, 8)), ((-205, 330, 40), (-255, 275, 8)), ((-325, 300, 28), (-275, 280, 8))], centre=(-262, 278))
