"""Inner Pest (districts V, VI, VII): the Ferris wheel and the Danubius fountain on Erzsébet tér, both memorials on Szabadság tér, the Postal Savings
Bank, the Anker house, the arch of the Madách houses and three market halls of 1897.
Mapped: all outlines, the wheel's height (65 m) and the obelisk's (15 m), storeys. From free photographs, only looked at: the forms and colours.
Guessed: other heights, how deep the front houses of the markets are, the pattern of the bank's tiles (simplified), figures without likeness."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, IRON
WHEEL, BANK, ANKER, MADACH = 386319234, 11846, 12944, 259518694; HUNYADI, KLAUZAL, HOLD = 19893, 259000755, 21078808
FOUNT = (-183.96, -90.0); OCCUPATION, KERENGO, SOVIET = np.array((-328.1, -628.1)), np.array((-325.7, -611.6)), np.array((-351.3, -789.5))
PLAIN = {BANK, ANKER, MADACH}
MINE = {2971327855, 5755049022}      # drawn here, not as a common statue
BRONZE, GREENBRONZE, LIME, WATER = (.17, .16, .15), (.24, .37, .33), (.80, .76, .68), (.24, .36, .38)
BRICK, YELLOW, SAND, SLATE = (.56, .33, .25), (.80, .71, .53), (.84, .79, .67), (.42, .45, .47)
got = globals().get('got', {})      # kept when preview.py reads this file again


def band(P, a, b, d0, d1):
    """the part of P between two distances from its edge a-b, measured inwards"""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.hypot(*(b-a)); n = np.array([-d[1], d[0]]); c = np.array(P.centroid.coords[0]); n = n if (c-a) @ n > 0 else -n
    q = shapely.intersection(P, Polygon([a-d*90+n*d0, b+d*90+n*d0, b+d*90+n*d1, a-d*90+n*d1])); return max(getattr(q, 'geoms', [q]), key=lambda p: p.area)
# market: (end edge, depth, storeys, height), the other end, wall colour of the houses
MARKETS = {HUNYADI: [((859.6, -891.1), (889.1, -857.), 13., 4, 17.5), ((800.7, -838.2), (830., -804.5), 11., 3, 13.5), '#c9a04e'],
           KLAUZAL: [((746.9, -343.1), (791.4, -289.1), 14., 2, 9.6), None, '#b3977c'],      # its street front is modelled: klauzal.py
           HOLD: [((-183.7, -833.), (-178.9, -799.3), 15., 4, 18.5), ((-101.1, -826.3), (-98.9, -809.1), 15., 4, 18.5), '#b08a70']}      # the house of the Klauzál hall on the square is a common one
AXIS = (np.array((139.7, 33.)), np.array((174.4, -21.)))      # Madách Imre út under the arch


def prepare(final):
    got.clear(); out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; more = lambda g, **q: out.append({**it, 'g': shapely.geometry.polygon.orient(g, 1), 't': {**t, **{k.replace('_', ':'): v for k, v in q.items()}}})
        if i == WHEEL: got[i] = P; continue
        if i in MARKETS:
            *E, col = MARKETS[i]; houses = [(band(P, *e[:2], 0, e[2]), e) for e in E if e]; mid = max(shapely.get_parts(P.difference(shapely.union_all([f.buffer(.05) for f, _ in houses]))), key=lambda q: q.area)
            for q, e in houses: flat = {'roof:shape': 'flat', 'roof:height': '0', 'building': 'industrial'} if i == KLAUZAL else {}; t2 = dict(t, **{'building': 'apartments', 'building:levels': str(e[3]), 'height': str(e[4]), 'roof:shape': 'gabled', 'roof:height': '3.4', 'building:colour': col, 'building:material': 'brick', 'start_date': '1897', 'roof:colour': '#7d5442'}); t2.pop('name', None); t2.update(flat); out.append({**it, 'g': shapely.geometry.polygon.orient(q, 1), 't': t2})
            out.append({**it, 'g': shapely.geometry.polygon.orient(mid, 1), 't': {**t, 'height': '11.5', 'roof:shape': 'gabled', 'roof:height': '4.2', 'roof:colour': '#6b7072', 'building:colour': col, 'start_date': '1897'}}); got[i] = (houses, mid); continue
        if i == MADACH:
            l = LineString(AXIS); way = l.buffer(7., cap_style='flat'); hole = max(shapely.get_parts(P.intersection(way)), key=lambda q: q.area); lanes = [LineString([(100.3, -46.), (150.5, -10.6)]).buffer(3.4, cap_style='flat'), LineString([(170., 3.5), (222., 41.)]).buffer(3.4, cap_style='flat')]
            low = [max(shapely.get_parts(P.intersection(w)), key=lambda q: q.area) for w in lanes]; low = [q for q in low if q.area > 12 and q.area < 160]; got[i] = (hole, low, P)
            out.append({**it, 'g': shapely.geometry.polygon.orient(max(shapely.get_parts(P.difference(shapely.union_all([hole, *low]))), key=lambda q: q.area), 1)}); rest = [q for q in shapely.get_parts(P.difference(shapely.union_all([hole, *low]))) if q.area > 12]; out.pop(); [out.append({**it, 'g': shapely.geometry.polygon.orient(q, 1)}) for q in rest]
            for q, m in ((hole, 15.2), *((q, 6.4) for q in low)): t2 = dict(t, **{'building:part': 'yes', 'height': '23.8', 'min_height': str(m)}); t2.pop('building:levels', None); out.append({**it, 'g': shapely.geometry.polygon.orient(q, 1), 't': t2, 'part': True})
            continue
        if i == BANK: it = {**it, 't': {**t, 'height': '22.5', 'roof:shape': 'flat', 'building:colour': '#e6e2d8'}}
        if i == ANKER: continue      # modelled in tools/blender/anker.py
        out.append(it)
    final[:] = out


def mine(e): return e.get('id') in MINE
def clear(g):      # no trees on them, and none in front of the memorials
    return shapely.union_all([p.buffer(r) for p, r in ((got.get(WHEEL) or Point(-225, -75), 5.), (Point(FOUNT), 11.), (Point(OCCUPATION), 11.), (Point(KERENGO), 9.), (Point(SOVIET), 17.))])


def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (wheel, danubius, occupation, soviet, bank, madach, markets): part(k)
    print('inner Pest: tris', (len(k.sink.v)-n0)//3)


# ---------------------------------------------------------------- Erzsébet tér
def wheel(k):
    P = got[WHEEL]; c = np.array(P.centroid.coords[0]); d = np.array([.731, .682]); a = np.array([d[1], -d[0]]); y = k.ground(*c); H = 33.6; R = 29.; W = 1.5; col = (.90, .91, .91); n = 42
    pt = lambda t, r, e: (c[0]+d[0]*r*math.cos(t)+a[0]*e, y+H+r*math.sin(t), c[1]+d[1]*r*math.cos(t)+a[1]*e); ax = (float(a[0]), 0., float(a[1]))
    for i in range(n):
        t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; m = (t0+t1)/2
        for e in (-W, W): k.beam(pt(t0, R, e), pt(t1, R, e), .26, .3, col, ax); k.beam(pt(t0, R-1.7, e), pt(t1, R-1.7, e), .16, .18, col, ax); k.beam(pt(t0, R, e), pt(m, R-1.7, e), .1, .1, col); k.beam(pt(m, R-1.7, e), pt(t1, R, e), .1, .1, col)
        k.beam(pt(t0, R, -W), pt(t0, R, W), .16, .16, col); k.beam(pt(t0, R-1.7, -W), pt(t1, R-1.7, W), .09, .09, col)
        # cabin: dark glass, rounded, hanging outside the rim
        p = pt(t0, R+1.55, 0); f = Front((p[0], p[2]), d, 1, p[1], a); k.beam(pt(t0, R, 0), p, .14, .14, col)
        S = [(-.62, -1.25), (-.95, -.75), (-.95, .45), (-.6, .85), (.6, .85), (.95, .45), (.95, -.75), (.62, -1.25)]
        for j in range(8): (u0, v0), (u1, v1) = S[j], S[(j+1) % 8]; k.quad(f(u0, v0, -1.05), f(u1, v1, -1.05), f(u1, v1, 1.05), f(u0, v0, 1.05), (.10, .11, .17) if j in (1, 2, 5, 6) else (.07, .08, .13)); [k.tri(f(0, -.2, e), f(u0, v0, e), f(u1, v1, e), (.13, .15, .21)) for e in (-1.05, 1.05)]
    for i in range(14):      # spokes: a pair of lattice bars to each side of the rim, ropes between them
        t = 2*math.pi*(i+.5)/14
        for e in (-1, 1):
            p, q = pt(t, 1.5, e*2.2), pt(t, R-1.7, e*W); k.beam(p, q, .2, .34, col, ax); u = 2*math.pi*(i+1)/14; k.beam(pt(u, 1.4, e*2.3), pt(u, R-1.7, e*W), .05, .05, col)
        for r in np.linspace(5, R-4, 7): w = 2.2+(W-2.2)*(r-1.5)/(R-3.2); k.beam(pt(t, r, -w), pt(t, r+2.2, w), .08, .08, col)
    h = Front((c[0], c[1]), d, 1, y+H, a)
    for e0, e1, r in ((-3.4, 3.4, .75), (-2.5, -1.9, 1.9), (1.9, 2.5, 1.9)):
        q = [2*math.pi*i/20 for i in range(20)]
        for i in range(20):
            u, v = q[i], q[(i+1) % 20]; A, B = (math.cos(u)*r, math.sin(u)*r), (math.cos(v)*r, math.sin(v)*r); k.quad(h(*A, e0), h(*B, e0), h(*B, e1), h(*A, e1), col); [k.tri(h(0, 0, e), h(*A, e), h(*B, e), col) for e in (e0, e1)]
    for e in (-1, 1):      # legs
        for u in (-11.5, 11.5): foot = h(u, -H+1., e*7.2); tube(k, foot, h(0, 0, e*3.1), .55, col); tube(k, foot, h(u*.52, -H*.52, e*5.2), .3, col)
        tube(k, h(-6., -H*.5, e*5.2), h(6., -H*.5, e*5.2), .22, col); tube(k, h(0, -H+1, e*10.8), h(0, -.4, e*3.2), .38, col)
    B = Polygon([tuple(c+d*u+a*v) for u, v in ((-14, -9.5), (14, -9.5), (14, 9.5), (-14, 9.5))]); k.slab(B, y-.6, y+.95, (.72, .72, .70), (.60, .60, .58)); b = Front(c-d*14, d, 28, y+.95, a)
    for e in (-9.4, 9.4): k.balustrade(b, 0, 28, 0, e, 1.05, (.80, .81, .82), 1.2)
    for e0, e1 in ((-9., -4.), (4., 9.)):      # white roofs over the queues
        for u in np.arange(2, 27, 6.): [k.beam(b(u+s, 0, e), b(u+s, 2.7, e), .1, .1, col, (1, 0, 0)) for s in (0, 5) for e in (e0, e1)]; k.frustum(b, (u-.3, u+5.3, e0-.3, e1+.3), (u+2.3, u+2.7, (e0+e1)/2-.2, (e0+e1)/2+.2), 2.7, 4., (.93, .93, .92))
    for u in (-17.2, 16.4): p = c+d*(u+.4); s = Front(p-a*1.2, a, 2.4, k.ground(*p), d); k.box(s, 0, 2.4, 0, 2.7, -.9, .9, (.93, .93, .92), True); k.panel(s, .4, 2., 1.1, 2.2, .92, GLASS)      # ticket booths
def tube(k, p, q, r, col, n=10):
    p, q = np.array(p), np.array(q); f = (q-p)/np.linalg.norm(q-p); u = np.cross(f, (0, 1, 0) if abs(f[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(f, u); R = [(u*math.cos(t)+v*math.sin(t))*r for t in np.arange(n)*2*math.pi/n]
    for i in range(n): k.quad(*(tuple(w) for w in (p+R[i], p+R[(i+1) % n], q+R[(i+1) % n], q+R[i])), col)
def seated(k, x, z, y, h, d, col):      # a sitting figure: lap, knees, trunk and head
    s = (-d[1], d[0]); f = Front((x, z), s, 1, y, d); k.box(f, -h*.17, h*.17, 0, h*.34, -h*.12, h*.34, col, True); k.box(f, -h*.15, h*.15, -h*.32, h*.34, h*.16, h*.36, col, True); k.figure(x, z, y+h*.02, h*.72, d, col, n=8)
def danubius(k):
    x, z = FOUNT; y = k.ground(x, z); n = 24; W = lambda r, h: [k.tri((x, y+h, z), (x+r*math.cos(t), y+h, z+r*math.sin(t)), (x+r*math.cos(t+2*math.pi/n), y+h, z+r*math.sin(t+2*math.pi/n)), WATER) for t in np.arange(n)*2*math.pi/n]
    k.turned(x, z, y-.3, [(5.8, 0), (5.8, .45), (5.3, .45), (5.3, .6), (4.9, .62), (4.75, .95), (4.9, 1.25), (4.95, 1.42), (4.45, 1.42), (4.4, .7)], LIME, 16, math.pi/16); W(4.45, .85)
    k.turned(x, z, y+.4, [(1.9, 0), (1.9, 1.), (1.45, 1.2), (1.1, 1.5), (1.05, 3.2), (.75, 3.5), (.9, 3.8)], LIME, 12); k.turned(x, z, y+4.1, [(.7, 0), (1.5, .22), (2.45, .62), (2.6, .95), (2.62, 1.12), (2.4, 1.12), (2.2, .8)], LIME, n); W(2.35, 5.0)
    k.turned(x, z, y+4.9, [(.7, 0), (.55, .3), (.5, 1.2), (.75, 1.4)], LIME, 12); k.turned(x, z, y+6.2, [(.5, 0), (1.05, .2), (1.45, .5), (1.5, .72), (1.3, .72)], LIME, n); W(1.35, 6.8); k.turned(x, z, y+6.7, [(.55, 0), (.5, .5), (.62, .6), (.62, .75), (0, .75)], LIME, 10)
    k.figure(x, z, y+7.4, 2.5, (.35, -.94), LIME, n=10); k.box(Front((x, z), (.94, .35), 1, y+7.4, (.35, -.94)), .35, .75, .2, 1.5, -.2, .4, LIME, True)
    for t in (.6, .6+2.0944, .6+4.1888): d = (math.cos(t), math.sin(t)); seated(k, x+d[0]*1.75, z+d[1]*1.75, y+1.75, 2.3, d, LIME); k.beam((x+d[0]*2.1, y+2.5, z+d[1]*2.1), (x+d[0]*2.9, y+2.2, z+d[1]*2.9), .3, .4, LIME)
    for i in range(12): t = 2*math.pi*i/12; k.beam((x+2.55*math.cos(t), y+5.1, z+2.55*math.sin(t)), (x+2.95*math.cos(t), y+.9, z+2.95*math.sin(t)), .05, .05, (.80, .87, .90))      # falling water


# ---------------------------------------------------------------- Szabadság tér
def wings(k, f, u, y, e, s, span, col, up=.6, way=0.):
    """a feathered wing from the shoulder outwards: s = 1 or -1"""
    n = 7; root = (u, y); tip = [(u+s*span*(.25+.75*i/(n-1)), y+span*(up*(.35+.65*i/(n-1)))-abs(i-n+1)*0) for i in range(n)]
    for i in range(n): a, b = tip[i], (tip[i][0]-s*span*.10, tip[i][1]-span*(.62-.05*i)); c = (a[0]-s*span*.17, a[1]-span*.05); [k.quad(f(*q[0], e+way*span*.2*i/n+v), f(*q[1], e+way*span*.2*i/n+v), f(*q[2], e+way*span*.2*i/n+v), f(*q[3], e+way*span*.2*i/n+v), col) for v in (0., .06) for q in [(a, b, (b[0]-s*span*.07, b[1]+span*.1), c)]]
    T = [root, *tip]; [k.beam(f(*p, e), f(*q, e+.02), .16, .22, col) for p, q in zip(T, T[1:])]
def occupation(k):
    o = KERENGO-OCCUPATION; o = o/np.hypot(*o); d = np.array([-o[1], o[0]]); c = OCCUPATION-o*1.5; y = k.ground(*OCCUPATION); f = Front(c, d, 1, y, o); S = (.82, .77, .69)
    k.box(f, -11, 11, -.3, .15, -4., 7.5, (.70, .66, .58), True); arc = lambda u: -1.6*(u/7.)**2      # the colonnade bends away at its middle
    for s in (-1, 1):
        for u0, u1, h in ((2.1, 7.4, 2.3), (7.4, 10.4, 1.7)): k.box(f, *sorted((s*u0, s*u1)), .15, h, -1.4-(u0 > 7)*.3, .3, S, True); k.box(f, *sorted((s*(u0-.05), s*(u1+.05))), h, h+.12, -1.5, .4, (.76, .71, .63), True)
        for u, h in ((3.2, 5.), (5.8, 5.), (8.3, 2.9), (9.7, 1.5)):
            y0 = 2.42 if u < 7.4 else 1.82; p = f(u*s, y0, -.55); k.turned(p[0], p[2], p[1], [(.52, 0), (.52, .15), (.40, .3), (.36, h-.35)], S, 14); h > 4 and k.turned(p[0], p[2], p[1]+h-.35, [(.36, 0), (.52, .2), (.52, .35)], S, 14); k.turned(p[0], p[2], p[1]+h*.45, [(.41, 0), (.41, .1)], (.35, .33, .30), 14)
            if h < 4: k.turned(p[0], p[2], p[1]+h-.36, [(.36, 0), (.2, .22), (0, .1)], S, 9)
    U = np.linspace(-6.6, 6.6, 9)
    for a, b in zip(U, U[1:]): k.box(f, a, b, 7.42, 8.3, -1.05, .05, (.74, .72, .69), True); k.box(f, a, b, 8.3, 8.42, -1.15, .18, (.70, .68, .65), True)
    k.panel(f, -5.6, 5.6, 7.6, 8.12, .07, (.84, .81, .76)); [k.panel(f, u, u+.16, 7.74, 7.98, .085, (.45, .42, .38)) for u in np.arange(-5.2, 5.1, .29)]      # an inscription, not legible
    for s in (-1, 1): k.beam(f(s*6.5, 8.5, -.5), f(s*.35, 12.0, -.5), .9, .62, (.74, .72, .69)); s < 0 and k.beam(f(s*.5, 11.9, -.5), f(.3, 12.1, -.5), .85, .6, (.74, .72, .69))
    q = f(-1.6, 10.7, .9); k.turned(q[0], q[2], q[1]-.5, [(.05, 0), (.5, .4), (.62, 1.), (.42, 1.6), (.2, 1.9), (.26, 2.1), (.1, 2.35)], BRONZE, 9); wings(k, f, -1.8, 11.4, .9, -1, 2.8, BRONZE, 1.05, .3); wings(k, f, -1.3, 11.2, .9, 1, 3.3, BRONZE, -.25, .3); [k.beam(f(-1.6+v, 10.4, .9), f(-2.2+v, 9.4, 1.3), .1, .1, BRONZE) for v in (-.3, .2)]      # the eagle
    p = f(0, .15, 3.4); k.turned(p[0], p[2], p[1], [(.95, 0), (.95, .25), (.72, .35), (.68, 2.9), (.80, 3.0), (.80, 3.15), (0, 3.15)], S, 12); fig = f(0, 3.3, 3.4); k.figure(fig[0], fig[2], fig[1], 3.3, tuple(o), GREENBRONZE, n=10)      # the archangel
    [wings(k, f, s*.2, 5.7, 3.0, s, 1.7, GREENBRONZE, .75, -.2) for s in (-1, 1)]; [k.beam(f(s*.35, 5.9, 3.5), f(s*1.5, 6.4 if s < 0 else 5.9, 3.8), .16, .16, GREENBRONZE) for s in (-1, 1)]; b = f(-1.55, 6.5, 3.85); k.turned(b[0], b[2], b[1]-.2, [(0, 0), (.22, .1), (.24, .25), (.12, .42), (0, .45)], (.42, .32, .18), 8)
    r = np.random.default_rng(3); [k.turned(*(q[j] for j in (0, 2)), q[1]-.1, [(s*1.1, 0), (s, s*.7), (s*.5, s*.9), (0, s*.8)], S, 5, r.random()*3) for q, s in ((f(u, .15, e), v) for u, e, v in ((-8.2, 1.8, .55), (-6.9, 2.6, .4), (7.6, 2.2, .6), (9., 1.2, .4), (6.4, 3.4, .3)))]
def soviet(k):
    c = SOVIET; o = np.array((.144, .99)); d = np.array([-o[1], o[0]]); y = k.ground(*c); f = Front(c, d, 1, y, o); S = (.83, .80, .73)
    for r, h0, h1 in ((11.8, -.3, .35), (7.2, .35, .75), (6.2, .75, 1.15), (5.2, 1.15, 1.55)): k.box(f, -r, r, h0, h1, -min(r, 7.), min(r, 6.), (.74, .71, .64) if h0 < 0 else S, True)
    k.squared(f, 0, 1.55, 0, [(2.6, 0), (2.6, .5), (2.35, .6), (2.35, 3.1), (2.65, 3.3), (2.65, 3.65), (1.6, 3.7)], S)
    for q in k.faces(f, 0, 1.55, 0, 2.35): k.panel(q, -1.95, 1.95, .85, 2.85, .03, (.72, .69, .61)); [k.figure(*(q(u, 0, .12)[j] for j in (0, 2)), q(0, .9, 0)[1], 1.75, tuple(q.o), (.76, .73, .65), n=6) for u in (-1.35, -.45, .45, 1.35)]
    k.squared(f, 0, 5.2, 0, [(1.45, 0), (1.45, .4), (1.25, .5), (.72, 8.6), (0, 9.6)], S)
    k.panel(Front(c+o*1.2, d, 1, y, o), -.7, .7, 6.4, 7.2, .1, (.72, .69, .61)); w = f(0, 10.6, .95); k.turned(w[0], w[2], w[1]-.6, [(.0, 0), (.55, .1), (.6, .6), (.55, 1.1), (0, 1.2)], (.70, .56, .22), 10)      # arms and wreath
    s = f(0, 15.4, 0); P = [(math.sin(t)*r, math.cos(t)*r) for t, r in ((i*math.pi/5, .75 if i % 2 == 0 else .3) for i in range(10))]
    for i in range(10): a, b = P[i], P[(i+1) % 10]; [k.tri(f(0, 15.4, e), f(a[0], 15.4+a[1], 0), f(b[0], 15.4+b[1], 0), (.80, .62, .20)) for e in (-.16, .16)]
    for e, u0, u1 in ((6.6, -11.4, -3.), (6.6, 3., 11.4), (-6.6, -11.4, 11.4)):
        for u in np.arange(u0, u1+.1, 2.1): k.squared(f, u, .35, e, [(.12, 0), (.12, .75), (0, .85)], S)
        k.beam(f(u0, .95, e), f(u1, .95, e), .05, .05, IRON)
    for s_ in (-1, 1): k.box(f, *sorted((s_*4., s_*9.5)), .35, .6, 1.5, 4.6, (.33, .42, .22), True); [k.turned(q[0], q[2], q[1], [(.16, 0), (.2, .2), (0, .35)], ((.72, .15, .13), (.80, .70, .30))[i % 2], 5) for i, q in enumerate(f(s_*u, .6, e) for u in np.arange(4.3, 9.4, .55) for e in (1.9, 2.7, 3.5, 4.2))]


# ---------------------------------------------------------------- houses
def free(k, P, f):      # a wall towards a street, not against a neighbour
    m = f(f.L/2, 0, 1.6); q = Point(m[0], m[2]); return not any(g.contains(q) for i in k.at for g, _ in k.at[i] if g.distance(q) < .1)
def bank(k):
    P, r = k.one(BANK); k.blank(r); y, H = r['y'], r['h']; W, T, O = (.91, .90, .86), (.74, .62, .38), (.80, .58, .18); rows = [(1.1, 3.6, 1.7, 1), (6.2, 2.5, 1.3, 0), (10.2, 3.1, 1.5, 1), (14.8, 2.4, 1.3, 1), (18.6, 2.2, 1.2, 1)]
    for f in k.sides(P, y, 4., 2.):
        if not free(k, P, f): continue
        k.box(f, 0, f.L, -.4, .9, 0, .25, (.62, .60, .56)); k.panel(f, 0, f.L, .9, H, .05, W); n = max(round(f.L/3.3), 1); b = f.L/n; m = max(round(n/4), 1); piers = [round(n*j/m)*b for j in range(m+1)]
        for i in range(n):
            u = b*(i+.5)
            for v, h, w, a in rows: k.arch(f, u, v, w, h, trim=T, t=.26, e=.1, n=7, bars=1, sill=v > 1.5) if a else k.window(f, u, v, w, h, trim=T, t=.24, e=.1)
            for v in (13.6, 17.7): q = f(u, v, .1); k.quad(f(u-.22, v, .1), f(u, v-.3, .1), f(u+.22, v, .1), f(u, v+.3, .1), T)      # flowers in the plaster
        for v in (5.5, 9.4): k.box(f, 0, f.L, v, v+.3, 0, .2, T)
        for u in piers:
            u = min(max(u, .45), f.L-.45); k.box(f, u-.42, u+.42, 0, H+1.5, 0, .5, (.80, .72, .55)); [k.box(f, u-.46, u+.46, v, v+.16, 0, .56, T) for v in np.arange(2, H+1, 1.6)]
            p = f(u, H+1.5, .1); k.turned(p[0], p[2], p[1], [(.55, 0), (.62, .35), (.45, .5), (.5, 1.), (.62, 1.4), (.5, 1.9), (.2, 2.2), (0, 2.25)], O, 10)
        for a, b2 in zip(piers, piers[1:]):      # the waving parapet, highest in the middle
            U = np.linspace(a+.42, b2-.42, 25); L = b2-a; V = [H+.9+1.25*math.sin(math.pi*(u-a)/L)**2+.42*math.cos(6*math.pi*(u-a)/L)*(-1) for u in U]
            for (u0, v0), (u1, v1) in zip(zip(U, V), zip(U[1:], V[1:])): [k.quad(f(u0, H-.3, e), f(u1, H-.3, e), f(u1, v1, e), f(u0, v0, e), W) for e in (.06, -.35)]; k.beam(f(u0, v0, -.12), f(u1, v1, -.12), .62, .34, O); k.beam(f(u0, v0-.55, .1), f(u1, v1-.55, .1), .1, .16, T)
            c = (a+b2)/2; k.squared(f, c, V[12], -.12, [(.35, 0), (.45, .4), (.2, .7), (.3, 1.), (0, 1.3)], O)
    # the roof of green tiles with yellow and white lozenges
    q = P.minimum_rotated_rectangle; Q = np.array(q.exterior.coords)[:4]; c = Q.mean(0); a, b = Q[1]-Q[0], Q[2]-Q[1]; La, Lb = np.hypot(*a), np.hypot(*b); a, b = a/La, b/Lb; h0, h1 = y+H+.2, y+H+8.; g0, g1 = 1.1, 8.; G, G2, YE, WH, BL = (.24, .43, .25), (.29, .49, .28), (.82, .66, .22), (.88, .86, .76), (.20, .34, .46)
    A = lambda i, j, t: Q[0]+a*(t if i == 0 else La-t)+b*(t if j == 0 else Lb-t); C = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for s in range(4):
        (i0, j0), (i1, j1) = C[s], C[(s+1) % 4]; e0, e1 = A(i0, j0, g0), A(i1, j1, g0); t0, t1 = A(i0, j0, g1), A(i1, j1, g1); L = np.hypot(*(e1-e0)); nu = round(L/.95); nv = 11
        def paint(i, j, nu=nu): p = (i-nu/2) % 12; m = abs(p-6)+abs(j-5); return YE if j in (0, nv-1) or 4.4 < m < 5.6 else WH if m < 1.2 else BL if 1.2 < m < 2.4 else G2 if (i+j) % 3 == 0 else G
        k.tiles((e0[0], h0, e0[1]), (e1[0], h0, e1[1]), (t1[0], h1, t1[1]), (t0[0], h1, t0[1]), nu, nv, paint); k.beam((e0[0], h0, e0[1]), (t0[0], h1, t0[1]), .5, .4, YE); k.beam((t0[0], h1, t0[1]), (t1[0], h1, t1[1]), .55, .5, YE); k.turned(t0[0], t0[1], h1, [(.5, 0), (.7, .5), (.4, .9), (.55, 1.5), (.2, 2.2), (0, 2.6)], (.80, .58, .18), 8)
    top = Polygon([tuple(A(i, j, g1)) for i, j in C]); k.flat(top.buffer(-6.), h1-5.5, (.55, .60, .60)); ring = top.difference(top.buffer(-6.)); k.flat(ring, h1-.6, (.36, .38, .37)); k.slab(top.buffer(-6.), h1-5.5, h1-.6, W, False); k.flat(P.buffer(-.1).difference(top.buffer(6.4)), y+H+.15, (.5, .5, .48))


def madach(k):
    hole, low, P = got[MADACH]; x, z = hole.centroid.coords[0]; y = min(k.ground(*q) for q in hole.exterior.coords); d = AXIS[1]-AXIS[0]; d = d/np.hypot(*d); n = np.array([-d[1], d[0]]); S = (.80, .74, .62); c = np.array([x, z])
    s = [float((np.array(q)-AXIS[0]) @ d) for q in hole.exterior.coords]; near, far = min(s), max(s); w, spring, top, crown = 6.9, 8.2, 15.3, 14.9; u0 = 0.
    A = AXIS[0]+d*near; B = AXIS[0]+d*far; arc = [(w*math.cos(t), spring+(crown-spring)*math.sin(t)) for t in np.linspace(0, math.pi, 25)]; f, b = Front(A, n, 1, y, -d), Front(B, n, 1, y, d)
    for F in (f, b):
        for (u, v), (u2, v2) in zip(arc, arc[1:]): k.quad(F(u, v, .02), F(u2, v2, .02), F(u2, top+.2, .02), F(u, top+.2, .02), BRICK)
        ring = [(q[0]*1.17, spring+(q[1]-spring)*1.17) for q in arc]
        for p, q, q2, p2 in zip(arc, arc[1:], ring[1:], ring): k.quad(F(*p, .28), F(*q, .28), F(*q2, .28), F(*p2, .28), S); k.quad(F(*p2, .28), F(*q2, .28), F(*q2, 0), F(*p2, 0), S); k.quad(F(*p, .28), F(*q, .28), F(*q, 0), F(*p, 0), S)
        for m in (-1, 1): k.box(F, *sorted((m*w, m*(w+1.15))), 0, spring, 0, .28, S); k.box(F, *sorted((m*(w-.05), m*(w+1.4))), spring-.45, spring, 0, .45, S)
    for (u, v), (u2, v2) in zip(arc, arc[1:]): k.quad(f(u, v), f(u2, v2), (B[0]+n[0]*u2, y+v2, B[1]+n[1]*u2), (B[0]+n[0]*u, y+v, B[1]+n[1]*u), (.72, .67, .58))      # the vault
    for q in low: k.flat(q, k.ground(*q.centroid.coords[0])+6.35, (.66, .62, .55))
    H = 23.8      # the top storeys over the arch: round windows in a row and a pale edge
    for F in (f,): [k.arch(F, u, H-4.1, 1.5, 3., trim=S, t=.22, e=.25, n=7, sill=False) for u in np.arange(-11, 11.1, 2.75)]; k.box(F, -13, 13, H-4.9, H-4.6, 0, .9, S, True); k.balustrade(F, -13, 13, H-4.6, .8, .9, IRON, .4); k.box(F, -14, 14, H-.2, H+.5, -.4, .5, S, True)
def markets(k):
    for i in MARKETS:
        houses, mid = got[i]; roof = k.at[i]; Q = np.array(mid.minimum_rotated_rectangle.exterior.coords)[:4]; e = [np.hypot(*(Q[1]-Q[0])), np.hypot(*(Q[2]-Q[1]))]; j = int(e[1] > e[0]); d = (Q[(j+1) % 4]-Q[j])/e[j]; L, W = e[j], e[1-j]; c = Q.mean(0); r = next(q[1] for q in roof if abs(q[0].area-mid.area) < 5); y = r['y']; top = r['h']+r['rh']
        f = Front(c-d*L/2, d, L, y); w = min(W*.16, 4.5)      # the raised middle with its windows
        k.box(f, 1.5, L-1.5, top-1.6, top+1.7, -w, w, (.55, .57, .57)); k.saddle(f, 1.2, L-1.2, -w-.4, w+.4, top+1.7, 1.5, (.40, .43, .45), 'u', (.55, .57, .57))
        for s in (-1, 1): F = Front(c-d*L/2+f.o*s*w, d, L, y, f.o*s); [k.panel(F, u, min(u+2.6, L-2), top-.7, top+1.4, .04, (.45, .53, .56)) for u in np.arange(2.2, L-3, 3.)]
        for P, E in houses if i != KLAUZAL else []:      # the gate: a tall round arch in a porch of stone
            a, b = np.array(E[0], float), np.array(E[1], float); m = (a+b)/2; q = np.array(P.centroid.coords[0]); o = m-q; F = max(k.sides(P, y, 3.), key=lambda F: F.L*float(F.o @ (o/np.hypot(*o)) > .85)); u = F.L/2; col = SAND
            k.box(F, u-3.4, u+3.4, -.2, 7.4, 0, .45, col); k.box(F, u-3.7, u+3.7, 7.4, 7.9, 0, .7, PALE); k.arch(F, u, 0, 3.8, 5.9, (.24, .15, .09), PALE, .45, .5, 14, bars=1, sill=False); k.gable(F, u, 7.9, 6.6, 1.6, col, 0, .5, PALE)
            for s in (-1, 1): p = F(u+s*2.75, 3.2, .75); k.turned(p[0], p[2], p[1], [(.08, 0), (.24, .25), (.2, .8), (.05, 1.)], IRON, 6)
            for v in (4.6, E[4]-3.4-.4): k.box(F, 0, F.L, v, v+.28, 0, .22, PALE)      # the mapped height holds the roof, 3.4 m

