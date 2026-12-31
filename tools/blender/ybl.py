"""The Ybl Palace (Ybl Palota) at the corner of Károlyi utca and Reáltanoda utca, after photographs: an arched and
rusticated stone ground floor, three pink plastered storeys with stone quoins and window heads, a deep bracketed
cornice, a chamfered corner with balconies under a slate dome with three stone dormers and a lantern. Edge 2 is the
Károlyi utca front (5 + 7 + 5 bays beside the corner bay, the portal in the middle), edge 4 the Reáltanoda utca front
(6 + 9 + 6, its count estimated). The fronts stand half a metre before the mapped house so the chamfer gets its width."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, lathe, save
from classical import wall, O, xz, arch, GLASS

random.seed(73)
STONE, LIGHT, SHADE, BASE, PINK = (.80, .74, .61), (.88, .83, .72), (.55, .50, .42), (.55, .44, .39), (.86, .65, .53)
WOOD, RAIL, IRON, SLATE, LEAD = (.34, .18, .09), (.45, .22, .14), (.07, .07, .08), (.33, .40, .52), (.27, .31, .40)
H = 19.66                                   # the wall height of the mapped house
F, FC = .5, .03                             # how far the fronts and the chamfer stand before the mapped walls
FIRST, SECOND, THIRD = (6.0, 2.9), (11.0, 2.6), (15.3, 1.85)


def flat(w, pts, e, col):
    for i in range(1, len(pts)-1): quad(w(*pts[0], e), w(*pts[i], e), w(*pts[i+1], e), w(*pts[i+1], e), col, O(w))


def ledge(w, u0, u1, h0, h1, col, e):
    """a band without its two ends: the face, the top and the underside"""
    w.rect(u0, u1, h0, h1, col, e)
    for h, s in ((h0, -1), (h1, 1)): quad(w(u0, h), w(u1, h), w(u1, h, e), w(u0, h, e), col, (0, s, 0))


def ring(w, u, spring, r0, r1, e, cols, seg):
    for i in range(seg):
        a, b = math.pi*i/seg, math.pi*(i+1)/seg
        q = lambda r, t: w(u+r*math.cos(t), spring+r*math.sin(t), e)
        quad(q(r0, a), q(r1, a), q(r1, b), q(r0, b), cols[i % len(cols)], O(w))


def window(w, u, sill, h, wd):
    w.rect(u-wd/2, u+wd/2, sill, sill+h, GLASS, .04)
    w.rect(u-.04, u+.04, sill, sill+h, RAIL, .07)
    w.rect(u-wd/2, u+wd/2, sill+h*.64, sill+h*.64+.08, RAIL, .09)
    for s in (-1, 1):
        a, b = sorted((u+s*wd/2, u+s*(wd/2+.2))); w.rect(a, b, sill, sill+h, LIGHT, .11)
    ledge(w, u-wd/2-.28, u+wd/2+.28, sill-.14, sill, LIGHT, .2)
    ledge(w, u-wd/2-.2, u+wd/2+.2, sill+h, sill+h+.16, LIGHT, .14)


def consoles(w, u, h0, h1, off, e=.26, wd=.16):
    for s in (-1, 1):
        a, b = u+s*off-wd/2, u+s*off+wd/2
        w.rect(a, b, h0, h1-.28, STONE, e*.6); ledge(w, a-.02, b+.02, h1-.28, h1, LIGHT, e)


def head(w, u, h, wd, kind):
    """the window head on two consoles: a flat hood, a triangle or a segment of a circle"""
    a, b = u-wd/2-.45, u+wd/2+.45
    consoles(w, u, h-.55, h+.32, wd/2+.27)
    w.slab(a, b, h+.32, h+.5, LIGHT, .4)
    if kind == 'tri':
        top = h+1.15
        flat(w, [(a+.1, h+.5), (b-.1, h+.5), (u, top-.1)], .16, STONE)
        for x0, x1, h0, h1 in ((a, u, h+.5, top), (u, b, top, h+.5)):
            quad(w(x0, h0, .34), w(x1, h1, .34), w(x1, h1+.14, .34), w(x0, h0+.14, .34), LIGHT, O(w))
            quad(w(x0, h0+.14, 0), w(x1, h1+.14, 0), w(x1, h1+.14, .34), w(x0, h0+.14, .34), STONE, (0, 1, 0))
    elif kind == 'seg':
        pts = [(u+(b-u)*t, h+.5+.6*(1-t*t)) for t in np.linspace(-1, 1, 7)]
        flat(w, pts, .16, STONE)
        for p, q in zip(pts, pts[1:]):
            quad(w(p[0], p[1], .34), w(q[0], q[1], .34), w(q[0], q[1]+.14, .34), w(p[0], p[1]+.14, .34), LIGHT, O(w))
            quad(w(p[0], p[1]+.14, 0), w(q[0], q[1]+.14, 0), w(q[0], q[1]+.14, .34), w(p[0], p[1]+.14, .34), STONE, (0, 1, 0))


def crest(w, u, h):
    flat(w, [(u-.45, h), (u+.45, h), (u+.18, h+.22), (u, h+.42), (u-.18, h+.22)], .14, LIGHT)


def arched_door(w, u, wd, spring=3.15, door=True):
    """an arched opening of the ground floor with its ring of voussoirs"""
    r = wd/2
    arch(w, u, .25, spring, r, GLASS, .06, 8)
    ring(w, u, spring, r, r+.45, .09, (LIGHT, STONE), 9)
    ledge(w, u-.13, u+.13, spring+r-.05, spring+r+.55, LIGHT, .2)
    for s in (-1, 1):
        a, b = sorted((u+s*r, u+s*(r+.3))); w.rect(a, b, .6, spring-.16, STONE, .16)
        ledge(w, a-.04, b+.04, spring-.16, spring+.06, LIGHT, .22)
    w.rect(u-r, u+r, spring-.1, spring+.04, WOOD, .09)
    for t in (math.pi*.25, math.pi*.5, math.pi*.75):
        c, s = math.cos(t), math.sin(t)
        quad(w(u-.03*s, spring+.03*c, .09), w(u+r*c-.03*s, spring+r*s+.03*c, .09), w(u+r*c+.03*s, spring+r*s-.03*c, .09), w(u+.03*s, spring-.03*c, .09), IRON, O(w))
    if door:
        for x0, x1 in ((u-r, u-r+.16), (u-.06, u+.06), (u+r-.16, u+r)): w.rect(x0, x1, .25, spring, WOOD, .09)
        w.rect(u-r+.16, u+r-.16, .25, 1.15, WOOD, .08)


def balcony(w, u0, u1, h, deep=.75):
    """a stone balcony: its slab, the carved consoles below and a pierced parapet"""
    w.slab(u0, u1, h-.22, h, LIGHT, deep)
    n = max(2, int(round((u1-u0)/1.5))+1)
    for x in np.linspace(u0+.18, u1-.18, n):
        w.slab(x-.14, x+.14, h-.62, h-.22, STONE, deep*.8); w.slab(x-.11, x+.11, h-1.05, h-.62, STONE, deep*.4)
    w.slab(u0, u1, h, h+.14, STONE, deep-.04)
    w.slab(u0, u1, h+.82, h+1.0, LIGHT, deep)
    w.rect(u0+.1, u1-.1, h+.14, h+.82, SHADE, deep-.3)
    for x in np.linspace(u0+.11, u1-.11, int((u1-u0)/.7)+2): ledge(w, x-.09, x+.09, h+.14, h+.82, LIGHT, deep-.08)


def quoins(w, u0, u1, h0, h1):
    k, h = 0, h0
    while h < h1-.2:
        inset = .1 if k % 2 else 0
        ledge(w, u0+inset, u1-inset, h+.06, min(h+.54, h1), LIGHT, .2)
        h += .62; k += 1


def courses(w, L, ends=(1, 0)):
    w.rect(0, L, -1.5, 5.0, STONE, 0); w.rect(0, L, 5.0, H, PINK, 0)
    for h in np.arange(1.0, 4.9, .5): w.rect(0, L, h, h+.05, SHADE, .02)
    w.slab(0, L, -1.5, .6, BASE, .04)
    # a band that stands out reaches on round the corner, to meet its neighbour's
    band = lambda h0, h1, col, e: w.slab(-ends[0]*.54*e, L+ends[1]*.54*e, h0, h1, col, e)
    # the bands between the storeys
    band(4.85, 5.1, STONE, .18); band(5.1, 5.35, LIGHT, .34)
    for h in (10.2, 14.75):
        band(h, h+.14, STONE, .14); band(h+.14, h+.32, LIGHT, .26)
    # the frieze, its brackets and the cornice
    band(17.75, 17.92, LIGHT, .2); w.rect(0, L, 17.92, 19.0, STONE, .05)
    for u in np.arange(.4, L-.2, .9):
        w.rect(u-.11, u+.11, 18.0, 18.62, LIGHT, .25); ledge(w, u-.13, u+.13, 18.62, 19.0, LIGHT, .55)
    band(19.0, 19.28, STONE, .68); band(19.28, 19.5, LIGHT, .84); band(19.5, H+.04, LIGHT, .94)


def upper(w, u, kind1, kind2, rail):
    wd = 1.2
    for (sill, h), kind in ((FIRST, kind1), (SECOND, kind2)):
        window(w, u, sill, h, wd); head(w, u, sill+h, wd, kind)
        if rail: w.rect(u-wd/2, u+wd/2, sill, sill+.55, IRON, .15)
    window(w, u, THIRD[0], THIRD[1], 1.1); crest(w, u, THIRD[0]+THIRD[1]+.18)


def corner_bay(w, u, half):
    """one bay of the corner pavilion: arched door, two balconies, pedimented windows"""
    wd = 1.25
    arched_door(w, u, min(1.7, 2*half-1.0))
    for (sill, h), kind in ((FIRST, 'seg'), (SECOND, 'tri')):
        window(w, u, sill, h, wd); head(w, u, sill+h, wd, kind)
    balcony(w, u-half+.3, u+half-.3, FIRST[0]-.45, .75)
    balcony(w, u-half+.35, u+half-.35, SECOND[0]-.5, .65)
    window(w, u, THIRD[0], THIRD[1], 1.15); crest(w, u, THIRD[0]+THIRD[1]+.18)


def portal(w, u, p):
    """the carriage gate: three arched wooden doors between piers under a wide balcony"""
    w.rect(u-1.5*p, u+1.5*p, .6, 4.85, STONE, .10)
    for du, wd, spring in ((-p*.95, 1.5, 2.95), (0, 2.4, 3.05), (p*.95, 1.5, 2.95)):
        r = wd/2
        arch(w, u+du, .15, spring, r, WOOD, .13, 8)
        arch(w, u+du, spring, spring, r-.12, IRON, .15, 8)
        ring(w, u+du, spring, r, r+.28, .17, (LIGHT,), 8)
        w.rect(u+du-.03, u+du+.03, .15, spring, IRON, .15)
        for s in (-1, 1): w.rect(u+du+s*r*.5-r*.25, u+du+s*r*.5+r*.25, 1.2, 2.5, IRON, .16)
    for x in (-1.45*p, -.5*p, .5*p, 1.45*p):
        w.slab(u+x-.24, u+x+.24, .6, 3.0, LIGHT, .28); w.slab(u+x-.3, u+x+.3, -.1, .6, BASE, .34)
        w.slab(u+x-.2, u+x+.2, 3.55, 4.25, STONE, .6); w.slab(u+x-.23, u+x+.23, 4.25, 4.85, LIGHT, .9)


def front(Q, E, n, sections, gate):
    """Q the corner end, E the far end, both already on the front's plane"""
    Q, E, n = np.array(Q, float), np.array(E, float), np.array(n, float)
    w = wall(Q, E, n, 0); L = w.L
    # u runs from Q when the wall's own direction is that way; the layout below is written from the corner
    courses(w, L)
    PAV, STRIP, END = 3.6, .7, .55
    p = (L-PAV-2*STRIP-END)/sum(sections)
    corner_bay(w, PAV/2+.05, PAV/2)
    for u0 in (0.0, PAV-.55): quoins(w, u0, u0+.55, .6, 4.85); quoins(w, u0, u0+.55, 5.35, 17.75)
    u = PAV
    for k, count in enumerate(sections):
        mid = k == 1
        for i in range(count):
            c = u+(i+.5)*p
            j = i-count//2
            is_gate = gate and mid and abs(j) <= 1
            under2 = mid and abs(j) <= 1
            upper(w, c, 'seg' if mid else 'flat', 'tri' if mid else 'flat', not (under2 and gate))
            if not is_gate:
                arched_door(w, c, p*.56)
                if i: w.rect(c-p/2-.2, c-p/2+.2, .6, 3.0, STONE, .14)
                if i < count-1:
                    lathe_u = c+p/2
                    flat(w, [(lathe_u+.22*math.cos(t), 4.45+.22*math.sin(t)) for t in np.linspace(0, 2*math.pi, 7)[:-1]], .06, SHADE)
        if mid:
            c = u+count*p/2
            if gate:
                portal(w, c, p)
                balcony(w, c-1.6*p, c+1.6*p, FIRST[0]-.15, 1.05)
            balcony(w, c-1.5*p, c+1.5*p, SECOND[0]-.2, .7)
        u += count*p
        if k < 2:
            quoins(w, u+.08, u+STRIP-.08, .6, 4.85); quoins(w, u+.08, u+STRIP-.08, 5.35, 17.75)
            u += STRIP
    quoins(w, L-END, L, .6, 4.85); quoins(w, L-END, L, 5.35, 17.75)
    return w


