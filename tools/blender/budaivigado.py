"""The Budai Vigadó's front on Corvin tér (Kallina and Árkay, 1900), after photographs: great dark doorways, a porch under
its own pediment, round-headed windows and round eyes between four Ionic columns, the pediment on top, two plain end bays."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, box, lathe, save
from classical import *

random.seed(12)
STONE, WHITE, SHADE = (.82, .79, .70), (.90, .88, .81), (.68, .65, .57)
WOOD = (.20, .09, .05)
OUT = np.array((.203, .979))
A, B = np.array((-1283.7, -607.8)), np.array((-1241.7, -616.5))
w = wall(A, B, OUT, .4); L = w.L; c = L/2


def oculus(u, h, r, e=0.0):
    for i in range(16):
        a, b = TAU*i/16, TAU*(i+1)/16; q = lambda rr, t, d: w(u+rr*math.cos(t), h+rr*math.sin(t), d)
        quad(q(0, a, e+.04), q(r, a, e+.04), q(r, b, e+.04), q(r, b, e+.04), GLASS, O(w))
        quad(q(r, a, e+.16), q(r+.28, a, e+.16), q(r+.28, b, e+.16), q(r, b, e+.16), WHITE, O(w))
    w.slab(u-.05, u+.05, h-r, h+r, FRAME, e+.07); w.slab(u-r, u+r, h-.05, h+.05, FRAME, e+.07)


def doorway(u, wd, h):
    w.rect(u-wd/2, u+wd/2, 0, h, WOOD, .14)
    for k in range(3): x = u-wd/2+wd*(k+.5)/3; w.rect(x-wd*.11, x+wd*.11, .9, h-1.5, GLASS, .16); w.rect(x-wd*.11, x+wd*.11, h-1.25, h-.25, GLASS, .16)
    for s in (-1, 1): w.slab(u+s*wd/2, u+s*(wd/2+.3), 0, h, WHITE, .24)
    w.slab(u-wd/2-.45, u+wd/2+.45, h, h+.35, WHITE, .34)


def pediment(u0, u1, h0, rise, e, deep):
    m = (u0+u1)/2
    quad(w(u0, h0, e), w(u1, h0, e), w(m, h0+rise, e), w(m, h0+rise, e), STONE, O(w))
    for u, s in ((u0-.35, -1), (u1+.35, 1)):
        quad(w(u, h0, e+.5), w(m, h0+rise, e+.5), w(m, h0+rise+.45, e+.5), w(u, h0+.45, e+.5), WHITE, O(w))
        quad(w(u, h0+.45, e+.5), w(m, h0+rise+.45, e+.5), w(m, h0+rise+.45, e-deep), w(u, h0+.45, e-deep), SHADE, (w.d[0]*s, 1, w.d[1]*s))
        quad(w(u, h0, e+.5), w(m, h0+rise, e+.5), w(m, h0+rise, e), w(u, h0, e), SHADE, (0, -1, 0))


rusticated(w, 0, L, 6.6); w.rect(0, L, 6.6, 19, STONE)
for u, wd in ((4.0, 3.7), (11.8, 3.9), (L-11.8, 3.9), (L-4.0, 3.7)): doorway(u, wd, 5.6)
for u in (c-4.6, c, c+4.6): doorway(u, 2.2, 4.8)
w.slab(0, L, 6.6, 7.4, WHITE, .45)
# the end bays
for u in (4.6, L-4.6):
    square(w, u, 8.0, 2.7, 1.45); square(w, u, 13.9, 2.1, 1.3)
    w.slab(u-1.1, u+1.1, 11.6, 12.7, SHADE, .1); w.slab(u-.45, u+.45, 11.8, 12.5, WHITE, .2)
for u0, u1 in ((0, 7.7), (L-7.7, L)):
    for u in (u0+.45, u1-.45): w.slab(u-.45, u+.45, 7.4, 16.9, WHITE, .2)
    entablature(w, u0, u1, 17.0, 19.0)
    for u in (u0+.8, u1-.8): urn(xz(w, u, .2), 19.0, 1.1)
# the bays with the great windows and the eyes
def great(u):
    r = 1.1; arch(w, u, 7.9, 10.9, r, WOOD, .05)
    w.rect(u-r+.18, u-.08, 8.2, 10.8, GLASS, .09); w.rect(u+.08, u+r-.18, 8.2, 10.8, GLASS, .09); arch(w, u, 11.0, 11.05, r-.2, GLASS, .09)
    archivolt(w, u, 10.9, r, .3, .18); w.slab(u-r-.3, u+r+.3, 7.4, 8.4, WHITE, .5)
    for k in range(9): x = u-r+2*r*(k+.5)/9; w.slab(x-.06, x+.06, 7.55, 8.25, SHADE, .56)
    oculus(u, 15.2, .8)
    w.slab(u-.75, u+.75, 12.75, 13.55, WHITE, .14); w.slab(u-.35, u+.35, 12.9, 13.9, WHITE, .24)
    w.slab(u-.6, u+.6, 16.5, 17.0, WHITE, .14)
for u in (c-9.2, c-4.1, c, c+4.1, c+9.2): great(u)
for x in (-11.2, 11.2): w.slab(c+x-.4, c+x+.4, 7.4, 16.9, WHITE, .22); statue(xz(w, c+x, .4), 14.0, .9)
entablature(w, 7.7, c-7.2, 17.0, 19.0); entablature(w, c+7.2, L-7.7, 17.0, 19.0)
for x in (-6.15, -2.05, 2.05, 6.15):
    w.slab(c+x-.6, c+x+.6, 7.4, 9.0, STONE, .9); column(w, c+x, 9.0, 18.6, .43, .75)
    for s in (-1, 1): lathe(xz(w, c+x+s*.5, .9), [(.05, 17.7), (.3, 17.95), (.3, 18.2), (.05, 18.4)], 8, WHITE)      # Ionic scrolls
entablature(w, c-7.2, c+7.2, 18.6, 21.0, .45)
pediment(c-7.2, c+7.2, 21.0, 3.3, .9, 2.0)
for x, hh in ((-1.6, .7), (-.8, 1.0), (0, 1.5), (.8, 1.0), (1.6, .7)): statue(xz(w, c+x, 1.05), 21.15, hh/1.5, WHITE, 6)
statue(xz(w, c, .7), 24.6, .9)
for x in (-7.2, 7.2): urn(xz(w, c+x, .9), 21.45, 1.3)
for x in (-11.0, 11.0): statue(xz(w, c+x, .2), 19.0, .75); urn(xz(w, c+x*.82, .2), 19.0, .9)
# the porch over the middle door, out over the pavement
p = 3.2
for x in (-3.4, 3.4):
    box(xz(w, c+x, p), w.d, 0, 1.4, 1.2, 1.2, STONE); column(w, c+x, 1.4, 8.0, .38, p); column(w, c+x, 1.4, 8.0, .3, .5)
for s in (-1, 1):
    side = wall(xz(w, c+s*4.0, 0), xz(w, c+s*4.0, p+.5), w.d*s, 0); side.rect(0, side.L, 8.0, 9.7, STONE); side.slab(0, side.L, 9.4, 9.7, WHITE, .25)
f = wall(xz(w, c-4.0, p+.5), xz(w, c+4.0, p+.5), OUT, 0)
f.rect(0, f.L, 8.0, 9.7, STONE); f.slab(0, f.L, 8.0, 8.3, WHITE, .15); f.slab(-.25, f.L+.25, 9.4, 9.7, WHITE, .35); f.rect(1.8, f.L-1.8, 8.55, 9.15, SHADE, .03)
pediment(c-4.0, c+4.0, 9.7, 1.9, p+.5, p+.5)
quad(w(c-4.0, 8.0, 0), w(c+4.0, 8.0, 0), w(c+4.0, 8.0, p+.5), w(c-4.0, 8.0, p+.5), SHADE, (0, -1, 0))
for x in (-2.9, 2.9): w.slab(c+x-.02, c+x+.02, 6.0, 8.0, FRAME, p+.05)
for x in (-8.3, 8.3): w.slab(c+x-.06, c+x+.06, 9.0, 12.5, FRAME, .6); w.slab(c+x+.06, c+x+1.2, 11.2, 12.4, (.45, .07, .07), .6)

save('budaivigado', [((-1253, -565, 12), (-1262.5, -612, 11)), ((-1225, -580, 14), (-1262, -612, 10)), ((-1260, -590, 3), (-1263, -612, 11))], centre=(-1262, -612))
