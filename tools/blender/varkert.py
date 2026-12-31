"""The Castle Garden Bazaar (Ybl, 1875-83): blender -b --factory-startup -P tools/blender/varkert.py [-- preview_folder]
x and z are the city's own, heights count from the pavement in front (10.4 m on the map). The line of the front is
the mapped one; heights, ornament and colours from photographs on Wikimedia Commons. Statues and paintings are only shapes."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import museum as M
from museum import F, rect, slab, figure, beam3

WALL, BASE, STO, WHITE = (.77, .71, .58), (.71, .66, .55), (.83, .80, .71), (.86, .84, .77)
TERRA, BRICK, WOOD, DARK = (.62, .33, .22), (.73, .58, .37), (.27, .14, .07), (.14, .12, .10)
PAVE, ZINC, TILE, GREEN, RIB, GOLD, BRONZE, BLUE = (.70, .66, .57), (.45, .49, .49), (.56, .25, .17), (.37, .55, .48), (.55, .70, .62), (.75, .56, .18), (.19, .22, .20), (.30, .40, .55)
M.WHITE = WHITE
H, T = 8.5, 13.6      # the garden terrace, the top of the stair pavilion


class W(F):
    """a wall from a to b that looks to the river; e out of it"""
    def __init__(s, a, b):
        s.a = np.array(a, float); d = np.array(b, float)-s.a; s.L = float(np.linalg.norm(d)); s.d = d/s.L; s.o = np.array((s.d[1], -s.d[0]))
    def moved(s, e):
        g = W.__new__(W); g.a, g.d, g.o, g.L = s.a+s.o*e, s.d, s.o, s.L; return g
    def turned(s, u, e, way, L):
        """a side wall at u that runs back from e, looking the way of -way"""
        a = s.p(u, e); g = W.__new__(W); g.a, g.L = a, L; g.d = -s.o; g.o = s.d*way; return g


def out(f): return (float(f.o[0]), 0, float(f.o[1]))


def post(f, u, y0, y1, r, e, col=WHITE, n=10):
    """a round column with a base and a capital"""
    p = f.p(u, e); c = (float(p[0]), float(p[1]))
    slab(f, u-r*1.45, u+r*1.45, y0, y0+r*.9, e-r*1.45, e+r*1.45, STO)
    lathe(c, [(r*1.3, y0+r*.9), (r, y0+r*1.6), (r*.84, y1-r*2.2), (r*1.05, y1-r*2), (r*.9, y1-r*1.7), (r*1.45, y1-r*.6)], n, col)
    slab(f, u-r*1.5, u+r*1.5, y1-r*.6, y1, e-r*1.5, e+r*1.5, STO)


def vase(f, u, y, e, s=1.):
    p = f.p(u, e); lathe((float(p[0]), float(p[1])), [(.2*s, y), (.1*s, y+.18*s), (.33*s, y+.45*s), (.38*s, y+.8*s), (.2*s, y+.92*s), (.3*s, y+1.0*s), (0, y+1.15*s)], 8, STO)


def rail(f, a, b, e, h=1.05):
    """turned balusters between a pier at a = (u, y) and at b, level or climbing"""
    (u0, y0), (u1, y1) = a, b; y = lambda u: y0+(y1-y0)*(u-u0)/(u1-u0)
    for v, t in ((.08, .24), (h-.1, .32)): beam3(f(u0, y0+v, e), f(u1, y1+v, e), t, .18, STO)
    n = max(int(abs(u1-u0)/.42), 1)
    for i in range(n+1):
        u = u0+(u1-u0)*i/n
        if i % 10 == 0 or i == n: slab(f, u-.22, u+.22, y(u), y(u)+h+.12, e-.17, e+.17, STO); continue
        p = f.p(u, e); v = y(u)+.14; q = h-.36
        lathe((float(p[0]), float(p[1])), [(.09, v), (.055, v+q*.1), (.12, v+q*.34), (.05, v+q*.72), (.085, v+q)], 6, WHITE, cap=False)


def opening(f, a, b, y0, top, c, r, spring, col, deep=.55, fill='window', spandrel=TERRA, sill=None):
    """the wall from u=a to b and y0 to top with a round-headed opening, its ring of stones and what stands in it"""
    sill = y0 if sill is None else sill
    arc = [(c-r*math.cos(math.pi*k/16), spring+r*math.sin(math.pi*k/16)) for k in range(17)]
    for p, q in ((a, c-r), (c+r, b)):
        if q-p > .02: rect(f, p, q, y0, spring, col)
    if a < c-r: rect(f, a, c-r, spring, top, col)
    if c+r < b: rect(f, c+r, b, spring, top, col)
    if sill > y0: rect(f, c-r, c+r, y0, sill, col); slab(f, c-r-.15, c+r+.15, sill-.14, sill, 0, .18, STO)
    cl = jit(col, .02)
    for (p, y), (q, z) in zip(arc, arc[1:]):
        quad(f(p, y), f(q, z), f(q, top), f(p, top), cl, out(f))
        quad(f(p, y), f(q, z), f(q, z, -deep), f(p, y, -deep), jit(STO, .02), (0, -1, 0))
    for s in (-1, 1): quad(f(c+s*r, sill), f(c+s*r, spring), f(c+s*r, spring, -deep), f(c+s*r, sill, -deep), jit(STO, .03), (-s*f.d[0], 0, -s*f.d[1]))
    n = 11
    for k in range(n):      # the ring of stones, every other one standing out
        t0, t1 = math.pi*k/n, math.pi*(k+1)/n; e = .14 if k % 2 else .09; R = r+.34
        q = [f(c-m*math.cos(t), spring+m*math.sin(t), e) for m, t in ((r, t0), (R, t0), (R, t1), (r, t1))]; quad(*q, jit(WHITE, .03), out(f))
    slab(f, c-.17, c+.17, spring+r-.06, spring+r+.5, 0, .26, STO)
    for s in (-1, 1):
        slab(f, c+s*r-.3, c+s*r+.3, spring-.22, spring, 0, .2, STO)
        if spandrel is not None and top > spring+r+.25 and (b-a)/2 > r+.3:      # red-brown fields over the arch's shoulders
            x = c+s*(r+.25); quad(f(x, spring+r*.6, .025), f(x, top-.25, .025), f(c+s*r*.3, top-.25, .025), f(c+s*r*.72, spring+r*.98, .025), jit(spandrel, .04), out(f))
    if fill is None: return
    quad(f(c-r, sill), f(c+r, sill), f(c+r, sill, -deep), f(c-r, sill, -deep), jit(STO, .02), (0, 1, 0))
    g = f.moved(-deep+.04); col2 = GLASS if fill == 'window' else DARK
    quad(*[g(c-r, sill), g(c+r, sill), g(c+r, spring), g(c-r, spring)], col2, out(f))
    for (p, y), (q, z) in zip(arc, arc[1:]): tri(g(p, y), g(q, z), g(c, spring), col2); tri(g(p, y), g(c, spring), g(q, z), col2)
    if fill != 'window': return
    for u in (c-r+.07, c-r/3, c+r/3, c+r-.07): slab(g, u-.06, u+.06, sill, spring, 0, .1, WOOD)
    for y in (sill+.08, sill+(spring-sill)*.55, spring): slab(g, c-r, c+r, y-.07, y+.07, 0, .11, WOOD)
    for k in range(1, 4): t = math.pi*k/4; beam3(g(c, spring, .06), g(c-r*math.cos(t), spring+r*math.sin(t), .06), .09, .08, WOOD)
    for (p, y), (q, z) in zip(arc, arc[1:]): beam3(g(p, y-.06, .06), g(q, z-.06, .06), .14, .1, WOOD)


def rustic(f, u0, u1, y0, y1, e=0., step=.62, col=BASE):
    for y in np.arange(y0, y1-.2, step): slab(f, u0, u1, y+.05, min(y+step-.05, y1), e, e+.1, col)


def cornice(f, u0, u1, y, o=.55):
    slab(f, u0, u1, y, y+.18, 0, o*.45, STO); slab(f, u0, u1, y+.18, y+.42, 0, o, WHITE); slab(f, u0, u1, y+.42, y+.52, 0, o*.8, STO)
    for u in np.arange(u0+.2, u1-.15, .5): slab(f, u-.09, u+.09, y-.18, y, 0, o*.35, STO)


def deck(f, u0, u1, y, e0, e1, col=PAVE): quad(f(u0, y, e0), f(u1, y, e0), f(u1, y, e1), f(u0, y, e1), jit(col, .02), (0, 1, 0))


def pergola(f, u0, u1, y, e0, e1, n, h=3.9):
    """columns of stone and square piers of brick by turns, two beams and rafters across"""
    w = (u1-u0-.7)/n
    for j in range(n+1):
        u = u0+.35+w*j
        for e in (e0, e1):
            if j % 2:
                slab(f, u-.3, u+.3, y, y+h, e-.3, e+.3, BRICK)
                for v in (0, h-.3): slab(f, u-.44, u+.44, y+v, y+v+.3, e-.44, e+.44, STO)
            else: post(f, u, y, y+h, .26, e)
    for e in (e0, e1): slab(f, u0, u1, y+h, y+h+.32, e-.18, e+.18, WHITE)
    lo, hi = min(e0, e1)-.75, max(e0, e1)+.75
    for u in np.arange(u0+.25, u1, .8): slab(f, u-.07, u+.07, y+h+.32, y+h+.55, lo, hi, WHITE)


def shops(a, b, deep):
    """a row of eleven arched shops under a terrace"""
    f = W(a, b); n = 11; w = f.L/n; r = w*.33; spring = H-2.35-r*.4
    for j in range(n):
        u = (j+.5)*w; opening(f, j*w, (j+1)*w, 0, H-.55, u, r, spring, WALL, sill=.45)
        slab(f, u-w/2, u+w/2, 0, .45, 0, .2, BASE)
    for j in range(n+1):
        u = min(max(j*w, .4), f.L-.4); rustic(f, u-.36, u+.36, .45, spring-.3, 0)
        post(f, u, spring-.2, H-.55, .17, .3); slab(f, u-.4, u+.4, 0, spring-.2, 0, .45, STO)
        slab(f, u-.42, u+.42, H+.02, H+1.25, -.05, .42, STO); vase(f, u, H+1.25, .18)
        if 0 < j < n and j % 2: slab(f, u-.5, u+.5, 0, 1.35, .45, 1.45, BASE); slab(f, u-.62, u+.62, 1.35, 1.55, .35, 1.55, STO); figure(f, u, 1.55, 2.2, .95)
        if j < n: rail(f, (j*w+.42, H+.05), ((j+1)*w-.42, H+.05), .18)
    cornice(f, 0, f.L, H-.55, .6); slab(f, 0, f.L, H-.05, H+.04, -deep, .5, STO)
    deck(f, 0, f.L, H+.045, -deep, 0)
    for s, u in ((-1, 0), (1, f.L)):      # the ends
        q = f.turned(u, 0, s, deep); rect(q, 0, deep, -2, H, WALL); rustic(q, 0, deep, .2, H-1); cornice(q, 0, deep, H-.55, .4); rail(q, (.3, H+.05), (deep-.3, H+.05), 0)
    rect(f.moved(-deep), 0, f.L, H-2, H, WALL)


def stair_pavilion(a, b):
    f = W(a, b); L, C = f.L, f.L/2; D = 6.5; G = 4.9; S, R = 8.8, 3.25      # half of the middle, spring and radius of the great arch
    for s in (-1, 1):      # the two towers beside the arch
        u0, u1 = sorted((C+s*R, C+s*G+s*1.0)); m = (u0+u1)/2
        slab(f, u0, u1, 0, T, -D, .5, WALL); rustic(f, u0, u1, .9, 6.9, .5); slab(f, u0-.1, u1+.1, 0, .9, .4, .78, BASE); cornice(f.moved(.5), u0-.2, u1+.2, 7.0, .45)
        for v in (u0+.28, u1-.28): slab(f, v-.24, v+.24, 7.6, T-.9, .5, .7, STO)
        for y in np.arange(8.0, T-1.4, .5): slab(f, m-.6, m+.6, y, y+.42, .5, .58, BASE)
        slab(f, u0-.15, u1+.15, T+.52, T+1.6, -.7, .75, STO); slab(f, u0-.25, u1+.25, T+1.6, T+1.8, -.8, .85, WHITE)
        M.WHITE = BRONZE
        figure(f, m, T+1.8, 2.3, .1, -.6); figure(f, m-.55, T+1.8, 1.4, .1, -1.); figure(f, m+.55, T+1.8, 1.4, .1, 1.)      # bronze groups
        M.WHITE = WHITE
    # the great arch: the wall over it, its painted spandrels, the coffered vault
    opening(f.moved(.5), C-R, C+R, S, T, C, R-.001, S, WALL, deep=4.4, fill=None, spandrel=None)
    for k in range(12):
        t0, t1 = math.pi*k/12, math.pi*(k+1)/12
        for m in range(5):
            e = .1-m*.82; q = lambda t, r, d: f(C+r*math.cos(t), S+r*math.sin(t), d); tm, h = (t0+t1)/2, (t1-t0)*.3
            quad(q(tm-h, R-.07, e-.15), q(tm-h, R-.07, e-.65), q(tm+h, R-.07, e-.65), q(tm+h, R-.07, e-.15), jit((.33, .26, .2), .06), (-math.cos(tm)*f.d[0], -math.sin(tm), -math.cos(tm)*f.d[1]))
    g = f.moved(-3.9)      # the painted back wall of the loggia with its door and balcony
    rect(g, C-R, C+R, 6.9, S, WALL)
    for k in range(16):
        t0, t1 = math.pi*k/16, math.pi*(k+1)/16
        for r0, r1, col in ((0, 1.9, WALL), (1.9, 2.35, (.30, .22, .16)), (2.35, 3.1, (.70, .50, .24)), (3.1, R, (.45, .32, .24))):
            quad(*[g(C+r*math.cos(t), S+r*math.sin(t)) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))], jit(col, .08), out(f))
    opening(g.moved(.05), C-1.2, C+1.2, 7.4, 11.0, C, .75, 9.6, WHITE, deep=.2, spandrel=None)
    slab(f, C-1.5, C+1.5, 6.75, 7.1, -3.9, -1.0, STO); rail(f, (C-1.4, 7.1), (C+1.4, 7.1), -1.15, .95)
    for s in (-1, 1): slab(f, C+s*1.15-.16, C+s*1.15+.16, 6.1, 6.75, -3.9, -1.3, STO)
    # below the balcony: the deep entrance
    g = f.moved(-2.6); rect(g, C-R, C+R, 0, 7.0, WALL); rustic(g, C-R, C-1.3, .5, 6.4); rustic(g, C+1.3, C+R, .5, 6.4)
    for u0, u1, y0, y1, e, col in ((-.85, .85, .0, 3.5, .06, WOOD), (-1.2, -.85, 0, 3.7, .2, WHITE), (.85, 1.2, 0, 3.7, .2, WHITE), (-1.4, 1.4, 3.7, 4.2, .35, WHITE), (-.9, .9, 4.6, 5.5, .12, TERRA)): slab(g, C+u0, C+u1, y0, y1, 0, e, col)
    quad(g(C-1.3, 4.2, .2), g(C+1.3, 4.2, .2), g(C, 4.65, .2), g(C, 4.65, .2), STO, out(f))
    for u in np.arange(C-R+.3, C+R, .28): slab(f, u-.025, u+.025, 0, 1.5, .15, .2, DARK)
    slab(f, C-R, C+R, 1.45, 1.55, .13, .22, DARK)
    cornice(f.moved(.5), C-G-1.1, C+G+1.1, T-.52, .65)
    slab(f, C-.9, C+.9, T-1.0, T-.45, .5, .8, STO); slab(f, C-.6, C+.6, T-.88, T-.56, .8, .84, TERRA)
    deck(f, C-G-1, C+G+1, T+.01, -D, .5, ZINC); rail(f, (C-R+.1, T+.5), (C+R-.1, T+.5), .5); slab(f, C-R, C+R, T, T+.52, -.2, .7, STO)
    for s, u in ((-1, C-G-1.0), (1, C+G+1.0)):
        q = f.turned(u, .5, s, D+.5); rect(q, 0, D+.5, H-.3, T, WALL); cornice(q, 0, D+.5, T-.52, .4); opening(q.moved(.02), 1.2, D-.7, H, T-.55, (D+.5)/2, 1.4, H+2.2, WALL, deep=.3, sill=H+.3)
    rect(f.moved(-D), C-G-1, C+G+1, H-.3, T, WALL)
    for s in (-1, 1):      # the wings: a great arched window each, a terrace and a pergola over it
        u0, u1 = sorted((C+s*(G+1.0), C+s*L/2))
        m, r = C+s*8.15, 1.7; opening(f.moved(.3), u0, u1, 0, 7.0, m, r, 4.5, WALL, deep=.6, sill=.15)
        for p, q in ((u0, m-r-.45), (m+r+.45, u1)): rustic(f, p, q, .9, 4.2, .3)
        slab(f, u0, m-r, 0, .9, .25, .55, BASE); slab(f, m+r, u1, 0, .9, .25, .55, BASE); cornice(f.moved(.3), u0, u1, 7.0, .55)
        slab(f, u0, u1, 7.5, 7.62, -D, .8, STO); rail(f, (u0+.25, 7.6), (u1-.25, 7.6), .55)
        deck(f, u0, u1, 7.63, -D, .5); rect(f.moved(-D), u0, u1, 5, 7.6, WALL)
        q = f.turned(C+s*L/2, .3, s, D+.3); rect(q, 0, D+.3, -2, 7.6, WALL); rustic(q, 0, D+.3, .5, 6.5); cornice(q, 0, D+.3, 7.0, .4)
        pergola(f, u0, u1, 7.62, -.4, -3.6, 2, 4.1)
    deck(f, C-R, C+R, .02, -2.6, .6, STO)


def ramps(a, b):
    """up to the middle along the street, back outwards to the terrace; the gloriette over the middle"""
    f = W(a, b); L, C, G, MID = f.L, f.L/2, 8.8, 3.5
    for s in (-1, 1):
        x = lambda u: C+s*(C-u); u0, u1 = x(0), x(C-G)
        for ya, e0, e1 in ((.5, -4.3, 0), (H, -8.7, -4.3)):
            quad(f(u0, ya, e0), f(u1, MID, e0), f(u1, MID, e1), f(u0, ya, e1), jit(PAVE), (0, 1, 0))
            quad(f(u0, -2, e1), f(u1, -2, e1), f(u1, MID, e1), f(u0, ya, e1), jit(WALL if ya < 1 else BRICK), out(f))
            quad(f(u0, -2, e0), f(u0, -2, e1), f(u0, ya, e1), f(u0, ya, e0), jit(WALL), (s*f.d[0], 0, s*f.d[1]))
            beam3(f(u0, ya-.15, e1+.08), f(u1, MID-.15, e1+.08), .4, .34, WHITE); rail(f, (u0, ya), (u1, MID), e1-.1)
            for q in np.arange(.05, .99, .09):      # the piers under the climbing rail, the sunk fields between them
                u = u0+(u1-u0)*q; v = ya+(MID-ya)*q; slab(f, u-.33, u+.33, -1, v-.4, e1, e1+.16, STO)
                if v > 1.6: slab(f, u-.45, u+.45, v-.62, v-.4, e1, e1+.24, WHITE)
        slab(f, *sorted((u0, u1)), -2, .55, -.05, .28, BASE)
        a_, b_ = sorted((u0, u1)); rect(f.moved(-8.7), a_, b_, -2, H, BRICK); slab(f, a_, b_, H-.02, H+.04, -13, -8.6, STO); deck(f, a_, b_, H+.045, -13, -8.7)
        rail(f, (u0, H+.05), (u1, H+.05), -8.85)
        pergola(f, a_, b_, H+.05, -9.5, -12.6, 11)
    deck(f, 0, L, H-.04, -15.4, -13)
    slab(f, C-G, C+G, -2, MID-.45, -8.7, 1.0, WALL); slab(f, C-G, C+G, MID-.45, MID, -8.7, 1.3, STO); deck(f, C-G, C+G, MID+.01, -8.7, 1.3); rail(f, (C-G+.2, MID), (C+G-.2, MID), 1.05)
    rustic(f, C-G, C+G, .6, 2.9, 1.0); slab(f, C-G, C+G, -2, .6, 1.0, 1.4, BASE)
    for u in (-6, -3, 0, 3, 6): opening(f.moved(1.12), C+u-1.5, C+u+1.5, .6, MID-.45, C+u, .9, 1.95, WALL, deep=.5, fill='window' if u == 0 else 'dark', spandrel=None)
    for s in (-1, 1): p = C+s*(G-.7); slab(f, p-.5, p+.5, MID, MID+1.25, .4, 1.4, STO); figure(f, p, MID+1.25, 2.3, .9, s)
    g = f.moved(-6.2); slab(f, C-G, C+G, -2, H, -13, -6.3, WALL); cornice(g, C-G, C+G, H-.6, .5)
    for k, u in enumerate((-5.6, 0, 5.6)): opening(g.moved(.1), C+u-2.8, C+u+2.8, MID, H-.6, C+u, 1.45, MID+2.6, WALL, deep=.5, fill='window' if k == 1 else 'dark')
    for u in (-8.3, -2.9, 2.9, 8.3): post(g, C+u, MID, H-.65, .26, .45)
    A, top = 7.6, H+4.7; rail(f, (C-G+.2, H), (C+G-.2, H), -5.9); deck(f, C-G, C+G, H+.02, -13, -5.8)
    for e in (-7.2, -12.4):
        for k in range(3):
            u0 = C-A+2*A*k/3; u1 = u0+2*A/3
            for way in (1, -1):
                q = f.moved(e+way*.3)
                if way < 0: q.a, q.d, q.o = q.p(f.L), -f.d, -f.o; opening(q, f.L-u1, f.L-u0, H, top, f.L-(u0+u1)/2, 1.85, H+2.3, WALL, deep=.6, fill=None)
                else: opening(q, u0, u1, H, top, (u0+u1)/2, 1.85, H+2.3, WALL, deep=.6, fill=None)
        for k in range(4): post(f, C-A+2*A*k/3, H, H+2.3, .24, e+(.62 if e > -8 else -.62))
    for s in (-1, 1):
        for way in (1, -1):
            q = f.turned(C+s*(A-.3*way), -7.2, s*way, 5.2)
            if way < 0: q.a, q.d = q.p(5.2), -q.d
            opening(q, 0, 5.2, H, top, 2.6, 1.85, H+2.3, WALL, deep=.6, fill=None)
    slab(f, C-A-.6, C+A+.6, top, top+.3, -13.3, -6.3, STO); slab(f, C-A-.85, C+A+.85, top+.3, top+.6, -13.55, -6.05, WHITE)
    a0 = [(C-A-.3, -6.6), (C+A+.3, -6.6), (C+A+.3, -13.), (C-A-.3, -13.)]; a1 = [(C-A+2, -9.2), (C+A-2, -9.2), (C+A-2, -10.4), (C-A+2, -10.4)]
    for i in range(4):
        (u0, e0), (u1, e1), (v1, g1), (v0, g0) = a0[i], a0[(i+1) % 4], a1[(i+1) % 4], a1[i]
        n = f.p((u0+u1)/2, (e0+e1)/2)-f.p(C, -9.8); quad(f(u0, top+.6, e0), f(u1, top+.6, e1), f(v1, top+2., g1), f(v0, top+2., g0), jit(TILE), (float(n[0]), 1, float(n[1])))
    quad(*[f(u, top+2., e) for u, e in a1], jit(TILE), (0, 1, 0))
    for s in (-1, 1):      # the two green domes on their drums
        u = C+s*(A-2.3); p = f.p(u, -9.8); c = (float(p[0]), float(p[1])); y = top+.6
        lathe(c, [(2.2, y), (2.2, y+1.4), (2.5, y+1.6), (2.5, y+1.9), (1.95, y+1.95)], 8, WALL)
        prof = [(1.95, 0), (2.15, .5), (2.2, 1.1), (2.0, 1.9), (1.45, 2.7), (.7, 3.2), (.3, 3.4), (.34, 3.6), (.12, 3.9)]; y += 1.95
        lathe(c, [(r, y+h) for r, h in prof], 24, GREEN)
        for t in np.arange(8)*TAU/8:
            q = [(c[0]+r*1.02*math.cos(t), y+h, c[1]+r*1.02*math.sin(t)) for r, h in prof]; [beam3(m, o, .11, .11, RIB) for m, o in zip(q, q[1:])]
        lathe(c, [(.1, y+3.8), (.22, y+4.2), (.05, y+4.5), (.04, y+5.8), (0, y+5.9)], 8, GOLD)
        for t in np.arange(8)*TAU/8+TAU/16:
            o = (math.cos(t), math.sin(t)); k = (c[0]+2.12*o[0], c[1]+2.12*o[1]); box(k, (-o[1], o[0]), top+.95, top+1.75, .7, .1, DARK)
        for t in np.arange(4)*TAU/4+TAU/8: k = (c[0]+2.4*math.cos(t), c[1]+2.4*math.sin(t)); lathe(k, [(.14, top+2.5), (.3, top+2.9), (.1, top+3.2), (0, top+3.6)], 8, STO)


def south_pavilion(a, b):
    """the pavilion at the ramps' other end: rusticated below, an open hall above"""
    f = W(a, b); L, D, top = f.L, 8.6, H+5.6; n = 5; w = L/n
    slab(f, 0, L, -2, H, -D, -.3, WALL)
    for j in range(n): opening(f.moved(.3), j*w, (j+1)*w, 0, H-.55, (j+.5)*w, 1.3, H-3.4, WALL, deep=.55, fill='window' if j % 2 else 'dark', sill=.3); rail(f, (j*w+.5, H+.05), ((j+1)*w-.5, H+.05), .15)
    for j in range(n+1): u = min(max(j*w, .45), L-.45); rustic(f, u-.42, u+.42, .3, H-3.6, .3); vase(f, u, H+1.2, .15, 1.1)
    cornice(f.moved(.3), 0, L, H-.55, .55); deck(f, 0, L, H+.03, -D, .8)
    for j in range(n): opening(f.moved(-.25), j*w, (j+1)*w, H, top, (j+.5)*w, w*.33, H+3.1, WALL, deep=.6, fill=None)
    for j in range(n+1): u = min(max(j*w, .3), L-.3); post(f, u, H, H+3.1, .22, .1)
    g = f.moved(-3.6); slab(f, .4, L-.4, H, top, -D, -3.65, WALL)
    for j in range(n): opening(g, max(j*w, .4), min((j+1)*w, L-.4), H, top-.1, (j+.5)*w, .9, H+2.9, BRICK, deep=.04, sill=H+.1)
    for s, u in ((-1, .35), (1, L-.35)):
        q = f.turned(u, -.25, s, 3.4); opening(q, 0, 3.4, H, top, 1.7, 1.15, H+3.1, WALL, deep=.6, fill=None)
    cornice(f, -.2, L+.2, top, .7); slab(f, -.3, L+.3, top+.52, top+.7, -D-.2, .5, STO)
    rail(f, (.1, top+.7), (L-.1, top+.7), .4)
    R = [(0, .1), (L, .1), (L, -D), (0, -D)]; A_, B_ = (2.6, -D/2+.3), (L-2.6, -D/2-.3)
    for i, ridge in enumerate(((A_, B_), (B_, B_), (B_, A_), (A_, A_))):
        (u0, e0), (u1, e1) = R[i], R[(i+1) % 4]; m = f.p((u0+u1)/2, (e0+e1)/2)-f.p(L/2, -D/2)
        quad(f(u0, top+.72, e0), f(u1, top+.72, e1), f(ridge[0][0], top+2.4, ridge[0][1]), f(ridge[1][0], top+2.4, ridge[1][1]), jit(ZINC), (float(m[0]), 1, float(m[1])))
    figure(f, L-.6, top+1.75, 2.4, .4)


