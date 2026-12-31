"""What stands in the way on the carriageways? Fences, walls, hedges and guard rails that run into one, and posts of every kind, power poles too, as built.
  python roadclear.py [core|NAME ...] [--show WHAT] [--near LAT,LON,METRES] [--in FOLDER WITH BLOCKS] [--accept]
The whole city is compared with roadclear_base.json (places of each kind); more of one kind: WORSE, exit code 1.
Looks at everything that is drawn: the meshes too (handrails of steps, walls, bridges), from LOW to HIGH metres over the roadway. About a minute for the whole city.
check.py and check_blocks.py look at posts only, and leave the poles out."""
import json, sys, math, multiprocessing
from collections import defaultdict
from functools import partial
from pathlib import Path
import numpy as np, shapely
from shapely.strtree import STRtree
import clearway, flatroofs, headroom, lanes, meshio
from onbank import isles
from clearway import SIZE
ROOT = Path(__file__).resolve().parents[2]; DATA = ROOT/'data'; EDGE, LOW, HIGH, STEP = .25, .35, 3.5, .55      # metres: so far a thing may reach over the edge
R0, LAT, LON = 6378137., 47.4975, 19.0550
where = lambda x, z: (round(LAT-math.degrees(z/R0), 5), round(LON+math.degrees(x/(R0*math.cos(math.radians(LAT)))), 5))
FENCE = ('iron', 'wall', 'hedge', 'wood', 'guard rail', 'wire', 'mesh', 'concrete', 'noise barrier', 'bars and sheet', 'louvres', 'vines', 'pillar')
HANGS = {*flatroofs.ON_ROOF, 'wirelamp', 'xm_star', 'xm_rope10', 'xm_rope14', 'xm_rope19', 'xm_ice1', 'xm_ice3', 'gantry', 'ganthang', 'grate', 'lid', 'zebra', 'zebrab', 'pigeon', 'car', 'hatch', 'van', 'taxi', 'gate2', 'gate2c', 'boom', 'boomup', 'pylon1', 'pylon2', 'pylon3', 'portal'}


MESHES = ('props', 'monuments', 'monfine', 'flyover', 'grounds', 'crags', 'subways', 'subrails', 'passages', 'villas', 'villafine')


