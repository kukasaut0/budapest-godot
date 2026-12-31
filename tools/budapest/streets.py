"""Street layer and roof clutter: pavements with kerbs, markings, parked cars, furniture, fences, chimneys, dormers.
Called from build_data.py with its globals; writes street_v/street_a, fence_v/fence_a and inst.bin."""
import contextlib, io, json, math, multiprocessing, pickle, flatroofs, parking, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from collections import Counter
import numpy as np, shapely
from scipy.spatial import cKDTree
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import airplan, clearway, corners, crowns, memorials, drape, extras, fencing, fields, flowerbeds, fronts, smallways, treekinds, island, kerbs, lanes, memento, memo, meshio, parliament, treerows, pest, ruins, skyline, southbuda, trolley, xmas
from lamps import Lamps
from region import BLOCK, CORE, seed
KINDS = ['car', 'hatch', 'van', 'bench', 'bin', 'bike', 'shelter', 'fountain', 'bollard', 'statue', 'signal', 'chimney', 'dormer', 'vent', 'lift', 'tpole', 'lamp', 'turret', 'cafe', 'column', 'grate', 'grave_a', 'grave_b', 'grave_c', 'grave_d', 'pylon1', 'pylon2', 'pylon3', 'pole', 'lvpole', 'trpole', 'portal', 'mast', 'armlamp', 'wirelamp', 'parklamp', 'xcross', 'xsaltire', 'xarm', 'railsig', 'raildwarf', 'buffer', 'kmstone', *extras.KINDS, *flatroofs.KINDS, 'lvwood', 'lvsteel', 'polelat', 'polelamp', 'spanpole', 'stake', 'blooms', *xmas.KINDS, 'gantry', 'ganthang']
WALK, ROAD = .34, .21
TREES = []; BUSHES = []
def tri_tile(a):   # worker: clip to one tile, thin, triangulate
    p, b, step = a; out = []
    for q in getattr(p.intersection(b), 'geoms', [p.intersection(b)]):
        if q.geom_type == 'Polygon' and q.area > .05: out += meshio.triangles(shapely.segmentize(q, step))
    return out
from railways import trambeds, lawns
NEED = ('hgt', 'x0', 'z0', 'x1', 'z1', 'CELL', 'NX', 'NZ', 'WORLD', 'decks', 'G', 'river', 'TRENCH_OPEN', 'roads', 'rec', 'green_u', 'raw_nodes', 'rlv', 'tree_nodes', 'lakes')      # for traffic.py, details.py, gardens.py and check.py
CARS = ('car', 'hatch', 'van')
BIG = dict(trolleys=(2.4, 1.1), shelter=(1.9, .6), pavilion=(1.6, 1.6), fuelpump=(.9, .4), taxi=(.85, 2.1), stall1=(1.4, 1.1), stall2=(1.4, 1.1))      # half sizes along and across the front of things that are more than a post
TALL = dict(lamp=4.6, mast=8.9, armlamp=7.3, parklamp=3.9, tpole=7.5, trpole=7.5)
ABOVE = (*flatroofs.ON_ROOF, 'grate', 'wirelamp', 'polelamp')      # ABOVE: on roofs, over the street or level with it
def clear(inst, street, long=2.25, wide=1.02):
    """no lamp or post inside a parked car: cars at the kerb (street: their places) roll on or back to a free place, the others go"""
    from scipy.spatial import cKDTree
    k = inst[:, 0].astype(int); car = np.isin(k, [KINDS.index(n) for n in CARS]); post = ~car & ~np.isin(k, [KINDS.index(n) for n in ABOVE if n in KINDS]); gone = np.zeros(len(inst), bool); rolled = 0
    if not car.any() or not post.any(): return inst
    pts = [inst[post][:, [1, 3]].astype(float)]
    for n, (a, b) in BIG.items():
        for q in inst[k == KINDS.index(n)] if n in KINDS else (): u, v = np.array([math.cos(q[4]), -math.sin(q[4])]), np.array([math.sin(q[4]), math.cos(q[4])]); pts.append(q[[1, 3]].astype(float)+np.array([u*a*i+v*b*j for i in (-1, -.5, 0, .5, 1) for j in (-1, 0, 1)]))
    P = cKDTree(np.concatenate(pts)); c = np.flatnonzero(car); A = cKDTree(inst[c][:, [1, 3]].astype(float)); where = inst[c][:, [1, 3]].astype(float)
    def hit(p, f):
        d = P.data[P.query_ball_point(p, 2.6)]-p; return len(d) and bool(((np.abs(d@f) < long) & (np.abs(d@np.array([f[1], -f[0]])) < wide)).any())
    for i, near in enumerate(P.query_ball_point(where, 2.6)):
        if not near: continue
        q = inst[c[i]]; f = np.array([math.sin(q[4]), math.cos(q[4])])
        if not hit(where[i], f): continue
        gone[c[i]] = True
        if (round(float(q[1]), 2), round(float(q[3]), 2)) not in street: continue
        others = [j for j in A.query_ball_point(where[i], 9.) if j != i and not gone[c[j]]]
        for m in (.8, -.8, 1.6, -1.6, 2.4, -2.4):
            p = where[i]+f*m
            if hit(p, f) or any(math.dist(p, where[j]) < 4.9 for j in others): continue
            inst[c[i], 1:4] = p[0], q[2]+math.tan(q[5])*m if abs(q[5]) < .5 else q[2], p[1]; where[i] = p; gone[c[i]] = False; rolled += 1; break
    print('cars rolled off a post', rolled, 'taken away', int(gone.sum())); return inst[~gone]


def sure(op, other):
    """an overlay that GEOS gives up on at full precision is done again on a grid of a millimetre"""
    try: return op(other)
    except shapely.errors.GEOSException: return op(other, grid_size=.001)


def verges(g, idx, roads, thin, side):
    """{street: width of the strip of grass between carriageway and pavement} among family houses, where the houses stand far enough back"""
    T = STRtree(g['G']); out = {}
    for i in idx:
        r, l = roads[i], thin[i]
        if r['k'] in ('ped', 'main') or r.get('mk') == 2 or r['w'] > 8.5 or l.length < 14 or (r.get('pk') or {}).get('o') in ('perpendicular', 'diagonal') or not any(side[i]) or not g['LAND'].is_low(shapely.get_coordinates(l.interpolate(np.linspace(.1, .9, 5), normalized=True))).mean() > .7: continue
        near = T.query_nearest(l, max_distance=14, return_distance=True, all_matches=False)[1]; room = (float(near[0]) if len(near) else 14.)-r['w']/2-1.35-.9
        if room >= 1.: out[i] = min(room, 1.9)
    return out


def aside(T, blocked):
    """trees that stand in the narrow pavement behind a strip of grass step into the strip: the pavement's place is a guess, a trunk in the middle of it is surely wrong"""
    S = getattr(build, 'strips', None)
    if not T or not S or build.walk is None: return T
    P = np.array([t[:2] for t in T], float); on = np.unique(crowns.pieces(build.walk.geometries).query(shapely.points(P), predicate='within')[0]); tree = STRtree([l for l, *_ in S]); new = {}
    for j in on:
        q = Point(P[j]); k = tree.query_nearest(q, max_distance=9., all_matches=False)
        if not len(k): continue
        l, hw, right, left = S[k[0]]; s = l.project(q); a, b, c = (np.array(l.interpolate(v).coords[0][:2]) for v in (max(s-.5, 0), min(s+.5, l.length), s)); d = (b-a)/max(np.hypot(*(b-a)), 1e-6); m = np.array([-d[1], d[0]]); o = float((P[j]-c) @ m); w = right if o > 0 else left
        if w and hw+w-.2 < abs(o) < hw+w+2.: new[j] = c+m*math.copysign(hw+w*.5, o)
    bad = blocked(np.array(list(new.values()))) if new else ()      # at a junction the strip ends in the other street
    for (j, p), b in zip(new.items(), bad):
        if not b: T[j] = (*p, *T[j][2:])
    print('trees moved from a narrow pavement into its strip of grass', len(new)-int(np.sum(bad))); return T


def clear_of_trunks(g, T):
    """a parked car gives way to a trunk: cars are set out before the measured trees are planted"""
    f = g['OUT']/'inst.bin'
    if not T or not f.exists(): return
    a = np.fromfile(f, np.float32).reshape(-1, 8); i = np.flatnonzero(np.isin(a[:, 0], [KINDS.index(c) for c in CARS]))
    if not len(i): return
    at = a[i][:, [1, 3]].astype(float); d = 2.0*np.stack([np.sin(a[i, 4]), np.cos(a[i, 4])], 1).astype(float)
    hit = np.unique(STRtree(shapely.points(np.array([t[:2] for t in T], float))).query(shapely.linestrings(np.stack([at-d, at+d], 1)), predicate='dwithin', distance=1.0)[0])
    np.delete(a, i[hit], 0).tofile(f); print('parked cars that stood in a trunk, taken away', len(hit))


