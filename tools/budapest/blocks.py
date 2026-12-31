"""The city outside the core, built in blocks side by side. Each block runs the same steps as the core on a piece of the map with
PAD metres of surroundings, so that neighbours know of each other; the result is then cut exactly at the block's edge.
  python blocks.py --list                         the blocks that cover Budapest
  python blocks.py --bake                         build what is out of date and make city/<name> for the game (stamps.py knows what a change touches; --all: everything)
  python blocks.py --why                          only say which blocks are out of date
  python blocks.py --accept streets.py ...        a change in these modules was proven to have no effect: do not rebuild for it
  python blocks.py <names> [--bake] [--no-build]  these blocks, whether out of date or not (--jobs 5; --keep: leave the working folder for a look)
  python blocks.py <names> --claim "<command>"  asks the command (block's name added) before each block and leaves out those it refuses: a common queue of two Macs
  python blocks.py --world x0,z0,x1,z1 --name N   build any rectangle, metres as in the game (tests)
Output in data/blocks/<name>/: the same files as the core has in data/. Needs data/city_height.npz (h, x0, z0; 12.5 m grid, whole city)."""
import argparse, collections, shlex, json, math, os, shutil, subprocess, sys, time, flatroofs
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, shapely
import meshio, stamps
TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent.parent; HOME = ROOT.parent/'budapest_source'/'osm'; MAP = ROOT.parent/'budapest_source'/'city'/'osm'; DATA = ROOT/'data'; GODOT = os.environ.get('GODOT', '/Applications/Godot_4.8.app/Contents/MacOS/Godot'); FONT = ROOT.parent/'budapest_source/fonts/BarlowCondensed-SemiBold.ttf'
LAT0, LON0, R = 47.4975, 19.0550, 6378137.0; KX, KZ = math.radians(1)*R*math.cos(math.radians(LAT0)), math.radians(1)*R
proj = lambda la, lo: ((lo-LON0)*KX, -(la-LAT0)*KZ)
CX0, CZ1 = proj(47.472, 18.925); CX1, CZ0 = proj(47.535, 19.088)      # the core, as BB in build_data.py
SIZE, PAD, CELL, SNAP = 2000., 250., 12.5, 50.      # SNAP: ground grid and ground picture both fit
CITY = (47.349, 18.925, 47.614, 19.335)      # box around Budapest
STEPS = ('build_data', 'traffic', 'monuments', 'shops', 'details')


def plan():
    """name -> (x0, z0, x1, z1): lines every SIZE metres outwards from the core; the core itself is left out"""
    def cuts(lo, hi, c0, c1):
        n = max(round((c1-c0)/SIZE), 1); out = [c0+SIZE*k for k in range(n)]+[c1]; k = 1
        while out[0] > lo: out.insert(0, c0-SIZE*k); k += 1
        k = 1
        while out[-1] < hi: out.append(c1+SIZE*k); k += 1
        return out, out.index(c0)
    xs, i0 = cuts(proj(0, CITY[1])[0], proj(0, CITY[3])[0], CX0, CX1); zs, j0 = cuts(proj(CITY[2], 0)[1], proj(CITY[0], 0)[1], CZ0, CZ1); edge = outline(); out = {}
    for j in range(len(zs)-1):
        for i in range(len(xs)-1):
            w = (xs[i], zs[j], xs[i+1], zs[j+1])
            if CX0-1 < (w[0]+w[2])/2 < CX1+1 and CZ0-1 < (w[1]+w[3])/2 < CZ1+1: continue
            if edge is None or edge.intersects(shapely.box(*w)): out[f'{i-i0:+d}{j-j0:+d}'] = w      # columns and rows counted from the core's north-west corner
    return out
def outline():      # the city boundary (relation 37244), once it has been fetched
    f = MAP/'city.json'
    if not f.exists(): return None
    from shapely.ops import polygonize, unary_union
    e = json.loads(f.read_text())['elements'][0]; return unary_union(list(polygonize(unary_union([shapely.LineString([proj(p['lat'], p['lon']) for p in m['geometry']]) for m in e['members'] if m.get('geometry') and m.get('role') == 'outer']))))


