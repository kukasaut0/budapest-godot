"""The New York Palace (Hauszmann, Korb and Giergl, 1894) on its mapped outline: blender -b --factory-startup -P tools/blender/newyork.py [-- preview_folder]
writes newyork_base.npz and the list of photographed panels; tools/hybrid/newyork_model.py joins them. Measured on three photographs whose cameras were solved together
(tools/hybrid/newyork_flat.py): cornice 27.3 m, needles 39.4, tower 59 m. The shops are modelled without lettering; the side streets repeat the front's bays."""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *
from sheets import wall as W, pane, poly, opening, save_panels

WALL, PALE, BASE = (.43, .39, .30), (.47, .43, .345), (.30, .27, .22)
WHITE = (.60, .575, .51)
ROCK, DARK, SHOP = (1., 0., 1.), (.085, .075, .065), (.08, .08, .075)
IRONC = gresham.IRONC = (.20, .20, .195)
ROOF, ROOF2 = (.23, .215, .205), (.29, .28, .27)
EAVE, TOP = 27.3, 32.2
import museum; museum.WHITE = WHITE      # the figures
gresham.WALL, gresham.PALE, gresham.EAVE, gresham.TOP = WALL, PALE, EAVE, TOP


def urn(f, u, e, y, h=1.6):
    p = f.p(u, e); lathe((float(p[0]), float(p[1])), [(h*.16, y), (h*.12, y+h*.15), (h*.3, y+h*.45), (h*.26, y+h*.7), (h*.1, y+h*.82), (.03, y+h)], 8, WHITE)


def parapet(f, u0, u1, e=0.):
    balustrade(f, u0, u1, EAVE+.05, 1.2, PALE, e+.25); n = max(int(round((u1-u0)/3.05)), 1)
    for i in range(n+1): u = min(max(u0+(u1-u0)*i/n, u0+.3), u1-.3); slab(f, u-.3, u+.3, EAVE, EAVE+1.35, e-.1, e+.45, PALE); urn(f, u, e+.15, EAVE+1.35, 1.3)


UP = [(13.22, 1.22, (22.95, 24.95), .3), (13.22, 1.22, (18.3, 20.15), .3), (13.25, 1.3, (13.55, 15.75), .3)]
MEZ = [(-13.45, 2.1, (8.1, 10.95), .35), (-16.5, 2.1, (8.1, 10.95), .35)]


def bays(f, u0, u1, low=True, e=0.):
    """photographed bays: the wide mezzanine windows and the three floors over the balcony"""
    n = max(int(round((u1-u0)/3.05)), 1); w = (u1-u0)/n
    for i in range(n):
        a, b = u0+w*i, u0+w*(i+1); s = (11.75, 14.72) if i % 2 else (14.72, 11.75); pane('wing', f, a, b, 12.9, EAVE, *s, 12.9, EAVE, e, UP)
        if low: s = (-14.95, -12.05) if i % 2 else (-12.05, -14.95); pane('mezz', f, a, b, 7.9, 12.0, *s, 7.9, 12.0, e, MEZ)
        else: rect(f, a, b, 7.9, 12.0, ROCK, e); window(f, (a+b)/2, 8.6, 1.3, 2.4, 0, e)
        for x in (a+.12, b-.12): slab(f, x-.12, x+.12, 11.8, 12.6, e, e+.9, PALE)
    rect(f, u0, u1, 12.0, 12.9, PALE, e); slab(f, u0, u1, 12.6, 12.9, e, e+1.05, PALE); balustrade(f, u0, u1, 12.9, .85, PALE, e+.9)
    slab(f, u0, u1, 21.9, 22.4, e, e+.55, PALE); slab(f, u0, u1, 7.55, 7.9, e, e+.3, PALE); slab(f, u0, u1, 26.75, EAVE+.05, e, e+.95, PALE); slab(f, u0, u1, 26.3, 26.75, e, e+.6, PALE)
    for k in range(int((u1-u0)/.55)): u = u0+.3+k*.55; slab(f, u-.13, u+.13, 26.45, 26.75, e+.6, e+.85, PALE)


