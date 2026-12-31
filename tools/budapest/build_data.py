"""OSM + elevation -> compact geometry for the Godot city builder.
usage: build_data.py <osm_dir> <out_dir>
World: East=+x, South=+z (same projection as geojson_projector.gd); y=0 is the Danube surface."""
import json, math, sys, random, re
from pathlib import Path
import numpy as np, shapely
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import polygonize, unary_union, linemerge
from shapely.strtree import STRtree

sys.path.insert(0, str(Path(__file__).parent)); import lanes as lane, streets, landmarks, gardens, tidy, elevation, meshio, memo, os, faulthandler, signal
faulthandler.register(signal.SIGUSR1); faulthandler.dump_traceback_later(600, repeat=True)      # prints the line it is at: after kill -USR1 <process>, and every ten minutes
from elevation import blur
import ages, doors, extras, kerbs, roadplan, roadsmooth
from region import BLOCK, CORE, seed
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
LAT0, LON0, R = 47.4975, 19.0550, 6378137.0
BB = (47.472, 18.925, 47.535, 19.088)   # inner city + the whole XII district
WATER_ASL, QUAY, CELL, MPP = 97.0, 5.5, 12.5, 2.0
random.seed(7 if CORE else BLOCK['id']*101+7)
def proj(lat, lon):
    return ((lon-LON0)*math.pi/180*R*math.cos(math.radians(LAT0)), -(lat-LAT0)*math.pi/180*R)
x0, z1 = proj(BB[0], BB[1]); x1, z0 = proj(BB[2], BB[3])
if BLOCK: x0, z0, x1, z1 = BLOCK['pad']      # the block and its surroundings; blocks.py trims the result
WORLD = box(x0, z0, x1, z1); HOME = Path(BLOCK['home']) if BLOCK else SRC
def load(n):
    """original extract merged with its '2' extension (which holds ways and relations together)"""
    out = {(e['type'], e['id']): e for e in json.load(open(SRC/f'{n}.json'))['elements']}
    for e in json.load(open(SRC/f'{n[0]}2.json'))['elements']:
        if (e['type'] == 'relation') == (len(n) == 2): out.setdefault((e['type'], e['id']), e)
    return list(out.values())
ln = lambda g: [proj(p['lat'], p['lon']) for p in g if p]

def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]
def way_poly(e):
    c = ln(e.get('geometry', []))
    return shapely.make_valid(Polygon(c)) if len(c) >= 4 and c[0] == c[-1] else None
def rel_poly(e):
    role = {'outer': [], 'inner': []}
    for m in e['members']:
        if m['type'] == 'way' and m.get('geometry'):
            c = ln(m['geometry'])
            if len(c) > 1: role['inner' if m['role'] == 'inner' else 'outer'].append(LineString(c))
    mk = lambda L: unary_union(list(polygonize(unary_union(L)))) if L else Polygon()
    o = mk(role['outer'])
    return shapely.make_valid(o.difference(mk(role['inner']))) if not o.is_empty else None

# ---------------------------------------------------------------- areas
A = [e for e in load('a') if e['type'] != 'relation'] + load('ar')
import crowns, halls, galleries, bigshops, newfronts, treekinds, passages, sites, flatroofs, murals, rarities, andrassy, budavar, citypark, dips, subways, facts, flyovers, boulevard, gellert, hegyvidek, innercity, grounds, island, jewish, kobanya, southpest, wekerle, ujpest, airport, eastpest, memento, southbuda, landuse, arenas, northpest, obuda, oldbridges, elisabeth, outerpest, parliament, pest, rozsadomb, ruins, stations, streams, railways, skyline, ujbuda, smallways, wings
river, lakes, green, wood, bridges, tree_nodes = [], [], [], [], {}, []; FEW = []      # FEW: green, but with few trees
for e in A:
    t = e.get('tags', {})
    if e['type'] == 'node': tree_nodes.append(proj(e['lat'], e['lon'])); continue
    g = rel_poly(e) if e['type'] == 'relation' else way_poly(e)
    if g is None or g.is_empty: continue
    if t.get('man_made') == 'bridge': bridges[e['id']] = (t.get('name', ''), g); continue
    g = g.intersection(WORLD)
    if g.is_empty: continue
    if t.get('natural') == 'water': (river if t.get('water') == 'river' or landuse.ON and t.get('water') == 'harbour' else lakes).append(g)
    elif t.get('natural') == 'wood' or t.get('landuse') == 'forest': wood.append(g)
    elif t.get('natural') != 'tree_group': green.append(g); FEW.append(g) if landuse.ON and t.get('landuse') in ('meadow', 'grass') else None
river = unary_union(river).buffer(0)
lakes = [p for g in lakes for p in polys(g) if p.area > 60 and not river.contains(p.representative_point())]
green_u, wood_u = unary_union(green), unary_union(wood)
print('river km2 %.2f lakes %d green km2 %.2f' % (river.area/1e6, len(lakes), green_u.area/1e6))

# ---------------------------------------------------------------- terrain
NX, NZ = (BLOCK['nx'], BLOCK['nz']) if BLOCK else (int((x1-x0)/CELL)+2, int((z1-z0)/CELL)+2)
gx, gz = np.meshgrid(x0+np.arange(NX)*CELL, z0+np.arange(NZ)*CELL)
if CORE:
    tiles = {}
    for f in (SRC/'dem').glob('*.png'):
        tx, ty = map(int, f.stem.split('_')); a = np.asarray(Image.open(f).convert('RGB')).astype(np.float64)
        tiles[tx, ty] = a[..., 0]*256 + a[..., 1] + a[..., 2]/256 - 32768
    tx0, ty0 = min(t[0] for t in tiles), min(t[1] for t in tiles)
    W, H = max(t[0] for t in tiles)-tx0+1, max(t[1] for t in tiles)-ty0+1
    dem = np.zeros((H*256, W*256))
    for (a, b), v in tiles.items(): dem[(b-ty0)*256:(b-ty0+1)*256, (a-tx0)*256:(a-tx0+1)*256] = v
    dem = blur(dem, 3)
    lon = LON0+np.degrees(gx/(R*math.cos(math.radians(LAT0)))); lat = LAT0+np.degrees(-gz/R)
    px = ((lon+180)/360*2**14-tx0)*256-.5
    py = ((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*2**14-ty0)*256-.5
    ix, iy = px.astype(int), py.astype(int); fx, fy = px-ix, py-iy
    hgt = (dem[iy, ix]*(1-fx)+dem[iy, ix+1]*fx)*(1-fy)+(dem[iy+1, ix]*(1-fx)+dem[iy+1, ix+1]*fx)*fy
    E = elevation.Elevation(SRC, hgt, gx, gz, CELL, river); hgt = E.with_quay(WATER_ASL+QUAY)-WATER_ASL      # rooftops out, known heights in (altitude.json)
else:      # cut from the finished heights of the whole city, on the same grid points
    city = np.load(BLOCK['heights']); CG, cx0, cz0 = city['h'].astype(float), float(city['x0']), float(city['z0']); ci, cj = round((x0-cx0)/CELL), round((z0-cz0)/CELL); hgt = CG[cj:cj+NZ, ci:ci+NX].copy()
    if hgt.shape != (NZ, NX) or not np.isfinite(hgt).all(): sys.exit(f"{BLOCK['name']}: no ground heights for all of it")
P2 = shapely.points(gx, gz)
if CORE: untouched = hgt.copy(); hgt[shapely.contains(river.buffer(14), P2)] = QUAY
if CORE: gellert.level(globals()); island.level(globals()); ruins.level(globals())
lake_y = []
def around(p, r): return shapely.contains(p.buffer(CELL*r), P2)
for p in lakes:
    if p.area > 1500 and CORE: m = around(p, 1.5); y = float(hgt[m].min()) if m.any() else QUAY; hgt[m] = y
    elif p.area > 1500: m = shapely.contains(p, P2); m = m if m.any() else around(p, .8); y = float(np.median(hgt[m])) if m.any() else QUAY      # cityground.py has levelled these
    else:      # a pond: the middle height round it, and the ground is made level unless that would cut deep or reach the edge of the region
        m = around(p, .8); y = float(np.median(hgt[m])) if m.any() else QUAY; m = around(p, 1.5)
        if p.area > 250 and m.any() and np.ptp(hgt[m]) < 3.5 and box(x0, z0, x1, z1).exterior.distance(p) > 45 and not river.dwithin(p, 60): hgt[m] = y
    lake_y.append(y)
if CORE:      # waters that touch lie at one height, such as the two halves of the lake in the City Park
    for a, p in enumerate(lakes):
        for b in range(a):
            if min(p.area, lakes[b].area) > 1500 and p.dwithin(lakes[b], 1.): y = min(lake_y[a], lake_y[b]); lake_y[a] = lake_y[b] = y; hgt[around(p, 1.5) | around(lakes[b], 1.5)] = y
lake_y = [y+.12 for y in lake_y]
if CORE: import castle; before_ = hgt.copy(); hgt = castle.terrace(hgt, SRC, proj, x0+np.arange(NX)*CELL, z0+np.arange(NZ)*CELL); foot = (np.abs(hgt-before_) > .01) & ~shapely.dwithin(castle.plateau(SRC, proj).exterior, P2, 7); hgt = budavar.level(hgt, x0+np.arange(NX)*CELL, z0+np.arange(NZ)*CELL)      # ramparts of Castle Hill
if CORE:      # streets level across the slope; what was shaped above stays, of the ramparts only the strip along the wall
    import grading, smallways; fixed = (np.abs(hgt-untouched) > .01) & ~foot; fixed |= shapely.contains(unary_union([river.buffer(14.1), *(p.buffer(CELL*1.5) for p in lakes if p.area > 250), gellert.forecourt().buffer(CELL*.75)]), P2)      # the fine ground of the places made by hand follows this grid beside streets
    fixed |= E.hold > .5      # bridge heads keep their surveyed height: levelling dragged the Buda head of Erzsébet híd 3 m down towards the quay
    known = E.points(); known = known[(known[:, 0] > x0+30) & (known[:, 0] < x1-30) & (known[:, 1] > z0+30) & (known[:, 1] < z1-30)]      # these points keep their height, the ground beside them may move
    hgt = grading.level(hgt, x0, z0, fixed, edge=5, hold=known); import crags; hgt = crags.squeeze(hgt, x0, z0, fixed | shapely.contains(E.known(), P2))
_city = []
def ground(x, z):
    if CORE and not (x0 <= x <= x1 and z0 <= z <= z1):      # out there the grid of the core ends in its edge: models and hand-made places stand on the ground of the whole city
        if not _city: q = np.load(OUT/'city_height.npz'); _city.append((q['h'], float(q['x0']), float(q['z0'])))
        H, hx, hz = _city[0]; u = min(max((x-hx)/CELL, 0), H.shape[1]-1.001); v = min(max((z-hz)/CELL, 0), H.shape[0]-1.001); i, j = int(u), int(v); u -= i; v -= j
        a, b, c, d = H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]
        return float(a+(b-a)*u+(c-a)*v if u+v <= 1 else d+(c-d)*(1-u)+(b-d)*(1-v))
    u = min(max((x-x0)/CELL, 0), NX-1.001); v = min(max((z-z0)/CELL, 0), NZ-1.001)
    i, j = int(u), int(v); u -= i; v -= j
    a, b, c, d = hgt[j, i], hgt[j, i+1], hgt[j+1, i], hgt[j+1, i+1]
    return float(a+(b-a)*u+(c-a)*v if u+v <= 1 else d+(c-d)*(1-u)+(b-d)*(1-v))
print('terrain', NX, NZ, 'max %.0f m' % hgt.max())
if CORE: E.report(lambda x, z: ground(x, z)+WATER_ASL)
def far_ground(x, z):      # also beyond the surroundings of a block, for the far end of a bridge
    if CORE or WORLD.contains(Point(x, z)): return ground(x, z)
    return float(CG[min(max(round((z-cz0)/CELL), 0), CG.shape[0]-1), min(max(round((x-cx0)/CELL), 0), CG.shape[1]-1)])

# ---------------------------------------------------------------- mesh sinks
class Done(list):      # whatever is drawn after saving would be lost without a word
    def __iadd__(s, o): raise RuntimeError('drawn after its file was saved')
class Sink:
    def __init__(s): s.v = []; s.c = []; s.marks = []
    def mark(s, n0, alpha): s.marks.append((n0, len(s.v), alpha))      # what was drawn since n0: see LAYERS in meshio.py
    def tri(s, a, b, c, col): s.v += (a, b, c); s.c += (col,)*3
    def quad(s, a, b, c, d, col): s.tri(a, b, c, col); s.tri(a, c, d, col)
    def save(s, n):
        meshio.save_mesh(OUT, n, s.v, s.c, marks=s.marks); s.v, s.c = Done(s.v), Done(s.c)
