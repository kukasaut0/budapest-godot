"""Puts house fronts modelled in Blender straight into the finished city, without a build: about a minute and a half for any number of them.
  python tools/budapest/front.py ybl bmc ...     these models (again, if they were in it before)
  python tools/budapest/front.py --all           all in fronts/
  --no-bake      only the data; the scene stays as it is
fronts/<id>.json: {"model": "ybl", "edges": [4, 2]}, the edges of the house's outer ring that the model stands before; "h": the real height of its walls, if the map is wrong. monuments.py reads the same files in a full build.
What is changed in data/ or data/blocks/<name>/: these walls become blank (buildings.json), what stood before them (monuments, monfine, shops, names) goes, the model comes in.
Not redone: door numbers, signs and trees near the wall; the next full build does those."""
import json, re, subprocess, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import meshio, flatroofs, shapely
TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent.parent; DATA = ROOT/'data'


def ground(D, m, x, z):
    h = np.fromfile(D/'height.bin', np.float32).reshape(m['nz'], m['nx']); u, w = (x-m['x0'])/m['cell'], (z-m['z0'])/m['cell']; i, j = int(u), int(w); u -= i; w -= j; raw = meshio.load_bytes(D/'street.bin')
    for _, _, o, nv, ni in json.loads((D/'street.json').read_text()):      # on the paving as built, like level() in citymap.py
        p = np.frombuffer(raw, np.float32, nv*3, o).reshape(-1, 3); k = np.frombuffer(raw, np.float32, nv*2, o+nv*20).reshape(-1, 2)[:, 1]; t = np.frombuffer(raw, np.int32, ni, o+nv*44).reshape(-1, 3); q = p[t[k[t[:, 0]] == 3]].astype(float)-(x, 0, z)
        n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); r = np.roll(q, -1, 1); side = q[:, :, 0]*r[:, :, 2]-q[:, :, 2]*r[:, :, 0]; hit = np.flatnonzero((np.all(side >= 0, 1) | np.all(side <= 0, 1)) & (abs(n[:, 1]) > 1e-6))
        if len(hit): a, n = q[hit[0], 0], n[hit[0]]; return float(a[1]+(a[0]*n[0]+a[2]*n[2])/n[1])
    return float((h[j, i]*(1-u)+h[j, i+1]*u)*(1-w)+(h[j+1, i]*(1-u)+h[j+1, i+1]*u)*w)+.1
def before(t, walls):
    """which triangles (n, 3, 3) stand before one of the walls"""
    c = t.mean(1)[:, [0, 2]].astype(float); hit = np.zeros(len(c), bool)
    for a, d, o, L, low in walls: u, e = (c-a)@d, (c-a)@o; hit |= (u > -.3) & (u < L+.3) & (e > low) & (e < 2.1)
    return hit
def flags(v, c, walls):
    """the generated flags hang out further than before() looks: they go by their colours, up to 2.75 m"""
    F = np.array([(.70, .10, .12), (.92, .92, .90), (.12, .40, .22), (.08, .18, .50), (.80, .62, .25), (.72, .56, .20)]); F = np.where(F > .04045, ((F+.055)/1.055)**2.4, F/12.92)
    t = v.reshape(-1, 3, 3); m = t.mean(1)[:, [0, 2]].astype(float); col = c.reshape(-1, 3, 4)[:, 0, :3].astype(float); col = col/255 if c.dtype == np.uint8 else col; near = np.zeros(len(t), bool)
    for a, d, o, L, _ in walls: u, e = (m-a)@d, (m-a)@o; near |= (u > -.5) & (u < L+.5) & (e >= 2.1) & (e < 2.75)
    lin = np.abs(col[:, None]-F[None]).max(2).min(1) < .03; white = np.abs(col[:, None]-np.array([(.92, .92, .90)])[None]).max(2).min(1) < .03
    return near & (lin | white)