def shops(f, u0, u1, e=0.):
    """dark wood and glass between red stone piers"""
    n = max(int(round((u1-u0)/6.1)), 1); w = (u1-u0)/n; rect(f, u0, u1, 0, 5.9, SHOP, e-.4); rect(f, u0, u1, 4.4, 5.3, GLASS, e-.38); slab(f, u0, u1, 5.9, 7.55, e-.4, e+.12, DARK); slab(f, u0, u1, 7.2, 7.55, e, e+.4, DARK)
    for i in range(n+1): m = min(max(u0+w*i, u0+.45), u1-.45); slab(f, m-.45, m+.45, 0, 5.9, e-.4, e+.18, (.25, .135, .11)); slab(f, m-.5, m+.5, 4.9, 5.9, e-.4, e+.3, DARK); slab(f, m-.5, m+.5, 0, .7, e-.4, e+.28, BASE); ball(f, m, e+.8, 3.0, .22, (.85, .82, .74)); slab(f, m-.12, m+.12, 1.7, 3.0, e+.15, e+.7, DARK)
    for i in range(n):
        a, b = u0+w*i+.45, u0+w*(i+1)-.45
        for u in np.linspace(a, b, 5): slab(f, u-.05, u+.05, 0, 5.9, e-.4, e-.28, DARK)
        slab(f, a, b, 0, .55, e-.4, e-.2, DARK); slab(f, a, b, 4.3, 4.45, e-.4, e-.27, DARK)


def giant(f, u, e, r=.5):
    slab(f, u-.8, u+.8, 12.6, 14.1, e, e+1.35, PALE); column(f, u, e+.72, 14.1, 21.2, r, PALE, PALE); slab(f, u-.75, u+.75, 21.2, 22.4, e, e+1.3, PALE); slab(f, u-.95, u+.95, 22.4, 22.9, e, e+1.6, PALE)


def hollow(f, u0, u1, y0, y1, e, deep=1.):      # the sides of a part that stands forward
    for u, s in ((u0, -1), (u1, 1)): quad(f(u, y0, e-deep), f(u, y0, e), f(u, y1, e), f(u, y1, e-deep), ROCK, (f.d[0]*s, 0, f.d[1]*s))


def body(c, d, h0, h1, a0, a1, col=WHITE):
    """a square block that narrows upwards"""
    o = np.array((-d[1], d[0])); k = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; pt = lambda s, a, h: P(c[0]+d[0]*s[0]*a+o[0]*s[1]*a, h, c[1]+d[1]*s[0]*a+o[1]*s[1]*a)
    for i in range(4):
        s, t = k[i], k[(i+1) % 4]; n = d*(s[0]+t[0])+o*(s[1]+t[1]); quad(pt(s, a0, h0), pt(t, a0, h0), pt(t, a1, h1), pt(s, a1, h1), jit(col, .02), (n[0], .3, n[1]))


def capped(c, d, h, a, th=.35): box(c, d, h-th*.5, h, a*2-.3, a*2-.3, WHITE); box(c, d, h, h+th, a*2, a*2, WHITE)


def eagle(c, d, h, s):
    for k in (-1, 1): a, b = np.array(c), np.array(c)+d*k*s; beam3(P(a[0], h, a[1]), P(b[0], h+s*.28, b[1]), .34*s, .1, IRONC)
    lathe(c, [(.05, h-.5), (.18*s, h-.1), (.05, h+.3*s)], 8, IRONC)


def needle(f, u, e, base, k=1.):
    """a little house with round windows, an orb and a stone needle with an eagle on it"""
    c = tuple(map(float, f.p(u, e))); body(c, f.d, base, base+3.4*k, 1.45*k, 1.0*k); capped(c, f.d, base+3.4*k, 1.4*k)
    for d in (f.o, -f.o, f.d, -f.d): g = frame(np.array(c), d, -1, 1, 1.15*k); lathe_y = base+2.3*k; [beam3(g(1+.3*math.cos(TAU*i/10), lathe_y+.25*math.sin(TAU*i/10), 0), g(1+.3*math.cos(TAU*(i+1)/10), lathe_y+.25*math.sin(TAU*(i+1)/10), 0), .2, .14, PALE) for i in range(10)]; slab(g, .85, 1.15, base+.9*k, base+1.7*k, -.1, .05, SHOP)
    for s in (-1, 1):
        for t in (-1, 1): q = np.array(c)+f.d*s*1.45*k+f.o*t*1.45*k; lathe(tuple(map(float, q)), [(.3*k, base), (.26*k, base+1.7*k), (.05, base+2.4*k)], 6, WHITE)
    y = base+3.75*k; lathe(c, [(.85*k, y), (.6*k, y+.3*k), (.8*k, y+.9*k), (.72*k, y+1.4*k), (.45*k, y+1.9*k), (.52*k, y+2.2*k), (.36*k, y+2.6*k), (.06, y+6.1*k)], 8, WHITE); eagle(c, f.d, y+6.2*k, .75*k)


