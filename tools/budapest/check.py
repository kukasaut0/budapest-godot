"""Looks for faults in the finished data and compares their number with the accepted ones in check_base.json.
  python tools/budapest/check.py [osm_dir data_dir] [--accept] [--show NAME]
--accept writes the present numbers as the new baseline (only when a rise is understood); --show lists every place of one fault.
Returns 1 when any fault became more frequent. Coordinates are latitude, longitude, as at the top of the screen."""
import math, pickle, sys, flatroofs
from pathlib import Path
A = [a for a in sys.argv[1:] if not a.startswith('--')]; SHOW = A.pop() if '--show' in sys.argv else None; ROOT = Path(__file__).resolve().parents[2]
if len(A) < 2: A = [str(ROOT.parent/'budapest_source/osm'), str(ROOT/'data')]
need = ('buildings.json', 'roads.json', 'meta.json', 'height.bin', 'street.bin', 'street.json', 'fence.bin', 'inst.bin', 'inst_kinds.json', 'detail.bin', 'detail_kinds.json', 'trees.bin', 'shrubs.bin', 'roof_v.bin', 'props.mesh', 'monuments.mesh', 'monfine.mesh', 'villas.mesh', 'villafine.mesh', 'lakes.mesh', 'shops.bin', 'shops.json', 'plates.bin', 'names.bin', 'traffic.json', 'horizon.bin', 'horizon.json', 'outblock.mesh', 'outhouse.bin')
lost = [n for n in need if not (Path(A[1])/n).exists() or not (Path(A[1])/n).stat().st_size]
if lost: sys.exit('missing or empty: '+', '.join(lost))
sys.argv = [sys.argv[0], *A]; sys.path.insert(0, str(Path(__file__).parent))
from citymap import *
from onbank import isles
BASE = Path(__file__).with_name('check_base.json'); F = {}; pts = lambda a: shapely.points(np.asarray(a, float))
latlon = lambda x, z: (round(LAT-math.degrees(z/R0), 5), round(LON+math.degrees(x/(R0*math.cos(math.radians(LAT)))), 5))
def fault(name, rows): F[name] = [(*latlon(x, z), what) for x, z, what in rows]
def hits(tree, p, **k): return np.unique(tree.query(p, **k)[0])
river = pickle.load(open(SRC/'streets_cache.pkl', 'rb'))['river']; shapely.prepare(river)
bridge = [l.buffer(r['w']/2+4) for l, r in zip(lines, roads) if r['br']]; bt = STRtree(bridge)
gr = np.vectorize(ground)
fine = [(lambda j, h: (j, h.reshape(int(j['nz']), int(j['nx']))))(json.load(open(OUT/f'{n}.json')), np.fromfile(OUT/f'{n}_h.bin', np.float32)) for n in (w['name'] for w in json.loads((Path(__file__).parent/'windows.json').read_text()))]
def near_ground(x, y, z):      # distance to the ground, coarse or fine, whichever is closer
    d = np.abs(y-gr(x, z))
    for j, h in fine:
        u, v = (x-j['x0'])/j['cell'], (z-j['z0'])/j['cell']; m = (u >= 0) & (v >= 0) & (u < j['nx']-1) & (v < j['nz']-1); d[m] = np.minimum(d[m], np.abs(y[m]-h[np.round(v[m]).astype(int), np.round(u[m]).astype(int)]))
    return d
# ---- still water: its surface must face up and lie above the ground
import meshio
lv = np.asarray(meshio.load_mesh(OUT, 'lakes')[0]).reshape(-1, 3, 3).astype(float); lk = np.cross(lv[:, 1]-lv[:, 0], lv[:, 2]-lv[:, 0]); la = np.linalg.norm(lk, axis=1)/2; lc = lv.mean(1); level = np.ptp(lv[:, :, 1], axis=1) < .001
fault('water facing down, never seen', [(c[0], c[2], f'{a:.0f} m2') for c, a, k in zip(lc, la, lk) if k[1] > 0 and a > 1])
fault('lakes under the ground', [(c[0], c[2], f'{a:.0f} m2') for c, a, k in zip(lc, la, level) if k and a > 20 and gr(c[0], c[2]) > c[1]+.05])
lake = shapely.union_all([p for p in (Polygon(t[:, [0, 2]]) for t, k, a in zip(lv, level, la) if k and a > .5) if p.is_valid]).buffer(.05).buffer(-.05); lake = shapely.union_all([p for p in shapely.get_parts(lake) if p.area > 300]).buffer(-1.); shapely.prepare(lake)
# ---- buildings
body = STRtree(G); low, high, bury, wet, tall, flat, road_in = [], [], [], [], [], [], []
for i, (b, g) in enumerate(zip(rec, G)):
    if g.is_empty: continue
    c = g.representative_point(); cc = np.reshape(b['r'][0], (-1, 2)); h = gr(cc[:, 0], cc[:, 1]); what = f"{b['t']} {b['id']} {b['n']}".strip(); top = b['y']+b['h']; at = (c.x, c.y, what)
    if not b['part'] and not b['m'] and b['y'] > h.min()+.6: low.append((*at[:2], f'{what}: {b["y"]-h.min():.1f} m'))
    if not b['part'] and b['t'] not in ('roof', 'carport', 'construction') and top < h.max()+.8: bury.append((*at[:2], f'{what}: roof edge {top-h.max():.1f} m over the ground'))
    if river.contains(c) and not b['m'] and not bt.query(c, predicate='within').size: wet.append(at)
    if not b['part'] and not b['m'] and b['t'] not in ('church', 'cathedral', 'basilica', 'water_tower', 'tower', 'chimney') and b['h'] > 45: tall.append((*at[:2], f'{what}: {b["h"]:.0f} m'))
    if not b['part'] and b['t'] not in ('roof', 'carport', 'construction') and b['id'] != 13957874 and b['a'] > 200 and b['h'] < 2.5: flat.append((*at[:2], f'{what}: {b["h"]:.1f} m'))