def cdt(poly):
    out = []
    for p in polys(poly):
        if p.area < .02: continue
        out += meshio.triangles(p)
    return out

# ---------------------------------------------------------------- bridges
RIVER_BR = {197110386: 'chain', 197315957: 'liberty', 197376889: 'elisabeth', 138015171: 'petofi', 20407774: 'margaret'}
props, decks = Sink(), []; LIGHTS = []      # single lamps (x, y, z, strength, colour, size) for night.gd: colours as in lamp.gdshader
for i, kind in RIVER_BR.items():
    if i not in bridges:
        if CORE: print('MISSING BRIDGE', kind)
        continue
    g = unary_union(polys(bridges[i][1])).buffer(.1)
    c = list(g.minimum_rotated_rectangle.exterior.coords)
    e1, e2 = LineString(c[:2]), LineString(c[1:3])
    if e1.length > e2.length: s, l = e2, e1; a, b = LineString([c[1], c[2]]).centroid, LineString([c[3], c[0]]).centroid
    else: s, l = e1, e2; a, b = LineString([c[0], c[1]]).centroid, LineString([c[2], c[3]]).centroid
    a, b = np.array(a.coords[0]), np.array(b.coords[0])
    if a[0] > b[0]: a, b = b, a
    decks.append(dict(kind=kind, poly=g, a=a, b=b, L=float(np.hypot(*(b-a))), ha=far_ground(*a)+.2, hb=far_ground(*b)+.2, camber=4.5))
    print('bridge', kind, 'len %.0f' % decks[-1]['L'], 'width %.0f' % s.length)
if landuse.ON:
    import bridges as danube
    for i, q in json.load(open(danube.FILE)).items():
        if int(i) not in bridges: continue
        g = danube.trim(i, unary_union(polys(bridges[int(i)][1])).buffer(.1)); a, b = np.array(q['a']), np.array(q['b']); decks.append(dict(kind=q['kind'], poly=g, a=a, b=b, L=q['L'], ha=far_ground(*a)+.2+q.get('ea', 0), hb=far_ground(*b)+.2+q.get('eb', 0), camber=q['rise'], q=q))
def deck_y(d, x, z):
    t = float(np.dot(np.array([x, z])-d['a'], d['b']-d['a'])/d['L']**2); t = min(max(t, 0), 1)
    return d['ha']+(d['hb']-d['ha'])*t+d['camber']*4*t*(1-t)
def meet():
    """streets go on level from the decks of the Danube bridges: where they begin, the ground takes the height of the deck and evens out over REACH metres; the river bed stays. High above the ground (Margitsziget) an embankment under the street, falling 7 in 100"""
    REACH, W_ = 45., [e for e in load('r') if e['type'] == 'way' and 'highway' in e['tags'] and len(e.get('geometry') or ()) > 1]; tips = {}; wet = shapely.contains(river.buffer(1.), P2); key_ = lambda p: (round(p[0], 1), round(p[1], 1))
    land = {key_(p) for e in W_ if e['tags'].get('bridge', 'no') == 'no' and e['tags'].get('tunnel', 'no') == 'no' for p in ln(e['geometry'])}
    for e in W_:
        if e['tags'].get('bridge', 'no') == 'no': continue
        c = ln(e['geometry']); l = LineString(c)
        for d in decks:
            if d['poly'].buffer(2).intersection(l).length < .5*l.length: continue
            for p in (c[0], c[-1]):
                if key_(p) in land and .02 < abs(deck_y(d, *p)+.05-ground(*p)) < 9: tips[key_(p)] = (p, deck_y(d, *p)+.05)
    lanes_ = unary_union([LineString(ln(e['geometry'])) for e in W_ if e['tags'].get('bridge', 'no') == 'no' and e['tags']['highway'] in ('unclassified', 'residential', 'service', 'secondary', 'primary', 'tertiary')])
    side = {}
    for k, (p, y) in tips.items():
        o = abs(y-ground(*p)); far = o/.07; r = np.hypot(gx-p[0], gz-p[1])
        if o < 1.6: side[k] = np.clip(1-(r-CELL*1.45)/REACH, 0, 1)**2; continue
        side[k] = np.clip(1-(r-CELL*1.45)/far, 0, 1)*np.clip(1-(shapely.distance(P2, lanes_.intersection(shapely.Point(p).buffer(far+30)))-6)/14, 0, 1)
        print('embankment at a bridge', *(round(v) for v in p), 'height', round(o, 1))
    first = [abs(y-ground(*p)) for p, y in tips.values()]
    # all at once, a little damped: ends that lie closer than a cell share their ground
    global hgt
    if tips:
        base, up = hgt, [np.where(wet, 0., side[k]) for k in tips]; need = np.array([y-ground(*p) for p, y in tips.values()]); M = np.zeros((len(tips), len(tips)))
        for n, u in enumerate(up): hgt = u; M[:, n] = [ground(*p) for p, y in tips.values()]
        size = np.linalg.solve(M.T @ M+.01*np.eye(len(tips)), M.T @ need); hgt = base+sum(a*u for a, u in zip(size, up))
    left = [abs(y-ground(*p)) for p, y in tips.values()]; [print('  still apart', *(round(v, 1) for v in p), 'deck %.2f ground %.2f' % (y, ground(*p))) for (p, y), q in zip(tips.values(), left) if q > .05]; print('streets that begin at a deck', len(tips), 'steps before, middle and worst', *(np.round([np.median(v), max(v)], 2) for v in (first, left)) if tips else ())
if CORE: meet()
if len(sys.argv) > 3 and sys.argv[3] == 'terrain': hgt.astype(np.float32).tofile(OUT/'height.bin'); (OUT/'meta.json').exists() or (OUT/'meta.json').write_text(json.dumps(dict(x0=x0, z0=z0, x1=x1, z1=z1, cell=CELL, nx=NX, nz=NZ, marks={}))); sys.exit()      # quick look at the ground alone
def beam(p, q, w, h, col, up=(0, 1, 0)):
    p, q, up = map(lambda v: np.array(v, float), (p, q, up)); f = q-p; n = np.linalg.norm(f)
    if n < 1e-6: return
    f /= n; r = np.cross(f, up)
    if np.linalg.norm(r) < 1e-3: r = np.cross(f, (1, 0, 0))
    r /= np.linalg.norm(r); u = np.cross(r, f); r *= w/2; u *= h/2
    A = [p-r-u, p+r-u, p+r+u, p-r+u]; B = [v+q-p for v in A]
    F = [(A[0], A[1], A[2], A[3]), (B[1], B[0], B[3], B[2])]+[(A[(k+1) % 4], A[k], B[k], B[(k+1) % 4]) for k in range(4)]
    for f4 in F: props.quad(*[tuple(v) for v in f4], col)
STONE, WHITE, GREEN, IRON, GREY = (.62, .56, .46), (.86, .87, .87), (.16, .36, .25), (.25, .27, .28), (.55, .54, .51)
BRIDGE_WAYS = []
def gates(g):
    """where roads, tracks and paths of a deck cross its outline: no parapet there"""
    import blocks; out = []; edge = g.boundary
    if not BRIDGE_WAYS: BRIDGE_WAYS.extend((f, w0, e) for f, w0 in (('r', 7.), ('l', 4.4), ('w', 2.6)) for e in json.load(open(blocks.MAP/f'{f}.json'))['elements'] if e['type'] == 'way' and e.get('tags', {}).get('bridge', 'no') != 'no' and len(e.get('geometry') or []) > 1)
    near = g.buffer(4); shapely.prepare(near)
    for f, w0, e in BRIDGE_WAYS:
            t = e['tags']; c = np.array(ln(e['geometry']))
            if not near.intersects(LineString(c)): continue
            a, b = c[0]-c[1], c[-1]-c[-2]; c = np.vstack([c[0]+a/max(np.hypot(*a), .01)*5, c, c[-1]+b/max(np.hypot(*b), .01)*5]); n = str(t.get('lanes', '')); w = max(w0, float(n)*3.2 if n.isdigit() else 0) if f == 'r' and 'railway' not in t else 3.6 if f == 'r' else w0
            out += [q.buffer(w/2+.7) for q in shapely.get_parts(LineString(c).intersection(edge)) if q.geom_type == 'Point']
    return unary_union(out).buffer(2.5).buffer(-2.5) if out else Polygon()      # no stumps of parapet between two openings