def look(name, base=DATA/'blocks'):
    d = DATA if name == 'core' else Path(base)/name; load = lambda f: json.loads((d/f).read_text()); F = defaultdict(list)
    W = load('meta.json').get('world') if name != 'core' else None; own = lambda x, z: W is None or W[0] <= x < W[2] and W[1] <= z < W[3]
    roads = [r for r in load('roads.json') if len(r['p']) >= 4 and r['k'] in ('main', 'minor')]; R = [r for r in roads if not r['br'] and 'dip' not in r]
    if not R: return dict(F)
    L = [shapely.LineString(np.reshape(r['p'], (-1, 2))) for r in R]; level = lambda m, x, z: np.interp(L[m].project(shapely.Point(x, z)), lanes.along(R[m]['p']), R[m]['y'])
    A = STRtree([lanes.area(r).buffer(-EDGE) for r in R]); deck = STRtree([shapely.LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+4) for r in roads if r['br']] or [shapely.Point(9e9, 0)]); isle = isles()
    try: v, a = meshio.load_pack(d, 'fence')
    except FileNotFoundError: v, a = np.zeros((0, 3, 3)), np.zeros((0, 3, 8))
    if len(v):
        t = v[:, :, [0, 2]].astype(float); q = shapely.linestrings(np.concatenate([t, t[:, :1]], 1)); i, j = A.query(q, predicate='intersects'); i, k = np.unique(i, return_index=True); j = j[k]
        for n, m in zip(i, j):
            x, z = t[n].mean(0); far = q[n].intersection(A.geometries[m]).length/2
            if far > .1 and own(x, z) and not len(deck.query(shapely.Point(x, z), predicate='within')): F[FENCE[int(a[n, 0, 2])]].append((x, z, far, R[m]['n'] or '', name))
    for f in ('inst', 'detail'):
        if not (d/f'{f}.bin').exists(): continue
        q = np.fromfile(d/f'{f}.bin', np.float32).reshape(-1, 8).astype(float); names = load(f'{f}_kinds.json'); k = np.array([names[int(n)] for n in q[:, 0]]); q, k = q[~np.isin(k, list(HANGS))], k[~np.isin(k, list(HANGS))]
        if not len(q): continue
        p = shapely.points(q[:, [1, 3]]); i, j = A.query(p, predicate='within'); i, u = np.unique(i, return_index=True); j = j[u]; free = np.zeros(len(q), bool)
        for t in (deck, STRtree(shapely.get_parts(isle)) if not isinstance(isle, STRtree) else isle): free[t.query(p, predicate='within')[0]] = True
        for n, m in zip(i, j):
            if k[n] == 'bollard' and q[n, 2] > np.interp(L[m].project(p[n]), lanes.along(R[m]['p']), R[m]['y'])+.08: continue      # on the raised refuge of a crossing
            if not free[n] and own(q[n, 1], q[n, 3]): F['post: '+k[n]].append((q[n, 1], q[n, 3], 1., R[m]['n'] or '', name))
        for n in np.flatnonzero(np.isin(k, list(SIZE)) & ~free):
            c = q[n, [1, 3]]; o = clearway.outline(k[n], *c, q[n, 4]); m = A.query(o, predicate='intersects')
            if len(m) and n not in i and own(*c) and (e := max(o.intersection(A.geometries[g]).area for g in m)) > .05: F['reaches in: '+k[n]].append((*c, e, R[m[0]]['n'] or '', name))
    for f in ('street', 'lanes'):      # stairs, platforms, kerbs: what stands up in the roadway
        if not (d/f'{f}.json').exists(): continue
        v = meshio.load_pack(d, f)[0].astype(float); c = v.mean(1); i, j = A.query(shapely.points(c[:, [0, 2]]), predicate='within'); i, u = np.unique(i, return_index=True); j = j[u]; free = np.zeros(len(v), bool)
        if len(i): free[i[deck.query(shapely.points(c[i][:, [0, 2]]), predicate='within')[0]]] = True
        top = v[:, :, 1].max(1)
        for n, m in zip(i, j):
            if not free[n] and own(c[n, 0], c[n, 2]) and level(m, c[n, 0], c[n, 2])+STEP < top[n]: F['step: '+f].append((c[n, 0], c[n, 2], 1., R[m]['n'] or '', name))
    for f in MESHES:
        if not (d/f'{f}.mesh').exists(): continue
        v = np.asarray(meshio.load_mesh(d, f)[0], float).reshape(-1, 3, 3)
        if not len(v): continue
        c = v.mean(1); i, j = A.query(shapely.points(c[:, [0, 2]]), predicate='within'); i, u = np.unique(i, return_index=True); j = j[u]; free = np.zeros(len(v), bool)
        if len(i): free[i[deck.query(shapely.points(c[i][:, [0, 2]]), predicate='within')[0]]] = True
        for n, m in zip(i, j):
            if free[n] or not own(c[n, 0], c[n, 2]): continue
            y = np.interp(L[m].project(shapely.Point(c[n, 0], c[n, 2])), lanes.along(R[m]['p']), R[m]['y'])
            if v[n, :, 1].max() > y+LOW and v[n, :, 1].min() < y+HIGH: F['mesh: '+f].append((c[n, 0], c[n, 2], 1., R[m]['n'] or '', name))
    return dict(F)


if __name__ == '__main__':
    arg = sys.argv[1:]; take = lambda o: arg.pop(arg.index(o)+1) if o in arg else None; show, near, base = take('--show'), take('--near'), take('--in') or DATA/'blocks'; names = [a for a in arg if not a.startswith('--')] or ['core', *sorted(p.name for p in Path(base).iterdir() if (p/'meta.json').exists() and p.name[0] != '.')]; F = defaultdict(list)
    with multiprocessing.Pool(6) as pool:
        for f in pool.imap_unordered(partial(look, base=base), names):
            for k, v in f.items(): F[k] += v
    if near:
        a, b, m = map(float, near.split(',')); X, Z = math.radians(b-LON)*R0*math.cos(math.radians(LAT)), math.radians(LAT-a)*R0; F = {k: [q for q in v if math.hypot(q[0]-X, q[1]-Z) < m] for k, v in F.items()}
    now = {}
    for k, v in sorted(F.items(), key=lambda q: -len(q[1])):
        if not v or show and k != show: continue
        s = {}
        for x, z, L, n, b in v: c = s.setdefault((round(x/12), round(z/12)), [x, z, 0., n, b]); c[2] += L
        s = sorted(s.values(), key=lambda q: -q[2]); now[k] = len(s); print(f'{len(s):6} places  {k:18}', '; '.join(f'{where(x, z)} {L:.1f} {n} {b}' for x, z, L, n, b in (s if show else s[:3])))
    f = Path(__file__).with_name('roadclear_base.json'); old = json.loads(f.read_text()) if f.exists() else {}
    if not (near or show or base != DATA/'blocks') and len(names) > 140:
        if '--accept' in arg: f.write_text(json.dumps(dict(sorted(now.items())), indent=1)); print('accepted as baseline')
        elif worse := [f'{k} {now[k]} (was {old.get(k, 0)})' for k in now if now[k] > old.get(k, 0)]: print('WORSE:', ', '.join(worse)); sys.exit(1)
        else: print('carriageways: no new faults')
