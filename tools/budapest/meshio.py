"""Compact files for finished geometry, read by bake_city.gd.
<name>.mesh: 'BPM1', length of the table (uint32), the table as json [[kx, kz, corners, indices, offset, packed bytes], ...], then one zlib block
per chunk: positions (3 float32), colours (4 float16), indices (int32). Equal corners are shared. Colours are linear and already in the 256 steps
Godot stores; the half step added keeps its rounding from slipping to the step below.
Files written by save_bytes: 'BPZ1', size (uint64), zlib data."""
import json, struct, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
# layer: (chunk size in metres, alpha). Alpha tells props.gdshader what it is: 1 bridge or ship, .185 passage through a house, .4 public building, .3 plain (no floodlight at night), .26 sign lit from inside, .22 glass front of a shop, .05 home. None: the colours are data
LAYERS = {'props': (500, 1.), 'solar': (500, .3), 'murals': (500, .05), 'crags': (500, .3), 'lakes': (500, 1.), 'monuments': (500, .4), 'flyover': (500, .3), 'monfine': (250, .4), 'grounds': (250, .3), 'streams': (500, .3), 'subways': (500, .12), 'passages': (250, .185), 'subrails': (500, .05), 'villas': (500, .05), 'villafine': (250, .05), 'outblock': (500, None), 'monuments_thin': (500, .4), 'villas_thin': (500, .05)}
FAR = ('props', 'monuments', 'villas'); SMALL = 1.5      # of these the pieces under 1.5 m go to <name>_small.mesh, drawn up to 800 m, and a coarse stand-in for farther away to <name>_coarse.mesh
for n_ in FAR: LAYERS[n_+'_small'] = LAYERS[n_+'_coarse'] = (250, LAYERS[n_][1])
THIN = .20      # monuments and villas: triangles thinner than this are saved apart as <name>_thin.mesh and drawn nearby only


def linear(c): return np.where(c < .04045, c/12.92, ((c+.055)/1.055)**2.4)
def _chunk(job):
    v, c = job; row = np.concatenate([np.ascontiguousarray(v).view(np.uint32), np.ascontiguousarray(c).view(np.uint32)], 1).astype(np.uint64); h = np.zeros(len(row), np.uint64)
    for k in range(4): h = (h ^ row[:, k])*np.uint64(0x9E3779B97F4A7C15); h ^= h >> np.uint64(29)
    _, first, inv = np.unique(h, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(order), np.int32); rank[order] = np.arange(len(order)); first = first[order]; inv = rank[inv.ravel()]
    if not np.array_equal(row[first][inv], row): raise ValueError('two corners with one key')
    blob = v[first].tobytes()+((c[first].astype(np.float32)+.5)/255).astype(np.float16).tobytes()+inv.astype(np.int32).tobytes(); return len(first), len(inv), zlib.compress(blob, 3)
def _bytes(c, alpha):
    c = np.asarray(c, np.float32).reshape(-1, 3).astype(float); c = c if alpha is None else linear(c)
    return np.clip(np.column_stack([c, np.full(len(c), 1. if alpha is None else alpha)]).astype(np.float32)*255., 0, 255).astype(np.uint8)
def coarse(v, c, cell=1.2):
    """for far away: the corners of one colour within a cell become one, triangles that shrink to nothing or repeat go"""
    p = v.reshape(-1, 3).astype(float); q = np.repeat((c[::3, :3] >> 5).astype(np.int64)@np.array([1, 8, 64]), 3); k = np.floor(p/cell).astype(np.int64); k -= k.min(0)
    _, inv, n = np.unique((k[:, 0] << 42) | (k[:, 1] << 30) | (k[:, 2] << 9) | q, return_inverse=True, return_counts=True); inv = inv.ravel(); m = np.column_stack([np.bincount(inv, p[:, a]) for a in range(3)])/n[:, None]
    t = inv.reshape(-1, 3); ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); t, col = t[ok], c[::3][ok]; first = np.unique(np.sort(t, 1), axis=0, return_index=True)[1]
    return m[t[first]].reshape(-1, 3).astype(np.float32), np.repeat(col[first], 3, 0)