NAR = [(9.5, 1.12, (22.95, 25.0), .3), (9.5, 1.12, (18.3, 20.15), .3), (9.5, 1.2, (13.5, 15.8), .3), (9.5, 1.55, (8.75, 11.15), .3)]


def narrow(f, m, e, half=2.5, top=True):
    """the bay between paired giant columns, its round gable window and the needle over it"""
    ring = [(m-half, 8.7), (m+half, 8.7), (m+half, 27.4)]+([(m+2.05*math.cos(math.pi*i/14), 27.4+1.85*math.sin(math.pi*i/14)) for i in range(15)] if top else [])+[(m-half, 27.4)]
    k = 2.5/half; sh = lambda u, h: (9.5+(u-m)*k, h); poly('narrow', f, ring, sh, e, [([(m+(s-9.5)/k, h) for s, h in opening(*q[:3])], q[3], True) for q in NAR]); hollow(f, m-half, m+half, 0, 27.4, e, e+.05)
    plain_door(f, m, m-half, m+half, e)
    for s in (-1, 1): giant(f, m+s*(half-.75), e, .5); slab(f, *sorted((m+s*(half-1.45), m+s*(half+.1))), 26.6, 27.45, e, e+.95, PALE)
    slab(f, m-half, m+half, 12.5, 12.9, e, e+.45, PALE)
    if top:
        for i in range(14): p, q = [(m+2.15*math.cos(math.pi*j/14), 27.4+1.95*math.sin(math.pi*j/14)) for j in (i, i+1)]; beam3(f(*p, e+.1), f(*q, e+.1), .9, .4, PALE)
        slab(f, m-2.0, m+2.0, 27.3, 29.0, e-2.2, e-.02, WHITE); needle(f, m, e-1.2, 29.2)


def arched(f, m, e, mirror=None):
    """a middle bay from the photograph: the deep arch with its window, the balcony and the tall mezzanine window"""
    s0 = 0. if mirror is None else mirror
    pane('front', f, m-2.55, m+2.55, 8.7, 26.6, s0-2.55, s0+2.55, 8.7, 26.6, e, [(s0-.72, .82, (22.95, 24.95), .3), (s0+.72, .82, (22.95, 24.95), .3), (s0, 1.2, (18.4, 19.85, 20.2), .3), (s0, 1.3, (13.8, 15.8), .3), (s0-1.25, .5, (13.8, 15.8), .3), (s0+1.25, .5, (13.8, 15.8), .3)])
    slab(f, m-2.0, m+2.0, 12.45, 12.8, e, e+1.35, PALE); balustrade(f, m-1.95, m+1.95, 12.8, .95, PALE, e+1.2)
    for s in (-1, 1): slab(f, m+s*1.5-.2, m+s*1.5+.2, 11.4, 12.45, e, e+1.1, PALE); column(f, m+s*1.6, e+.45, 8.6, 11.3, .2, PALE, PALE); urn(f, m+s*1.85, e+1.2, 13.75, .9)
    slab(f, m-2.4, m+2.4, 11.3, 11.6, e, e+.7, PALE); slab(f, m-2.55, m+2.55, 22.4, 22.75, e, e+.7, PALE)


def pierced(f, u0, u1, y1, e, ring):
    """a stone wall with one opening: ring from its left foot over the top to the right foot"""
    rect(f, u0, ring[0][0], 0, y1, ROCK, e); rect(f, ring[-1][0], u1, 0, y1, ROCK, e)
    for (a, b), (c, d) in zip(ring, ring[1:]):
        if c-a > .01: quad(f(a, b, e), f(c, d, e), f(c, y1, e), f(a, y1, e), ROCK, up(f))
        n = ((b-d), (c-a)); quad(f(a, b, e), f(c, d, e), f(c, d, e-.9), f(a, b, e-.9), PALE, (-f.d[0]*n[0], -n[1]-.01, -f.d[1]*n[0]))


