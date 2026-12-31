"""The Gresham Palace (Quittner and the Vágó brothers, 1907) on its mapped outline: blender -b --factory-startup -P tools/blender/gresham.py [-- preview_folder]
writes gresham_base.npz and the list of photographed panels; tools/hybrid/gresham_model.py joins them. The river front is measured on one photograph whose camera was
solved (tools/hybrid/gresham_flat.py): cornice 25 m, ridge 33, gable 35, lookout towers 39 m. The other three streets repeat its bays; the shop floor is modelled."""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside
import stone
from sheets import wall as W, pane, poly, save_panels

MAP = Path(__file__).resolve().parents[3]/'budapest_source/city/osm/b.json'
WALL, PALE, BASE = (.72, .68, .59), (.80, .77, .68), (.62, .58, .50)
ROCK, MARBLE, SHOP = (1., 0., 1.), (.21, .075, .06), (.085, .085, .08)
SLATE, SLATE2, IRONC, GOLD = (.22, .24, .28), (.28, .31, .35), (.20, .20, .22), (.72, .58, .25)
EAVE, TOP = 22.4, 29.0


def ball(f, u, e, y, r, col): lathe((float(f.p(u, e)[0]), float(f.p(u, e)[1])), [(r*.3, y), (r, y+r*.5), (r*.9, y+r*1.3), (r*.05, y+r*1.8)], 10, col)


def relief(f, u, y, w, h, e=0.):
    """carved stone as a heap of small lumps inside an oval"""
    for _ in range(int(w*h*7)+8):
        a, b = random.uniform(0, TAU), math.sqrt(random.random())
        du, dy, s = w/2*b*math.cos(a), h/2*b*math.sin(a), random.uniform(.1, .3)
        slab(f, u+du-s/2, u+du+s/2, y+dy-s/2, y+dy+s/2, e, e+random.uniform(.06, .2), jit(PALE, .06))


def iron_rail(f, u0, u1, y, e):
    slab(f, u0, u1, y+1.0, y+1.08, e-.05, e+.03, IRONC)
    for u in np.arange(u0+.1, u1, .28): slab(f, u, u+.05, y, y+1.0, e-.03, e+.01, IRONC)


def balcony(f, u0, u1, y, e, deep=1.0):
    slab(f, u0, u1, y-.28, y, e, e+deep, PALE); slab(f, u0+.2, u1-.2, y-.5, y-.28, e, e+deep*.6, WALL)
    for u in np.arange(u0+.4, u1-.3, 1.6): slab(f, u, u+.3, y-1.0, y-.28, e, e+deep*.45, PALE)
    iron_rail(f, u0, u1, y, e+deep-.05)


WINDOWS = [(-16.0, 1.4, (17.5, 19.2, 19.95), .28), (-12.1, 1.4, (17.5, 19.2, 19.95), .28), (-16.0, 1.42, (13.45, 15.7), .28), (-12.1, 1.42, (13.45, 15.7), .28), (-15.95, 2.5, (22.05, 24.45), .55), (-12.05, 2.4, (22.05, 24.45), .55)]
BAY = [(-14.1, -10.35), (-17.95, -14.1)]


def bays(f, u0, u1, turned=False):
    """photographed bays from the first floor to the parapet; turned: begins at the right end"""
    n = max(int(round((u1-u0)/3.75)), 1); w = (u1-u0)/n
    for i in range(n):
        s0, s1 = BAY[i % 2]
        if turned: a, b = u1-w*(i+1), u1-w*i
        else: a, b = u0+w*i, u0+w*(i+1); s0, s1 = s1, s0
        pane('wing', f, a, b, 9.15, 27.2, s0, s1, 9.15, 27.2, 0, WINDOWS)
        for k, h in ((-1, 0), (1, 0)): m = a if k < 0 else b; column(f, min(max(m-k*.28, u0+.3), u1-.3), .12, 21.9, 24.45, .15, PALE, PALE)
    slab(f, u0, u1, 24.75, 25.1, 0, .5, PALE); slab(f, u0, u1, 27.1, 27.35, -.5, .12, PALE); rect_back = f(u0, 25, -.5), f(u1, 25, -.5), f(u1, 27.2, -.5), f(u0, 27.2, -.5); quad(*rect_back, WALL, (-f.o[0], 0, -f.o[1]))


