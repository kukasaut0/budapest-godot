"""The Buda Palace (the Royal Palace building) from a straightened photograph: python tools/hybrid/palace_model.py -> tools/budapest/models/palace.npz
Places are (s, e, h): s north along the river front, e uphill (the front faces -e), h city height; the origin lies under the dome.
Outline: the mapped building. Heights, bays and roofs: measured on the drawings of "hybrid.py measure". Hidden fronts repeat the clean south ones."""
import math, sys
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
sys.path.append(str(Path(__file__).resolve().parent))
import atlas
from sheet_kit import *

Q = atlas.config('palace'); M = Model(atlas.Frame(Q['frame']), Q['sheets'])
G = 38.0
SLATE, COPPER, STONE_ = (.24, .21, .19), (.40, .55, .47), (.66, .59, .47)
FOOT, COURSE = (.55, .49, .39), (.45, .40, .32)
TOP = dict(wing=55.4, pav=57.6, link=57.6, ris=57.6)      # under these the photo shows trees and terraces: the foot is built


def K(name): return M.names.index(name)


def band(a, b, name, u0, u1, y0, y1, out):
    """a cornice or gallery standing proud of its wall"""
    a, b = np.array(a, float), np.array(b, float); n = M.outward(a, b); d = (b-a)/np.hypot(*(b-a)); a, b = a-d*out, b+d*out
    M.panel(name, a, b, u0, u1, y0, y1, out, holes=False); A, B = a+n*out, b+n*out
    M.quad((*A, y1), (*B, y1), (*b, y1), (*a, y1), STONE_, PLAIN); M.quad((*a, y0), (*b, y0), (*B, y0), (*A, y0), SHADE, PLAIN)


def balusters(a, b, y, h=1.3, pier=4.5):
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); d = (b-a)/L
    M.bar((*a, y+h), (*b, y+h), .28, STONE_); n = max(int(L/.55), 1)
    for i in range(n): p = a+d*(i+.5)*L/n; M.box(p, d, y, y+h, .2, .2, STONE_, PLAIN, top=False)
    m = max(round(L/pier), 1)
    for i in range(m+1): p = a+d*i*L/m; M.box(p, d, y, y+h+.35, .6, .6, STONE_, PLAIN)


def foot(a, b, top):
    """the ashlar substructure: courses, battered piers, a row of small arched windows"""
    a, b = np.array(a, float), np.array(b, float); n = M.outward(a, b); L = np.hypot(*(b-a)); d = (b-a)/L
    at = lambda x, o, y: (*(a+d*x+n*o), y)
    M.quad(at(0, 0, G), at(L, 0, G), at(L, 0, top), at(0, 0, top), FOOT, PLAIN)
    for y in np.arange(top-10.0, G, -1.25): M.quad(at(0, .02, y), at(L, .02, y), at(L, .02, y+.09), at(0, .02, y+.09), COURSE, PLAIN)
    for y, t, o in ((top-.55, .55, .45), (top-10.2, .5, .35)):
        M.box(a+d*L/2+n*o/2, d, y, y+t, L+o, o, STONE_, PLAIN)
    if L < 4: return
    m = max(round(L/9.2), 1); w = L/m
    for i in range(m+1):
        x = w*i; lo, hi = max(x-.8, 0), min(x+.8, L)
        M.quad(at(lo, 1.5, G), at(hi, 1.5, G), at(hi, .25, top-10.2), at(lo, .25, top-10.2), FOOT, PLAIN)
        for y in (lo, hi): M.tri((at(y, 0, G), at(y, 1.5, G), at(y, .25, top-10.2)), COURSE, PLAIN); M.tri((at(y, 0, G), at(y, .25, top-10.2), at(y, 0, top-10.2)), COURSE, PLAIN)
    for i in range(2*m):
        x = (i+.5)*w/2
        for y0, y1, r in ((top-4.6, top-2.6, .62), (top-8.2, top-7.0, .42)):
            arc = [(x-r*math.cos(t), y1+r*math.sin(t)) for t in np.linspace(0, math.pi, 7)]
            M.quad(at(x-r, .04, y0), at(x+r, .04, y0), at(x+r, .04, y1), at(x-r, .04, y1), DARK, PLAIN)
            for p, q in zip(arc, arc[1:]): M.tri((at(x, .04, y1), at(q[0], .04, q[1]), at(p[0], .04, p[1])), DARK, PLAIN)
            M.box(a+d*x+n*.16, d, y0-.25, y0, 2*r+.5, .32, STONE_, PLAIN)


