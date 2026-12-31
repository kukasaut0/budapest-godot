"""The Central District Court (Markó utca 25), after photographs: a base of rough grey stone, four storeys of yellow
brick with round-arched windows, a red tile roof, and in the middle of the long fronts a stone pavilion with three
arched doors, two giant columns, a great arch and a steep gable."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, save, jit
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.66, .62, .53), (.52, .48, .41), (.77, .73, .63), (.44, .41, .36)
classical.FRAME, classical.DOOR = (.30, .22, .15), (.36, .18, .08)
from classical import *

ST, WH, SH, ROUGH = classical.STONE, classical.WHITE, classical.SHADE, classical.BASE
BRICK, TILE, BLUE, RED = (.76, .63, .38), (.55, .24, .16), (.18, .36, .62), (.62, .13, .10)
TOP = 24.6
RNG = np.random.default_rng(12022)


def rough(w, u0, u1, h0, h1, e):
    for k, h in enumerate(np.arange(h0, h1-.1, .6)):
        u = u0
        while u < u1-.05:
            v = min(u+RNG.uniform(.8, 1.6), u1)
            w.rect(u, v, h, min(h+.6, h1), jit(ROUGH, .12), e+RNG.uniform(0, .07))
            u = v


def roof(w, u0, u1, e=.3):
    quad(w(u0, TOP, e), w(u1, TOP, e), w(u1, TOP+3.6, -3.4), w(u0, TOP+3.6, -3.4), TILE, (w.o[0]*.8, 1, w.o[1]*.8))


def cornice(w, u0, u1, e=0.):
    for u in np.arange(u0+.3, u1-.2, .7): w.slab(u-.1, u+.1, 23.2, 23.8, WH, e+.3); w.slab(u-.27, u+.27, 23.8, 24.0, WH, e+.3)
    w.slab(u0, u1, 24.0, 24.35, WH, e+.55); w.slab(u0, u1, 24.35, TOP, ST, e+.75)


def plain(w, u0, u1):
    L = u1-u0
    rough(w, u0, u1, 0, 7.5, .1); w.rect(u0, u1, 7.5, TOP, BRICK, 0)
    w.slab(u0, u1, 1.9, 2.15, WH, .3); w.slab(u0, u1, 7.5, 7.95, WH, .4)
    for h in (12.0, 20.1): w.slab(u0, u1, h, h+.2, WH, .14)
    cornice(w, u0, u1); roof(w, u0, u1)
    n = int(L//3.4)
    if not n: return
    p = L/n
    for i in range(n):
        u = u0+(i+.5)*p
        arched(w, u, .25, 1.45, 1.0, .2)
        square(w, u, 3.0, 2.7, 1.25, .2)
        square(w, u, 8.6, 2.6, 1.25, 0, True)
        for h, ht in ((12.7, 2.9), (16.6, 2.8)):
            arched(w, u, h, ht, 1.25, 0); archivolt(w, u, h+ht-.62, .66, .2, .16)
        for s in (-1, 1): arched(w, u+s*.52, 20.7, 2.2, .78, 0); archivolt(w, u+s*.52, 22.5, .4, .14, .14)
    for i in range(n+1):
        u = min(max(u0+i*p, u0+.25), u1-.25); w.slab(u-.18, u+.18, 7.95, 23.2, BRICK, .14)


def pavilion(w, great):
    L = w.L; c = L/2
    rough(w, 0, L, 0, 8.6, .15); w.rect(0, L, 8.6, TOP, ST, 0)
    w.slab(0, L, 8.6, 9.1, WH, .55); w.slab(0, L, 12.6, 12.9, WH, .25); w.slab(0, L, 23.0, 23.3, WH, .3)
    cornice(w, 0, 4.6, .1); cornice(w, L-4.6, L, .1); roof(w, 0, 4.0); roof(w, L-4.0, L)
    w.rect(5.0, L-5.0, 9.1, TOP, BRICK, .03)
    for i in (-1, 0, 1):
        u = c+i*3.6
        arch(w, u, -.3, 4.4, 1.3, classical.DOOR, .3); w.slab(u-.04, u+.04, 0, 4.4, SH, .33)
        archivolt(w, u, 4.4, 1.3, .55, .5); archivolt(w, u, 4.4, 1.85, .2, .4)
        square(w, u, 9.6, 2.7, 1.4, .05)
        for s in (-1, 1):
            arched(w, u+s*.55, 13.4, 2.9, .85, .05); archivolt(w, u+s*.55, 15.85, .44, .14, .2)
            arched(w, u+s*.55, 17.6, 2.9, .85, .05); archivolt(w, u+s*.55, 20.05, .44, .14, .2)
    for i in range(4): column(w, c-5.4+i*3.6, .3, 4.4, .26, .55)
    for s in (-1, 1):
        u = c+s*5.6
        w.slab(u-.8, u+.8, 9.1, 10.0, WH, .9); column(w, u, 10.0, 22.6, .6, .85); w.slab(u-.85, u+.85, 22.6, 23.0, WH, 1.3)
        v = c+s*(c-2.2)
        square(w, v, 3.2, 3.0, 1.4, .25); square(w, v, 9.6, 2.7, 1.4, .05)
        for h in (13.4, 17.6): arched(w, v, h, 3.0, 1.4, .05); archivolt(w, v, h+2.3, .74, .22, .2)
        arched(w, v, 24.0, 2.2, 1.0, .05)
        w.slab(c+s*c-.45, c+s*c+.45, 8.6, 28.2, WH, .35); w.slab(c+s*c-.65, c+s*c+.65, 28.2, 28.6, WH, .5)
    peak = 33.0 if great else 31.0
    quad(w(0, TOP, .05), w(L, TOP, .05), w(c+.2, peak, .05), w(c-.2, peak, .05), ST, O(w))
    quad(w(0, TOP, -.5), w(c-.2, peak, -.5), w(c+.2, peak, -.5), w(L, TOP, -.5), BRICK, (-w.o[0], 0, -w.o[1]))
    for s in (-1, 1):
        a, b = (c+s*c, 27.4), (c, peak+.3)
        quad(w(a[0], a[1]-2.8, .45), w(b[0], b[1], .45), w(b[0], b[1]+.55, .45), w(a[0], a[1]-2.25, .45), WH, O(w))
        quad(w(a[0], a[1]-2.25, .45), w(b[0], b[1]+.55, .45), w(b[0], b[1]+.55, -.5), w(a[0], a[1]-2.25, -.5), TILE, (0, 1, 0))
        for t in np.linspace(.12, .9, 8):
            u, h = a[0]+(b[0]-a[0])*t, a[1]-2.8+(b[1]-a[1]+2.8)*t
            w.slab(u-.16, u+.16, h-1.0, h-.1, WH, .25)
    for s in (-1.1, 0, 1.1):
        arched(w, c+s, 23.7, 2.6 if not s else 2.2, .85, .08); archivolt(w, c+s, 25.87 if not s else 25.47, .44, .15, .22)
    archivolt(w, c, 23.4, 4.7, .65, .4); archivolt(w, c, 23.4, 4.1, .2, .3)
    w.slab(c-.65, c+.65, peak-3.6, peak-2.1, BLUE, .3); w.slab(c-.35, c+.35, peak-3.4, peak-2.3, RED, .36)


PTS = [(-284.3, -1296.4), (-255.1, -1289.5), (-254.2, -1293.4), (-233.0, -1288.4), (-233.9, -1284.6), (-199.8, -1276.6),
       (-217.9, -1199.2), (-253.2, -1207.4), (-254.0, -1204.2), (-273.3, -1208.7), (-272.6, -1211.9), (-302.4, -1218.9)]
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(PTS, PTS[1:]+PTS[:1]))
for i, (a, b) in enumerate(zip(PTS, PTS[1:]+PTS[:1])):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a)
    o = np.array((d[1], -d[0])) if AREA > 0 else np.array((-d[1], d[0]))
    w = wall(a-d*.3, b+d*.3, tuple(o), .4)
    if i in (2, 8): pavilion(w, i == 2)
    else: plain(w, 0, w.L)

save('keruleti', [((-232, -1345, 20), (-244, -1290, 17)), ((-200, -1340, 45), (-250, -1260, 14)), ((-370, -1140, 60), (-260, -1240, 12))], centre=(-250, -1250))