def shops(f, u0, u1):      # red marble piers, dark glass and awnings under a long balcony
    n = max(int(round((u1-u0)/3.7)), 1); w = (u1-u0)/n; rect(f, u0, u1, 0, 7.7, SHOP, -.35); rect(f, u0, u1, 4.6, 6.0, GLASS, -.33); rect(f, u0, u1, 7.6, 9.15, ROCK)
    slab(f, u0, u1, 7.75, 8.05, 0, 1.25, PALE); iron_rail(f, u0, u1, 8.05, 1.2); slab(f, u0, u1, 6.9, 7.6, -.3, .75, (.10, .09, .09))
    for i in range(n+1): m = min(max(u0+w*i, u0+.35), u1-.35); slab(f, m-.35, m+.35, 0, 7.6, -.35, .1, MARBLE); slab(f, m-.45, m+.45, 6.3, 6.9, -.35, .2, PALE); slab(f, m-.42, m+.42, 0, .6, -.35, .18, BASE)
    for i in range(n):
        m = u0+w*(i+.5); slab(f, u0+w*i+.35, u0+w*(i+1)-.35, 4.0, 4.2, -.35, -.2, MARBLE)
        for x in (-.8, .8): slab(f, m+x-.04, m+x+.04, .4, 6.9, -.35, -.27, MARBLE)


def street(f, L):      # the other streets: arches below, the photographed bays above
    if L < 2.2: rect(f, 0, L, 0, 27.2, ROCK); return
    rect(f, 0, L, 0, 9.15, ROCK); slab(f, 0, L, 0, .8, 0, .15, BASE); slab(f, 0, L, 8.0, 8.35, 0, .4, PALE); n = max(int(round(L/3.75)), 1)
    for i in range(n): arch(f, L*(i+.5)/n, .85, 4.8, 1.25, IRONC, PALE, .02)
    bays(f, 0, L)


def turret(f, u, e, base, drum, r=1.5):
    """a small round tower with a slate dome and a spike"""
    p = f.p(u, e); c = (float(p[0]), float(p[1]))
    lathe(c, [(r, base), (r, drum), (r*1.2, drum+.15), (r*1.2, drum+.5), (r*.9, drum+.55)], 16, PALE)
    for k in range(8):
        t = TAU*k/8; g = frame(c, (math.cos(t), math.sin(t)), -.3, .3, r+.02)
        rect(g, 0, .6, drum-2.4, drum-.6, GLASS, 0); slab(g, -.1, .7, drum-.55, drum-.3, 0, .14, PALE)
    top = drum+.55
    lathe(c, [(r*1.02, top), (r*1.1, top+r*.45), (r*.92, top+r*.95), (r*.55, top+r*1.35), (r*.18, top+r*1.6), (r*.12, top+r*2.0)], 18, SLATE2)
    box(p, f.d, top+r*2.0, top+r*2.0+1.6, .1, .1, IRONC); ball(f, u, e, top+r*2.0+.7, .22, GOLD)


def pinnacle2(f, u, e, y0, y1, w=.9):
    slab(f, u-w/2, u+w/2, y0, y1, e-w, e, PALE); slab(f, u-w*.65, u+w*.65, y1, y1+.3, e-w*1.15, e+.15, PALE)
    for k in range(4): s = w*(.5-.1*k); slab(f, u-s, u+s, y1+.3+.3*k, y1+.6+.3*k, e-w/2-s, e-w/2+s, PALE)
    ball(f, u, e-w/2, y1+1.45, .22, PALE)