def slab(a, b, y0, y1, out):
    a, b = np.array(a, float), np.array(b, float); n = M.outward(a, b); L = np.hypot(*(b-a)); d = (b-a)/L
    M.box((a+b)/2+n*out/2, d, y0, y1, L+out, out, STONE_, PLAIN)


def front(a, b, name, u0, u1, eave, rail=True, holes=True, strings=()):
    """one stretch of wall showing u0..u1 of a drawing"""
    foot(a, b, TOP[name]); M.panel(name, a, b, u0, u1, TOP[name], eave, holes=holes)
    for y0, y1, out in ((eave-.9, eave, .55),)+tuple(strings): band(a, b, name, u0, u1, y0, y1, out)
    if rail: balusters(a, b, eave)


def tiled(a, b, name, u0, u1, eave, **o):
    """a long hidden wall: the same piece of drawing again and again"""
    a, b = np.array(a, float), np.array(b, float); n = max(round(np.hypot(*(b-a))/abs(u1-u0)), 1)
    for i in range(n): front(a+(b-a)*i/n, a+(b-a)*(i+1)/n, name, u0, u1, eave, **o)


def sides(s0, s1, e0, e1, eave, name, u0, u1, which='fbrl', **o):
    w = dict(f=((s0, e0), (s1, e0)), b=((s1, e1), (s0, e1)), r=((s1, e0), (s1, e1)), l=((s0, e1), (s0, e0)))
    for q in which: tiled(*w[q], name, u0, u1, eave, **o)


def hip(s0, s1, e0, e1, y0, y1, ins, col, kind=PLAIN, top=True, ie=None):
    ie = ins if ie is None else ie
    A = [(s0, e0), (s1, e0), (s1, e1), (s0, e1)]; B = [(s0+ins, e0+ie), (s1-ins, e0+ie), (s1-ins, e1-ie), (s0+ins, e1-ie)]
    for q in range(4):
        r = (q+1) % 4; M.quad((*A[q], y0), (*A[r], y0), (*B[r], y1), (*B[q], y1), col, kind); M.bar((*A[q], y0), (*B[q], y1), .3, COPPER)
    if top: M.quad(*[(*b, y1) for b in B], col, kind)


def finial(s, e, y, h=2.2):
    M.lathe((s, e), [(.3, y), (.1, y+h*.4), (.34, y+h*.55), (.05, y+h*.7), (.04, y+h)], 6, COPPER, PLAIN)


WING = ((56.6, 57.4, .3),)
PAV = ((57.1, 57.9, .45), (68.3, 69.2, .5))