# ---------------------------------------------------------------- the map, read once and indexed
class Source:
    """every element with its box, so that a block can take its share without reading the files again"""
    FILES = dict(a=('a', 'ar', 'a2'), b=('b', 'br', 'b2'), r=('r', 'r2'), f=('f',), m=('m',), s=('s',), u=('u',), w=('w',), l=('l',), t=('t',), x=('x',), g=('g',), e=('e',), d12=('d12',))
    def __init__(s, src=MAP):
        s.src = Path(src); s.E = {}; s.B = {}
        for n, fs in s.FILES.items():
            seen = {}
            for f in fs:
                if n in ('w', 'l', 'x', 'g', 'e') and not s.E['u']: continue      # 'w' means something else in the core's old map
                if (f != n or n in ('u', 't', 'x', 'g', 'e')) and not (s.src/f'{f}.json').exists(): continue      # mapdata.py writes one file of each kind
                for e in json.loads((s.src/f'{f}.json').read_text())['elements']:
                    k = (e['type'], e['id'])
                    if k not in seen or ('members' in e and 'members' not in seen[k]): seen[k] = e if k not in seen or not seen[k].get('tags') or e.get('tags') else dict(e, tags=seen[k]['tags'])
            s.E[n] = list(seen.values()); s.B[n] = np.array([s.bounds(e) for e in s.E[n]]).reshape(-1, 4)
        s.full = bool(s.E['u'])      # the city's map, not the core's: with land use and estimated storeys
        if s.full:
            est, roof = (json.loads((s.src/f'{f}.json').read_text()) for f in ('levels', 'roofs'))
            for e in s.E['b']:
                k = e['type'][0]+str(e['id'])
                if k in est: e['tags']['est'] = est[k]
                if k in roof: e['tags']['est_flat'], e['tags']['est_gable'] = roof[k]      # chance in percent
    @staticmethod
    def bounds(e):
        g = [p for p in e.get('geometry') or [p for m in e.get('members', []) for p in (m.get('geometry') or [])] if p] or [e.get('center') or e]
        if 'lat' not in g[0]: return (math.nan,)*4
        la, lo = [p['lat'] for p in g], [p['lon'] for p in g]; return ((min(lo)-LON0)*KX, -(max(la)-LAT0)*KZ, (max(lo)-LON0)*KX, -(min(la)-LAT0)*KZ)
    def take(s, box, to):
        to.mkdir(parents=True, exist_ok=True); w = lambda n, e: (to/f'{n}.json').write_text(json.dumps(dict(elements=e), ensure_ascii=False)); ids = set()
        for n in s.FILES:
            if n == 'd12': e = [q for q in s.E[n] if (q['type'], q['id']) in ids]
            else: b = s.B[n]; e = [s.E[n][k] for k in np.flatnonzero((b[:, 2] > box[0]) & (b[:, 0] < box[2]) & (b[:, 3] > box[1]) & (b[:, 1] < box[3]))]
            if n == 'b': ids = {(q['type'], q['id']) for q in e}
            w(n, e)
            if n in ('a', 'b'): w(n+'r', [q for q in e if q['type'] == 'relation'])
        for n in ('a2', 'b2', 'r2'): w(n, [])


PIECES = DATA/'pieces'
def grown(box, heights=DATA/'city_height.npz'):      # the block with its surroundings, on the lines of the ground grid
    h = np.load(heights); gx, gz = float(h['x0']), float(h['z0']); lo = lambda v, g: g+math.floor((v-PAD-g)/SNAP)*SNAP; hi = lambda v, g: g+math.ceil((v+PAD-g)/SNAP)*SNAP
    return [lo(box[0], gx), lo(box[1], gz), hi(box[2], gx), hi(box[3], gz)]
class Pieces:
    """the map cut into the pieces of all blocks, kept in data/pieces: reading the whole map takes 4 GB of memory, so it is done in a process of its own and only when the map has changed"""
    def __init__(s):
        f = stamps.functions(str(TOOLS/'blocks.py')); P = plan(); key = stamps.md5(repr([[(p.name, (q := p.stat()).st_size, q.st_mtime_ns) for p in sorted(MAP.glob('*.json'))], sorted(m for (n, _), v in f.items() if n.split('.')[0] in ('Source', 'grown', '_cut') for m in v), PAD, SNAP, list(P.items()), LAT0, LON0]).encode())
        try: s.i = json.loads((PIECES/'index.json').read_text())
        except (OSError, ValueError): s.i = {}
        if s.i.get('key') != key: t = time.time(); subprocess.run([sys.executable, TOOLS/'blocks.py', '--cut', key], check=True); s.i = json.loads((PIECES/'index.json').read_text()); print(f'map cut into pieces in {time.time()-t:.1f} s', flush=True)
        s.full = s.i['full']; s.known = {}
    def take(s, box, to, name): shutil.copytree(PIECES/name, to)
    def ids(s, name):      # numbers of everything on the map of this block
        if name not in s.known: s.known[name] = set(np.load(PIECES/f'{name}.npy').tolist())
        return s.known[name]
