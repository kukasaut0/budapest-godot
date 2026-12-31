"""Kiscell, the monastery of 1760 above Obuda, now the Kiscelli museum: ochre walls framed by cream strips on a plinth of
great stones, grilles on the ground floor, white windows with little aprons above, tiled hipped roofs with eyebrow dormers,
the two baroque stone portals; on the mapped outline, after photographs on Wikimedia Commons (looked at, not copied).
    blender -b --factory-startup -P tools/blender/kiscell.py [-- preview_folder]"""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import F, rect, slab, beam3

OCHRE = ((.82, .58, .20), (.79, .55, .18), (.85, .62, .24), (.76, .52, .19))
CREAM, PINK, CAST, PLINTH, TILE, IRONB, PANE, TEAL, WOOD = (.86, .77, .55), (.66, .52, .44), (.70, .66, .58), ((.58, .54, .47), (.52, .48, .42), (.63, .58, .50)), ((.44, .21, .15), (.40, .19, .13), (.48, .24, .17)), (.08, .08, .08), (.08, .11, .12), (.12, .38, .31), (.25, .15, .09)
random.seed(5)

OUTER = [(-2064.7, -4540.8), (-2068.2, -4554.7), (-2043.0, -4561.0), (-2043.7, -4564.0), (-2009.8, -4572.4), (-2007.1, -4561.7), (-2009.0, -4561.2), (-2008.0, -4556.9),
         (-2006.9, -4552.7), (-2004.7, -4553.3), (-2003.4, -4547.9), (-2005.0, -4547.5), (-2000.6, -4529.5), (-1998.9, -4529.9), (-1989.5, -4492.4), (-1993.4, -4491.4),
         (-2003.1, -4489.0), (-2008.7, -4511.6), (-2021.0, -4508.5), (-2033.4, -4505.4), (-2025.5, -4474.1), (-2038.0, -4471.0), (-2047.7, -4510.2), (-2055.9, -4543.0)]
INNER = [(-2013.2, -4525.3), (-2017.9, -4544.6), (-2040.5, -4539.0), (-2041.4, -4542.6), (-2045.5, -4541.6), (-2039.9, -4518.7)]
# the ranges under one roof each: corners, eaves, rise of the roof (above sea level of the city's map)
WINGS = [([(-2007, -4561), (-2044, -4564), (-2010, -4572), (-2040, -4550)], 63.6, 6.8),
         ([(-2005, -4553), (-2004, -4548), (-2045, -4549), (-2041, -4539), (-2008, -4558)], 61.9, 4.0),
         ([(-2068, -4555), (-2065, -4541), (-2051, -4544), (-2055, -4558)], 63.6, 4.6),
         ([(-2055, -4558), (-2043, -4561), (-2039, -4543), (-2050, -4540)], 62.2, 4.0),
         ([(-2038, -4471), (-2056, -4543), (-2043.6, -4545), (-2025.5, -4474)], 61.9, 4.8),
         ([(-2033, -4505), (-2040, -4519), (-2013, -4526), (-2009, -4511)], 61.4, 5.0),
         ([(-2009, -4512), (-2018, -4545), (-2003, -4548), (-1990, -4492), (-2003, -4489)], 60.7, 5.0)]


def inside(p, q):
    x, z = p; n = False
    for (x0, z0), (x1, z1) in zip(q, q[1:]+q[:1]):
        if (z0 > z) != (z1 > z) and x < x0+(z-z0)*(x1-x0)/(z1-z0): n = not n
    return n


def rectangle(pts):
    """the least rectangle round the points: middle, long axis, half length, half width"""
    best = None; P_ = np.array(pts, float)
    for i in range(len(P_)):
        for j in range(i+1, len(P_)):
            d = P_[j]-P_[i]; d = d/np.linalg.norm(d); n = np.array((-d[1], d[0])); a, b = P_ @ d, P_ @ n; A_ = np.ptp(a)*np.ptp(b)
            if best is None or A_ < best[0]:
                c = d*(a.max()+a.min())/2+n*(b.max()+b.min())/2; best = (A_, c, d, np.ptp(a)/2, np.ptp(b)/2) if np.ptp(a) >= np.ptp(b) else (A_, c, n, np.ptp(b)/2, np.ptp(a)/2)
    return best[1:]


RECTS = [(rectangle(q), y, r) for q, y, r in WINGS]


def eaves(p):
    def far(w):
        (c, d, l, h), _, _ = w; v = np.array(p)-c; a, b = abs(v @ d)-l, abs(v @ np.array((-d[1], d[0])))-h; return max(a, b)
    return min(RECTS, key=far)[1]


def inH(p): return inside(p, OUTER) and not inside(p, INNER)