def gable_wall(f, prof, y0, e, thick=1.0):
    """a wall with a curving top: prof = [(u, y)] left to right"""
    for (ua, ya), (ub, yb) in zip(prof, prof[1:]):
        quad(f(ua, y0, e), f(ub, y0, e), f(ub, yb, e), f(ua, ya, e), jit(WALL, .02), up(f))
        quad(f(ua, y0, e-thick), f(ub, y0, e-thick), f(ub, yb, e-thick), f(ua, ya, e-thick), jit(WALL, .02), (-f.o[0], 0, -f.o[1]))
        beam3(f(ua, ya+.1, e-thick*.5+.1), f(ub, yb+.1, e-thick*.5+.1), thick+.5, .42, PALE)
        beam3(f(ua, ya-.55, e+.08), f(ub, yb-.55, e+.08), .16, .2, PALE)
    for u, y in (prof[0], prof[-1]): quad(f(u, y0, e), f(u, y, e), f(u, y, e-thick), f(u, y0, e-thick), jit(WALL, .02), (f.d[0]*u, 0, f.d[1]*u))


GABLE = [(10.45, 26.7), (10.45, 29.9), (9.85, 32.6), (9.6, 27.55), (8.95, 27.3), (8.2, 27.4), (7.5, 27.8), (6.8, 28.4), (6.25, 29.1), (5.75, 29.8), (5.4, 30.6), (5.1, 31.2), (4.5, 31.75), (3.75, 32.1), (2.9, 32.4), (2.1, 32.85), (1.6, 33.4), (1.2, 34.0), (.7, 34.95)]


