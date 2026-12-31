"""Gellért-hegy: Citadella, Liberty Statue, St Gellért's monument, the cave church's rock and the Gellért Baths. Called by build_data.py, in the inner city only:
level() shapes the ground, prepare() completes the map's tags before the buildings are made, build() adds what outlines cannot give.
Mapped: the Citadella's walls with their two openings, the exhibition bastion and its pool, both statues beside the Liberty Statue, the monument's colonnade
(6 m high) and basins, cliffs, retaining walls, the baths' outline. Published (hu.wikipedia.org): the walls 12-16 m high and 4 m thick, the Liberty Statue 14 m,
40 m with its pedestal, a large cross on the pedestal, torch bearer on the left and dragon slayer on the right, St Gellért 7 m in bronze with a raised cross,
about 40 m above the river, a semicircular hall behind him and a waterfall below, a cross on the rock over the cave church.
From the number of steps in the map (15.5 cm each): the court lies 8.3 m above the statue's terrace, St Gellért's terrace about 14 m above the road.
From photographs (looked at only): the tapering square pedestal, two rows of framed gun ports, the pylons at both ends of St Gellért's hall and the arched
grotto under it, the monastery's battlements and round tower with a pointed roof, the great arch of the cave church, two green copper bell roofs on the baths' river front, a steep tiled roof with a green lantern between them, and the ribbed
stone dome over the round entrance in Kelenhegyi út. Guessed: the size and number of all these, all figures (without likeness), rock shapes, colours."""
from pathlib import Path
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
FORT, BATHS, HALL, CLOISTER = 20421437, 46769968, 722158598, 463920374
ANNEX = 1497471344      # the low house against the fort
SOUTH, NORTH, FLANKS = 1497471356, 1497471357, (1498073285, 1498073286)
LIME, CAP, DARK, BRONZE, VERDE, ROCK, TILE = (.76, .72, .63), (.50, .30, .26), (.05, .055, .06), (.25, .30, .26), (.36, .58, .49), (.55, .52, .46), (.42, .22, .17)
COURT, TERRACE, MONK, TOP, LOWTOP = 131.8, 123.5, 36., 143., 138.5
STATUE, FACE = np.array((-525., 1197.3)), np.array((.92, .39))      # between its two side figures, square to the wall behind it
SAINT, VIEW = np.array((-715.3, 881.)), np.array((.83, -.557))      # looks out of the hall's open side
PLAIN = {FORT, HALL, BATHS, CLOISTER}      # monuments.py leaves the fronts of these alone
_c, _bare = {}, []


def way(g, i):
    if not _c:
        for f in ('f', 'u'):
            p = g['SRC'].parent/'city'/'osm'/f'{f}.json'
            for e in json.loads(p.read_text())['elements']:
                if e['type'] == 'way' and e.get('geometry') and (e['id'] in (SOUTH, NORTH, *FLANKS) or e['tags'].get('natural') in ('cliff', 'bare_rock') and 47.4825 < e['geometry'][0]['lat'] < 47.4895 and 19.0395 < e['geometry'][0]['lon'] < 19.0535):
                    q = [g['proj'](q['lat'], q['lon']) for q in e['geometry']]
                    if e['tags'].get('natural') == 'bare_rock': _bare.append(Polygon(q).buffer(0))
                    else: _c[e['id']] = q
    return _c.get(i)
def fort(g): return Polygon([*way(g, SOUTH), *way(g, NORTH)]).buffer(0)
def local(t, s, c=STATUE, d=FACE): return c+d*t+np.array((-d[1], d[0]))*s
def deck(): return Polygon([local(t, s) for t, s in ((-3, -13), (30, -13), (37, -8), (39, 0), (37, 8), (30, 13), (-3, 13))])


def clear(g): return shapely.union_all([deck().buffer(2), *[LineString(way(g, i)).buffer(5) for i in (SOUTH, NORTH)], Point(SAINT).buffer(18), Polygon([tuple(local(t, s)) for t, s in ((25, -16), (75, -24), (75, 24), (25, 16))]), Polygon([tuple(local(t, s, SAINT, VIEW)) for t, s in ((0, -7), (32, -7), (32, 7), (0, 7))]), LineString(((-222, 1412), (-190, 1422))).buffer(8, cap_style='flat')])      # no trees here


HILLROAD = [(-183, 1446), (-200, 1453), (-230, 1465), (-273, 1479), (-321, 1494)]


def forecourt():      # the street and the ground before the baths: grading must not raise it again
    return shapely.union_all([LineString(HILLROAD).buffer(6), Point(-215, 1488).buffer(20), Point(-193, 1468).buffer(20), Point(-181, 1474).buffer(13)])