def meet(a, na, ea, b, nb, eb):
    """where the lines of two walls, moved ea and eb out, cross"""
    M = np.array((na, nb), float)
    return np.linalg.solve(M, (np.dot(na, a)+ea, np.dot(nb, b)+eb))


def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)


K2, K4 = np.array((144.0, 591.4)), np.array((144.3, 589.8))        # the ends of the mapped chamfer
A2, B4 = np.array((188.5, 624.1)), np.array((204.9, 555.0))        # the far ends of edges 2 and 4
n2, n4 = unit((-0.592, 0.806)), unit((-0.498, -0.867))
d3 = unit(K4-K2); n3 = np.array((d3[1], -d3[0])); n3 = n3 if n3[0] < 0 else -n3
Q2 = meet(K2, n3, FC, K2, n2, F); Q4 = meet(K4, n3, FC, K4, n4, F)

w2 = front(Q2, A2+n2*F, n2, (5, 7, 5), True)
w4 = front(Q4, B4+n4*F, n4, (6, 9, 6), False)

# the chamfer
w3 = wall(Q4, Q2, n3, 0); L3 = w3.L
courses(w3, L3, (1, 1))
corner_bay(w3, L3/2, L3/2)
for u0 in (0.0, L3-.48): quoins(w3, u0, u0+.48, .6, 4.85); quoins(w3, u0, u0+.48, 5.35, 17.75)

