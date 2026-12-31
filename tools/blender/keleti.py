"""Keleti station's front and wings (Rochlitz, 1884): blender -b --factory-startup -P tools/blender/keleti.py [-- preview_folder]
writes keleti_base.npz and the list of photographed panels; tools/hybrid/keleti_model.py joins them. Measured on one photograph of the whole front and one of the south wing whose
cameras were solved (tools/hybrid/keleti_flat.py): attic 37.4 m, great arch 9.8 m in radius from 18 m up, wings' cornice 17.2. The hall itself is in tools/budapest/stations.py."""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import termini, museum
from termini import *
from sheets import wall as W, pane, poly, opening, save_panels

ASH, ASH2, SHADOW, OCHRE, BASE, CREAM = (.58, .52, .455), (.50, .45, .39), (.40, .36, .31), (.60, .44, .16), (.52, .46, .36), (.66, .59, .43)
SLATE, LEAD = (.19, .205, .20), (.27, .285, .28); BAR, DARK, PANE = (.30, .29, .22), (.07, .065, .055), (.085, .09, .085)
for n in ('ASH', 'ASH2', 'SHADOW', 'OCHRE', 'BASE', 'CREAM', 'SLATE', 'LEAD'): setattr(termini, n, globals()[n])
museum.WHITE = (.62, .57, .50)
X, Z, T, C, R, SP = 2084.2, -326.55, 21.8, .15, 9.8, 18.0
f = W((X, Z), (X, Z+1)); BACK = -3.9
same = lambda u, h: (u, h)
circle = lambda r, n=32, y=SP: [(C-r*math.cos(math.pi*i/n), y+r*math.sin(math.pi*i/n)) for i in range(n+1)]


def cap(u0, u1, y, out, e=0., th=.35, col=ASH):
    slab(f, u0-out*.5, u1+out*.5, y, y+th*.45, e-.2, e+out*.6, col); slab(f, u0-out, u1+out, y+th*.45, y+th, e-.2, e+out, col)


def tower(s):
    """one of the two towers of the front: the left one's photograph on both, mirrored on the right"""
    E = .45; a, b = sorted((s*T, s*12.0)); sh = (lambda u, h: (u, h)) if s < 0 else (lambda u, h: (-u, h)); m = s*17.05
    ho = lambda w, h, d: (opening(m, w, h), d, True); poly('front', f, [(a, 3.1), (b, 3.1), (b, 37.2), (a, 37.2)], sh, E, [ho(2.55, (21.0, 26.4, 27.75), 1.0), (opening(m, 1.9, (3.15, 5.9, 6.85)), .4, False)])
    rect(f, a, b, 0, 3.1, ASH2, E); rustic(f, a-.05, b+.05, 0, 3.1, ASH2, E+.12); rect(f, m-.95, m+.95, 0, 6.9, DARK, E-.35); slab(f, m-.95, m+.95, 0, 4.2, E-.4, E+.14, (.13, .10, .07)); slab(f, m-.04, m+.04, 0, 4.2, E, E+.18, DARK); rect(f, m-.8, m+.8, 4.5, 6.5, GLASS, E-.3)
    for u, q in ((a, -1), (b, 1)):
        g = W(f.p(u, BACK), f.p(u, E)) if q < 0 else W(f.p(u, E), f.p(u, BACK)); poly('front', g, [(0, 3.1), (g.L, 3.1), (g.L, 37.2), (0, 37.2)], lambda v, h: (-21.6+v*.18, h), 0); rustic(g, 0, g.L, 0, 3.1, ASH2, .1); dentils(g, 0, g.L, 33.3, 1.0, ASH); slab(g, 0, g.L, 16.9, 17.2, 0, .3, ASH); slab(g, 0, g.L, 9.0, 9.3, 0, .35, ASH)
    cap(a, b, 9.0, .55, E); cap(a, b, 16.85, .5, E); slab(f, a+.3, b-.3, 17.2, 18.1, E, E+.35, ASH); cap(a+.9, b-1.1, 20.65, .15, E, .25)
    for u in (-20.0, -14.0): u = u if s < 0 else -u; slab(f, u-.95, u+.95, 17.2, 18.1, E, E+1.35, ASH); column(f, u, E+.65, 18.1, 31.0, .68, ASH, ASH2); slab(f, u-.95, u+.95, 30.9, 33.0, E, E+1.35, ASH); slab(f, u-.95, u+.95, 34.2, 37.0, E-.2, E+.35, ASH)
    dentils(f, a-.3, b+.3, 33.2, 1.2, ASH); slab(f, a-.6, b+.6, 33.5, 34.05, E, E+1.7, ASH); cap(a, b, 36.6, .45, E, .5); slab(f, a, b, 34, 37.15, BACK+.02, E-.02, ASH); slab(f, a+.3, b-.3, 37.1, 37.5, BACK+.4, E, LEAD)
    # the niche: a figure on its pedestal
    ring(f, m, 26.4, 1.3, 2.0, ASH, E+.25, 16); slab(f, m-.65, m+.65, 21.0, 22.9, E-.9, E-.05, ASH2); figure(f, m, 22.9, 3.6, E-.4, 0); slab(f, m-1.9, m+1.9, 20.75, 21.05, E-.1, E+.35, ASH)
    for t in (-1, 1): slab(f, m+t*1.7-.4, m+t*1.7+.4, 21, 26.2, E, E+.22, ASH); slab(f, m+t*1.7-.5, m+t*1.7+.5, 26.2, 26.5, E, E+.35, ASH)
    slab(f, m-1.4, m+1.4, 13.6, 13.9, E, E+.45, ASH)
    q = f.p(m, -1.6); beam3((q[0], 37.4, q[1]), (q[0], 44.7, q[1]), .14, .14, IRON); lathe(tuple(map(float, q)), [(.6, 37.4), (.25, 38.3), (.4, 38.7), (.08, 39.2)], 8, IRON)
    for k, col in enumerate(((.55, .10, .11), (.75, .75, .73), (.13, .32, .18))): c = [(q[0], 44.5-k*.55, q[1]), (q[0], 44.4-k*.55, q[1]+2.4), (q[0], 43.85-k*.55, q[1]+2.4), (q[0], 43.95-k*.55, q[1])]; quad(*c, col, (1, 0, 0)); quad(*c, col, (-1, 0, 0))


