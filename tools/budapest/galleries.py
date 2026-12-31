"""Open access galleries (fuggofolyoso) round the yards of old tenements: on every floor above the ground a narrow walk on brackets with an iron railing, from which one enters the flats.
Mapped: the outlines of houses and yards, storeys where the map has them. Guessed: that a house has galleries at all (nine of ten old houses with at least three storeys round a closed yard, half of the
two-storeyed ones), that they run along all its walls there, their width (1.15 m, 0.9 m in narrow yards), which walls have flat doors. No galleries in shafts and slots under 3.5 m, on houses made by
hand, schools, hospitals, hotels and the like. The heights are only known in bake_city.gd (storeys of the window pattern), so this module writes the plan of the walks into buildings.json, 'gl':
[triangles, railings, stretches of wall behind them, width of the walk at each stretch]; facade_detail.gd adds brackets, doors and flower boxes near the camera.
Yards with galleries also get a paved floor (three of five) and, from 90 m2, a bed with bushes and sometimes a tree in the middle (four of ten): guessed, after photographs."""
import re
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from fencing import dice
HOMES = {'yes', 'apartments', 'residential', 'house', 'mixed', 'commercial', 'retail', 'dormitory'}
OTHER = re.compile('iskola|gimn|óvoda|egyetem|kollég|kórház|klinik|rendel|múzeum|palota|kastély|templom|színház|hotel|hostel|szálló|bank|minisz|önkorm|rendőr|hivatal|fürdő|csarnok|bíróság|laktanya', re.I)


PAVED = []; BUSHES = []; TREES = []; KERB, SOIL = (.47, .45, .41), (.36, .28, .20)


def homes(b, i): return b['s'] == 1 and not b['part'] and not b['m'] and not b.get('big') and b['t'] in HOMES and b['f'] >= 2 and b['h'] > 6 and not 1945 < (b['yr'] or 0) and not OTHER.search(b['n'] or '') and dice(b['id'], 881) < (.9 if b['f'] >= 3 else .5)
def lines(b, ring, e, edge):
    """the walls of a house that look into the yard, neighbouring ones joined"""
    c = np.reshape(ring, (-1, 2)); n = len(c); ok = [e[k] != 2 and np.hypot(*(c[(k+1) % n]-c[k])) > .3 and edge.distance(Point((c[k]+c[(k+1) % n])/2)) < .3 for k in range(n)]
    if not any(ok): return []
    if all(ok): return [LineString([*c, c[0], c[1]])]
    k0 = next(k for k in range(n) if ok[k] and not ok[k-1]); out = []; run = []
    for j in range(n):
        k = (k0+j) % n
        if ok[k]: run = run or [c[k]]; run.append(c[(k+1) % n])
        elif run: out.append(LineString(run)); run = []
    return out+([LineString(run)] if run else [])
def bed(g, yard, w):
    """a kerb of stone round soil, bushes and perhaps a small tree"""
    s, ground = g['props'], g['ground']; P = max(shapely.get_parts(yard.buffer(-(w+1.9), join_style='mitre')), key=lambda q: q.area, default=None)
    if P is None or P.area < 9: return 0
    P = shapely.geometry.polygon.orient(Polygon(P.exterior).simplify(.2), 1); I = P.buffer(-.16, join_style='mitre')
    if P.area > 160 or I.geom_type != 'Polygon' or I.is_empty: return 0
    y = max(ground(*q) for q in P.exterior.coords); lo = min(ground(*q) for q in P.exterior.coords)-.3; n0 = len(s.v)
    for a, b in zip(P.exterior.coords, P.exterior.coords[1:]): s.quad((a[0], lo, a[1]), (b[0], lo, b[1]), (b[0], y+.36, b[1]), (a[0], y+.36, a[1]), KERB)
    for a, b in zip(I.exterior.coords, I.exterior.coords[1:]): s.quad((a[0], y+.2, a[1]), (b[0], y+.2, b[1]), (b[0], y+.36, b[1]), (a[0], y+.36, a[1]), KERB)
    for q, h, c in ((P.difference(I), .36, KERB), (I, .24, SOIL)):
        for t in g['cdt'](q): s.tri(*[(p[0], y+h, p[1]) for p in t], c)
    s.mark(n0, .3); x0, z0, x1, z1 = I.bounds; k = int(abs(x0)*7+abs(z0)*13); inner = I.buffer(-.3)
    if inner.is_empty: return 1
    for j in range(int(I.area/1.7)+2):
        p = Point(x0+(x1-x0)*dice(k, j, 3), z0+(z1-z0)*dice(k, j, 4))
        if inner.contains(p): BUSHES.append((p.x, p.y, .5+.55*dice(k, j, 5)))
    if I.area > 14 and dice(k, 6) < .5: c = inner.representative_point(); TREES.append((c.x, c.y, .45+.25*dice(k, 7)))
    return 1