for d in decks:
    open_ = gates(shapely.segmentize(d['poly'].simplify(.3), 10)) if d['poly'].intersects(WORLD) else Polygon()
    steel = {'chain': GREY, 'liberty': GREEN, 'elisabeth': WHITE, 'petofi': (.35, .45, .42), 'margaret': (.76, .63, .24)}.get(d['kind'], (.60, .60, .58) if d['kind'] in ('beam', 'stay', 'masts') else (.46, .49, .50))
    # deck: densified polygon following the arch, plus a 1.8 m girder skirt
    g = shapely.segmentize(d['poly'].simplify(.3), 10)
    ax = (d['b']-d['a'])/d['L']; nrm = np.array([-ax[1], ax[0]]); W2 = 400
    for k in range(int(d['L']//12)+1):
        s0, s1 = d['a']+ax*(k*12-(2 if k == 0 else 0)), d['a']+ax*((k+1)*12)
        cell = Polygon([s0-nrm*W2, s1-nrm*W2, s1+nrm*W2, s0+nrm*W2]).intersection(g)
        for t in cdt(cell): props.tri(*[(x, deck_y(d, x, z), z) for x, z in t], (.36, .36, .36))
    for p in polys(g):
        for ring in [p.exterior, *p.interiors]:
            cc = list(ring.coords)
            for (xa, za), (xb, zb) in zip(cc, cc[1:]):
                sides = [(xa, za, xb, zb, 1.)]
                if open_.intersects(LineString([(xa, za), (xb, zb)])): l_ = LineString([(xa, za), (xb, zb)]); sides = [(*q.coords[0], *q.coords[-1], h_) for part, h_ in ((l_.difference(open_), 1.), (l_.intersection(open_), -.04)) for q in shapely.get_parts(part) if q.geom_type == 'LineString' and q.length > .01]
                for xa, za, xb, zb, h_ in sides:
                    ya, yb = deck_y(d, xa, za), deck_y(d, xb, zb)
                    if CORE and d['kind'] in ('chain', 'liberty', 'margaret') and h_ > 0 and oldbridges.edge(d, beam, xa, za, xb, zb, ya, yb): continue
                    if d['kind'] == 'elisabeth' and h_ > 0 and elisabeth.edge(d, globals(), xa, za, xb, zb, ya, yb): continue
                    props.quad((xa, ya+h_, za), (xb, yb+h_, zb), (xb, yb-1.8, zb), (xa, ya-1.8, za), steel)
    if 'q' in d:
        def cut(s):
            q = d['a']+ax*s; o = LineString([q-nrm*60, q+nrm*60]).intersection(g); o = [np.array(p.coords)@nrm-d['a']@nrm for p in getattr(o, 'geoms', [o]) if p.geom_type == 'LineString' and p.length > 1]; return sorted((float(v.min()), float(v.max())) for v in o)
        danube.draw(d, d['q'], beam, cut, far_ground); continue
    if CORE and oldbridges.draw(d, globals()): continue
    wet = LineString([d['a'], d['b']]).intersection(river)
    wet = max(getattr(wet, 'geoms', [wet]), key=lambda q: q.length) if d['kind'] != 'margaret' else wet
    def at(s, off, y):  # s metres along axis, off metres sideways
        q = d['a']+ax*s+nrm*off; return (q[0], y, q[1])
    dy = lambda s: deck_y(d, *(d['a']+ax*s))
    cs = [np.dot(np.array(c)-d['a'], ax) for l in getattr(wet, 'geoms', [wet]) for c in l.coords]; w0, w1 = min(cs), max(cs); w = w1-w0
    probe = LineString([d['a']+ax*(w0+w1)/2-nrm*80, d['a']+ax*(w0+w1)/2+nrm*80]).intersection(d['poly'])
    hw = min(max(probe.length/2, 5), 16)
    def cable(tw, off, top, sag, thick, col, step, anchor0, anchor1):
        """main cable + hangers through towers tw=[s0,s1]"""
        pt = []; n = 28
        for k in range(9): f = k/8; s = anchor0+(tw[0]-anchor0)*f; pt.append((s, dy(anchor0)+1+(dy(tw[0])+top-dy(anchor0)-1)*f**1.5))
        for k in range(1, n+1):
            f = k/n; s = tw[0]+(tw[1]-tw[0])*f; e = dy(tw[0])+top+(dy(tw[1])-dy(tw[0]))*f
            pt.append((s, e-(top-sag)*4*f*(1-f)))
        for k in range(1, 9): f = 1-k/8; s = anchor1+(tw[1]-anchor1)*f; pt.append((s, dy(anchor1)+1+(dy(tw[1])+top-dy(anchor1)-1)*f**1.5))
        for (sa, ya), (sb, yb) in zip(pt, pt[1:]): beam(at(sa, off, ya), at(sb, off, yb), thick, thick*1.4, col)
        s = anchor0+step
        while s < anchor1:
            y = np.interp(s, [p[0] for p in pt], [p[1] for p in pt])
            if y-dy(s) > 1.2: beam(at(s, off, dy(s)), at(s, off, y), .16, .16, col)
            s += step
    if d['kind'] == 'chain':
        tw = [w0+w*.24, w0+w*.76]; d['tw'], d['hw'] = tw, hw
        for s in tw:
            beam(at(s, 0, -4), at(s, 0, dy(s)-1), 9, 2*hw+7, STONE, (nrm[0], 0, nrm[1]))
            for o in (-1, 1): beam(at(s, o*(hw*.5+3.2), dy(s)-1), at(s, o*(hw*.5+3.2), dy(s)+19), 7, hw-1.5, STONE, (nrm[0], 0, nrm[1]))
            for k in range(8):  # round arch head between the legs
                f0, f1 = math.pi*k/8, math.pi*(k+1)/8; r = 4.2
                beam(at(s, -r*math.cos(f0), dy(s)+9+r*math.sin(f0)), at(s, -r*math.cos(f1), dy(s)+9+r*math.sin(f1)), 7, 1.6, STONE, (ax[0], 0, ax[1]))
            beam(at(s, 0, dy(s)+14), at(s, 0, dy(s)+21), 7.4, 2*hw+4, STONE, (nrm[0], 0, nrm[1]))
            beam(at(s, 0, dy(s)+21), at(s, 0, dy(s)+22.4), 9, 2*hw+6, STONE, (nrm[0], 0, nrm[1]))
        for o in (-1, 1): cable(tw, o*hw*.62, 17.5, 2.2, .7, IRON, 5, w0-12, w1+12)
    elif d['kind'] == 'elisabeth':
        elisabeth.draw(d, globals(), river)
    elif d['kind'] == 'liberty':
        tw = [w0+w*.25, w0+w*.75]; prof = lambda s: 3+19*max(math.exp(-abs(s-tw[0])/26), math.exp(-abs(s-tw[1])/26))
        for s in tw:
            beam(at(s, 0, -4), at(s, 0, dy(s)-1), 7, 2*hw+4, STONE, (nrm[0], 0, nrm[1]))
            for o in (-1, 1):
                beam(at(s, o*hw*.6, dy(s)), at(s, o*hw*.6, dy(s)+25), 2, 2, GREEN); beam(at(s, o*hw*.6, dy(s)+25), at(s, o*hw*.6, dy(s)+30), .7, .7, (.75, .62, .25))
            beam(at(s, -hw*.6, dy(s)+20), at(s, hw*.6, dy(s)+20), 1.6, 3.4, GREEN)
        n = int((w1-w0)/4)
        for o in (-1, 1):
            for k in range(n):
                s, e = w0+w*k/n, w0+w*(k+1)/n
                beam(at(s, o*hw*.6, dy(s)+prof(s)), at(e, o*hw*.6, dy(e)+prof(e)), .8, .9, GREEN); beam(at(s, o*hw*.6, dy(s)), at(s, o*hw*.6, dy(s)+prof(s)), .4, .4, GREEN)
                beam(at(s, o*hw*.6, dy(s)+(prof(s) if k % 2 else 0)), at(e, o*hw*.6, dy(e)+(0 if k % 2 else prof(e))), .4, .4, GREEN)
    else:
        n = 7 if d['kind'] == 'margaret' else 4; line = g.buffer(-1)
        for k in range(n):
            s = w0+w*(k+.5)/n if d['kind'] == 'margaret' else w0+w*(k+.5)/n
            q = d['a']+ax*s; hit = polys(line.intersection(LineString([q-nrm*300, q+nrm*300]).buffer(3, cap_style='flat')))
            for h in hit:
                c = h.centroid
                if river.contains(c):
                    span = LineString([q-nrm*300, q+nrm*300]).intersection(h).length; o = float(np.dot(np.array(c.coords[0])-q, nrm))
                    beam(at(s, o, -4), at(s, o, dy(s)-1.5), 6, max(span+3, 8), STONE, (nrm[0], 0, nrm[1]))

# ---------------------------------------------------------------- roads
roads, road_lines, road_main, road_wide, raw_nodes, raw_main = [], [], [], [], [], []
def num(v, d=None):
    m = re.match(r'\s*([\d.]+)', str(v or '')); return float(m[1]) if m else d
FLY = flyovers.Fly(globals())      # ways lifted over others, and their ramps
R_ = [e for e in load('r') if e['type'] == 'way' and 'aerialway' not in e['tags'] and e.get('geometry')]
# streets in curves instead of the corners of the map (roadsmooth.py); bridges, tunnels, squares, tracks and what flyovers.py lifts stay as mapped
keep_ = {e['id'] for e in R_ if 'highway' not in e['tags'] or e['tags'].get('area') == 'yes' or e['tags'].get('tunnel', 'no') != 'no' or e['tags'].get('bridge', 'no') != 'no' or len(f_ := FLY.rest(LineString(ln(e['geometry'])), 'r')) != 1 or abs(f_[0].length-LineString(ln(e['geometry'])).length) > .01}
SMOOTH = roadsmooth.smooth([(e['id'], e['geometry']) for e in R_], proj, keep_); print('streets smoothed', len(SMOOTH)); PLAN = roadplan.table()      # where each carriageway lies beside its line
for e in load('r')+[dict(type='way', id=q['id'], tags=q['t'], fly=q) for q in FLY.of('r')]:
    if e['type'] != 'way' or 'aerialway' in e['tags']: continue
    fly = e.get('fly'); t = e['tags']; pl = None if fly or e['id'] in keep_ else PLAN.get(e['id']); c = fly['p'] if fly else [tuple(q) for q in np.reshape(pl['p'], (-1, 2)).tolist()] if pl else SMOOTH.get(e['id']) or ln(e.get('geometry', []))
    if len(c) < 2 or t.get('tunnel') in ('yes', 'building_passage') or t.get('area') == 'yes': continue
    tram = 'highway' not in t; cls = t.get('highway', 'tram'); base = cls.replace('_link', '')
    lanes = num(t.get('lanes')); one = t.get('oneway') == 'yes'
    w = 2.7 if tram else kerbs.width(t, cls, math.hypot(*c[0]))
    if fly: fly['w'] = w
    elif not tram: raw_nodes.append([(round(q[0], 2), round(q[1], 2)) for q in (lane.joined(c, pl['nd'], False).tolist() if pl and 'nd' in pl else c)]); raw_main.append(raw_nodes[-1]) if base in lane.MARKED else None
    side = lambda s: t.get('parking:'+s) or t.get('parking:both')
    pk = dict(right=side('right'), left=side('left'), o=t.get('parking:both:orientation') or t.get('parking:right:orientation'))
    whole = LineString(c); g = whole.intersection(WORLD) if fly or pl else shapely.MultiLineString([p if CORE else shapely.segmentize(p.simplify(.05), 7) for p in rest]).intersection(WORLD) if (rest := FLY.rest(LineString(c), 'r')) else LineString()      # a block uses the points of the whole street, so that the next block has the same
    for l in getattr(g, 'geoms', [g]):
        if l.is_empty or l.geom_type != 'LineString' or l.length < 1: continue
        d = next((d for d in decks if not fly and t.get('bridge') and d['poly'].buffer(2).intersection(l).length > .5*l.length), None)
        cc = list(shapely.segmentize(l.simplify(.05), 7).coords if CORE and not fly and not pl else l.coords); more = {}
        if d is None and not fly and river.intersection(l).length > 8 and t.get('bridge'): continue
        if pl: at_ = shapely.line_locate_point(whole, shapely.points(cc)); s_ = lane.along(c); more = {k: [round(float(v), 3) for v in np.interp(at_, s_, pl[k])] for k in 'hab'}; tip = [math.dist(cc[0], c[0]) < .02, math.dist(cc[-1], c[-1]) < .02]; more.update({k: q for k in ('nd', 'mt') if k in pl and (q := [v if ok else None for v, ok in zip(pl[k], tip)]) != [None, None]})
        ys = [round(FLY.height(fly, *p) if fly else deck_y(d, *p)+.05 if d else ground(*p), 2) for p in cc]
        main = base in lane.MARKED
        roads.append(dict(k='tram' if tram else 'ped' if cls == 'pedestrian' else 'main' if main else 'minor', w=round(w, 1), one=one, br=bool(d or fly), p=[round(v, 2) for p in cc for v in p], y=ys, n=t.get('name', ''), sf=t.get('surface', ''), pk=pk, **({} if tram or cls == 'pedestrian' else dict(sw=kerbs.sides(e['id'], t, cls))), **({'so': kerbs.soft(t)} if not tram and kerbs.soft(t) is not None else {}), **({'yd': 1} if tram and t.get('service') == 'yard' else {}), **({} if tram or cls == 'pedestrian' else lane.layout(t, base, w, one)), **({'dip': 1} if fly and fly.get('dip') else {}), **({'dark': 1} if t.get('lit') == 'no' else {}), **({'tw': 1} if t.get('trolley_wire') == 'yes' and not tram else {}), **({'rl': 1} if landuse.ON and t.get('railway') == 'light_rail' else {}), **more))
        if not tram: road_lines.append(l); road_main.append(main); road_wide.append(roads[-1]['w'])
joints = {'main': lane.Junctions(raw_main), 'minor': lane.Junctions(raw_nodes)}
for r in roads:
    if r.get('mk') or 'cy' in r: r['jd'] = joints[r['k']].distances(lane.joined(np.reshape(r['p'], (-1, 2)), r.get('nd'), False)) if r['mk'] != 2 else [lane.FAR]*len(r['y'])
if CORE:      # the ramps at the Buda head of Erzsébet híd fall evenly: on the slope below, the usual rule (ground + lift) gave them humps and stretches of 26 %
    for chain in (((-715, 779), (-670, 739), (-637, 771)), ((-715, 779), (-749, 743)), ((-749, 743), (-814, 798))):
        run = []
        for a, b in zip(chain, chain[1:]):
            got = [(r, sg) for r in roads if r['br'] and r['k'] != 'tram' for sg in (1, -1) if math.dist(r['p'][:2] if sg > 0 else r['p'][-2:], a) < 4 and math.dist(r['p'][-2:] if sg > 0 else r['p'][:2], b) < 4]
            if not got: print('NO RAMP from', a, 'to', b); run = []; break
            run.append(got[0])
        if not run: continue
        pts = [np.reshape(r['p'], (-1, 2))[::sg] for r, sg in run]; at = [np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] for c in pts]; total = sum(v[-1] for v in at); done = 0.
        y0, y1 = run[0][0]['y'][0 if run[0][1] > 0 else -1], run[-1][0]['y'][-1 if run[-1][1] > 0 else 0]
        for (r, sg), v in zip(run, at): r['y'] = [round(float(y0+(y1-y0)*(done+d)/total), 2) for d in v][::sg]; done += v[-1]
print('widths taper at', lane.tapers(roads), 'joins')
def even():
    """what is left of a step where a bridge or ramp meets a street: the bridge gives way over at most 40 m. Farther apart than 1.6 m they are looked at one by one (aligncheck.py)"""
    at = {}; n = 0
    for r in roads:
        if r['k'] in ('main', 'minor'):
            q = lane.ends(r)
            for e in (0, -1): at.setdefault((round(q[e][0], 1), round(q[e][1], 1)), []).append((r, e))
    for v in at.values():
        low, high = [r['y'][e] for r, e in v if not r['br']], [(r, e) for r, e in v if r['br']]
        if not high or len(v) < 2: continue
        to = float(np.mean(low or [r['y'][e] for r, e in high]))
        for r, e in high:
            o = to-r['y'][e]
            if not .005 < abs(o) < 1.6: continue
            s = lane.along(r['p']); s = s if e == 0 else s[-1]-s; r['y'] = [round(float(y+o*max(1-t/min(40., max(s.max(), 1.)), 0)), 2) for y, t in zip(r['y'], s)]; n += 1
    print('ends of bridges brought to the height of the street', n)
even()
rtree = STRtree(road_lines); print('roads', len(roads))

# ---------------------------------------------------------------- buildings
B = [e for e in load('b') if e['type'] == 'way'] + load('br')
items = []
for e in B:
    t = e['tags']; g = rel_poly(e) if e['type'] == 'relation' else way_poly(e)
    if e['type'] != 'relation' and e['id'] in ages.table(): t['age'] = ages.table()[e['id']]
    if e['id'] == 270298735: continue          # Elizabeth Lookout: its four parts are used, see hegyvidek.py
    if g is None or t.get('location') == 'underground' or t.get('building') in ('no', 'ruins') or (num(t.get('layer'), 0) < 0 and '-' in t.get('layer', '')): continue
    for p in polys(g):
        p = max(polys(p.simplify(.2).buffer(0)), key=lambda q: q.area, default=None)
        if p is None or p.area < (.4 if 'building:part' in t else 6) or not (WORLD.contains(p.centroid) if CORE else WORLD.intersects(p)): continue
        if 'building:part' not in t: p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 9])
        items.append(dict(t=t, g=shapely.geometry.polygon.orient(p, 1), part='building:part' in t, id=e['id']))