N = [(-971.6, 170.6), (-950.3, 215.3), (-942.1, 238.1)]


def photograph():
    """the stair pavilion's faces to the river go to the sheet (tools/hybrid/varkert_flat.py): s to the viewer's right from its middle,
    the loggia's back wall at 20+s, the entrance's at 32+s"""
    import stone, sheets
    f = W(N[1], N[2]); o, d, M_ = f.o, f.d, f.p(f.L/2, 0)
    V_, C_ = stone.V[:], stone.C[:]; stone.V.clear(); stone.C.clear(); sheets.NAMES.append('front')
    for i, c in enumerate(C_):
        t = np.array(V_[3*i:3*i+3], float); n = np.cross(t[2]-t[0], t[1]-t[0]); ar = np.linalg.norm(n); n = n/max(ar, 1e-9)
        q = t[:, [0, 2]]-M_; s = -(q@d); e = q@o; h = t[:, 1]; k = None
        if ar > .02 and n[0]*o[0]+n[2]*o[1] > .9 and np.abs(s).max() <= 12.15:
            if e.min() > (-.05 if np.abs(s).max() <= 6.2 else -.35) and e.max() < 1.2 and h.min() >= -.05 and h.max() <= (15.45 if np.abs(s).max() <= 6.2 else 9.1): k = s
            elif -3.95 < e.min() and e.max() < -3.6 and np.abs(s).max() <= 3.3 and 6.8 < h.min() and h.max() < 12.3: k = 20+s
            elif -2.65 < e.min() and e.max() < -2.15 and np.abs(s).max() <= 3.3 and h.max() <= 7.05: k = 32+s
        if k is None: stone.V.extend(V_[3*i:3*i+3]); stone.C.append(c); continue
        sheets.V.append(t); sheets.UV.append(list(zip(k, h))); sheets.K.append(0)
    sheets.save_panels('varkert')
if __name__ == '__main__':
    shops(N[0], N[1], 9.6); shops((-903.3, 356.5), (-889.7, 403.6), 8.2)
    stair_pavilion(N[1], N[2]); ramps((-945.4, 239.1), (-911.1, 332.6)); south_pavilion((-911.1, 332.6), (-902.3, 356.2))
    photograph()
    save('varkert_base', views=[((-900, 224, 8), (-946, 227, 8)), ((-840, 270, 35), (-935, 280, 5)), ((-895, 165, 14), (-955, 205, 6))], centre=(-930, 290))