def centre(f):
    """the middle of the river front: the photograph on the gabled wall, its great arch and the gate cut in, columns, balconies and bay windows standing out"""
    E = .9; sheet = lambda u, h: (u, h); half = GABLE
    from sheets import opening
    holes = [(opening(.33, 6.9, (13.75, 23.3, 26.75)), 1.3, True), (opening(.1, 5.9, (.05, 4.65, 7.5)), 1.6, False)]+[(opening(s*7.2, 3.2, (.05, 5.3, 7.05)), .9, False) for s in (-1, 1)]+[(opening(s*7.15, 1.75, (9.2, 11.75)), .28, True) for s in (-1, 1)]+[(opening(s*7.15, 1.4, (22.6, 24.4)), .28, True) for s in (-1, 1)]
    poly('centre', f, [(-10.45, 0), (10.45, 0)]+half+[(-u, h) for u, h in half[::-1]], sheet, E, holes)
    for (a, b), (c, d) in zip(half, half[1:]):      # the thickness of the gable and its rounded edge
        for s in (-1, 1): n = (s*(b-d), abs(a-c)); quad(f(s*a, b, E), f(s*c, d, E), f(s*c, d, E-.9), f(s*a, b, E-.9), jit(PALE, .02), (f.d[0]*n[0], n[1]+.01, f.d[1]*n[0])); beam3(f(s*a, b-.05, E+.05), f(s*c, d-.05, E+.05), .34, .34, PALE)
    for s in (-1, 1):
        for (a, b), (c, d) in zip(half[3:], half[4:]): quad(f(s*a, 26.3, E-.9), f(s*c, 26.3, E-.9), f(s*c, d, E-.9), f(s*a, b, E-.9), WALL, (-f.o[0], 0, -f.o[1]))
        quad(f(10.45*s, 0, 0), f(10.45*s, 0, E), f(10.45*s, 27, E), f(10.45*s, 27, 0), WALL, (f.d[0]*s, 0, f.d[1]*s)); a, b = sorted((s*9.75, s*10.45)); slab(f, a, b, 26.5, 32.6, -4.5, E, WALL)
        for u in (4.6, 9.75): column(f, s*u, E+.55, 11.0, 20.2, .46, PALE, PALE); lathe(tuple(map(float, f.p(s*u, E+.55))), [(.1, 10.0), (.35, 10.4), (.62, 11.0)], 14, PALE)
        a, b = sorted((s*3.95, s*10.5)); slab(f, a, b, 20.2, 20.75, E, E+1.1, WALL); slab(f, a, b, 20.75, 21.15, E, E+1.45, PALE); slab(f, a, b, 21.15, 22.0, E+1.1, E+1.3, PALE)
        for u in (4.6, 9.9): slab(f, s*u-.45, s*u+.45, 21.15, 22.3, E, E+1.1, PALE); figure(f, s*u, 22.3, 2.6, E+.5, 0)
        # the bay window: its own piece of the photograph set forward
        a, b, g = s*7.15-1.62, s*7.15+1.62, .75; poly('centre', f, [(a, 13.2), (b, 13.2), (b, 20.2), (a, 20.2)], sheet, E+g)
        for u, k in ((a, -1), (b, 1)): quad(f(u, 13.2, E), f(u, 13.2, E+g), f(u, 20.2, E+g), f(u, 20.2, E), WALL, (f.d[0]*k, 0, f.d[1]*k))
        for i in range(4): slab(f, a+.2*i, b-.2*i, 13.2-.22*(i+1), 13.2-.22*i, E, E+g*(1-i/4), PALE)
        rect(f, s*7.2-1.6, s*7.2+1.6, 0, 7.05, SHOP, E-.9)
        for a, b in ((3.1, 5.55), (8.85, 10.45)): a, b = sorted((s*a+.05, s*b)); slab(f, a, b, 0, 1.6, E-.1, E+.1, BASE)      # cars and bushes stand here on the photograph
        a, b = sorted((s*8.85, s*10.45)); slab(f, a, b, 1.6, 8.0, E-.1, E+.04, ROCK)
    rect(f, -2.9, 3.1, 0, 7.6, SHOP, E-1.6)
    for u in np.arange(-2.6, 3.0, .5): slab(f, u, u+.07, 0, 4.7+math.sqrt(max(2.85**2-(u-.1)**2, 0))*.95, E-1.55, E-1.45, IRONC)
    slab(f, -2.8, 3.0, 4.6, 4.8, E-1.55, E-1.4, IRONC); lathe(tuple(map(float, f.p(.1, E+.4))), [(2.9, 3.55), (3.0, 3.6), (3.0, 3.72), (.05, 3.95)], 28, (.42, .43, .42))      # the glass roof over the gate
    slab(f, -1.3, 1.9, 20.2, 21.1, E-1.3, E-.2, PALE); slab(f, -.6, 1.2, 16.4, 17.6, E-1.3, E-.35, PALE)
    # the tall hipped roof with its two chimneys
    lo, hi = [(-9.2, -.3), (9.2, -.3), (9.2, -13.0), (-9.2, -13.0)], [(-3.5, -4.2), (3.5, -4.2), (3.5, -8.5), (-3.5, -8.5)]; T_ = 37.6
    for i in range(4):
        j = (i+1) % 4; m = ((lo[i][0]+lo[j][0])/2, (lo[i][1]+lo[j][1])/2+6.6); out = f.d*m[0]+f.o*m[1]
        quad(f(lo[i][0], 27.0, lo[i][1]), f(lo[j][0], 27.0, lo[j][1]), f(hi[j][0], T_, hi[j][1]), f(hi[i][0], T_, hi[i][1]), jit(SLATE, .03), (out[0], 6, out[1])); beam3(f(lo[i][0], 27.0, lo[i][1]), f(hi[i][0], T_, hi[i][1]), .3, .25, SLATE2)
    quad(f(-3.5, T_, -4.2), f(3.5, T_, -4.2), f(3.5, T_, -8.5), f(-3.5, T_, -8.5), SLATE2, (0, 1, 0)); iron_rail(f, -3.3, 3.3, T_, -4.2)
    for u in (-3.5, 3.5): c = tuple(map(float, f.p(u, -4.2))); box(c, f.d, 36.0, 39.2, .95, .95, SLATE2); lathe(c, [(.75, 39.2), (.8, 39.5), (.35, 40.0), (.5, 40.5), (.05, 41.2)], 10, SLATE2)


TW = [(4.85, 21.7), (4.15, 22.0), (4.15, 32.5), (2.6, 32.5), (2.5, 30.3), (2.0, 30.3), (1.45, 30.75), (1.1, 31.4), (.85, 32.3), (.45, 33.3), (.2, 33.75)]