HOLY = ('church', 'cathedral', 'basilica', 'chapel', 'monastery', 'synagogue'); parts = [i for i in items if i['part']]; ptree = STRtree([i['g'].representative_point() for i in parts])
final = list(parts)
for it in items:
    if it['part']: continue
    inside = [parts[k] for k in ptree.query(it['g'], predicate='contains')]
    if inside:
        if 'age' in it['t']: [q['t'].setdefault('age', it['t']['age']) for q in inside]
        look = {**it['t'], **facts.F.get(it['id'], {})}; [q['t'].setdefault(k, look[k]) for k in ('building:colour', 'building:material', 'roof:colour', 'roof:material') if k in look for q in inside]      # parts take over the colours of the whole
        if it['t'].get('building') in HOLY or it['t'].get('amenity') == 'place_of_worship': [q['t'].setdefault('of', 'church') for q in inside]
        if re.match(r'~?(19[2-9]|20)', it['t'].get('start_date', '')): [q['t'].setdefault('start_date', it['t']['start_date']) for q in inside]      # the year of a modern house often stands only on its outline
        cover = unary_union([q['g'].buffer(.05) for q in inside])
        if cover.intersection(it['g']).area > .8*it['g'].area: continue
        for q in polys(it['g'].difference(cover)):
            if q.area > 25: final.append(dict(it, g=shapely.geometry.polygon.orient(q.simplify(.1), 1)))
    else: final.append(it)
levels = [(i, num(i['t'].get('building:levels'))) for i in final]
known = [(i['g'].centroid, l) for i, l in levels if l and not i['part'] and i['t'].get('building') in ('apartments', 'yes', 'residential', 'office')]
ktree = STRtree([k[0] for k in known]); btree = STRtree([i['g'] for i in final]); G = [i['g'] for i in final]
OFFICE = {'office', 'commercial', 'retail', 'supermarket', 'hotel', 'government'}
INST = {'school', 'university', 'hospital', 'public', 'civic', 'church', 'cathedral', 'basilica', 'synagogue', 'museum', 'theatre', 'train_station', 'kindergarten', 'chapel', 'college', 'transportation', 'monastery'}
SMALL = {'garage', 'garages', 'service', 'shed', 'kiosk', 'container', 'hut', 'roof', 'greenhouse', 'toilets', 'carport', 'static_caravan', 'porters_cubicle', 'ger', 'tent'}
LOW = dict(kindergarten=2, childcare=2, sports_hall=2, sports_centre=2, riding_hall=1, supermarket=1, allotment_house=1, guardhouse=1, gatehouse=1, pavilion=1, train_station=2, transportation=1, warehouse=2, industrial=2, barn=1, stable=1, hangar=2, farm_auxiliary=1, grandstand=2, parking=3, transformer_tower=2, bungalow=1, semidetached_house=2)   # storeys when neither height nor storeys are mapped
COL = dict(red='#a33b2e', white='#eeeae0', grey='#9a9a96', gray='#9a9a96', yellow='#e2c56a', brown='#8a5a3c', beige='#d9caa5', green='#7f9a78', orange='#cf8a4a', black='#333333', blue='#7890a8', pink='#d9a79a', lightyellow='#e9dfb4', lemonchiffon='#e9dfb4', cornsilk='#e8dfc4', papayawhip='#e8d8bd', moccasin='#e0c79c', bisque='#e2ccae', peachpuff='#dfbfa0', wheat='#ddc99c', ivory='#ece7d8', tan='#c9ad84', limestone='#cfc5ab', silver='#b4b6b6', lightgrey='#c3c3bf', lightgray='#c3c3bf', darkgrey='#77787a', darkgray='#77787a', dimgray='#5f6062', dimgrey='#5f6062', maroon='#74382f', firebrick='#93392f', salmon='#c27a63', lightsalmon='#d39a7c', olive='#8a8656', lime='#a9c07f', lightgreen='#adc49b', darkgreen='#4d6650', teal='#5f8a88', aqua='#9fc0c2', lightblue='#a9bfca', lightsteelblue='#a7b4c4', cornflowerblue='#8099bd', purple='#83668a', fuchsia='#c7929a', gold='#d2ac55')      # names as people see them in the street, not the pure colours of a screen
def colour(v):
    v = COL.get(str(v).lower().replace(' ', ''), str(v)); m = re.fullmatch(r'#([0-9a-fA-F]{6})', v)
    if not m: return None
    c = [int(m[1][k:k+2], 16)/255 for k in (0, 2, 4)]; top = max(c); d = top-min(c); top_ = min(top, .93); d_ = min(d, .36+.35*max(d-.36, 0))      # codes are often pure colours of a screen: plaster and paint outdoors are paler, and even white reflects no more than 85 %
    return [round(top_-(top-k)*(d_/d if d else 1), 4) for k in c]
roof_v, rec, taken, kept = [], [], 0, []; rlv = {i['id']: num(i['t'].get('roof:levels'), 0) for i in final}
def emit(tris, f, whole=None):
    global taken
    n = 0
    for k, t in enumerate(tris):
        q = [(x, f(x, z), z) for x, z in t] if whole is None else [tuple(p) for p in whole[k]]
        a, b, c = map(np.array, q)
        if (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]) > 0: q = [q[0], q[2], q[1]]   # Godot front faces are clockwise
        roof_v.extend(q); n += 3
    taken += n; return n
WINGS = memo.source(wings.__file__); ROOFS = memo.Many(True, 'wings')
def winged(g, rh, near, hips, lowhouse, steep=None):
    """the same for outlines made of several wings, for rows and yards (wings.py)"""
    global taken
    most = 9. if steep else min(rh, 4.6 if lowhouse else 6.); hips = 'half' if hips == 'half' else bool(hips)
    def make(): w = wings.roof(g, steep or .68, most, near, hips); return w and tuple(np.array(q, float).reshape(-1, 3, 3).tolist() for q in w)
    try: w = ROOFS.get((WINGS, g, float(most), near, hips, *([steep] if steep else [])), make)
    except shapely.errors.GEOSException as e: print('no wings for the house at %.0f %.0f:' % g.centroid.coords[0], str(e)[:60]); return None      # it keeps the plain roof
    if not w: return None
    emit([[(p[0], p[2]) for p in q] for q in w[0]], None, w[0])
    for q in w[1]: roof_v.extend(q); taken += 3
    return 3*len(w[1])
def gables(g, rh, touching):
    """a ridge from end wall to end wall, for houses that are nearly rectangles; returns the number of triangles of the end walls, or None"""
    global taken
    m = g.minimum_rotated_rectangle
    if m.geom_type != 'Polygon' or g.interiors: return None
    if g.area < .8*m.area: return None
    q = np.array(m.exterior.coords[:4]); a, b = q[1]-q[0], q[2]-q[1]; la, lb = np.hypot(*a), np.hypot(*b)
    if min(la, lb) < 3 or max(la, lb) > 60: return None
    shared = [sum(shapely.LineString([q[i], q[(i+1) % 4]]).buffer(.6).intersection(o).area for o in touching for i in s)/L for s, L in (((1, 3), lb), ((0, 2), la))]      # neighbours at the ends of side a, of side b
    along = la >= lb if abs(shared[0]-shared[1]) < .3 or max(la, lb) > 2.2*min(la, lb) else shared[0] > shared[1]      # in a closed row the ridge follows the street
    u, W, L = (a/la, lb, la) if along else (b/lb, la, lb)
    if W > 16: return None
    n = np.array([-u[1], u[0]]); mid = q.mean(0); half = W/2; H = lambda x, z: rh*max(1-abs((x-mid[0])*n[0]+(z-mid[1])*n[1])/half, 0)
    for s in (-1, 1):
        e = n*s*(half+2); r = u*(L/2+2); emit(cdt(g.intersection(Polygon([mid-r, mid+r, mid+r+e, mid-r+e]))), H)
    cc = np.array(g.exterior.coords); turn = 1 if g.exterior.is_ccw else -1; start = taken
    for p, r in zip(cc, cc[1:]):
        dp, dr = (p-mid)@n, (r-mid)@n; pts = [p, p+(r-p)*dp/(dp-dr), r] if dp*dr < -1e-6 else [p, r]
        for v, w in zip(pts, pts[1:]):
            hv, hw = H(*v), H(*w)
            if max(hv, hw) < .12: continue
            out = np.array([w[1]-v[1], 0, -(w[0]-v[0])])*turn; A, B, C, D = (v[0], 0, v[1]), (w[0], 0, w[1]), (w[0], hw, w[1]), (v[0], hv, v[1])
            for t in ((A, B, C), (A, C, D)):
                k = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
                if np.hypot(*k[::2]) < 1e-6: continue
                roof_v.extend(t if k@out < 0 else (t[0], t[2], t[1])); taken += 3
    return taken-start
def roof(g, shape, rh):
    """triangles for the crown, y relative to the eaves; returns (ridge height)"""
    if shape == 'flat' or rh <= .05: emit(cdt(g), lambda x, z: 0); return 0
    c = g.centroid
    if shape in ('pyramidal', 'dome', 'onion', 'cone'):
        n = 1 if shape in ('pyramidal', 'cone') else 7
        lv = [(1-k/n, k/n) for k in range(n+1)] if n == 1 else [(math.cos(k/n*math.pi/2), math.sin(k/n*math.pi/2)) for k in range(n+1)]
        cc = list(g.exterior.coords)
        for (s0, h0), (s1, h1) in zip(lv, lv[1:]):
            for a, b in zip(cc, cc[1:]):
                f = lambda p, s, h: (c.x+(p[0]-c.x)*s, h*rh, c.y+(p[1]-c.y)*s)
                q = [f(a, s0, h0), f(b, s0, h0), f(b, s1, h1), f(a, s1, h1)]
                for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    global taken
                    if s1 < 1e-6 and t[1:] == (q[2], q[3]): continue
                    roof_v.extend(t); taken += 3
        return rh
    rad = shapely.maximum_inscribed_circle(g, 0.3).length; D = min(rad*.97, 8.5)
    if D < 1: emit(cdt(g), lambda x, z: 0); return 0
    if shape == 'mansard': stops = [(0, 0), (min(1.3, D*.4), rh*.72), (D, rh)]
    elif shape == 'round': stops = [(D*(1-math.cos(k/5*math.pi/2)), rh*math.sin(k/5*math.pi/2)) for k in range(6)]
    else: stops = [(0, 0), (D*.5, rh*.5), (D, rh)]
    prev = g
    for (d0, h0), (d1, h1) in zip(stops, stops[1:]):
        nxt = g.buffer(-d1, join_style='mitre', mitre_limit=3); band = prev.difference(nxt); edge = prev.boundary
        shapely.prepare(edge)
        emit(cdt(band), lambda x, z: h0 if edge.dwithin(Point(x, z), .02) else h1); prev = nxt
        if nxt.is_empty: break
    if not prev.is_empty: emit(cdt(prev), lambda x, z: stops[-1][1])
    return rh