def great_arch():
    arc = circle(R); poly('front', f, [(-12.0, 17.1), (-9.65, 17.1)]+arc+[(9.95, 17.1), (12.0, 17.1), (12.0, 34.1), (-12.0, 34.1)], same, 0)
    for s in (-1, 1):      # the pillars under it, their inner faces
        u0, u1 = (-12.0, C-R) if s < 0 else (C+R, 12.0); pane('front', f, u0, u1, 3.7, 17.1, -12.0, -9.7, 3.7, 17.1, 0) if s < 0 else pane('front', f, u0, u1, 3.7, 17.1, -9.7, -12.0, 3.7, 17.1, 0); rustic(f, u0, u1, 0, 3.7, ASH2, .1)
        u = C+s*R; quad(f(u, 0, BACK), f(u, 0, 0), f(u, SP, 0), f(u, SP, BACK), ASH, (-s*f.d[0], 0, -s*f.d[1])); slab(f, *sorted((s*12.0, u-s*.25)), 16.85, 17.2, BACK, .4, ASH); slab(f, *sorted((s*12.0, u-s*.2)), 9.0, 9.3, -2.2, .45, ASH)
    for (a, b), (c, d) in zip(arc, arc[1:]): m = ((a+c)/2-C, (b+d)/2-SP); quad(f(a, b, BACK), f(a, b, 0), f(c, d, 0), f(c, d, BACK), jit(ASH, .02), (-m[0]*f.d[0], -m[1], -m[0]*f.d[1]))
    for r0, r1, e in ((R, R+.35, .22), (R+.35, R+1.15, .1), (R+1.15, R+1.45, .32), (R+1.45, R+1.75, .2)): ring(f, C, SP, r0, r1, ASH if e != .1 else ASH2, e, 48)
    for k in range(1, 60): t = math.pi*k/60; disc(f, C-(R+.75)*math.cos(t), SP+(R+.75)*math.sin(t), .2, ASH, .24, 6)
    slab(f, C-.75, C+.75, SP+R-.3, SP+R+2.1, 0, .85, ASH); figure(f, C, SP+R-.1, 1.9, .9, 0)
    dentils(f, -12, 12, 33.2, .9, ASH); slab(f, -12, 12, 33.5, 34.05, 0, 1.3, ASH)
    for u0, u1 in ((-12, -5.7), (6.0, 12)): balustrade(f, u0, u1, 34.1, 1.75, ASH, .3)
    pane('front', f, -5.7, 6.0, 34.05, 37.1, -5.7, 6.0, 34.05, 37.1, .45); slab(f, -5.7, 6.0, 34.05, 37.1, -2.4, .44, ASH); cap(-5.7, 6.0, 36.6, .4, .45, .5); slab(f, -5.2, 5.5, 37.1, 37.5, -2.2, .3, ASH2)
    # the group: a winged figure between two seated ones with horses
    lathe(tuple(map(float, f.p(C, -.8))), [(1.0, 37.5), (.9, 38.9), (1.0, 39.0)], 12, ASH); figure(f, C, 38.9, 4.8, -.8, 0); beam3(f(C+.3, 42.6, -.6), f(C+.2, 44.9, -.5), .13, .13, museum.WHITE); disc(f, C+.2, 44.9, .35, museum.WHITE, -.5, 8)
    for s in (-1, 1):
        a, b, c = f(C+s*.35, 42.6, -1.0), f(C+s*1.35, 43.9, -1.4), f(C+s*.7, 40.6, -1.1); tri(a, b, c, museum.WHITE); tri(a, c, b, museum.WHITE)
        u = C+s*3.4; figure(f, u, 37.6, 3.2, -.8, -s*.3); beam3(f(u, 38.3, -.4), f(u+s*2.0, 37.8, -.3), .6, .6, museum.WHITE); beam3(f(u-s*.2, 38.0, -.6), f(u-s*1.9, 38.9, -.7), 1.0, .9, museum.WHITE); beam3(f(u-s*1.8, 38.9, -.6), f(u-s*1.7, 40.4, -.3), .5, .6, museum.WHITE); beam3(f(u-s*1.7, 40.4, -.3), f(u-s*1.5, 40.0, .3), .35, .4, museum.WHITE)
    # the wall behind, towards the hall
    g = W((2088.1, Z+1), (2088.1, Z)); v = lambda u: -u
    rect(g, -23.1-1, 23.1-1, 0, .01, ASH2); h = frame((2088.1, Z), (1, 0), 0, 0); k = 1 if h.d[1] > 0 else -1
    spandrel(h, k*C, SP, R, 34, ASH2, 0.)
    for s in (-1, 1): a, b = sorted((k*C+s*R, s*23.1)); rect(h, a, b, 0, 34, ASH2)