def plain_door(f, m, u0, u1, e):
    """the small doors: photographed stonework over them, both halves from the clean one"""
    pierced(f, u0, u1, 4.6, e, [(m-.95, 0), (m-.95, 3.5), (m+.95, 3.5), (m+.95, 0)]); rect(f, m-1, m+1, 0, 3.6, (.13, .07, .055), e-.35); slab(f, m-.04, m+.04, 0, 2.6, e-.35, e-.28, DARK); slab(f, m-.95, m+.95, 2.55, 2.7, e-.35, e-.25, DARK); slab(f, m-1.25, m+1.25, 3.5, 3.75, e, e+.35, PALE)
    for a, b, s in ((u0, m, (-6.8, -9.06)), (m, u1, (-9.06, -6.8))): pane('low', f, a, b, 4.6, 8.7, *s, 4.6, 8.7, e)
    for s in (-1, 1): slab(f, m+s*1.5-.1, m+s*1.5+.1, 1.7, 2.9, e, e+.5, DARK); ball(f, m+s*1.5, e+.55, 2.9, .22, (.85, .82, .74)); a, b = sorted((m+s*.95, u0 if s < 0 else u1)); slab(f, a, b, 0, 1, e, e+.12, BASE)


def door(f, m, e):
    pierced(f, m-2.55, m+2.55, 8.7, e, [(m-1.5, 0)]+[(m-1.5*math.cos(math.pi*i/12), 4.3+1.4*math.sin(math.pi*i/12)) for i in range(13)]+[(m+1.5, 0)])
    rect(f, m-1.6, m+1.6, 0, 5.8, SHOP, e-.9); slab(f, m-1.5, m+1.5, 3.9, 4.1, e-.9, e-.75, DARK)
    for u in (-.75, 0, .75): slab(f, m+u-.05, m+u+.05, 0, 5.6, e-.9, e-.78, DARK)
    for i in range(12): p, q = [(m+1.75*math.cos(math.pi*j/12), 4.3+1.65*math.sin(math.pi*j/12)) for j in (i, i+1)]; beam3(f(*p, e+.05), f(*q, e+.05), .3, .45, PALE)
    for s in (-1, 1): slab(f, *sorted((m+s*1.5, m+s*2.55)), 0, 1.0, e, e+.12, BASE)


def canopy(f, u0, u1, e):
    n = max(int((u1-u0)/2.4), 2); w = (u1-u0)/n
    for i in range(n):      # waves of glass on iron ribs
        a = u0+w*i
        for j in range(6):
            p, q = [(a+w*t/6, 7.35+.35*math.sin(math.pi*t/6)) for t in (j, j+1)]; quad(f(*p, e), f(*q, e), f(q[0], q[1]-.35, e+3), f(p[0], p[1]-.35, e+3), (.24, .27, .28), (0, 1, 0)); quad(f(*p, e), f(*q, e), f(q[0], q[1]-.35, e+3), f(p[0], p[1]-.35, e+3), (.24, .27, .28), (0, -1, 0)); beam3(f(p[0], p[1]-.35, e+3), f(q[0], q[1]-.35, e+3), .1, .18, IRONC)
    for i in range(n+1): u = u0+w*i; beam3(f(u, 7.3, e), f(u, 6.95, e+3), .1, .16, IRONC); beam3(f(u, 6.2, e), f(u, 7.05, e+2), .08, .1, IRONC)


GABLE = [(7.3, 28.3), (6.4, 28.5), (5.7, 28.9), (5.1, 29.5), (4.75, 30.3), (4.45, 31.2), (4.25, 32.2), (4.1, 34.2)]


