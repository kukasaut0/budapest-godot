"""Pieces of the columned fronts: a frame from a point and the way a front looks, columns, gables, balustrades."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import F, rect, slab, figure, cornice, window, beam3
from mathutils.geometry import tessellate_polygon
from mathutils import Vector


def frame(p, o, u0, u1, e=0.):
    """a wall that looks to o: u = 0 at u0 of the front whose middle is p, e further out"""
    o = np.array(o, float)/np.linalg.norm(o); d = np.array((-o[1], o[0])); f = F.__new__(F)
    f.a, f.d, f.o, f.L = np.array(p, float)+d*u0+o*e, d, o, float(u1-u0)
    return f


def up(f): return (f.o[0], 0, f.o[1])


def column(f, u, e, y0, y1, r, col, cap):
    """base, a shaft with a slight swelling, a bell capital"""
    p = f.p(u, e); c = (float(p[0]), float(p[1])); box(p, f.d, y0, y0+r*.45, r*2.8, r*2.8, col)
    lathe(c, [(r*1.35, y0+r*.45), (r*1.1, y0+r*.8), (r, y0+r*1.2), (r*.98, y0+(y1-y0)*.4), (r*.84, y1-r*2.1)], 18, col)
    lathe(c, [(r*.93, y1-r*2.1), (r*.86, y1-r*1.9), (r*1.0, y1-r*1.1), (r*1.35, y1-r*.35)], 14, cap)
    box(p, f.d, y1-r*.35, y1, r*2.9, r*2.9, col)


def pediment(f, u0, u1, y0, y1, e, back, col, trim, roof):
    c = (u0+u1)/2
    quad(f(u0, y0, e-.5), f(u1, y0, e-.5), f(c, y1, e-.5), f(c, y1, e-.5), jit(col, .02), up(f))
    for u, s in ((u0, -1), (u1, 1)):
        beam3(f(u+s*.3, y0+.15, e), f(c, y1+.3, e), 1.0, .5, trim)
        quad(f(u+s*.4, y0+.3, e+.3), f(c, y1+.5, e+.3), f(c, y1+.5, back), f(u+s*.4, y0+.3, back), jit(roof, .02), (0, 1, 0))
        quad(f(u, y0, back), f(c, y1, back), f(c, y0, back), f(c, y0, back), jit(col, .02), (-f.o[0], 0, -f.o[1]))


def balustrade(f, u0, u1, y, h, col, e=0.):
    slab(f, u0, u1, y, y+h*.16, e-.3, e, col); slab(f, u0, u1, y+h*.82, y+h, e-.34, e+.04, col)
    n = max(int((u1-u0)/.55), 1)
    for i in range(n):
        u = u0+(u1-u0)*(i+.5)/n; slab(f, u-(.3 if i % 8 == 0 else .09), u+(.3 if i % 8 == 0 else .09), y+h*.16, y+h*.82, e-.24, e-.06, col)


def arch(f, c, y0, spring, r, frame_col, ring, e=0.):
    """a round-headed window or door: the glass, its bars, and the ring of the arch"""
    rect(f, c-r, c+r, y0, spring, GLASS, e+.03)
    for k in range(12):
        t0, t1 = math.pi*k/12, math.pi*(k+1)/12; p = lambda t, R, ee: f(c-R*math.cos(t), spring+R*math.sin(t), ee)
        quad(p(t0, r, e+.03), p(t1, r, e+.03), f(c, spring, e+.03), f(c, spring, e+.03), jit(GLASS, .02), up(f))
        for R0, R1, ee, col in ((r, r+.18, e+.14, frame_col), (r+.18, r+.55, e+.2, ring)): quad(p(t0, R0, ee), p(t0, R1, ee), p(t1, R1, ee), p(t1, R0, ee), jit(col, .025), up(f))
    for s in (-1, 1): slab(f, c+s*r-.09, c+s*r+.09, y0, spring, e, e+.14, frame_col); slab(f, c+s*(r+.36)-.19, c+s*(r+.36)+.19, y0, spring, e, e+.2, ring)
    for m in (-.5, 0, .5): slab(f, c+m*r-.035, c+m*r+.035, y0, spring+r*.6, e, e+.08, frame_col)
    for y in np.arange(y0+1.1, spring+.1, 1.2): slab(f, c-r, c+r, y, y+.07, e, e+.08, frame_col)
    slab(f, c-r-.6, c+r+.6, y0-.22, y0, e, e+.3, ring)


def roof(rings, y, col):
    flat = [p for l in rings for p in l]
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in l] for l in rings]):
        quad(*[P(flat[i][0], y, flat[i][1]) for i in (t[0], t[1], t[2], t[2])], jit(col, .03), (0, 1, 0))