def glazing():
    """the fan of glass with its clock, the arcade under it, the balcony on columns over the doors"""
    e = -2.2; poly('glass', f, [(C-R, 16.7)]+circle(R)+[(C+R, 16.7)], same, e); h = W((2088.1, Z+1), (2088.1, Z)); h.a = h.a-h.d*0
    for r, w in ((2.2, .3), (5.6, .35), (R-.2, .4)):
        for k in range(36): p, q = [(C+r*math.cos(math.pi*j/36), 17.5+r*math.sin(math.pi*j/36)*(1 if r < 9 else 1.04)) for j in (k, k+1)]; beam3(f(*p, e+.15), f(*q, e+.15), .3, w, BAR)
    for k in range(1, 12): t = math.pi*k/12; beam3(f(C+2.3*math.cos(t), 17.5+2.3*math.sin(t), e+.12), f(C+(R-.3)*math.cos(t), 17.5+(R-.3)*math.sin(t), e+.12), .14, .16, BAR)
    poly('glass', f, [(C+1.02*math.cos(TAU*i/28), 18.1+1.02*math.sin(TAU*i/28)) for i in range(28)], same, e+.55)
    for k in range(28): p, q = [(C+1.1*math.cos(TAU*j/28), 18.1+1.1*math.sin(TAU*j/28)) for j in (k, k+1)]; beam3(f(*p, e+.35), f(*q, e+.35), .5, .18, BAR)
    slab(f, C-R, C+R, 16.4, 16.95, e-.2, e+.5, BAR); slab(f, C-R, C+R, 15.7, 16.4, e-.1, e+.25, DARK)
    for i in range(12): u = C-R+(i+.5)*2*R/12; slab(f, u-.25, u+.25, 15.7, 16.4, e, e+.55, BAR)
    rect(f, C-R, C+R, 9.0, 15.8, PANE, e); w = 2*R/10
    for i in range(10):
        a, b = C-R+w*i, C-R+w*(i+1); m = (a+b)/2; rect(f, m-.7, m+.7, 9.6, 14.4, GLASS, e+.05)
        ring(f, m, 14.4, .68, .95, BAR, e+.22, 12, .2); slab(f, a, a+.24, 9, 15.4, e, e+.3, BAR); slab(f, b-.24, b, 9, 15.4, e, e+.3, BAR)
        for x in (-.25, .25): slab(f, m+x-.03, m+x+.03, 9.2, 14.9, e+.05, e+.13, BAR)
        for y in (10.6, 12, 13.4): slab(f, m-.7, m+.7, y, y+.06, e+.05, e+.13, BAR)
    slab(f, C-R, C+R, 8.3, 9.1, e-1.2, .15, ASH); slab(f, C-R, C+R, 9.0, 9.25, -1.6, .35, ASH); slab(f, C-R, C+R, 7.6, 8.3, -1.3, -.05, ASH2); balustrade(f, C-R, C+R, 9.25, .95, ASH, .1)
    cols = [-5.6, -1.75, 2.05, 5.9]
    for u in cols: slab(f, u-.45, u+.45, 9.25, 10.3, -.35, .3, ASH); figure(f, u, 10.3, 2.4, 0, 0); column(f, u, -.65, 0, 7.65, .5, ASH, ASH2)
    # doors of iron and glass; the middle one stands open
    ends = [C-R]+cols+[C+R]
    for i, (a, b) in enumerate(zip(ends, ends[1:])):
        for u0, u1, v0 in (((a, -1.35, 0), (1.65, b, 0), (-1.35, 1.65, 3.6)) if i == 2 else ((a, b, 0),)): rect(f, u0, u1, v0, 8.3, PANE, e)
        rect(f, a+.35, b-.35, 4.4, 6.9, GLASS, e+.04)
        for y in (3.9, 5.4, 6.9): slab(f, a, b, y, y+.18, e, e+.25, BAR)
        for u in np.linspace(a+.3, b-.3, 7):
            if i != 2 or not -1.3 < u < 1.6: slab(f, u-.05, u+.05, 0, 7.6, e, e+.16, BAR)
    for k in range(3): slab(f, C-R, C+R, 0, .05+.04*k, e, 1.2-k*.4, SHADOW)
    for u in (-10.9, 11.2):      # the five-armed lamps on the pillars
        beam3(f(u, 4.6, .1), f(u, 5.0, 1.0), .12, .12, IRON); beam3(f(u, 5.0, 1.0), f(u, 6.7, 1.0), .12, .12, IRON)
        for t in (-.8, 0, .8): beam3(f(u, 5.4, 1.0), f(u+t, 5.7, 1.0), .08, .08, IRON); lathe(tuple(map(float, f.p(u+t, 1.0))), [(.1, 5.7 if t else 6.7), (.24, 6.1 if t else 7.1), (.2, 6.4 if t else 7.4), (0, 6.7 if t else 7.7)], 6, (.75, .74, .68))