from villas import quarter
BLOCKS = unary_union([quarter(HOME, proj, 'sz2.json', i) for i in (2806937, 2787965)]); HOODS = unary_union([BLOCKS, quarter(HOME, proj, 'sz2.json', 2788020), box(-5700, 1400, -4600, 2050)])      # Orbán-hegy and Márton-hegy; with Farkasvölgy and Ördög-orom
FLATROOF = {316560663, 317508795, 135931006, 96821985, 96822042, 96822025, 121242446, 121242454, 121242457, 121242467, 121242472, 121242476, 1239683403, 349674472, 349674476}      # seen on aerial photos of Széchenyi-hegy
HILLSIDE = lambda x, z: -3700 < x < -2050 and 1050 < z < 2400 or -7150 < x < -4430 and -1400 < z < 570 or -6600 < x < -4350 and -270 < z < 1410 or HOODS.contains(Point(x, z))      # Sas-hegy, Svábhegy, Széchenyi-hegy:     # houses and small blocks of flats with 3 m storeys, not tenements
def streetline(g):
    """does a side of at least 5 m stand at the back of the pavement? Old village houses do, garden houses stand about 8 m behind it"""
    c = np.array(g.exterior.coords); e = np.diff(c, axis=0); L = np.hypot(*e.T); m = (c[1:]+c[:-1])/2
    for k in np.flatnonzero(L > 5):
        for j in rtree.query(Point(m[k]), predicate='dwithin', distance=9):
            l = road_lines[j]; p = l.interpolate(l.project(Point(m[k]))); d = np.array([p.x, p.y])-m[k]; D = float(np.hypot(*d))
            if D-road_wide[j]/2 < 3.4 and D > 1 and abs(float(d@e[k]))/D/L[k] < .3: return True
    return False
BUDA = lambda x, z: x < np.interp(z, [-2800, -900, 0, 900, 1400, 2900], [-900, -900, -500, -330, 50, 900])
WORKS = landuse.Works(globals()) if landuse.ON else None; ON_LAND = bigshops.Ground(globals()); BIG = __import__('collections').Counter()
GABLE = {int(k[1:]): v[1] for k, v in json.loads((HOME.parent/'city'/'osm'/'roofs.json').read_text()).items()}      # chance of gables, estimated by storeys.py
NAMED = {int(k) for f in ('monuments', 'villas', 'landmarks', 'castle', 'kissvab', 'sashegy', 'svabhegy', 'szechenyi', 'orom', 'citypark', 'budavar', 'gellert', 'innercity', 'boulevard', 'jewish', 'island', 'arenas', 'ruins', 'facts', 'pest', 'outerpest', 'northpest', 'ujbuda', 'newfronts', 'hegyvidek', 'rozsadomb', 'obuda', 'kobanya', 'wekerle', 'southpest', 'ujpest', 'airport', 'eastpest', 'memento', 'southbuda') for k in re.findall(r'\b\d{5,}\b', Path(__file__).with_name(f+'.py').read_text())}
HANDMADE = {int(k) for f in ('monuments', 'villas', 'landmarks', 'castle', 'kissvab', 'sashegy', 'svabhegy', 'szechenyi', 'orom', 'citypark', 'budavar', 'gellert', 'innercity', 'boulevard', 'jewish', 'island', 'arenas', 'ruins', 'pest', 'outerpest', 'northpest', 'ujbuda', 'newfronts', 'hegyvidek', 'rozsadomb', 'obuda', 'kobanya', 'wekerle', 'southpest', 'ujpest', 'airport', 'eastpest', 'memento', 'southbuda') for k in re.findall(r'\b\d{5,}\b', Path(__file__).with_name(f+'.py').read_text())}-{1784135, 1784947, 1791811, 11131572, 2834399, 3461792, 259153145}      # fronts drawn by hand for the height they have; those of Oktogon, Kodály körönd and Kazinczy utca follow the height
import castle as fort; CASTLE = __import__('shapely.prepared').prepared.prep(fort.plateau(HOME, proj).buffer(45)); OLDTOWN = lambda p: CASTLE.contains(p)      # Castle Hill keeps its old fronts and storeys; roofs, sheds and shops follow the general rules everywhere
facts.prepare(final); rarities.stands(final)
gellert.annex(final)
if CORE: pest.prepare(final); stations.prepare(final); andrassy.prepare(final); citypark.prepare(final); gellert.prepare(final); innercity.prepare(final); boulevard.prepare(final); jewish.prepare(final); island.prepare(final); green_u = green_u.difference(citypark.yard(final))
else: island.prepare(final)
outerpest.prepare(final); northpest.prepare(final); ujbuda.prepare(final); newfronts.prepare(final); budavar.prepare(final); hegyvidek.prepare(final); rozsadomb.prepare(final); obuda.prepare(final); kobanya.prepare(final); wekerle.prepare(final); southpest.prepare(final); ujpest.prepare(final); airport.prepare(final); eastpest.prepare(final); memento.prepare(final); southbuda.prepare(final); arenas.prepare(final); ruins.prepare(final); skyline.prepare(final); sites.prepare(final, NAMED)
btree = STRtree([i['g'] for i in final]); G = [i['g'] for i in final]      # again: the modules above add and remove houses, and neighbours are found by number
if not landuse.ON:      # the inner city's own map has no estimates: storeys and roofs learned by storeys.py, but not for the places and houses made by hand
    LEARNT = [{int(k[1:]): v for k, v in json.loads((HOME.parent/'city'/'osm'/f'{f}.json').read_text()).items()} for f in ('levels', 'roofs')]
    for it in final:
        if it['part'] or it['id'] in NAMED or OLDTOWN(it['g'].centroid): continue
        e, r = (q.get(it['id']) for q in LEARNT); it['t'] = dict(it['t'], **({'est': e} if e else {}), **({'est_flat': r[0], 'est_gable': r[1]} if r else {}))
def slabs():
    """plain blocks of flats of the 1950s-80s among the rest: long, 9-17 m deep, without courtyard or wings, standing free or only touching their like"""
    out = set(); form = np.zeros(len(final), bool); far = np.zeros(len(final), bool)
    for n, it in enumerate(final):
        g, t = it['g'], it['t']; y = num((re.search(r'(1[6-9]|20)\d\d', t.get('start_date', '')) or [None])[0]); c = g.centroid
        if it['part'] or not 300 < g.area < 6000 or g.interiors or (y and y < 1935) or t.get('building', 'yes') not in ('yes', 'residential', 'apartments', 'dormitory') or it['id'] in NAMED or OLDTOWN(c): continue
        m = g.minimum_rotated_rectangle; q = shapely.get_coordinates(m); u, w = sorted((math.dist(q[0], q[1]), math.dist(q[1], q[2])))
        form[n] = w > 28 and w > 2.2*u and u < 17 and g.area > .82*m.area and (num(t.get('building:levels')) or t.get('est') or 0) >= 2.6; far[n] = math.hypot(c.x, c.y) > 2300
    for n in np.flatnonzero(form):
        by = [k for k in btree.query(G[n], predicate='dwithin', distance=.6) if k != n and G[k].area > 60 and not final[k]['part']]
        if all(form[k] for k in by) and (far[n] or not by): out.add(int(n))
    print('plain slab blocks', len(out)); return out
SLABS = slabs()
def offices():
    """offices, shops and hotels without a year that are most likely modern: of the dated offices in the map nine in ten outside the inner city are from after 1945, and six in ten inside it from after 1990"""
    out = set(); PITCHED = {'gabled', 'hipped', 'mansard', 'half-hipped', 'gambrel', 'pyramidal', 'side_hipped', 'dome', 'many'}
    for n, it in enumerate(final):
        g, t = it['g'], it['t']; bt = t.get('building')
        if it['part'] or bt not in ('office', 'commercial', 'retail', 'hotel') or re.search(r'(1[6-9]|20)\d\d', t.get('start_date', '')) or t.get('roof:shape') in PITCHED or t.get('heritage') or it['id'] in NAMED: continue
        c = g.centroid; far = math.hypot(c.x, c.y) > 2300; free = not [k for k in btree.query(g, predicate='dwithin', distance=.6) if k != n and G[k].area > 60 and not final[k]['part']]
        if OLDTOWN(c) or g.interiors and not far: continue
        if (g.area > 300 and (free or bt == 'office')) if landuse.ON else free and (far or g.area > 500) or far and (g.area > 1200 or t.get('est_flat', 0) > 50) or t.get('roof:shape') == 'flat': out.add(n)
    print('modern offices, shops and hotels without a year', len(out)); return out
OFFICES = offices()
def street_level(g):
    """the highest ground along the sides that look onto a street within 14 m; None if there is none"""
    c = list(shapely.geometry.polygon.orient(g, 1).exterior.coords); top = None
    for p, q in zip(c, c[1:]):
        L = math.dist(p, q)
        if L < 4: continue
        mx, mz, ox, oz = (p[0]+q[0])/2, (p[1]+q[1])/2, (q[1]-p[1])/L, -(q[0]-p[0])/L
        if len(rtree.query(LineString([(mx+ox*.5, mz+oz*.5), (mx+ox*14, mz+oz*14)]), predicate='intersects')): h = max(ground(*p), ground(*q)); top = h if top is None else max(top, h)
    return top
def plain(it, c, a):
    """dwellings with plain fronts though no year is mapped: those that ages.py takes for later than 1920; the inner city and the Castle keep their old fronts"""
    return it['t'].get('age', 0) > 0 and it['id'] not in NAMED and not OLDTOWN(c) and (landuse.ON or c.x < -900 and (c.x < -1400 or c.y > 700 or c.y < -1300) or math.hypot(c.x, c.y) > 2000) and not it['t'].get('heritage') and not re.search(r'1[6-9]\d\d|20\d\d', it['t'].get('start_date', ''))