def tower_face(f, c, w, E):
    """one side of a corner tower: middle c, stretched by w"""
    rect(f, c-4.85*w, c+4.85*w, 0, 10.5, ROCK, E); slab(f, c-4.85*w, c+4.85*w, 0, .9, E, E+.15, BASE); arch(f, c, .9, 5.2, 1.75*w, IRONC, PALE, E+.02)
    from sheets import opening
    sh = lambda u, h: (33.9+(u-c)/w, h); hole = lambda s, ww, h, d: ([(c+(a-33.9)*w, b) for a, b in opening(s, ww, h)], d, True)
    poly('tower', f, [(c-4.85*w, 10.5), (c+4.85*w, 10.5)]+[(c+a*w, h) for a, h in TW]+[(c-a*w, h) for a, h in TW[::-1]], sh, E, [hole(33.9, 3.0, (22.3, 23.3, 24.7), .4)])
    for s in (-1, 1):
        column(f, c+s*3.3*w, E+.5, 11.2, 20.0, .5, PALE, PALE); lathe(tuple(map(float, f.p(c+s*3.3*w, E+.5))), [(.1, 10.2), (.4, 10.6), (.66, 11.2)], 14, PALE)
        a, b = sorted((c+s*2.55*w, c+s*4.15*w)); slab(f, a, b, 22.0, 32.5, E-1.5*w, E-.02, WALL); p = f.p((a+b)/2, E-.75*w); box(p, f.d, 32.5, 32.8, 1.9*w, 1.9*w, PALE); box(p, f.d, 32.8, 34.4, 1.25*w, 1.25*w, WALL); lathe(tuple(map(float, p)), [(.95*w, 34.2), (1.05*w, 34.6), (.8*w, 35.1), (.4*w, 35.5), (.5*w, 35.9), (.05, 36.4)], 12, PALE)
    for (a, b), (d, h) in zip(TW[4:], TW[5:]):
        for s in (-1, 1): quad(f(c+s*a*w, b, E), f(c+s*d*w, h, E), f(c+s*d*w, h, E-.7), f(c+s*a*w, b, E-.7), PALE, (f.d[0]*s, .6, f.d[1]*s)); quad(f(c+s*a*w, 26, E-.7), f(c+s*d*w, 26, E-.7), f(c+s*d*w, h, E-.7), f(c+s*a*w, b, E-.7), WALL, (-f.o[0], 0, -f.o[1])); beam3(f(c+s*a*w, b, E), f(c+s*d*w, h, E), .28, .28, PALE)
    slab(f, c-4.3*w, c+4.3*w, 20.0, 20.7, E, E+1.15, WALL); slab(f, c-4.7*w, c+4.7*w, 20.7, 21.1, E, E+1.5, PALE); slab(f, c-4.5*w, c+4.5*w, 21.1, 21.9, E+1.15, E+1.35, PALE)
    a, b, g = c-1.75*w, c+1.75*w, .7; poly('tower', f, [(a, 13.2), (b, 13.2), (b, 19.95), (a, 19.95)], sh, E+g)      # the bay window
    for u, k in ((a, -1), (b, 1)): quad(f(u, 13.2, E), f(u, 13.2, E+g), f(u, 19.95, E+g), f(u, 19.95, E), WALL, (f.d[0]*k, 0, f.d[1]*k))
    for i in range(4): slab(f, a+.2*i, b-.2*i, 13.2-.22*(i+1), 13.2-.22*i, E, E+g*(1-i/4), PALE)