UP = lambda c: (c, 2.05, (9.7, 13.1, 14.1), .3)
LOW = lambda c: (c, 2.0, (1.6, 5.0, 6.05), .3)
CU = [25.56+4.86*i for i in range(5)]
HOLES = [UP(c-.05) for c in CU]+[LOW(c) for c in CU]


def bays(g, width, high):
    """a yellow wall of a wing from the photograph, a column between the windows"""
    k = 1. if high else .8; n = max(int(round(width/4.86)), 1); w = width/n
    for i in range(n):
        s = CU[(i % 3)+1]; pane('wing', g, w*i, w*(i+1), 1.55*k, 17.3*k, s-2.43, s+2.43, 1.55, 17.3, 0, HOLES)
        for u in ((w*i,) if i else ())+(() if i < n-1 else ()): slab(g, u-.55, u+.55, 8.85*k, 9.0*k, 0, .7, CREAM); column(g, u, .38, 9.0*k, 15.3*k, .36, CREAM, CREAM)
    trim(g, width, k)
    for u in (.55, width-.55): slab(g, u-.55, u+.55, 8.8*k, 16*k, 0, .3, CREAM); rustic(g, u-.55, u+.55, 1.5*k, 7.6*k, BASE, .25)


def trim(g, width, k):
    rustic(g, 0, width, 0, 1.55*k, SHADOW, .24); slab(g, 0, width, 7.5*k, 7.75*k, 0, .2, CREAM); slab(g, 0, width, 8.35*k, 8.85*k, 0, .75, CREAM); slab(g, 0, width, 8.1*k, 8.35*k, 0, .45, CREAM); slab(g, 0, width, 15.6*k, 15.85*k, 0, .25, CREAM); dentils(g, 0, width, 16.5*k, 1.0, CREAM); balustrade(g, 0, width, 17.3*k, 1.35, CREAM, .4)