def level(g):
    """the ground grid (12.5 m) under the fort, the statue's terrace and the monument"""
    h, P = g['hgt'], g['P2']; x = shapely.get_x(P)
    # Kelenhegyi út along the baths' north front: 12.6 m at the gate, measured on two photographs; the coarse heights ran the hill's foot through the house
    b = shapely.distance(forecourt(), P); y = np.interp(x, [-346, -321, -273, -252, -240, -218, -200, -183, -174, -164], [33.3, 28.5, 19., 15., 13.6, 12.7, 12.3, 12., 10.5, 8.3]); m = b < 45; h[m] = np.minimum(h[m], y[m]+.5*b[m])
    W = fort(g); d = shapely.distance(W, P); D = deck(); e = shapely.distance(D, P)
    drive = shapely.union_all([LineString(g['ln'](q['geometry'])) for q in g['load']('r') if q['type'] == 'way' and q.get('geometry') and q['tags'].get('highway') in ('primary', 'secondary', 'tertiary', 'residential', 'living_street', 'unclassified', 'primary_link', 'secondary_link')]); free = np.zeros(h.shape, bool); m = (d < 90) | (shapely.distance(Point(SAINT), P) < 60); free[m] = shapely.distance(drive, P[m]) > 19
    m = (d > 0) & (d < 17) & (x < -545); h[m] = np.minimum(h[m], 130.)
    m = (d == 0) & (x < -566); h[m] = np.clip(h[m], COURT, 136.); m = (d == 0) & (x >= -566); h[m] = TERRACE+(COURT-TERRACE)*np.clip((-537-x[m])/25, 0, 1)
    t = (x-STATUE[0])*FACE[0]+(shapely.get_y(P)-STATUE[1])*FACE[1]; s = -(x-STATUE[0])*FACE[1]+(shapely.get_y(P)-STATUE[1])*FACE[0]
    m = (e > 7) & (e < 70) & (t > 20) & (np.abs(s) < 30) & free; f = TERRACE-1-.35*np.minimum(e-7, 16)-1.*np.maximum(e-23, 0); h[m] = np.maximum(h[m], f[m]); h[(e <= 7) & (d > 0)] = TERRACE-.1
    r = shapely.distance(Point(SAINT), P); b = (x-SAINT[0])*VIEW[0]+(shapely.get_y(P)-SAINT[1])*VIEW[1]; h[(r < 26) & (b < -4) & free] = np.maximum(h[(r < 26) & (b < -4) & free], 40.); h[(r < 14.5) & (b < 1) & free] = MONK; m = (b >= 1) & (r < 34) & free; h[m] = np.minimum(h[m], np.clip(30-b*.35, 21, 30)[m])      # the terrace itself is a block of its own


def annex(final):      # an ordinary building, so core and blocks both need its colour
    for it in final:
        if it['id'] == ANNEX: it['t'] = {**it['t'], 'building:colour': '#c9c0aa', 'roof:colour': '#8d8a83', 'roof:shape': 'flat'}


def prepare(final):
    for it in final:
        if it['id'] == FORT: it['t'] = {'building:colour': '#c9c0aa', 'roof:colour': '#b9b2a2', 'roof:shape': 'flat', 'height': '13.7', 'building:material': 'stone', **it['t']}
        elif it['id'] == HALL: it['t'] = {**it['t'], 'height': '6', 'min_height': '4.7', 'building:colour': '#cfc6b1', 'roof:colour': '#b9b2a2', 'roof:shape': 'flat'}
        elif it['id'] == BATHS: it['t'] = {'building:colour': '#bfb39b', 'roof:colour': '#7a4335', 'height': '26', **it['t']}
        elif it['id'] == CLOISTER: it['t'] = {'building:colour': '#8f887b', 'roof:colour': '#77716a', 'roof:shape': 'flat', 'height': '13', 'building:material': 'stone', 'start_date': '1934', **it['t']}