def middle(f):
    E = .6; slab(f, -7.0, 7.0, 26.6, EAVE, E-.6, E+.5, PALE); hollow(f, -7.05, 7.05, 0, EAVE, E, E+.05)
    for k in (-1, 0, 1):
        arched(f, k*5.08, E, k*5.08); door(f, k*5.08, E+.5); slab(f, k*5.08-2.55, k*5.08+2.55, 8.3, 8.75, E, E+1.1, PALE)
    for s in (-1, 1):
        u = s*2.55; giant(f, u, E, .5); figure(f, u, 22.9, 3.1, E+.75, 0); slab(f, u-.55, u+.55, 8.7, 12.6, E, E+.6, PALE)
        for t in (-.5, .5): figure(f, u+t, 1.5, 3.6, E+1.0, t*.1)      # the giants by the door
        slab(f, u-1.0, u+1.0, 0, 1.5, E+.5, E+1.6, BASE); slab(f, u-1.1, u+1.1, 5.2, 6.4, E+.5, E+1.7, PALE); slab(f, u-.8, u+.8, 6.4, 8.7, E+.4, E+1.1, WHITE); figure(f, u, 8.7, 2.3, E+.8, 0)
        a, b = sorted((s*5.0, s*7.05)); rect(f, a, b, 8.7, 26.6, ROCK, E-.01)
    canopy(f, -7.0, 7.0, E+.5)
    # the gable with its sweeping sides, the clock before it, the tower's first storey with the golden niche
    g = GABLE; poly('front', f, [(-7.3, 26.6), (7.3, 26.6)]+g+[(-3.9, 34.2)]+[(-u, h) for u, h in g[-2::-1]], lambda u, h: (u, h), E-.5)
    for (a, b), (c, d) in zip(g, g[1:]):
        for s in (-1, 1): quad(f(s*a, b, E-.5), f(s*c, d, E-.5), f(s*c, d, E-1.7), f(s*a, b, E-1.7), WHITE, (f.d[0]*s, .8, f.d[1]*s)); quad(f(s*a, 26.6, E-1.7), f(s*c, 26.6, E-1.7), f(s*c, d, E-1.7), f(s*a, b, E-1.7), WHITE, (-f.o[0], 0, -f.o[1])); beam3(f(s*a, b, E-.55), f(s*c, d, E-.55), .25, .22, WHITE)
    ring = lambda r, y, n=28: [(r*math.cos(TAU*i/n), y+r*math.sin(TAU*i/n)) for i in range(n)]
    poly('front', f, ring(1.0, 27.95), lambda u, h: (u, h), E+.62); R = ring(1.12, 27.95)
    for p, q in zip(R, R[1:]+R[:1]): beam3(f(*p, E+.35), f(*q, E+.35), .8, .28, PALE)
    for i in range(18): p, q = [(2.6*math.cos(math.pi*(.12+.76*j/18)), 27.5+1.9*math.sin(math.pi*(.12+.76*j/18))) for j in (i, i+1)]; beam3(f(*p, E-.1), f(*q, E-.1), 1.1, .4, PALE)
    relief(f, 0, 30.0, 2.6, 1.6, E-.1); d = f.d; ax = -2.7; c = tuple(map(float, f.p(0, ax)))
    body(c, d, 27.0, 36.6, 3.3, 3.2)
    for q in (f.o, -f.o, f.d, -f.d):      # the four faces: a dark niche with a golden picture between columns
        h = frame(np.array(c), q, -4, 4, 3.28); slab(h, 2.15, 5.85, 31.6, 35.9, -.1, .06, (.28, .25, .20)); slab(h, 3.3, 4.7, 32.0, 34.4, 0, .1, (.62, .46, .16)); slab(h, 2.0, 6.0, 31.2, 31.6, -.1, .75, WHITE); slab(h, 2.0, 6.0, 35.9, 36.4, -.1, .75, WHITE)
        for u in (2.8, 5.2): column(h, u, .4, 31.6, 35.9, .24, WHITE, WHITE)
        for u in (1.1, 6.9): slab(h, u-.35, u+.35, 28, 36.2, -.1, .18, WHITE)
        balustrade(h, .6, 7.4, 37.5, .95, WHITE, .5)
        g = frame(np.array(c), q, -3, 3, 2.35); arch(g, 3, 38.6, 40.3, .85, DARK, WHITE, .05); lathe_ = None
        for i in range(12): a, b = [(3+1.5*math.cos(math.pi*j/12), 42.2+1.5*math.sin(math.pi*j/12)) for j in (i, i+1)]; beam3(g(*a, .1), g(*b, .1), .8, .35, WHITE); quad(g(*a, .1), g(*b, .1), g(3, 42.2, .1), g(3, 42.2, .1), WHITE, (q[0], 0, q[1]))
        slab(g, 2.6, 3.4, 42.6, 43.0, .1, .2, SHOP)
    capped(c, d, 36.9, 4.15, .6); body(c, d, 37.5, 42.4, 2.4, 2.25); capped(c, d, 41.9, 2.7, .4)
    for s in (-1, 1):
        for t in (-1, 1):
            q = np.array(c)+d*s*3.05+f.o*t*3.05; q = tuple(map(float, q)); box(q, d, 37.5, 38.5, 1.0, 1.0, WHITE); lathe(q, [(.34, 38.5), (.28, 41.2), (.42, 41.5)], 10, WHITE); box(q, d, 41.5, 42.3, 1.5, 1.5, WHITE); box(q, d, 42.3, 42.7, 1.8, 1.8, WHITE); lathe(q, [(.35, 42.7), (.5, 43.3), (.2, 43.9), (.05, 45.6)], 8, WHITE); beam3(P(q[0], 42.1, q[1]), P(c[0], 42.1, c[1]), .8, .5, WHITE)
            q = np.array(c)+d*s*3.7+f.o*t*3.7; urn(f, float((q-f.a)@f.d), float((q-f.a)@f.o), 37.5, 1.7)
    body(c, d, 42.4, 44.6, 2.2, 1.95); capped(c, d, 44.5, 2.2, .3); body(c, d, 44.8, 48.9, 1.75, 1.3); capped(c, d, 48.8, 2.0, .4)
    for q in (f.o, -f.o, f.d, -f.d): g = frame(np.array(c), q, -2, 2, 1.55); slab(g, 1.8, 2.2, 45.7, 47.0, -.2, .08, SHOP); [beam3(g(2+.35*math.cos(TAU*i/10), 48+.28*math.sin(TAU*i/10), -.12), g(2+.35*math.cos(TAU*(i+1)/10), 48+.28*math.sin(TAU*(i+1)/10), -.12), .3, .14, WHITE) for i in range(10)]
    lathe(c, [(1.5, 49.2), (1.0, 49.9), (1.05, 50.6), (1.5, 51.5), (1.55, 52.3), (1.2, 53.2), (.75, 53.7), (.85, 54.1), (.6, 54.7), (.09, 58.9)], 8, WHITE); eagle(c, d, 59.1, 1.05)
    for q in (f.o, -f.o, f.d, -f.d): p = np.array(c)+q*1.55; ball(f, float((p-f.a)@f.d), float((p-f.a)@f.o), 51.6, .4, WHITE)


