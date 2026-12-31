"""The Parisi Udvar (Schmahl, 1913) on its mapped outline: the corner front with its gateway, the two many-sided bays, the clock gable and
the two turrets, and the long sides, wearing photographs straightened by tools/hybrid/parisi_flat.py. Ground floor modelled. No shop names.
blender -b --factory-startup -P tools/blender/parisi.py [-- preview_folder]; then tools/hybrid/parisi_model.py"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *
import sheets

PINK, PALE, BASE = (.55, .37, .30), (.70, .56, .46), (.36, .25, .21)
WHITE, GREEN, OCHRE, DARK = (.80, .76, .68), (.20, .34, .27), (.74, .58, .30), (.07, .07, .07)
ROOF, ROOF2 = (.36, .24, .19), (.42, .29, .22)
GF, BAL, CORN, UP, SIDE = 5.0, 13.4, 28.0, 32.2, 29.0
gresham.WALL, gresham.PALE = PINK, PALE


def photo(name, f, ring, s0, e=0.):
    """the outline (u, h) on wall f, showing the sheet from s0 at u = 0"""
    sheets.poly(name, f, ring, lambda u, h: (s0+u, h), e)


def box4(f, u0, u1, h0, h1): return [(u0, h0), (u1, h0), (u1, h1), (u0, h1)]


def pinnacle3(f, u, e, y0, h, w=.34):
    """a thin terracotta needle with its little knobs"""
    slab(f, u-w/2, u+w/2, y0, y0+h*.55, e-w/2, e+w/2, PINK)
    p = f.p(u, e); c = (float(p[0]), float(p[1]))
    lathe(c, [(w*.85, y0+h*.55), (w*.45, y0+h*.62), (w*.6, y0+h*.66), (.03, y0+h)], 6, PALE)


def cafe(f, m, r, e):
    """the ground floor's arch: a dark front in a green wooden frame under a round head"""
    arch(f, m, .25, 3.9, r, GREEN, BASE, e+.08)
    slab(f, m-r, m+r, 2.9, 3.15, e+.1, e+.2, GREEN); slab(f, m-r, m+r, .25, .95, e+.1, e+.18, GREEN)


def turret(c):
    """above the corner bay: a white eight-sided drum, the terracotta crown and its needle"""
    lathe(c, [(1.55, UP-.6), (1.55, 36.6), (1.95, 37.0), (1.95, 37.4), (1.4, 37.6)], 8, WHITE, cap=False)
    lathe(c, [(1.57, 35.9), (1.8, 36.1), (1.57, 36.4)], 8, PINK)
    lathe(c, [(1.1, 37.4), (1.1, 39.4), (1.45, 39.6), (1.2, 39.9), (.85, 40.7), (.45, 41.2), (.6, 41.5), (.25, 42.0), (.04, 43.6)], 8, PINK)
    for k in range(8):
        a = TAU*k/8; q = (c[0]+1.3*math.cos(a), c[1]+1.3*math.sin(a))
        lathe(q, [(.2, 37.4), (.15, 39.5), (.02, 40.8)], 5, PALE)
        t = TAU*(k+.5)/8; g = frame(c, (math.cos(t), math.sin(t)), -.3, .3, 1.1*math.cos(math.pi/8)+.04)
        rect(g, .12, .48, 37.8, 39.1, DARK, 0)


def front(mid, right, out):
    W = lambda s, e: mid+right*s+out*e
    # the plan from the viewer's left to right: (s, e)
    P_ = [(-8.0, -1.6), (-8.1, -.35), (-6.75, 1.0), (-4.5, 1.0), (-4.2, .35), (4.2, .35), (4.5, 1.0), (6.75, 1.0), (8.1, -.35), (8.0, -1.6)]
    at = -10.35; walls = []
    for i in range(len(P_)-1):
        f = sheets.wall(W(*P_[i]), W(*P_[i+1])); walls.append((f, at)); at += f.L
    for i, (f, s0) in enumerate(walls):
        if i == 4: continue
        photo('front', f, box4(f, 0, f.L, GF, CORN), s0)
        photo('front', f, box4(f, 0, f.L, CORN, UP), s0, -.06)
        slab(f, -.05, f.L+.05, CORN-.25, CORN+.3, -.1, .45, PINK); slab(f, -.05, f.L+.05, BAL-.55, BAL, -.1, .65, PINK)
        slab(f, -.05, f.L+.05, UP-.1, UP+.25, -.3, .25, PINK)
        for u in (0, f.L): pinnacle3(f, u, -.1, UP, 2.2, .26)
        rect(f, 0, f.L, 0, GF, BASE, 0); slab(f, -.05, f.L+.05, GF-.35, GF+.1, -.1, .25, PINK)
        if f.L > 1.8: cafe(f, f.L/2, min(f.L/2-.2, 1.0), 0)
    # the middle: gateway below, the clock gable above
    f = sheets.wall(W(-4.2, 0), W(4.2, 0)); c = 4.2
    for u0, u1, e in ((-4.2, -2.65, .35), (-2.65, 2.65, 0.), (2.65, 4.2, .35)): photo('front', f, box4(f, c+u0, c+u1, GF, CORN), -4.2, e)
    for s in (-1, 1):
        u = c+s*2.65; quad(f(u, GF, 0), f(u, GF, .35), f(u, CORN, .35), f(u, CORN, 0), jit(PINK, .02), (-f.d[0]*s, 0, -f.d[1]*s))
    half = [(-3.1, CORN), (-3.05, 31.6), (-2.45, 33.5), (-1.2, 35.0), (-.35, 35.9), (0, 36.5)]
    ring = [(c+u, y) for u, y in half]+[(c-u, y) for u, y in half[-2::-1]]
    photo('front', f, ring, -4.2, .1)
    for i in range(len(ring)-1):
        (a, y), (b, z) = ring[i], ring[i+1]; beam3(f(a, y, -.1), f(b, z, -.1), .5, .3, PINK)
    for s in (-1, 1):
        photo('front', f, box4(f, *sorted((c+s*3.05, c+s*4.2)), CORN, UP), -4.2, -.15)
        pinnacle3(f, c+s*3.35, .1, 31.8, 5.0, .4)
        slab(f, *sorted((c+s*3.0, c+s*4.2)), UP-.1, UP+.25, -.4, .2, PINK)
    pinnacle3(f, c, -.1, 36.3, 2.8, .45)
    slab(f, c-2.65, c+2.65, CORN-.25, CORN+.3, 0, .4, PINK); slab(f, c-2.9, c+2.9, BAL-.55, BAL, 0, 1.0, PINK)
    for u0, u1, e in ((-4.2, -2.65, .35), (2.65, 4.2, .35)): slab(f, c+u0, c+u1, BAL-.55, BAL, e, e+.65, PINK); slab(f, c+u0, c+u1, CORN-.25, CORN+.3, e, e+.45, PINK)
    # the pointed gateway
    rect(f, 0, 8.4, 0, GF, PINK, 0); rect(f, c-2.2, c+2.2, 0, GF, DARK, .03)
    for s in (-1, 1):
        slab(f, c+s*2.45-.3, c+s*2.45+.3, 0, GF, 0, .45, PINK); slab(f, c+s*3.5-.45, c+s*3.5+.45, 0, GF, 0, .35, BASE)
        for k in (.6, 1.5): slab(f, c+s*k-.06, c+s*k+.06, 0, GF, .03, .12, GREEN)
    slab(f, c-2.2, c+2.2, 4.4, GF, 0, .2, GREEN)
    # behind the upper stage and the turrets
    for s in (-1, 1):
        q = W(s*5.7, -.5); turret((float(q[0]), float(q[1])))
    ring_ = [W(s, e-.4) for s, e in P_]
    roof([[(float(p[0]), float(p[1])) for p in ring_]], UP, ROOF2)


