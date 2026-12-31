"""The Drechsler palace (Lechner and Pártos, 1886, now a hotel) across from the Opera, on its mapped outline, after photographs on
Wikimedia Commons (looked at, not copied): the open arcade of five arches, dark stonework with pale strips and round-headed windows,
the loggias over the middle arch, the balustrade and the steep slate roofs with their pointed pavilions. No lettering.
blender -b --factory-startup -P tools/blender/drechsler.py [-- preview_folder]"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *

WALL, PALE, BASE = (.40, .35, .29), (.78, .74, .65), (.62, .58, .50)
SLATE3, WOOD = (.30, .32, .36), (.24, .17, .12)
EAVE, TOP, DEEP = 24.0, 31.0, 4.0
gresham.WALL, gresham.PALE = WALL, PALE


def floors(f, u0, u1, e=0., bay=4.0):
    """the four floors above the ground floor"""
    L = u1-u0
    rect(f, u0, u1, 8.6, EAVE, WALL, e)
    for y, h, out in ((8.6, .6, .6), (13.6, .35, .3), (18.2, .35, .3), (22.0, .25, .2)): slab(f, u0, u1, y, y+h, e, e+out, PALE)
    cornice(f, u0, u1, EAVE-.6, .9, L > 3)
    if L < 2.4: return
    n = max(int(round(L/bay)), 1); w = L/n
    for i in range(n):
        m, k = u0+w*(i+.5), min(1.0, w/bay)
        for y, spring in ((9.9, 12.0), (14.4, 16.5), (19.0, 20.6)):      # paired round-headed windows
            for s in (-.55, .55): arch(f, m+s*k, y, spring, .42*k, WOOD, PALE, e+.04)
            slab(f, m-1.2*k, m+1.2*k, y-.35, y-.1, e, e+.3, PALE); relief(f, m, spring+.85*k, .7*k, .5, e)
        for s in (-.6, 0, .6): arch(f, m+s*k, 22.4, 22.85, .2*k, WOOD, PALE, e+.04)
    for i in range(n+1):
        u = min(max(u0+w*i, u0+.3), u1-.3)
        slab(f, u-.28, u+.28, 9.2, EAVE-.6, e, e+.22, PALE)
        for y in (13.6, 18.2, 22.0): slab(f, u-.4, u+.4, y-.5, y, e, e+.3, PALE)


def arcade(f, n):
    """the open walk under the house: round arches on square piers, a vault behind each and the doors at the back"""
    w = f.L/n; spring, top = 4.6, 8.6; back = (-f.o[0], 0, -f.o[1])
    for i in range(n):
        m, r = w*(i+.5), w/2-.75
        for s in (-1, 1):
            u, v = m+s*r, m+s*w/2
            rect(f, min(u, v), max(u, v), 0, top, BASE, 0)
            quad(f(u, 0, 0), f(u, 0, -1.3), f(u, spring, -1.3), f(u, spring, 0), jit(BASE, .02), (-f.d[0]*s, 0, -f.d[1]*s))
            quad(f(u, 0, -1.3), f(v, 0, -1.3), f(v, spring, -1.3), f(u, spring, -1.3), jit(BASE, .02), back)
            for y in np.arange(.9, spring, .8): slab(f, min(u, v), max(u, v), y, y+.08, 0, .06, PALE)
            slab(f, min(u, v)-.12, max(u, v)+.12, spring-.35, spring, 0, .3, PALE); slab(f, min(u, v), max(u, v), 0, .7, 0, .25, PALE)
            relief(f, v, 7.0, .9, 1.4, .02)
        pts = [(m-r*math.cos(math.pi*k/14), spring+r*math.sin(math.pi*k/14)) for k in range(15)]
        for (ua, ya), (ub, yb) in zip(pts, pts[1:]):
            quad(f(ua, ya, 0), f(ub, yb, 0), f(ub, top, 0), f(ua, top, 0), jit(PALE, .025), (f.o[0], 0, f.o[1]))
            quad(f(ua, ya, 0), f(ub, yb, 0), f(ub, yb, -DEEP), f(ua, ya, -DEEP), jit(PALE, .05), (0, -1, 0))
            beam3(f(ua, ya, .06), f(ub, yb, .06), .2, .45, BASE)
            quad(f(ua, spring, -DEEP+.02), f(ub, spring, -DEEP+.02), f(ub, yb, -DEEP+.02), f(ua, ya, -DEEP+.02), jit(BASE, .02), (f.o[0], 0, f.o[1]))
        rect(f, m-w/2, m+w/2, 0, spring, BASE, -DEEP)
        arch(f, m, .05, 3.6, 1.3, WOOD, PALE, -DEEP+.05)
        beam3(f(m, spring+r, -DEEP/2), f(m, spring+r-.9, -DEEP/2), .07, .07, IRONC); ball(f, m, -DEEP/2, spring+r-1.5, .3, GOLD)
    for u, s in ((0, 1), (f.L, -1)): quad(f(u, 0, 0), f(u, 0, -DEEP), f(u, top, -DEEP), f(u, top, 0), jit(BASE, .02), (f.d[0]*s, 0, f.d[1]*s))
    quad(f(0, .03, 0), f(f.L, .03, 0), f(f.L, .03, -DEEP), f(0, .03, -DEEP), (.55, .42, .40), (0, 1, 0))


def ground_floor(f):
    rect(f, 0, f.L, 0, 8.6, BASE, 0); slab(f, 0, f.L, 0, .7, 0, .25, PALE)
    for y in np.arange(1.3, 8.4, .7): slab(f, 0, f.L, y, y+.07, 0, .05, PALE)
    if f.L < 2.4: return
    n = max(int(round(f.L/4.6)), 1); w = f.L/n
    for i in range(n): m = w*(i+.5); arch(f, m, .7, 5.2, min(1.6, w*.36), WOOD, PALE, .08)


def middle(f):
    """the loggias over the middle arch and their balconies"""
    m = f.L/2
    rect(f, m-2.2, m+2.2, 9.2, EAVE-.6, PALE, .5)
    for s in (-1, 1): slab(f, m+s*2.2-.3, m+s*2.2+.3, 9.2, EAVE-.6, 0, .75, PALE)
    for y in (9.5, 14.4, 19.0):
        arch(f, m, y, y+2.3, 1.45, (.10, .08, .07), PALE, .55)
        balustrade(f, m-2.0, m+2.0, y, 1.0, PALE, 1.05 if y < 10 else .8)
        slab(f, m-2.3, m+2.3, y-.35, y, .5, 1.3 if y < 10 else 1.0, PALE)
    for s in (-1.7, -.6, .6, 1.7): slab(f, m+s-.2, m+s+.2, 8.0, 9.2, 0, 1.0, PALE)


def pavilion(x, z, ang, half, y0, h):
    """a steep four-sided roof with a finial"""
    R = half*math.sqrt(2)
    lathe((x, z), [(R, y0), (R*.62, y0+h*.45), (.25, y0+h)], 4, SLATE3, ang+math.pi/4, ang+math.pi/4+TAU)
    lathe((x, z), [(.3, y0+h-.1), (.45, y0+h+.3), (.1, y0+h+.6), (.08, y0+h+2.2), (.01, y0+h+2.6)], 6, IRONC)


def make(outer, holes):
    outer = straighten(outer); out = np.array((-.70, -.714))
    faces = [F(outer[i], outer[(i+1) % len(outer)], outer) for i in range(len(outer))]
    for f in faces:
        front = float(np.dot(f.o, out)) > .9
        if front and f.L > 25: arcade(f, 5); floors(f, 0, f.L, 0, f.L/7); middle(f); main = f
        elif f.L > .3: ground_floor(f); floors(f, 0, f.L)
        if front and f.L > 8: balustrade(f, 0, f.L, EAVE+.3, 1.3, PALE, .5)
        if front and f.L > 8:
            for u in np.linspace(.6, f.L-.6, 6 if f.L > 25 else 3): p = f.p(u, .4); lathe((float(p[0]), float(p[1])), [(.3, EAVE+1.6), (.45, EAVE+2.1), (.12, EAVE+2.5), (.02, EAVE+3.3)], 8, PALE)
    for h in holes:
        for i in range(len(h)):
            f = F(h[i], h[(i+1) % len(h)], h)
            quad(f(0, 0, 0), f(f.L, 0, 0), f(f.L, TOP, 0), f(0, TOP, 0), jit(BASE, .03), (-f.o[0], 0, -f.o[1]))
    top = inset(outer, 4.0)
    for i in range(len(outer)):
        j = (i+1) % len(outer); g = faces[i]
        quad(P(outer[i][0], EAVE+.1, outer[i][1]), P(outer[j][0], EAVE+.1, outer[j][1]), P(top[j][0], TOP, top[j][1]), P(top[i][0], TOP, top[i][1]), jit(SLATE3, .03), (g.o[0], .7, g.o[1]))
        beam3(P(top[i][0], TOP+.1, top[i][1]), P(top[j][0], TOP+.1, top[j][1]), .3, .25, IRONC)
    roof([top, *holes], TOP, SLATE3)
    ang = math.atan2(main.d[1], main.d[0])
    for f in faces:
        if float(np.dot(f.o, out)) > .9 and f.L > 8:
            for u in (3.6, f.L-3.6): p = f.p(u, -3.7); pavilion(float(p[0]), float(p[1]), ang, 3.4, EAVE+.4, 12.5 if f.L > 25 else 10.5)
    for u in (10, main.L-10):      # dormers on the middle roof
        g = frame(main.p(u, -1.6), main.o, -1, 1, 0); slab(g, 0, 2, EAVE+1.4, EAVE+3.6, -1.5, 0, PALE); arch(g, 1, EAVE+1.7, EAVE+2.7, .55, WOOD, PALE, .05)


if __name__ == '__main__':
    random.seed(18974)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 18974 and e['type'] == 'relation')
    outer, inner = rings(e)
    holes, part = [], []
    for m in e['members']:
        if m['role'] == 'inner': holes.append(straighten([((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in m['geometry']][:-1]))
    make(outer, holes)
    save('drechsler', [((260, -565, 16), (312, -510, 15)), ((290, -535, 3), (308, -514, 8)), ((250, -590, 80), (320, -500, 18))], (320, -495))