def attic(f, m, half, e):
    """the gabled attic piece over the ends, with figures"""
    slab(f, m-half, m+half, EAVE, 28.9, e-1.2, e+.1, PALE); slab(f, m-half-.2, m+half+.2, 28.9, 29.3, e-1.4, e+.4, PALE)
    for i in range(16): p, q = [(m+1.2*math.cos(math.pi*j/16), 29.3+1.3*math.sin(math.pi*j/16)) for j in (i, i+1)]; beam3(f(*p, e-.3), f(*q, e-.3), 1.0, .4, PALE); quad(f(*p, e-.2), f(*q, e-.2), f(m, 29.3, e-.2), f(m, 29.3, e-.2), DARK if i in (6, 7, 8, 9) else PALE, up(f))
    for s in (-1, 1): figure(f, m+s*(half-.4), 29.3, 1.9, e-.2, -s*.1)
    urn(f, m, e-.3, 30.7, 1.5)


def street(f):
    L = f.L
    if L < 2.4: rect(f, 0, L, 0, EAVE, ROCK); slab(f, 0, L, 26.75, EAVE+.05, 0, .6, PALE); return
    bays(f, 0, L, False); shops(f, 0, L) if L > 9 else (rect(f, 0, L, 0, 7.9, ROCK), window(f, L/2, 1.2, 1.4, 3, 0, 0))
    if L > 14:
        for m in (2.6, L-2.6): attic(f, m, 2.3, .1)
        parapet(f, 5.0, L-5.0)
    else: parapet(f, 0, L)


