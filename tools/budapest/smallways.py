"""Service roads, footways, cycle paths, steps, tracks and paths of the blocks outside the core, and cars on mapped car parks.
Used by build_data.py: paint() colours the ground picture, build() is called by streets.py and makes real surfaces, on() keeps trees and shrubs off.
Mapped: course, kind, surface and width where given. Guessed: other widths, surface where none is given (paved, but tracks and paths are earth),
which bays hold a car. Left out: pavements beside streets (streets.py makes them), ways in tunnels, inside buildings or on bridges."""
import contextlib, json, math, multiprocessing, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, shapely
import memo, airplan, bays, clearway, kerbs, memento, subways
from region import CORE
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree

SOFT = {'ground', 'dirt', 'grass', 'unpaved', 'sand', 'compacted', 'fine_gravel', 'gravel', 'earth', 'mud', 'woodchips', 'pebblestone', 'wood', 'grass_paver', 'rock', 'stone'}
WIDTH = dict(service=4.4, driveway=3.0, parking_aisle=5.6, alley=3.6, cycleway=2.4, footway=2.0, path=1.3, track=2.6, steps=2.4)
PAVED = {'paving_stones': 2., 'bricks': 2., 'sett': 6., 'cobblestone': 6., 'unhewn_cobblestone': 6.}
COLOUR = {'soft': (132, 116, 90), 1.: (106, 104, 101), 2.: (136, 130, 120), 3.: (122, 119, 113), 6.: (124, 118, 108)}

HAND = [(-3655, -1060, -3010, -160), (-3267, 1510, -2450, 1890), (-7190, -1250, -6337, -285), (-5542, 1573, -4775, 1890)]      # Kissvábhegy, Sas-hegy, Normafa, Ördög-orom: made by hand, with their own paths


def source(g): return g['SRC'] if g['BLOCK'] else g['SRC'].parent/'city'/'osm'      # the core's own map has neither small ways nor railways
def extra(g, n):
    """elements of a map file that the test blocks of the core lack: theirs come from the whole city's file"""
    from blocks import MAP
    f = source(g)/f'{n}.json'; e = json.loads(f.read_text())['elements'] if f.exists() else []; return e or json.loads((MAP/f'{n}.json').read_text())['elements']
def ours(g, m=0):
    """where the core may get small ways and tracks: not in the hand-made places and not on Castle Hill"""
    if g['BLOCK']: return g['WORLD'].buffer(m)
    import castle; return g['WORLD'].buffer(m).difference(shapely.union_all([shapely.box(*b) for b in HAND]+[castle.plateau(g['SRC'], g['proj']).buffer(45)]))


# the finely modelled ground of the hills; their scripts draw the paths in it, Kissvábhegy and Ördög-orom also their steps
WINDOWS = [(-3615, -937, -3114, -424), (-3228, 1550, -2489, 1851), (-7153, -1212, -6377, -324), (-5503, 1613, -4814, 1851)]
def allowed(g, k, m=0):
    """where a small way of kind k is drawn here"""
    W = g['WORLD'].buffer(m)
    if g['BLOCK']: return W
    out = [HAND[1]]+([] if k == 'service' else [HAND[0], WINDOWS[2], WINDOWS[3]] if k == 'steps' else WINDOWS); return W.difference(shapely.union_all([shapely.box(*b) for b in out]))


def hand(t):
    """handrails of steps: 1 right, 2 left, 4 in the middle, 8 side not mapped"""
    v = (t.get('handrail:right') in ('yes', 'both'))+2*(t.get('handrail:left') in ('yes', 'both'))+4*(t.get('handrail:center') == 'yes'); return v or (3 if t.get('handrail') == 'both' else 8 if t.get('handrail') == 'yes' else 0)


SIDE = 400.; TASK = {}
def _piece(b):
    """cover() for one square; worked out 2 m beyond its edge, so that the rounding of corners does not show there"""
    e = b.buffer(2., join_style='mitre'); near = lambda t: shapely.intersection(t.geometries[t.query(e, predicate='intersects')], e)
    u = shapely.union_all(near(TASK['add'])).intersection(TASK['area'].intersection(e)).difference(shapely.union_all(near(TASK['cut'])))
    return u.buffer(-.12, quad_segs=1).buffer(.12, quad_segs=1).intersection(b)