# ------------------------------------------------------------ the wings at both ends: the south drawing, mirrored for the north
for k in (1, -1):      # -1 south as photographed, 1 north
    def w(u0, u1, a, b, eave=69.2, **o):
        if k < 0: front(a, b, 'wing', u0, u1, eave, **o)
        else: front((-b[0], b[1]), (-a[0], a[1]), 'wing', u1, u0, eave, **o)
    w(-159.4, -145.4, (-159.4, -5.2), (-145.4, -5.2), 69.4, strings=WING)
    w(-145.4, -97.5, (-145.4, -3.8), (-97.5, -3.8), rail=False, strings=WING)
    w(-145.4, -143.5, (-145.4, -5.2), (-145.4, -3.8), rail=False, holes=False)
    w(-149.3, -137.8, (-159.4, 8.0), (-159.4, -5.2), 69.4, strings=WING)
    # the dark roof of the wing, the copper cap of its end pavilion
    s0, s1 = sorted((-145.4*-k, -97.5*-k)); M.gabled((s0, 3.0), (s1, 3.0), 7.2, 69.2, 73.0, SLATE)
    s0, s1 = sorted((-158.9*-k, -145.6*-k)); hip(s0, s1, -4.7, 8.0, 69.4, 73.6, 1.6, SLATE, ROOF, top=False); hip(s0+1.6, s1-1.6, -3.1, 6.4, 73.6, 75.2, 3.6, COPPER, ie=3.0)
    c = (s0+s1)/2; finial(c, 1.6, 75.2); M.box((c, -4.0), (1, 0), 70.8, 72.6, 1.6, 1.2, STONE_, PLAIN); M.quad((c-.5, -4.62, 71.1), (c+.5, -4.62, 71.1), (c+.5, -4.62, 72.3), (c-.5, -4.62, 72.3), DARK, PLAIN)
tiled((159.4, 8.0), (159.4, 45.5), 'wing', -143.5, -112.6, 69.2, strings=WING)
tiled((-159.4, 45.5), (-159.4, 8.0), 'wing', -143.5, -112.6, 69.2, strings=WING)
sides(-155, -121, 8.0, 45.5, 69.2, 'wing', -143.5, -112.6, 'b', strings=WING)
hip(-159, -121, 8, 45.5, 69.2, 72.6, 4.5, SLATE, ROOF)
# its glass roof (the map shows the ground plan closed here)
PANE, FRAME = (.30, .40, .44), (.24, .27, .28)
hip(117.5, 146, 9, 33.5, 69.3, 72.3, 6.0, PANE, GLASS)
for s in np.arange(123.5, 141, 2.6): M.bar((s, 9, 69.4), (s, 15, 72.4), .14, FRAME); M.bar((s, 15, 72.4), (s, 27.5, 72.4), .14, FRAME); M.bar((s, 27.5, 72.4), (s, 33.5, 69.4), .14, FRAME)
for e in (15, 19.2, 23.3, 27.5): M.bar((123.5, e, 72.4), (140, e, 72.4), .14, FRAME)
# the block at the south end
for a, b in (((-182, 23), (-182, 4)), ((-182, 4), (-159.4, 4)), ((-159.4, 23), (-182, 23))): front(a, b, 'wing', -143.5, -143.5+math.dist(a, b), 69.2, strings=WING)
hip(-182, -159.4, 4, 23, 69.2, 73.2, 4.5, SLATE, ROOF)
# the north court
sides(104.5, 159.4, 33.5, 45.5, 69.2, 'wing', -143.5, -112.6, 'fb', strings=WING)
sides(146, 159.4, 9.0, 33.5, 69.2, 'wing', -143.5, -112.6, 'l', strings=WING)
sides(104.5, 117.5, 9.0, 33.5, 69.2, 'wing', -143.5, -112.6, 'r', strings=WING)
sides(95, 104.5, 9.0, 33.5, 69.2, 'wing', -143.5, -135.9, 'l', strings=WING)
hip(146, 159, 8, 45.5, 69.2, 72.4, 4.5, SLATE, ROOF); hip(104.5, 117.5, 9, 45.5, 69.2, 72.4, 4.5, SLATE, ROOF); hip(117.5, 146, 33.5, 45.5, 69.2, 72.4, 4.5, SLATE, ROOF)

