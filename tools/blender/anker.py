"""The Anker Palace on Deák Ferenc tér (Ignác Alpár, 1908-10): blender -b --factory-startup -P tools/blender/anker.py [-- preview_folder]
x and z are the city's own, heights count from the pavement. The outline and the courtyard are the mapped ones; heights,
ornament and colours from photographs on Wikimedia Commons. The women of the frieze are only shapes."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import F, rect, slab, figure, cornice, window, beam3
from mathutils.geometry import tessellate_polygon
from mathutils import Vector

WALL, LOW, STONE_, DARKS = (.70, .55, .30), (.54, .44, .27), (.77, .70, .55), (.38, .31, .21)
ROOF, LEAD, WOMAN, SHOP = (.40, .45, .46), (.55, .59, .60), (.72, .68, .56), (.16, .19, .22)
OUT = [(2.3, -66.1), (17.0, -67.3), (53.9, -70.3), (57.2, -70.0), (61.1, -68.7), (65.9, -66.0), (69.5, -62.6), (74.3, -56.4), (36.9, -26.6), (35.7, -25.9), (33.1, -25.2),
       (30.4, -26.3), (29.1, -27.0), (4.2, -49.2), (2.7, -51.5), (2.3, -53.5)]
YARD = [(22.6, -53.7), (21.7, -52.6), (34.2, -42.2), (50.8, -55.2), (50.1, -56.1)]
H = 26.0      # the main cornice
FLOORS = (13.3, 16.9, 20.5)


def up(f): return (f.o[0], 0, f.o[1])


def house(f, u0, u1, bay=3.3):
    """the ordinary front: shops, two darker floors, the frieze, three floors and an attic storey"""
    L = u1-u0
    if L < .3: return
    rect(f, u0, u1, 0, 12.7, LOW); rect(f, u0, u1, 12.7, H, WALL)
    cornice(f, u0, u1, 4.5, .35, False); slab(f, u0, u1, 8.6, 8.85, 0, .2, STONE_); cornice(f, u0, u1, 12.4, .6, False)
    slab(f, u0, u1, 23.4, 23.65, 0, .25, STONE_); cornice(f, u0, u1, H, .85); slab(f, u0, u1, H+.6, H+1.5, -.5, .15, WALL); slab(f, u0, u1, H+1.5, H+1.7, -.6, .3, STONE_)
    if L < 2.2: return
    n = max(int(L/bay+.5), 1); w = L/n
    for i in range(n+1): u = u0+w*i; slab(f, max(u-.35, u0), min(u+.35, u1), 0, 12.4, 0, .28, DARKS if i % 2 else LOW); slab(f, max(u-.28, u0), min(u+.28, u1), 12.9, 23.4, 0, .12, STONE_ if i in (0, n) else WALL)
    for i in range(n):
        u = u0+w*(i+.5)
        rect(f, u-w/2+.45, u+w/2-.45, .15, 3.9, SHOP, .04); slab(f, u-.04, u+.04, .15, 3.9, 0, .1, DARKS); slab(f, u-w/2+.4, u+w/2-.4, 3.2, 3.3, 0, .1, DARKS)
        for m in (-.45, .45): window(f, u+m*w/2, 5.3, w*.3, 2.6, 0, .04); window(f, u+m*w/2, 9.3, w*.3, 2.4, 0, .04)
        for y in FLOORS:
            for m in (-.4, .4): window(f, u+m*w/2, y+.4, w*.27, 2.2, 1 if y == FLOORS[0] else 0, .04)
        window(f, u, 23.9, w*.42, 1.6, 0, .04)
        for y in (16.55, 20.15): slab(f, u-w*.3, u+w*.3, y, y+.45, 0, .1, STONE_)


def arched(f, c, y, r):
    """the great half-round window high on the side front"""
    for k in range(16):
        t0, t1 = math.pi*k/16, math.pi*(k+1)/16; p = lambda t, R, e: f(c-R*math.cos(t), y+R*math.sin(t), e)
        quad(p(t0, r, .3), p(t1, r, .3), f(c, y, .3), f(c, y, .3), jit(GLASS, .02), up(f))
        quad(p(t0, r, .5), p(t0, r+.5, .5), p(t1, r+.5, .5), p(t1, r, .5), jit(STONE_, .02), up(f))
    for t in (.25, .5, .75): beam3(f(c, y, .36), f(c-r*math.cos(math.pi*t), y+r*math.sin(math.pi*t), .36), .1, .06, STONE_)
    slab(f, c-r-.6, c+r+.6, y-.35, y, 0, .6, STONE_)


def shaft(f, u, y0, y1, r, e):
    p = f.p(u, e); c = (float(p[0]), float(p[1])); box(p, f.d, y0, y0+.35, r*2.8, r*2.8, STONE_)
    lathe(c, [(r*1.3, y0+.35), (r*1.05, y0+.65), (r, y0+1), (r*.97, y0+(y1-y0)*.4), (r*.84, y1-.9)], 16, STONE_)
    lathe(c, [(r*.95, y1-.9), (r*.86, y1-.75), (r*1.35, y1-.2)], 16, LOW); box(p, f.d, y1-.2, y1, r*2.9, r*2.9, STONE_)


def front(f):
    """Deák tér: six giant columns over the frieze of women, the gable, and the tower behind"""
    L = f.L; c = L/2; hw = 11.0; a, b = c-hw, c+hw
    house(f, 0, a, 3.0); house(f, b, L, 3.0)
    rect(f, a, b, 0, 12.7, LOW); rect(f, a, b, 12.7, 27.6, WALL)
    U = np.linspace(a+.9, b-.9, 6)
    for u in U:
        slab(f, u-.65, u+.65, 0, 8.6, 0, .9, LOW); slab(f, u-.5, u+.5, 8.6, 11.6, 0, 1.2, DARKS); slab(f, u-.75, u+.75, 11.6, 12.2, 0, 1.6, STONE_)
        shaft(f, u, 13.3, 24.0, .55, 1.0); slab(f, u-.8, u+.8, 12.7, 13.3, 0, 1.65, STONE_)
        figure(f, u, 12.2, 2.9, 1.75)
    for u0, u1 in zip(U, U[1:]):
        u = (u0+u1)/2; w = u1-u0
        rect(f, u0+.8, u1-.8, .15, 3.9, SHOP, .05); slab(f, u-.04, u+.04, .15, 3.9, 0, .12, DARKS)
        rect(f, u0+.75, u1-.75, 4.9, 8.2, SHOP, .05); [slab(f, u+m-.05, u+m+.05, 4.9, 8.2, 0, .12, STONE_) for m in (-.7, .7)]
        for m in (-.75, .75): window(f, u+m, 9.0, 1.15, 2.7, 0, .05)
        for y in FLOORS:
            for m in (-.72, .72): window(f, u+m, y+.45, 1.05, 2.2, 0, .05)
        # the swags and their rings between the women
        pts = [(u0+.3+(w-.6)*k/8, 14.35-.9*math.sin(math.pi*k/8)) for k in range(9)]
        for (p, y), (q, z) in zip(pts, pts[1:]): beam3(f(p, y, 1.5), f(q, z, 1.5), .22, .34, WOMAN)
        for k in range(12): t, s = TAU*k/12, TAU*(k+1)/12; beam3(f(u+.55*math.cos(t), 14.3+.55*math.sin(t), 1.45), f(u+.55*math.cos(s), 14.3+.55*math.sin(s), 1.45), .14, .14, WOMAN)
        slab(f, u0, u1, 12.3, 12.75, 0, 1.3, STONE_)
    slab(f, a-.2, b+.2, 24.0, 24.7, 0, 1.55, STONE_); slab(f, a, b, 24.7, 25.8, 0, 1.45, WALL); cornice(f, a-.4, b+.4, 25.8, 1.9)
    # the gable
    y0, y1 = 26.42, 31.2
    quad(f(a, y0, .9), f(b, y0, .9), f(c, y1, .9), f(c, y1, .9), jit(WALL, .02), up(f))
    for u in (a-.4, b+.4):
        beam3(f(u, y0+.1, 1.5), f(c, y1+.35, 1.5), .9, .45, STONE_)
        quad(f(u, y0+.2, 1.7), f(c, y1+.5, 1.7), f(c, y1+.5, -3), f(u, y0+.2, -3), jit(ROOF, .02), (0, 1, 0))
    for k, (du, hh) in enumerate(((0, 2.6), (-2.2, 1.8), (2.2, 1.8), (-4.4, 1.2), (4.4, 1.2))): figure(f, c+du, y0+.2, hh, 1.05, .6 if du < 0 else -.6)
    figure(f, c, y1+.5, 2.6, .9)


def tower(f):
    """the tall stepped roof behind the gable, a small colonnade under it and the globe on top"""
    c = f.L/2; q = f.p(c, -9.0); d, o = f.d, f.o
    def side(k, half): return F(q+o*half*(1, 0, -1, 0)[k]+d*half*(0, 1, 0, -1)[k]-(d, o, d, o)[k]*half, q+o*half*(1, 0, -1, 0)[k]+d*half*(0, 1, 0, -1)[k]+(d, o, d, o)[k]*half,
                             [tuple(q+d*s*half+o*t*half) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(4):
        g = side(k, 7.0); rect(g, 0, g.L, H, 31.6, WALL); cornice(g, -.2, g.L+.2, 31.6, .5, False)
        g = side(k, 5.6); rect(g, 0, g.L, 32.1, 36.4, DARKS)
        for i in range(7): shaft(g, .5+(g.L-1)*i/6, 32.1, 35.9, .3, .3)
        slab(g, -.3, g.L+.3, 35.9, 36.4, 0, .7, STONE_); cornice(g, -.6, g.L+.6, 36.4, .8)
        for i in range(6): window(g, .9+(g.L-1.8)*i/5, 32.6, .8, 2.2, 0, .03)
    def square(h0, w0, h1, w1, col):
        K = lambda w, h: [P(p[0], h, p[1]) for p in (q+d*s*w+o*t*w for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)))]
        A_, B_ = K(w0, h0), K(w1, h1)
        for i in range(4):
            j = (i+1) % 4; m = (np.array(A_[i])+A_[j])/2
            quad(A_[i], A_[j], B_[j], B_[i], jit(col, .02), (m[0]-q[0], .4*(w0-w1)/max(h1-h0, .1), m[2]-q[1]))
            beam3(A_[i], B_[i], .3, .3, LEAD)
        quad(*B_, col, (0, 1, 0))
    square(37.0, 6.2, 38.0, 6.0, LEAD); square(38.0, 5.7, 44.0, 2.9, ROOF); square(44.0, 3.3, 44.6, 3.3, LEAD); square(44.6, 2.6, 46.2, 2.4, ROOF); square(46.2, 2.8, 46.6, 2.8, LEAD); square(46.6, 2.3, 48.8, .9, ROOF)
    m = (float(q[0]), float(q[1])); lathe(m, [(1.0, 48.8), (.6, 49.3), (.85, 50.0), (.4, 50.3)], 12, LEAD)
    lathe(m, [(1.15*math.sin(math.pi*k/10), 51.35-1.15*math.cos(math.pi*k/10)) for k in range(11)], 16, DARKS)


def turret(c, r):
    """a round corner with its drum and bell-shaped dome"""
    lathe(c, [(r, 0), (r, 12.4)], 24, LOW); lathe(c, [(r, 12.4), (r, H)], 24, WALL)
    for y, o in ((4.5, .3), (8.6, .2), (12.4, .5), (23.4, .25), (H, .8)): lathe(c, [(r, y), (r+o, y+.25), (r+o, y+.5), (r, y+.65)], 24, STONE_)
    def ring(rr, y, w, h, n, col):
        for i in range(n):
            t = TAU*(i+.5)/n; o = np.array((math.cos(t), math.sin(t))); m = np.array(c)+o*rr; d = np.array((-o[1], o[0]))
            box(m+o*.02, d, y, y+h, w, .1, col, False); box(m+o*.08, d, y+h, y+h+.18, w+.25, .3, STONE_); box(m+o*.08, d, y-.16, y, w+.25, .3, STONE_)
    for y, h in ((.2, 3.6), (5.3, 2.6), (9.3, 2.4), (13.7, 2.2), (17.3, 2.2), (20.9, 2.0), (23.9, 1.6)): ring(r, y, .95, h, 12, GLASS)
    lathe(c, [(r*.98, H+.65), (r*.98, H+1.8), (r*.86, H+2.0), (r*.86, 31.2), (r*1.02, 31.5), (r*1.02, 31.9)], 16, WALL)
    ring(r*.86, H+2.5, .7, 2.0, 8, GLASS)
    lathe(c, [(r*.98, 31.9), (r*.95, 32.8), (r*.8, 34.2), (r*.52, 35.5), (r*.3, 36.2), (r*.3, 37.6), (r*.4, 37.8), (r*.22, 38.8), (.14, 39.6), (.08, 41.6), (0, 41.8)], 16, LEAD)
    for i in range(8):
        t = TAU*i/8; o = np.array((math.cos(t), math.sin(t))); pr = [(.98, 31.9), (.95, 32.8), (.8, 34.2), (.52, 35.5), (.3, 36.2)]
        for (k0, h0), (k1, h1) in zip(pr, pr[1:]):
            p, s = np.array(c)+o*r*k0, np.array(c)+o*r*k1; beam3(P(p[0], h0, p[1]), P(s[0], h1, s[1]), .18, .14, ROOF)
    lathe(c, [(.45*math.sin(math.pi*k/6), 41.4-.45*math.cos(math.pi*k/6)) for k in range(7)], 10, DARKS)


def anker():
    for a, b in zip(OUT, OUT[1:]+OUT[:1]):
        f = F(a, b, OUT)
        if a in ((29.1, -27.0), (4.2, -49.2)) and b in ((29.1, -27.0), (4.2, -49.2)): front(f); tower(f); continue
        house(f, 0, f.L)
        if f.L > 40 and a[1]+b[1] < -75 and max(a[0], b[0]) > 70: arched(f, f.L/2, 23.9, 3.2)
    for a, b in zip(YARD, YARD[1:]+YARD[:1]):
        f = F(a, b, OUT)
        # the yard looks inward: its walls face into the hole
        g = F.__new__(F); A_, B_ = np.array(a), np.array(b); d = (B_-A_)/np.linalg.norm(B_-A_); o = np.array((d[1], -d[0])); m = np.mean(YARD, 0)
        if np.dot(m-(A_+B_)/2, o) < 0: A_, B_, d, o = B_, A_, -d, -o
        g.a, g.d, g.o, g.L = A_, d, o, float(np.linalg.norm(B_-A_))
        rect(g, 0, g.L, 0, H+1.5, (.72, .62, .42))
        for i in range(int(g.L/3)):
            for y in (1.0, 5.2, 9.2, 13.7, 17.3, 20.9): window(g, g.L*(i+.5)/int(g.L/3), y, 1.2, 2.1, 0, .03)
    loops = [OUT, YARD]; flat = [p for l in loops for p in l]
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in l] for l in loops]):
        quad(*[P(flat[i][0], H+.9, flat[i][1]) for i in (t[0], t[1], t[2], t[2])], jit(ROOF, .03), (0, 1, 0))
    turret((6.0, -51.6), 4.0); turret((32.8, -29.4), 4.3)


if __name__ == '__main__':
    anker()
    save('anker', views=[((-34, 16, 22), (19, -43, 22)), ((17, -10, 2), (17, -40, 18)), ((100, 10, 50), (35, -48, 18))], centre=(30, -48))
