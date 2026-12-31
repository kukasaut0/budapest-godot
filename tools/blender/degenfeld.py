"""Degenfeld-Schomburg palace, Brody Sandor / Puskin utca: see measures/degenfeld.json. Extras: rough stone bands on the two lower
storeys, the S-shaped consoles under the balcony, attic balustrades on the corner pavilions, grilles and railings, gate rosettes and lanterns"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *

h = House('degenfeld', 3515352); h.build()
IRON, T, STONE = (.08, .08, .08), h.style['trim'], (.73, .66, .56)

def openings(f):
    for r in f.m['rows']:
        for u in r['u']: yield r, u, r['w']/2+r.get('surround', .18)

def bands(f):      # rusticated bands, broken at the windows
    ys = [.35, .9]+[2.0+.55*i for i in range(7)]+[6.3+.55*i for i in range(7)]
    for y in ys:
        y1 = y+.32 if y > 1.5 else y+.38
        cuts = [(u-w-.06, u+w+.06) for r, u, w in openings(f) if r['sill']-(.75 if r['name'] == 'ground' else .2) < y1 and r['top']+.1 > y]
        if f.m.get('balconies') and y < 4.9:      # the gate and its consoles
            cuts.append((10.9, 20.7))
        g = [(0., f.L)]
        for a, b in cuts: g = [q for p0, p1 in g for q in ((p0, min(p1, a)), (max(p0, b), p1)) if q[1]-q[0] > .05]
        for a, b in g:
            for x, z, e in f.cut(a, b):
                l, r_ = f.ends(e+.09); l = l if x == 0 else x; r_ = r_ if z == f.L else z
                n = max(1, round((r_-l)/1.1))
                for i in range(n): f.bar(l+(r_-l)*i/n+.012, l+(r_-l)*(i+1)/n-.012, y, y1, jit(STONE if y > 1.5 else (.66, .5, .43), .05), e+.09, e)

def details(f):
    for r, u, w in openings(f):
        e, a, k = f.out(u), r['w']/2, r['name']
        if k in ('basement', 'ground'):      # iron grilles
            n = 6 if k == 'ground' else 5
            for i in range(1, n): x = u-a+2*a*i/n; f.bar(x-.012, x+.012, r['sill'], r['top'], IRON, e-.05, e-.07, caps=False)
            for y in (r['sill']+(r['top']-r['sill'])*.33, r['sill']+(r['top']-r['sill'])*.66): f.bar(u-a, u+a, y-.015, y+.015, IRON, e-.045, e-.065)
        if k == 'first':      # low iron railing
            y = r['sill']
            f.bar(u-a, u+a, y+.55, y+.6, IRON, e+.14, e+.1); f.bar(u-a, u+a, y+.04, y+.09, IRON, e+.14, e+.1)
            for i in range(9): x = u-a+.02+(2*a-.04)*i/8; f.bar(x-.012, x+.012, y+.04, y+.6, IRON, e+.13, e+.11, caps=False)
        if k == 'second':      # consoles that carry the curved crown, and the frieze between them
            top = r['top']+r.get('surround')
            for s_ in (-1, 1):
                x = u+s_*(a+.2)
                f.bar(x-.11, x+.11, top-.05, top+.14, T, e+.27, e); f.bar(x-.09, x+.09, top-.35, top-.05, T, e+.2, e); f.bar(x-.07, x+.07, top-.75, top-.35, T, e+.13, e)
        if k == 'third':      # two brackets under the sill
            for s_ in (-1, 1): x = u+s_*(a+.08); f.bar(x-.08, x+.08, r['sill']-.45, r['sill']-.14, T, e+.18, e)

def consoles(f):      # four great scrolled consoles on fluted piers, either side of the gate and of the windows next to it
    c = T
    for u in (11.35, 14.1, 17.5, 20.25):
        e = f.out(u)
        steps = ((5.62, 6.02, 1.18), (5.32, 5.62, 1.02), (5.02, 5.32, .74), (4.72, 5.02, .52), (4.3, 4.72, .38), (3.8, 4.3, .34))
        for y0, y1, o in steps:
            f.bar(u-.3, u+.3, y0, y1, c, e+o, e)
            for k in (-.17, 0, .17): f.bar(u+k-.04, u+k+.04, y0+.02, y1-.02, mix(c, 1.08), e+o+.04, e+o)
        f.bar(u-.36, u+.36, 3.5, 3.8, c, e+.42, e)
        f.bar(u-.28, u+.28, 1.85, 3.5, c, e+.28, e)
        for k in (-.15, 0, .15): f.bar(u+k-.035, u+k+.035, 1.95, 3.4, mix(c, 1.08), e+.32, e+.28)
        f.bar(u-.4, u+.4, 1.5, 1.85, c, e+.46, e); f.bar(u-.34, u+.34, 0, 1.5, (.66, .5, .43), e+.36, e); f.bar(u-.24, u+.24, .45, 1.3, STONE, e+.41, e+.36)

def disc(f, u, y, r, e, col, n=6):
    for i in range(n):
        t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n
        p = lambda t, k=1.: f(u+r*k*math.cos(t), y+r*k*math.sin(t), e)
        quad(f(u, y, e), p(t0), p(t1), p(t1), col, f.O)

def gate(f):
    u, D = 15.8, h.style['door']; e = f.out(u); g = e-.18
    for s_ in (-1, 1):      # eight carved rosettes on the two leaves
        x = u+s_*.56
        for y in (.48, 1.18, 1.88, 2.58):
            disc(f, x, y, .3, g+.125, mix(D, .75)); disc(f, x, y, .25, g+.148, mix(D, 1.2)); disc(f, x, y, .09, g+.171, mix(D, .7))
    f.bar(u-1.125, u+1.125, 3.0, 3.2, D, g+.14, g); f.bar(u-.05, u+.05, 3.2, 4.85, D, g+.1, g)      # fanlight over the leaves
    for j in range(8):
        t0, t1 = math.pi*j/8, math.pi*(j+1)/8; p = lambda t, k: f(u-k*math.cos(t), 4.9-1.125+k*math.sin(t), g+.09)
        quad(p(t0, 1.0), p(t1, 1.0), p(t1, 1.12), p(t0, 1.12), D, f.O)
    # the arch of rough voussoirs around the gate
    r0, sp = 1.125, 4.9-1.125
    for j in range(9):
        t0, t1 = math.pi*j/9+.012, math.pi*(j+1)/9-.012; q = .62 if j == 4 else .5 if j % 2 == 0 else .38
        p = lambda t, d, z: f(u-(r0+d)*math.cos(t), sp+(r0+d)*math.sin(t), e+z)
        col = jit(STONE, .05)
        quad(p(t0, .02, .12), p(t1, .02, .12), p(t1, q, .12), p(t0, q, .12), col, f.O)
        quad(p(t0, q, 0), p(t1, q, 0), p(t1, q, .12), p(t0, q, .12), col, (0, 1, 0))
        quad(p(t0, .02, 0), p(t1, .02, 0), p(t1, .02, .12), p(t0, .02, .12), col, (0, -1, 0))
    for s_ in (-1, 1):
        for i in range(8): y = .05+i*.46; q = .5 if i % 2 else .36; f.bar(*sorted((u+s_*(r0+.02), u+s_*(r0+q))), y, y+.43, jit(STONE, .05), e+.13, e)
        x = u+s_*1.55      # lanterns on iron arms
        f.bar(x-.03, x+.03, 2.55, 3.0, IRON, e+.22, e+.13); f.bar(x-.03, x+.03, 2.95, 3.01, IRON, e+.5, e+.13)
        p = f(x, 0, e+.48); lathe((p[0], p[2]), [(.06, 3.0), (.17, 3.5), (.2, 3.55), (.07, 3.7), (.02, 3.82)], 6, IRON)
        f.bar(x-.09, x+.09, 3.1, 3.45, (.75, .72, .55), e+.62, e+.34)

def attic(f):      # balustrade with two little gabled piers on each corner pavilion
    H = h.H
    for a, b in ((0., 7.9), (f.L-8.0, f.L)):
        e = f.out((a+b)/2); l, r = f.ends(e+.1); a = max(a, l); b = min(b, r)
        f.bar(a, b, H, H+.3, T, e+.1, e-.3)
        for x in (a+.55, b-.55):
            f.bar(x-.5, x+.5, H+.3, H+1.5, T, e+.08, e-.35); f.bar(x-.62, x+.62, H+1.5, H+1.66, T, e+.2, e-.4)
            f.bar(x-.25, x+.25, H+.55, H+1.25, mix(T, .9), e+.11, e+.08)
            p = lambda du, y, z: f(x+du, y, e+z)
            for z, g in ((.14, 1), (-.3, -1)): quad(p(-.6, H+1.66, z), p(.6, H+1.66, z), p(0, H+2.02, z), p(0, H+2.02, z), T, tuple(g*v for v in f.O))
            for s_ in (-1, 1): quad(p(s_*.62, H+1.66, .2), p(0, H+2.05, .2), p(0, H+2.05, -.4), p(s_*.62, H+1.66, -.4), T, (0, 1, 0))
        f.rail(a+1.05, b-1.05, H+.3, 1.0, -.08, T)

for f in h.front.values():
    bands(f); details(f); attic(f)
h_ = h.front['12']; consoles(h_); gate(h_)
h.save()