def facade(a, b, ring, hole):
    f = F(a, b, OUTER)
    if inH((float(f.p(f.L/2, .5)[0]), float(f.p(f.L/2, .5)[1]))): f = F(a, b, [])
    if inH((float(f.p(f.L/2, .5)[0]), float(f.p(f.L/2, .5)[1]))): f.o = -f.o
    top = eaves(tuple(f.p(f.L/2, -2))); base = top-8.6; out = (f.o[0], 0, f.o[1])
    quad(f(0, base-6), f(f.L, base-6), f(f.L, base), f(0, base), jit(PLINTH[1]), out)
    y = base-1.0
    while y < base+1.1-.01:      # the great stones of the plinth
        u = 0
        while u < f.L-.05:
            w = min(random.uniform(.9, 1.7), f.L-u); slab(f, u+.02, u+w-.02, y+.02, y+.68, 0, .12, random.choice(PLINTH)); u += w
        y += .7
    for k in range(max(int(f.L/4), 1)):
        n = max(int(f.L/4), 1); rect(f, k*f.L/n, (k+1)*f.L/n, base+1.1, top, random.choice(OCHRE), 0)
    for y0, y1, e in ((base+4.55, base+4.95, .07), (top-.65, top-.45, .08), (top-.45, top-.2, .2), (top-.2, top, .34)): slab(f, -e, f.L+e, y0, y1, 0, e, CREAM)
    if f.L < 2.6:
        slab(f, 0, f.L, base+1.1, top-.65, 0, .05, CREAM); return
    n = max(int(round(f.L/4.2)), 1); w = f.L/n
    for k in range(n+1):
        u = min(max(k*w, .26), f.L-.26); slab(f, u-.26, u+.26, base+1.1, top-.65, 0, .09, CREAM)
    for k in range(n):
        u = (k+.5)*w
        # below: a stone frame, a grille
        y = base+2.0; slab(f, u-.78, u+.78, y-.14, y+2.0, 0, .11, CAST); rect(f, u-.6, u+.6, y, y+1.83, PANE, .12)
        for i in range(5): slab(f, u-.6+i*.3-.02, u-.6+i*.3+.02, y, y+1.83, .12, .2, IRONB)
        for i in range(1, 6): slab(f, u-.6, u+.6, y+i*.3-.02, y+i*.3+.02, .12, .19, IRONB)
        # above: white casements in a stone frame, the sill and apron
        y = base+5.55; slab(f, u-.76, u+.76, y-.1, y+1.95, 0, .11, CAST); slab(f, u-.9, u+.9, y+1.95, y+2.12, 0, .24, CAST); rect(f, u-.57, u+.57, y+.05, y+1.8, PANE, .12)
        for v in (-.57, -.03, .51): slab(f, u+v, u+v+.06, y+.05, y+1.8, .1, .16, (.90, .89, .85))
        for h in (.05, .65, 1.2, 1.74): slab(f, u-.57, u+.57, y+h, y+h+.06, .1, .15, (.90, .89, .85))
        slab(f, u-.86, u+.86, y-.24, y-.1, 0, .2, CAST)
        quad(f(u-.55, y-.24, .1), f(u+.55, y-.24, .1), f(u, y-.8, .1), f(u, y-.8, .1), jit(CREAM), out)


def portal(f, u, base, door, wide):
    """the baroque stone doorway: rusticated jambs, round arch, bent cornice, two urns"""
    h = wide/2; spring = base+3.0; out = (f.o[0], 0, f.o[1])
    slab(f, u-h-1.0, u+h+1.0, base-.3, spring+h+1.0, .0, .16, CAST)
    rect(f, u-h, u+h, base, spring, door, .19)
    for i in range(12):
        a, b = math.pi*i/12, math.pi*(i+1)/12
        quad(f(u, spring, .19), f(u+h*math.cos(a), spring+h*math.sin(a), .19), f(u+h*math.cos(b), spring+h*math.sin(b), .19), f(u, spring, .19), jit(door), out)
        beam3(f(u+(h+.14)*math.cos(a), spring+(h+.14)*math.sin(a), .27), f(u+(h+.14)*math.cos(b), spring+(h+.14)*math.sin(b), .27), .3, .26, (.77, .73, .65))
    for v in np.linspace(-h, h, 5): slab(f, u+v-.035, u+v+.035, base, spring, .19, .25, (door[0]*1.5, door[1]*1.4, door[2]*1.4))
    for y in (base+1.0, spring): slab(f, u-h, u+h, y-.05, y+.05, .19, .26, (door[0]*1.5, door[1]*1.4, door[2]*1.4))
    for s in (-1, 1):
        y = base
        for i in range(8):
            w = .72 if i % 2 else .6; c = u+s*(h+.5); slab(f, c-w/2, c+w/2, y, y+.4, .16, .42, jit(CAST, .05)); y += .45
        slab(f, u+s*(h+.5)-.45, u+s*(h+.5)+.45, y, y+.3, .16, .55, (.77, .73, .65))
        c = f(u+s*(h+.6), 0, .35); lathe((c[0], c[2]), [(.16, spring+h+1.05), (.34, spring+h+1.4), (.3, spring+h+1.6), (.1, spring+h+1.75), (.18, spring+h+1.95), (.02, spring+h+2.15)], 10, CAST)
    y = spring+h+.75
    pts = [(-h-1.1, 0), (-h+.1, 0), (-h*.55, .5), (0, .72), (h*.55, .5), (h-.1, 0), (h+1.1, 0)]
    for (a, p), (b, q) in zip(pts, pts[1:]):
        beam3(f(u+a, y+p+.15, .4), f(u+b, y+q+.15, .4), .26, .55, (.77, .73, .65))
        quad(f(u+a, y-.2, .17), f(u+b, y-.2, .17), f(u+b, y+q, .17), f(u+a, y+p, .17), jit(PINK), out)
    for dv, dy, w, hh in ((0, .05, .5, .55), (-.35, .2, .3, .3), (.35, .2, .3, .3), (0, .5, .25, .3)): slab(f, u+dv-w/2, u+dv+w/2, y-.3+dy, y-.3+dy+hh, .17, .34, (.74, .68, .60))