def river_front(f, ends):
    """f: u from the middle; ends: the short sides next to the towers (left, right)"""
    centre(f); E = .9
    for s in (-1, 1):
        a, b = sorted((s*10.45, s*29.05)); shops(f, a, b); bays(f, a, b, s < 0); tower_face(f, s*34.0, 1.0, E); g = ends[(s+1)//2]; k = min(g.L/2/4.85, 1.0); tower_face(g, g.L/2, k, .35)
        quad(f(s*29.15, 0, 0), f(s*29.15, 0, E), f(s*29.15, 27, E), f(s*29.15, 27, 0), WALL, (-f.d[0]*s, 0, -f.d[1]*s)); quad(f(s*38.85, 0, E), f(s*39.4, 0, 0), f(s*39.4, 27, 0), f(s*38.85, 27, E), ROCK, (f.d[0]*s+f.o[0], 0, f.d[1]*s+f.o[1]))
        slab(f, *sorted((s*38.3, s*39.72)), 0, 26.9, -1.3, .5, ROCK)      # the corner
        slab(f, *sorted((s*29.4, s*38.9)), 21.7, 27.6, -8.0, -1.0, WALL); c = tuple(map(float, f.p(s*34.0, -4.1)))      # the block behind and the round lookout
        lathe(c, [(3.3, 27.5), (3.0, 29.0), (2.45, 29.4), (2.45, 35.9), (2.8, 36.1), (2.85, 36.4), (2.5, 36.5)], 32, WALL); lathe(c, [(2.55, 36.45), (2.5, 37.0), (2.1, 37.8), (1.35, 38.5), (.5, 39.1), (.18, 39.9), (.1, 41.3)], 28, (.36, .42, .46)); lathe(c, [(.45, 40.9), (.5, 41.05), (.45, 41.2)], 12, IRONC)
        for i in range(16): t = TAU*i/16; q = (c[0]+2.45*math.cos(t), c[1]+2.45*math.sin(t)); box(q, (-math.sin(t), math.cos(t)), 29.4, 35.9, .3, .35, PALE, False)
        for i in range(8): t = TAU*(i+.5)/8; q = (c[0]+2.42*math.cos(t), c[1]+2.42*math.sin(t)); box(q, (-math.sin(t), math.cos(t)), 34.3, 35.3, .4, .15, SHOP)


def inset(ring, d):
    """every edge moved d into the outline (outward if d < 0), the corners where the moved edges meet"""
    lines = []
    for i in range(len(ring)):
        a, b = np.array(ring[i]), np.array(ring[(i+1) % len(ring)]); t = (b-a)/np.linalg.norm(b-a); n = np.array((-t[1], t[0]))
        if not inside(ring, tuple((a+b)/2+n*.3)): n = -n
        lines.append((a+n*d, t))
    out = []
    for i in range(len(ring)):
        (p, t), (q, u) = lines[i-1], lines[i]; den = t[0]*u[1]-t[1]*u[0]
        k = ((q-p)[0]*u[1]-(q-p)[1]*u[0])/den
        out.append(tuple(float(v) for v in p+t*k))
    return out


def straighten(ring):
    """without the points that hardly turn the outline"""
    ring = list(ring); i = 0
    while i < len(ring):
        a, b, c = (np.array(ring[k % len(ring)]) for k in (i-1, i, i+1))
        t, u = b-a, c-b
        if np.linalg.norm(t) < 1.5 or abs(math.atan2(t[0]*u[1]-t[1]*u[0], t@u)) < .12: ring.pop(i)
        else: i += 1
    return ring


def mansard(ring, d, col_side):
    top = inset(ring, d)
    for i in range(len(ring)):
        j = (i+1) % len(ring); a, b = ring[i], ring[j]
        t = np.array(b)-np.array(a); n = np.array((t[1], -t[0]))/np.linalg.norm(t)
        if inside(ring, tuple((np.array(a)+np.array(b))/2+n*.3)) == (d > 0): n = -n
        quad(P(a[0], EAVE+.15, a[1]), P(b[0], EAVE+.15, b[1]), P(top[j][0], TOP, top[j][1]), P(top[i][0], TOP, top[i][1]), jit(col_side, .03), (n[0], .7, n[1]))
    return top


def dormers(f, us):      # round windows in the slate
    for u in us:
        y, e = 29.6, -2.0; ring = [(u+.75*math.cos(TAU*k/16), y+.75*math.sin(TAU*k/16)) for k in range(16)]
        for (a, b), (c, d) in zip(ring, ring[1:]+ring[:1]): beam3(f(a, b, e), f(c, d, e), 1.3, .24, SLATE2); quad(f(a, b, e+.3), f(c, d, e+.3), f(u, y, e+.3), f(u, y, e+.3), GLASS, up(f))


def cresting(ring):
    for a, b in zip(ring, ring[1:]+ring[:1]):
        L = math.dist(a, b)
        if L < 1: continue
        beam3(P(a[0], TOP+.2, a[1]), P(b[0], TOP+.2, b[1]), .12, .12, IRONC)
        for k in range(int(L/.8)):
            t = (k+.5)*.8/L; x, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            beam3(P(x, TOP, z), P(x, TOP+(1.0 if k % 3 == 0 else .65), z), .09, .09, IRONC)


def make(ring, yard):
    ring, yard = straighten(ring), straighten(yard); area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1]))
    if area < 0: ring = ring[::-1]
    walls = []
    for i in range(len(ring)):      # left to right as seen from outside
        a, b = ring[i], ring[(i+1) % len(ring)]; f = W(a, b)
        if inside(ring, tuple(f.p(f.L/2, .4))): f = W(b, a)
        walls.append(f)
    k = max(range(len(walls)), key=lambda i: (walls[i].o[0] < -.8)*walls[i].L); f = walls[k]; near = [walls[k-1], walls[(k+1) % len(walls)]]; left, right = sorted(near, key=lambda g: (g.p(g.L/2)-f.a)@f.d); print('front', round(f.L, 1), 'sides', round(left.L, 1), round(right.L, 1))
    f.a = f.a+f.d*f.L/2; ends = []
    for g, at_end in ((left, True), (right, False)):      # the first 8.4 m of each side street belong to the corner tower
        w = min(8.4, g.L-.5); a, b = (g.L-w, g.L) if at_end else (0, w); ends.append(W(g.p(a), g.p(b))); rest = W(g.p(0), g.p(a)) if at_end else W(g.p(b), g.p(g.L)); street(rest, rest.L); dormers(rest, np.arange(4, rest.L-3, 5))
    river_front(f, ends); dormers(f, [s*u for s in (-1, 1) for u in (14.4, 19.4, 24.4)])
    for g in walls:
        if g is not f and g is not left and g is not right: street(g, g.L); dormers(g, np.arange(4, g.L-3, 5))
    for i in range(len(yard)):
        g = F(yard[i], yard[(i+1) % len(yard)], yard)
        g.a = g.a+g.d*g.L; g.d = -g.d; g.o = -g.o
        rect(g, 0, g.L, 0, TOP, PALE)
        for a in range(max(int(g.L/3.2), 1)):
            u = (a+.5)*g.L/max(int(g.L/3.2), 1)
            for y in (1.5, 5.6, 9.6, 13.6, 17.8, 22.2, 28.0): window(g, u, y, 1.2, 2.2, 0, .02)
    top = mansard(ring, 4.2, SLATE)
    around = inset(yard, -.4)
    roof([top, around], TOP, SLATE2)
    cresting(top)
    for p in top[::1]:
        lathe(p, [(.35, TOP), (.35, TOP+.9), (.5, TOP+1.1), (.05, TOP+2.2)], 8, SLATE2)