# the strip between the fronts and the mapped walls: covered from above and closed at the far ends
top = lambda *p: quad(*[P(x[0], H+.02, x[1]) for x in p], LIGHT, (0, 1, 0))
top(Q2, A2+n2*F, A2, K2); top(Q4, B4+n4*F, B4, K4); top(Q4, Q2, K2, K4)
for end, n, k in ((A2, n2, K2), (B4, n4, K4)):
    d = unit(end-k)
    quad(P(end[0], -1.5, end[1]), P(*(end+n*F)[:1], -1.5, (end+n*F)[1]), P((end+n*F)[0], H, (end+n*F)[1]), P(end[0], H, end[1]), PINK, (d[0], 0, d[1]))

# the dome over the corner: a stone attic, the slate dome with a dormer towards each side, the lantern
c = (Q2+Q4)/2-n3*2.5
lathe(c, [(2.45, H-.1), (2.45, H+1.0), (2.65, H+1.15), (2.65, H+1.35), (2.25, H+1.4)], 16, STONE)
lathe(c, [(2.45, H+1.4), (2.42, H+2.7), (2.18, H+3.7), (1.7, H+4.5), (1.05, H+5.0), (.9, H+5.1)], 16, SLATE)
lathe(c, [(1.2, H+5.05), (1.2, H+5.3), (.9, H+5.4), (.9, H+6.8), (1.15, H+6.95), (1.15, H+7.15)], 8, LEAD)
lathe(c, [(1.0, H+7.15), (.88, H+7.7), (.55, H+8.15), (.12, H+8.4), (.08, H+9.4), (0, H+9.9)], 12, SLATE)
for nd in (n3, n2, n4):
    d = np.array((-nd[1], nd[0]))
    m = c+nd*2.55
    w = wall(m-d*.95, m+d*.95, nd, 0); u = w.L/2
    box(c+nd*2.0, d, H+.9, H+3.6, 1.6, 1.1, STONE)
    w.rect(u-.95, u+.95, H, H+1.3, STONE, .02)
    w.rect(u-.8, u+.8, H+1.3, H+3.6, STONE, .03)
    arch(w, u, H+1.55, H+2.75, .42, GLASS, .06, 8)
    ring(w, u, H+2.75, .42, .6, .09, (LIGHT,), 8)
    for s in (-1, 1): w.slab(u+s*.66-.14, u+s*.66+.14, H+1.3, H+3.6, LIGHT, .16)
    w.slab(u-.95, u+.95, H+3.6, H+3.85, LIGHT, .25)
    flat(w, [(u-.85, H+3.85), (u+.85, H+3.85), (u, H+4.55)], .14, LIGHT)

# pictures: each long front straight on, then the corner as in the photograph
m2 = (Q2+A2+n2*F)/2; m4 = (Q4+B4+n4*F)/2; mc = (Q2+Q4)/2
save('ybl', [((*(mc+unit((-1.0, .15))*27), 19), (*mc, 20)),
             ((*(m2+n2*66), 12), (*m2, 12)),
             ((*(mc+unit((-1.0, .22))*52), 3), (*(mc+np.array((6.0, 0))), 15)),
             ((*(m4+n4*84), 12), (*m4, 12))], tuple(mc))
