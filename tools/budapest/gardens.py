"""usage (alone): gardens.py <osm_dir> <out_dir>   reuses streets_cache.pkl from the last full build.
Shrubs that OSM does not map -> shrubs.bin. Measured: thickets of 2 m and more that stand clear of trees (bushes.py). Guessed: hedges and low bushes round detached houses, undergrowth in woods;
clumps in parks only where nothing has been measured."""
import pickle, sys, time
from pathlib import Path
import numpy as np, shapely
from PIL import Image
from shapely.geometry import LineString
from shapely.strtree import STRtree
from region import seed
import bushes


def build(g):
    rng = np.random.default_rng(seed(23)); OUT = g['OUT']; G = g['G']; h = np.asarray(g['hgt'], float).reshape(g['NZ'], g['NX']); x0, z0, C = g['x0'], g['z0'], g['CELL']
    im = np.asarray(Image.open(OUT/'ground.png').convert('RGBA')).astype(int); ih, iw = im.shape[:2]; W, H = g['x1']-x0, g['z1']-z0
    def ground(p):
        u = np.clip((p[:, 0]-x0)/C, 0, g['NX']-1.001); v = np.clip((p[:, 1]-z0)/C, 0, g['NZ']-1.001); i = u.astype(int); j = v.astype(int); u = u-i; v = v-j
        a, b, c, d = h[j, i], h[j, i+1], h[j+1, i], h[j+1, i+1]; return np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, d+(c-d)*(1-u)+(b-d)*(1-v))
    def colour(p): return im[np.clip(((p[:, 1]-z0)/H*ih).astype(int), 0, ih-1), np.clip(((p[:, 0]-x0)/W*iw).astype(int), 0, iw-1)]
    out = []; seen = bushes.near((x0, z0, g['x1'], g['z1']))      # x, z, height
    # hedges follow a garden outline round small detached houses, with one gap for the gate
    area = shapely.area(np.array(G, object)); cen = shapely.get_coordinates(shapely.centroid(np.array(G, object))); hill = g['LAND'].is_low(cen) if g.get('LAND') else (ground(cen) > 30) | (g['YARD'].is_low(cen) & g['YARD'].is_low(cen, g['YARD'].zone) if g['YARD'] else False)
    for k in np.flatnonzero((area > 50) & (area < 420) & hill & (rng.random(len(area)) < .6)):
        ring = shapely.simplify(G[k], 1.0).buffer(rng.uniform(4.5, 8.5), quad_segs=1, join_style='mitre').exterior; L = ring.length; a = rng.uniform(0, L); part = rng.uniform(.2, .55)*L; hedge = rng.random() < .4
        d = np.arange(0, part, 1.15 if hedge else 4.2); q = shapely.get_coordinates(shapely.line_interpolate_point(ring, (a+d) % L))
        if len(seen) and not hedge: q = q[::2]      # what is taller has been measured
        out.append(np.column_stack([q+rng.normal(0, .08 if hedge else .9, q.shape), rng.uniform(.78, .92, len(q)) if hedge else rng.uniform(.35, .75, len(q)) if len(seen) else rng.uniform(.6, 1.3, len(q))]))
    houses = sum(map(len, out))
    n = int(W*H/55); p = np.column_stack([x0+rng.random(n)*W, z0+rng.random(n)*H]); c = colour(p)
    wood = (np.abs(c[:, :3]-(78, 104, 54)).sum(1) < 14) & (rng.random(n) < .40); park = (np.abs(c[:, :3]-(104, 132, 70)).sum(1) < 14) & (rng.random(n) < .06)
    if len(seen):
        park[:] = False; m = np.column_stack([seen[:, :2]+rng.normal(0, .25, (len(seen), 2)), np.clip(seen[:, 2]/1.7, .5, 1.3)*rng.uniform(.85, 1.15, len(seen))])
        if g.get('LAND') and not g['LAND'].field.is_empty: m = m[~shapely.contains_xy(g['LAND'].field, m[:, :2])]      # maize is no thicket
        out.append(m)
    if g.get('LAND') and not g['LAND'].field.is_empty: park &= ~shapely.contains_xy(g['LAND'].field, p)      # the grass of an aerodrome is mown
    out.append(np.column_stack([p[wood], rng.uniform(.6, 1.35, wood.sum())]))
    for s in p[park]: m = rng.integers(3, 8); out.append(np.column_stack([s+rng.normal(0, 1.5, (m, 2)), rng.uniform(.6, 1.25, m)]))
    T = np.concatenate(out); pt = shapely.points(T[:, :2]); ok = shapely.contains(g['WORLD'], pt) & ~shapely.dwithin(g['river'], pt, 3); c = colour(T); ok &= (c[:, 3] > 250) & (np.abs(c[:, :3]-(126, 121, 112)).sum(1) > 20)
    ok[STRtree(G).query(pt, predicate='dwithin', distance=1.3)[0]] = False
    R = [LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+2.4, quad_segs=2) for r in g['roads']]; ok[STRtree(R).query(pt, predicate='within')[0]] = False
    if g.get('WAYS'): ok &= ~g['WAYS'].on(T) & ~g['RAILS'].on(T)
    T = T[ok]; import smallways; M = np.array([g['proj'](e['lat'], e['lon']) for e in smallways.extra(g, 'g') if e['type'] == 'node' and e['tags'].get('natural') == 'shrub']).reshape(-1, 2)      # bushes mapped one by one
    M = M[shapely.contains_xy(g['WORLD'], M[:, 0], M[:, 1])]; free = np.ones(len(M), bool); free[STRtree(G).query(shapely.points(M), predicate='dwithin', distance=.5)[0]] = False; free[STRtree(R).query(shapely.points(M), predicate='within')[0]] = False; free &= ~(g['WAYS'].on(M) | g['RAILS'].on(M)) if g.get('WAYS') and len(M) else True; M = M[free]; M = M[~(shapely.dwithin(shapely.points(M)[:, None], shapely.points(T[:, :2])[None], 1.1).any(1) if len(M)*len(T) < 4e7 else np.zeros(len(M), bool))] if len(M) else M; T = np.vstack([T, np.column_stack([M, np.full(len(M), 1.)])]); print('mapped bushes', len(M))
    import streets, galleries
    if streets.BUSHES or galleries.BUSHES: B = np.array(streets.BUSHES+galleries.BUSHES); T = np.vstack([T, B[shapely.contains_xy(g['WORLD'], B[:, 0], B[:, 1])]])      # on the grass strip beside the street
    for k in ('TRENCH_OPEN', 'NOTREES'):
        if g.get(k) is not None: shapely.prepare(g[k]); T = T[~shapely.intersects_xy(g[k], T[:, 0], T[:, 1])]
    np.column_stack([T[:, 0], ground(T)-.05, T[:, 1], T[:, 2]]).astype(np.float32).tofile(OUT/'shrubs.bin'); print('shrubs', len(T), 'tried round houses', houses, 'measured', len(seen))


if __name__ == '__main__':
    t0 = time.time(); g = pickle.load(open(Path(sys.argv[1])/'streets_cache.pkl', 'rb')); g.update(OUT=Path(sys.argv[2])); build(g); print(round(time.time()-t0), 's')