def rings(e):
    xy = lambda g: [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in g]
    out = {}
    for role in ('outer', 'inner'):
        parts = [xy(m['geometry']) for m in e['members'] if m['role'] == role and 'geometry' in m]
        r = parts.pop(0)
        while parts:
            k, q = min(enumerate(parts), key=lambda s: min(math.dist(r[-1], s[1][0]), math.dist(r[-1], s[1][-1])))
            parts.pop(k); r += q[1:] if math.dist(r[-1], q[0]) < math.dist(r[-1], q[-1]) else q[::-1][1:]
        if math.dist(r[0], r[-1]) < .5: r = r[:-1]
        out[role] = r
    return out['outer'], out['inner']


if __name__ == '__main__':      # the measured values; the ones above are what the other scripts share
    WALL, PALE, BASE = (.62, .57, .46), (.67, .62, .51), (.55, .51, .42)
    SLATE, SLATE2, IRONC, GOLD = (.175, .175, .175), (.225, .225, .23), (.20, .20, .195), (.72, .58, .25)
    EAVE, TOP = 26.3, 33.0
    random.seed(11847)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 11847 and e['type'] == 'relation')
    make(*rings(e))
    save_panels('gresham'); save('gresham_base', [((-640, -225, 30), (-535, -255, 17)), ((-590, -262, 6), (-537, -253, 18)), ((-580, -350, 55), (-525, -260, 20))], (-525, -255))
