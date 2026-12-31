"""The old Exchange Palace on Szabadság tér (relation 11832): the tall middle of the east front with the doors deep
between giant Ionic columns, the pediment and the two stone towers; the long colonnades of the wings over their
rusticated base, the other fronts with pilasters. No lettering or emblem."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import classical
classical.STONE = (.85, .79, .60); classical.SHADE = (.68, .64, .51); classical.WHITE = (.82, .78, .67)
classical.BASE = (.72, .69, .60); classical.FRAME = (.75, .74, .68)
from classical import (GLASS, DOOR, O, xz, wall, arch, archivolt, arched, square, column, statue, urn, rusticated,
                       entablature, balustrade, pier)
from stone import P, quad, tri, box, lathe, jit, save

TOWER, ROOF, DARK = (.66, .64, .57), (.34, .36, .37), (.14, .15, .16)


def base(w, L, n):
    rusticated(w, 0, L, 8.6)
    st = L/n
    for i in range(n):
        u = st*(i+.5); wd = min(2.0, st*.5)
        square(w, u, 1.6, 2.6, wd, .12, hood=False); square(w, u, 5.2, 2.2, wd, .12, hood=False)
    w.slab(0, L, 8.6, 9.3, classical.WHITE, .5); w.slab(0, L, 9.3, 9.8, classical.SHADE, .3)


def giant(w, u, h0, h1, r, e):
    """an Ionic column on its block, with the two scrolls of its head"""
    box(xz(w, u, e), w.d, h0, h0+1.1, r*2.9, r*2.9, classical.WHITE)
    column(w, u, h0+1.1, h1-.35, r, e, classical.WHITE, 16)
    for s in (-1, 1): box(xz(w, u+s*r*1.35, e+.2), w.d, h1-1.15, h1-.35, r*.75, r*1.6, classical.WHITE)
    box(xz(w, u, e), w.d, h1-.35, h1, r*3.4, r*3.0, classical.WHITE)


def front(a, b, o, n, columns=True, door=False):
    w = wall(a, b, o, .5); L = float(np.linalg.norm(np.subtract(b, a))); st = L/n
    base(w, L, n)
    w.rect(0, L, 9.8, 22.4, classical.STONE, 0)
    for i in range(n):
        u = st*(i+.5); wd = min(3.2, st*.55)
        arched(w, u, 10.6, 7.4, wd, .08)
        w.slab(u-wd/2, u+wd/2, 14.6, 14.85, classical.FRAME, .18)
        w.slab(u-.7, u+.7, 18.3, 19.5, classical.WHITE, .3)          # the carved head over the arch
        w.slab(u-wd*.55, u+wd*.55, 19.6, 19.85, DARK, .45)
        for k in (-1, 0, 1): square(w, u+k*wd*.36, 20.0, 1.9, wd*.26, .06, hood=False)
    for i in range(n+1):
        u = min(max(st*i, .7), L-.7)
        if columns: giant(w, u, 9.8, 22.4, .62, 1.0)
        else: w.slab(u-.55, u+.55, 9.8, 22.4, classical.WHITE, .35)
    if columns:
        w.slab(0, L, 9.3, 9.8, classical.WHITE, 1.8); balustrade(w, 0, L, 9.8, .9, .9)
    entablature(w, 0, L, 22.4, 25.4, .7 if columns else .1)
    w.rect(0, L, 25.4, 26.6, classical.STONE, .1)
    balustrade(w, 0, L, 26.6, .2)
    for i in range(n+1): pier(w, min(max(st*i, .5), L-.5), 26.6, .25, 1.4)


# the wings on the square
front((-419.3, -767.1), (-411.2, -711.5), (1, 0), 8)
front((-406.7, -680.2), (-398.6, -624.3), (1, 0), 8)

# the middle
A, B = (-404.2, -712.5), (-399.6, -681.2)
w = wall(A, B, (1, 0), .7); L = float(np.linalg.norm(np.subtract(B, A))); M = L/2
for u0, u1 in ((0, M-7.6), (M+7.6, L)):                                # the solid sides
    rusticated(w, u0, u1, 8.6, .2)
    w.rect(u0, u1, 8.6, 25.4, classical.STONE, .2)
    u = (u0+u1)/2
    for s, h, n in ((2.0, 3.4, 1), (10.2, 3.6, 2), (15.6, 3.2, 3), (20.2, 2.4, 3)):
        for k in range(n): square(w, u+(k-(n-1)/2)*1.7, s, h, 1.15, .32 if s > 8 else .4, hood=n < 3)
    w.slab(u0, u1, 8.6, 9.5, classical.WHITE, .7)
    w.slab(u-2.2, u+2.2, 23.3, 24.9, classical.WHITE, .4)
# the deep porch
w.rect(M-7.6, M+7.6, -2.5, 23.0, classical.SHADE, -.1)
w.slab(M-7.6, M+7.6, 23.0, 25.4, classical.STONE, .9)
for k in (-1, 0, 1):
    u = M+k*2.7
    arch(w, u, 0, 4.4, 1.0, DOOR, 0); archivolt(w, u, 4.4, 1.0, .35, .15)
    w.rect(u-.05, u+.05, 0, 5.3, DARK, .05)
w.slab(M-4.6, M+4.6, 6.4, 7.0, classical.WHITE, .35)
quad(w(M-2.4, 7.0, .3), w(M+2.4, 7.0, .3), w(M, 9.0, .3), w(M, 9.0, .3), classical.WHITE, O(w))
for s in (-1, 1): statue(xz(w, M+s*1.0, .5), 8.0, .9)
arched(w, M, 9.6, 8.6, 6.6, .02)
for k in (-2, -1, 1, 2): w.slab(M+k*1.3-.05, M+k*1.3+.05, 9.6, 15.0, classical.FRAME, .12)
for h in (11.4, 13.2, 15.0): w.slab(M-3.3, M+3.3, h-.06, h+.06, classical.FRAME, .12)
for k in (-2, -1, 0, 1, 2): square(w, M+k*1.75, 19.3, 2.7, .95, .02, hood=False)
for s in (-1, 1):
    for du, e in ((6.3, 1.5), (5.1, .6)):
        giant(w, M+s*du, 2.6, 23.0, .85 if du > 6 else .7, e)
        box(xz(w, M+s*du, e), w.d, -.5, 2.6, 2.6, 2.6, classical.BASE)
for i in range(7):                                                     # the steps
    w.slab(M-4.4-i*.12, M+4.4+i*.12, -1.0, .9-i*.14, classical.BASE, .5+i*.45)
entablature(w, 0, L, 25.4, 28.4, .5)
# the pediment
q = lambda u, h, e: w(u, h, e)
tri(q(M-9.0, 28.4, .9), q(M+9.0, 28.4, .9), q(M, 32.6, .9), classical.STONE)
for a, b in (((M-9.4, 28.4), (M, 32.8)), ((M, 32.8), (M+9.4, 28.4))):
    quad(q(a[0], a[1], 1.3), q(b[0], b[1], 1.3), q(b[0], b[1]+.6, 1.3), q(a[0], a[1]+.6, 1.3), classical.WHITE, O(w))
    quad(q(a[0], a[1]+.6, 1.3), q(b[0], b[1]+.6, 1.3), q(b[0], b[1]+.6, -1.0), q(a[0], a[1]+.6, -1.0), ROOF, (0, 1, 0))
w.slab(M-3, M+3, 29.3, 30.6, classical.SHADE, 1.0)
w.rect(M-9, M+9, 28.4, 31.0, classical.STONE, -2.0); balustrade(w, M-9, M+9, 31.0, -2.0)

# the two towers
for u in (3.9, L-3.9):
    c = xz(w, u, -3.3); d = w.d
    def stage(h0, h1, s, col=TOWER):
        box(c, d, h0, h1, s, s, col)
        box(c, d, h1-.35, h1, s+.6, s+.6, classical.WHITE)
    stage(25.4, 31.5, 8.0); stage(31.5, 35.0, 7.0)
    stage(35.0, 40.5, 5.6)
    n = np.array(w.o); t = np.array(d)
    for nn, tt in ((n, t), (-n, t), (t, n), (-t, n)):                  # the window of each face
        cc = np.array(c)+nn*2.84
        ww = wall(tuple(cc-tt*1.2), tuple(cc+tt*1.2), tuple(nn), 0)
        square(ww, 1.2, 36.3, 2.6, 1.0, 0, hood=False)
        quad(ww(.1, 39.3, .25), ww(2.3, 39.3, .25), ww(1.2, 40.3, .25), ww(1.2, 40.3, .25), classical.WHITE, O(ww))
    for sx in (-1, 1):
        for sz in (-1, 1):
            k = tuple(np.array(c)+n*sx*3.0+t*sz*3.0)
            box(k, d, 35.0, 39.6, .9, .9, TOWER); lathe(k, [(.55, 39.6), (.35, 40.6), (0, 42.6)], 6, classical.WHITE)
            statue(tuple(np.array(c)+n*sx*3.5+t*sz*3.5), 31.5, 1.1, TOWER)
    stage(40.5, 42.6, 4.4); stage(42.6, 44.4, 3.2); stage(44.4, 45.8, 2.3)
    lathe(c, [(1.3, 45.8), (1.1, 46.6), (.55, 47.4), (.7, 47.9), (.25, 48.7), (.05, 49.2), (.04, 52.0)], 10, TOWER)

# the returns of the middle
front((-411.2, -711.5), (-404.2, -712.5), (0, -1), 1, columns=False)
front((-399.6, -681.2), (-406.7, -680.2), (0, 1), 1, columns=False)
# the other fronts
for a, b, o, n in (((-480.5, -758.3), (-419.3, -767.1), (0, -1), 9), ((-398.6, -624.3), (-459.8, -615.4), (0, 1), 9),
                   ((-459.8, -615.4), (-466.9, -664.1), (-1, 0), 7), ((-469.4, -663.8), (-476.0, -709.3), (-1, 0), 7),
                   ((-474.5, -716.7), (-480.5, -758.3), (-1, 0), 6)):
    front(a, b, o, n, columns=False)

save('tozsde', [((-320, -697, 14), (-405, -697, 22)), ((-330, -780, 30), (-410, -700, 18)), ((-370, -650, 8), (-402, -650, 16))], (-430, -695))
