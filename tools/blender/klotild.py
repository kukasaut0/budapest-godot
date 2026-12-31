"""The two Klotild palaces (Korb and Giergl, 1902) at the Elisabeth bridge on their mapped outlines: blender -b --factory-startup -P tools/blender/klotild.py [-- preview_folder]
writes klotild_base.npz and the photographed panels; tools/hybrid/klotild_model.py joins them. The narrow east end with its tower wears one straightened photograph
(tools/hybrid/klotild_flat.py, heights from it); the long faces repeat one bay and one gable of it, the north palace is the mirror image. Shop floors modelled, no lettering."""
import json, math, random, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *
import stone
from sheets import wall as W, pane, poly, save_panels

WALL, PALE, BASE = (.36, .31, .25), (.55, .52, .46), (.33, .29, .24)
FRAME, SLATE3, SPIRE = (.13, .17, .15), (.30, .31, .33), (.60, .62, .64)
SHOP, PANE = (.20, .175, .15), (.10, .12, .14)      # the dark stone and the windows of the shop floors
EAVE, TOP = 24.0, 28.0
gresham.WALL, gresham.PALE = WALL, PALE
SW = 15.7                  # width of the photographed end; s from its left corner
TOW = (9.6, 15.7)          # the tower on the photograph
BAYS = (5.35, 9.25)        # the bay that is repeated
LEFT = [(0, 26.2), (.1, 28.0), (.45, 30.0), (.7, 30.1), (.85, 28.5), (1.4, 27.0), (1.55, 26.2)]
GABLE = [(1.8, 26.2), (1.9, 27.0), (3.7, 27.2), (4.1, 27.9), (4.05, 29.0), (4.6, 29.6), (5.3, 29.75), (6.3, 29.5), (6.9, 29.0), (7.3, 28.0), (7.9, 27.5), (9.2, 27.3), (9.45, 26.2)]


def pinnacle(f, u, e, y0, h, r=.34):
    p = f.p(u, e); lathe((float(p[0]), float(p[1])), [(r, y0), (r, y0+h*.35), (r*1.4, y0+h*.4), (r*.5, y0+h*.5), (r*.8, y0+h*.62), (r*.3, y0+h*.7), (.03, y0+h)], 8, PALE)


def octagon(c, y0, y1, r, post, col=PALE):
    """an open stage: eight posts, round arches between them, a ring above"""
    corner = [(c[0]+r*math.cos(TAU*k/8+TAU/16), c[1]+r*math.sin(TAU*k/8+TAU/16)) for k in range(8)]
    spring = y1-r*.55
    for k, q in enumerate(corner):
        lathe(q, [(post*1.3, y0), (post, y0+.5), (post*.9, spring), (post*1.4, spring+.25), (post, y1)], 8, col)
        n = corner[(k+1) % 8]; mid = lambda t, y: P(q[0]+(n[0]-q[0])*t, y, q[1]+(n[1]-q[1])*t)
        for j in range(6):
            a, b = math.pi*j/6, math.pi*(j+1)/6
            beam3(mid(.5-.5*math.cos(a), spring+math.sin(a)*(y1-spring-.2)), mid(.5-.5*math.cos(b), spring+math.sin(b)*(y1-spring-.2)), .28, .28, col)
    lathe(c, [(r+post, y1), (r+post+.45, y1+.25), (r+post+.45, y1+.55), (r*.8, y1+.75)], 8, col, cap=False)
    lathe(c, [(r*.45, y0), (r*.45, y1)], 8, BASE)


def back(g, ring, e, thick, col):
    """the other side and the thickness of a photographed gable"""
    n = (-g.o[0], 0, -g.o[1])
    for t in tessellate_polygon([[Vector((u, h, 0)) for u, h in ring]]): stone.tri(*(g(*ring[i], e-thick) for i in (t[::-1] if isinstance(t, list) else t[::-1])), jit(col, .02))
    cu = sum(u for u, h in ring)/len(ring)
    for (a, b), (c, d) in zip(ring, ring[1:]):
        quad(g(a, b, e), g(c, d, e), g(c, d, e-thick), g(a, b, e-thick), jit(PALE, .03), (g.d[0]*(a-cu), 1, g.d[1]*(a-cu)))


def gable_photo(g, m, width, e):
    """the photographed gable of the end, on a long face, centred at u = m"""
    a, b = 1.55, 9.45; k = width/(b-a); ky = max(k, .8)
    ring = [(m+(s-(a+b)/2)*k, EAVE+(h-EAVE)*ky) for s, h in [(a, EAVE), *GABLE, (b, EAVE)]]
    poly('end', g, ring, lambda u, h: ((u-m)/k+(a+b)/2, EAVE+(h-EAVE)/ky), e)
    back(g, ring, e, .6, WALL)
    for s in (-1, 1): pinnacle(F_(g), g.L-(m+s*width*.52), e-.3, EAVE, 3.2, .26)