def build(g):
    rec, cdt = g['rec'], g['cdt']; G = [Polygon(np.reshape(b['r'][0], (-1, 2)), [np.reshape(h, (-1, 2)) for h in b['r'][1:]]).buffer(0) for b in rec]; at = [i for i, b in enumerate(rec) if homes(b, i)]; n = m = beds = 0; [q.clear() for q in (PAVED, BUSHES, TREES)]
    if not at: return
    U = unary_union([q.buffer(.15, join_style='mitre') for q, b in zip(G, rec) if not b['part']]); T = STRtree([G[i] for i in at])
    for p in shapely.get_parts(U):
        for r in getattr(p, 'interiors', ()):
            yard = Polygon(r).buffer(.15, join_style='mitre')
            if not 14 < yard.area < 1300: continue
            free = yard.buffer(-1.75, join_style='mitre').buffer(1.76, join_style='mitre')      # without its slots
            if free.is_empty: continue
            w = 1.15 if not yard.buffer(-2.7).is_empty else .9; edge = yard.boundary; lived = False
            for j in T.query(yard, predicate='dwithin', distance=.3):
                b = rec[at[j]]; L = [l for ring, e in zip(b['r'], b['e']) for l in lines(b, ring, e, edge)]
                if sum(l.length for l in L) < 4: continue
                P = unary_union([l.buffer(w, cap_style='flat', join_style='mitre') for l in L]).intersection(free).difference(G[at[j]]).buffer(-.25, join_style='mitre').buffer(.25, join_style='mitre').intersection(yard).simplify(.03)
                gl = b.get('gl') or [[], [], [], []]
                for q in shapely.get_parts(P):
                    if q.geom_type != 'Polygon' or q.area < 2.5: continue
                    rail = []
                    for c in (q.exterior, *q.interiors):
                        c = np.array(c.coords)
                        for a, d in zip(c, c[1:]):
                            if np.hypot(*(d-a)) > .15 and edge.distance(Point((a+d)/2)) > .12: rail += [*a, *d]
                    if len(rail) < 4: continue
                    gl[0] += [v for t in cdt(q) for s in t for v in s]; gl[1] += rail; near = q.buffer(.08)
                    for l in L:
                        c = np.array(l.coords)
                        for a, d in zip(c, c[1:]):
                            s = LineString([a, d]).intersection(near)
                            for s in shapely.get_parts(s):
                                if s.geom_type == 'LineString' and s.length > .8: gl[2] += [*s.coords[0], *s.coords[-1]]; gl[3].append(w)      # a house may have yards of two widths
                    m += sum(np.hypot(rail[k+2]-rail[k], rail[k+3]-rail[k+1]) for k in range(0, len(rail), 4))*max(b['f']-1, 1)
                if gl[0]: n += 'gl' not in b; b['gl'] = gl; lived = True
            if not lived or not g.get('props'): continue
            k = int(abs(yard.centroid.x)*3+abs(yard.centroid.y)*7)
            if dice(k, 1) < .6: PAVED.append(yard.buffer(.4))
            if yard.area > 90 and dice(k, 2) < .42: beds += bed(g, yard, w)
    for b in rec:
        if 'gl' in b: b['gl'] = [[round(float(v), 2) for v in q] for q in b['gl'][:3]]+[b['gl'][3]]
    print('galleries on', n, 'of', len(at), 'old houses,', round(m/1000), 'km, paved yards', len(PAVED), 'beds', beds)