# ------------------------------------------------------------ the two big pavilions
for s0, shift in ((-97.5, 0.0), (35.0, 132.5)):
    s1 = s0+62.5; u0, u1 = s0-shift, s1-shift; e0, e1 = -24.5, 10.5
    front((s0, e0), (s1, e0), 'pav', u0, u1, 74.8, strings=PAV)
    tiled((s1, e0), (s1, e1), 'pav', -54.4, -36.6, 74.8, strings=PAV)
    tiled((s0, e1), (s0, e0), 'pav', -95.9, -78.0, 74.8, strings=PAV)
    tiled((s1, e1), (s0, e1), 'pav', -54.4, -36.6, 74.8, strings=PAV)
    # colonnade: six columns before the arcade's floor, a balcony on them
    c0, c1 = -79.2+shift, -53.8+shift
    band((c0-1.2, e0), (c1+1.2, e0), 'pav', c0-1.2-shift, c1+1.2-shift, 68.1, 69.6, 2.3); balusters((c0-1.2, e0-2.2), (c1+1.2, e0-2.2), 69.6, 1.1)
    slab((c0-1.2, e0), (c1+1.2, e0), 56.6, 57.9, 2.3)
    for s in np.linspace(c0, c1, 6):
        M.lathe((s, e0-1.6), [(.8, 57.9), (.8, 58.4), (.62, 58.6), (.52, 67.2), (.82, 67.8), (.82, 68.1)], 10, (.78, .71, .58), PLAIN)
        M.box((s, e0-1.6), (1, 0), G, 56.6, 1.5, 1.5, FOOT, PLAIN)
    # roof: slate with dormers, a low copper top
    for a, b, i, ie, y0, y1, col, sh in ((0.6, 0.6, 3.0, 2.6, 76.0, 79.8, SLATE, 'pavroof'), (3.6, 3.2, 6.5, 6.0, 79.8, 82.0, COPPER, None)):
        A = [(s0+a, e0+b), (s1-a, e0+b), (s1-a, e1-b), (s0+a, e1-b)]; B = [(s0+a+i*(1 if sh else 1), e0+b+ie), (s1-a-i, e0+b+ie), (s1-a-i, e1-b-ie), (s0+a+i, e1-b-ie)]
        for q in range(4):
            r = (q+1) % 4; pts = ((*A[q], y0), (*A[r], y0), (*B[r], y1), (*B[q], y1))
            if sh and q in (0, 2): M.quad(*pts, COPPER, K(sh), [(p[0]-shift if q == 0 else s0+s1-p[0]-shift, p[2]) for p in pts])
            else: M.quad(*pts, col, PLAIN)
            M.bar(pts[0], pts[3], .35, COPPER)
        if not sh: M.quad(*[(*p, y1) for p in B], COPPER, PLAIN)
    M.quad(*[(*p, 76.0) for p in ((s0, e0), (s1, e0), (s1, e1), (s0, e1))], (.3, .3, .29), PLAIN)
    for i in range(11):
        s = s0+8.3+i*4.6; uv = lambda x, y: (x-shift, y)
        M.quad((s-.95, e0+.9, 76.4), (s+.95, e0+.9, 76.4), (s+.95, e0+.9, 78.9), (s-.95, e0+.9, 78.9), COPPER, K('pavroof'), [uv(s-.95, 76.4), uv(s+.95, 76.4), uv(s+.95, 78.9), uv(s-.95, 78.9)])
        for x in (s-.95, s+.95): M.quad((x, e0+.9, 76.4), (x, e0+2.4, 76.4), (x, e0+2.4, 78.9), (x, e0+.9, 78.9), COPPER, PLAIN)
        M.gabled((s, e0+.8), (s, e0+2.8), 1.15, 78.9, 79.6, COPPER)
    for s in (s0+9.5, s1-9.5): finial(s, -7.0, 82.0, 2.6)

