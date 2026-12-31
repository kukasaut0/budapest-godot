"""The Kilián barracks on the corner of Üllői út and Ferenc körút, after a photograph: a grey ground floor, three
yellow storeys of small white windows, a plain cornice, and end pavilions a step out with quoins and brackets."""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.83, .68, .40), (.66, .66, .65), (.85, .84, .80), (.74, .74, .72)
classical.FRAME = (.86, .86, .84)
from classical import *

random.seed(3)
GREY = (.74, .74, .73)


def window(w, u, sill, h, e):
    square(w, u, sill, h, 1.2, e, hood=False)
    for f in (.3,): w.rect(u-.6, u+.6, sill+h*f, sill+h*f+.06, classical.FRAME, e+.07)


def bays(w, u0, u1, e, door=None):
    n = max(int((u1-u0)/4.0+.5), 1); s = (u1-u0)/n
    for k in range(n):
        u = u0+(k+.5)*s
        if k == door:
            w.rect(u-1.4, u+1.4, 0, 4.4, DOOR, e+.1); w.slab(u-1.7, u+1.7, 4.4, 4.75, classical.WHITE, e+.25)
        else: window(w, u, 1.5, 2.4, e)
        for sill in (6.3, 10.6, 14.6): window(w, u, sill, 2.1 if sill > 14 else 2.3, e)


def plain(w, u0, u1):
    w.rect(u0, u1, -2.5, 5.2, GREY, 0); w.slab(u0, u1, -2.5, .7, classical.SHADE, .14)
    w.slab(u0, u1, 5.2, 5.5, classical.WHITE, .25)
    w.rect(u0, u1, 5.5, 18.3, classical.STONE, 0)
    w.slab(u0, u1, 17.5, 18.3, classical.WHITE, .15); w.slab(u0, u1, 18.3, 18.75, classical.WHITE, .55)
    bays(w, u0, u1, 0)


def pavilion(w, u0, u1, door=None):
    e = .3
    w.rect(u0, u1, -2.5, 5.2, GREY, e)
    for h in np.arange(.7, 4.9, .6): w.slab(u0, u1, h, h+.5, jit(classical.BASE, .02), e+.05)
    w.slab(u0, u1, -2.5, .7, classical.SHADE, e+.16)
    w.slab(u0, u1, 5.2, 5.5, classical.WHITE, e+.25)
    w.rect(u0, u1, 5.5, 18.6, classical.STONE, e)
    for a, b in ((u0, u0+.9), (u1-.9, u1)):
        for h in np.arange(5.6, 17.0, .6): w.slab(a, b, h, h+.5, jit(classical.STONE, .03), e+.07)
    for u in np.arange(u0+.5, u1-.3, 1.0): w.slab(u-.13, u+.13, 17.6, 18.3, classical.WHITE, e+.4)
    w.slab(u0-.2, u1+.2, 18.3, 18.85, classical.WHITE, e+.65)
    for u, sg in ((u0, -1), (u1, 1)): quad(w(u, -2.5, 0), w(u, -2.5, e), w(u, 18.6, e), w(u, 18.6, 0), classical.STONE, (sg*w.d[0], 0, sg*w.d[1]))
    bays(w, u0+.5, u1-.5, e+.06, door)


def front(a, b, o, door0=None, door1=None):
    w = wall(a, b, o, .25); L = w.L
    pavilion(w, 0, 13, door0); plain(w, 13, L-13); pavilion(w, L-13, L, door1)


front((1137.6, 1327.2), (1120.3, 1393.6), (-.97, -.25), 2, None)      # Ferenc körút
front((1146.8, 1325.9), (1324.2, 1419.7), (.47, -.88))                 # Üllői út
w = wall((1137.6, 1327.2), (1146.8, 1325.9), (-.3, -.95), .25)
a, b = np.array((1137.6, 1327.2)), np.array((1146.8, 1325.9))
for p, q in (((1137.6, 1327.2), (1139.0, 1321.8)), ((1139.0, 1321.8), (1146.8, 1325.9))):
    mid = (np.array(p)+q)/2-np.array((1143.0, 1333.0)); w = wall(p, q, mid, .25); plain(w, -.15, w.L+.15)

save('barracks', [((1060, 1300, 25), (1140, 1365, 9)), ((1230, 1270, 45), (1220, 1365, 9)), ((1090, 1280, 8), (1150, 1340, 10))], (1200, 1370))