for n, it in enumerate(final):
    g, t, part = it['g'], it['t'], it['part']; bt = t.get('building') or t.get('building:part') or 'yes'; c = g.centroid; a = g.area
    year = num((re.search(r'(1[6-9]|20)\d\d', t.get('start_date', '')) or [None])[0])
    lv = num(t.get('building:levels')); tall = num(t.get('height')); mn = num(t.get('min_height'), 0) or 0
    if mn == 0 and t.get('building:min_level'): mn = 3.4*num(t['building:min_level'], 0)
    if bt in tidy.CANOPY and not mn: tall = min(tall or (4.0 if bt == 'roof' else 2.7), 14); mn = max(tall-.4, 2.2); tall = mn+.4
    big = None if part or mn or bt in tidy.CANOPY else bigshops.kind(g, t, bt, lv or 0, it['id'], NAMED, ON_LAND(c)); BIG[big] += 1
    work = not part and (WORKS and WORKS(g, t, bt, lv or 0) or big in ('hall', 'sport')); big = None if work and big not in ('shop', 'mall') else big; work = work and not big
    if big: t, tall_shop = bigshops.dress(g, t, it['id'], big, lv or 0); it['t'] = t; bt = 'retail'
    if work:
        bt = 'industrial'; hall, form, crown, paint, stuff = landuse.Works.look(None, g, t, it['id']); t = dict(t); t.setdefault('roof:shape', form); t.setdefault('roof:material', 'metal')
        if not t.get('building:colour') and not t.get('building:material') and stuff: t['building:material'] = stuff; t['building:colour'] = landuse.BRICKS[it['id']*13 % len(landuse.BRICKS)]
    small = bt in SMALL or a < 38; inst = bt in INST or t.get('of') == 'church'; off = bt in OFFICE
    if not lv and not tall:
        k = ktree.query_nearest(c, max_distance=160, all_matches=False); near = [known[j][1] for j in ktree.query(c.buffer(110))]
        lv = max(round(t['est']), 1) if t.get('est') else 1 if small else {'church': 4, 'cathedral': 5, 'chapel': 2, 'house': 2, 'detached': 2, **LOW}.get(bt) or (float(np.median(near)) if near else 4)
        if t.get('est'): pass
        elif a < 90 and not part: lv = min(lv, 2)
        if c.x < -2480 and not t.get('est') and not inst and not off: lv = min(lv, 2 if a < 260 else 3)   # untagged hillside villas, not tenements
        if it['id'] == 6486918: lv = 5
    if it['id'] == 429676509: lv = 1; t = dict(t, **{'roof:shape': 'flat'})      # a bare outline on the slope under the Castle: a guess of four storeys stood a block in front of the palace
    modern = (year and year >= 1935) or bt in ('supermarket', 'industrial') or 'glass' in t.get('building:material', '') or (lv or 0) >= 9
    if not part and not inst and not (year and year < 1935) and 3.5 <= (lv or 0) < 9 and (t.get('roof:shape') == 'flat' or t.get('est_flat', 0) > 50): modern = True      # blocks of flats with flat roofs: 3 m storeys; where the map gives a year, four in five or more are from 1935 or later, also in the core
    modern = modern or n in SLABS or n in OFFICES or bool(big)
    st_new = inst and not year and not t.get('heritage') and bt in ('school', 'kindergarten', 'hospital', 'university', 'public', 'civic', 'college') and it['id'] not in NAMED and (t.get('roof:shape') == 'flat' or 'roof:shape' not in t and t.get('est_flat', 0) > 60); BIG['new schools and hospitals'] += bool(st_new)
    st = 2 if big or st_new else (2 if year and year >= 1950 and bt not in ('church', 'cathedral', 'basilica', 'synagogue', 'chapel', 'monastery') else 5) if inst else 6 if bt == 'industrial' else 4 if False else (3 if (off and modern and ((lv or (tall or 16)/3.3) >= 6 or t.get('building:material') == 'glass')) else 2 if modern and off else 0 if modern or small else 1)
    shape = t.get('roof:shape')
    if not shape: shape = 'flat' if part or small or modern or bt in ('retail', 'commercial', 'construction', 'supermarket') or a > 6000 else 'gabled'
    if 'est_flat' in t and 'roof:shape' not in t and not work and bt not in ('church', 'cathedral', 'chapel'): shape = 'flat' if t['est_flat'] > 50 or small else 'gabled' if shape == 'flat' else shape
    shape = {'side_hipped': 'hipped', 'half-hipped': 'hipped', 'hipped-and-gabled': 'hipped', 'gambrel': 'mansard', 'many': 'hipped', 'mixed': 'hipped', 'skillion': 'flat'}.get(shape, shape)
    if it['id'] in (37135081, 6486918): shape = 'gabled'
    if it['id'] in FLATROOF: shape = 'flat'
    if 'roof:shape' not in t and bt not in ('house', 'detached', 'church', 'chapel') and not t.get('start_date') and BLOCKS.contains(g.centroid) and ((num(t.get('building:levels')) or 0) >= 3 or g.area > 700): shape = 'flat'      # nearly all blocks of flats there, seen on aerial photos
    if g.interiors and shape in ('pyramidal', 'dome', 'onion', 'cone'): shape = 'hipped'
    rmax = math.sqrt(a/math.pi)
    rh = num(t.get('roof:height')) or {'flat': 0, 'pyramidal': rmax*1.2, 'cone': rmax*2, 'dome': rmax, 'onion': rmax*1.4, 'round': 5, 'mansard': 5}.get(shape)
    if rh is None: rh = min(shapely.maximum_inscribed_circle(g, .5).length*.97, 8.5)*.68
    FH = 3.05 if modern or small else 4.0 if inst else 3.75; simple = plain(it, c, a); house = (landuse.ON or simple) and not part and not inst and not off and (lv or 9) <= 3 and a < 420 and bt in ('yes', 'house', 'detached', 'residential', 'semidetached_house', 'terrace', 'bungalow', 'farm'); low = (HILLSIDE(c.x, c.y) or house) and not (year and year < 1935); st = 0 if (house or simple) and st == 1 and not (year and year < 1920) else st; FH = 3.15 if simple and st == 0 and not house else FH
    old = house and low and not mn and (lv or 9) <= 1.4 and a >= 60 and not tall and shape != 'flat' and not (year and year >= 1945) and it['id'] not in NAMED and not OLDTOWN(c) and streetline(g); BIG['old houses on the street line'] += bool(old)
    if low: FH = 3.6 if inst else 3.05; rh = rh if t.get('roof:height') or shape in ('dome', 'onion', 'cone', 'pyramidal') else min(rh, 4.6)
    if tall and not part and not t.get('roof:height') and shape != 'flat': rh = min(rh, max((tall-mn)*.45, tall-mn-(lv or 1)*FH))      # the whole height is mapped: a guessed roof must leave room for the walls
    high = st == 1 and not (old or low or part or mn or tall or work or big) and 2 <= (lv or 0) < 5.6 and it['id'] not in HANDMADE and not OLDTOWN(c) and (lv > 2.6 or not BUDA(c.x, c.y) and math.hypot(c.x-800, c.y+300) < 2600) and any(k != n and G[k].area > 60 and not final[k]['part'] for k in btree.query(g, predicate='dwithin', distance=.6))
    if high: FH = 4.65; rh = rh if t.get('roof:height') else rh*.8; BIG['tenements with high storeys'] += 1      # measured on drone scans of 30 houses, see README
    if old: st = 1; FH = 3.9      # fronts of old tenements: frames round the windows, a cornice
    wall = max(tall-mn-rh, .3) if tall else max((lv or 1)*FH-mn, 2.4)+(1.3 if high else 0)
    if house and not tall and not mn and a >= 50: wall = max(wall, 3.35)      # one storey on a plinth; what is lower than 3.2 m gets no windows (bake_city.gd)
    if small and not (tall or mn or part or work or big or inst) and (lv or 1) <= 1.4 and (a < 60 or bt in ('garage', 'garages')) and it['id'] not in NAMED and it['id'] not in HANDMADE: wall = 2.55+.25*((it['id']*0.6180340) % 1) if 'garage' in bt else 2.35+.4*((it['id']*0.6180340) % 1)      # a shed or a garage, not a storey of a house
    if work:
        rh = rh if t.get('roof:height') else crown if shape == 'gabled' else rh; wall = max(tall-rh, 2.4) if tall else max(lv*3.6, hall) if num(t.get('building:levels')) else hall
    if big: wall = tall-mn if tall else tall_shop; rh = 0
    steep = num(t.get('steep')); rh = steep*min(shapely.maximum_inscribed_circle(g, .5).length*.97, 8.5) if steep and shape != 'flat' else rh      # pitch given by a module of a district
    if tall and tall-mn-rh < .3: rh = max(tall-mn-.3, .1)
    if it['id'] == 6486918: wall, rh = 24, 6; t = dict(t, **{'roof:colour': '#6c756c'})   # Buda Castle
    if part and -790 < c.x < -610 and -1210 < c.y < -930 and shape not in ('dome', 'flat'): t = dict(t, **{'roof:colour': '#5a5552'})   # Parliament slate
    cc = list(g.exterior.coords)[:-1]; gh = [ground(*p) for p in cc]; base = min(gh); lift = 0 if part else min(max(gh)-base, 9)*(.7 if low and max(gh)-base > 1.5 else 1)
    if lift > 2.5 and it['id'] not in HANDMADE and (top := street_level(g)) is not None: BIG['houses measured from their street'] += top-base < lift-.5; lift = min(lift, max(top-base, 0))      # storeys are counted from the street, not from the hill behind the house
    if bt in tidy.CANOPY: base = max(gh); lift = 0      # a level slab, not a block filling the slope
    elif not part and not mn: lift = max(lift, min(max(gh)-base, 25)+2.3-wall)      # very steep plots: the roof edge stays above the ground on the uphill side
    on = next((d for d in decks if d['poly'].contains(c)), None)
    if on or CORE and it['id'] in stations.DROP or landmarks.drop(it, wall+mn+rh) or tidy.afloat(it, river): continue
    rings, roles = [], []
    near = [G[k] for k in btree.query(g.buffer(1.2)) if k != n]; shapely.prepare(near) if near else None
    for ri, r in enumerate([g.exterior, *g.interiors]):
        q = list(r.coords)[:-1]; ro = []
        for p0, p1 in zip(q, q[1:]+q[:1]):
            L = math.dist(p0, p1); mx, mz = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2
            if L < .05: ro.append(2); continue
            s = 1 if ri == 0 else 1; ox, oz = (p1[1]-p0[1])/L*s, -(p1[0]-p0[0])/L*s
            if any(shapely.dwithin(o, Point(mx+ox*.6, mz+oz*.6), .15) for o in near): ro.append(2)
            elif ri: ro.append(4)
            else:
                hit = rtree.query(LineString([(mx+ox*.5, mz+oz*.5), (mx+ox*26, mz+oz*26)]), predicate='intersects')
                ro.append(1 if not len(hit) else 5 if any(road_main[k] for k in hit) else 0)
        if t.get('of') == 'church' and (a < 170 and (tall or 0)-mn > 1.6*math.sqrt(a) or a < 40): ro = [2]*len(ro)      # a mapped tower: no rows of windows
        rings.append([round(v, 2) for p in q for v in p]); roles.append(ro)
    start = taken; ends = None
    gable = t.get('roof:shape') in ('gabled', 'saltbox') or 'roof:shape' not in t and GABLE.get(it['id'], 100) > 50
    if shape in ('gabled', 'hipped') and rh > .5 and not part and not (it['id'] in HANDMADE and OLDTOWN(c)):
        if not work and bt not in ('church', 'cathedral', 'chapel'): ends = winged(g, rh, near, 'half' if t.get('roof:shape') == 'half-hipped' else not gable or 'roof:shape' not in t and (lv or 3) > 3.5, low, steep)
        if ends is None and shape == 'gabled' and gable and landuse.ON: ends = gables(g, rh, near)
    if ends is None: roof(g, shape, rh)
    kept.append(it)
    it['H'] = wall+lift; rec.append(dict(r=rings, e=roles, y=round(base+mn, 2), h=round(wall+lift, 2), s=st, f=lv or round(wall/FH), t=bt, part=part, a=round(a), shape=shape, rh=round(rh, 1), r0=start, rn=taken-start, **({'gn': ends} if ends else {}), **({'big': big} if big else {}), **({'th': 1} if high else {}), **({'pn': 1} if landuse.ON and st == 0 and not part and shape == 'flat' and 3.5 <= (lv or 0) and a > 90 and bt in ('yes', 'residential', 'apartments', 'dormitory') and not (year and not 1955 < year < 1996) else {}), **({'hs': 1} if house and not old and a >= 50 and (lv or 9) <= 2 else {}),
        c=colour(t.get('building:colour')) or (paint if work and t.get('building:material') != 'brick' else None), rc=colour(t.get('roof:colour')), mat=t.get('roof:material', ''), bm=t.get('building:material', ''), buda=bool(BUDA(c.x, c.y)), yr=year or 0, n=t.get('name', ''), m=mn > 0, id=it['id']))
HI = [k for k, r in enumerate(rec) if r.get('th')]; hi_tree = STRtree([kept[k]['g'] for k in HI])
for k, r in enumerate(rec):      # corner domes mapped as parts, their height in storeys: storeys as high as those of their house
    g, t = kept[k]['g'], kept[k]['t']
    if r['part'] and not r['m'] and r['shape'] != 'flat' and not num(t.get('height')) and any(kept[HI[j]]['g'].buffer(.6).intersection(g.exterior).length > .35*g.exterior.length for j in hi_tree.query(g, predicate='dwithin', distance=.5)): d = r['h']*(4.65/3.75-1)+1.3; r['h'] = round(r['h']+d, 2); kept[k]['H'] += d; BIG['domes on high tenements'] += 1
print('deep buildings', dict(BIG)); ROOFS.save(); np.asarray(roof_v, np.float32).tofile(OUT/'roof_v.bin'); print('buildings', len(rec), 'roof tris', taken//3)

tidy.after(rec, kept, ground, final); flatroofs.prepare(rec); MURALS = murals.prepare(globals(), rec)
# ---------------------------------------------------------------- hand-placed landmarks missing from OSM parts
def drum(x, z, y, r0, r1, h, col, n=24):
    for k in range(n):
        a0, a1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n; p = lambda a, r, yy: (x+r*math.cos(a), yy, z+r*math.sin(a))
        props.quad(p(a0, r0, y), p(a1, r0, y), p(a1, r1, y+h), p(a0, r1, y+h), col)
def dome(x, z, y, r, h, col):
    for k in range(8):
        f0, f1 = k/8*math.pi/2, (k+1)/8*math.pi/2; drum(x, z, y+h*math.sin(f0), r*math.cos(f0), r*math.cos(f1), h*(math.sin(f1)-math.sin(f0)), col)
COPPER = (.33, .50, .43); LIME = (.80, .75, .63)
L = [(0, 9e6), (1, 9e6)]      # no chairlift
if CORE:
    lift = next(e for e in load('r') if e['tags'].get('aerialway') == 'chair_lift'); L = ln(lift['geometry'])   # Libego chairlift, drawn by hegyvidek.py
# stone embankment: a battered wall in courses with a coping, a wet weedy foot, and stairs down to the water
WILLOWS = []
ROMAI = Polygon([(700, -8330), (1040, -8330), (1080, -9900), (700, -9900)])      # the Római shore has no quay along its whole length
def beaches():
    """stretches of the bank by mapped beaches, pebbles and boat ramps"""
    A = [ROMAI]
    for e in json.load(open(SRC/'u.json'))['elements']:
        t = e.get('tags') or {}
        if (t.get('natural') in ('beach', 'shingle') or t.get('leisure') in ('beach_resort', 'slipway')) and len(e.get('geometry') or []) > 1: A.append(LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a]).buffer(12 if t.get('leisure') == 'slipway' else 30))
    return unary_union(A)
