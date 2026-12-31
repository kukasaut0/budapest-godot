"""The County Hall's front on Városház utca (Zitterbarth, 1842), after a photograph: a rusticated ground floor with round
blind arches and green windows, six Corinthian columns and two pilasters through two storeys, a plain pediment."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, box, lathe, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.80, .80, .66), (.67, .67, .55), (.87, .86, .75), (.72, .72, .60)
classical.FRAME = (.16, .34, .22)
from classical import *

random.seed(7)
OUT = np.array((-.91, .42))


def bay(w, u, door=False):
    r = 1.15 if not door else 1.3
    archivolt(w, u, 3.5, r, .35, .2, WHITE)
    for s in (-1, 1): w.slab(u+s*r, u+s*(r+.35), .8 if not door else 0, 3.5, WHITE, .16)
    w.slab(u-r-.55, u+r+.55, 3.35, 3.6, WHITE, .24)
    if door:
        arch(w, u, 0, 3.5, r, DOOR, .13)
        w.slab(u-.04, u+.04, 0, 3.4, BASE, .15); arch(w, u, 3.6, 3.65, r-.25, GLASS, .15)
    else:
        arch(w, u, 3.45, 3.5, r-.1, SHADE, .11)
        w.rect(u-.68, u+.68, 1.2, 3.2, GLASS, .13)
        for x in (-.68, 0, .68): w.slab(u+x-.06, u+x+.06, 1.2, 3.2, FRAME, .15)
        for h in (1.2, 2.45, 3.2): w.slab(u-.74, u+.74, h-.06, h+.06, FRAME, .15)
        w.slab(u-.9, u+.9, .98, 1.14, WHITE, .26)


def storeys(w, u):
    square(w, u, 7.3, 2.7, 1.35); square(w, u, 11.7, 2.0, 1.3, hood=False)


def ground(w, u0, u1):
    rusticated(w, u0, u1, 5.5); w.slab(u0, u1, 5.5, 6.3, WHITE, .4)


def wing(a, b, n):
    w = wall(a, b, OUT, .25); ground(w, 0, w.L); w.rect(0, w.L, 6.3, 16, STONE)
    for k in range(n): u = w.L*(k+.5)/n; bay(w, u); storeys(w, u)
    for h in np.arange(6.6, 10.4, .55): w.slab(0, w.L, h, h+.47, jit(STONE, .02), .015)
    w.slab(0, w.L, 10.8, 11.05, WHITE, .22)
    entablature(w, 0, w.L, 14.3, 16.2)


wing((91.2, 369.2), (84.4, 357.0), 4)
wing((75.0, 336.6), (70.0, 323.0), 4)
w = wall((84.4, 357.0), (75.0, 336.6), OUT, .25); L = w.L; c = L/2
ground(w, 0, L); w.rect(0, L, 6.3, 16, STONE)
step = 2.75
for k in range(-3, 4): bay(w, c+k*step, abs(k) < 2); storeys(w, c+k*step)
for k in range(8):
    u = c+(k-3.5)*step
    if k in (0, 7):
        w.slab(u-.42, u+.42, 6.3, 14.0, WHITE, .3); w.slab(u-.6, u+.6, 13.5, 14.3, WHITE, .42); w.slab(u-.55, u+.55, 6.3, 6.9, WHITE, .42)
    else:
        column(w, u, 6.3, 14.4, .42, .75)
        lathe(xz(w, u, .75), [(.36, 13.3), (.46, 13.7), (.42, 13.85), (.62, 14.2)], 12, WHITE)      # the leaves of the capital
for k in range(-3, 4): w.rect(c+k*step-.95, c+k*step+.95, 6.3, 7.25, SHADE, .12); [w.slab(c+k*step+x-.03, c+k*step+x+.03, 6.3, 7.25, DOOR, .2) for x in np.arange(-.9, .95, .22)]
u0, u1 = c-3.5*step-.7, c+3.5*step+.7
entablature(w, 0, L, 14.3, 16.2)
entablature(w, u0, u1, 14.4, 16.3, .35)
# the pediment
m, h0, rise, e = c, 16.3, 3.1, 1.0
quad(w(u0, h0, e), w(u1, h0, e), w(m, h0+rise, e), w(m, h0+rise, e), STONE, O(w))
for u, s in ((u0-.3, -1), (u1+.3, 1)):
    quad(w(u, h0, e+.55), w(m, h0+rise, e+.55), w(m, h0+rise+.4, e+.55), w(u, h0+.4, e+.55), WHITE, O(w))
    quad(w(u, h0+.4, e+.55), w(m, h0+rise+.4, e+.55), w(m, h0+rise+.4, -1.5), w(u, h0+.4, -1.5), SHADE, (w.d[0]*s, 1, w.d[1]*s))
    quad(w(u, h0, e+.55), w(m, h0+rise, e+.55), w(m, h0+rise, e), w(u, h0, e), SHADE, (0, -1, 0))
# flags over the door
for k, col in ((-1, (.10, .10, .12)), (0, (.10, .18, .50)), (1, (.55, .08, .08))):
    u = c+k*step*1.5; w.slab(u-.04, u+.04, 6.02, 6.1, BASE, 1.5); [quad(w(u, 6.0, .4), w(u, 6.0, 1.45), w(u, 5.0, 1.45), w(u, 5.0, .4), col, (w.d[0]*t, 0, w.d[1]*t)) for t in (-1, 1)]

save('county', [((35, 355, 7), (80, 346, 9)), ((55, 385, 4), (80, 345, 10)), ((45, 320, 20), (80, 345, 9))], centre=(78, 345))