def F_(g):
    """the same wall with u from the right, as the helpers of the plain model take it"""
    f = F.__new__(F); f.a = g.a+g.d*g.L; f.d = -g.d; f.o = g.o; f.L = g.L; return f


def ground(f, L):
    """the two-storey shop front and the long iron balcony, modelled"""
    rect(f, 0, L, 0, 8.0, SHOP); slab(f, 0, L, 0, .5, 0, .25, SHOP); slab(f, 0, L, 7.5, 8.0, 0, .55, BASE)
    if L < 2.4: return
    n = max(int(round(L/3.9)), 1); w = L/n
    for i in range(n):
        m, k = w*(i+.5), min(1.0, w/3.9)
        rect(f, m-1.6*k, m+1.6*k, .5, 6.9, FRAME, .05)
        for s in (-.72, .72): rect(f, m+s*k-.62*k, m+s*k+.62*k, 1.0, 3.9, PANE, .1); rect(f, m+s*k-.62*k, m+s*k+.62*k, 4.7, 6.5, PANE, .1)
        slab(f, m-1.7*k, m+1.7*k, 4.15, 4.45, 0, .22, FRAME); slab(f, m-1.7*k, m+1.7*k, 6.9, 7.2, 0, .25, FRAME)
    for i in range(n+1): u = min(max(w*i, .3), L-.3); slab(f, u-.3, u+.3, 0, 7.5, 0, .35, SHOP)
    balcony(f, 0, L, 8.75, 0, .6)


def trim(f, u0, u1):
    slab(f, u0, u1, EAVE-.45, EAVE, 0, .3, BASE); slab(f, u0, u1, EAVE, EAVE+.14, 0, .42, PALE)


def long_face(f, L, skip=0., gables=True):
    """f: the plain model's wall (u from the right); skip: metres at the right end that belong to the tower"""
    if L < .3: return
    ground(f, L); g = W(f.p(L, 0), f.p(0, 0)); end = L-skip
    if end < 2.4: pane('end', g, 0, end, 8.0, EAVE, 0, end, 8.0, EAVE, .02)
    else:
        n = max(int(round(end/3.9)), 1); w = end/n
        for i in range(n): pane('end', g, w*i, w*(i+1), 8.0, EAVE, *BAYS, 8.0, EAVE, .02)
        trim(f, skip, L)
        if gables and L > 12:
            for i in range(n):
                m = w*(i+.5)
                if i % 3 == 1: gable_photo(g, m, 5.6, .3)
                else: pinnacle(f, L-w*i, -.1, EAVE, 2.4, .24)
    if skip:
        k = skip/(TOW[1]-TOW[0]); pane('end', g, end, L, 8.0, 32.0, TOW[0], TOW[1], 8.0, 32.0, .03)


def end_face(f, L, mirrored):
    """the photographed east end; returns where the tower stands: its wall, the middle along it and its width"""
    ground(f, L); g = W(f.p(L, 0), f.p(0, 0)); k = L/SW
    U = lambda s: L-s*k if mirrored else s*k
    profile = [*LEFT, *GABLE, (TOW[0], 26.2), (TOW[0], 32.0), (TOW[1], 32.0)]
    ring = [(U(s), h) for s, h in [(0, 8.0), *profile, (TOW[1], 8.0)]]
    poly('end', g, ring, lambda u, h: (((L-u) if mirrored else u)/k, h), .25)
    back(g, [(U(s), h) for s, h in [(0, EAVE), *LEFT, *GABLE, (TOW[0], 26.2), (TOW[0], EAVE)]], .25, .7, WALL)
    trim(f, 0, L)
    return g, U((TOW[0]+TOW[1])/2), (TOW[1]-TOW[0])*k


