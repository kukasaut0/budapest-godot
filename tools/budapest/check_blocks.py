"""Looks for faults in the finished data of the blocks outside the core, as check.py does for the core, and compares with check_blocks_base.json.
  python tools/budapest/check_blocks.py [names] [--accept] [--show FAULT]
Every block counts only what stands on its own ground, not in the margin it shares with its neighbours. Four processes, about half a minute."""
import json, math, sys, collections, multiprocessing, flatroofs, headroom, lanes
from pathlib import Path
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Polygon
ROOT = Path(__file__).resolve().parents[2]; DIR = ROOT/'data/blocks'; BASE = Path(__file__).with_name('check_blocks_base.json')
from onbank import on_bank, isles
ISLES = isles()
ROOF = {*flatroofs.ON_ROOF, 'wirelamp', 'polelamp', 'xm_star', 'xm_rope10', 'xm_rope14', 'xm_rope19', 'xm_ice1', 'xm_ice3', 'xm_board', 'gantry'}; FLAT = {'pylon1', 'pylon2', 'pylon3', 'pole', 'lvpole', 'lvwood', 'lvsteel', 'polelat', 'trpole', 'portal', 'gantry', 'ganthang', 'grate', 'lid', 'zebra', 'zebrab', 'pigeon', 'metrostair', 'metro', 'metrosign', 'car', 'hatch', 'van', 'taxi', 'buffer', 'metrolift'}
HIGH = {'church', 'cathedral', 'basilica', 'water_tower', 'tower', 'chimney', 'cooling_tower', 'silo'}


def one(name):
    d = DIR/name; load = lambda f: json.loads((d/f).read_text()); m = load('meta.json'); W = m['world']; F = collections.defaultdict(list); C = m['cell']; NX, NZ = int(m['nx']), int(m['nz'])
    H = np.fromfile(d/'height.bin', np.float32).reshape(NZ, NX).astype(float); own = lambda x, z: (x >= W[0]) & (x < W[2]) & (z >= W[1]) & (z < W[3])
    def gr(x, z):
        u = np.clip((np.asarray(x, float)-m['x0'])/C, 0, NX-1.001); v = np.clip((np.asarray(z, float)-m['z0'])/C, 0, NZ-1.001); i, j = u.astype(int), v.astype(int); u = u-i; v = v-j; a, b, c, e = H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]
        return np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, e+(c-e)*(1-u)+(b-e)*(1-v))
    def add(what, x, z, note):
        if own(x, z): F[what].append((round(float(x), 1), round(float(z), 1), note, name))
    roads = [r for r in load('roads.json') if len(r['p']) >= 4]; rails = [r for r in load('rails.json') if len(r['p']) >= 4]; line = lambda r: LineString(np.reshape(r['p'], (-1, 2)))
    L = [line(r) for r in roads]; decks = [l.buffer(r['w']/2+4) for l, r in zip(L, roads) if r['br']]+[line(r).buffer(6) for r in rails if r['br'] or 'fly' in r]; deck = STRtree(decks)
    drive = STRtree([lanes.area(r).buffer(-.05) for l, r in zip(L, roads) if not r['br'] and r['k'] in ('main', 'minor')]); track = STRtree([l.buffer(1.) for l, r in zip(L, roads) if not r['br'] and r['k'] == 'tram']+[line(r).buffer(1.) for r in rails if not r['br'] and 'fly' not in r])
    rec = load('buildings.json'); G = [Polygon(np.reshape(b['r'][0], (-1, 2)), [np.reshape(h, (-1, 2)) for h in b['r'][1:]]).buffer(0) for b in rec]; solid = STRtree([g.buffer(-.3) for g, b in zip(G, rec) if b['t'] not in ('roof', 'carport') and not b.get('pe')])
    def inside(t, p): r = np.zeros(len(p), bool); r[np.unique(t.query(p, predicate='within')[0])] = True; return r
    # ---- buildings
    seen = collections.Counter()
    for b, g in zip(rec, G):
        if g.is_empty: continue
        c = g.representative_point(); r = np.reshape(b['r'][0], (-1, 2)); h = gr(*r.T); what = f"{b['t']} {b['id']} {b['n']}".strip(); at = (c.x, c.y)
        if not all(map(math.isfinite, (b['y'], b['h'], b['rh']))): add('building without a height', *at, what); continue
        if b['part'] or b['t'] in ('roof', 'carport', 'construction'): continue
        top = b['y']+b['h']; seen[(round(g.centroid.x, 1), round(g.centroid.y, 1), round(g.area))] += 1
        if not b['m'] and b['y'] > h.min()+.6: add('building floats over 0.6 m', *at, f'{what}: {b["y"]-h.min():.1f} m')
        if top < h.max()+.8: add('building sunk in the ground', *at, f'{what}: roof edge {top-h.max():.1f} m over the ground')
        if not b['m'] and b['t'] not in HIGH and b['h'] > 45: add('wall over 45 m', *at, f'{what}: {b["h"]:.0f} m')
        if b['a'] > 200 and b['h'] < 2.5: add('large building under 2.5 m', *at, f'{what}: {b["h"]:.1f} m')
    for (x, z, a), n in seen.items():
        if n > 1: add('building built twice', x, z, f'{n} times')
    for g_, a_, b_, x, z in headroom.low(d): add('too little headroom under a bridge', x, z, f'{g_} m, {a_} over {b_}')
    # ---- things in the streets
    for f in ('inst', 'detail'):
        q = np.fromfile(d/f'{f}.bin', np.float32).reshape(-1, 8).astype(float); names = load(f'{f}_kinds.json')
        if not len(q): continue
        k = np.array([names[int(i)] for i in q[:, 0]]); use = own(q[:, 1], q[:, 3]) & ~np.isin(k, list(ROOF)); q, k = q[use], k[use]
        if not len(q): continue
        p = shapely.points(q[:, [1, 3]]); on = inside(deck, p); post = ~np.isin(k, list(FLAT)); up = q[:, 2]-gr(q[:, 1], q[:, 3])
        for what, mask in (('post in a carriageway', post & (k != 'bollard') & ~np.isin(k, ['gate2', 'gate2c', 'boom', 'boomup']) & inside(drive, p) & ~on & ~inside(ISLES, p)), ('post on a track', post & ~np.isin(k, ['gate2', 'boom', 'boomup']) & inside(track, p) & ~on), ('street object inside a building', inside(solid, p) & ~np.isin(k, ['grate', 'metrostair', 'metrolift']) & ~on), ('street object over 1 m off the ground', (np.abs(up) > 1) & ~on & ~on_bank(k, p, up))):
            for i in np.flatnonzero(mask): add(what, q[i, 1], q[i, 3], f'{k[i]} {up[i]:+.1f} m')
    for f, word in (('trees', 'tree'), ('shrubs', 'shrub')):
        q = np.fromfile(d/f'{f}.bin', np.float32).reshape(-1, 4).astype(float); q = q[own(q[:, 0], q[:, 2])]
        if not len(q): continue
        p = shapely.points(q[:, [0, 2]]); on = inside(deck, p); up = q[:, 1]-gr(q[:, 0], q[:, 2])
        for what, mask in ((f'{word} in a carriageway', inside(drive, p) & ~on), (f'{word} on a track', inside(track, p) & ~on), (f'{word} in a building', inside(solid, p)), (f'{word} over 1 m off the ground', np.abs(up) > 1)):
            for i in np.flatnonzero(mask): add(what, q[i, 0], q[i, 2], f'{up[i]:+.1f} m')
    # ---- streets: slope, height and level
    for l, r in zip(L, roads):
        if r['br'] or 'y' not in r: continue
        c = np.reshape(r['p'], (-1, 2)); y = np.array(r['y']); s = np.hypot(*np.diff(c, axis=0).T); t = np.abs(np.diff(y))/np.maximum(s, .5); j = int(t.argmax())
        if t[j] > (.12 if r['k'] in ('main', 'tram') else .25) and s[j] > 3: add('road steeper than it can be', *c[j], f"{r['k']} {r['n']}: {t[j]*100:.0f} %")
        if 'dip' in r: continue
        e = np.abs(y-gr(*c.T)); j = int(e.argmax())
        if e[j] > .5: add('road off the ground', *c[j], f"{r['k']} {r['n']}: {e[j]:.1f} m")
        if l.length < 12: continue
        t = np.arange(4, l.length-4, 8.); p, q = (shapely.get_coordinates(shapely.line_interpolate_point(l, t+o)) for o in (-1., 1.)); n = np.stack([p[:, 1]-q[:, 1], q[:, 0]-p[:, 0]], 1); n = n/np.maximum(np.hypot(*n.T), .1)[:, None]*r['w']/2; p = (p+q)/2; a, b = p+n, p-n
        e = np.abs(gr(*a.T)-gr(*b.T))/r['w']; j = int(e.argmax())
        if e[j] > .15: add('road leaning over 15 % sideways', *p[j], f"{r['k']} {r['n']}: {e[j]*100:.0f} %")
    if not np.isfinite(H).all(): add('hole in the terrain', (W[0]+W[2])/2, (W[1]+W[3])/2, f'{int((~np.isfinite(H)).sum())} points')
    return dict(F)