def patch(D, jobs):
    """jobs: [(id, model, edges, height or None)], all of the piece of the city whose files are in D"""
    m = json.loads((D/'meta.json').read_text()); rec = json.loads((D/'buildings.json').read_text()); walls, V, C = [], [], []
    for id_, model, edges, high in jobs:
        b = max((b for b in rec if b['id'] == id_), key=lambda b: b['a']); P = np.reshape(b['r'][0], (-1, 2)).astype(float); s = np.sign(np.dot(P[:, 0], np.roll(P[:, 1], -1))-np.dot(P[:, 1], np.roll(P[:, 0], -1)))
        if high and abs(high-b['h']) > .01:      # what stands on the roof goes up or down with it
            i = np.fromfile(D/'inst.bin', np.float32).reshape(-1, 8); names = json.loads((D/'inst_kinds.json').read_text()); on = np.isin(i[:, 0], [names.index(k) for k in flatroofs.ON_ROOF if k in names]) & shapely.contains_xy(shapely.Polygon(P), i[:, 1].astype(float), i[:, 3].astype(float)); i[on, 2] += high-b['h']; i.tofile(D/'inst.bin'); print(f"{id_}: walls {b['h']} -> {high} m, {on.sum()} things on the roof moved"); b['h'] = high
        for k in edges: a, q = P[k], P[(k+1) % len(P)]; L = np.hypot(*(q-a)); d = (q-a)/L; walls.append((a, d, np.array((d[1], -d[0]))*s, L, -.65 if b['e'][0][k] == 2 else .015)); b['e'][0][k] = 2      # blank already: a front was here, take its recesses too
        q = np.load(TOOLS/f'models/{model}.npz'); v = q['v'].astype(np.float32).copy(); v[:, 1] += ground(D, m, float(v[:, 0].mean()), float(v[:, 2].mean())); V.append(v[q['f']].reshape(-1, 3)); C.append(np.repeat(q['c'], 3, 0)/255)
    for n in ('monuments', 'monfine'):
        v, c = meshio.load_mesh(D, n); go = before(v, walls) | flags(v, c, walls); v, c = v[~go].reshape(-1, 3), c[~go].reshape(-1, 4); print(f'{D.name}: {n} {go.sum()} triangles away')
        if n == 'monuments': v = np.concatenate([v, *V]); c = np.concatenate([c, meshio._bytes(np.concatenate(C), meshio.LAYERS[n][1])])
        meshio.save_mesh(D, n, v, c, ready=True, quiet=True)
    for n, cell in (('shops', 250), ('names', 500)):
        v, a = meshio.load_pack(D, n); go = before(v, walls); print(f'{D.name}: {n} {go.sum()} away')
        if go.any(): meshio.save_pack(D, n, v[~go], a[~go], cell)
    (D/'buildings.json').write_text(json.dumps(rec)); print(f'{D.name}: {sum(len(v) for v in V)//3} triangles in')
def bake(D):
    if D != DATA: import blocks; r = blocks.bake(D.name); print('scene', *r); return r[1] is not None
    import build; r = subprocess.run([str(c) for c in build.STEPS['bake'][0]], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); (DATA/'.log_bake.txt').write_text(r.stdout); ok = not r.returncode and 'SCRIPT ERROR' not in r.stdout and 'saved err=0' in r.stdout; print('scene core', 'done' if ok else 'FAILED\n'+r.stdout[-1500:]); return ok


if __name__ == '__main__':
    t0 = time.time(); names = [a for a in sys.argv[1:] if a[0] != '-']; F = {int(p.stem): json.loads(p.read_text()) for p in (TOOLS/'fronts').glob('*.json')}
    want = {i: f for i, f in F.items() if '--all' in sys.argv or f['model'] in names}; lost = set(names)-{f['model'] for f in want.values()}
    if lost or not want: sys.exit(f'no file in fronts/ for: {", ".join(lost) or "(nothing asked)"}')
    where = {}
    for D in (DATA, *sorted(p.parent for p in (DATA/'blocks').glob('*/buildings.json'))):
        text = (D/'buildings.json').read_text()
        for i in [i for i in want if i not in {j for q in where.values() for j, *_ in q} and re.search(rf'"id": ?{i}\b', text)]: where.setdefault(D, []).append((i, want[i]['model'], want[i]['edges'], want[i].get('h')))
        if sum(map(len, where.values())) == len(want): break
    else: sys.exit(f'not in the city: {set(want)-{j for q in where.values() for j, *_ in q}}')
    for D, jobs in where.items(): patch(D, jobs)
    print(f'data done after {time.time()-t0:.0f} s', flush=True); ok = '--no-bake' in sys.argv or all([bake(D) for D in where]); print(f'all after {time.time()-t0:.0f} s'); sys.exit(not ok)