def tower(g, m, width):
    half = width/2; c3 = g(m, 0, .25-half); c = (c3[0], c3[2])
    o = np.array(g.o); d = np.array(g.d)
    for n, out in enumerate((o, d, -o, -d)):
        right = np.array((out[1], -out[0])); mid = np.array(c)+out*half
        q = W(mid-right*half, mid+right*half)
        if n: pane('end', q, 0, q.L, EAVE, 32.0, *TOW, EAVE, 32.0, 0)
        slab(F_(q), -.2, q.L+.2, 31.7, 32.2, -.2, .45, PALE)
        for x in (.2, q.L-.2): pinnacle(F_(q), x, -.1, 32.2, 4.8, .42)
        slab(F_(q), .4, q.L-.4, 33.15, 33.3, -.1, .1, PALE)
        for x in np.arange(.6, q.L-.5, .45): slab(F_(q), x, x+.18, 32.2, 33.15, -.08, .08, PALE)
    lathe(c, [(half*.92, 32.0), (half*.92, 32.3)], 8, PALE)
    octagon(c, 32.3, 37.0, half*.72, .32)
    for k in range(8):
        a = TAU*k/8+TAU/16; q = (c[0]+half*.82*math.cos(a), c[1]+half*.82*math.sin(a))
        lathe(q, [(.25, 37.5), (.25, 38.6), (.4, 38.8), (.04, 40.4)], 6, PALE)
    octagon(c, 37.7, 40.6, half*.48, .24)
    lathe(c, [(2.0, 41.3), (2.05, 41.8), (1.7, 42.5), (1.0, 43.2), (.6, 43.6), (.95, 44.3), (.85, 44.8), (.3, 45.2), (.14, 45.8), (.04, 46.8)], 8, PALE)


def make(ring, toward, courts=()):
    """toward = which way the face to the road looks (+1 south, -1 north)"""
    ring = straighten(ring)
    faces = [F(ring[i], ring[(i+1) % len(ring)], ring) for i in range(len(ring))]
    end = max((f for f in faces if f.o[0] > .8), key=lambda f: f.L)
    mirrored = toward > 0      # the north palace has its tower on the left of the end
    corner = end.p(end.L if toward > 0 else 0, 0)
    ends = [end.p(0, 0), end.p(end.L, 0)]; corner = max(ends, key=lambda p: p[1]*toward)      # the end's corner on the road side
    road = None; width = (TOW[1]-TOW[0])*end.L/SW
    for f in faces:
        if f is end: continue
        at = [np.linalg.norm(f.p(u, 0)-corner) for u in (0, f.L)]
        if min(at) < .3: road = f
    for f in faces:
        if f is end: continue
        if f is road:
            # the tower's side is at the end of the road face that touches the corner
            h = F.__new__(F); h.a, h.d, h.o, h.L = f.a, f.d, f.o, f.L
            at_right = np.linalg.norm(f.p(0, 0)-corner) < .3      # u = 0 is the right end seen from outside
            if at_right: long_face(h, h.L, width)
            else: long_face(h, h.L, 0); g = W(f.p(f.L, 0), f.p(0, 0)); pane('end', g, 0, width, 8.0, 32.0, TOW[1], TOW[0], 8.0, 32.0, .06)
        else: long_face(f, f.L, 0, f.L > 12)
    assert road is not None
    tower(*end_face(end, end.L, mirrored))
    top = inset(ring, 4.5)
    for i in range(len(ring)):
        j = (i+1) % len(ring); g = faces[i]
        quad(P(ring[i][0], EAVE+.1, ring[i][1]), P(ring[j][0], EAVE+.1, ring[j][1]), P(top[j][0], TOP, top[j][1]), P(top[i][0], TOP, top[i][1]), jit(SLATE3, .03), (g.o[0], .9, g.o[1]))
    for c in courts:      # plain courtyard walls, open to the sky
        for i, a in enumerate(c):
            f = F(a, c[(i+1) % len(c)], c); f.o = -f.o      # faces into the yard
            rect(f, 0, f.L, 0, TOP, WALL)
            for y in np.arange(8.6, 22.0, 4.2):
                for u in np.arange(1.2, f.L-.8, 2.6): rect(f, u-.55, u+.55, y, y+2.4, GLASS, .05)
    roof([top, *courts], TOP, SLATE3)
    for t in (.12, .5, .86):      # the pointed slate roofs
        p = road.p(road.L*t, -3.2); c = (float(p[0]), float(p[1]))
        lathe(c, [(2.6, 25.5), (2.0, 28.0), (.9, 31.0), (.25, 33.5), (.05, 35.0)], 4, SPIRE)


if __name__ == '__main__':
    random.seed(24324019)
    E = json.load(open(MAP))['elements']
    for ident, kind, toward in ((24324019, 'way', 1), (14580, 'relation', -1)):
        e = next(e for e in E if e['id'] == ident and e['type'] == kind)
        g = e.get('geometry') or [q for m in e['members'] if m['role'] == 'outer' for q in m['geometry']]
        xz = lambda g: [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in g][:-1]
        make(xz(g), toward, [xz(m['geometry']) for m in e.get('members', []) if m['role'] == 'inner'])
    save_panels('klotild'); save('klotild_base', [((-200, 535, 25), (-90, 545, 22)), ((-135, 560, 3), (-112, 545, 16)), ((-60, 640, 80), (-85, 540, 15))], (-85, 540))