if __name__ == '__main__':
    R0, LAT, LON = 6378137., 47.4975, 19.0550; where = lambda x, z: (round(LAT-math.degrees(z/R0), 5), round(LON+math.degrees(x/(R0*math.cos(math.radians(LAT)))), 5))
    arg = sys.argv[1:]; show = arg.pop(arg.index('--show')+1) if '--show' in arg else None; names = [a for a in arg if not a.startswith('--')] or sorted(d.name for d in DIR.iterdir() if (d/'meta.json').exists() and not d.name.startswith('.')); F = collections.defaultdict(list)
    with multiprocessing.Pool(4) as pool:
        for f in pool.imap_unordered(one, names):
            for k, v in f.items(): F[k] += v
    if show:
        for x, z, what, n in sorted(F.get(show, []), key=lambda r: r[3]): print(*where(x, z), what, n)
        sys.exit()
    old = json.loads(BASE.read_text()) if BASE.exists() else {}; now = {k: len(v) for k, v in sorted(F.items())}; full = len(names) > 140
    for k, v in sorted(F.items()): print(f'{len(v):7}  {k:40}', '' if not full or now[k] == old.get(k) else f'(was {old.get(k, 0)})', '  e.g. '+'; '.join(' '.join(map(str, (*where(*r[:2]), r[2], r[3]))) for r in v[:2]))
    worse = [k for k in now if now[k] > old.get(k, 0)]
    if '--accept' in arg and full: BASE.write_text(json.dumps(now, indent=1)); print('accepted as baseline')
    elif full and worse: print('WORSE:', ', '.join(worse)); sys.exit(1)
    else: print(f'{len(names)} blocks looked at'+(', no new faults' if full else ''))