def make(ring):
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1])); walls = []
    A, B, C = (1154.5, -133.0), (1165.1, -80.9), (1156.3, -138.2)      # the front's ends and the far side of the cut corner
    near = lambda p, q: math.dist(p, q) < .6
    for a, b in zip(ring, ring[1:]+ring[:1]):
        f = W(a, b)
        if inside(ring, tuple(f.p(f.L/2, .3))): f = W(b, a)
        m = f.p(f.L/2)
        if f.o[0] < -.75 and m[0] < 1168: continue      # the front and the cut corner are built below
        if f.L > .3: street(f)
    f = W(A, B); f.a = f.a+f.d*25.22; middle(f)
    for s in (-1, 1):
        narrow(f, s*9.55, 1.0); a, b = (-23.9, -12.05) if s < 0 else (12.05, 24.6); bays(f, a, b); shops(f, a, b); parapet(f, a, b)
    a, b = 24.6, f.L-25.22; pane('narrow', f, a, b, 8.7, EAVE, 7.7, 11.3, 8.7, EAVE, .35, NAR); plain_door(f, (a+b)/2, a, b, .35); hollow(f, a, b, 0, EAVE, .35, .4); attic(f, (a+b)/2, (b-a)/2, .35)
    for y0, y1, o in ((26.75, EAVE+.05, .9), (21.9, 22.4, .55), (12.5, 12.9, .5), (7.55, 7.9, .3)): slab(f, a, b, y0, y1, .3, .35+o, PALE)
    for u in (a+.3, b-.3): slab(f, u-.3, u+.3, 13, 21.9, .3, .6, PALE)
    slab(f, -25.22, -23.9, 0, EAVE, -.3, .3, ROCK); slab(f, -25.3, -23.8, 26.75, EAVE+.05, 0, 1.1, PALE); slab(f, -25.3, -23.8, 1.2, 4.4, .25, .45, (.25, .135, .11))
    # the cut corner with its own door
    g = W(C, A); g.a = g.a+g.d*g.L/2; h = g.L/2; e = .5; arched(g, 0, e, 0.); door(g, 0, e+.2); slab(g, -2.55, 2.55, 8.3, 8.75, e, e+.8, PALE); canopy(g, -3, 3, e+.2)
    for s in (-1, 1): a, b = sorted((s*2.5, s*h)); slab(g, a, b, 0, EAVE, -.5, e, ROCK); giant(g, s*(h-.35), e-.1, .5); figure(g, s*(h-.35), 22.9, 3.0, e+.6, 0)
    slab(g, -h-.3, h+.3, 26.6, EAVE+.05, -.3, e+.9, PALE); attic(g, 0, h-.2, e)
    top = inset(ring, 2.4)
    for a, b, c, d in zip(ring, ring[1:]+ring[:1], top, top[1:]+top[:1]):
        w = W(a, b); n = w.o if not inside(ring, tuple(w.p(w.L/2, .3))) else -w.o; quad(P(a[0], EAVE+.1, a[1]), P(b[0], EAVE+.1, b[1]), P(d[0], TOP, d[1]), P(c[0], TOP, c[1]), jit(ROOF, .03), (n[0], .5, n[1]))
        if w.L > 12:      # round windows in the roof
            r = w if not inside(ring, tuple(w.p(w.L/2, .3))) else W(b, a)
            for u in np.arange(4, r.L-3, 6.1):
                for i in range(12): p, q = [(u+.6*math.cos(TAU*j/12), 29.9+.7*math.sin(TAU*j/12)) for j in (i, i+1)]; beam3(r(*p, -1.0), r(*q, -1.0), .9, .26, ROOF2); quad(r(*p, -.9), r(*q, -.9), r(u, 29.9, -.9), r(u, 29.9, -.9), SHOP, up(r))
    roof([top], TOP, ROOF2)
    for a, b in zip(top, top[1:]+top[:1]):
        if math.dist(a, b) > 1: beam3(P(a[0], TOP+.1, a[1]), P(b[0], TOP+.1, b[1]), .4, .4, ROOF2)


if __name__ == '__main__':
    random.seed(259011268)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 259011268 and e['type'] == 'way')
    ring = straighten([((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in e['geometry']][:-1])
    make(ring); save_panels('newyork')
    save('newyork_base', [((1085, -102, 18), (1160, -108, 22)), ((1125, -90, 4), (1160, -112, 18)), ((1070, -200, 75), (1185, -120, 18))], (1180, -120))
