"""Parts of a classical house front for the models built after photographs: walls a step out of the mapped one, windows,
columns, statues, rustication, entablature and balustrade."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, lathe, Wall

STONE, SHADE, WHITE, BASE = (.76, .71, .61), (.63, .58, .49), (.86, .83, .74), (.68, .63, .54)
GLASS, FRAME, DOOR, BRONZE = (.05, .115, .125), (.62, .60, .55), (.16, .11, .07), (.24, .38, .31)


def wall(a, b, o, F=.5):
    a, b, o = np.array(a, float), np.array(b, float), np.array(o, float)
    d = (b-a)/np.linalg.norm(b-a); n = np.array((d[1], -d[0])); n = n if n @ o > 0 else -n
    return Wall(a+n*F, b+n*F, n)


def xz(w, u, e=0.0): p = w(u, 0, e); return (p[0], p[2])
def O(w): return (w.o[0], 0, w.o[1])


def arch(w, u, sill, spring, r, col, e, seg=12):
    w.rect(u-r, u+r, sill, spring, col, e)
    for i in range(seg):
        a, b = math.pi*i/seg, math.pi*(i+1)/seg
        q = w(u+r*math.cos(b), spring+r*math.sin(b), e)
        quad(w(u, spring, e), w(u+r*math.cos(a), spring+r*math.sin(a), e), q, q, col, O(w))


def archivolt(w, u, spring, r, th, e, col=WHITE, seg=12):
    for i in range(seg):
        a, b = math.pi*i/seg, math.pi*(i+1)/seg; q = lambda rr, t: w(u+rr*math.cos(t), spring+rr*math.sin(t), e)
        quad(q(r, a), q(r+th, a), q(r+th, b), q(r, b), jit(col), O(w))
    w.slab(u-.2, u+.2, spring+r, spring+r+th+.25, col, e+.12)


def arched(w, u, sill, h, wd, e=0.0):
    r = wd/2; spring = sill+h-r
    arch(w, u, sill, spring, r, GLASS, e+.03)
    w.rect(u-.05, u+.05, sill, spring+r*.9, FRAME, e+.06); w.rect(u-r, u+r, spring-.07, spring+.07, FRAME, e+.06)
    archivolt(w, u, spring, r, wd*.14, e+.14)
    for s in (-1, 1): w.slab(u+s*r, u+s*(r+wd*.14), sill, spring, WHITE, e+.12)
    w.slab(u-r-.35, u+r+.35, sill-.25, sill, WHITE, e+.28)


def square(w, u, sill, h, wd, e=0.0, hood=True):
    w.rect(u-wd/2, u+wd/2, sill, sill+h, GLASS, e+.03)
    w.rect(u-.04, u+.04, sill, sill+h, FRAME, e+.06); w.rect(u-wd/2, u+wd/2, sill+h*.62, sill+h*.62+.08, FRAME, e+.06)
    for s in (-1, 1): w.slab(u+s*wd/2, u+s*(wd/2+.18), sill, sill+h, WHITE, e+.1)
    w.slab(u-wd/2-.3, u+wd/2+.3, sill-.18, sill, WHITE, e+.22); w.slab(u-wd/2-.18, u+wd/2+.18, sill+h, sill+h+.22, WHITE, e+.14)
    if hood: w.slab(u-wd/2-.34, u+wd/2+.34, sill+h+.42, sill+h+.62, WHITE, e+.32)


def column(w, u, h0, h1, r, e, col=WHITE, n=12):
    p = xz(w, u, e)
    lathe(p, [(r*1.55, h0), (r*1.55, h0+.3), (r*1.12, h0+.55), (r, h0+.7), (r*.86, h1-1.1), (r*.95, h1-1.0), (r*1.05, h1-.7), (r*1.5, h1-.2)], n, col)
    box(p, w.d, h1-.2, h1, r*3.2, r*3.2, col)


def statue(p, h, s=1.0, col=WHITE, n=7):
    lathe(p, [(.34*s, h), (.3*s, h+.35*s), (.2*s, h+1.0*s), (.27*s, h+1.5*s), (.29*s, h+1.75*s), (.1*s, h+1.95*s), (.17*s, h+2.1*s), (.17*s, h+2.28*s), (0, h+2.42*s)], n, col)


def urn(p, h, s=1.0): lathe(p, [(.3*s, h), (.15*s, h+.3*s), (.38*s, h+.7*s), (.3*s, h+1.0*s), (.1*s, h+1.2*s), (0, h+1.5*s)], 8, WHITE)


def rusticated(w, u0, u1, top, e=0.0):
    w.rect(u0, u1, -2.5, top, SHADE, e)
    h = 0.0
    while h < top-.4: w.slab(u0, u1, h+.07, min(h+.62, top), jit(BASE if h < 4 else STONE, .03), e+.09); h += .65
    w.slab(u0, u1, -2.5, .8, BASE, e+.22)


def entablature(w, u0, u1, h0, h1, e=0.0):
    w.slab(u0, u1, h0, h0+.55, WHITE, e+.25); w.slab(u0, u1, h0+.55, h1-.85, STONE, e+.12)
    for u in np.arange(u0+.4, u1-.2, .62): w.slab(u-.14, u+.14, h1-1.15, h1-.85, WHITE, e+.5)
    w.slab(u0, u1, h1-.85, h1-.35, WHITE, e+.75); w.slab(u0, u1, h1-.35, h1, WHITE, e+.95)


def balustrade(w, u0, u1, h, e=0.0, hh=1.15):
    w.slab(u0, u1, h, h+.22, WHITE, e+.3)
    for u in np.arange(u0+.25, u1-.1, .5): lathe(xz(w, u, e+.1), [(.09, h+.2), (.16, h+.45), (.07, h+hh-.2), (.1, h+hh-.1)], 6, WHITE)
    w.slab(u0, u1, h+hh-.14, h+hh+.08, WHITE, e+.32); w.rect(u0, u1, h+hh-.14, h+hh+.08, SHADE, e-.2)


def pier(w, u, h, e=0.0, hh=1.35): box(xz(w, u, e+.05), w.d, h, h+hh, .7, .7, WHITE)