# ------------------------------------------------------------ the recessed links, their colonnades
for s0, s1, u0, u1, e0 in ((-35.0, -11.5, -35.0, -11.5, -9.8), (11.5, 35.0, -11.5, -35.0, -9.8)):
    front((s0, e0), (s1, e0), 'link', u0, u1, 74.4, holes=False, strings=((68.0, 69.2, .5),))
    band((s0, e0), (s1, e0), 'link', u0, u1, 67.0, 68.4, 2.4); balusters((s0, e0-2.3), (s1, e0-2.3), 69.2, 1.0)
    slab((s0, e0), (s1, e0), 56.4, 57.6, 2.4)
    for i in range(5):
        s = math.copysign(15.1+i*4.22, s0)
        M.lathe((s, e0-1.75), [(.55, 57.6), (.55, 58.0), (.44, 58.2), (.37, 66.2), (.6, 66.8), (.6, 67.0)], 10, (.78, .71, .58), PLAIN)
    front((s1, 10.5), (s0, 10.5), 'link', -30.0, -13.0, 74.4, holes=False)
    M.quad((s0, e0, 74.4), (s1, e0, 74.4), (s1, 10.5, 74.4), (s0, 10.5, 74.4), (.3, .3, .29), PLAIN)

# ------------------------------------------------------------ the middle front under the dome: portico with its gable
e0 = -14.3
front((-11.5, e0), (11.5, e0), 'ris', -11.5, 11.5, 74.8, holes=False)
for s in (-11.5, 11.5):
    a, b = ((s, 10.5), (s, e0)) if s < 0 else ((s, e0), (s, 10.5))
    tiled(a, b, 'ris', 8.0, 11.5, 74.8, holes=False)
band((-9.6, e0), (9.8, e0), 'ris', -9.6, 9.8, 67.4, 69.3, 2.4); slab((-9.6, e0), (9.8, e0), 56.4, 57.6, 2.4)
for s in (-8.3, -6.3, -1.9, 2.6, 7.0, 9.0):
    M.lathe((s, e0-1.8), [(.6, 57.6), (.6, 58.0), (.48, 58.2), (.4, 66.4), (.65, 67.1), (.65, 67.4)], 10, (.80, .73, .60), PLAIN)
ep = e0-2.35
M.tri(((-9.9, ep, 69.3), (10.1, ep, 69.3), (.1, ep, 73.6)), LIGHT, K('ris'), ((-9.9, 69.3), (10.1, 69.3), (.1, 73.6)))
for a, b in (((-10.2, 69.4), (.1, 73.85)), ((.1, 73.85), (10.4, 69.4))):
    M.bar((a[0], ep-.1, a[1]), (b[0], ep-.1, b[1]), .45, STONE_); M.quad((a[0], ep, a[1]), (b[0], ep, b[1]), (b[0], e0, b[1]), (a[0], e0, a[1]), STONE_, PLAIN)
M.quad((-11.5, e0, 74.8), (11.5, e0, 74.8), (11.5, 10.5, 74.8), (-11.5, 10.5, 74.8), (.3, .3, .29), PLAIN)

# ------------------------------------------------------------ the dome
cs, ce = -.55, 0.0; D = ('dome', -.55)
M.box((cs, ce), (1, 0), 74.0, 76.2, 23.2, 23.2, (.72, .66, .54), PLAIN)
for a, b in (((-12.2, -11.6), (11.1, -11.6)), ((11.1, -11.6), (11.1, 11.6)), ((11.1, 11.6), (-12.2, 11.6)), ((-12.2, 11.6), (-12.2, -11.6))):
    M.panel('dome', a, b, -12.2, 11.1, 74.0, 76.2, .02)