def _cut(key):
    import re
    src = Source(); md = {}; PIECES.mkdir(exist_ok=True); (PIECES/'index.json').unlink(missing_ok=True)
    for n, w in plan().items():
        O = PIECES/n; shutil.rmtree(O, ignore_errors=True); src.take(grown(w), O); T = [(p.name, p.read_bytes()) for p in sorted(O.glob('*.json'))]; md[n] = stamps.md5(repr([(k, stamps.md5(b)) for k, b in T]).encode()); np.save(PIECES/f'{n}.npy', np.unique([int(i) for _, b in T for i in re.findall(rb'"id": (\d{5,})', b)]).astype(np.int64))
    (PIECES/'index.json').write_text(json.dumps(dict(key=key, full=src.full, md5=md)))


# ---------------------------------------------------------------- the cut at the edge
def clip(v, a, box):
    """triangles v (n, 3, 3) with corner values a (n, 3, k), cut at the four sides of box. Values are interpolated."""
    x, z = v[:, :, 0], v[:, :, 2]; out = (x.max(1) <= box[0]) | (x.min(1) >= box[2]) | (z.max(1) <= box[1]) | (z.min(1) >= box[3]); whole = (x.min(1) >= box[0]) & (x.max(1) <= box[2]) & (z.min(1) >= box[1]) & (z.max(1) <= box[3]); V, A = [], []
    for q, b in zip(v[~out & ~whole].astype(float), a[~out & ~whole].astype(float)):
        P = np.concatenate([q, b], 1)
        for ax, lim, sg in ((0, box[0], 1), (0, box[2], -1), (2, box[1], 1), (2, box[3], -1)):
            d = (P[:, ax]-lim)*sg; N = []
            for i in range(len(P)):
                j = (i+1) % len(P)
                if d[i] >= 0: N.append(P[i])
                if (d[i] > 0 > d[j]) or (d[i] < 0 < d[j]): t = d[i]/(d[i]-d[j]); c = P[i]+(P[j]-P[i])*t; c[ax] = lim; N.append(c)
            P = np.array(N)
            if len(P) < 3: break
        for k in range(1, len(P)-1): t = P[[0, k, k+1]]; V.append(t[:, :3]); A.append(t[:, 3:])
    if not V: return v[whole], a[whole]
    return np.concatenate([v[whole], np.array(V, v.dtype)]), np.concatenate([a[whole], np.array(A, float).astype(a.dtype)])
def cut_line(p, y, box):
    """pieces of a polyline inside box: [(points, heights, starts at the edge, ends at the edge)]"""
    out, cur = [], None
    for k in range(len(p)-1):
        a, b, ya, yb = np.array(p[k], float), np.array(p[k+1], float), y[k], y[k+1]; t0, t1 = 0., 1.; d = b-a; ok = True
        for ax, lo, hi in ((0, box[0], box[2]), (1, box[1], box[3])):
            if d[ax] == 0: ok &= lo <= a[ax] < hi; continue
            u, w = sorted(((lo-a[ax])/d[ax], (hi-a[ax])/d[ax])); t0, t1 = max(t0, u), min(t1, w)
        if not ok or t1-t0 < 1e-9:
            if cur: out.append((*cur, True)); cur = None
            continue
        at = lambda t: (tuple(a+d*t), ya+(yb-ya)*t)
        if cur is None: q, h = at(t0); cur = ([q], [h], t0 > 0 or k > 0)
        q, h = at(t1); cur[0].append(q); cur[1].append(h)
        if t1 < 1: out.append((*cur, True)); cur = None
    if cur: out.append((*cur, False))
    return out