def pits(g, T, kind=()):
    """a square of open soil round every tree that stands in a pavement beside the street, stakes round the young ones up to 9 m from it; called when the trees are planted (build_data.py)"""
    clear_of_trunks(g, T)
    if not T or getattr(build, 'walk', None) is None: return
    P = np.array([t[:2] for t in T], float); q = shapely.points(P); on = np.zeros(len(P), bool); on[crowns.pieces(build.walk.geometries).query(q, predicate='within')[0]] = True; i = np.flatnonzero(on); i = i[np.unique(crowns.pieces(g['polys'](g['DRIVE']), 3.2).query(q[i], predicate='within')[0])]
    k = np.asarray(kind, float); tall = np.array(treekinds.HEIGHT)[(k//8).astype(int)]*(k % 8) if len(k) else np.full(len(P), 99.); leafy = ~np.isin((k//8).astype(int), [treekinds.K[n] for n in ('spruce', 'pine', 'cypress', 'shrub', 'fruit', 'globe')]) if len(k) else on
    j = np.flatnonzero((tall > 2.) & (tall < 5.2) & leafy); j = j[np.unique(crowns.pieces(g['polys'](g['DRIVE']), 9.).query(q[j], predicate='within')[0])] if len(j) else j; rows = [(KINDS.index('stake'), P[a, 0], g['ground'](*P[a])+(WALK if on[a] else 0.), P[a, 1], a*2.4 % 6.28, 0., 1., (a*.618) % 1) for a in j if a*.7548 % 1 < .85]; print('young trees with stakes', len(rows))
    L = [LineString(np.reshape(r['p'], (-1, 2))) for r in g['roads'] if r['k'] in ('main', 'minor')]; k = STRtree(L).nearest(q[i]) if len(i) else ()
    if not len(i) and not rows: return
    for a, b in zip(i, k): s = L[b].project(q[a]); u, v = L[b].interpolate(max(0, s-1)), L[b].interpolate(s+1); rows.append((KINDS.index('grate'), P[a, 0], g['ground'](*P[a])+WALK, P[a, 1], math.atan2(v.x-u.x, v.y-u.y), 0., 1., (a*.618) % 1))
    f = g['OUT']/'inst.bin'; np.concatenate([np.fromfile(f, np.float32).reshape(-1, 8), np.asarray(rows, np.float32)]).tofile(f); print('tree pits', len(rows))


def build(g):
    pickle.dump({**{k: g[k] for k in NEED}, 'kept': [dict(g=i['g']) for i in g['kept']]}, open(g['SRC']/'streets_cache.pkl', 'wb'))
    OUT, SRC, ground, polys, cdt, proj, ln, num, WORLD, decks, G, river = (g[k] for k in ('OUT', 'SRC', 'ground', 'polys', 'cdt', 'proj', 'ln', 'num', 'WORLD', 'decks', 'G', 'river'))
    roads, rec, final, green_u = g['roads'], g['rec'], g['final'], g['green_u']; rng = np.random.default_rng(seed(11)); inst = []
    LAND = g.get('LAND')      # among gardens the pavement does not run to the houses
    lines = [LineString(np.reshape(r['p'], (-1, 2))) for r in roads]; thin = [l.simplify(.12) for l in lines]; idx = [i for i, r in enumerate(roads) if r['k'] != 'tram' and not r['br']]
    deck_u = unary_union([d['poly'].buffer(1) for d in decks]); flat = [i for i in idx if ground(*lines[i].centroid.coords[0]) < 34]
    hole = g['TRENCH_OPEN']; around = hole.buffer(.3); shapely.prepare(around)      # underpasses, dips.py
    # tracks lie a little lower than pavements: between two carriageways, and wherever else they leave the street, the pavement stops at their bed
    tracks = [thin[i] for i, r in enumerate(roads) if r['k'] == 'tram' and not r['br']]+[q['l'].simplify(.12) for q in (g['RAILS'].T if g.get('RAILS') else ()) if 'fly' not in q]
    side = [(r['sw'][1], r['sw'][0]) if 'sw' in r and r.get('mk') != 2 else (0., 0.) if r.get('mk') == 2 else (1.8, 1.8) for r in roads]      # width of the pavement right and left (kerbs.py)
    GAP = verges(g, idx, roads, thin, side) if LAND else {}; ROWS = treerows.find(g, idx, roads, thin, side, GAP); BRIDGE = treerows.paved(g) if ROWS else Polygon(); shapely.prepare(BRIDGE)
    def beside(i, w):
        """the street with a strip w(width of the pavement) wide on each side that has a pavement"""
        hw = roads[i]['w']/2; (a, b), l = side[i], thin[i]
        if 'h' in roads[i] and min(roads[i]['h']) < hw-.05 and not (w is not None and (i in GAP or i in ROWS)): return unary_union([lanes.band(roads[i], sg, w(q)) for sg, q in ((1, a), (-1, b)) if q] or [Polygon()])      # narrower where a lane opens
        if i in GAP and w is not None: v = GAP[i]; return unary_union([l.buffer(sg*(hw+v+min(w(q), 1.35)), single_sided=True, quad_segs=4) for sg, q in ((1, a), (-1, b)) if q] or [Polygon()]).difference(l.buffer(hw+v, quad_segs=4))
        if i in ROWS and w is not None: return treerows.beside(l, hw, (a, b), ROWS[i], w, BRIDGE)
        if a and b and abs(a-b) < .05: return l.buffer(hw+w(a), quad_segs=4)
        return unary_union([l.buffer(sg*(hw+w(q)), single_sided=True, quad_segs=4) for sg, q in ((1, a), (-1, b)) if q] or [Polygon()])      # z runs south, so shapely's left is the right-hand side
    def joined(P):
        P = list(P); return unary_union([unary_union([p for p, i in zip(P, idx) if side[i][0] == side[i][1]]), unary_union([p for p, i in zip(P, idx) if side[i][0] != side[i][1]]).buffer(.6, quad_segs=2).buffer(-.6, quad_segs=2)])      # one-sided strips of a bend that is cut into several ways
    e = smallways.extra(g, 'g'); ISLES = [p.buffer(0) for q in e if q['type'] == 'way' and q['tags'].get('area:highway') == 'traffic_island' and len(q['geometry']) > 3 for p in [Polygon(ln(q['geometry']))] if .8 < p.area < 1500 and p.intersects(WORLD)]
    TURN = [(*proj(q['lat'], q['lon']), num(q['tags'].get('diameter')) or 0) for q in e if q['type'] == 'node' and q['tags'].get('highway') == 'turning_circle']; TURN = [q for q in TURN if WORLD.buffer(20).contains(Point(q[:2]))]
    def rounds(buf, stay):
        """room to turn at the end of a street: [(area beside the carriageway, street)]; 11 m across where the map gives no size, less between houses"""
        out = []; ks = list(buf); t = STRtree([thin[i] for i in ks]); gt = STRtree(G)
        for x, z, dia in TURN:
            p = Point(x, z); j = t.query(p, predicate='dwithin', distance=.6)
            if not len(j): continue
            i = ks[j[0]]; h = gt.query_nearest(p, max_distance=12, return_distance=True, all_matches=False)[1]; r = min(dia/2 if dia else max(roads[i]['w']/2+2.2, 5.5), float(h[0])-.6 if len(h) else 99)
            if r > roads[i]['w']/2+.4: a = p.buffer(r, quad_segs=8).difference(unary_union([buf[ks[k]] for k in j])).difference(stay); out += [(q, i) for q in polys(a) if q.area > .5]
        return out
    def plan():
        buf = {i: thin[i].buffer(roads[i]['w']/2, quad_segs=4) for i in idx if roads[i]['k'] != 'ped'}
        for i in buf:      # as wide as planned (roadplan.py), or widening towards a wider street (lanes.py)
            if 'h' in roads[i]: buf[i] = lanes.area(roads[i]); continue
            if 'tp' not in roads[i]: continue
            t = np.unique(np.r_[np.arange(0, lines[i].length, 2.5), lines[i].length]); c = shapely.get_coordinates(shapely.line_interpolate_point(lines[i], t)); d = np.gradient(c, axis=0); o = np.stack([-d[:, 1], d[:, 0]], 1)/np.maximum(np.hypot(*d.T), 1e-6)[:, None]*lanes.half_widths(roads[i], t)[:, None]
            buf[i] = unary_union([buf[i], Polygon(np.r_[c+o, (c-o)[::-1]]).buffer(0)])
        cnt = Counter(tuple(np.round(p, 1)) for r in g['raw_nodes'] for p in r)
        stay = unary_union([deck_u, river.buffer(1), around, *[l.buffer(1.6) for l in tracks]]); fil = corners.rounding(buf, roads, [p for p, n in cnt.items() if n > 1], G, stay); fil = list(fil)+rounds(buf, stay)
        drive = unary_union([*buf.values(), *[p.buffer(.03) for p, _ in fil]])
        ped = unary_union([thin[i].buffer(roads[i]['w']/2, quad_segs=4) for i in idx if roads[i]['k'] == 'ped']).difference(drive)
        walk = joined([beside(i, lambda q: q) for i in idx]); shapely.prepare(walk); walk = unary_union([walk, *[p.buffer(1.7, quad_segs=3) for p, _ in fil if walk.intersects(p)]])      # the pavement goes round the corner
        near = unary_union([G[j].buffer(8.5, quad_segs=1) for j in np.unique(STRtree(G).query(polys(drive), predicate='dwithin', distance=7.5)[1])]) if len(G) else Polygon()      # only where a facade stands near the street
        wide = unary_union([beside(i, lambda q: 6.) for i in flat if roads[i]['k'] != 'ped' and roads[i].get('mk') != 2 and not (LAND and LAND.is_low(shapely.get_coordinates(lines[i].centroid))[0])]).difference(green_u.buffer(.5)).intersection(near)   # city pavements run to the facades
        walk = walk.union(wide).difference(unary_union([drive, ped, deck_u, river.buffer(1)])).buffer(-.1, quad_segs=1).buffer(.1, quad_segs=1); drive = drive.simplify(.06); walk = walk.simplify(.06).difference(drive)
        walk, drive, ped = (q.difference(around) for q in (walk, drive, ped)); walk = walk.difference(drive)
        if ISLES: isles = unary_union(ISLES).intersection(drive.buffer(1.)).difference(stay); drive = drive.difference(isles); walk = walk.union(isles)      # raised islands in the carriageway
        bed = unary_union([l.buffer(1.42, cap_style='flat') for l in tracks]).buffer(.4, quad_segs=2).buffer(-.4, quad_segs=2).difference(drive.buffer(.2, quad_segs=3)); shapely.prepare(bed); under = sure(walk.intersection, bed); walk = sure(walk.difference, bed); under = under.buffer(.12, quad_segs=1).difference(drive)
        kerb = walk.intersection(drive.buffer(.2, quad_segs=3)); slab = walk.difference(kerb); return drive, ped, walk, kerb, slab, under, fil
    drive, ped, walk, kerb, slab, under, fil = memo.once(CORE and not LAND, 'pavement', (ISLES, repr(TURN), repr(sorted(ROWS.items())), BRIDGE, memo.source(treerows.__file__), memo.code(beside, joined, rounds, sure, polys), memo.source(corners.__file__), g['raw_nodes'].__repr__(), thin, tracks, G, memo.source(lanes.__file__), [[r['w'], r['k'], r['br'], r.get('mk'), r.get('sw'), r.get('tp'), r.get('h'), r.get('mt')] for r in roads].__repr__(), idx.__repr__(), flat.__repr__(), deck_u, river, green_u, hole), plan)
    g['DRIVE'] = drive; (OUT/'turns.wkb').write_bytes(shapely.to_wkb(shapely.MultiPolygon([q for p, _ in fil for q in polys(p) if q.area > .02])))      # rounded corners and turning places: roadway beyond the straight edges, for citymap.py and trafficlights.py
    v, att = [], []    # att: u, v, half width, kind, paint
    def tri(q, kind, paint=0., uv=None, hw=3.):
        a, b, c = q
        if (b[0]-a[0])*(c[2]-a[2])-(b[2]-a[2])*(c[0]-a[0]) < 0: q = (a, c, b); uv = uv and (uv[0], uv[2], uv[1])
        for i, p in enumerate(q): v.extend(p); att.extend((*(uv[i] if uv else (0, 0)), hw, kind, paint))
    tiles = [box(x, z, x+125, z+125) for x in np.arange(g['x0'], g['x1'], 125) for z in np.arange(g['z0'], g['z1'], 125)]
    land = drape.Ground(g['hgt'], g['x0'], g['z0'], g['CELL'])
    def surface(poly, kind, lift, hw=3.):      # hw 5: a square, paved with slabs (road.gdshader)
        ps = np.array(polys(poly), object); a, k = STRtree(ps).query(tiles, predicate='intersects')
        jobs = [(ps[j], tiles[i], 11 if ground(*tiles[i].centroid.coords[0]) < 34 else 6.5) for i, j in zip(a, k)]
        with ProcessPoolExecutor(6, mp_context=multiprocessing.get_context('fork')) if CORE else contextlib.nullcontext() as ex:      # blocks are built side by side already
            for part in ex.map(tri_tile, jobs, chunksize=40) if CORE else map(tri_tile, jobs):
                for q in land.cut(np.array(part)[:, :, :2]) if len(part) else (): tri([(x, ground(x, z)+lift, z) for x, z in q.tolist()], kind, hw=hw)
    surface(slab, 3., WALK); surface(kerb, 7., WALK+.012); LAWN = memo.once(CORE, 'lawn', (drive, ped, walk, under, deck_u, river, around, repr(sorted(ROWS.items())), [thin[i] for i in ROWS], repr([roads[i]['w'] for i in ROWS]), [q['l'] for q in (g['WAYS'].W if g.get('WAYS') else ())], repr([q['w'] for q in (g['WAYS'].W if g.get('WAYS') else ())]), memo.code(treerows.lawn)), lambda: treerows.lawn(g, ROWS, roads, thin, unary_union([drive, ped, walk, under, deck_u, river, around]))); surface(LAWN, 625., WALK-.03) if not LAWN.is_empty else None      # 625: kind 1, surface 4 = grass (road.gdshader)
    if ROWS: print('streets with trees in a strip of grass', len(ROWS), 'ha %.1f' % (LAWN.area/1e4))
    for kd in (0., 1., 2., 6.):      # the rounded corners of the carriageway, in the paving of the street beside them
        F = [p.buffer(.06, quad_segs=1) for p, i in fil if kd == (6. if roads[i].get('sf') in ('sett', 'cobblestone', 'unhewn_cobblestone') else 0. if roads[i]['k'] == 'main' else 2. if str(roads[i].get('sf')).startswith('paving_stones') else 1.)]
        if F: surface(unary_union(F), kd, ROAD+(.008 if kd == 0. else -.022))
    walk_t = STRtree(polys(walk)); shapely.prepare(walk_t.geometries); other = unary_union([deck_u.buffer(.5), hole.buffer(1.2), under.buffer(.3), ped.buffer(.2), river]); shapely.prepare(other); inner = WORLD.buffer(-.4); shapely.prepare(inner)
    pave = np.asarray(g['im'])[:, :, :3].astype(int); mpp = (g['x1']-g['x0'])/pave.shape[1]; km = [0., 0.]
    mud = STRtree([lines[i].buffer(roads[i]['w']/2+.3) for i in idx if 'so' in roads[i]])
    def bare(q):      # is the ground there painted as paved?
        i = np.clip(((q[:, 1]-g['z0'])/mpp).astype(int), 0, pave.shape[0]-1); j = np.clip(((q[:, 0]-g['x0'])/mpp).astype(int), 0, pave.shape[1]-1); return np.abs(pave[i, j]-(126, 121, 112)).sum(1) < 24
    for p in polys(drive):
        for ring in [(q := shapely.geometry.polygon.orient(p, 1)).exterior, *q.interiors]:
            cc = land.along(shapely.segmentize(ring, 11 if ground(*ring.coords[0]) < 34 else 6.5).coords); s = 0
            cq = np.array([c[:2] for c in cc], float); d = np.diff(cq, axis=0); ln_ = np.maximum(np.hypot(*d.T), 1e-6); d /= ln_[:, None]; o = np.column_stack([d[:, 1], -d[:, 0]]); mid = shapely.points((cq[:-1]+cq[1:])/2)
            kb = np.zeros(len(d), bool); kb[np.unique(walk_t.query(mid, predicate='dwithin', distance=.2)[0])] = True
            m = (o+np.roll(o, 1, 0)); m /= np.maximum(np.hypot(*m.T), .5)[:, None]; m = np.vstack([m, m[:1]]); outer = cq+m*.8; soft = ~kb & shapely.contains(inner, shapely.points((cq[:-1]+cq[1:])/2+o*.5)) & ~shapely.intersects(other, mid); stone = bare(outer); loose = np.zeros(len(d), bool); loose[np.unique(mud.query(mid, predicate='intersects')[0])] = True
            for j, (a, b) in enumerate(zip(cc, cc[1:])):
                l = math.dist(a, b)
                if not kb[j]:      # no kerb: the edge of the road slopes down to the grass
                    if soft[j]:
                        A, B, C, D = (a[0], ground(*a[:2])+ROAD-.012, a[1]), (b[0], ground(*b[:2])+ROAD-.012, b[1]), (float(outer[j+1, 0]), ground(*outer[j+1])-.05, float(outer[j+1, 1])), (float(outer[j, 0]), ground(*outer[j])-.05, float(outer[j, 1])); kd = kerbs.EDGE_SOFT if loose[j] else kerbs.EDGE_PAVED if stone[j] and stone[j+1] else kerbs.EDGE; km[0] += l
                        for q, uv in (((A, B, C), ((0, s), (0, s+l), (1, s+l))), ((A, C, D), ((0, s), (1, s+l), (1, s)))): tri(q, kd, 0., uv)
                    s += l; continue
                km[1] += l; ya, yb = ground(*a[:2])+WALK+.012, ground(*b[:2])+WALK+.012
                A, B, C, D = (a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], yb-.3, b[1]), (a[0], ya-.3, a[1])
                for q, uv in (((A, B, C), ((0, s), (0, s+l), (0, s+l))), ((A, C, D), ((0, s), (0, s+l), (0, s)))):
                    for pt, u in zip(q, uv): v.extend(pt); att.extend((*u, 3., 7., 0.))
                s += l
    print('pavement ha %.0f, tris %d, kerbs %.0f km, soft edges %.0f km' % (walk.area/1e4, len(v)//9, km[1]/1000, km[0]/1000))
    # ---- where the gardens begin: behind the pavement, also one that runs beyond a strip of grass, or two steps from the edge of a street without one
    global VERGE
    apart_ = [(q['l'], q['w']) for q in g['WAYS'].W if q.get('apart')] if g.get('WAYS') else []; plaza_ = [g['WAYS'].plaza] if g.get('WAYS') else []
    def between():
        """the lots between the streets, and the grass strips beside the kerbs"""
        apart = unary_union([l.buffer(w/2+.2, cap_style='flat') for l, w in apart_]); strips = unary_union([thin[i].buffer(roads[i]['w']/2+v+1.35, quad_segs=2) for i, v in GAP.items()]); plots = unary_union([walk.difference(strips.buffer(.15, quad_segs=2)) if GAP else walk, drive, apart, *[thin[i].buffer(roads[i]['w']/2+2.7, quad_segs=2) for i in idx if not all(side[i])]]).buffer(2.6, quad_segs=2).buffer(-2.6, quad_segs=2).union(strips.buffer(.05, quad_segs=2)); VERGE = plots.difference(unary_union([walk, drive, ped]+plaza_)); return plots, VERGE
    plots, VERGE = memo.once(CORE, 'lots', (walk, drive, ped, [l for l, _ in apart_], repr([w for _, w in apart_]), plaza_, [thin[i] for i in idx], repr([roads[i]['w'] for i in idx]), repr(sorted(GAP.items())), repr([side[i] for i in idx])), between)
    # ---- lookups
    walk_t, drive_t, build_t, lawn_t = STRtree(polys(walk)), STRtree(polys(drive)), STRtree(G), STRtree(polys(LAWN))
    for t in (walk_t, drive_t, lawn_t): shapely.prepare(t.geometries)      # some pavements have ten thousand corners
    def inside(t, x, z): k = t.query(Point(x, z)); return len(k) > 0 and bool(shapely.intersects_xy(t.geometries[k], x, z).any())
    dline = [lines[i] for i in idx]; dt = STRtree(dline); tram = [lines[i] for i, r in enumerate(roads) if r['k'] == 'tram']; tram_t = STRtree(tram)
    cnt = Counter(tuple(np.round(p, 1)) for r in g['raw_nodes'] for p in r); junction = STRtree([Point(p) for p, n in cnt.items() if n > 1])
    zones = parking.Zones(g['rec'])
    def put(kind, x, z, yaw=0., y=None, pitch=0., scale=1., phase=None):
        if y is None and shapely.intersects_xy(around, x, z): return
        if y is None: y = ground(x, z)+(WALK if inside(walk_t, x, z) else ROAD if inside(drive_t, x, z) else WALK-.03 if inside(lawn_t, x, z) else .1)
        inst.append((KINDS.index(kind), x, y, z, yaw, pitch, scale, (1+zones.at(x, z) if kind in CARS else 0)+rng.random() if phase is None else phase))      # of parked cars the whole part says what kind of place it is
    def frame(l, s):
        a, b = l.interpolate(max(s-.5, 0)), l.interpolate(min(s+.5, l.length)); d = np.array([b.x-a.x, b.y-a.y]); d /= max(np.hypot(*d), 1e-6); p = l.interpolate(s); return np.array([p.x, p.y]), d, np.array([-d[1], d[0]])   # n = right-hand side (z south)
    def paint(p, d, n, u0, u1, w0, w1, bare=None):      # white; bare: asphalt of this kind of street
        q = [p+d*u0+n*w0, p+d*u1+n*w0, p+d*u1+n*w1, p+d*u0+n*w1]; q = [(x, ground(x, z)+ROAD+(.04 if bare else .05), z) for x, z in q]; k = (0. if bare == 'main' else 1., 0.) if bare else (1., 1.); tri(q[:3], *k); tri([q[0], q[2], q[3]], *k)
    # ---- crossings, stop lines, signals
    arms = Counter()
    for c in g['raw_nodes']:
        q = [tuple(np.round(p, 1)) for p in c]; arms.update(q[:1]+q[-1:]); arms.update(set(q[1:-1])); arms.update(set(q[1:-1]))
    forks = np.array([p for p, n in arms.items() if n > 2]).reshape(-1, 2); forks_t = STRtree(shapely.points(forks)); quiet = 0
    def leaving(p, d):      # does one who drives along d come from a junction? Then the lights and the stop line are behind him
        u = [float((forks[k]-p) @ d) for k in forks_t.query(Point(p), predicate='dwithin', distance=30)]; back = [-a for a in u if a < -4]; on = [a for a in u if a > 4]
        return bool(back) and (not on or min(back) < min(on))
    F = json.load(open(SRC/'f.json'))['elements']; cross = []; marks = []; zebra = islands = 0
    for e in F:
        t = e['tags']
        if t.get('highway') != 'crossing': continue
        x, z = proj(e['lat'], e['lon']); k = dt.query_nearest(Point(x, z), max_distance=3, all_matches=False)
        if not len(k): continue
        r = roads[idx[k[0]]]; l = dline[k[0]]; s = l.project(Point(x, z)); p, d, n = frame(l, s); hw = float(lanes.half_widths(r, [s])[0]); x, z = (float(v) for v in p); cross.append(Point(x, z)); sig = t.get('crossing') == 'traffic_signals'
        if t.get('crossing') == 'unmarked' or t.get('crossing:markings') == 'no' or r['k'] == 'ped': continue
        zebra += 1; marks.append(Point(x, z)); m = int((2*hw-.4)/1.0)
        if t.get('crossing:island') == 'yes' and not r['one'] and not r['br'] and r.get('lb') and r['w'] >= 6.4 and len(tram_t.query(Point(x, z), predicate='dwithin', distance=2.6)) == 0:      # refuge between the directions, open where people walk
            c = lanes.divider_at(r, s); islands += 1
            for a, b in ((2.1, 4.9), (-4.9, -2.1)):
                q = [p+d*u+n*(c+w_) for u, w_ in ((a+.45, -.6), (b-.45, -.6), (b, 0), (b-.45, .6), (a+.45, .6), (a, 0))]; top = [(e_[0], ground(*e_)+WALK+.03, e_[1]) for e_ in q]
                for k in range(1, 5): tri([top[0], top[k], top[k+1]], 3.)
                for e0, e1 in zip(top, top[1:]+top[:1]): lo0, lo1 = (e0[0], e0[1]-.22, e0[2]), (e1[0], e1[1]-.22, e1[2]); [(v.extend(pt), att.extend((*uv_, 3., 7., 0.))) for tr in (((e0, (0, 0)), (e1, (0, 1)), (lo1, (1, 1))), ((e0, (0, 0)), (lo1, (1, 1)), (lo0, (1, 0)))) for pt, uv_ in tr]
                put('bollard', *(p+d*(a+b)/2+n*c), y=top[0][1])
        for i in range(m): c = -m*.5+i+.25; paint(p, d, n, -1.7, 1.7, c, c+.5)
        if r.get('mk') and 'lf' in r and not r['br'] and r['lf']+r['lb'] > 1:      # no lane line runs through a crossing: a strip of plain asphalt over it, between the stripes
            end = 2.85 if sig else 2.3
            for c in lanes.lines_at(r, s):
                if abs(c) > hw-.3: continue
                at = c-.17
                paint(p, d, n, -end, -1.7, c-.17, c+.17, r['k']); paint(p, d, n, 1.7, end, c-.17, c+.17, r['k'])
                for k in range(m):
                    a, b = -m*.5+k+.25, -m*.5+k+.75
                    if b <= at or a >= c+.17: continue
                    if a > at+.01: paint(p, d, n, -1.7, 1.7, at, a, r['k'])
                    at = b
                if at < c+.16: paint(p, d, n, -1.7, 1.7, at, c+.17, r['k'])
        if sig:
            ways = [sd for sd in ((1,) if r['one'] else (1, -1)) if not leaving(p, d*sd)] or ([] if r['one'] else [1, -1]); quiet += (1 if r['one'] else 2)-len(ways)
            mid = lanes.divider_at(r, s) if r.get('mk') and not r['one'] else 0.
            if 1 in ways: paint(p, d, n, -3.2, -2.85, -hw+.3 if r['one'] else mid+.1, hw-.3)
            if -1 in ways: paint(p, d, n, 2.85, 3.2, -hw+.3, mid-.1)
            for sd in ways: q = p+n*sd*(hw+.6)-d*sd*2.2; put('signal', *q, yaw=math.atan2(-d[0]*sd, -d[1]*sd))
    cross_t = STRtree(cross)
    # ---- where a sign says stop or give way: a broad line, or a row of white teeth pointing at the driver, at the mouth of the junction
    stops = teeth = 0; M = json.load(open(SRC/'m.json'))['elements']
    lights = STRtree([Point(proj(e['lat'], e['lon'])) for e in [*F, *M] if (e.get('tags') or {}).get('highway') == 'traffic_signals' or (e.get('tags') or {}).get('crossing') == 'traffic_signals'] or [Point(9e9, 9e9)])
    for e in M:
        t = e.get('tags') or {}; kind = t.get('highway')
        if kind not in ('stop', 'give_way') or 'lat' not in e: continue
        q = Point(proj(e['lat'], e['lon'])); k = dt.query_nearest(q, max_distance=3, all_matches=False)
        if not len(k) or not WORLD.contains(q) or len(lights.query(q, predicate='dwithin', distance=15)): continue
        i = idx[k[0]]; r = roads[i]; l = dline[k[0]]; s = l.project(q); p, d, n = frame(l, s); hw = float(lanes.half_widths(r, [s])[0])
        if r['br'] or r['k'] == 'ped' or 'so' in r: continue
        near_ = [(float((forks[j]-p) @ d), j) for j in forks_t.query(q, predicate='dwithin', distance=30) if l.distance(Point(forks[j])) < .6]
        sg = {'forward': 1, 'backward': -1}.get(t.get('direction')) or (1 if r['one'] else 0)
        ahead = [abs(u) for u, _ in near_ if u*sg > .5] if sg else [abs(u) for u, _ in near_]
        if not sg: sg = (1 if min(near_, key=lambda v: abs(v[0]))[0] > 0 else -1) if near_ else (1 if s > l.length/2 else -1)
        if ahead:      # up to the edge of the street that is crossed
            u = min(ahead); f = Point(p+d*sg*u); wide = [roads[idx[j]]['w']/2 for j in dt.query(f, predicate='dwithin', distance=.6) if idx[j] != i and abs(float(frame(dline[j], dline[j].project(f))[1] @ d)) < .8]
            if wide: s += sg*(u-max(wide)-1.0)
        if not 1 < s < l.length-1: continue
        p, d, n = frame(l, s); d, n = d*sg, n*sg; hw = float(lanes.half_widths(r, [s])[0]); a, b = (-hw+.3 if r['one'] else (sg*lanes.divider_at(r, s) if r.get('mk') else 0.)+.15), hw-.3
        if kind == 'stop': paint(p, d, n, -.25, .25, a, b); stops += 1
        elif r.get('mk') or r['k'] == 'main' or hw >= 3:
            teeth += 1
            for c in np.arange(a+.25, b-.2, .8):
                x = [p+n*(c-.25), p+n*(c+.25), p-d*.6+n*c]; x = [(v0, ground(v0, v1)+ROAD+.05, v1) for v0, v1 in x]; tri(x, 1., 1.)
    print('stop lines', stops, 'give-way rows', teeth)
    def crossed(p, d, i):      # inside another street's carriageway: no arrow is painted in a junction
        q = Point(p)
        return any(idx[j] != i and not roads[idx[j]]['br'] and dline[j].distance(q) < roads[idx[j]]['w']/2+.5 and abs(float(frame(dline[j], dline[j].project(q))[1] @ d)) < .82 for j in dt.query(q, predicate='dwithin', distance=14))
    # ---- lane arrows before junctions, both directions
    arrows = 0; marks_t = STRtree(marks)
    for i in idx:
        r = roads[i]; l = lines[i]
        if l.length < 22 or not r.get('mk'): continue
        up = np.linspace(0, l.length, len(r['y'])); cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.reshape(r['p'], (-1, 2)), axis=0).T))])
        for back, key in ((False, 'tf'), (True, 'tb')):
            if key not in r: continue
            sg = -1 if back else 1
            free = []; bars = sorted(l.project(marks[k]) if back else l.length-l.project(marks[k]) for k in marks_t.query(l, predicate='dwithin', distance=3))      # crossings on the way, counted from the junction
            for s in ([14] if l.length < 60 else [14, 42]):      # in front of the stop line, never on the stripes
                for u in bars: s = u+8 if abs(s-u) < 8 else s
                if s < l.length-4 and all(abs(s-o) > 12 for o in free): free.append(s)
            for s in free:
                at = s if back else l.length-s; p, d, n = frame(l, at); d, n = d*sg, n*sg
                if crossed(p, d, i): continue
                def P(u, w): q = p+d*u+n*w; return (q[0], float(np.interp(at+sg*u, cum, r['y']))+.29 if r['br'] else ground(*q)+ROAD+.05, q[1])
                def bar(u0, u1, w0, w1): q = [P(u0, w0), P(u1, w0), P(u1, w1), P(u0, w1)]; tri(q[:3], 1., 1.); tri([q[0], q[2], q[3]], 1., 1.)
                for (c, open_), tl in zip(lanes.lanes_at(r, at, back), r[key].split('|')):
                    if not open_: continue
                    to = {q.replace('slight_', '').replace('sharp_', '') for q in tl.split(';')} & {'through', 'left', 'right'}
                    if not to: continue
                    arrows += 1; bar(-2.4, .6, c-.075, c+.075)
                    if 'through' in to: bar(.6, 1.4, c-.075, c+.075); tri([P(1.4, c-.33), P(1.4, c+.33), P(2.6, c)], 1., 1.)
                    for k, m in (('left', -1), ('right', 1)):
                        if k in to: bar(.45, .6, *sorted((c, c+m*.45))); tri([P(.1, c+m*.45), P(.95, c+m*.45), P(.525, c+m*1.05)], 1., 1.)
    print('zebra crossings', zebra, 'islands', islands, 'arrows', arrows, 'no stop line behind a junction', quiet)
    # ---- parked cars; where the map says nothing they follow the floor area around: few among garden houses, a full kerb among tenements and blocks of flats
    cand = []; B_ = g['rec']; near_b = cKDTree(np.array([b['r'][0][:2] for b in B_], float).reshape(-1, 2)) if B_ else None; floors = np.array([b['a']*max(1., b['h']/3.3) for b in B_], float)
    def lived(l):
        if near_b is None: return 0.
        q = shapely.get_coordinates(l.interpolate(np.arange(0, l.length+1, 40.))); return float(np.mean([floors[k].sum() if k else 0. for k in near_b.query_ball_point(q, 55.)]))/(math.pi*55.**2)
    for i in idx:
        r = roads[i]; l = lines[i]
        if r['k'] == 'ped' or l.length < 24: continue
        full = float(np.interp(lived(l), (.15, .5, 1.1, 2.4), (.13, .34, .72, .88))); both = r['w'] >= 6.6; own_side = 1 if zlib.crc32((r['n'] or str(i)).encode()) % 2 else -1
        for sd, key in ((1, 'right'), (-1, 'left')):
            pk = r['pk'].get(key)
            if pk in ('no', 'separate') or (pk is None and (r['k'] == 'main' or r['w'] < 4)): continue
            occ = .82 if pk else full if both or sd == own_side else full*.12; off = r['w']/2-1.05 if pk == 'lane' and r['w'] > 5.4 else r['w']/2+(.2 if pk in ('half_on_kerb', 'on_kerb') or pk is None else -.6)
            verge = not side[i][0 if sd > 0 else 1] and pk != 'lane' and r['w'] < 6.6
            if not side[i][0 if sd > 0 else 1] and pk != 'lane' and not verge: off = r['w']/2-.95      # no pavement: in the street where that is wide enough, otherwise on the verge
            if 'cy' in r and r['cy'][sd < 0] and not r['cy'][2] >> 2*(sd < 0) & 2:      # beside a cycle lane only behind it
                if pk == 'lane' and r['cy'][sd < 0]*lanes.CY < 3: continue
                if pk is None: continue
            diag = r['pk'].get('o') in ('diagonal', 'perpendicular') and pk; step = 3.1 if diag else 5.7
            for s in np.arange(7, l.length-7, step):
                if rng.random() > occ: continue
                if verge: off = r['w']/2+(.3 if zlib.crc32(f'{i} {sd} {s:.0f}'.encode()) % 10 < 6 else 1.35)      # six in ten with two wheels on the road, the others wholly on the grass: a guess from photos
                p, d, n = frame(l, s); q = p+n*sd*(off+(1.4 if diag else rng.uniform(-.08, .08))); a = {'diagonal': .9, 'perpendicular': 1.5}.get(r['pk'].get('o'), 0) if diag else rng.uniform(-.02, .02)
                f = d*sd if not r['one'] else d; f = f*math.cos(a)+n*sd*math.sin(a); cand.append((*q, *f, i, sd))
    C = np.array(cand, float).reshape(-1, 6); pt = shapely.points(C[:, :2]); ok = np.ones(len(C), bool)
    car = shapely.linestrings(np.stack([C[:, :2]-C[:, 2:4]*2.2, C[:, :2]+C[:, 2:4]*2.2], 1))
    for t, dist, q in ((junction, 7.5, pt), (cross_t, 6.5, pt), (tram_t, 2.6, car), (build_t, 1.15, car)): ok[np.unique(t.query(q, predicate='dwithin', distance=dist)[0])] = False
    ok &= shapely.contains(WORLD, pt) & ~shapely.dwithin(deck_u, pt, 3); a, b = dt.query(pt, predicate='dwithin', distance=6.0)   # not in the lanes of another street
    dd = shapely.distance(pt[a], np.array(dline, object)[b]); own = np.array([idx[k] for k in b]) == C[a, 4]; wd = np.array([roads[idx[k]]['w']/2 for k in b]); ok[a[~own & (dd < wd+.6)]] = False
    keep = []; seen = STRtree(car[ok]); pairs = seen.query(car[ok], predicate='dwithin', distance=1.75); row = C[ok][:, 4:6]; bad = set()      # rows that meet at a corner or across a narrow street; within a row they stand 1.3 m apart by construction
    for x, y in sorted((int(x), int(y)) for x, y in pairs.T if x < y):
        if x not in bad and tuple(row[x]) != tuple(row[y]): bad.add(y)
    bay = g['WAYS'].bays.on(car[ok]) if g.get('WAYS') else np.zeros(int(ok.sum()), bool)
    for j, c in enumerate(C[ok]):
        if j in bad: continue
        if bay[j]: rng.random(); continue      # mapped bays get their own cars (bays.py)
        x, z, fx, fz = c[:4]; foot = lambda a, b: (lambda p, q: ground(p, q)+(WALK if inside(walk_t, p, q) else ROAD+.02 if inside(drive_t, p, q) else WALK-.02 if inside(lawn_t, p, q) else .04))(x+fx*a*1.35+fz*b*.72, z+fz*a*1.35-fx*b*.72); w = [[foot(a, b) for b in (-1, 1)] for a in (-1, 1)]      # height under each wheel
        put(['car', 'hatch', 'hatch', 'car', 'van'][int(rng.random()*4.35)], x, z, math.atan2(fx, fz), sum(map(sum, w))/4, math.atan2(sum(w[1])-sum(w[0]), 5.4), 1+math.atan2(w[0][1]+w[1][1]-w[0][0]-w[1][0], 2.88))      # half on the kerb a car leans; its scale carries the angle (bake_city.gd)
    print('parked cars', len(inst)-sum(1 for q in inst if q[0] > 2))
    trambeds(OUT, roads, lines, drive, under, cross_t, ground, surface, lawns(g, roads, lines))
    mark = len(v), len(att), rng.bit_generator.state      # the core keeps its small ways and platforms apart, and its later dice as they were
    if g.get('WAYS'): g['WAYS'].build(surface, tri, unary_union([drive, walk, ped, deck_u, river]), build_t, dt, ground, put, rng, tracks)
    if g.get('RAILS'): g['RAILS'].build(surface, tri, drive, build_t, ground, put, rng, roads, lines)
    if CORE: pack(OUT, 'lanes', v[mark[0]:], att[mark[1]:]); del v[mark[0]:], att[mark[1]:]; rng.bit_generator.state = mark[2]
    mapped = []
    def blocking(l):
        """where a mapped fence runs square across the pavement of a street (whose place is a guess): it stays open there"""
        out = []
        for k in walk_t.query(l, predicate='intersects'):
            for p in polys_l(l.intersection(walk_t.geometries[k])):
                if not .3 < p.length < 5.: continue
                m = p.interpolate(.5, True); j = FK.lt.query_nearest(m, max_distance=9., all_matches=False)
                if not len(j): continue
                r = FK.lines[j[0]][0]; s = r.project(m); a, b = (np.array(r.interpolate(v).coords[0][:2]) for v in (max(s-.5, 0), min(s+.5, r.length))); d, e = b-a, np.subtract(p.coords[-1][:2], p.coords[0][:2])
                if abs(d @ e) < .5*np.hypot(*d)*np.hypot(*e): out.append(p.buffer(.25))
        return out
    paved = lambda x, z: inside(walk_t, x, z) or inside(drive_t, x, z); tall_t = STRtree([p for p, b in zip(G, g['rec']) if (b['f'] or 0) >= 3.5] or [Point(0, 9e9)])
    def green(a, b):
        """does grass stand at the foot of this piece of fence? 64 = on both sides, 32 = on one, 0 = paving, or a yard among tall houses; added to the height, see fence.gdshader"""
        x, z = (a[0]+b[0])/2, (a[1]+b[1])/2; L = math.dist(a, b); nx, nz = (b[1]-a[1])/L*.4, -(b[0]-a[0])/L*.4; n = 2-paved(x+nx, z+nz)-paved(x-nx, z-nz)
        return 0. if not n or not LAND and len(tall_t.query(Point(x, z), predicate='dwithin', distance=9.)) else 32.*n
    def fence(l, kind, h, y=None):      # y(point): foot and top, for those that do not simply stand h high on the ground
        if shapely.intersects(around, l) and l.intersection(around).length > .05:
            for q in polys_l(l.difference(around.buffer(.01))): fence(q, kind, h, y)
            return
        if int(kind) == 2 and not y and l.length > .8: return hedge(l, kind, h)
        if int(kind) == 12: return pillars(l, kind-11, h)
        th = fencing.THICK.get(int(kind), 0) if int(kind) != 1 or h > 1 else .12; cc = list(shapely.segmentize(l, 8).coords); s = 0
        for a, b in zip(cc, cc[1:]):
            L = math.dist(a, b)
            if L < .05: continue
            nx, nz = (b[1]-a[1])/L*th, -(b[0]-a[0])/L*th; ya, yb = ground(*a)-.1, ground(*b)-.1; ta, tb = ya+h, yb+h
            if y: (ya, ta), (yb, tb) = y(a), y(b)
            ha, hb = ta-ya, tb-yb; foot = 0. if y or L < .3 else green(a, b)
            def q4(P, U):
                for m in (0, 1, 2, 0, 2, 3): fv.extend(P[m]); fa.extend((*U[m], kind, h+foot))
            for sg in ((1, -1) if th else (1,)): q4([(a[0]+nx*sg, ya, a[1]+nz*sg), (b[0]+nx*sg, yb, b[1]+nz*sg), (b[0]+nx*sg, tb, b[1]+nz*sg), (a[0]+nx*sg, ta, a[1]+nz*sg)], [(s, 0), (s+L, 0), (s+L, hb), (s, ha)])
            if th: q4([(a[0]+nx, ta, a[1]+nz), (b[0]+nx, tb, b[1]+nz), (b[0]-nx, tb, b[1]-nz), (a[0]-nx, ta, a[1]-nz)], [(s, ha), (s+L, hb), (s+L, hb+2*th), (s, ha+2*th)])
            s += L
    stood = set()
    def pillars(l, kind, h):
        """square pillars with a cap, at the ends of a piece of fence and every 2.8 m"""
        n = max(1, round(l.length/2.8)); U = np.linspace(0, l.length, n+1)
        for u in U:
            p = np.array(l.interpolate(u).coords[0][:2]); key = tuple(np.round(p/.5).astype(int))
            if key in stood or l.length < .8: continue
            stood.add(key); q = np.array(l.interpolate(u+.2 if u < l.length-.3 else u-.2).coords[0][:2])-p; q = q/max(np.hypot(*q), 1e-6); m = np.array([-q[1], q[0]]); y0 = ground(*p)-.1
            for r, a, b in ((.17, 0., h), (.215, h, h+.07)):
                C = [p+q*r*i+m*r*j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for i in range(4):
                    c, d = C[i], C[(i+1) % 4]; Q = [(c[0], y0+a, c[1]), (c[0], y0+b, c[1]), (d[0], y0+b, d[1]), (d[0], y0+a, d[1])]; V = [(0, a), (0, b), (2*r, b), (2*r, a)]
                    for k in (0, 1, 2, 0, 2, 3): fv.extend(Q[k]); fa.extend((*V[k], kind, h+.07))
            Q = [(c[0], y0+b, c[1]) for c in C]
            for k in (0, 2, 1, 0, 3, 2): fv.extend(Q[k]); fa.extend((.1*k, b, kind, h+.07))
    def hedge(l, kind, h):
        """clipped, but alive: rounded shoulders, a top that rises and falls a little, ends that taper"""
        L = l.length; q = shapely.get_coordinates(l); bend = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))][1:-1]; at = np.r_[min(.45, L/3), np.arange(2.2, L-1.2, 2.2), L-min(.45, L/3)]; at = at[[bool((abs(bend-u) > .5).all()) for u in at]]; at = np.unique(np.r_[0, at, bend[(bend > .06) & (bend < L-.06)], L]); round_ = math.dist(q[0], q[-1]) < .05; c = shapely.get_coordinates(l.interpolate(at)); d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]])
        x, z = c.T; w = .5*np.sin(x*.9+z*.7)+.5*np.sin(x*.37-z*1.13); th = fencing.THICK[2]*(1+.10*np.sin(x*1.3-z*.8)); hi = h*(1+.08*w); th[[0, -1]] *= 1 if round_ else .55; hi[[0, -1]] *= 1 if round_ else .84; g_ = np.array([ground(*p) for p in c])-.1
        form = ((-1., 0.), (-1.08, .70), (-.55, 1.), (.55, 1.), (1.08, .70), (1., 0.)); ring = [[(c[k, 0]+n[k, 0]*a*th[k], g_[k]+b*(hi[k]+.1), c[k, 1]+n[k, 1]*a*th[k]) for a, b in form] for k in range(len(at))]
        up = np.r_[0, np.cumsum([math.dist((a[0]*fencing.THICK[2], a[1]*h), (b[0]*fencing.THICK[2], b[1]*h)) for a, b in zip(form, form[1:])])]; up = np.where(np.arange(6) > 2, 2*h-up+(up[3]-up[2]), up); soft = green(c[len(c)//2-1], c[len(c)//2]) if math.dist(c[len(c)//2-1], c[len(c)//2]) > .3 else 0.
        for k in range(len(at)-1):
            for j in range(5):
                P = (ring[k][j], ring[k+1][j], ring[k+1][j+1], ring[k][j+1]); U = ((at[k], up[j]), (at[k+1], up[j]), (at[k+1], up[j+1]), (at[k], up[j+1]))
                for m in (0, 1, 2, 0, 2, 3): fv.extend(P[m]); fa.extend((*U[m], kind, h+soft))
        for e, sg in () if round_ else ((0, 1), (-1, -1)):
            for j in range(1, 5):
                for m in ((0, j, j+1) if sg > 0 else (0, j+1, j)): fv.extend(ring[e][m]); fa.extend((form[m][0]*th[e], ring[e][m][1]-g_[e], kind, h))
    def retain(l, kind, high, i):
        """a retaining wall holds the higher ground: from under the lower side up to just above the higher one, not a screen above both; a railing where one could fall"""
        c = np.array(shapely.segmentize(l, 4.).coords)[:, :2]; d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); at = lambda o: np.array([ground(*p) for p in c+n*o])
        g0 = at(0); near = np.maximum(at(2.5), at(-2.5)); foot = np.minimum(np.minimum(at(1.), at(-1.)), g0)-.3; drop = np.abs(at(6.)-at(-6.)); top = np.clip(near+.12, g0+.35, g0+max(high or 0, 2.5)); k = np.ones(5)/5
        if len(c) > 5: top = np.maximum(np.convolve(np.pad(top, 2, 'edge'), k, 'valid'), g0+.3)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; put_ = lambda v: lambda p: np.interp(shapely.line_locate_point(l, Point(p)), s, v); f_, t_ = put_(foot), put_(top); fence(l, kind, float((top-foot).mean()), lambda p: (float(f_(p)), float(t_(p))))
        if l.length > 4 and np.median(drop) > .9 and (FK.street(l.interpolate(.5, True)) or fencing.dice(i, 11) < .5): fence(l, .3, 1., lambda p: (float(t_(p))-.05, float(t_(p))+.95))
    # ---- mapped furniture
    def toward(x, z):
        k = dt.query_nearest(Point(x, z), max_distance=40, all_matches=False)
        if not len(k): return rng.random()*6.28
        q = dline[k[0]].interpolate(dline[k[0]].project(Point(x, z))); return math.atan2(q.x-x, q.y-z)
    fv, fa = [], []; CLEAR = clearway.Clear(crowns.pieces(polys(drive)).geometries)
    barrier = [LineString(c) for e in F if e['type'] != 'node' and e['tags'].get('barrier') and e.get('geometry') and len(c := ln(e['geometry'])) > 1]; EX = extras.Extras(g, smallways.source(g), roads, lines, barrier, build_t, unary_union([drive.buffer(.1), river, around, *[l.buffer(1.7) for l in tracks]]), river, lambda i: ruins.mine(g, dict(id=i)) or pest.mine(dict(id=i)) or memento.mine(dict(id=i)))
    for k, x, z, yaw, y, *size in EX.put:
        if k in ('gate1', 'gate1c') and inside(drive_t, x, z): continue      # a wicket in the middle of a street
        put(k, x, z, yaw, y, 0., *size)
    gates_t = STRtree(polys(EX.open))
    EX.humps(tri, ground, cross_t, ROAD); EX.report(); FK = fencing.Kinds(g, Path(BLOCK['areas']) if BLOCK and BLOCK.get('areas') else smallways.source(g), roads, lines)      # areas: test_blocks.py
    for e in F:
        t = e['tags']
        if ruins.mine(g, e) or pest.mine(e) or memento.mine(e) or southbuda.mine(e): continue
        if e['type'] == 'node':
            x, z = proj(e['lat'], e['lon'])
            if not WORLD.contains(Point(x, z)) or len(build_t.query(Point(x, z), predicate='dwithin', distance=.2)): continue
            am, hw = t.get('amenity'), t.get('highway')
            if hw == 'street_lamp': continue      # lamps.py
            k = 'bench' if am == 'bench' else 'bin' if am == 'waste_basket' else 'bike' if am == 'bicycle_parking' else 'fountain' if am == 'fountain' else 'bollard' if t.get('barrier') == 'bollard' else 'shelter' if (hw == 'bus_stop' or t.get('railway') == 'tram_stop') and t.get('shelter') == 'yes' else 'statue' if 'memorial' in t or memorials.figure(t) else None
            if not k or (k != 'bollard' and k != 'shelter' and inside(drive_t, x, z)): continue
            if k == 'shelter' and (EX.sheltered(x, z) or inside(drive_t, x, z) or len(tram_t.query(Point(x, z), predicate='dwithin', distance=2.2))): continue
            yaw = toward(x, z); dr = num(t.get('direction'))
            if dr is not None and k == 'bench': yaw = math.radians(180-dr)
            elif k in ('bench', 'bike') and '_along' in t: a = math.radians(90-float(t['_along'])); yaw = a if math.cos(a-yaw) >= 0 else a+math.pi      # square to the line it is drawn with
            if k == 'bollard' and inside(drive_t, x, z): continue      # a closed street is open here: cars drive through
            put(k, x, z, yaw)
        elif t.get('barrier') and e.get('geometry'):
            c = ln(e['geometry'])
            if len(c) < 2: continue
            if 'ruins' in t and island.mine(*c[0][:2]): continue
            mapped.append(LineString(c)); high = num(t.get('height')); high = min(high, 6 if t['barrier'] != 'fence' else 3.5) if high else None
            if not WORLD.intersects(mapped[-1]): continue
            near = [gates_t.geometries[k] for k in gates_t.query(mapped[-1])]; across = unary_union(near if t['barrier'] == 'retaining_wall' else near+blocking(mapped[-1]))      # only the openings nearby: all of them for every fence took the core ten minutes
            for q, kind, h in FK.pieces(mapped[-1], t, e['id'], high):
                for l in polys_l(q.intersection(WORLD).difference(parliament.GATE).difference(airplan.concrete(WORLD)).difference(across)):
                    for l in CLEAR.aside(l): retain(l, kind, high, e['id']) if t.get('barrier') == 'retaining_wall' else fence(l, kind, h)      # old fences across the airport's concrete are gone
    if LAND and g.get('WAYS'):
        for p, kind, h in fronts.runs(g, plots, mapped):
            for l in CLEAR.cut(LineString(p).simplify(.06)): fence(l, kind, h)
    print('fences guessed, km', dict(zip(('iron', 'wall', 'hedge', 'wood', 'rail', 'wire', 'mesh', 'concrete', 'noise', 'bars and sheet', 'louvres'), FK.km.round(1).tolist())))
    if LAND:
        L = fields.vines(LAND, unary_union([drive.buffer(1.5), walk.buffer(1.), river, *[p.buffer(2.) for p in g['G'] if WORLD.intersects(p)]])); [fence(l, 11.05, 1.75) for l in L]
        if L: print('rows of vines %.1f km' % (sum(l.length for l in L)/1000))
    # ---- guard rails: mapped ones, then along motorways (guessed), left open where slip roads join
    rails = []
    for e in EX.rails:
        l = LineString(ln(e['geometry'])); rails.append(l); concrete = e['tags']['barrier'] == 'jersey_barrier'
        for q in polys_l(l.intersection(WORLD)):
            for q in CLEAR.aside(q): fence(q, 1. if concrete else 4., .85 if concrete else .75)
    rails = unary_union([l.buffer(3.) for l in rails]) if rails else None
    for i in idx:
        if roads[i].get('mk') != 2 or lines[i].length < 12: continue
        for sd in (1, -1):
            c = thin[i].offset_curve(sd*(roads[i]['w']/2+.9))
            if rails is not None: c = c.difference(rails)
            near = drive_t.query(c, predicate='dwithin', distance=.6)
            for l in polys_l(c.difference(unary_union(drive_t.geometries[near]).buffer(.5)) if len(near) else c):
                if l.length > 6: fence(l, 4., .85)
    for i in idx:      # fast roads in the city: where the ground falls away beside them or water is near (guessed)
        r = roads[i]; l = lines[i]
        if r.get('mk') != 3 or r['br'] or l.length < 24: continue
        for sd in (1, -1):
            if side[i][0 if sd > 0 else 1]: continue
            run = []; runs = []
            for s in np.arange(0, l.length+.1, 6.):
                p, d, n = frame(l, min(s, l.length)); q = p+n*sd*(r['w']/2+.9); far = [p+n*sd*(r['w']/2+u) for u in (5., 9.)]; steep = ground(*p)-min(ground(*u) for u in far) > 1.5 or river.distance(Point(q)) < 24 or sd < 0 and r['one'] and r.get('v', 0) >= 70 and not len(tram_t.query(Point(q), predicate='dwithin', distance=14))      # and in the middle of dual carriageways from 70 km/h, unless trams run there
                if steep: run.append(q)
                if run and (not steep or s+6 > l.length): runs.append(run); run = []
            for q in runs:
                if len(q) < 4: continue
                c = LineString(q); c = c.difference(rails) if rails is not None else c; near = drive_t.query(c, predicate='dwithin', distance=.6)
                for u in polys_l(c.difference(unary_union(drive_t.geometries[near]).buffer(.5)) if len(near) else c):
                    if u.length > 12: fence(u, 4., .75)
    # ---- street lamps: mapped ones, then evenly spaced where OSM has none
    lp = Lamps(g, inst, KINDS, inside, frame, lines, drive_t, build_t, walk_t, WALK); lp.mapped(); lp.streets(); lp.paths(); lp.lots(); trolley.build(lp); lp.save()
    # ---- iron posts along the kerb by the corners of narrow streets between old houses, against parking (guessed; two streets in three)
    B = KINDS.index('bollard'); given = [Point(q[1], q[3]) for q in inst if q[0] == B]; given_t = STRtree(given or [Point(0, 9e9)]); posts = 0; tall = STRtree([p for p, b in zip(G, g['rec']) if b['s'] == 1 and b['f'] >= 3] or [Point(0, 9e9)]); stand = STRtree([Point(q[1], q[3]) for q in inst if KINDS[q[0]] in ('lamp', 'armlamp', 'mast', 'signal', 'tpole')] or [Point(0, 9e9)])
    for i in idx:
        r = roads[i]; l = lines[i]
        if r['k'] != 'minor' or r['br'] or r['w'] > 9 or l.length < 12 or zlib.crc32((r['n'] or f"{r['p'][0]:.0f}").encode()) % 3 == 0 or len(tall.query(l, predicate='dwithin', distance=11)) < 2: continue
        for s in np.arange(1, l.length-1, 1.75):
            p, d, n = frame(l, s); D = junction.query_nearest(Point(p), max_distance=16, return_distance=True, all_matches=False)[1]
            if not len(D) or not 5.5 < D[0] < 14: continue
            for sd in (1, -1):
                q = p+n*sd*(r['w']/2+.36); u = Point(q)
                if not inside(walk_t, *q) or inside(drive_t, *q) or len(tram_t.query(u, predicate='dwithin', distance=2.6)) or len(cross_t.query(u, predicate='dwithin', distance=3.4)) or len(build_t.query(u, predicate='dwithin', distance=1.1)) or len(given_t.query(u, predicate='dwithin', distance=9)) or len(stand.query(u, predicate='dwithin', distance=.6)): continue
                put('bollard', *q); posts += 1
    print('posts at corners', posts)
    # ---- avenue trees where the pavement is wide enough and OSM maps none
    have = STRtree([Point(p) for p in [*g.get('tree_nodes', []), *(r[:2] for r in treekinds.rows(g))]] or [Point(0, 9e9)]); TREES.clear(); measured = len(crowns.near(WORLD.bounds)) > 0; build.walk = walk_t; build.strips = [(thin[i], roads[i]['w']/2, *(v if i in ROWS else (v, v))) for i, v in {**GAP, **ROWS}.items()]      # measured trees get their pits from pits()
    for i in idx:
        r = roads[i]; l = lines[i]
        if measured or r['k'] == 'ped' or r.get('mk') == 2 or r['w'] < 6 or ground(*l.centroid.coords[0]) > 40: continue
        for s in np.arange(8, l.length-8, 9.5):
            p, d, n = frame(l, s)
            for sd in (1, -1):
                q = p+n*sd*(r['w']/2+1.5)
                if not inside(walk_t, *q) or len(build_t.query(Point(q), predicate='dwithin', distance=4.2)) or len(have.query(Point(q), predicate='dwithin', distance=14)) or len(tram_t.query(Point(q), predicate='dwithin', distance=3.5)) or len(cross_t.query(Point(q), predicate='dwithin', distance=5)) or len(junction.query(Point(q), predicate='dwithin', distance=9)): continue
                if rng.random() < .8: TREES.append((*q, rng.uniform(.62, .95))); put('grate', *q, math.atan2(d[0], d[1]))
    # ---- trees and bushes on the grass strips of garden streets: some streets are avenues, others have a tree here and there
    BUSHES.clear(); strip = 0
    for i, gap in GAP.items():
        r = roads[i]; l = lines[i]; name = hash(tuple(int(c) for c in l.coords[0]))*2654435761 % 2**32/2**32; share = .8 if name < .35 else .45 if name < .75 else .15
        for s in np.arange(6, l.length-6, 8.5):
            p, d, n = frame(l, s)
            for sd, w_ in ((1, side[i][0]), (-1, side[i][1])):
                q = p+n*sd*(r['w']/2+gap*.55); e = rng.random(3); u = Point(q)
                if inside(drive_t, *q) or inside(walk_t, *q) or len(junction.query(u, predicate='dwithin', distance=7)) or len(tram_t.query(u, predicate='dwithin', distance=3.5)): continue
                if e[0] < share and not len(build_t.query(u, predicate='dwithin', distance=3.4)) and not len(have.query(u, predicate='dwithin', distance=9)): TREES.append((*q, .45+.42*e[1])); strip += 1
                elif e[2] < .16:
                    b = Point(q+d*(e[1]*3-1.5))
                    if not len(drive_t.query(b, predicate='dwithin', distance=.6)) and not len(walk_t.query(b, predicate='dwithin', distance=.2)) and not (g.get('RAILS') and len(g['RAILS'].tree.query(b, predicate='dwithin', distance=2.6))): BUSHES.append((b.x, b.y, .5+.4*e[1]))
    if GAP: print('garden streets with a strip of grass', len(GAP), 'trees', strip, 'bushes', len(BUSHES))
    # ---- tram poles beside the track
    railway = lambda q, d: g.get('RAILS') and len(g['RAILS'].tree.query(Point(q), predicate='dwithin', distance=d)) > 0
    for l in tram:
        for s in np.arange(18, l.length, 36):
            p, d, n = frame(l, s)
            for sd in (1, -1):
                q = p+n*sd*2.9
                if inside(drive_t, *q) or len(tram_t.query(Point(q), predicate='dwithin', distance=1.6)) or railway(q, 2.) or len(build_t.query(Point(q), predicate='dwithin', distance=.3)) or shapely.dwithin(deck_u, Point(q), 1): continue
                put('tpole', *q, math.atan2(-n[0]*sd, -n[1]*sd)); break
    for x, z, k, yaw, size in g.get('GRAVES') or ():
        if inside(drive_t, x, z): continue
        put('grave_'+'abcd'[k], x, z, yaw, scale=size)      # grounds.py
    # ---- cafe terraces before shopfronts and advertising columns, where the pavement is wide enough
    solid = lambda x, z, r: len(tram_t.query(Point(x, z), predicate='dwithin', distance=2.5+r)) or len(cross_t.query(Point(x, z), predicate='dwithin', distance=4+r)) or inside(drive_t, x, z)
    taken = STRtree([Point(q[1], q[3]) for q in inst if q[0] >= 3]+[Point(t[0], t[1]) for t in TREES]); far = lambda x, z, r: not len(taken.query(Point(x, z), predicate='dwithin', distance=r)); ped_t = STRtree(polys(ped))
    foot = lambda x, z: inside(walk_t, x, z) or inside(ped_t, x, z)
    for b in rec:
        if b['part'] or b['m'] or b['s'] >= 4 or b['f'] < 3: continue
        cc = b['r'][0]; cc = [(cc[k], cc[k+1]) for k in range(0, len(cc), 2)]
        for p0, p1, e in zip(cc, cc[1:]+cc[:1], b['e'][0]):
            L = math.dist(p0, p1)
            if L < 9 or e not in (0, 5) or rng.random() > (.30 if e == 5 else .16): continue
            d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L); o = (d[1], -d[0]); s0 = rng.uniform(2, max(L-8, 2.1))
            for k in range(int(rng.integers(2, 5))):
                s = s0+k*2.5; x, z = p0[0]+d[0]*s+o[0]*1.75, p0[1]+d[1]*s+o[1]*1.75
                if s > L-1.5 or not foot(x, z) or not foot(x+o[0]*3, z+o[1]*3) or solid(x, z, 1.2) or solid(x+o[0]*2, z+o[1]*2, 0) or not far(x, z, 1.7) or len(build_t.query(Point(x, z), predicate='dwithin', distance=1.3)): continue
                put('cafe', x, z, math.atan2(o[0], o[1])+rng.uniform(-.15, .15))
    cols = []
    for i in idx:
        r = roads[i]; l = lines[i]
        if r['k'] != 'main' or r['br'] or l.length < 40: continue
        for s in (16, l.length-16):
            for sd in (1, -1):
                p, d, n = frame(l, s); q = p+n*sd*(r['w']/2+1.9)
                if any(math.dist(q, c) < 190 for c in cols) or not inside(walk_t, *q) or not inside(walk_t, *(q+n*sd*1.6)) or solid(*q, 1) or not far(*q, 2.4) or len(build_t.query(Point(q), predicate='dwithin', distance=2.6)): continue
                put('column', *q, rng.uniform(0, 6)); cols.append(tuple(q))
    # ---- corner turrets on the taller old blocks: where two street fronts meet at roughly a right angle
    # each building throws its own dice, so that a change to one leaves all other roofs as they were
    dice = lambda b, n: np.random.default_rng([n, abs(int(b['id'])) if b.get('id') else int(abs(b['r'][0][0])*100)])
    NO_TURRET = {18974, 2203495, 20573252}      # andrassy.py gives these their own roofline
    turret = []
    for b in rec:
        if b['part'] or b['m'] or b['s'] not in (1, 5) or b['h'] < 13.5 or b['shape'] not in ('gabled', 'hipped') or b['a'] < 250 or b.get('id') in NO_TURRET: continue
        rng = dice(b, 1)
        cc = b['r'][0]; cc = np.array([(cc[k], cc[k+1]) for k in range(0, len(cc), 2)]); E = b['e'][0]; m = len(cc)
        for k in range(m):
            a, c = cc[k-1]-cc[k], cc[(k+1) % m]-cc[k]; la, lc = np.hypot(*a), np.hypot(*c)
            if min(la, lc) < 9 or E[k-1] not in (0, 5) or E[k] not in (0, 5): continue
            a, c = a/la, c/lc; ang = math.degrees(math.acos(np.clip(a@c, -1, 1)))
            if not 62 < ang < 128 or rng.random() > .42: continue
            h = (a+c)/np.hypot(*(a+c)); q = cc[k]+h*(2.0/math.sin(math.radians(ang/2)))
            if len(build_t.query(Point(cc[k]+h*2), predicate='within')) == 0: continue
            # half of them stand on a round bay that hangs over the pavement from the first floor up (drawn by bake_city.gd, which knows the storeys)
            o = cc[k]+h*(1.2/math.sin(math.radians(ang/2))); ring = Point(o).buffer(2.45)
            if b['s'] == 1 and min(la, lc) > 11 and 70 < ang < 118 and dice(b, 7).random() < .55 and not len(drive_t.query(ring, predicate='intersects')) and len(build_t.query(ring, predicate='intersects')) == 1: q = o; b.setdefault('tb', []).append([round(float(v), 2) for v in o])
            put('turret', *q, math.atan2(-h[0], -h[1]), y=b['y']+b['h']); turret.append(tuple(q))
    turret_t = STRtree([Point(q) for q in turret])
    # ---- roof clutter, using the same height rule as the roof generator
    for it, b in zip(rec_items(g), rec):
        P = it; top = b['y']+b['h']; rh = b['rh']; a = b['a']
        if b['m'] or a < 60 or b['t'] in ('church', 'chapel', 'cathedral', 'basilica', 'synagogue', 'temple', 'mosque', 'shrine'): continue      # no chimneys on churches
        rng = dice(b, 2)
        x0, z0, x1, z1 = P.bounds; shapely.prepare(P)
        if b['shape'] in ('gabled', 'hipped') and rh > 1 and not b['part']:
            D = min(shapely.maximum_inscribed_circle(P, .3).length*.97, 8.5)
            small = b['h'] < 8.5 and a < 320      # a family house: one or two slim chimneys
            hall = flatroofs.use(b) == 'work'      # halls have fans on the ridge, no chimneys and no dormers
            for _ in range(int(min(a/350+1, 8)) if hall else 1+(a > 150) if small else int(min(max(a/85, 1), 9))):
                for _t in range(8):
                    x, z = rng.uniform(x0, x1), rng.uniform(z0, z1); dist = P.boundary.distance(Point(x, z)) if P.contains(Point(x, z)) else 0
                    if dist > max(D*.45, 1.2): put('fan', x, z, 0., top+rh*min(dist/D, 1)-.12, 0, 1.3) if hall else put('chimney', x, z, rng.choice([0, 1.57])+.3, top+rh*min(dist/D, 1)-(.4 if small else .6), 0, rng.uniform(.5, .66) if small else rng.uniform(.85, 1.25)); break
            if not hall and b['h'] > 5 and D > 3.5 and b['s'] not in (2, 3, 6) and (it_levels(g, b) or rng.random() < .22):
                cc = b['r'][0]; cc = [(cc[k], cc[k+1]) for k in range(0, len(cc), 2)]
                for p0, p1, e in zip(cc, cc[1:]+cc[:1], b['e'][0]):
                    L = math.dist(p0, p1)
                    if L < 6 or e not in (0, 5): continue
                    m = int((L-2.5)/3.6); d = ((p1[0]-p0[0])/L, (p1[1]-p0[1])/L); o = (d[1], -d[0])
                    for k in range(m): s = L*(k+.5)/m; x, z = p0[0]+d[0]*s-o[0]*1.5, p0[1]+d[1]*s-o[1]*1.5; None if len(turret_t.query(Point(x, z), predicate='dwithin', distance=3.6)) else put('dormer', x, z, math.atan2(o[0], o[1]), top+rh*1.5/D-.15)
    flatroofs.clutter(rec, rec_items(g), put)
    pack(OUT, 'street', v, att); pack(OUT, 'fence', fv, fa)
    json.dump(KINDS, open(OUT/'inst_kinds.json', 'w'))
    q = np.array(inst); st = ~np.isin(q[:, 0], [KINDS.index(k) for k in (*flatroofs.ON_ROOF, 'fuelpump') if k in KINDS]); bad = np.zeros(len(q), bool)
    w = np.flatnonzero(st); bad[w[np.unique(build_t.query(shapely.points(q[st][:, [1, 3]]), predicate='within')[0])]] = True; inst = q[~bad]
    # ---- posts that the map puts on rails or in a carriageway move to the kerb, or go if there is no room
    rail = unary_union([l.buffer(1.3) for l in tram]); way, edge, near_way = memo.once(CORE, 'way', (drive, rail), lambda: (lambda w: (w, w.buffer(.5).boundary, w.buffer(.12)))(unary_union([drive, rail]))); shapely.prepare(way); shapely.prepare(near_way); keep = np.ones(len(inst), bool); moved = under_deck = 0; span = [q for q in g['FLY'].P if q.get('span') and q['l'].intersects(WORLD)] if g.get('FLY') else []; over = [q['l'].buffer(q['hw'], cap_style='flat') for q in span]; over_t = STRtree(over)
    lake = unary_union([p.buffer(-.3) for p in g['lakes']]); shapely.prepare(lake)
    for j, q in enumerate(inst):
        k = KINDS[int(q[0])]; p = Point(q[1], q[3])
        if k in ('lamp', 'mast', 'armlamp', 'parklamp', 'bin', 'bench', 'bike', 'shelter') and lake.contains(p) and not deck_u.contains(p): keep[j] = False; continue
        if k == 'grate' and way.contains(p): keep[j] = False; continue
        if k in TALL and len(over) and any(q[2]+2 < (y := g['FLY'].height(span[i], q[1], q[3])) < q[2]+TALL[k]+1.2 for i in over_t.query(p, predicate='dwithin', distance=.4)): keep[j] = False; under_deck += 1; continue      # it would stick in the bridge above
        if k not in ('lamp', 'mast', 'armlamp', 'parklamp', 'signal', 'bin', 'bench', 'bike', 'shelter', 'tpole', 'statue', 'fountain') or (not near_way.contains(p) and not river.contains(p)): continue
        if deck_u.contains(p):
            keep[j] = q[2] > ground(q[1], q[3])+2 or not river.contains(p); continue
        s = edge.interpolate(edge.project(p)); keep[j] = s.distance(p) < 9 and not way.contains(s) and not river.contains(s) and not deck_u.contains(s) and not len(build_t.query(s, predicate='dwithin', distance=.3)); moved += keep[j]
        if keep[j]: inst[j, 1:4] = s.x, ground(s.x, s.y)+(WALK if inside(walk_t, s.x, s.y) else .1), s.y
    print('masts that would reach into a bridge above', under_deck); back = [0, 0]; shapely.prepare(rail)
    for j in np.flatnonzero(keep & np.isin(inst[:, 0], [KINDS.index(k) for k in clearway.SIZE if k in KINDS])):      # nothing reaches over the kerb: shelters, stalls, benches
        k = KINDS[int(inst[j, 0])]; x, y, z = map(float, inst[j, 1:4])
        if deck_u.contains(Point(x, z)) or y > ground(x, z)+1.: continue
        q = CLEAR.fit(k, x, z, float(inst[j, 4]), lambda o: not rail.intersects(o) and not len(build_t.query(o, predicate='intersects')))
        if q is None: keep[j] = False; back[1] += 1
        elif q != (x, z): inst[j, 1:4] = q[0], ground(*q)+y-ground(x, z), q[1]; back[0] += 1
    print('things pushed back from the kerb', back[0], 'left out for want of room', back[1])
    # ---- chimneys and dormers stand on the roof as it was really built, not on an estimate of it
    R = np.fromfile(OUT/'roof_v.bin', np.float32).reshape(-1, 3, 3).astype(float); lift = np.full(len(R), np.nan)
    for b in rec: lift[b['r0']//3:(b['r0']+b['rn'])//3] = b['y']+b['h']
    R[:, :, 1] += lift[:, None]; R = R[~np.isnan(lift)]; nr = np.cross(R[:, 1]-R[:, 0], R[:, 2]-R[:, 0]); up = np.abs(nr[:, 1]) > 1e-6; R, nr = R[up], nr[up]
    j = np.flatnonzero(np.isin(inst[:, 0], [KINDS.index(k) for k in ('chimney', 'dormer', 'fan')])); a, t = STRtree(shapely.polygons(R[:, :, [0, 2]])).query(shapely.points(inst[j][:, [1, 3]].astype(float)), predicate='intersects')
    yy = R[t, 0, 1]-((inst[j[a], 1]-R[t, 0, 0])*nr[t, 0]+(inst[j[a], 3]-R[t, 0, 2])*nr[t, 2])/nr[t, 1]; top = np.full(len(j), -1e9); np.maximum.at(top, a, yy)
    dorm = inst[j, 0] == KINDS.index('dormer'); keep[j] &= (top > -1e8) & ~(dorm & (np.abs(top-inst[j, 2]) > .9)); off = np.abs(top-inst[j, 2]) > .5; inst[j, 2] = top-np.where(dorm, .15, np.where(inst[j, 0] == KINDS.index('fan'), .08, .35)); print('roof objects re-seated', int(off.sum()))
    print('posts moved to the kerb', moved, 'dropped', int((~keep).sum())); inst = inst[keep]
    poles = [(KINDS.index(k), x, y, z, yaw, 0., s, (abs(x*7.3+z*3.1)) % 1) for k, x, z, yaw, y, s in skyline.lines['masts']]; inst = np.vstack([inst, np.array(poles, float)]) if poles else inst      # pylons and poles stand where the map has them
    inst = clear(inst, {(round(float(c[0]), 2), round(float(c[1]), 2)) for c in C})
    beds = flowerbeds.plant(g, KINDS.index('blooms'), (drive_t, walk_t, build_t), lambda x, z: WALK-.03 if inside(lawn_t, x, z) else .02); inst = np.vstack([inst, np.array(beds, float)]) if beds else inst
    party = xmas.plant(g, KINDS, inst, build_t, drive_t, lambda x, z: ground(x, z)+(WALK if inside(walk_t, x, z) else ROAD if inside(drive_t, x, z) else .02)); inst = np.vstack([inst, np.array(party, float)]) if party else inst
    np.asarray(inst, np.float32).tofile(OUT/'inst.bin'); c = Counter(KINDS[int(q[0])] for q in inst); print('instances', dict(c)); return memo.once(CORE, 'paved', (drive, ped, walk, under), lambda: unary_union([drive, ped, walk, under]))
def pack(OUT, name, v, a):
    """indexed mesh per 500 m chunk: <name>.bin = positions, uv, uv2, rgba, int32 index back to back; <name>.json = offsets"""
    if not len(v): return meshio.save_pack(OUT, name, np.zeros((0, 3)), np.zeros((0, 8)), 500)
    v = np.asarray(v, np.float32).reshape(-1, 3); a = np.asarray(a, np.float32).reshape(len(v), -1); a = np.pad(a, ((0, 0), (0, 5-a.shape[1]))); t = v.reshape(-1, 3, 3).mean(1); key = np.floor(t[:, [0, 2]]/500).astype(int); order = np.lexsort(key.T[::-1]); ks = key[order]; cut = np.flatnonzero(np.any(np.diff(ks, axis=0), 1))+1; off = 0; idx = []; tot = 0
    with io.BytesIO() as f:
        for part in np.split(order, cut):
            sel = (part[:, None]*3+np.arange(3)).ravel(); rows = np.concatenate([np.round(v[sel], 3), np.round(a[sel], 3)], 1); u, inv = np.unique(rows, axis=0, return_inverse=True); c = np.zeros((len(u), 4), np.float32); c[:, 1] = u[:, 7]; c[:, 3] = 1
            for arr in (u[:, :3], u[:, 3:5], u[:, 5:7], c): f.write(np.ascontiguousarray(arr, np.float32).tobytes())
            f.write(inv.ravel().astype(np.int32).tobytes()); idx.append([*map(int, key[part[0]]), off, len(u), len(sel)]); off += len(u)*44+len(sel)*4; tot += len(u)
        meshio.save_bytes(OUT/f'{name}.bin', f.getvalue())
    json.dump(idx, open(OUT/f'{name}.json', 'w')); print(name, len(v)//3, 'tris', tot, 'verts')
def polys_l(g): return [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and l.length > .3]
def rec_items(g): return [i['g'] for i in g['kept']]
def it_levels(g, b): return g['rlv'].get(b['id'], 0) >= 1