def _small(OUT, name, v, c, quiet):
    """what is small or long and thin, in pieces of 250 m with their bounds, so that near and far version change places at the same distance; returns the rest"""
    t = v.reshape(-1, 3, 3).astype(float); e = np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1); tiny = e < SMALL; s = tiny | (np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) < THIN*e)
    key = np.floor(t[:, 0][:, [0, 2]]/LAYERS[name+'_small'][0]).astype(int); near, far = [], []
    if s.any():
        i = np.flatnonzero(s); order = i[np.lexsort(key[i].T[::-1])]
        for p in np.split(order, np.flatnonzero(np.any(np.diff(key[order], axis=0), 1))+1):
            q = t[p].reshape(-1, 3); at = (*map(int, key[p[0]]), *np.round([*(q.min(0)-.1), *(q.max(0)+.1)], 2).tolist()); r = (p[:, None]*3+np.arange(3)).ravel(); near.append((at, v[r], c[r])); p = p[tiny[p]]
            if len(p): r = (p[:, None]*3+np.arange(3)).ravel(); w, k = coarse(v[r], c[r]); len(w) and far.append((at, w, k))
    _write(OUT, name+'_small', near, quiet); _write(OUT, name+'_coarse', far, quiet); r = np.repeat(~s, 3); return v[r], c[r]
def _write(OUT, name, parts, quiet):
    """parts: [((chunk x, chunk z, *bounds), corners, colours)]"""
    table, off, blocks = [], 0, []
    with ThreadPoolExecutor(6) as ex:
        for (at, v, _), (nv, ni, z) in zip(parts, ex.map(_chunk, ((v, c) for _, v, c in parts))): table.append([*at[:2], nv, ni, off, len(z), *at[2:]]); off += len(z); blocks.append(z)
    t = json.dumps(table).encode()
    with open(Path(OUT)/f'{name}.mesh', 'wb') as f:
        f.write(b'BPM1'+struct.pack('<I', len(t))+t)
        for z in blocks: f.write(z)
    if not quiet: print(name, sum(r[3] for r in table)//3, 'tris', sum(r[2] for r in table), f'corners {off/1e6:.1f} MB')
def save_mesh(OUT, name, v, c, ready=False, quiet=False, marks=()):
    """v: corners of loose triangles; c: a colour (r, g, b) in screen values for each, or with ready the bytes from load_mesh"""
    cell, alpha = LAYERS[name]; v = np.asarray(v, np.float32).reshape(-1, 3); c = np.asarray(c, np.uint8).reshape(-1, 4) if ready else _bytes(c, alpha)
    for a, b, x in marks: c[a:b, 3] = int(x*255)      # stretches of corners with an alpha of their own
    if name+'_thin' in LAYERS:
        t = v.reshape(-1, 3, 3).astype(float); e = t-np.roll(t, 1, 1); thin = np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1) < THIN*np.linalg.norm(e, axis=2).max(1); q = np.repeat(thin, 3)
        save_mesh(OUT, name+'_thin', v[q], c[q], True, quiet); v, c = v[~q], c[~q]
    if name in FAR: v, c = _small(OUT, name, v, c, quiet)
    parts = []
    if len(v):
        key = np.floor(v[::3][:, [0, 2]].astype(float)/cell).astype(int); order = np.lexsort(key.T[::-1]); cut = np.flatnonzero(np.any(np.diff(key[order], axis=0), 1))+1; parts = [(tuple(map(int, key[p[0]])), v[s], c[s]) for p in np.split(order, cut) for s in [(p[:, None]*3+np.arange(3)).ravel()]]
    _write(OUT, name, parts, quiet)
