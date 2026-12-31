"""The Lutheran grammar school by Deák tér, after photographs: cream yellow, tall arches on the ground floor, hooded
windows on the first floor, pilaster strips above, a bracketed cornice; an iron balcony on the south front."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.84, .78, .56), (.76, .70, .50), (.90, .86, .68), (.60, .57, .48)
classical.FRAME, classical.DOOR = (.86, .86, .82), (.24, .17, .12)
from classical import *

IRON = (.10, .11, .11)
MID = np.array((-60.0, 98.0))


def front(a, b, door=None):
    a, b = np.array(a, float), np.array(b, float)
    e = b-a; o = np.array((e[1], -e[0])); o = o if o @ ((a+b)/2-MID) > 0 else -o
    w = wall(a, b, o/np.linalg.norm(o), .3); L = w.L; n = max(int(round(L/3.15)), 1); s = L/n
    w.rect(0, L, -2.5, 21.6, classical.STONE, 0)
    w.slab(-.1, L+.1, -2.5, .8, classical.BASE, .18)
    for h in np.arange(1.0, 6.0, .62): w.slab(0, L, h, h+.52, classical.SHADE, .05)
    w.slab(-.15, L+.15, 6.1, 6.55, classical.WHITE, .32)
    w.slab(-.1, L+.1, 11.0, 11.25, classical.WHITE, .22)
    entablature(w, -.2, L+.2, 19.9, 21.6)
    for k in range(n):
        u = (k+.5)*s
        for g in (-.95, .95): w.slab(u+g-.12, u+g+.12, .8, 1.2, classical.STONE, .14)
        r = 1.0      # the ground floor arch
        arch(w, u, .85, 4.3, r, GLASS, .12); archivolt(w, u, 4.3, r, .28, .24)
        w.slab(u-.05, u+.05, .85, 4.3, classical.FRAME, .17); w.slab(u-r, u+r, 4.25, 4.37, classical.FRAME, .17)
        for q in (-1, 1): w.slab(u+q*r-.1, u+q*r+.1, .85, 4.3, classical.WHITE, .2)
        if k == door: w.rect(u-.9, u+.9, -.2, 4.2, classical.DOOR, .15)
        square(w, u, 7.35, 2.6, 1.45, 0, hood=False)
        arch(w, u, 10.2, 10.2, .75, classical.SHADE, .08); archivolt(w, u, 10.2, .75, .16, .2)      # the shell over it
        square(w, u, 12.3, 2.6, 1.35, 0)
        square(w, u, 16.5, 2.3, 1.25, 0, hood=False)
    for k in range(n+1):      # pilaster strips between the upper windows
        u = min(max(k*s, .25), L-.25)
        w.slab(u-.2, u+.2, 11.25, 19.9, classical.WHITE, .17)
        w.slab(u-.3, u+.3, 15.2, 15.55, classical.WHITE, .32)
        w.slab(u-.3, u+.3, 19.35, 19.9, classical.WHITE, .34)
        w.slab(u-.28, u+.28, 6.55, 11.0, classical.WHITE, .08)
    return w


front((-75.2, 112.3), (-65.4, 70.8), door=6)
front((-42.1, 83.0), (-61.9, 117.6), door=6)
w = front((-61.9, 117.6), (-75.2, 112.3))
c = w.L/2      # the balcony over the middle of the south front
w.slab(c-3.4, c+3.4, 11.05, 11.35, classical.BASE, 1.0)
for u in np.arange(c-3.0, c+3.1, 1.5): w.slab(u-.12, u+.12, 10.45, 11.05, IRON, .7)
w.slab(c-3.4, c+3.4, 12.35, 12.45, IRON, .98)
for u in np.arange(c-3.4, c+3.45, .28): box(xz(w, u, .95), w.d, 11.35, 12.35, .05, .05, IRON)

save('deakiskola', [((-40, 150, 12), (-66, 100, 10)), ((-105, 100, 14), (-68, 94, 10)), ((-10, 120, 20), (-55, 100, 9))], centre=(-60, 98))