def embankment():
    dice = random.Random(5)
    CAP, WEED, SILT = (.70, .68, .62), (.21, .23, .15), (.36, .34, .27); berths = shapely.union_all([q['g'].buffer(14) for q in tidy.ships]) if tidy.ships else Polygon(); stairs = 0
    def shade(c, k): return tuple(min(v*k, 1) for v in c)
    for p in polys(river):
        for ring in [p.exterior, *p.interiors]:
            walk = 0.
            c = np.array(shapely.segmentize(ring.simplify(.4), 9).coords)[:-1]; n = len(c); t = np.roll(c, -1, 0)-c; t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; nr = np.column_stack([-t[:, 1], t[:, 0]])*(1 if shapely.contains_xy(p, *(c[0]+t[0]*.5+np.array([-t[0, 1], t[0, 0]])*.3)) else -1)
            m = nr+np.roll(nr, 1, 0); m /= np.maximum((m*nr).sum(1), .7)[:, None]      # towards the water, mitred at the corners
            wild = beach = None
            if LAND:      # a wall only where the bank is built up or carries a main road
                q = c-m*16; pt = shapely.points(q); w = (~LAND.is_low(q, LAND.built) | shapely.contains(wood_u, pt)).astype(float); near = rtree.query(shapely.points(c-m*9), predicate='dwithin', distance=14); w[[k for k, r in zip(*near) if road_main[r]]] = 0; w = np.mean([np.roll(w, k) for k in range(-4, 5)], 0) if n > 9 else w; wild = w > .5; beach = shapely.contains(BEACH, shapely.points(c)); wild |= beach
            for i in range(n):
                j = (i+1) % n; a, b = c[i], c[j]
                if wild is not None and wild[i]:      # a natural bank: grass, mud and stones; the crest meets the next stretch of wall
                    ya, yb = ground(*a), ground(*b); P = lambda k, o, y: (c[k][0]+m[k][0]*o, y, c[k][1]+m[k][1]*o); w = [(0, 1., None), (3.5, .52, (.36, .40, .22)), (7, .27, (.52, .49, .41)), (12, .1, (.62, .60, .55)), (17, .01, (.57, .55, .50)), (21, -.6, (.40, .38, .33))] if beach[i] else [(0, 1., (.30, .36, .17)), (3.2, .62, (.34, .37, .20)), (6.4, .26, (.44, .39, .28)), (8.6, .06, (.50, .48, .43)), (11.5, -.5, (.36, .34, .27))]
                    for (o0, s0, _), (o1, s1, k) in zip(w, w[1:]): BANKS[.66 if beach[i] else .62].append((P(i, o0, ya*s0+.02), P(j, o0, yb*s0+.02), P(j, o1, yb*s1), P(i, o1, ya*s1), k))
                    if dice.random() < .6: WILLOWS.append((*(c[i]-m[i]*dice.uniform(1.5, 6)), dice.uniform(.8, 1.3)))
                    continue
                if WORLD.boundary.distance(Point(a)) < 1 and WORLD.boundary.distance(Point(b)) < 1: continue
                ya, yb = ground(*a), ground(*b); h = dice.uniform(.90, 1.08)
                P = lambda k, o, y: (c[k][0]+m[k][0]*o, y, c[k][1]+m[k][1]*o)
                prof = [(.12, 1., None), (.42, .72, 1.0), (.72, .44, .95), (1.05, .2, .90)]      # offset towards the water, share of the height, shade
                for (o0, s0, _), (o1, s1, k) in zip(prof, prof[1:]): props.quad(P(i, o0, ya*s0), P(j, o0, yb*s0), P(j, o1, yb*s1), P(i, o1, ya*s1), shade((.61, .585, .52), k*h))
                props.quad(P(i, 1.05, ya*.2), P(j, 1.05, yb*.2), P(j, 1.2, .5), P(i, 1.2, .5), shade(SILT, h)); props.quad(P(i, 1.2, .5), P(j, 1.2, .5), P(j, 2.2, -4), P(i, 2.2, -4), WEED)
                props.quad(P(i, -.55, ya+.45), P(j, -.55, yb+.45), P(j, .3, yb+.45), P(i, .3, ya+.45), CAP); props.quad(P(i, .3, ya+.45), P(j, .3, yb+.45), P(j, .3, yb-.05), P(i, .3, ya-.05), shade(CAP, .93)); props.quad(P(i, .3, ya-.05), P(j, .3, yb-.05), P(j, .1, yb-.05), P(i, .1, ya-.05), shade(CAP, .6)); props.quad(P(i, -.55, ya+.45), P(j, -.55, yb+.45), P(j, -.55, yb-.3), P(i, -.55, ya-.3), shade(CAP, .85))
                L = float(np.hypot(*(b-a))); walk += L
                if walk > 170 and L > 8 and float(t[i]@t[j]) > .995 and not berths.contains(Point(a)) and not any(d['poly'].distance(Point(a)) < 30 for d in decks):      # a flight along the wall
                    walk = 0.; stairs += 1; o = nr[i]
                    for k in range(16):
                        y = ya*(1-(k+1)/16)+.35; q = a+t[i]*(k+.5)*.5; beam((q[0]+o[0]*.2, (y-3)/2, q[1]+o[1]*.2), (q[0]+o[0]*2.7, (y-3)/2, q[1]+o[1]*2.7), .5, y+3, shade((.66, .64, .57), 1-.04*(k % 2)))
    print('stairs to the water', stairs)
LAND = landuse.Land(globals()) if landuse.ON else None; BEACH = beaches() if LAND else Polygon(); BANKS = {.62: [], .66: []}      # natural banks and beaches; props.gdshader paints them by the height over the water
embankment()
for a_, q_ in BANKS.items(): n0_ = len(props.v); [props.quad(*q) for q in q_]; props.mark(n0_, a_)
RAILS = railways.Rails(globals()) if LAND or CORE else None
TRENCH = FLY.trench = dips.Trench(FLY, G, RAILS.P if RAILS else ()); SUNK_PLATFORMS = shapely.union_all([p for p, _, _ in TRENCH.plat]); SUBWAYS = subways.Subways(globals()); TRENCH_OPEN = unary_union([TRENCH.open, SUBWAYS.open]);
FLY.draw([(l, r['w']/2) for l, r in ((LineString(np.reshape(r['p'], (-1, 2))), r) for r in roads if not r['br'])]+([(q['l'], 1.8) for q in RAILS.T if 'fly' not in q] if RAILS else []), STRtree(G))
if os.environ.get('BUDAPEST_PREVIEW'): import preview; preview.serve(globals())      # stays here and builds only the famous places, as often as asked
def plain(*mods):      # houses that no floodlight shines on
    for m in mods: n0 = len(props.v); m.build(globals()); props.mark(n0, .3)
PLAIN0 = len(props.v); rarities.bandstands(globals())
if not CORE: island.build(globals()); outerpest.build(globals()); northpest.build(globals()); ujbuda.build(globals()); newfronts.build(globals()); rozsadomb.build(globals()); obuda.build(globals()); kobanya.build(globals()); wekerle.build(globals()); southpest.build(globals()); ujpest.build(globals()); airport.build(globals()); eastpest.build(globals()); memento.build(globals()); southbuda.build(globals()); arenas.build(globals()); ruins.whole(globals())      # its music well stands in a block
if not CORE: props.mark(PLAIN0, .3)
(plain(hegyvidek, rozsadomb, newfronts), landmarks.build(globals()), budavar.build(globals()), andrassy.build(globals()), citypark.build(globals()), gellert.build(globals()), innercity.build(globals()), boulevard.build(globals()), jewish.build(globals()), island.build(globals()), arenas.build(globals()), pest.build(globals()), outerpest.build(globals()), northpest.build(globals()), ujbuda.build(globals()), ruins.whole(globals()), parliament.build(globals()), stations.build(globals())) if CORE else None; skyline.build(globals()); sites.build(globals()); tidy.build(globals()); bigshops.build(globals()); halls.build(globals()), galleries.build(globals()); props.save('props')
panels = Sink(); extras.solar(globals(), smallways.source(globals()), roof_v, rec, panels); rarities.draw(globals(), panels); panels.save('solar'); painted = Sink(); murals.draw(MURALS, rec, painted, ground); painted.save('murals')
wat = Sink()
for j, (p, y) in enumerate(zip(lakes, lake_y)):
    for t in cdt(p.simplify(.4)):
        a, b, c = [(float(u), y, float(v)) for u, v in (q[:2] for q in t)]; wat.tri(*((a, b, c) if (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]) < 0 else (a, c, b)), (0, 0, float(j in globals().get('BASINS', ()))))      # water is drawn from its front only: clockwise from above; basins as clear as a pool

# ---------------------------------------------------------------- ground colour + river mask
IW, IH = int((x1-x0)/MPP), int((z1-z0)/MPP); im = Image.new('RGBA', (IW, IH), (126, 121, 112, 255)); dr = ImageDraw.Draw(im)
pix = lambda r: [((x-x0)/MPP, (z-z0)/MPP) for x, z in r.coords]
def fill(g, c, inside=False):
    """inside: without the points that the outline runs through; what a surface of its own covers must not show beside it"""
    lay = Image.new('L', im.size, 0); d = ImageDraw.Draw(lay)
    for p in polys(g):
        d.polygon(pix(p.exterior), fill=255)
        for h in p.interiors: d.polygon(pix(h), fill=0)
        if inside: [d.line(pix(h), fill=0) for h in (p.exterior, *p.interiors)]
    return lay
hill = Image.fromarray((np.clip((hgt-18)/40, 0, 1)*255).astype(np.uint8)).resize(im.size, Image.BILINEAR)
im = LAND.under(im) if LAND else im
if not LAND: im.paste((112, 122, 84, 255), mask=hill.point(lambda v: int(v*.75)))
YARD = None
if CORE:      # away from the inner city the ground between houses is coloured as in the blocks round the core: gardens, lawns among tall blocks, mapped land use
    YARD = landuse.Land(globals(), HOME.parent/'city'/'osm'/'u.json'); YARD.outer(2100, lambda x, z: CASTLE.contains(Point(x, z)));      # not on Castle Hill
    im.paste(YARD.under(im.copy()), mask=Image.fromarray((YARD.zone*255).astype(np.uint8)).resize(im.size, Image.BILINEAR)); print('ground by land use: %.1f km2 of the core' % (YARD.zone.sum()/1e4))