def side(f):
    """a long side: the photographed stretch (a pair and a triple of windows) repeated, a pilaster between"""
    PIL_, P0_, P1_ = (-1.45, -.5), -.5, 9.0
    n = max(int(round(f.L/10.45)), 1); w = f.L/n; k = w/10.45
    for i in range(n):
        u = i*w
        for a, b, s0, s1 in ((u, u+.95*k, *PIL_), (u+.95*k, u+w, P0_, P1_)):
            sheets.poly('side', f, box4(f, a, b, GF, SIDE), lambda x, h, a=a, b=b, s0=s0, s1=s1: (s0+(x-a)/(b-a)*(s1-s0), h))
        slab(f, u, u+.95*k, BAL, CORN, 0, .12, PINK) if False else None
        pinnacle3(f, u+.45*k, .15, SIDE, 3.0 if i % 2 == 0 else 2.2, .3)
        if i % 2 == 1 or n == 1:      # a curved gable over the triple window
            m = u+6.2*k
            gable_wall(f, [(m+x, y) for x, y in ((-2.2, SIDE), (-1.9, 30.8), (-1.0, 32.0), (0, 32.5), (1.0, 32.0), (1.9, 30.8), (2.2, SIDE))], SIDE, .05)
            circle_ = [(m+.75*math.cos(TAU*j/14), 30.7+.75*math.sin(TAU*j/14)) for j in range(15)]
            for a, b in zip(circle_, circle_[1:]): beam3(f(*a, .12), f(*b, .12), .2, .12, PALE)
            for x in (-2.3, 2.3): pinnacle3(f, m+x, 0, SIDE, 3.2, .3)
            pinnacle3(f, m, 0, 32.4, 1.8, .26)
    slab(f, 0, f.L, SIDE-.1, SIDE+.35, -.1, .5, PINK); slab(f, 0, f.L, BAL-.55, BAL, -.1, .65, PINK)
    rect(f, 0, f.L, 0, GF, BASE, 0); slab(f, 0, f.L, GF-.35, GF+.1, -.1, .25, PINK)
    m_ = max(int(f.L/3.4), 1)
    for i in range(m_): cafe(f, f.L*(i+.5)/m_, min(1.3, f.L/m_/2-.25), 0)


def make(ring):
    ring = straighten(ring); face = None
    for i in range(len(ring)):
        a, b = np.array(ring[i]), np.array(ring[(i+1) % len(ring)])
        f = sheets.wall(a, b)
        if inside(ring, tuple((a+b)/2+f.o*.4)): a, b = b, a; f = sheets.wall(a, b)
        if f.o[0] > .6 and 10 < f.L < 20: face = f
        else: side(f)
    assert face, 'no corner front'
    front(face.p(face.L/2), face.d, face.o)
    top = inset(ring, 3.5)
    for i in range(len(ring)):
        j = (i+1) % len(ring); g = F(ring[i], ring[j], ring)
        quad(P(ring[i][0], SIDE, ring[i][1]), P(ring[j][0], SIDE, ring[j][1]), P(top[j][0], 31.6, top[j][1]), P(top[i][0], 31.6, top[i][1]), jit(ROOF, .03), (g.o[0], .9, g.o[1]))
    roof([top], 31.6, ROOF2)


if __name__ == '__main__':
    random.seed(24324025)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 24324025 and e['type'] == 'way')
    ring = [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in e['geometry']][:-1]
    make(ring)
    sheets.save_panels('parisi')
    save('parisi_base', [((52, 478, 14), (16, 466, 17)), ((45, 485, 3), (16, 468, 17)), ((60, 520, 60), (-10, 460, 16))], (-12, 460))
