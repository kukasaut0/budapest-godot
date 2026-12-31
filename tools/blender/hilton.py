"""The Hilton in the Castle (Béla Pintér, 1976) on its mapped outline, after photographs on Wikimedia Commons (looked at, not
copied): the white front of the former Jesuit college on Hess András tér with its giant pilasters, the gothic St Nicholas tower
with the King Matthias relief, and the modern wings with white stone fins, bronze glass and a dark mansard. No lettering.
blender -b --factory-startup -P tools/blender/hilton.py [-- preview_folder]"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *
from classic import roof

WHITE4, TRIM4, FIN = (.88, .87, .83), (.93, .92, .89), (.86, .83, .73)
BRGLASS, BRFRAME = (.24, .17, .10), (.13, .10, .08)
TILE, DARKROOF = (.33, .22, .19), (.24, .20, .21)
RUBBLE, ASHLAR = (.66, .62, .54), (.78, .74, .66)
gresham.PALE = TRIM4
EAVE4, TOWER = 18.0, (-1627.2, -591.3)
BAROQUE = [(-1629, -586), (-1619, -564), (-1597, -518), (-1572, -530)]      # the old front and its end wall


def college(f):
    L = f.L
    rect(f, 0, L, 0, EAVE4, WHITE4, 0)
    slab(f, 0, L, 0, 1.1, 0, .14, ASHLAR); slab(f, 0, L, 4.6, 5.0, 0, .22, TRIM4)
    slab(f, 0, L, 14.5, 14.9, 0, .45, TRIM4); slab(f, 0, L, 14.9, 15.15, 0, .6, TRIM4); slab(f, 0, L, 17.6, 18.0, 0, .4, TRIM4)
    n = max(int(L/3.6), 1); w = L/n
    for i in range(n):
        m = w*(i+.5)
        if w < 2.4: break
        window(f, m, 1.6, 1.25, 2.3)
        window(f, m, 6.1, 1.3, 2.4)
        for k in range(7):      # the pediment
            half = 1.05*(1-k/7); slab(f, m-half, m+half, 8.85+k*.1, 8.95+k*.1, 0, .24, TRIM4)
        window(f, m, 10.6, 1.25, 2.2)
        relief(f, m, 13.35, 1.7, .45, .04)
        window(f, m, 15.6, 1.1, 1.4)
    for i in range(n+1):
        if i % 2 and i != n: continue
        u = min(max(w*i, .45), L-.45)
        slab(f, u-.55, u+.55, 1.1, 4.6, 0, .24, TRIM4); slab(f, u-.45, u+.45, 5.0, 13.6, 0, .28, TRIM4)
        slab(f, u-.6, u+.6, 13.6, 13.85, 0, .42, TRIM4)
        for s in (-1, 1): ball(f, u+s*.45, .4, 13.75, .23, FIN)
        slab(f, u-.5, u+.5, 14.05, 14.5, 0, .36, TRIM4)
        relief(f, u, 13.2, 1.0, .5, .3)


def modern(f):
    L = f.L
    rect(f, 0, L, 0, 3.6, BRFRAME, -.05)
    rect(f, 0, L, 3.6, EAVE4, BRGLASS, 0)
    n = max(int(L/3.1+.5), 1); w = L/n
    for y in np.arange(3.6, EAVE4, 3.6): slab(f, 0, L, y, y+.3, 0, .1, BRFRAME)
    for i in range(n):
        m = w*(i+.5)
        for u in (m-w*.18, m, m+w*.18): slab(f, u-.04, u+.04, 3.6, EAVE4, 0, .07, BRFRAME)
        rect(f, m-w*.33, m+w*.33, .2, 3.1, GLASS, .02)
        # the tall window that breaks into the roof
        slab(f, m-.6, m+.6, EAVE4, 20.8, -1.6, -.05, BRFRAME); rect(f, m-.48, m+.48, EAVE4+.2, 20.5, BRGLASS, -.03)
    for i in range(n+1):
        u = min(max(w*i, .5), L-.5)
        slab(f, u-.55, u+.55, 0, 19.0, 0, .55, FIN); slab(f, u-.28, u+.28, 0, 19.6, .55, .75, FIN)
        slab(f, u-.45, u+.45, 19.0, 19.8, -.8, .3, FIN)
        quad(f(u-.65, 19.8, .5), f(u+.65, 19.8, .5), f(u+.3, 21.3, -1.3), f(u-.3, 21.3, -1.3), DARKROOF, (f.o[0], .8, f.o[1]))


def stones(f, u0, u1, y0, y1, col, e=0., hi=.45):
    y = y0
    while y < y1-.05:
        h = min(hi*random.uniform(.8, 1.2), y1-y); u = u0
        while u < u1-.05:
            d = min(random.uniform(.5, 1.3), u1-u); rect(f, u, u+d, y, y+h, jit(col, .09), e); u += d
        y += h


def matthias_relief(f, u):
    """King Matthias enthroned in a gabled frame (1930 copy of the Bautzen relief)"""
    slab(f, u-1.5, u+1.5, 5.6, 5.95, 0, .35, TRIM4); slab(f, u-1.3, u+1.3, 5.95, 8.9, 0, .1, TRIM4)
    for s in (-1, 1): slab(f, u+s*.75-.1, u+s*.75+.1, 5.95, 8.4, .1, .28, TRIM4); relief(f, u+s*1.05, 7.0, .45, 1.8, .1)
    relief(f, u, 7.0, .95, 1.8, .18); ball(f, u, .3, 7.9, .2, TRIM4)
    slab(f, u-1.4, u+1.4, 8.9, 9.25, 0, .3, TRIM4)
    for k in range(12): half = 1.2*(1-k/12); slab(f, u-half, u+half, 9.25+k*.15, 9.4+k*.15, 0, .2, TRIM4)
    slab(f, u-.07, u+.07, 11.0, 11.9, 0, .15, TRIM4)


def tower(ring):
    cx, cz = TOWER
    for i in range(len(ring)):
        a, b = ring[i], ring[(i+1) % len(ring)]; f = F(a, b, ring)
        stones(f, 0, f.L, 0, 21.0, RUBBLE)
        slab(f, 0, f.L, 13.0, 13.3, 0, .2, ASHLAR); slab(f, 0, f.L, 20.7, 21.2, 0, .35, ASHLAR)
        mx, mz = (a[0]+b[0])/2, (a[1]+b[1])/2
        if f.L > 6 and mx < cx:
            matthias_relief(f, f.L/2)
            arch(f, f.L/2, 13.8, 16.8, .7, ASHLAR, ASHLAR, .05)
        elif f.L > 3: arch(f, f.L/2, 14.5, 17.0, .55, ASHLAR, ASHLAR, .05)
    roof([ring], 21.2, ASHLAR)
    R = 3.7
    K = [(cx+R*math.cos(TAU*(i+.5)/8), cz+R*math.sin(TAU*(i+.5)/8)) for i in range(8)]
    for i in range(8):
        f = F(K[i], K[(i+1) % 8], K)
        rect(f, 0, f.L, 21.2, 30.0, TRIM4, 0)
        arch(f, f.L/2, 23.2, 27.6, .55, ASHLAR, ASHLAR, .05)
        slab(f, 0, f.L, 29.6, 30.1, 0, .3, TRIM4)
        for k in range(9): half = f.L/2*(1-k/9); slab(f, f.L/2-half, f.L/2+half, 30.1+k*.22, 30.32+k*.22, -.3-k*.06, .1-k*.12, TRIM4)
        slab(f, -.22, .22, 21.2, 31.0, -.22, .3, TRIM4)
        p = K[i]; lathe(p, [(.3, 31.0), (.3, 31.6), (.02, 33.0)], 6, DARKROOF)
    lathe(TOWER, [(R-.2, 30.1), (R*.62, 33.2), (.5, 37.0), (.04, 39.0)], 8, DARKROOF, TAU/16, TAU+TAU/16)


def make(outer, holes, tow):
    for i in range(len(outer)):
        a, b = outer[i], outer[(i+1) % len(outer)]
        f = F(a, b, outer)
        rect(f, 0, f.L, -4.0, .02, ASHLAR, 0)      # down to the ground where the hill falls away
        near = lambda p, q: math.dist(p, q) < 2.5
        if all(any(near(p, q) for q in tow) for p in (a, b)): continue
        if all(any(near(p, q) for q in BAROQUE) for p in (a, b)): college(f)
        elif f.L < 2.2: rect(f, 0, f.L, 0, EAVE4, FIN, 0)
        else: modern(f)
    for h in holes:
        for i in range(len(h)):
            f = F(h[i], h[(i+1) % len(h)], h)
            rect_n = (-f.o[0], 0, -f.o[1])
            quad(f(0, 0, 0), f(f.L, 0, 0), f(f.L, EAVE4, 0), f(0, EAVE4, 0), jit(FIN, .03), rect_n)
            for y in np.arange(2.0, EAVE4-2, 3.6):
                for u in np.arange(1.2, f.L-2.0, 2.8): quad(f(u, y, -.05), f(u+1.4, y, -.05), f(u+1.4, y+2.1, -.05), f(u, y+2.1, -.05), GLASS, rect_n)
    roof([outer, *holes], EAVE4, DARKROOF)
    ring = straighten(outer); top = inset(ring, 4.0)
    for i in range(len(ring)):
        j = (i+1) % len(ring); a, b = ring[i], ring[j]; f = F(a, b, ring)
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        old = min(math.dist(mid, ((p[0]+q[0])/2, (p[1]+q[1])/2)) for p, q in zip(BAROQUE, BAROQUE[1:])) < 14 and mid[0] < -1570
        quad(P(a[0], EAVE4, a[1]), P(b[0], EAVE4, b[1]), P(top[j][0], 24.0, top[j][1]), P(top[i][0], 24.0, top[i][1]), jit(TILE if old else DARKROOF, .03), (f.o[0], .7, f.o[1]))
    roof([top], 24.0, DARKROOF)
    tower(tow)


if __name__ == '__main__':
    random.seed(5647453)
    els = {(e['type'], e['id']): e for e in json.load(open(MAP))['elements']}
    outer, hole = rings(els['relation', 5647453])
    tow = [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in els['way', 379070846]['geometry']][:-1]
    make(outer, [hole], tow)
    save('hilton', [((-1680, -540, 28), (-1610, -565, 10)), ((-1668, -585, 4), (-1620, -585, 14)), ((-1500, -470, 55), (-1600, -580, 12))], (-1600, -580))