def cover(add, area, cut):
    """all of `add` within `area` that nothing of `cut` lies on, without slivers under 24 cm; square by square, because one large sum of a whole city part takes minutes"""
    parts = lambda G: STRtree([p for g in G for p in shapely.get_parts(g) if p.area > 0])
    TASK.update(add=parts(add), area=area, cut=parts(cut))
    if not len(TASK['add'].geometries): TASK.clear(); return shapely.Polygon()
    x0, z0, x1, z1 = shapely.total_bounds(TASK['add'].geometries)
    B = [shapely.box(x, z, x+SIDE, z+SIDE) for x in np.arange(x0, x1, SIDE) for z in np.arange(z0, z1, SIDE)]; B = [B[i] for i in np.unique(TASK['add'].query(B, predicate='intersects')[0])]
    with ProcessPoolExecutor(6, mp_context=multiprocessing.get_context('fork')) if CORE else contextlib.nullcontext() as ex: out = list(ex.map(_piece, B, chunksize=4) if CORE else map(_piece, B))
    TASK.clear(); return shapely.union_all(out).simplify(.06)

class Ways:
    def __init__(s, g):
        s.g = g; s.W = []; W = allowed(g, 'service', 12); shapely.prepare(W); s.area = allowed(g, 'service'); shapely.prepare(s.area); may = {} if g['BLOCK'] else {k: allowed(g, k) for k in ('service', 'footway', 'path', 'track', 'cycleway', 'steps')}; old = Polygon()
        if not g['BLOCK']: import castle; old = castle.plateau(g['SRC'], g['proj']).buffer(2); shapely.prepare(old)
        s.apron = airplan.concrete(g['WORLD'])      # roads across the airport's concrete are only painted lines
        below = subways.ids()
        for e in json.load(open(source(g)/'w.json'))['elements']:
            t = e['tags']; k = t.get('highway')
            if e['id'] in below: continue      # stairs and passages under the street
            if e['type'] != 'way' or k not in ('service', 'footway', 'path', 'track', 'cycleway', 'steps') or len(e['geometry']) < 2: continue
            if t.get('footway') in ('sidewalk', 'crossing', 'access_aisle') or t.get('cycleway') == 'crossing' or t.get('path') == 'crossing' or t.get('area') == 'yes' or t.get('indoor') == 'yes' or t.get('tunnel', 'no') != 'no' or t.get('bridge', 'no') != 'no' or t.get('covered', 'no') != 'no' or '-' in t.get('layer', '')+t.get('level', ''): continue
            l = LineString(g['ln'](e['geometry']))
            if not l.intersects(W): continue
            if not g['BLOCK']: l = l.intersection(may[k]); l = max(shapely.get_parts(l), key=lambda q: q.length, default=l)
            if l.geom_type != 'LineString' or l.is_empty: continue
            sub = t.get('service') if k == 'service' else k; w = min(max(g['num'](t.get('width')) or WIDTH.get(sub, WIDTH[k]), 1.), 9.); sf = 'gravel' if e['id'] in memento.PATHS else t.get('surface', '').split(':')[0]
            B = g['FLY'].rest(l, 'w') if k != 'service' or not s.apron.intersects(l) else [q for p in g['FLY'].rest(l, 'w') for q in shapely.get_parts(p.difference(s.apron)) if q.length > 6]; soft = sf in SOFT or not sf and (k == 'path' or k == 'track' and t.get('tracktype') != 'grade1'); s.W += [dict(l=p, w=w, k=k, sub=sub, kind='soft' if soft else PAVED.get(sf, 1. if k == 'service' else 2. if old.contains(p) else 3.), id=e['id'], hand=hand(t) if k == 'steps' else 0, **({'lit': 1} if t.get('lit', 'no') not in ('no', 'disused', 'limited') else {})) for p in B]
        if not g['BLOCK']:      # for the scripts of the hills: the fine ground keeps still under these, as under streets
            hills = shapely.union_all([shapely.box(*b) for b in WINDOWS]); (g['OUT']/'byways.json').write_text(json.dumps([dict(k='minor', p=[round(float(v), 2) for c in q['l'].coords for v in c[:2]], w=q['w'], br=0, one=False) for q in s.W if q['k'] in ('service', 'steps') and q['l'].intersects(hills)]))
        for q in kerbs.table()[1]:      # pavements that run beyond a strip of grass
            l = LineString(np.reshape(q['p'], (-1, 2)))
            if q['id'] in below or not l.intersects(W): continue
            for p in shapely.get_parts(l if g['BLOCK'] else l.intersection(s.area)):
                sf = q['sf'].split(':')[0]
                if p.geom_type == 'LineString' and p.length > 2: s.W += [dict(l=r, w=q['w'], k='footway', sub='footway', kind='soft' if sf in SOFT else PAVED.get(sf, 3.), id=q['id'], apart=1) for r in g['FLY'].rest(p, 'w')]
        # paved squares, drawn as areas: the walking lines that the map runs across them are not paths of their own; small lawns and beds inside stay green
        s.squares = []; near = s.area.envelope; P = lambda e: g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e)
        for e in json.load(open(source(g)/'r.json'))['elements']+json.load(open(source(g)/'w.json'))['elements']:
            t = e['tags']; k = t.get('highway')
            if e['type'] == 'node' or k not in ('pedestrian', 'footway', 'living_street', 'service') or e['type'] == 'way' and t.get('area') != 'yes' or e['id'] in below: continue
            if any(t.get(q, 'no') != 'no' for q in ('tunnel', 'bridge', 'covered', 'indoor')) or '-' in t.get('layer', '')+t.get('level', '') or t.get('level', '0') not in ('0', '') or 'aluljáró' in t.get('name', ''): continue
            p = P(e)
            if p is None or p.is_empty or not p.intersects(near): continue
            p = shapely.make_valid(p).intersection(s.area); sf = t.get('surface', '').split(':')[0]
            if p.area > 12: s.squares.append((p, 'soft' if sf in SOFT else PAVED.get(sf, 1. if k == 'service' else 3. if sf in ('asphalt', 'concrete', 'paved') else 2.)))
        s.square = shapely.union_all([p for p, k in s.squares if k != 1.]); shapely.prepare(s.square); L = g.get('LAND') or g.get('YARD')
        lawn = [p for p, t, _ in L.E if (t.get('landuse') in ('grass', 'flowerbed', 'village_green') or t.get('leisure') in ('garden', 'park', 'playground') or t.get('natural') in ('shrubbery', 'scrub', 'water', 'grassland')) and p.area < .6*s.square.area and p.intersects(s.square)] if L and not s.square.is_empty else []
        for i, (p, k) in enumerate(s.squares):
            q = [l for l in lawn if l.area < .6*p.area and l.intersects(p)]
            if q: s.squares[i] = p.difference(shapely.union_all(q)), k
        s.plaza = shapely.union_all([p for p, k in s.squares if k != 'soft']); shapely.prepare(s.plaza)      # no gardens and no scattered trees here
        s.bays = bays.Bays(g, s.area, source(g)/'u.json')
        s.hard = [q for q in s.W if q['kind'] != 'soft']; s.tree = STRtree([q['l'].buffer(q['w']/2+.45, quad_segs=2) for q in s.W]+[q['l'].buffer(1.6) for q in g['FLY'].of('w')])
    def on(s, p):
        """which of the points stand on a small way"""
        out = np.zeros(len(p), bool)
        if len(p) and s.W: out[s.tree.query(shapely.points(np.asarray(p, float)[:, :2]), predicate='within')[0]] = True
        return out
    def traces(s):
        """trodden shortcuts over the lawn where two paved paths meet at about a right angle; one corner in three, a guess"""
        arms = {}; out = []; key = lambda p: (round(p[0], 1), round(p[1], 1)); D = 4.5; u32 = lambda *v: zlib.crc32(repr(v).encode())/2**32
        for q in s.hard:
            if q['k'] not in ('footway', 'path', 'cycleway'): continue
            c = np.array(q['l'].coords)[:, :2]; at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
            for i, p in enumerate(c):
                for sg in (1, -1):
                    if (at[-1]-at[i] if sg > 0 else at[i]) > 11: arms.setdefault(key(p), []).append((q, at[i], sg))
        for p, A in arms.items():
            if len(A) < 2 or not shapely.intersects_xy(s.area, *p): continue
            o = np.array(p); ways = [(q, v, sg, np.array(q['l'].interpolate(v+sg*D).coords[0][:2])-o) for q, v, sg in A]; ways.sort(key=lambda a: math.atan2(a[3][1], a[3][0]))
            for j in range(len(ways)):
                a, b = ways[j], ways[(j+1) % len(ways)]; turn = math.degrees(math.atan2(a[3][0]*b[3][1]-a[3][1]*b[3][0], a[3] @ b[3]))
                if not 55 < turn < 125 or u32(p, j) > .33: continue
                r = D+4.5*u32(j, p); e, f = (np.array(w[0]['l'].interpolate(w[1]+w[2]*(r+w[0]['w']/2)).coords[0][:2]) for w in (a, b)); m = (e+f)/2; m = m+(o-m)*(.12+.15*u32(p, j, 1)); out.append(LineString([e, (e+m)/2+(o-m)*.08, m, (f+m)/2+(o-m)*.08, f]))
        return out
    def paint(s, im):
        g = s.g; Z = 3; size = (im.size[0]*Z, im.size[1]*Z); M = g['MPP']/Z; T = s.traces()
        if T:      # only where the ground is green
            lay = Image.new('L', size, 0); d = ImageDraw.Draw(lay)
            for l in T: d.line([((x-g['x0'])/M, (z-g['z0'])/M) for x, z in l.coords], fill=255, width=3, joint='curve')
            a = np.asarray(im)[:, :, :3].astype(int); v = np.asarray(lay.resize(im.size, Image.BOX)); v = np.where(a[:, :, 1] > np.maximum(a[:, :, 0], a[:, :, 2])+4, v, 0); im.paste((*COLOUR['soft'], 255), mask=Image.fromarray(np.minimum(v*1.25, 255).astype(np.uint8))); print('trodden shortcuts', len(T), [tuple(round(float(u)) for u in l.coords[2]) for l in T[::max(len(T)//4, 1)][:4]])
        for kind in ('soft', 3., 2., 6., 1.):
            lay = Image.new('L', size, 0); d = ImageDraw.Draw(lay)
            for q in s.W:
                if q['kind'] == kind: d.line([((x-g['x0'])/M, (z-g['z0'])/M) for x, z in q['l'].coords], fill=255, width=max(round((q['w']-(0. if kind == 'soft' else .9))/M), 1 if kind != 'soft' else 2), joint='curve')      # hard ways have a surface of their own, their colour stays under it
            if kind not in ('soft', 1.) and not s.square.is_empty: [d.polygon([((x-g['x0'])/M, (z-g['z0'])/M) for x, z in p.exterior.coords], fill=0) for p in g['polys'](s.square)]
            for a, k in s.squares:
                if k != kind: continue
                for p in g['polys'](a):
                    x0, z0, x1, z1 = p.bounds; o = max(int((x0-g['x0'])/M)-1, 0), max(int((z0-g['z0'])/M)-1, 0); r = min(int((x1-g['x0'])/M)+2, size[0]), min(int((z1-g['z0'])/M)+2, size[1])
                    if r[0] <= o[0] or r[1] <= o[1]: continue
                    m = Image.new('L', (r[0]-o[0], r[1]-o[1]), 0); e = ImageDraw.Draw(m); f = lambda c: [((x-g['x0'])/M-o[0], (z-g['z0'])/M-o[1]) for x, z in c.coords]; e.polygon(f(p.exterior), fill=255); [e.polygon(f(h), fill=0) for h in p.interiors]; lay.paste(255, o, m)
            lay = lay.resize(im.size, Image.BOX); im.paste((*COLOUR[kind], 255), mask=lay.point(lambda v: int(v*.8)) if kind == 'soft' else lay)
        return im
    def build(s, surface, tri, taken, build_t, dt, ground, put, rng, tracks=()):
        """taken: carriageways, pavements, water; surface, tri, put: helpers of streets.py"""
        W = s.area.difference(s.g['SUBWAYS'].open.buffer(.28)); done = [taken]; km = {}; beds = shapely.union_all([l.buffer(1.55, cap_style='flat') for l in tracks if l.intersects(s.plaza)]) if len(s.squares) else s.plaza
        for kind, lift in ((1., .24), (6., .24), (2., .22), (3., .22)):
            L = [q for q in s.hard if q['kind'] == kind and not (q['k'] == 'steps' and s.stairs(q, tri, ground))]
            Q = [p for p, k in s.squares if k == kind]
            if not L and not Q: continue
            l, cut = [q['l'].simplify(.1) for q in L], done if kind == 1. else done+[s.square]; own = [p.buffer(.08, join_style='mitre') for p in s.bays.hard()] if kind == 1. else []
            u = memo.once(True, f'ways{kind:.0f}', (memo.code(cover, _piece), l, [q['w'] for q in L].__repr__(), W, cut, own), lambda: cover([a.buffer(q['w']/2, quad_segs=3) for a, q in zip(l, L)]+own, W, cut))
            if Q: q = memo.once(True, f'squares{kind:.0f}', (memo.code(cover, _piece), Q, W, done, beds, u), lambda: cover(Q, W, [*done, beds, u]));
            if Q and not q.is_empty: surface(q, kind, lift, 5. if kind == 2. else 3.); done.append(q); km['squares %d ha' % kind] = round(q.area/1e4, 1)
            if not u.is_empty: surface(u, kind, lift); done.append(u)
            km[kind] = round(sum(q['l'].intersection(W).length for q in L)/1000, 1)
        print('small ways, km', km); s.cars(build_t, dt, ground, put, rng)
    def stairs(s, q, tri, ground):
        """steps with level treads and upright fronts where the ground really climbs; False: too flat, an even way"""
        l = q['l']
        if not s.g['WORLD'].contains(l) or l.length < 1.5: return not s.g['WORLD'].intersects(l.centroid)
        rise = abs(ground(*l.coords[0])-ground(*l.coords[-1])); n = round(rise/.16)
        if n < 2: return False
        if not hasattr(s, 'clear'): s.clear = clearway.streets(s.g['roads']), clearway.pavements(s.g['roads'])
        T = []
        for p in clearway.steps(l, *s.clear, ground):
            n = max(min(round(abs(ground(*p.coords[0])-ground(*p.coords[-1]))/.16), int(p.length/.28)), 1); at = [np.array(p.interpolate(v).coords[0]) for v in np.linspace(0, p.length, n+1)]; T += zip(at, at[1:])
        for a, b in T:
            d = (b-a)/max(np.hypot(*(b-a)), 1e-6); m = np.array([-d[1], d[0]])*q['w']/2; c = [a+m, b+m, b-m, a-m]
            if (o := Polygon(c)).intersection(s.clear[0].near(o, 0.)).area > .02: continue      # a wide stair that meets the street at an angle
            y = max(ground(*k) for k in c)+.05; p = [(x, y, z) for x, z in c]; tri(p[:3], 3.); tri([p[0], p[2], p[3]], 3.)
            for e, f in ((p[0], p[3]), (p[1], p[2]), (p[0], p[1]), (p[2], p[3])):      # fronts and sides, down into the slope
                yb = min(ground(e[0], e[2]), ground(f[0], f[2]))-.1; r = [e, f, (f[0], yb, f[2]), (e[0], yb, e[2])]; tri(r[:3], 7., 0., ((0, 0), (0, q['w']), (0, q['w']))); tri([r[0], r[2], r[3]], 7., 0., ((0, 0), (0, q['w']), (0, 0)))
        return True
    def lots(s):
        g = s.g; E = [e for e in json.load(open(source(g)/'u.json'))['elements'] if e['type'] != 'node' and e['tags'].get('amenity') == 'parking']; P = [(g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e), e['tags'], e['id']) for e in E]; return [(shapely.make_valid(p), t, i) for p, t, i in P if p is not None and not p.is_empty and p.intersects(s.area)]
    def cars(s, build_t, dt, ground, put, rng):
        W = s.area; lots = [p for p, t, _ in (s.g['LAND'].E if s.g['LAND'] else s.lots()) if t.get('amenity') == 'parking' and t.get('parking', 'surface') not in ('underground', 'multi-storey', 'rooftop', 'street_side', 'lane')]
        if s.bays.b: lots = [p for p in lots if len(s.bays.t.query(p, predicate='intersects')) < 3]      # mapped bays are filled as they are
        aisles = [q['l'] for q in s.W if q['sub'] == 'parking_aisle']; at = STRtree(aisles) if aisles else None; C = []
        for p in lots:
            L = [aisles[k] for k in at.query(p, predicate='intersects')] if at else []; rows = []; fill = rng.uniform(.35, .85)
            if sum(l.intersection(p).length for l in L) > 12:
                for l in L: rows += [(l, 5.4), (l, -5.4)]
            elif p.area < 2500:      # no aisle mapped: rows along the longer side
                c = np.array(p.minimum_rotated_rectangle.exterior.coords); a, b, d = (c[0], c[1], c[2]) if np.hypot(*(c[1]-c[0])) > np.hypot(*(c[2]-c[1])) else (c[1], c[2], c[3]); n = d-b; w = np.hypot(*n); n = n/max(w, 1e-6); rows = [(LineString([a+n*v, b+n*v]), 0) for v in np.concatenate([[w/2]] if w < 9 else [[2.7, w-2.7]] if w < 24 else [np.arange(2.7, w-2, 16), np.arange(13.4, w-2, 16)])]
            inner = p.buffer(-1.2); shapely.prepare(inner)
            for l, off in rows:
                if l.length < 5: continue
                v = np.arange(2, l.length-1, 2.65); v = v[rng.random(len(v)) < fill]
                if not len(v): continue
                a = shapely.get_coordinates(shapely.line_interpolate_point(l, v-.4)); b = shapely.get_coordinates(shapely.line_interpolate_point(l, v+.4)); d = b-a; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; m = np.column_stack([-d[:, 1], d[:, 0]]); q = (a+b)/2+m*off; ok = shapely.contains_xy(inner, q); C += [(*u, *f*(1 if rng.random() < .7 else -1)) for u, f in zip(q[ok], m[ok])]
        own = len(C); C += s.bays.cars(rng)
        if not C: return
        C = np.array(C); own = np.arange(len(C)) >= own; car = shapely.linestrings(np.stack([C[:, :2]-C[:, 2:]*2.1, C[:, :2]+C[:, 2:]*2.1], 1)); ok = shapely.contains(W, shapely.points(C[:, :2]))
        ways = STRtree([q['l'] for q in s.hard])
        for t, r in ((build_t, 1.15), (dt, 4.2), (ways, 2.4)): hit = np.zeros(len(C), bool); hit[np.unique(t.query(car, predicate='dwithin', distance=r)[0])] = True; ok &= ~hit | own & (t is not build_t)      # a mapped bay may lie at the edge of a street
        pairs = STRtree(car[ok]).query(car[ok], predicate='dwithin', distance=1.9); bad = {max(a, b) for a, b in pairs.T if a != b}; n = 0
        for j, (x, z, fx, fz) in enumerate(C[ok]):
            if j in bad: continue
            ya, yb = ground(x-fx*1.4, z-fz*1.4), ground(x+fx*1.4, z+fz*1.4); put(['car', 'hatch', 'hatch', 'car', 'van'][int(rng.random()*4.35)], x, z, math.atan2(fx, fz), (ya+yb)/2+.05, math.atan2(yb-ya, 2.8), 1.); n += 1
        print('cars on car parks', n, 'mapped bays', len(s.bays.b))