def roofs():
    for (c, d, l, h), y, rise in RECTS:
        n = np.array((-d[1], d[0])); at = lambda s, t, v: P(*(lambda q: (q[0], v, q[1]))(c+d*s+n*t))
        L, W = l+.45, h+.45; y0 = y-.05; r = max(L-W, .2)
        for t in (-1, 1):      # long slopes, in courses of tiles
            for i in range(10):
                a, b = i/10, (i+1)/10; la, lb = L+(r-L)*a, L+(r-L)*b
                quad(at(-la, t*W*(1-a), y0+rise*a), at(la, t*W*(1-a), y0+rise*a), at(lb, t*W*(1-b), y0+rise*b), at(-lb, t*W*(1-b), y0+rise*b), jit(TILE[i % 3], .05), (n[0]*t, .8, n[1]*t))
        for s in (-1, 1):
            for i in range(10):
                a, b = i/10, (i+1)/10; la, lb = L+(r-L)*a, L+(r-L)*b
                quad(at(s*la, -W*(1-a), y0+rise*a), at(s*la, W*(1-a), y0+rise*a), at(s*lb, W*(1-b), y0+rise*b), at(s*lb, -W*(1-b), y0+rise*b), jit(TILE[i % 3], .05), (d[0]*s, .8, d[1]*s))
        beam3(at(-r, 0, y0+rise), at(r, 0, y0+rise), .3, .2, TILE[1])
        for t in (-1, 1):
            for s in np.arange(-r+1.5, r-1, 6.0):      # eyebrow dormers
                a = .3; base_t = t*W*(1-a); yy = y0+rise*a
                pts = [at(s+v, base_t+t*.25, yy+.55*math.cos(v/1.1*math.pi/2)**2) for v in np.linspace(-1.1, 1.1, 9)]
                back = [at(s+v, base_t-t*1.4*math.cos(v/1.1*math.pi/2), yy+.62*math.cos(v/1.1*math.pi/2)**2+rise*.12) for v in np.linspace(-1.1, 1.1, 9)]
                for p, q, u, w in zip(pts, pts[1:], back, back[1:]): quad(p, q, w, u, jit(TILE[0], .05), (0, 1, 0))
                quad(at(s-.45, base_t+t*.2, yy+.05), at(s+.45, base_t+t*.2, yy+.05), at(s+.4, base_t+t*.2, yy+.42), at(s-.4, base_t+t*.2, yy+.42), PANE, (n[0]*t, 0, n[1]*t))
        for s, t in ((-.55, .35), (.4, -.35)):
            if r > 6:
                q = c+d*s*r+n*t*W; box((float(q[0]), float(q[1])), tuple(d), y0+rise*.3, y0+rise+.7, .7, .7, CREAM); box((float(q[0]), float(q[1])), tuple(d), y0+rise+.7, y0+rise+.85, .9, .9, PLINTH[1])


for ring, hole in ((OUTER, False), (INNER, True)):
    for a, b in zip(ring, ring[1:]+ring[:1]): facade(a, b, ring, hole)
roofs()
# the church front's wooden door on the north side, the museum's door in the courtyard
f = F((-2009.8, -4572.4), (-2043.7, -4564.0), OUTER); portal(f, f.L*.62, eaves(tuple(f.p(f.L/2, -2)))-7.5, WOOD, 2.8)
g = F((-2017.9, -4544.6), (-2040.5, -4539.0), INNER)
if inH(tuple(float(v) for v in g.p(g.L/2, .5))): g = F((-2040.5, -4539.0), (-2017.9, -4544.6), [])
if inH(tuple(float(v) for v in g.p(g.L/2, .5))): g.o = -g.o
portal(g, g.L*.5, eaves(tuple(g.p(g.L/2, -2)))-7.5, TEAL, 2.4)

save('kiscell', views=[((-2035, -4615, 78), (-2030, -4545, 60)), ((-2024, -4524, 62), (-2030, -4546, 58)), ((-1930, -4470, 100), (-2030, -4520, 58))], centre=(-2030, -4522))
