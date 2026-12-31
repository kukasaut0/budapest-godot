"""The Béke hotel (1896, former Britannia) on Teréz körút on its mapped outline, after photographs on Wikimedia Commons (looked at,
not copied): the pale front with its arched doors and painted piers, the arched windows, the middle balcony with two lions, the bay
windows at both ends, round red dormers, and down Szondi utca the stepped wing of the 1980s under a red roof. No lettering.
blender -b --factory-startup -P tools/blender/beke.py [-- preview_folder]"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *
from classic import roof, balustrade

WALL, PALE, BASE, CREAM = (.76, .70, .59), (.85, .81, .72), (.60, .55, .46), (.78, .72, .60)
WOOD, RED, SLATE3 = (.30, .12, .09), (.52, .17, .12), (.34, .34, .36)
PAINT = ((.62, .38, .22), (.30, .44, .50), (.70, .60, .32), (.42, .50, .32), (.55, .24, .18))
gresham.WALL, gresham.PALE = WALL, PALE
EAVE = 23.0


def painted(f, u0, u1, y0, y1, e):
    """the painted panels on the ground-floor piers, as small coloured pieces"""
    for u in np.arange(u0, u1-.05, .2):
        for y in np.arange(y0, y1-.05, .2): rect(f, u, u+.2, y, y+.2, jit(random.choice(PAINT), .1), e)


def walls(f):
    rect(f, 0, f.L, 0, 6.2, BASE, 0); rect(f, 0, f.L, 6.2, EAVE, WALL, 0)
    for y in np.arange(.9, 10.4, .55): slab(f, 0, f.L, y, y+.05, 0, .035, BASE)
    slab(f, 0, f.L, 0, .6, 0, .2, BASE)
    for y, h, out in ((6.2, .45, .45), (10.5, .35, .35), (17.7, .3, .3)): slab(f, 0, f.L, y, y+h, 0, out, PALE)
    cornice(f, 0, f.L, EAVE-.5, .9, True)


def old_bay(f, m, w, floor_from=1):
    """one plain window bay: arched door, arched first floor, two square floors, paired arches under the cornice"""
    arch(f, m, .2, 3.8, min(1.45, w*.36), WOOD, PALE, .06)
    if floor_from == 1:
        arch(f, m, 7.0, 9.0, min(.75, w*.2), WOOD, PALE, .05); relief(f, m, 10.0, 1.0, .6, .02)
        for y in (11.4, 14.8): window(f, m, y, 1.3, 2.2, 1, 0)
    for s in (-.55, .55): arch(f, m+s, 18.6, 20.5, .4, WOOD, PALE, .05)


def oriel(f, m, w):
    """the projecting end bay: two floors of arched and square windows under a little balustrade"""
    u0, u1 = m-w/2, m+w/2
    for k, y in enumerate((5.2, 5.6, 6.0)): slab(f, u0+.6-.3*k, u1-.6+.3*k, y, y+.4, 0, .35+.3*k, PALE)
    slab(f, u0, u1, 6.4, 14.4, 0, 1.0, WALL)
    for y in (6.4, 10.5, 14.2): slab(f, u0-.1, u1+.1, y, y+.3, 0, 1.15, PALE)
    for s in (-.85, .85):
        arch(f, m+s, 7.2, 9.1, .55, WOOD, PALE, 1.04); window(f, m+s, 11.3, 1.0, 2.2, 0, 1.0)
    for u in (u0+.2, m, u1-.2): slab(f, u-.14, u+.14, 6.7, 14.2, 1.0, 1.14, PALE)
    balustrade(f, u0, u1, 14.5, 1.0, PALE, 1.05)
    relief(f, m, 17.0, 2.4, .9, .02)
    for s in (-.85, .85): window(f, m+s, 15.4, 1.0, 1.9, 0, 0)


def dormer(f, u):
    p = 1.15
    slab(f, u-.65, u+.65, EAVE+.2, EAVE+1.4, -1.4, -.5, RED)
    for k in range(9):
        a, b = math.pi*k/9, math.pi*(k+1)/9
        quad(f(u-.65*math.cos(a), EAVE+1.4+.6*math.sin(a), -.5), f(u-.65*math.cos(b), EAVE+1.4+.6*math.sin(b), -.5),
             f(u-.65*math.cos(b), EAVE+1.4+.6*math.sin(b), -1.8), f(u-.65*math.cos(a), EAVE+1.4+.6*math.sin(a), -1.8), RED, (0, 1, 0))
    arch(f, u, EAVE+.5, EAVE+1.35, .45, WOOD, PALE, -.45)


def front(f):
    walls(f)
    L = f.L; end = 6.6; w = (L-2*end)/5
    for i in range(5):
        m = end+w*(i+.5)
        old_bay(f, m, w)
        if i == 2:
            for y in (11.4, 14.8):
                for s in (-.75, .75): window(f, m+s, y, 1.0, 2.2, 0, .02)
    for i in range(6): u = end+w*i; slab(f, u-.22, u+.22, .6, 6.2, 0, .25, PALE); slab(f, u-.18, u+.18, 6.6, 10.5, 0, .18, PALE)
    for c, sign in ((end/2, 1), (L-end/2, -1)):
        old_bay(f, c, end, 2); oriel(f, c, 4.2)
        painted(f, c-end/2+.15, c-1.6, .7, 5.0, .08); painted(f, c+1.6, c+end/2-.15, .7, 5.0, .08)
    m = L/2
    slab(f, m-2.3, m+2.3, 10.2, 10.55, 0, 1.0, PALE); balustrade(f, m-2.2, m+2.2, 10.55, 1.0, PALE, .9)
    for s in (-1.7, -.6, .6, 1.7): slab(f, m+s-.18, m+s+.18, 9.4, 10.2, 0, .6, PALE)
    for s in (-1, 1):      # the two lions on their pedestals
        u = m+s*w*1.3
        slab(f, u-.4, u+.4, 10.5, 11.9, 0, .7, PALE)
        for dy, de, r in ((.3, .4, .34), (.75, .42, .3), (1.2, .55, .27)): ball(f, u, de, 11.9+dy, r, BASE)
    for i in range(7): dormer(f, 2.6+(L-5.2)*i/6)


def side(f):
    """the first 9 m still the old house, then the stepped new wing"""
    cut = 9.0
    g = frame(f.p(0, 0), f.o, -1, 1, 0) if False else f
    rect(g, 0, cut, 0, 6.2, BASE, 0); rect(g, 0, cut, 6.2, EAVE, WALL, 0)
    for y, h, out in ((6.2, .45, .45), (10.5, .35, .35), (17.7, .3, .3)): slab(g, 0, cut, y, y+h, 0, out, PALE)
    cornice(g, 0, cut, EAVE-.5, .9, True)
    old_bay(g, cut/2, cut, 2); oriel(g, cut/2, 4.2)
    painted(g, .15, 2.4, .7, 5.0, .08); painted(g, cut-2.4, cut-.15, .7, 5.0, .08)
    rect(f, cut, f.L, 0, EAVE, CREAM, 0); slab(f, cut, f.L, 3.9, 4.3, 0, .3, BASE)
    n = int((f.L-cut)/4.4); w = (f.L-cut)/n
    for i in range(n):
        m = cut+w*(i+.5)
        rect(f, m-w*.42, m+w*.42, .3, 3.6, GLASS, .05)
        for u in (-.42, 0, .42): slab(f, m+u*w-.06, m+u*w+.06, .3, 3.6, 0, .12, WOOD)
        for y in (5.0, 8.2): window(f, m, y, w*.62, 2.4, 0, 0)
        for y in (11.2, 14.4, 17.6, 20.4):      # the pointed bays
            a, b, c = (m-w*.42, 0), (m, .9), (m+w*.42, 0)
            for (ua, ea), (ub, eb) in ((a, b), (b, c)):
                q = lambda t, h: f(ua+(ub-ua)*t, h, ea+(eb-ea)*t)
                side_o = (f.o[0]*.9-f.d[0]*(eb-ea), 0, f.o[1]*.9-f.d[1]*(eb-ea))
                quad(q(0, y-.7), q(1, y-.7), q(1, y+2.3), q(0, y+2.3), jit(CREAM, .03), side_o)
                beam3(q(.12, y+.2), q(.88, y+.2), .1, .12, WOOD); beam3(q(.12, y+1.9), q(.88, y+1.9), .1, .12, WOOD)
                for t in (.12, .5, .88): beam3(q(t, y+.2), q(t, y+1.9), .1, .1, WOOD)
                quad(q(.14, y+.25), q(.86, y+.25), q(.86, y+1.85), q(.14, y+1.85), GLASS, side_o)
            quad(f(a[0], y-.7, 0), f(b[0], y-.7, b[1]), f(c[0], y-.7, 0), f(a[0], y-.7, 0), jit(BASE, .03), (0, -1, 0))
            quad(f(a[0], y+2.3, 0), f(b[0], y+2.3, b[1]), f(c[0], y+2.3, 0), f(a[0], y+2.3, 0), jit(PALE, .03), (0, 1, 0))
    for i in range(3): dormer(f, 1.8+i*2.7)


def make(ring):
    for i in range(len(ring)):
        a, b = ring[i], ring[(i+1) % len(ring)]
        f = F(a, b, ring)
        mx, mz = (a[0]+b[0])/2, (a[1]+b[1])/2
        if math.dist((mx, mz), (334.5, -1193)) < 9 and f.L > 8: continue
        if f.L > 1:
            rect(f, 0, f.L, 0, EAVE, CREAM, 0)
            n = int(f.L/3.0)
            for j in range(n):
                for k in range(6): window(f, f.L/n*(j+.5), 1.2+k*3.6, 1.2, 1.9)
    front(F((323, -1205), (346, -1181), ring))
    a, b = (346, -1181), (408, -1229)
    f = F(a, b, ring)
    if math.dist(f.a, a) > 1: f = F(b, a, ring)
    side(f)
    top = inset(ring, 3.2)
    for i in range(len(ring)):
        j = (i+1) % len(ring); f = F(ring[i], ring[j], ring)
        col = RED if (ring[i][0]+ring[j][0])/2 > 360 else SLATE3
        quad(P(ring[i][0], EAVE, ring[i][1]), P(ring[j][0], EAVE, ring[j][1]), P(top[j][0], EAVE+3.2, top[j][1]), P(top[i][0], EAVE+3.2, top[i][1]), jit(col, .03), (f.o[0], .7, f.o[1]))
    roof([top], EAVE+3.2, SLATE3)


if __name__ == '__main__':
    random.seed(1896)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 145114533 and e['type'] == 'way')
    ring = straighten([((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in e['geometry']][:-1])
    make(ring)
    save('beke', [((295, -1155, 12), (335, -1193, 12)), ((385, -1155, 8), (365, -1197, 11)), ((300, -1110, 65), (360, -1205, 12))], (360, -1210))
