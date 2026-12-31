"""Builds three rectangles inside the finished core with blocks.py and compares them with the core: same buildings with the same heights,
same pavement, and streets that meet at the seam. About 15 s:  python tools/budapest/test_blocks.py"""
import json, re, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.argv = sys.argv[:1]; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, shapely
import blocks, flatroofs, meshio
from passages import byhand
D = blocks.DATA; T = Path(tempfile.mkdtemp()); BOX = dict(A=(0, -1000, 1000, 0), B=(1000, -1000, 2000, 0), C=(-1000, 900, 0, 1900)); bad = []
HAND = byhand()
def fail(t): bad.append(t); print('  WRONG:', t)
m = json.loads((D/'meta.json').read_text()); np.savez(T/'h.npz', h=np.fromfile(D/'height.bin', np.float32).reshape(m['nz'], m['nx']), x0=m['x0'], z0=m['z0']); src = blocks.Source(blocks.HOME)      # the very map the core was built from
with ThreadPoolExecutor(3) as ex:
    for n, t, st in ex.map(lambda n: blocks.build(n, BOX[n], src, T, heights=T/'h.npz', areas=str(blocks.MAP)), BOX): print(n, f'{t:.0f} s' if t else st)
def key(b): c = shapely.make_valid(shapely.Polygon(np.reshape(b['r'][0], (-1, 2)))).centroid; return b['id'], round(c.x, 1), round(c.y, 1)
def same(a, b):
    """galleries: the same floors, railings and walls, whatever the order in which they are listed"""
    if not a or not b: return a == b
    area = lambda q: float(shapely.area(shapely.polygons(np.reshape(q, (-1, 3, 2)))).sum()); long = lambda q: float(np.hypot(*(np.reshape(q, (-1, 2, 2))[:, 1]-np.reshape(q, (-1, 2, 2))[:, 0]).T).sum())
    return sorted(a[3]) == sorted(b[3]) and abs(area(a[0])-area(b[0])) < .05 and all(abs(long(a[k])-long(b[k])) < .1 for k in (1, 2)) and all(abs(np.reshape(a[1], (-1, 2)).min(0)-np.reshape(b[1], (-1, 2)).min(0)) < .03)
size = lambda v: float(np.linalg.norm(np.cross((v[:, 1]-v[:, 0]).astype(float), (v[:, 2]-v[:, 0]).astype(float)), axis=1).sum()/2)
SEEN = json.loads(flatroofs.SEEN.read_text()) if flatroofs.SEEN.exists() else {}      # other flat roofs take over a neighbour's colour, and a block has fewer neighbours
core = {key(b): b for b in json.loads((D/'buildings.json').read_text())}
byhand = shapely.union_all([shapely.make_valid(shapely.Polygon(np.reshape(b['r'][0], (-1, 2)))) for k, b in core.items() if k[0] in HAND]).buffer(3.)
SPLIT = {386319234, 19893, 259000755, 21078808, 259518694, 4514296, 26829510, 25228492, 25223010, 25225151, 9421714, 250256587, 1554003553}; near = shapely.union_all([shapely.make_valid(shapely.Polygon(np.reshape(b['r'][0], (-1, 2)))) for k, b in core.items() if k[0] in SPLIT]).buffer(1.)      # pest.py cuts these in pieces, in the core only; a house that touches them has other walls
MODELS = {12944, 25291053}      # houses of landmarks.py alone (the Anker and Mai Manó houses): not in the core's list, so the block builds the plain one
extra = [b for n in BOX for b in json.loads((T/n/'buildings.json').read_text()) if b['id'] in MODELS]
byhand = shapely.union_all([byhand]+[shapely.make_valid(shapely.Polygon(np.reshape(b['r'][0], (-1, 2)))).buffer(3.) for b in extra])
def rest(v): c = v.mean(1); return v[~shapely.contains_xy(byhand, c[:, 0], c[:, 2])]      # shopfronts away from the hand-made houses
for n, x in BOX.items():
    R = {key(b): b for b in json.loads((T/n/'buildings.json').read_text())}; want = {k for k in core if x[0] <= k[1] < x[2] and x[1] <= k[2] < x[3] and k[0] not in SPLIT|MODELS}; R = {k: b for k, b in R.items() if k[0] not in SPLIT|MODELS}
    if set(R) != want: fail(f'{n}: {len(want-set(R))} buildings lost, {len(set(R)-want)} too many')
    d = [k[0] for k in R if k in core and k[0] not in HAND and any(R[k][f] != core[k].get(f) and not (f in 'yh' and abs(R[k][f]-core[k][f]) < .021) and not (f == 'gl' and same(R[k][f], core[k].get(f))) for f in R[k] if f != 'r0' and not (f in ('rs', 'rk') and str(k[0]) not in SEEN))]      # heights may be rounded differently
    d = [k[0] for k in R if k[0] in d and not near.intersects(shapely.make_valid(shapely.Polygon(np.reshape(R[k]['r'][0], (-1, 2)))))]
    if d: fail(f'{n}: buildings differ {d[:5]}')
    for q in ('street', 'fence', 'plates', 'shops'):
        a, b = size(blocks.clip(*meshio.load_pack(D, q), x)[0]), size(meshio.load_pack(T/n, q)[0]); print(f'{n} {q:8}{a:9.0f} m2 in the core{b:9.0f} in the block')
        if q == 'shops': a, b = size(rest(blocks.clip(*meshio.load_pack(D, q), x)[0])), size(rest(meshio.load_pack(T/n, q)[0])); print(f'{n} shops away from hand-made houses {a:.0f} and {b:.0f} m2')
        if abs(a-b) > (.05 if q == 'fence' else .003)*a+1: fail(f'{n}: {q} differs')      # the old map of the core knows no gates and fewer fences, and each front has its own kind
def ends(n): return [(*(r['p'][:2] if s == 0 else r['p'][-2:]), r['y'][-s]) for r in json.loads((T/n/'roads.json').read_text()) for s in (0, 1) if 'cut' in r and abs((r['p'][0] if s == 0 else r['p'][-2])-1000) < .02]
a, b = np.array(ends('A')), np.array(ends('B')); gap = np.abs(a[:, None]-b[None]).sum(2); print(f'{len(a)} and {len(b)} streets at the seam, largest gap {max(gap.min(0).max(), gap.min(1).max()):.3f} m')
if gap.min(0).max() > .05 or gap.min(1).max() > .05: fail('streets do not meet')
shutil.rmtree(T); print('blocks agree with the core' if not bad else f'{len(bad)} problems'); sys.exit(bool(bad))