def load_mesh(OUT, name):      # positions (triangles, 3, 3) and colour bytes (triangles, 3, 4); thin and small ones included
    b = (Path(OUT)/f'{name}.mesh').read_bytes(); n = struct.unpack_from('<I', b, 4)[0]; o = 8+n; V, C = [np.zeros((0, 3, 3), np.float32)], [np.zeros((0, 3, 4), np.uint8)]
    for _, _, nv, ni, at, z, *_ in json.loads(b[8:o]):
        r = zlib.decompress(b[o+at:o+at+z]); i = np.frombuffer(r, np.int32, ni, nv*20); V.append(np.frombuffer(r, np.float32, nv*3).reshape(-1, 3)[i].reshape(-1, 3, 3))
        C.append(np.floor(np.frombuffer(r, np.float16, nv*4, nv*12).astype(np.float32).reshape(-1, 4)*255).clip(0, 255).astype(np.uint8)[i].reshape(-1, 3, 4))
    for k in ('_thin', '_small'):
        if name+k in LAYERS and (Path(OUT)/f'{name}{k}.mesh').exists(): v, c = load_mesh(OUT, name+k); V.append(v); C.append(c)
    return np.concatenate(V), np.concatenate(C)
def load_tris(OUT, name): return load_mesh(OUT, name)[0]


def save_bytes(path, b): Path(path).write_bytes(b'BPZ1'+struct.pack('<Q', len(b))+zlib.compress(b, 3))
def load_bytes(path): b = Path(path).read_bytes(); return zlib.decompress(b[12:]) if b[:4] == b'BPZ1' else b


def load_pack(OUT, name):      # the indexed files of streets.pack and shops.py as loose triangles: positions (n, 3, 3), uv uv2 rgba (n, 3, 8)
    raw = load_bytes(Path(OUT)/f'{name}.bin'); V, A = [np.zeros((0, 3, 3), np.float32)], [np.zeros((0, 3, 8), np.float32)]
    for _, _, o, nv, ni in json.loads((Path(OUT)/f'{name}.json').read_text()):
        i = np.frombuffer(raw, np.int32, ni, o+nv*44); f = lambda k, at: np.frombuffer(raw, np.float32, nv*k, o+nv*at).reshape(-1, k); V.append(f(3, 0)[i].reshape(-1, 3, 3)); A.append(np.concatenate([f(2, 12), f(2, 20), f(4, 28)], 1)[i].reshape(-1, 3, 8))
    return np.concatenate(V), np.concatenate(A)
def save_pack(OUT, name, v, a, cell):
    v, a = np.asarray(v, np.float32).reshape(-1, 3), np.asarray(a, np.float32).reshape(-1, 8); out, idx, off = [], [], 0
    if len(v):
        key = np.floor(v.reshape(-1, 3, 3).mean(1)[:, [0, 2]]/cell).astype(int); order = np.lexsort(key.T[::-1])
        for part in np.split(order, np.flatnonzero(np.any(np.diff(key[order], axis=0), 1))+1):
            sel = (part[:, None]*3+np.arange(3)).ravel(); u, inv = np.unique(np.concatenate([v[sel], a[sel]], 1), axis=0, return_inverse=True)
            for q in (u[:, :3], u[:, 3:5], u[:, 5:7], u[:, 7:]): out.append(np.ascontiguousarray(q, np.float32).tobytes())
            out.append(inv.ravel().astype(np.int32).tobytes()); idx.append([*map(int, key[part[0]]), off, len(u), len(sel)]); off += len(u)*44+len(sel)*4
    save_bytes(Path(OUT)/f'{name}.bin', b''.join(out)); (Path(OUT)/f'{name}.json').write_text(json.dumps(idx))


def triangles(p):
    """corners of the triangles that fill a polygon; one with nearly equal points, which GEOS gives up on, is first laid on a grid of 1 mm, then 1 cm"""
    import shapely
    for grid in (0, .001, .01):
        try: return [t.exterior.coords[:3] for q in ([p] if not grid else shapely.get_parts(shapely.set_precision(p, grid))) if q.geom_type == 'Polygon' and not q.is_empty for t in shapely.constrained_delaunay_triangles(q).geoms]
        except shapely.errors.GEOSException as e: print('triangles: grid', grid, 'at', [round(v) for v in p.bounds[:2]], str(e)[:60])
    return []