def shrink(src, dst, a, band=16):
    """keep only the rows of a picture of lettering that the triangles use; returns a with moved UVs (pixels)"""
    from PIL import Image
    im = np.asarray(Image.open(src).convert('L')); used = np.zeros(im.shape[0]//band, bool)
    for lo, hi in np.unique(np.column_stack([np.floor((a[:, :, 1].min(1)-1)/band), np.floor((a[:, :, 1].max(1)+1)/band)]).astype(int), axis=0) if len(a) else []: used[max(lo, 0):hi+1] = True
    if not used.any(): used[0] = True
    to = (np.cumsum(used)-1)*band; Image.fromarray(im[np.repeat(used, band)]).save(dst); a = a.copy()
    if len(a): row = np.clip((a[:, :, 1]//band).astype(int), 0, len(used)-1); a[:, :, 1] += (to-np.arange(len(used))*band)[row]
    return a
def trim(W, OUT, box):
    """from the working folder W to OUT, only what lies in box; each building belongs to the block with its centre"""
    OUT.mkdir(parents=True, exist_ok=True); inside = lambda x, z: (x >= box[0]) & (x < box[2]) & (z >= box[1]) & (z < box[3]); J = lambda n: json.loads((W/f'{n}.json').read_text()); stats = {}
    dump = lambda n, o: (OUT/f'{n}.json').write_text(json.dumps(o, separators=(',', ':'), ensure_ascii=False)); F = lambda n, k: np.fromfile(W/f'{n}.bin', np.float32).reshape(-1, k)
    rec = J('buildings'); G = [shapely.make_valid(shapely.Polygon(np.reshape(b['r'][0], (-1, 2)))) for b in rec]; c = shapely.get_coordinates(shapely.centroid(np.array(G, object))).reshape(-1, 2) if G else np.zeros((0, 2)); own = inside(c[:, 0], c[:, 1]); rv = F('roof_v', 3); R_, keep, at = [], [], 0
    for b, o in zip(rec, own):
        if not o: continue
        r = rv[b['r0']:b['r0']+b['rn']]; b.pop('was', None); b['r0'] = at; at += len(r); R_.append(r); keep.append(b)
    dump('buildings', keep); (np.concatenate(R_) if R_ else np.zeros((0, 3), np.float32)).tofile(OUT/'roof_v.bin'); stats['buildings'] = len(keep)
    roads = []
    for r in J('roads'):
        P_ = np.reshape(r['p'], (-1, 2)); kept = {k: [w for _, w, _, _ in cut_line(P_, r[k], box)] for k in 'hab' if k in r}      # roadplan.py
        jd = [c[1] for c in cut_line(np.reshape(r['p'], (-1, 2)), r['jd'], box)] if 'jd' in r else []
        for p, y, s, e in cut_line(np.reshape(r['p'], (-1, 2)), r['y'], box): q = dict(r, p=[round(float(v), 2) for t in p for v in t], y=[round(float(v), 2) for v in y]); q.update(jd=[round(float(v), 1) for v in jd.pop(0)]) if 'jd' in r else None; q.update(cut=[int(s), int(e)]) if s or e else None; q.update({k: [round(float(v), 3) for v in w.pop(0)] for k, w in kept.items()}); [q.update({k: [None if c else v for v, c in zip(q[k], (s, e))]}) for k in ('nd', 'mt') if k in q]; roads.append(q)      # cut: goes on in the next block
    if (W/'rails.json').exists():
        rails = [dict(r, p=[round(float(v), 2) for t in p for v in t], y=[round(float(v), 2) for v in y], cut=[int(s), int(e)]) for r in J('rails') for p, y, s, e in cut_line(np.reshape(r['p'], (-1, 2)), r['y'], box)]; dump('rails', rails); stats['rails'] = len(rails)
    beds = [dict(r, p=[round(float(v), 2) for t in p for v in t], y=[round(float(v), 2) for v in y], cut=[int(s), int(e)]) for r in J('trambed') for p, y, s, e in cut_line(np.reshape(r['p'], (-1, 2)), r['y'], box)]; dump('trambed', beds)
    dump('roads', roads); stats['roads'] = len(roads)
    names = J('inst_kinds'); inst = F('inst', 8); roof = np.isin(inst[:, 0], [names.index(k) for k in flatroofs.ON_ROOF]); ok = inside(inst[:, 1], inst[:, 3])
    if roof.any() and G: j = np.flatnonzero(roof); a, k = shapely.STRtree(G).query(shapely.points(inst[j][:, [1, 3]].astype(float)), predicate='intersects'); owned = np.zeros(len(inst), bool); owned[j[a[own[k]]]] = True; hit = np.zeros(len(inst), bool); hit[j[a]] = True; ok = np.where(hit, owned, ok)      # what stands on a roof goes with its house
    inst[ok].tofile(OUT/'inst.bin'); dump('inst_kinds', names); stats['objects'] = int(ok.sum())
    for n, k, x in (('detail', 8, 1), ('trees', 4, 0), ('shrubs', 4, 0)): a = F(n, k); a = a[inside(a[:, x], a[:, x+2])]; a.tofile(OUT/f'{n}.bin'); stats[n] = len(a)
    dump('detail_kinds', J('detail_kinds')); dump('walks', [w for w in J('traffic')['walks'] if inside(*w['p'][len(w['p'])//6*3::2][:2])])
    w = F('wires', 8); w = w[inside((w[:, 0]+w[:, 3])/2, (w[:, 2]+w[:, 5])/2)]; w.tofile(OUT/'wires.bin'); stats['wires'] = len(w)
    for n in ('shop_spans', 'monument_spans', 'door_spans', 'passages'): shutil.copy(W/f'{n}.bin', OUT/f'{n}.bin')      # these find their wall themselves
    for n in ('props', 'solar', 'murals', 'crags', 'lakes', 'monuments', 'monfine', 'flyover', 'grounds', 'streams', 'subways', 'subrails', 'passages'):
        if (W/f'{n}.mesh').exists(): v, col = meshio.load_mesh(W, n); v, col = clip(v, col, box); meshio.save_mesh(OUT, n, v.reshape(-1, 3), col.reshape(-1, 4), ready=True, quiet=True); stats[n] = len(v)
    for n, cell in (('street', 500), ('fence', 500), ('plates', 500), ('names', 500), ('shops', 250)):
        v, a = meshio.load_pack(W, n); v, a = clip(v, a, box)
        if n in ('names', 'plates'): a = shrink(W/f'{n}.png', OUT/f'{n}.png', a)
        meshio.save_pack(OUT, n, v, a, cell); stats[n] = len(v)
    q = J('cuts'); v, _ = clip(np.array(q['tri'], np.float32).reshape(-1, 3, 3), np.zeros((len(q['tri'])//9, 3, 1), np.float32), box); dump('cuts', dict(q, tri=[round(float(t), 3) for t in v.ravel()])); stats['cut'] = len(v)
    (OUT/'turns.wkb').write_bytes(shapely.to_wkb(shapely.MultiPolygon([p for p in shapely.from_wkb((W/'turns.wkb').read_bytes()).geoms if inside(*p.representative_point().coords[0])])))
    shutil.copy(W/'ground.png', OUT/'ground.png'); shutil.copy(W/'height.bin', OUT/'height.bin')
    dump('passages', [q for q in J('passages') if inside(*q['p'][2:4])]); dump('lights', [l for l in J('lights') if inside(l[0], l[2])]); st = J('stairs'); dump('stairs', dict(ways=[q for q in st['ways'] if inside(*q['p'][:2])], lost=[e for e in st['lost'] if inside(*e[1])]))
    m = J('meta'); dump('meta', dict(x0=m['x0'], z0=m['z0'], x1=m['x1'], z1=m['z1'], cell=m['cell'], nx=m['nx'], nz=m['nz'], world=list(box))); return stats


def build(name, box, src, out=DATA/'blocks', keep=False, heights=DATA/'city_height.npz', areas=None):
    t0 = time.time(); W = Path(out)/f'.work_{name}'; shutil.rmtree(W, ignore_errors=True); O = W/'osm'; D = W/'data'; D.mkdir(parents=True)
    pad = grown(box, heights); own = isinstance(src, Pieces); src.take(pad, O, name) if own else src.take(pad, O); notes = [W/f'{s}.note' for s in STEPS]
    (O/'block.json').write_text(json.dumps(dict(name=name, areas=areas, landuse=src.full, id=(round(box[0]/10) % 5003)*10007+round(box[1]/10) % 5003, world=list(box), pad=pad, nx=round((pad[2]-pad[0])/CELL)+1, nz=round((pad[3]-pad[1])/CELL)+1, heights=str(heights), home=str(HOME)))); log = ''
    for s, note in zip(STEPS, notes):
        r = subprocess.run([sys.executable, TOOLS/'stamps.py', note, TOOLS/f'{s}.py', O, D]+([FONT] if s in STEPS[2:] else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')); log += f'== {s}\n{r.stdout}'
        if r.returncode: (Path(out)/f'{name}.log').write_text(log); return name, None, f'{s} failed: '+(r.stdout.strip().split('\n') or [''])[-1]
    (Path(out)/f'{name}.log').unlink(missing_ok=True); st = trim(D, Path(out)/name, box); (Path(out)/name/'log.txt').write_text(log); (Path(out)/name/'made.json').unlink(missing_ok=True)
    if own: stamps.write(name, Path(out)/name, notes, src.i['md5'][name], src.ids(name), t0, W)
    if not keep: shutil.rmtree(W)
    return name, time.time()-t0, st



def alive(pid):
    try: os.kill(pid, 0) if pid else None; return bool(pid)
    except OSError: return False
def version(): return subprocess.run([GODOT, '--version'], capture_output=True, text=True).stdout.strip().split('\n')[-1]
def report():
    """which blocks are out of date, and why"""
    src, F, R = Pieces(), stamps.Files(), {}; how = stamps.baking(version()); P = plan()
    for n in P: R.setdefault('build: '+w if (w := stamps.why(n, F, src.i['md5'][n], src.ids(n))) else 'scene: '+w if (w := stamps.unbaked(n, F, how)) else 'up to date', []).append(n)
    F.save(); [print(f'{len(v):4d}  {k}  {" ".join(v[:8])}{" ..." if len(v) > 8 else ""}') for k, v in sorted(R.items(), key=lambda q: -len(q[1]))]
def share(part, everything=False, names=()):
    """two lines for mini.sh: blocks to build here, blocks for the other Mac (part of the work, 0 to 1); weighed by the size of their piece of the map"""
    src, F = Pieces(), stamps.Files(); how = stamps.baking(version()); size = lambda n: sum(p.stat().st_size for p in (PIECES/n).glob('*.json'))+1.5e6
    L = sorted(names or (n for n in plan() if everything or stamps.why(n, F, src.i['md5'][n], src.ids(n)) or stamps.unbaked(n, F, how)), key=size, reverse=True); F.save(); here, there = [], []; a = b = 0
    for n in L:
        if b*(1-part) <= a*part and part > 0: there.append(n); b += size(n)
        else: here.append(n); a += size(n)
    print('here', *here); print('there', *there); print('all', *L)
def bake(name, src=DATA/'blocks', how=None):
    t0 = time.time(); to = ROOT/'city'/name; tmp = ROOT/'city'/f'_{name}'; shutil.rmtree(tmp, ignore_errors=True)
    try: r = subprocess.run([GODOT, '--headless', '--path', ROOT, '-s', 'scripts/budapest/bake_city.gd', '--', Path(src)/name, f'res://city/_{name}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', timeout=240); t = r.stdout
    except subprocess.TimeoutExpired: return name, None, 'bake did not finish in 240 s'
    (Path(src)/name/'bake.txt').write_text(t); wrong = [l for l in t.split('\n') if ('ERROR' in l or 'Failed' in l) and not any(k in l for k in ('leaked', 'never freed', 'still in use', 'exist at exit'))]
    if r.returncode or wrong or not (tmp/'region.res').exists() or not (tmp/'pics.res').exists() or not (tmp/'base.scn').exists(): shutil.rmtree(tmp, ignore_errors=True); return name, None, 'bake failed: '+(wrong or t.strip().split('\n')[-1:] or [''])[0]
    shutil.rmtree(to, ignore_errors=True); tmp.rename(to); stamps.baked(name, stamps.Files(), how or stamps.baking(version()), src); return name, time.time()-t0, f'{sum(f.stat().st_size for f in to.rglob("*") if f.is_file())/1e6:.1f} MB'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--list', action='store_true'); ap.add_argument('--jobs', type=int, default=5); ap.add_argument('--keep', action='store_true'); ap.add_argument('--bake', action='store_true'); ap.add_argument('--claim'); ap.add_argument('--later', type=int, default=0); ap.add_argument('--after', type=int, default=0); ap.add_argument('--no-build', action='store_true'); ap.add_argument('--all', action='store_true'); ap.add_argument('--why', action='store_true'); ap.add_argument('--cut'); ap.add_argument('--share', type=float); ap.add_argument('--no-join', action='store_true'); ap.add_argument('--accept', nargs='+'); ap.add_argument('--adopt', action='store_true'); ap.add_argument('--world', action='append'); ap.add_argument('--name', action='append'); ap.add_argument('--out', default=DATA/'blocks', type=Path); ap.add_argument('--heights', default=DATA/'city_height.npz', type=Path); a = ap.parse_args()
    if a.cut: _cut(a.cut); sys.exit()
    if a.why: report(); sys.exit()
    if a.adopt: print(stamps.adopt(stamps.Files(), Pieces(), stamps.baking(version())), 'blocks are the same as on the other Mac'); sys.exit()
    if a.accept: print(stamps.accept(a.accept, stamps.Files(), Pieces(), stamps.baking(version())), 'blocks accepted'); sys.exit()
    if a.share is not None: share(a.share, a.all, a.names); sys.exit()
    P = dict(zip(a.name, [tuple(map(float, w.split(','))) for w in a.world])) if a.world else plan()
    if a.list: [print(n, *(round(v) for v in w)) for n, w in P.items()]; sys.exit(f'{len(P)} blocks, {sum((w[2]-w[0])*(w[3]-w[1]) for w in P.values())/1e6:.0f} km2')
    todo = a.names or list(P); a.out.mkdir(parents=True, exist_ok=True); t0 = time.time(); bad = []
    if shutil.disk_usage(a.out).free < 4e9: sys.exit('less than 4 GB free on the disk, stopping')
    if not a.no_build: import ages, kerbs, roadplan; kerbs.fresh(); roadplan.fresh(); ages.fresh(); src = Source() if a.world else Pieces()
    F = stamps.Files(); some = not (a.names or a.world or a.all) and a.out == DATA/'blocks'; make = [] if a.no_build else [n for n in todo if stamps.why(n, F, src.i['md5'][n], src.ids(n))] if some else todo
    if some and not a.no_build: print(f'{len(make)} of {len(todo)} blocks are out of date', flush=True)
    how = stamps.baking(version()) if a.bake else None
    def take(n):      # --claim: a command that fails if the other Mac has this block already; no answer (255): build it anyway
        return not a.claim or subprocess.run([*shlex.split(a.claim), n], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode in (0, 255)
    with ThreadPoolExecutor(a.jobs) as ex, ThreadPoolExecutor(1) as oven:      # scenes are baked meanwhile, one at a time: they share the models in city/kit
        def baking(n):
            _, t, st = bake(n, a.out, how); bad.extend([n] if t is None else []); print(n, 'NOT BAKED' if t is None else f'baked in {t:.0f} s', st, flush=True)
        def work(n):
            if not take(n): return
            _, t, st = build(n, P[n], src, a.out, a.keep, a.heights); done.append(n); bad.extend([n] if t is None else []); print(n, 'FAILED' if t is None else f'{t:.0f} s', st, flush=True)
            if a.bake and t is not None: trays.append(oven.submit(baking, n))
        done, trays = [], []; rest = [n for n in todo if n not in set(make)]
        if a.bake:
            F = stamps.Files(); trays += [oven.submit(baking, n) for n in (rest if not some else [n for n in rest if stamps.unbaked(n, F, how)]) if not a.claim or take(n)]
        line = collections.deque(make)
        def worker(k):      # the last --later ones start when process --after has ended, the build of the core
            while k >= a.jobs-a.later and line and alive(a.after): time.sleep(2)
            while line:
                try: n = line.popleft()
                except IndexError: return
                work(n)
        list(ex.map(worker, range(a.jobs))); [f.result() for f in list(trays)]
    if a.bake:
        if (ROOT/'city'/'traffic.json').exists() and not a.no_join: subprocess.run([sys.executable, TOOLS/'citytraffic.py'], check=True); subprocess.run([sys.executable, TOOLS/'citylamps.py'], check=True)      # one network of cars and trams, all lamps in one file
    n = len(done) if a.claim else len(todo); print(f'{n-len(bad)} of {n} blocks in {time.time()-t0:.0f} s'); sys.exit(len(bad) > 0)
