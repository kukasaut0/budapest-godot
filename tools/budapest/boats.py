"""Two boat lanes down the whole main arm of the Danube -> boats.json {lane: points}, used by citytraffic.py.
  python boats.py [--test]      after bridges.py and the core's build; --test only measures the lanes in boats.json
Each lane is the cheapest way over a 10 m grid of the river: far from banks, bridge piers and moored ships. The second may not cross the first.
Traffic keeps to the right, so the western lane runs downstream. Invented: the lanes themselves; the real fairway is not used."""
import json, sys, time
from pathlib import Path
import numpy as np, shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
import blocks, cityground as cg, meshio
FILE, CELL = Path(__file__).with_name('boats.json'), 10.


def world():
    """main arm inside the built area, and everything a boat could hit"""
    A = [e for e in cg.elements('a') if e['type'] != 'node']; area = shapely.union_all([shapely.box(*b) for b in blocks.plan().values()]+[shapely.box(blocks.CX0, blocks.CZ0, blocks.CX1, blocks.CZ1)])
    river = shapely.union_all([cg.area(e) for e in A if e['tags'].get('natural') == 'water' and e['tags'].get('water') == 'river']).intersection(area.buffer(1)); river = max(shapely.get_parts(river), key=lambda p: p.area); piers = []
    for q in json.loads(Path(__file__).with_name('bridges.json').read_text()).values():
        a, b = np.array(q['a']), np.array(q['b']); d = (b-a)/q['L']; piers += [shapely.Point(a+d*s).buffer(3) for s in q['piers']+q['pylons']]
    v = meshio.load_tris(blocks.DATA, 'props'); v = v[v[:, :, 1].min(1) < 1].reshape(-1, 3)[:, [0, 2]]; v = np.unique(v.round(0), axis=0); piers += list(shapely.points(v[shapely.contains_xy(river.buffer(-14), v)]))
    ships = [g for g in (cg.area(e) for e in cg.elements('b') if e['type'] != 'node') if g is not None and not g.is_empty and g.intersects(river) and g.intersection(river).area > .5*g.area]; return river, [p for p in piers if p.intersects(river)], ships


def make():
    river, piers, ships = world(); x0, z0, x1, z1 = river.bounds; X, Z = np.arange(x0, x1, CELL), np.arange(z0, z1, CELL); gx, gz = np.meshgrid(X, Z); shapely.prepare(river); i, j = np.nonzero(shapely.contains_xy(river, gx, gz)); P = np.column_stack([X[j], Z[i]]); q = shapely.points(P)
    # the cut at the edge of the map is no bank
    rim = river.boundary.difference(shapely.box(x0+3, z0+3, x1-3, z1-3).boundary.buffer(4)); hard = shapely.STRtree([*shapely.get_parts(shapely.segmentize(rim, 50)), *piers, *ships]); parts = hard.geometries; near = hard.nearest(q); clear = shapely.distance(q, parts[near]); num = -np.ones(gx.shape, int); num[i, j] = np.arange(len(P)); print('cells', len(P), 'piers', len(piers), 'ships', len(ships))
    def way(cost, s, e):
        R, C, W = [], [], []
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (2, -1), (1, -2)):
            a, b = i+di, j+dj; ok = (a < len(Z)) & (b >= 0) & (b < len(X)); u = np.nonzero(ok)[0]; v = num[a[ok], b[ok]]; u, v = u[v >= 0], v[v >= 0]; w = (cost[u]+cost[v])/2*np.hypot(di, dj)*CELL; ok = np.isfinite(w); R.append(u[ok]); C.append(v[ok]); W.append(w[ok])
        g = coo_matrix((np.concatenate(W), (np.concatenate(R), np.concatenate(C))), (len(P), len(P))).tocsr(); d, pre = dijkstra(g, directed=False, indices=s, return_predecessors=True); assert np.isfinite(d[e]), 'no way down the river'
        k, out = e, [e]
        while k != s: k = pre[k]; out.append(k)
        return P[out[::-1]]
    def best(mask): k = np.nonzero(mask)[0]; return k[clear[k].argmax()]
    base = np.where(clear < 26, np.inf, 1+np.maximum(0, 75-clear)**2/60.); north, south = P[:, 1] < z0+15, P[:, 1] > z1-15; a, b = best(north), best(south & np.isfinite(base)); one = way(base, a, b); print('first lane from', P[a].round(), 'to', P[b].round())
    l = shapely.LineString(one); off = shapely.distance(q, l); cost = np.where(off < 20, np.inf, base+np.maximum(0, 60-off)**2/60.)
    side = lambda m: m & np.isfinite(cost); west = lambda k: P[:, 0] < P[k][0]; two = None
    for w in (west, lambda k: ~west(k)):      # whichever side of the first lane has room
        try: c = best(side(north & w(a))); d = best(side(south & w(b))); two = way(cost, c, d); break
        except (AssertionError, ValueError): continue
    assert two is not None, 'no room for a second lane'
    if w is west: one, two = two, one      # 'one' is now the western lane, downstream = southwards
    lanes = []
    for p in (one, two[::-1]):
        p = shapely.get_coordinates(shapely.segmentize(shapely.LineString(p), 15)); p = np.column_stack([gaussian_filter1d(p[:, k], 5, mode='nearest') for k in (0, 1)]); l = shapely.LineString(p); p = np.array([l.interpolate(s).coords[0] for s in np.arange(0, l.length, 25)]); lanes.append(p.round(1).tolist())
    FILE.write_text(json.dumps(lanes, separators=(',', ':'))); test((river, piers, ships))


def test(w=None):
    river, piers, ships = w or world(); L = [shapely.LineString(p) for p in json.loads(FILE.read_text())]
    for n, l in enumerate(L):
        p = np.array(l.coords); d = np.diff(p, axis=0); turn = np.abs(np.diff(np.unwrap(np.arctan2(d[:, 0], d[:, 1])))); print('downstream' if n == 0 else 'upstream  ', f'{l.length/1000:.1f} km, inside the river {l.intersection(river).length/l.length*100:.1f} %, nearest bank {l.distance(river.boundary.difference(shapely.box(*river.bounds).boundary.buffer(5))):.0f} m, pier {min(l.distance(q) for q in piers):.0f} m, ship {min(l.distance(q) for q in ships):.0f} m, sharpest turn {np.degrees(turn.max()):.0f} degrees in 25 m')
    print(f'lanes apart at least {L[0].distance(L[1]):.0f} m, crossing: {L[0].crosses(L[1])}')



def lanes():
    """in the form traffic.gd reads"""
    return [dict(p=[v for x, z in p for v in (x, 0, z)], l=round(shapely.LineString(p).length, 1)) for p in json.loads(FILE.read_text())]


if __name__ == '__main__': t = time.time(); test() if '--test' in sys.argv else make(); print(f'{time.time()-t:.0f} s')