M.lathe((cs, ce), [(10.7, 76.2), (10.7, 77.0), (10.0, 77.3), (10.0, 78.4), (9.3, 78.4), (8.75, 79.0), (8.75, 87.6), (9.8, 88.0), (9.8, 88.9), (9.0, 89.0), (8.75, 89.4), (8.75, 91.0), (9.2, 91.2), (9.2, 91.7)], 24, sheet=D)
for i in range(16):
    a = math.pi/4*(i//2+.5)+(.12 if i % 2 else -.12); d = (-math.sin(a), math.cos(a))     # eight pairs
    p = (cs+9.25*math.cos(a), ce+9.25*math.sin(a))
    M.lathe(p, [(.5, 78.4), (.5, 79.0), (.36, 79.2), (.31, 86.8), (.55, 87.5), (.55, 87.8)], 8, (.82, .76, .64), PLAIN)
    M.box((cs+9.45*math.cos(a), ce+9.45*math.sin(a)), d, 87.8, 89.0, 1.3, 1.3, (.78, .72, .6), PLAIN)
DOME = [(8.85, 91.7), (8.8, 94.0), (8.45, 96.4), (7.8, 98.4), (6.8, 100.2), (5.4, 101.8), (3.8, 103.0), (2.2, 103.7), (1.2, 104.0)]
M.lathe((cs, ce), DOME, 32, sheet=D)
for i in range(16):
    a = 2*math.pi*(i+.5)/16
    for (r0, h0), (r1, h1) in zip(DOME, DOME[1:]):
        M.bar((cs+(r0+.05)*math.cos(a), ce+(r0+.05)*math.sin(a), h0), (cs+(r1+.05)*math.cos(a), ce+(r1+.05)*math.sin(a), h1), .24, (.36, .50, .43))
M.lathe((cs, ce), [(1.2, 104.0), (1.9, 104.4), (2.0, 105.4), (1.5, 105.6), (1.9, 106.2), (.6, 106.6), (.25, 107.2), (.2, 109.5), (.08, 112.5)], 16, (.33, .46, .39), PLAIN)
for i in range(12): a = i*math.pi/6; M.spire((cs+1.75*math.cos(a), ce+1.75*math.sin(a)), 105.9, .28, 1.1)

# ------------------------------------------------------------ the back: the ranges around the great courtyard, the library wing
def walls(P, eave):
    """the pavilion drawing all round a ring of corners, counterclockwise: looks outwards, and into a courtyard"""
    for a, b in zip(P, P[1:]+P[:1]):
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        if L < 12: front(a, b, 'pav', -54.4, -54.4+L, eave, strings=PAV)
        else: tiled(a, b, 'pav', -54.4, -36.6, eave, strings=PAV)


def mansard(P, y0, y1, ins):
    """one roof over a ring of square corners: slopes from every side, lead flat on top"""
    n = len(P); d = [np.subtract(P[(i+1) % n], P[i])/math.dist(P[i], P[(i+1) % n]) for i in range(n)]
    inward = [np.array((-v[1], v[0])) for v in d]
    B = [tuple(np.add(P[i], (inward[i-1]+inward[i])*ins)) for i in range(n)]
    for i in range(n):
        j = (i+1) % n
        M.quad((*P[i], y0), (*P[j], y0), (*B[j], y1), (*B[i], y1), SLATE, ROOF); M.bar((*P[i], y0), (*B[i], y1), .3, COPPER)
    for t in shapely.constrained_delaunay_triangles(Polygon(B)).geoms:
        M.tri([(*q, y1) for q in orient(t).exterior.coords[:3]], SLATE, ROOF)


def rect(s0, s1, e0, e1): return [(s0, e0), (s1, e0), (s1, e1), (s0, e1)]


# the courtyard (mapped): s -106..-24, e 10.5..75, with a step in its far side
for P, eave in ((rect(-121, -106, 10.5, 45.5), 73), (rect(-24, 24, 10.5, 44), 73),
                ([(-121, 45.5), (-106, 45.5), (-106, 75), (-82, 75), (-82, 69), (-46, 69), (-46, 74), (-24, 74), (-24, 45.5),
                  (-9, 45.5), (-9, 121), (-49, 121), (-49, 124), (-80, 124), (-80, 121), (-121, 121)], 76)):
    walls(P, eave); mansard(P, eave, eave+4.5, 4.5)
front((-97.5, 10.5), (-106, 10.5), 'pav', -54.4, -45.9, 73, strings=PAV)
walls(rect(-80, -49, 105.5, 124), 79); mansard(rect(-80, -49, 105.5, 124), 79, 83.5, 4.5)
M.save(atlas.ROOT/'tools/budapest/models/palace.npz')