STAND = np.asarray(im.getchannel('A')).copy()      # what stands in the fields, fields.py
im.paste((104, 132, 70, 255), mask=fill(green_u, 0)); im.paste((78, 104, 54, 255), mask=fill(wood_u, 0)); im = LAND.over(im) if LAND else im
WAYS = smallways.Ways(globals()) if LAND or CORE else None; im = WAYS.paint(im) if WAYS else im; im = RAILS.paint(im) if RAILS else im
STREAMS = streams.Streams(globals()); TRENCH_OPEN = unary_union([TRENCH.open, STREAMS.open, SUBWAYS.open]); below, rails_ = Sink(), Sink(); SUBWAYS.draw(below, rails_); below.save('subways'); rails_.save('subrails'); json.dump(SUBWAYS.plan(), open(OUT/'stairs.json', 'w'), separators=(',', ':')); [r.update(gap=1) for r in roads if not SUBWAYS.open.is_empty and LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2).intersects(SUBWAYS.open)]; beds = Sink(); STREAMS.draw(beds, wat); beds.save('streams')
json.dump(TRENCH.cut(TRENCH_OPEN), open(OUT/'cuts.json', 'w'), separators=(',', ':')); im.paste((116, 106, 84, 255), mask=fill(STREAMS.open, 0))
if WAYS: grounds.build(globals())
wat.save('lakes'); NOTREES = unary_union([globals().get('NOTREES') or Polygon(), gellert.clear(globals()) if CORE else Polygon(), budavar.clear(globals()) if CORE else Polygon(), hegyvidek.clear(globals()) if CORE else Polygon(), innercity.clear(globals()) if CORE else Polygon(), jewish.clear(globals()) if CORE else Polygon(), pest.clear(globals()) if CORE else Polygon(), outerpest.clear(globals()), northpest.clear(globals()), ujbuda.clear(globals()), rozsadomb.clear(globals()), obuda.clear(globals()), kobanya.clear(globals()), wekerle.clear(globals()), southpest.clear(globals()), ujpest.clear(globals()), airport.clear(globals()), eastpest.clear(globals()), memento.clear(globals()), southbuda.clear(globals()), island.clear(globals()) if CORE else Polygon(), arenas.clear(globals()), *(p.buffer(.8) for p in lakes)])
paved = streets.build(globals()); PASSAGES = passages.Passages(globals(), subways.ids()); tubes = Sink(); PASSAGES.draw(tubes, paved); tubes.save('passages'); PASSAGES.save(OUT); LIGHTS.extend((x, y-.08, z, .35, .6, .10) for x, z, y in PASSAGES.lamps); im = streets.kerbs.verge(im, fill(streets.VERGE, 0)) if LAND else im; im.paste((126, 121, 112, 255), mask=fill(paved, 0, True))
a_ = np.asarray(im.getchannel('A')); a_ = Image.fromarray(np.where((a_ == STAND) & (a_ > 238) & (np.asarray(fill(shapely.MultiPolygon([p for q in G for p in polys(q.buffer(1.6, quad_segs=1))]), 0)) == 0) & (np.asarray(fill(NOTREES, 0)) == 0), a_, 255).astype(np.uint8))      # a crop stays only where nothing was painted over it: soft edges would turn one kind into another
from PIL import ImageChops; im.putalpha(ImageChops.darker(a_, fill(river, 0).point(lambda v: 255-v).filter(ImageFilter.GaussianBlur(.8)).point(lambda v: 255 if v > 235 else v)))
if galleries.PAVED: im.paste((139, 122, 102, 200), mask=fill(unary_union(galleries.PAVED), 0))      # yards with tiles or stone setts, as on Castle Hill
im.paste((60, 60, 60, 0), mask=fill(TRENCH.open.buffer(-1.8), 0)); im.paste((122, 116, 106, 255), mask=fill(SUBWAYS.open.buffer(.6), 0)); a_ = np.array(im.getchannel('A')); a_[(a_ == 255) & (np.asarray(fill(unary_union([paved.buffer(.7), *[l.buffer(.4) for l in lakes]]), 0)) > 0)] = 254; im.putalpha(Image.fromarray(a_)); im.save(OUT/'ground.png')      # nothing grows over an underpass

# ---------------------------------------------------------------- trees
bt2 = STRtree(G); T = []
def free(p, road=5): return not len(bt2.query(p, predicate='dwithin', distance=2)) and not len(rtree.query(p, predicate='dwithin', distance=road)) and not river.contains(p)
shapely.prepare(river)
ROADWAY = STRtree(polys(DRIVE)); moved_ = 0
for p in tree_nodes:
    if not WORLD.contains(Point(p)): continue
    size_ = random.uniform(.75, 1.15); k_ = ROADWAY.query(Point(p), predicate='within')
    if len(k_):      # mapped where our street is: beside the kerb, streets are often drawn a little too wide
        s_ = shapely.union_all(ROADWAY.geometries[k_]).boundary; q_ = s_.interpolate(s_.project(Point(p))); d_ = q_.distance(Point(p))
        if d_ > 3.5 or d_ < 1e-3: continue
        p = (q_.x+(q_.x-p[0])/d_*.75, q_.y+(q_.y-p[1])/d_*.75); moved_ += 1
        if len(ROADWAY.query(Point(p), predicate='dwithin', distance=.5)) or len(bt2.query(Point(p), predicate='dwithin', distance=1.)): continue
    T.append((*p, size_))
print('mapped trees moved out of the roadway', moved_)
CROWNS = crowns.near(WORLD.bounds)      # measured; without them trees are guessed
if (CORE and not LAND) or len(CROWNS):      # rows of trees; outside the core landuse.py plants them
    have_ = STRtree([Point(p) for p in tree_nodes] or [Point(0, 9e9)]); n_ = len(T)
    for x, z, _ in treekinds.rows(globals()):
        p = Point(x, z)
        if WORLD.contains(p) and not len(have_.query(p, predicate='dwithin', distance=5)) and not len(bt2.query(p, predicate='dwithin', distance=1.5)) and not river.contains(p) and all(rtree.geometries[i].distance(p) > roads[i]['w']/2+.6 for i in rtree.query(p, predicate='dwithin', distance=16)): T.append((x, z, random.uniform(.75, 1.1)))
    print('trees along mapped rows', len(T)-n_)
T.extend(galleries.TREES)
if not len(CROWNS): T.extend((x, z, s) for x, z, s in WILLOWS if WORLD.contains(Point(x, z))); T.extend(streets.TREES)
print('street trees', len(streets.TREES), 'measured trees near', len(CROWNS))
rng = np.random.default_rng(seed(7)); big = unary_union([l for l in lakes if l.area > 1500])
def dice_at(p): c = p.representative_point(); return np.random.default_rng((abs(int(c.x*2)), abs(int(c.y*2)), 7))      # each wood and lawn has its own random numbers, so a change to one leaves the trees of the others alone
def scatter(p, keep, road, s0, s1, rng):
    """bulk-tested tree placement: clear of buildings, roads and water"""
    q = shapely.points(p); ok = keep(q) & ~shapely.contains(plaza, q) & ~shapely.contains(lift_way, q) & ~shapely.contains(river, q) & ~shapely.contains(big, q); p, q = p[ok], q[ok]; ok = np.ones(len(q), bool)
    ok[bt2.query(q, predicate='dwithin', distance=2)[0]] = False; ok[rtree.query(q, predicate='dwithin', distance=road)[0]] = False
    p = p[ok]; T.extend(zip(p[:, 0], p[:, 1], rng.uniform(s0, s1, len(p))))
shapely.prepare(big); lift_way = LineString(L).buffer(9); shapely.prepare(lift_way)   # cleared chairlift corridor
plaza = WAYS.plaza if WAYS else Polygon(); few = unary_union(FEW+([LAND.field] if LAND else [])) if FEW or LAND else Polygon()      # aerodromes: grass without trees
for g, dens in () if len(CROWNS) else ((wood_u, 75), (green_u.difference(wood_u).difference(few), 260)):
    for p in polys(g):
        a, b, c, d = p.bounds; shapely.prepare(p); rng = dice_at(p)
        n = int((c-a)*(d-b)/(100 if dens == 75 and p.centroid.x < -2480 else dens))
        if n: scatter(np.column_stack([rng.uniform(a, c, n), rng.uniform(b, d, n)]), lambda q: shapely.contains(p, q), 5, .8, 1.35, rng)
rng = np.random.default_rng(seed(8)); gi, gj = np.meshgrid(np.arange(int((x1-x0)/16)), np.arange(int((z1-z0)/16)))   # leafy Buda hillsides: gardens OSM does not map
hx = np.column_stack([x0+(gi.ravel()+rng.random(gi.size))*16, z0+(gj.ravel()+rng.random(gi.size))*16])
hx = hx[(rng.random(len(hx)) < .55) & np.array([ground(*p) > 32 for p in hx])]; shapely.prepare(wood_u)
if len(CROWNS): pass
elif LAND:
    for p, a, b in LAND.trees(): scatter(p, lambda q: ~shapely.contains(wood_u, q), 3, a, b, rng)
else:
    scatter(hx[~YARD.is_low(hx, YARD.zone)] if YARD else hx, lambda q: ~shapely.contains(wood_u, q), 4, .6, 1.05, rng)
    for p, a, b in YARD.trees() if YARD else (): scatter(p[YARD.is_low(p, YARD.zone)], lambda q: ~shapely.contains(wood_u, q) & ~shapely.contains(green_u, q), 3, a, b, rng)
T = [T[i] for i in np.setdiff1d(np.arange(len(T)), bt2.query(shapely.points(np.array([t[:2] for t in T], float).reshape(-1, 2)), predicate='within')[0])] if T else T
clear = STRtree([l.buffer(1.9 if r['k'] == 'tram' else r['w']/2+.25) for l, r in ((LineString(np.reshape(r['p'], (-1, 2))), r) for r in roads) if r['k'] in ('main', 'minor', 'tram')]); T = [T[i] for i in np.setdiff1d(np.arange(len(T)), clear.query(shapely.points(np.array([t[:2] for t in T], float).reshape(-1, 2)), predicate='within')[0])]      # none on rails or in the road
T = [T[i] for i in np.setdiff1d(np.arange(len(T)), ROADWAY.query(shapely.points(np.array([t[:2] for t in T], float).reshape(-1, 2)), predicate='within')[0])]
T = [t for t, o in zip(T, WAYS.on(T)) if not o] if WAYS and T else T; T = [t for t, o in zip(T, RAILS.on(T)) if not o] if RAILS and T else T
import crags; CRAGS = crags.Crags(globals()); CRAGS.draw(CRAG_SINK := Sink()); CRAG_SINK.save('crags'); NOTREES = unary_union([globals().get('NOTREES') or Polygon(), CRAGS.cover])
bare = shapely.union_all([rarities.rides(globals()), CRAGS.cover, TRENCH.open.buffer(.8), SUBWAYS.open.buffer(.8), STREAMS.open.buffer(.7), globals().get('NOTREES') or Polygon()]); shapely.prepare(bare); T = [t for t in T if not shapely.intersects_xy(bare, *t[:2])]
KERBS_ = crowns.pieces(polys(DRIVE), .35) if len(CROWNS) else None
def no_trunk(p):
    q = shapely.points(p); bad = shapely.intersects(bare, q) | shapely.contains(river, q) | shapely.contains(big, q) | shapely.contains(lift_way, q)
    bad[bt2.query(q, predicate='dwithin', distance=.9)[0]] = True; bad[clear.query(q, predicate='within')[0]] = True; bad[KERBS_.query(q, predicate='within')[0]] = True
    return bad | (WAYS.on(p) if WAYS else False) | (np.asarray(RAILS.on(p)) if RAILS else False)
if len(CROWNS): T = streets.aside(crowns.plant(CROWNS, T, wood_u, no_trunk), no_trunk)
T = [t for t, o in zip(T, shapely.contains_xy(WORLD.buffer(.5), np.array([t[:2] for t in T]).reshape(-1, 2))) if o]; T_KIND = list(treekinds.assign(globals(), T)); np.asarray([(x, ground(x, z), z, s) for (x, z, *_), s in zip(T, T_KIND)], np.float32).reshape(-1, 4).tofile(OUT/'trees.bin'); print('trees', len(T))
if len(CROWNS): streets.pits(globals(), T, T_KIND)
if CORE: import xmas; xmas.crowns(globals(), T, T_KIND)
hgt.astype(np.float32).tofile(OUT/'height.bin')
gardens.build(globals())
marks = {k: [round(v, 1) for v in (proj(la, lo)[0], ground(*proj(la, lo)), proj(la, lo)[1])] for k, (la, lo) in {'Parliament': (47.5071, 19.0457), 'Buda Castle': (47.4962, 19.0396), 'Chain Bridge': (47.4990, 19.0437), "Fisherman's Bastion": (47.5022, 19.0349), "St Stephen's Basilica": (47.5009, 19.0539), 'Gellert Hill': (47.4868, 19.0470), "Heroes' Square": (47.5149, 19.0778), 'Liberty Bridge': (47.4857, 19.0547), 'Opera': (47.5029, 19.0582), 'Elizabeth Lookout': (47.51822, 18.95930), 'XII. Hegyvidék': (47.5000, 18.9930)}.items()}
json.dump(dict(x0=x0, z0=z0, x1=x1, z1=z1, cell=CELL, nx=NX, nz=NZ, marks=marks), open(OUT/'meta.json', 'w'))
for b in rec:      # red lamps on the roofs of towers; churches have none
    if b['y']+b['h']-ground(*b['r'][0][:2]) > 72 and b['a'] > 250: LIGHTS.extend((b['r'][0][i], b['y']+b['h']+b['rh']+1.5, b['r'][0][i+1], .8, 2, .16) for i in (0, len(b['r'][0])//4*2))
json.dump([[round(float(v), 2) for v in l] for l in LIGHTS], open(OUT/'lights.json', 'w'), separators=(',', ':'))
if CORE: import estates; estates.mark(rec, unary_union([box(*b) for b in smallways.HAND]))
doors.build(globals(), smallways.source(globals()), passages.byhand()); json.dump(rec, open(OUT/'buildings.json', 'w'), separators=(',', ':')); json.dump(roads, open(OUT/'roads.json', 'w'), separators=(',', ':'))