fault('building floats over 0.6 m', low); fault('building sunk in the ground', bury); fault('building in the river', wet); fault('building in a lake', [(g.centroid.x, g.centroid.y, str(b['n'] or b['t'])) for b, g in zip(rec, G) if not g.is_empty and not b['m'] and lake.intersects(g) and lake.intersection(g).area > .5*g.area]); fault('wall over 45 m', tall); fault('large building under 2.5 m', flat)
same = Counter((round(g.centroid.x, 1), round(g.centroid.y, 1), round(g.area)) for b, g in zip(rec, G) if not b['part']); fault('building built twice', [(k[0], k[1], f'{n} times') for k, n in same.items() if n > 1])
bad = [(float(g.representative_point().x), float(g.representative_point().y), 'not a number') for b, g in zip(rec, G) if not all(map(math.isfinite, (b['y'], b['h'], b['rh'])))]; fault('building without a height', bad)
import headroom; fault('too little headroom under a bridge', [(x, z, f'{g} m, {a} over {b}') for g, a, b, x, z in headroom.low(OUT)])
# ---- things in the streets
det = np.fromfile(OUT/'detail.bin', np.float32).reshape(-1, 8); dn = json.load(open(OUT/'detail_kinds.json'))
ROOF = (*flatroofs.ON_ROOF, 'wirelamp', 'polelamp', 'xm_star', 'xm_rope10', 'xm_rope14', 'xm_rope19', 'xm_ice1', 'xm_ice3', 'xm_board', 'gantry'); FLAT = ('pylon1', 'pylon2', 'pylon3', 'pole', 'lvpole', 'lvwood', 'lvsteel', 'polelat', 'trpole', 'portal', 'gantry', 'ganthang', 'grate', 'lid', 'zebra', 'zebrab', 'pigeon', 'metrostair', 'metro', 'metrosign', 'car', 'hatch', 'van', 'taxi')
Q = [(names[int(q[0])], q) for q in inst if names[int(q[0])] not in ROOF]+[(dn[int(q[0])], q) for q in det]; k = np.array([a for a, _ in Q]); q = np.array([b for _, b in Q], float); p = pts(q[:, [1, 3]]); ACROSS = ['gate2', 'gate2c', 'boom', 'boomup']; post = ~np.isin(k, FLAT); g = gr(q[:, 1], q[:, 3])
deck = np.zeros(len(q), bool); deck[hits(bt, p, predicate='within')] = True; over = q[:, 2] > g+2
def things(name, mask, extra=lambda i: ''): fault(name, [(q[i, 1], q[i, 3], k[i]+extra(i)) for i in np.flatnonzero(mask)])
def inside(t, pp): m = np.zeros(len(pp), bool); m[hits(t, pp, predicate='within')] = True; return m
rail_t = STRtree([l.buffer(1.0) for l, r in zip(lines, roads) if r['k'] == 'tram' and not r['br']])
things('street object in the river', shapely.contains(river, p) & ~deck & ~np.isin(k, ('shoes1', 'shoes2'))); things('street object in a lake', shapely.contains(lake, p) & ~deck); things('post on tram track', post & ~np.isin(k, ACROSS) & inside(rail_t, p) & ~deck); things('post in a carriageway', post & (k != 'bollard') & ~np.isin(k, ACROSS) & inside(drive_t, p) & ~deck & ~inside(ped_t, p) & ~inside(isles(), p)); things('street object inside a building', inside(STRtree([g for g, b in zip(G, rec) if not b['m']]), p) & ~over)
from onbank import on_bank
bank = on_bank(k, p, q[:, 2]-g)
things('street object over 1 m off the ground', (near_ground(q[:, 1], q[:, 2], q[:, 3]) > 1.0) & ~deck & ~bank, lambda i: f' {q[i, 2]-g[i]:+.1f} m')
tp = pts(trees[:, [0, 2]]); tree = lambda name, m: fault(name, [(trees[i, 0], trees[i, 2], 'tree') for i in np.flatnonzero(m)])
tree('tree outside the core', ~shapely.contains_xy(shapely.box(x0-1, z0-1, x0+CELL*(NX-1)+13, z0+CELL*(NZ-1)+13), trees[:, 0], trees[:, 2])); tree('tree in the river', shapely.contains(river, tp)); tree('tree in a lake', shapely.contains(lake, tp)); tree('tree in a carriageway', inside(drive_t, tp)); tree('tree on tram track', inside(rail_t, tp)); tree('tree in a building', inside(STRtree([g for g, b in zip(G, rec) if not b['m']]), tp)); tree('tree over 1 m off the ground', near_ground(*trees[:, :3].T.astype(float)) > 1.0)
# ---- streets: slope, and level against the ground
steep, off, lean = [], [], []
for l, r in zip(lines, roads):
    if r['br']: continue
    c = np.reshape(r['p'], (-1, 2)); y = np.array(r['y']); d = np.hypot(*np.diff(c, axis=0).T); s = np.abs(np.diff(y))/np.maximum(d, .5); j = int(s.argmax())
    if s[j] > (.12 if r['k'] in ('main', 'tram') else .25) and d[j] > 3: steep.append((*c[j], f"{r['k']} {r['n']}: {s[j]*100:.0f} %"))
    e = np.abs(y-gr(c[:, 0], c[:, 1])); j = int(e.argmax())
    if e[j] > .5: off.append((*c[j], f"{r['n']}: {e[j]:.1f} m"))
    if 'dip' in r or l.length < 12: continue
    t = np.arange(4, l.length-4, 8.); p, q = (shapely.get_coordinates(shapely.line_interpolate_point(l, t+k)) for k in (-1., 1.)); n = np.stack([p[:, 1]-q[:, 1], q[:, 0]-p[:, 0]], 1); n = n/np.maximum(np.hypot(*n.T), .1)[:, None]*r['w']/2; p = (p+q)/2; a, b = p+n, p-n
    e = np.abs(gr(a[:, 0], a[:, 1])-gr(b[:, 0], b[:, 1]))/r['w']; j = int(e.argmax())
    if e[j] > .15: lean.append((*p[j], f"{r['k']} {r['n']}: {e[j]*100:.0f} %"))