def build(g):
    beam, drum, dome, ground, sink, cdt = (g[k] for k in ('beam', 'drum', 'dome', 'ground', 'props', 'cdt')); n0 = len(sink.v); at = {}
    for k, r in zip(g['kept'], g['rec']): at.setdefault(k['id'], []).append((k, r))
    A = lambda p: np.array(p, float); up = lambda o: (float(o[0]), 0., float(o[1]))
    def frame(c, d): n = A((-d[1], d[0])); return lambda t, y, s: (float(c[0]+d[0]*t+n[0]*s), float(y), float(c[1]+d[1]*t+n[1]*s))
    def flat(p, y, col):
        for t in cdt(p): a, b, c = [(q[0], y, q[1]) for q in t]; k = np.cross(np.subtract(b, a), np.subtract(c, a)); sink.tri(*((a, b, c) if k[1] < 0 else (a, c, b)), col)
    def slab(p, y0, y1, col, lid=None):
        for q in g['polys'](p):
            for r in (q.exterior, *q.interiors):
                for a, b in zip(r.coords, r.coords[1:]): sink.quad((a[0], y0(*a[:2]) if callable(y0) else y0, a[1]), (b[0], y0(*b[:2]) if callable(y0) else y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), col)
            flat(q, y1, lid or col)

    def boat(x, z, y):      # the red folded boat in the black pool
        RED, DEEP = (.62, .06, .05), (.40, .03, .04); p = lambda u, h, v: (x+u*1.7, y+h*1.7+.1, z+v*1.7)
        for a, b, c, col in (((-1.6, 1.3, 0), (0, .15, -.55), (0, .15, .55), RED), ((-1.6, 1.3, 0), (0, .15, .55), (.1, .9, 0), DEEP), ((1.6, 1.3, 0), (0, .15, .55), (0, .15, -.55), RED), ((1.6, 1.3, 0), (.1, .9, 0), (0, .15, -.55), DEEP), ((-1.6, 1.3, 0), (.1, .9, 0), (0, .15, -.55), DEEP), ((1.6, 1.3, 0), (0, .15, .55), (.1, .9, 0), DEEP)):
            sink.tri(p(*a), p(*b), p(*c), col); sink.tri(p(*a), p(*c), p(*b), col)
    GLASS, FRAME, PALE_ = (.20, .40, .44), (.72, .76, .77), (.86, .86, .83)
    def curtain(a, b, y0, y1, out, bay=1.9, rise=2.6):      # a glass wall from a to b, looking towards out
        a, b = A(a), A(b); L = float(np.hypot(*(b-a))); d = (b-a)/L; o = A(out); q = lambda u, h, e: (float(a[0]+d[0]*u+o[0]*e), float(h), float(a[1]+d[1]*u+o[1]*e)); n = max(int(round(L/bay)), 1); m = max(int(round((y1-y0)/rise)), 1)
        for i in range(n):
            for j in range(m):
                u0, u1, h0, h1 = L*i/n, L*(i+1)/n, y0+(y1-y0)*j/m, y0+(y1-y0)*(j+1)/m; w = .86+.28*((i*7+j*5) % 9)/9; c = [q(u0, h0, 0), q(u1, h0, 0), q(u1, h1, 0), q(u0, h1, 0)]
                k = np.cross(np.subtract(c[1], c[0]), np.subtract(c[2], c[0])); sink.quad(*(c if np.dot(k, (o[0], 0, o[1])) < 0 else c[::-1]), tuple(v*w for v in GLASS))
        for i in range(n+1): beam(q(L*i/n, y0, .05), q(L*i/n, y1, .05), .09, .09, FRAME, up(out))
        for j in range(m+1): beam(q(0, y0+(y1-y0)*j/m, .05), q(L, y0+(y1-y0)*j/m, .05), .09, .09, FRAME)
    def hall(y):      # the glass hall that closes the yard on the east, between white slanted ends
        a, b = (-717.3, 1154.2), (-719.3, 1176.8); g0 = ground(-726, 1166)-.5
        curtain(a, b, g0, y+1.6, (-.996, -.088)); curtain((-701.0, 1153.), (-701.8, 1169.), ground(-699, 1161), y+1.6, (1., .05))
        for p, q in ((a, (-701.0, 1153.)), (b, (-701.8, 1169.))): curtain(p, q, y, y+1.6, (0, -1) if p == a else (0, 1))
        sink.quad((a[0], y+1.6, a[1]), (-701.0, y+1.6, 1153.), (-701.8, y+1.6, 1169.), (b[0], y+1.6, b[1]), (.45, .58, .62))
        for x, z, s in ((-717.6, 1153.9, -1), (-719.6, 1177.2, 1)): beam((x, g0, z), (x, y+2.6, z), 1.1, .9, PALE_)
    def box(x0, x1, z0, z1, y0, y1, frame_):
        for a, b, o in (((x0, z0), (x1, z0), (0, -1)), ((x1, z0), (x1, z1), (1, 0)), ((x1, z1), (x0, z1), (0, 1)), ((x0, z1), (x0, z0), (-1, 0))): curtain(a, b, y0, y1, o, 1.5, 3.6)
        slab(shapely.box(x0-.3, z0-.3, x1+.3, z1+.3), y1, y1+.35, frame_)
    def pavilion(y):      # on the roof of the round fort
        box(-753., -743., 1159., 1173., y+.3, y+4.1, (.30, .32, .34)); box(-750., -745., 1163., 1169., y+4.45, y+6.6, (.07, .08, .09))
    def flagpole(x, z):
        y = ground(x, z); drum(x, z, y-.3, .3, .14, 34.3, (.80, .81, .82), 12)
        for j, col in enumerate(((.80, .08, .10), (.93, .93, .92), (.12, .45, .25))):
            for i in range(14):
                p = lambda k, h: (x+.15+k*.78, y+33.6-h*1.95-.09*k-.25*math.sin(k*.5), z+.55*math.sin(k*.75)*min(k/3, 1))
                c = [p(i, j+1), p(i+1, j+1), p(i+1, j), p(i, j)]; sink.quad(*c, col); sink.quad(*c[::-1], col)

    # ---------------- Citadella: walls 4 m thick, a red marble cap, gun ports
    def port(q, u, y): beam(q(u-.85, y, .05), q(u+.85, y, .05), .3, 1.7, (.62, .58, .50)); beam(q(u-.45, y, .12), q(u+.45, y, .12), .24, .95, DARK)
    W = fort(g); low = lambda x, z: ground(x, z)-1.5
    for i in (SOUTH, NORTH):
        l = LineString(way(g, i)); band = l.buffer(4, cap_style='flat', join_style='mitre').intersection(W); east = shapely.box(-572, 1100, -500, 1300)
        for part, top in ((band.difference(east), TOP), (band.intersection(east), LOWTOP)):
            if part.is_empty: continue
            slab(part, low, top, LIME, (.60, .57, .50)); rim = shapely.intersection(l.buffer(1.1, cap_style='flat', join_style='mitre'), part.buffer(.2)); slab(rim, top, top+1.05, LIME, CAP)
        c = [A(q) for q in l.coords]
        for a, b in zip(c, c[1:]):
            L = float(np.hypot(*(b-a)))
            if L < 5: continue
            d = (b-a)/L; o = A((d[1], -d[0])); o = -o if W.contains(Point(*((a+b)/2+o*.5))) else o; top = LOWTOP if (a+b)[0]/2 > -572 else TOP; f = frame(a, d); sg = 1 if np.dot(A((-d[1], d[0])), o) > 0 else -1; q = lambda u, y, e: f(u, y, sg*e)
            beam(q(0, top-1.1, .1), q(L, top-1.1, .1), .35, .3, LIME); n = max(int(L/6.5), 1)
            for k in range(n):
                u = (k+.5)*L/n
                for v in (4., 9.):
                    if top-v-1.2 > ground(*q(u, 0, 1.5)[::2]): port(q, u, top-v)
    for i in FLANKS:      # the cut through the eastern bastion, with the stairs to the court between new white walls
        l = LineString(way(g, i)); slab(l.buffer(.6, cap_style='flat'), low, LOWTOP-1.4, (.84, .83, .79))
    for k, r in at.get(FORT, []):      # walls, gun ports, parapet and roof slabs: made by tools/blender/citadella.py, h = 0 at the roof
        P = k['g']; r['e'] = [[2]*len(e) for e in r['e']]; y = r['y']+r['h']
        m = np.load(Path(__file__).with_name('models')/'citadella.npz'); v = m['v'].astype(float)+(0, y, 0)
        for (a, b, c), col in zip(m['f'], m['c']/255.): sink.tri(v[a], v[b], v[c], tuple(col))
        if P.interiors: hole = Polygon(P.interiors[0]); slab(hole.buffer(.5).difference(hole), y-.1, y+1., (.45, .52, .54)); q = hole.centroid; lvl = max(ground(*c) for r_ in (hole.exterior.coords, hole.buffer(-4).exterior.coords, hole.segmentize(3).exterior.coords) for c in r_)+.12; flat(hole.buffer(.3), lvl, (.025, .04, .05)); boat(q.x, q.y, lvl)
        hall(y); pavilion(y)
    flagpole(-637., 1168.)

    # ---------------- figures: one closed body from rings (height, forward, half width, half depth), all without likeness
    def body(f, y, H, rings, col, n=14):
        R = [[f(t+b*math.cos(k*2*math.pi/n), y+h*H, a*math.sin(k*2*math.pi/n)) for k in range(n)] for h, t, a, b in [(q[0], q[1]*H, q[2]*H, q[3]*H) for q in rings]]
        for p, q in zip(R, R[1:]):
            for k in range(n): sink.quad(p[k], p[(k+1) % n], q[(k+1) % n], q[k], col)
        for k in range(1, n-1): sink.tri(R[-1][0], R[-1][k], R[-1][k+1], col)
    ROBE = [(0, -.02, .15, .14), (.12, -.01, .125, .11), (.3, 0, .105, .085), (.45, .01, .10, .075), (.56, .01, .085, .062), (.63, .015, .078, .058), (.74, .01, .10, .066), (.81, 0, .105, .055), (.845, 0, .06, .042), (.86, 0, .034, .034), (.885, .005, .036, .038), (.90, .01, .05, .055), (.94, .012, .056, .062), (.975, .008, .045, .05), (1., 0, .012, .014)]
    def limb(f, pts, w, col):
        for (a, b, c), (d, e, h) in zip(pts, pts[1:]): beam(f(a, b, c), f(d, e, h), w, w, col)

    # ---------------- Liberty Statue: 26 m pedestal in stone blocks, the three bronzes of tools/blender/libertystatue.py
    f = frame(STATUE, FACE); y = TERRACE; D = deck(); CROSS = (.92, .91, .87); stone_ = np.random.default_rng(1947)
    slab(D, lambda x, z: min(ground(x, z), y)-1.5, y, LIME, (.60, .58, .53)); slab(D.difference(D.buffer(-.4)).difference(Polygon([local(t, s) for t, s in ((-9, -20), (4, -20), (4, 20), (-9, 20))])), y, y+.95, LIME, (.70, .66, .58))
    base = lambda t0, t1, w, y0, y1, col=LIME: slab(Polygon([local(t, s) for t, s in ((t0, -w), (t1, -w), (t1, w), (t0, w))]), y0, y1, col)
    def ashlar(lo, hi, h0, h1, course=.72, block=1.5):      # a tapering block of dressed stone: lo, hi = (back, front, half width) at its foot and top
        at_ = lambda u: [a+(b-a)*u for a, b in zip(lo, hi)]; n = max(int(round((h1-h0)/course)), 1)
        def ring(u): t0, t1, w = at_(u); return [(t0, -w), (t1, -w), (t1, w), (t0, w)]
        for j in range(n):
            u0, u1 = j/n, (j+1)/n; a, b = ring(u0), ring(u1)
            for k in range(4):
                p0, p1, r0, r1 = A(a[k]), A(a[(k+1) % 4]), A(b[k]), A(b[(k+1) % 4]); m = max(int(round(float(np.hypot(*(p1-p0)))/block)), 1)
                cuts = [0.]+[(i+(.5 if j % 2 else 0.))/m for i in range(0 if j % 2 else 1, m)]+[1.]
                for c0, c1 in zip(cuts, cuts[1:]):
                    q = lambda c, v: (lambda p, r: p+(r-p)*v)(p0+(p1-p0)*c, r0+(r1-r0)*c); e = .018/max(float(np.hypot(*(p1-p0))), .1); w = .93+.11*stone_.random()
                    quad_ = [(q(c0, 0), u0), (q(c1, 0), u0), (q(c1, 1), u1), (q(c0, 1), u1)]; V = [f(p[0], y+h0+(h1-h0)*u, p[1]) for p, u in quad_]
                    out = np.subtract(f(*(lambda m_: (m_[0]+((0, 1, 0, -1)[k])*.02, 0, m_[1]+((-1, 0, 1, 0)[k])*.02))((p0+p1)/2)), f(*(lambda m_: (m_[0], 0, m_[1]))((p0+p1)/2)))
                    def put(Q, col): n_ = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); sink.quad(*(Q if np.dot(n_, out) < 0 else Q[::-1]), col)
                    put(V, tuple(v*w for v in LIME))
                    if c0 > 0: j0 = [V[0], f(*(lambda p: (p[0], y+h0+(h1-h0)*u0, p[1]))(q(c0+e, 0))), f(*(lambda p: (p[0], y+h0+(h1-h0)*u1, p[1]))(q(c0+e, 1))), V[3]]; put([tuple(np.add(v, out*.3)) for v in j0], (.52, .49, .42))
                j1 = [f(p[0], y+h0+(h1-h0)*u, p[1]) for p, u in ((p0, u0), (p1, u0), (p1+(r1-p1)*.05, u0+(u1-u0)*.05), (p0+(r0-p0)*.05, u0+(u1-u0)*.05))]
                n_ = np.cross(np.subtract(j1[1], j1[0]), np.subtract(j1[2], j1[0])); sink.quad(*[tuple(np.add(v, out*.3)) for v in (j1 if np.dot(n_, out) < 0 else j1[::-1])], (.52, .49, .42))
        t0, t1, w = at_(1.); base(t0, t1, w, y+h1-.02, y+h1)
    base(-5., 4.4, 8., y, y+2.04, (.72, .69, .61))                                             # the platform the steps lead to
    for k in range(12): base(4.4, 9.4-k*.42, 8., y+k*.17, y+(k+1)*.17, (.74, .71, .63) if k % 2 else (.70, .67, .60))
    ashlar((-3.1, 3.1, 3.), (-2.1, 2.1, 2.1), 2.04, 26.)                                        # the shaft
    for s_ in (-1, 1):                                                                          # the two lower wings
        ff = frame(local(0, s_*4.2), FACE); old_f = f; f = ff; ashlar((-2.4, 1.9, 1.6), (-2.3, 1.8, 1.5), 2.04, 11.5); f = old_f
    ashlar((2.4, 4.9, 2.2), (2.4, 4.7, 2.1), 2.04, 9.6)                                         # the block with the inscription
    front = lambda h: 3.1-(h-2.04)/(26-2.04)
    beam(f(front(9.5)+.2, y+9.5, 0), f(front(19.6)+.2, y+19.6, 0), .55, .45, CROSS, up(FACE)); beam(f(front(17.7)+.22, y+17.7, -2.1), f(front(17.7)+.22, y+17.7, 2.1), .55, .45, CROSS, up(FACE))
    INK = (.10, .10, .09)
    FONT = {'M': '00 04 22 44 40', 'I': '20 24', 'N': '00 04 40 44', 'D': '00 04 24 33 31 20 00', 'A': '00 24 40|11 31', 'Z': '04 44 00 40', 'O': '10 30 41 43 34 14 03 01 10', 'K': '00 04|44 02 40', 'E': '40 00 04 44|02 32', 'L': '04 00 40', 'R': '00 04 34 43 32 02|22 40', 'T': '04 44|24 20',
            'Ü': '04 01 10 30 41 44|15 16|35 36', 'Y': '04 22 44|22 20', 'G': '43 34 14 03 01 10 30 41 42 22', 'F': '00 04 44|02 32', 'S': '43 34 14 03 12 32 41 30 10 01', 'B': '00 04 34 43 32 02|32 41 30 00', 'U': '04 01 10 30 41 44', 'V': '04 20 44', ',': '10 01', '.': '10 11'}
    for acc, plain in (('É', 'E'), ('Á', 'A')): FONT[acc] = FONT[plain]+'|25 36'
    FONT['Ű'] = FONT['U']+'|15 26|35 46'
    for row, line in enumerate(('MINDAZOK EMLÉKÉRE', 'AKIK', 'ÉLETÜKET ÁLDOZTÁK', 'MAGYARORSZÁG', 'FÜGGETLENSÉGÉÉRT,', 'SZABADSÁGÁÉRT', 'ÉS BOLDOGULÁSÁÉRT')):
        hh = 8.3-row*.55; step_ = .222
        for i, ch in enumerate(line):
            u0 = -(len(line)-1)*step_/2+i*step_-.075      # u: the reader's left to right; s runs the other way
            for stroke in FONT.get(ch, '').split('|'):
                pts = [(int(q[0])*.0375, int(q[1])*.0825) for q in stroke.split()]
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    e_ = lambda h_: 4.9-.2*(h_-2.04)/7.56+.02
                    beam(f(e_(hh+ay), y+hh+ay, -(u0+ax)), f(e_(hh+by), y+hh+by, -(u0+bx)), .05, .04, INK, up(FACE))
    m = np.load(Path(__file__).with_name('models')/'libertystatue.npz'); V, F, C, start = m['v'].astype(float), m['f'], m['c']/255., [*m['start'], len(m['f'])]
    def bronze(k, place, scale=1.):      # the model: x to the viewer's right, h up, t towards the viewer
        P_ = [place(t*scale, h*scale, -x*scale) for x, h, t in V]
        for (a, b, c), col in zip(F[start[k]:start[k+1]], C[start[k]:start[k+1]]): sink.tri(P_[a], P_[c], P_[b], tuple(col))
    bronze(0, lambda t, h, s: f(t, y+26.+h, s))
    for (x, z), k in (((-519., 1209.2), 1), ((-512.9, 1192.2), 2)):      # the torch bearer and the dragon slayer, where they are mapped
        q = frame((x, z), FACE); [slab(Polygon([q(a, 0, b)[::2] for a, b in ((-l, -w), (l, -w), (l, w), (-l, w))]), y+h0, y+h1, LIME) for l, w, h0, h1 in ((1.9, 1.9, 0, .5), (1.5, 1.5, .5, 3.1), (1.7, 1.7, 3.1, 3.45))]
        bronze(k, lambda t, h, s: q(t, y+3.45+h, s), 1.2)
    MAN = [(0, 0, .10, .07), (.25, .0, .085, .065), (.48, .0, .085, .06), (.58, .02, .075, .055), (.75, .03, .11, .065), (.82, .03, .11, .05), (.86, .02, .04, .038), (.89, .02, .045, .05), (.94, .02, .052, .058), (1., .01, .015, .02)]

    # ---------------- rocks along the mapped cliffs: low side to the right of the line, as the map draws them
    rng = np.random.default_rng(633)
    def crag(c, high, deep=3.4):
        l = LineString(c); n = max(int(l.length/1.4), 3); S = np.linspace(0, l.length, n+1); P = [A(l.interpolate(s).coords[0]) for s in S]; N = []
        for k in range(n+1): t = P[min(k+1, n)]-P[max(k-1, 0)]; t /= max(np.hypot(*t), 1e-6); N.append(A((t[1], -t[0])))      # uphill, left of the line
        if np.mean([ground(*(p+m*6))-ground(*(p-m*6)) for p, m in zip(P, N)]) < -1.: N = [-m for m in N]
        rows = []
        for k, (p, m) in enumerate(zip(P, N)):
            s = S[k]/l.length; H = high*min(1, 5*s+.25, 5*(1-s)+.25)*(.92+.09*math.sin(S[k]*.31+c[0][0])+.07*math.sin(S[k]*.9)+rng.uniform(-.06, .06)); y0, y1 = ground(*p)-.6, max(ground(*p)+H, ground(*(p+m*deep))+.25*H); rows.append([(*(p-m*.7+rng.normal(0, .12, 2)), y0)]+[(*(p+m*(deep*.45*v**1.6+rng.uniform(-.35, .35))+rng.normal(0, .12, 2)), y0+(y1-y0)*(round(v*5)/5*.5+v*.5)) for v in (.2, .42, .62, .82, 1.)]+[(*(p+m*deep*1.15), y1-.12*H+rng.uniform(-.3, .3)), (*(p+m*deep*2.1), ground(*(p+m*deep*2.1))-.5)])
        for a, b in zip(rows, rows[1:]):
            for j in range(len(a)-1):
                w = .84+.3*rng.random(); col = tuple(v*w for v in ((.34, .38, .22) if j >= 6 else ROCK)); sink.quad(*[(q[0], q[2], q[1]) for q in (a[j], b[j], b[j+1], a[j+1])], col)
        return P, N
    way(g, 0)
    for i, c in _c.items():
        if i in (SOUTH, NORTH, *FLANKS): continue
        L = LineString(c).length; x, z = LineString(c).centroid.coords[0]; crag(c, *((12., 5.) if i == 165290020 else (3.4, 3.) if math.hypot(x+212, z-1405) < 26 else (min(4+L*.16, 13.), 6.) if x > -345 and z < 1360 else (min(2.2+L*.07, 6.5),)))
    for P in _bare:      # bare rock: the ground in facets
        a, b, c, d = P.bounds; shapely.prepare(P); rim = P.exterior; rock = lambda x, z: ground(x, z)+min(rim.distance(Point(x, z))*.6, 1.)*(1.3+1.4*math.sin(x*.61+z*.23)*math.sin(z*.47-x*.19)+.7*math.sin(x*1.7-z*1.1))-.15
        for i in np.arange(a, c, 3.1):
            for j in np.arange(b, d, 3.1):
                for t in cdt(shapely.box(i, j, i+3.1, j+3.1).intersection(P)): w = .8+.34*rng.random(); v = [(q[0], rock(*q[:2]), q[1]) for q in t]; k = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])); sink.tri(*(v if k[1] < 0 else (v[0], v[2], v[1])), tuple(u*w for u in ((.36, .40, .24) if rng.random() < .16 else ROCK)))

    # ---------------- St Gellért's monument: hall on columns, statue, rock and waterfall
    f = frame(SAINT, VIEW); y = MONK; T = Point(SAINT).buffer(15.2, 24); front = Polygon([tuple(local(t, s, SAINT, VIEW)) for t, s in ((-3, -24), (24, -24), (24, 24), (-3, 24))]); T = shapely.union_all([T.intersection(front), Point(SAINT).buffer(14.6, 24)])
    slab(T, lambda x, z: min(ground(x, z), y)-1, y+.02, ROCK, (.62, .59, .53)); edge = LineString(T.exterior.coords).intersection(front)
    for l in shapely.get_parts(edge):
        for a in np.arange(.4, l.length-.2, .8): q = l.interpolate(a); drum(q.x, q.y, y, .11, .11, .8, LIME, 6)
        slab(l.buffer(.2, cap_style='flat'), y+.8, y+1., LIME)
    for k, r in at.get(HALL, []):
        P = k['g']; r['e'] = [[2]*len(e) for e in r['e']]; inner = P.buffer(-.55)
        for q in g['polys'](inner):
            for ring in (q.exterior,):
                for a in np.arange(0, ring.length, 2.05): c = ring.interpolate(a); drum(c.x, c.y, y, .42, .42, .35, LIME, 10); drum(c.x, c.y, y+.35, .32, .27, 4.05, LIME, 10); drum(c.x, c.y, y+4.4, .3, .5, .3, LIME, 10)
        slab(P.buffer(.25, join_style='mitre'), y-.6, y+.03, LIME); slab(P.buffer(.3, join_style='mitre'), y+4.68, y+5.1, LIME); slab(P.buffer(.35, join_style='mitre'), y+5.9, y+6.25, LIME, (.60, .57, .50))
        ends = sorted(P.exterior.coords[:-1], key=lambda c: -np.dot(A(c)-SAINT, VIEW)); one = A(ends[0]); two = A(max(ends[:8], key=lambda c: np.hypot(*(A(c)-one))))
        for c in (one, two):      # the pylons at both ends
            c = c+(SAINT-c)*.06; sq = lambda a: Polygon([(c[0]+VIEW[0]*t-VIEW[1]*s, c[1]+VIEW[1]*t+VIEW[0]*s) for t, s in ((-a, -a), (a, -a), (a, a), (-a, a))])
            for a, h0, h1 in ((1.5, -1., .8), (1.25, .8, 6.6), (1.6, 6.6, 7.1), (1.1, 7.1, 8.3), (1.3, 8.3, 8.6)): slab(sq(a), y+h0, y+h1, LIME)
            drum(*c, y+8.6, .55, .8, .8, LIME, 10); drum(*c, y+9.4, .8, .1, .9, LIME, 10)
    for a, h0, h1 in ((2.1, 0, .5), (1.6, .5, 3.4), (1.8, 3.4, 3.8)): slab(Polygon([f(t, 0, s)[::2] for t, s in ((-a, -a), (a, -a), (a, a), (-a, a))]), y+h0, y+h1, LIME)
    yy = y+3.8; H = 6.2; body(f, yy, H, ROBE, BRONZE, 14); drum(*f(.05, 0, 0)[::2], yy+.97*H, .3, .05, .8, BRONZE, 4)      # the bishop's mitre
    limb(f, [(0, yy+.8*H, .55), (.4, yy+.92*H, .95), (.5, yy+1.02*H, 1.)], .26, BRONZE); beam(f(.5, yy+.9*H, 1.), f(.5, yy+.9*H+2.4, 1.), .16, .16, BRONZE); beam(f(.5, yy+.9*H+1.7, .45), f(.5, yy+.9*H+1.7, 1.55), .16, .16, BRONZE); limb(f, [(0, yy+.8*H, -.55), (.35, yy+.66*H, -.6), (.5, yy+.7*H, -.05)], .24, BRONZE)
    q = frame(local(3.1, -1.7, SAINT, VIEW), VIEW); body(q, y, 3., MAN, (.66, .62, .54), 10)      # the converted warrior at his feet
    arc = [tuple(local(15.6*math.cos(a), 15.6*math.sin(a), SAINT, VIEW)) for a in np.linspace(-1.25, 1.25, 26)]; foot = []
    for k, (a, b) in enumerate(zip(arc, arc[1:])):      # the face of rock below the terrace
        d = lambda p, e: A(p)+(A(p)-SAINT)/15.6*e
        for j, (e0, e1, v0, v1) in enumerate(((0, .5, 0, .22), (.5, .9, .22, .5), (.9, 1.6, .5, .78), (1.6, 2.6, .78, 1.05))):
            w = .82+.3*rng.random(); p = lambda c, e, v: (*(d(c, e+.45*math.sin(c[0]*2.1+v*9)*(v > 0))), v); Q = [p(a, e0, v0), p(b, e0, v0), p(b, e1, v1), p(a, e1, v1)]; G = [ground(c[0], c[1]) for c in Q]; sink.quad(*[(float(c[0]), y-(y-min(h, y))*c[2] if c[2] < 1 else min(h, y)-.8, float(c[1])) for c, h in zip(Q, G)], tuple(v*w for v in ROCK))
    fall = [(17., .42), (17.4, .7), (18.2, 1.)]; end = local(18.4, 0, SAINT, VIEW); yb = ground(*end)
    for (e0, v0), (e1, v1) in zip(fall, fall[1:]):
        for s in np.arange(-1.5, 1.5, .5): w = .80+.14*rng.random(); sink.quad(f(e0+.25, y-.1-(y-yb)*v0, s), f(e0+.25, y-.1-(y-yb)*v0, s+.5), f(e1+.25, y-.1-(y-yb)*v1, s+.5), f(e1+.25, y-.1-(y-yb)*v1, s), (.70*w, .80*w, .86*w))

    gy = y-(y-yb)*.42; H = min((y-yb)*.2, 2.6)      # the grotto the water comes from, with a balustrade across it
    sink.quad(f(17.1, gy, -2.6), f(17.1, gy, 2.6), f(17.1, gy+H, 2.6), f(17.1, gy+H, -2.6), DARK)
    for i in range(8): a0, a1 = math.pi*i/8, math.pi*(i+1)/8; r = lambda a, w: f(17.1, gy+H+w*math.sin(a), w*math.cos(a)); sink.tri(r(0, 0), r(a0, 2.6), r(a1, 2.6), DARK); beam(r(a0, 2.95), r(a1, 2.95), .9, .7, LIME, up(VIEW))
    for s in (-1, 1): beam(f(17.1, gy-.4, s*2.95), f(17.1, gy+H, s*2.95), .9, .7, LIME, up(VIEW))
    beam(f(17.7, gy+1., -3.4), f(17.7, gy+1., 3.4), .25, .2, LIME); [beam(f(17.7, gy, s), f(17.7, gy+.95, s), .16, .16, LIME) for s in np.arange(-3.2, 3.3, .4)]

    # ---------------- cave church: a gate in the rock and the cross above it
    c, d = A((-219.6, 1412.7)), A((.955, .296)); f = frame(c, d); y = ground(*(c+d*1.5)); sink.quad(f(.7, y, -2.7), f(.7, y, 2.7), f(.7, y+4., 2.7), f(.7, y+4., -2.7), DARK)
    for k in range(8): a0, a1 = math.pi*k/8, math.pi*(k+1)/8; sink.tri(f(.7, y+4., 0), f(.7, y+4.+2.7*math.sin(a0), 2.7*math.cos(a0)), f(.7, y+4.+2.7*math.sin(a1), 2.7*math.cos(a1)), DARK); beam(f(.8, y+4.+3.*math.sin(a0), 3.*math.cos(a0)), f(.8, y+4.+3.*math.sin(a1), 3.*math.cos(a1)), .8, .9, ROCK, up(d))
    for s in (-1, 1): beam(f(.8, y-.3, s*3.), f(.8, y+4., s*3.), .8, .9, ROCK, up(d))
    for s in np.arange(-2.4, 2.5, .4): beam(f(.85, y, s), f(.85, y+3., s), .05, .05, (.16, .16, .16))
    c = A((-229., 1409.)); y = max(ground(*c), ground(-222, 1412)+8.5); drum(*c, y-3, 1.6, 1., 4, ROCK, 7); beam((c[0], y+.5, c[1]), (c[0], y+7.5, c[1]), .42, .42, (.82, .80, .74)); n = A((-d[1], d[0])); beam((c[0]-n[0]*1.9, y+5.3, c[1]-n[1]*1.9), (c[0]+n[0]*1.9, y+5.3, c[1]+n[1]*1.9), .42, .42, (.82, .80, .74))

    for k, r in at.get(CLOISTER, []):      # the monastery beside it: battlements and a round tower
        P = shapely.geometry.polygon.orient(k['g'], 1); y = r['y']+r['h']; GREY_ = (.50, .47, .42); c = [A(q) for q in P.exterior.coords]; r['e'] = [[2]*len(e) for e in r['e']]; r['t'] = 'fort'; slab(P.buffer(.07, join_style='mitre'), r['y']-1.5, y+.02, GREY_)      # plain stone over the painted storeys
        for a, b in zip(c, c[1:]):
            L = float(np.hypot(*(b-a))); d = (b-a)/max(L, .01); o = A((d[1], -d[0])); q = lambda u, yy, e: (float(a[0]+d[0]*u+o[0]*e), float(yy), float(a[1]+d[1]*u+o[1]*e)); n = int(L/2.6)
            for i in range(n):
                u = (i+.5)*L/n
                for v in (r['h']-3., r['h']-6.6, r['h']-10.2, r['h']-13.8):
                    if r['y']+v-1.4 < ground(*q(u, 0, 1.)[::2]): continue
                    beam(q(u-.72, r['y']+v, .09), q(u+.72, r['y']+v, .09), .16, 2.3, (.62, .58, .52)); beam(q(u-.45, r['y']+v, .16), q(u+.45, r['y']+v, .16), .12, 1.8, DARK)
            [beam((*(a+(b-a)*u/L),)[:1]+(y+.45,)+(*(a+(b-a)*u/L),)[1:], (*(a+(b-a)*(u+.9)/L),)[:1]+(y+.45,)+(*(a+(b-a)*(u+.9)/L),)[1:], .45, .9, GREY_) for u in np.arange(.3, L-.9, 1.7)]
        x, z = -245.8, 1332.6; drum(x, z, r['y']-1, 4.75, 4.75, r['h']+5., GREY_, 16); drum(x, z, y+4., 5.1, 5.1, .8, GREY_, 16); drum(x, z, y+4.8, 5., .1, 8.8, (.36, .30, .27), 16); beam((x, y+13., z), (x, y+14.8, z), .12, .12, DARK); beam((x-.5, y+14.2, z), (x+.5, y+14.2, z), .12, .12, DARK)
        for a in np.arange(8)*math.pi/4: beam((x+4.78*math.cos(a), y+1.4, z+4.78*math.sin(a)), (x+4.78*math.cos(a), y+3.2, z+4.78*math.sin(a)), .8, .12, DARK, (math.cos(a), 0, math.sin(a)))

    # the Gellért Baths and Hotel: tools/blender/baths.py, put in by landmarks.py
    print('Gellért-hegy: corners', len(sink.v)-n0, 'cliffs', len(_c)-4)
