"""The Astoria hotel (Ágoston and Hikisch, 1914) on its mapped outline, after photographs on Wikimedia Commons (looked at, not
copied): grey-brown stone, the pillared ground floor, the iron balconies above it and under the round-headed top floor, the tall
pilaster strips, the slate mansard with its dormers, the copper canopy over the door. No lettering.
blender -b --factory-startup -P tools/blender/astoria.py [-- preview_folder]"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *

WALL, PALE, BASE = (.55, .50, .42), (.66, .61, .52), (.44, .40, .34)
SLATE3, COPPER = (.29, .31, .34), (.46, .27, .18)
EAVE, TOP = 23.6, 28.2
gresham.WALL, gresham.PALE = WALL, PALE


def front(f):
    L = f.L
    if L < .3: return
    rect(f, 0, L, 0, EAVE, WALL)
    slab(f, 0, L, 0, .5, 0, .2, BASE); slab(f, 0, L, 4.7, 5.2, 0, .3, PALE)
    balcony(f, 0, L, 5.8, 0, 1.05)
    for y in np.arange(6.5, 18.8, .62): slab(f, 0, L, y, y+.05, 0, .025, BASE)      # the joints of the stone
    slab(f, 0, L, 19.0, 19.55, 0, .5, PALE); iron_rail(f, 0, L, 19.55, .48)
    cornice(f, 0, L, EAVE-.65, .9, L > 3)
    n = max(int(round(L/3.7)), 1); w = L/n
    for i in range(n):
        m, k = w*(i+.5), min(1.0, w/3.7)
        rect(f, m-1.45*k, m+1.45*k, .5, 4.4, GLASS, .05)
        for u in (-1.45, 0, 1.45): slab(f, m+u*k-.05, m+u*k+.05, .5, 4.4, .05, .12, COPPER)
        slab(f, m-1.45*k, m+1.45*k, 3.4, 3.52, .05, .14, COPPER)
        for y, h in ((6.3, 2.3), (9.7, 2.2), (12.9, 2.2), (16.1, 2.1)):
            window(f, m, y, 1.5*k, h, 0, 0)
            slab(f, m-1.05*k, m+1.05*k, y+h+.25, y+h+.45, 0, .2, PALE)
        relief(f, m, 9.2, 1.4*k, .55); relief(f, m, 18.6, 1.1*k, .5)
        arch(f, m, 19.9, 21.3, .7*k, PALE, WALL, .02)
    for i in range(n+1):
        u = min(max(w*i, .32), L-.32)
        slab(f, u-.38, u+.38, 0, 4.7, 0, .42, BASE)
        slab(f, u-.3, u+.3, 9.3, 18.2, 0, .26, PALE); slab(f, u-.42, u+.42, 18.2, 19.0, 0, .34, PALE)
        slab(f, u-.3, u+.3, 19.55, EAVE-.65, 0, .2, PALE)
        relief(f, u, 9.0, .7, .7, .2)


def dormers(f, top_in):
    n = int(f.L/3.7)
    for i in range(n):
        u = f.L*(i+.5)/n; e = -top_in*.3
        slab(f, u-.8, u+.8, EAVE+.3, EAVE+2.4, e-1.2, e, PALE)
        window(f, u, EAVE+.7, .95, 1.4, 0, e)
        slab(f, u-.95, u+.95, EAVE+2.4, EAVE+2.65, e-1.4, e+.2, SLATE3)


def canopy(f):
    """the copper canopy over the door, round at the front"""
    m, y = f.L*.3, 4.3
    pts = [(m-3.6*math.cos(math.pi*k/14), 2.9*math.sin(math.pi*k/14)) for k in range(15)]
    for (ua, ea), (ub, eb) in zip(pts, pts[1:]):
        quad(f(ua, y+.5, ea), f(ub, y+.5, eb), f(m, y+.9, 0), f(m, y+.9, 0), jit(COPPER, .04), (0, 1, 0))
        quad(f(ua, y, ea), f(ub, y, eb), f(m, y, 0), f(m, y, 0), jit(COPPER, .06), (0, -1, 0))
        beam3(f(ua, y+.28, ea), f(ub, y+.28, eb), .14, .55, COPPER); beam3(f(ua, y+.52, ea), f(ub, y+.52, eb), .18, .08, GOLD)


def make(ring):
    ring = straighten(ring); west = None
    for i in range(len(ring)):
        f = F(ring[i], ring[(i+1) % len(ring)], ring)
        front(f)
        if f.o[0] < -.8 and f.L > 14: west = f
    assert west, 'no front to the Múzeum körút'
    canopy(west)
    top = inset(ring, 2.6)
    for i in range(len(ring)):
        j = (i+1) % len(ring); g = F(ring[i], ring[j], ring)
        quad(P(ring[i][0], EAVE+.1, ring[i][1]), P(ring[j][0], EAVE+.1, ring[j][1]), P(top[j][0], TOP, top[j][1]), P(top[i][0], TOP, top[i][1]), jit(SLATE3, .03), (g.o[0], .8, g.o[1]))
        beam3(P(top[i][0], TOP+.1, top[i][1]), P(top[j][0], TOP+.1, top[j][1]), .25, .2, PALE)
        if g.L > 6: dormers(g, 2.6)
    roof([top], TOP, SLATE3)


if __name__ == '__main__':
    random.seed(241524013)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 241524013 and e['type'] == 'way')
    ring = [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in e['geometry']][:-1]
    make(ring)
    save('astoria', [((285, 360, 20), (340, 390, 13)), ((295, 385, 3), (330, 392, 10)), ((300, 340, 55), (345, 390, 15))], (345, 390))