beds = json.load(open(OUT/'trambed.json')); bt_ = STRtree([shapely.LineString(np.reshape(b['p'], (-1, 2))) for b in beds]); marked = [l for l, r in zip(lines, roads) if r['k'] == 'tram' and 'bed' in r]      # bake_city.gd draws these from trambed.json only
fault('tram track without a bed', [(*l.interpolate(.5, normalized=True).coords[0], '') for l in marked if not len(bt_.query(l.interpolate(.5, normalized=True), predicate='dwithin', distance=.3))]); fault('street taken for a tram track', [(*l.coords[0], r['n']) for l, r in zip(lines, roads) if r['k'] != 'tram' and 'bed' in r])
fault('road steeper than it can be', steep); fault('road off the ground', off); fault('road leaning over 15 % sideways', lean)
import bumps; fault('road bumpy, over 0.5 m off a smooth line', [(*q, r['n']) for r, c, s_, h, e in bumps.measure() for q in c[abs(e) > .5]])
# ---- terrain, and the ground of the blocks round it (cityground.py)
z, x = np.nonzero(~np.isfinite(hgt)); fault('hole in the terrain', [(x0+a*CELL, z0+b*CELL, '') for a, b in zip(x, z)])
q = np.load(OUT/'city_height.npz'); i, j = round((x0-float(q['x0']))/CELL), round((z0-float(q['z0']))/CELL); d = q['h'][j:j+NZ, i:i+NX]-hgt; z, x = np.nonzero(np.abs(d) > .02); fault('city ground older than the core', [(x0+a*CELL, z0+b*CELL, f'{d[b, a]:+.1f} m') for a, b in zip(x, z)])
# ---- report
now = {n: len(r) for n, r in F.items()}; old = json.loads(BASE.read_text()) if BASE.exists() else {}; worse = [n for n in now if now[n] > old.get(n, 0)]
if SHOW:
    for r in F.get(SHOW, sys.exit(f'no such fault; one of: {", ".join(F)}') if SHOW not in F else []): print(*r)
    sys.exit()
for n, r in F.items(): print(f'{now[n]:7}  {n:40}', '' if now[n] == old.get(n) else f'(was {old.get(n, "never counted")})', '  e.g. '+'; '.join(' '.join(map(str, e)) for e in r[:2]) if r else '')
if '--accept' in sys.orig_argv: BASE.write_text(json.dumps(now, indent=1)); print('accepted as baseline')
elif worse: print('WORSE:', ', '.join(worse)); sys.exit(1)
else: print('no new faults')
