"""The Corinthia (the Grand Hotel Royal, 1896) on its mapped outline, after a photograph on Wikimedia Commons (looked at, not copied):
white stone and ochre walls, the round-headed mezzanine, the giant white columns of the middle, the grey mansard with its three domes,
the glass links to the wings. No lettering.
blender -b --factory-startup -P tools/blender/corinthia.py [-- preview_folder]"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *

WHITEST, OCHRE, BASE = (.85, .83, .78), (.88, .65, .34), (.66, .63, .57)
DOME, DOME2, LINK = (.30, .33, .37), (.37, .40, .44), (.20, .32, .34)
EAVE, TOP = 23.0, 26.6
gresham.WALL, gresham.PALE = OCHRE, WHITEST


def bands(f, u0, u1, e):
    rect(f, u0, u1, 0, 10.2, BASE, e+.03)
    for k in range(18): slab(f, u0, u1, .3+k*.55, .3+k*.55+.45, e, e+.09, WHITEST if k > 8 else BASE)
    slab(f, u0, u1, 5.0, 5.45, e, e+.45, WHITEST); slab(f, u0, u1, 10.2, 10.75, e, e+.6, WHITEST)
    slab(f, u0, u1, 18.5, 18.85, e, e+.35, WHITEST)
    cornice(f, u0, u1, EAVE-.75, 1.0, u1-u0 > 3); slab(f, u0, u1, EAVE-1.1, EAVE-.75, e, e+.2, WHITEST)


def front(f, u0, u1, e=0., bay=3.1, floors=True):
    L = u1-u0
    if L < .3: return
    rect(f, u0, u1, 0, EAVE, OCHRE, e); bands(f, u0, u1, e)
    n = max(int(round(L/bay)), 1)
    for i in range(n):
        m, w = u0+L*(i+.5)/n, min(1.0, L/n/bay)
        window(f, m, 1.0, 2.5*w, 3.2, 0, e+.1)
        arch(f, m, 6.2, 8.4, .65*w, WHITEST, WHITEST, e+.1)
        for y, h, hood in ((11.6, 2.5, 1), (15.4, 2.3, 1), (19.4, 1.8, 0)):
            window(f, m, y, 1.3*w, h, 0, e+.02)
            slab(f, m-.95*w, m+.95*w, y-.4, y-.2, e, e+.22, WHITEST)
            for s in (-1, 1): slab(f, m+s*.82*w-.13, m+s*.82*w+.13, y-.2, y+h+.2, e, e+.1, WHITEST)
            slab(f, m-w, m+w, y+h+.25, y+h+.48, e, e+(.35 if hood else .18), WHITEST)
            if hood: relief(f, m, y+h+.75, 1.0*w, .4, e)
    for i in range(n+1):
        u = min(max(u0+L*i/n, u0+.2), u1-.2)
        slab(f, u-.2, u+.2, 10.75, EAVE-1.1, e, e+.14, WHITEST)


def dome(f, u, e, base, a, h, col):
    """a corner pavilion: a square white attic with a window on each face under a curved four-sided dome"""
    p = f.p(u, e-a); c = np.array(p)
    box(p, f.d, base, base+3.0, a*2, a*2, WHITEST)
    for d in (f.o, -f.o, f.d, -f.d):
        g = frame(c, d, -a, a, a+.04); arch(g, a, base+.5, base+1.7, .6, WHITEST, WHITEST, 0.)
    box(p, f.d, base+3.0, base+3.4, a*2+.7, a*2+.7, WHITEST)
    q = (float(c[0]), float(c[1])); turn = math.atan2(f.d[1], f.d[0])+math.pi/4; r = a*math.sqrt(2)
    lathe(q, [(r, base+3.4), (r*.99, base+3.4+h*.25), (r*.86, base+3.4+h*.5), (r*.6, base+3.4+h*.75), (r*.3, base+3.4+h*.9), (.3, base+3.4+h)], 4, col, turn, turn+TAU)
    box(p, f.d, base+3.3+h, base+3.9+h, a*.7, a*.7, col)
    lathe(q, [(.35, base+3.9+h), (.45, base+4.4+h), (.1, base+4.9+h), (.04, base+6.0+h)], 8, DOME2)
    for s in (-1, 1):
        o = f.p(u+s*a, e+.15); lathe((float(o[0]), float(o[1])), [(.3, base+.0), (.5, base+.7), (.15, base+1.2), (.3, base+1.6), (.03, base+2.1)], 8, WHITEST)


def main_front(f):
    m = f.L/2; E = .7
    front(f, 0, 3.6, .35); front(f, f.L-3.6, f.L, .35); front(f, 3.6, m-6.4); front(f, m+6.4, f.L-3.6); front(f, m-6.4, m+6.4, E)
    for u, s, e in ((3.6, 1, .35), (f.L-3.6, -1, .35), (m-6.4, -1, E), (m+6.4, 1, E)):
        quad(f(u, 0, 0), f(u, 0, e), f(u, EAVE, e), f(u, EAVE, 0), jit(WHITEST, .02), (f.d[0]*s, 0, f.d[1]*s))
    for u in (-5.6, -1.85, 1.85, 5.6):      # the giant columns and the figures above them
        slab(f, m+u-.55, m+u+.55, 10.75, 11.6, E, E+1.0, WHITEST)
        column(f, m+u, E+.55, 11.6, 18.5, .36, WHITEST, WHITEST)
        figure(f, m+u, 18.85, 2.3, E+.4, 0)
    balcony(f, m-6.4, m+6.4, 11.3, E, .9); balcony(f, m-5.0, m+5.0, 6.0, E, 1.0)
    for u, y in ((1.8, 6.0), (f.L-1.8, 6.0), (1.8, 11.3), (f.L-1.8, 11.3), (1.8, 15.2), (f.L-1.8, 15.2)): balcony(f, u-1.5, u+1.5, y, .35, .8)
    # the canopy over the door
    slab(f, m-5.2, m+5.2, 4.1, 4.75, E, E+2.6, IRONC); slab(f, m-5.3, m+5.3, 4.75, 4.85, E, E+2.7, GOLD)
    for u, col in ((-4.2, (.55, .12, .10)), (-1.4, (.86, .86, .84)), (1.4, (.2, .3, .6)), (4.2, (.16, .36, .2))):
        beam3(f(m+u, 11.4, E+.9), f(m+u, 14.2, E+2.2), .08, .08, IRONC)
        for s in (1, -1): quad(f(m+u+s*.02, 14.2, E+2.2), f(m+u+s*.02, 13.0, E+1.65), f(m+u+s*.02, 11.6, E+1.8), f(m+u+s*.02, 12.8, E+2.35), col, (f.d[0]*s, 0, f.d[1]*s))
    dome(f, 2.9, .35, EAVE, 2.7, 4.2, DOME); dome(f, f.L-2.9, .35, EAVE, 2.7, 4.2, DOME)
    dome(f, m, -.2, EAVE, 4.6, 3.4, DOME)
    for u in np.arange(7.2, f.L-6.8, 2.9):
        if abs(u-m) < 5.6: continue
        slab(f, u-.75, u+.75, EAVE, EAVE+2.2, -1.6, -.4, WHITEST); window(f, u, EAVE+.45, .85, 1.3, 0, -.38)
        slab(f, u-.95, u+.95, EAVE+2.2, EAVE+2.45, -1.8, -.25, WHITEST)
    balustrade(f, 0, f.L, EAVE, .9, WHITEST, .3)


def link(f):
    """the glass between the old house and a wing"""
    rect(f, 0, f.L, 0, EAVE+.1, LINK)
    for u in np.arange(0, f.L+.1, f.L/max(int(f.L/1.4), 1)): slab(f, u-.05, u+.05, 0, EAVE+.1, 0, .08, DOME2)
    for y in np.arange(3.6, EAVE-2, 3.6): slab(f, 0, f.L, y, y+.14, 0, .1, DOME2)


def make(ring):
    sides = [F(a, b, ring) for a, b in zip(ring, ring[1:]+ring[:1])]
    road = np.array((-.81, .58))
    old = max((f for f in sides if f.o @ road > .95 and f.L > 30), key=lambda f: f.L)
    for f in sides:
        if f.L < .3: continue
        if f is old: main_front(f)
        elif f.L < 10.5: link(f)
        else:
            front(f, 0, f.L, 0, 3.4)
            balustrade(f, 0, f.L, EAVE, .9, WHITEST, .3)
    top = inset(ring, 3.2)
    for i in range(len(ring)):
        j = (i+1) % len(ring); g = sides[i]
        quad(P(ring[i][0], EAVE+.1, ring[i][1]), P(ring[j][0], EAVE+.1, ring[j][1]), P(top[j][0], TOP, top[j][1]), P(top[i][0], TOP, top[i][1]), jit(DOME, .03), (g.o[0], .9, g.o[1]))
    roof([top], TOP, DOME2)


if __name__ == '__main__':
    random.seed(258726164)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 258726164 and e['type'] == 'way')
    ring = [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in e['geometry']][:-1]
    make(ring)
    save('corinthia', [((835, -530, 14), (889, -569, 15)), ((860, -545, 4), (888, -567, 14)), ((790, -480, 90), (905, -585, 10))], (905, -585))