termini.bays = bays


def wing(x0, x1, z0, z1, high, sides):
    cx, cz = (x0+x1)/2, (z0+z1)/2; k = 1. if high else .8; faces = {'n': ((x1, z0), (x0, z0)), 's': ((x0, z1), (x1, z1)), 'w': ((x0, z0), (x0, z1)), 'e': ((x1, z1), (x1, z0))}
    for key, (p, q) in faces.items():
        g = W(p, q)
        if key in sides and not (key == 'w' and x0 == 2088.0): bays(g, g.L, high)
        elif key not in sides: rect(g, 0, g.L, 0, 17.4*k, OCHRE)
        else:      # the end towards the square: the photographed wall as it is
            s = 1 if z0 > Z else -1; u0, u1 = sorted((s*22.9, s*47.9)); a = g.L-25.0 if s < 0 else 0
            loc = (lambda u: 47.9-(u-(g.L-25.0))) if s < 0 else (lambda u: 22.9+u); L0, L1 = 0, g.L
            pts = lambda q: ([(loc_inv(x), y) for x, y in q]); loc_inv = (lambda x: g.L-25.0+47.9-x) if s < 0 else (lambda x: x-22.9)
            lim = min(g.L, 25.0); lo, hi = (g.L-lim, g.L) if s < 0 else (0, lim)
            poly('wing', g, [(lo, 1.55), (hi, 1.55), (hi, 17.3), (lo, 17.3)], lambda u, h: (loc(u), h), 0, [(pts(opening(c, w, h)), d, True) for c, w, h, d in HOLES]); trim(g, g.L, 1.)
            if lo > 0: rect(g, 0, lo, 0, 17.3, OCHRE)
            for i in range(4): u = loc_inv(CU[i]+2.43); slab(g, u-.55, u+.55, 8.85, 9.05, 0, .75, CREAM); column(g, u, .4, 9.05, 15.4, .38, CREAM, CREAM)
            u = loc_inv(47.2); a, b = sorted((u, loc_inv(49.0) if s < 0 else g.L)); a, b = max(a, 0), min(b, g.L); rustic(g, a, b, 1.5, 7.6, BASE, .3); rustic(g, a, b, 8.85, 15.6, CREAM, .25)
            for i in range(5): u = loc_inv(CU[i]); balustrade(g, u-1.1, u+1.1, 8.85, .8, CREAM, .35); slab(g, u-.22, u+.22, 14.6, 15.2, 0, .3, CREAM); slab(g, u-.22, u+.22, 6.5, 7.2, 0, .35, CREAM)
    mansard((cx, cz), (1, 0), (0, 1), (x1-x0)/2-.6, (z1-z0)/2-.6, 17.4*k, 5.6 if high else 3.8, 4.2 if high else 3.0, SLATE)
    for key in sides:
        g = W(*faces[key]); n = max(round((g.L-4)/4.86), 1); y = 17.4*k+(2.6 if high else 1.6)
        for i in range(n): u = 2+(g.L-4)*(i+.5)/n; slab(g, u-.8, u+.8, y-.8, y+.6, -2.2, -.9, LEAD); disc(g, u, y, .7, LEAD, -.85); disc(g, u, y, .45, PANE, -.8); ring(g, u, y+.5, .5, .95, LEAD, -.75, 10)


def wings():
    wing(2088.0, 2106.2, -375.5, -349.6, True, 'nwe'); wing(2106.2, 2165.0, -375.3, -349.5, False, 'n'); wing(2165.0, 2195.3, -382.0, -349.4, True, 'nwe')
    wing(2195.3, 2250.9, -375.1, -349.3, False, 'n'); wing(2250.9, 2268.8, -374.9, -349.3, True, 'nwe')
    wing(2088.0, 2106.2, -303.4, -278.8, True, 'swe'); wing(2106.2, 2165.0, -303.4, -288.8, False, 's'); wing(2165.0, 2195.3, -303.3, -281.0, True, 'swe')
    wing(2195.3, 2250.9, -303.2, -288.5, False, 's'); wing(2250.9, 2268.8, -303.1, -278.1, True, 'swe')


if __name__ == '__main__':
    random.seed(1884); great_arch(); tower(-1); tower(1); glazing(); wings(); save_panels('keleti')
    save('keleti_base', [((1975, -327, 14), (2090, -327, 17)), ((2020, -440, 30), (2120, -340, 9)), ((2066, -340, 8), (2085, -325, 14))], (2150, -327))
