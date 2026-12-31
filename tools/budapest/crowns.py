"""Every tree of the city from measured crown heights: python crowns.py <folder of the GeoTIFF files>  -> ../budapest_source/city/crowns.npy: x, z, height, radius of the crown.
Source: Meta and World Resources Institute, High Resolution Canopy Height Maps, version 2 (2026), CC BY 4.0; whole metres in steps of 0.8 m on the ground.
A tree is a highest point of the smoothed heights; the taller, the farther its neighbours must be. Its crown is what lies nearer to it than to any other tree.
plant() puts them into a block: a trunk under a crown that hangs over a street, path or house is moved to the nearest free ground."""
import math, sys
from pathlib import Path
import numpy as np
import clip
HERE = Path(__file__).resolve().parent; FILE = HERE.parent.parent.parent/'budapest_source'/'city'/'crowns.npy'
R, PX, STEP, KM, EDGE = 6378137., 1.1943285669558676, .8, 1000., 16.


class Sheet:
    """one file, read square by square"""
    def __init__(s, f):
        import tifffile
        s.f = tifffile.TiffFile(f); s.p = s.f.pages[0]; s.tx, s.ty = s.f.geotiff_metadata['ModelTiepoint'][3:5]; s.n = s.p.shape[0]; s.memo = {}
    def square(s, i, j):
        if (i, j) not in s.memo:
            k = i*(s.n//512)+j; n = s.p.databytecounts[k]
            if n: s.f.filehandle.seek(s.p.dataoffsets[k]); t = np.asarray(s.p.decode(s.f.filehandle.read(n), k)[0]).reshape(512, 512)
            else: t = np.zeros((512, 512), np.uint8)
            if len(s.memo) > 40: s.memo.pop(next(iter(s.memo)))
            s.memo[i, j] = t
        return s.memo[i, j]
    def read(s, mx, my, out):
        c = np.floor((mx-s.tx)/PX).astype(int); r = np.floor((s.ty-my)/PX).astype(int); ci, ri = np.flatnonzero((c >= 0) & (c < s.n)), np.flatnonzero((r >= 0) & (r < s.n))
        if not len(ci) or not len(ri): return
        for i in np.unique(r[ri]//512):
            a = ri[r[ri]//512 == i]
            for j in np.unique(c[ci]//512): b = ci[c[ci]//512 == j]; out[np.ix_(a, b)] = s.square(i, j)[np.ix_(r[a]-i*512, c[b]-j*512)]


def window(S, x0, z0, x1, z1):
    import blocks
    X = np.arange(x0+STEP/2, x1, STEP); Z = np.arange(z0+STEP/2, z1, STEP); mx = np.radians(blocks.LON0+X/blocks.KX)*R; my = np.log(np.tan(np.pi/4+np.radians(blocks.LAT0-Z/blocks.KZ)/2))*R
    H = np.zeros((len(Z), len(X)), np.uint8)
    for s in S: s.read(mx, my, H)
    return X, Z, H


def find(X, Z, H):
    from scipy import ndimage as nd; from scipy.spatial import cKDTree
    if H.max() < 3: return np.zeros((0, 4), np.float32)
    h = nd.gaussian_filter(H.astype(np.float32), 1.15); top = np.zeros(H.shape, bool)
    for lo, hi, r in ((2.2, 6, 1.9), (6, 10, 2.5), (10, 15, 3.1), (15, 99, 3.8)):      # height of the tree, metres to a higher neighbour
        k = int(round(r/STEP)); y, x = np.ogrid[-k:k+1, -k:k+1]; m = nd.maximum_filter(h, footprint=x*x+y*y <= (r/STEP)**2+.1); top |= (h >= m) & (h >= lo) & (h < hi)
    lab, n = nd.label(top); c = np.array(nd.center_of_mass(top, lab, np.arange(1, n+1))).reshape(-1, 2)      # a flat top is one tree
    if not n: return np.zeros((0, 4), np.float32)
    green = H >= 3; edge = nd.distance_transform_edt(green)*STEP; need = np.clip(.40*H+3., 5., 8.)      # hedgerows and avenues of even height have no tops: fill what is left bare
    for _ in range(2):
        m = np.ones(H.shape, bool); m[tuple(np.round(c).astype(int).T)] = False; d = nd.distance_transform_edt(m)*STEP; bare = green & (d > need) & (edge > 1.)
        if not bare.any(): break
        v = np.where(bare, np.minimum(d, 2*edge+1), 0); more, k = nd.label(bare & (v >= nd.maximum_filter(v, 15)))
        c = np.concatenate([c, np.array(nd.center_of_mass(more > 0, more, np.arange(1, k+1))).reshape(-1, 2)])
    q = np.argwhere(H >= 2)
    for last in (0, 0, 1):      # a point too slim for its height is the edge of a neighbour: it goes, and its ground falls to the others
        n = len(c); ij = np.round(c).astype(int); tall = nd.maximum_filter(H, 3)[ij[:, 0], ij[:, 1]].astype(np.float32); d, i = cKDTree(c).query(q, distance_upper_bound=8/STEP); ok = i < n; a, i = q[ok], i[ok]
        ok = H[a[:, 0], a[:, 1]] > .35*tall[i]; area = np.bincount(i[ok], minlength=n)*STEP**2; rad = np.sqrt(area/np.pi); good = (tall >= 3) & (rad >= np.minimum(.13*tall+.55, 3.))
        if not last:
            pair = cKDTree(c*STEP).query_pairs(8.5, output_type='ndarray'); pair = np.concatenate([pair, pair[:, ::-1]]); far = np.hypot(*((c[pair[:, 0]]-c[pair[:, 1]])*STEP).T)      # low, and under the crown of a taller one
            good[pair[(tall[pair[:, 1]] > 1.45*tall[pair[:, 0]]) & (far < .26*tall[pair[:, 1]]+1.6), 0]] = False
        if not good.any(): return np.zeros((0, 4), np.float32)
        if last: break
        c = c[good]
    return np.column_stack([X[0]+c[:, 1]*STEP, Z[0]+c[:, 0]*STEP, tall, rad]).astype(np.float32)[good]


def square_km(a):
    d, x, z = a; import tifffile
    if not hasattr(square_km, 'S'): square_km.S = [Sheet(f) for f in sorted(Path(d).glob('*.tif'))]
    T = find(*window(square_km.S, x-EDGE, z-EDGE, x+KM+EDGE, z+KM+EDGE)); return T[(T[:, 0] >= x) & (T[:, 0] < x+KM) & (T[:, 1] >= z) & (T[:, 1] < z+KM)]


def near(box):
    """the measured trees in x0, z0, x1, z1"""
    if not FILE.exists(): return np.zeros((0, 4))
    a = np.load(FILE, mmap_mode='r'); return np.array(a[(a[:, 0] > box[0]) & (a[:, 1] > box[1]) & (a[:, 0] < box[2]) & (a[:, 1] < box[3])], float)


def pieces(G, by=0., sides=(1000., 100.)):
    """STRtree of outlines widened by `by` and cut into squares. A tree of shapes looks at every corner of an outline for every point, and the streets of the core are outlines with thousands of corners."""
    import shapely
    def cut(g, sides):
        if not sides or shapely.get_num_coordinates(g) < 60: return [g]
        s = sides[0]; x0, z0, x1, z1 = g.bounds; out = []
        for x in np.arange(x0-by, x1+by, s):
            for z in np.arange(z0-by, z1+by, s): out += [q for p in shapely.get_parts(clip.rect(g, x-by-.01, z-by-.01, x+s+by+.01, z+s+by+.01)) if p.area > 0 for q in cut(p, sides[1:])]
        return out
    P = np.array([q for g in G for q in cut(g, sides)], object); return shapely.STRtree(shapely.buffer(P, by, quad_segs=3) if len(P) and by else shapely.make_valid(P) if len(P) else [])


def plant(C, T, wood, blocked):
    """C measured trees; T [(x, z, size)] from the map, which keep their places and get the height of the crown over them; blocked(points) -> where no trunk may stand. Returns [(x, z, size, height, radius)]."""
    import shapely; from scipy.spatial import cKDTree
    free = np.ones(len(C), bool); out = []
    if len(T) and len(C):      # the nearest crown is the mapped tree's; the map misses many street trees, the heights those in narrow streets
        P = np.array([t[:2] for t in T], float); k = cKDTree(C[:, :2]); d, i = k.query(P)
        for t, a, b in zip(T, d, i): hit = a < max(3.2, .8*C[b, 3]); out.append((*t[:3], C[b, 2], C[b, 3]) if hit else (*t[:3], 0, 0)); free[b] &= not hit
        free[np.unique(np.concatenate([np.zeros(0, int), *[np.array(q, int) for q in k.query_ball_point(P, 2.6)]])).astype(int)] = False
    else: out = [(*t[:3], 0, 0) for t in T]
    C = C[free]; known = len(out)-sum(not t[3] for t in out)
    if len(C):      # woods: one trunk for at least 5.6 m, the tallest stay
        W = shapely.contains_xy(wood, C[:, 0], C[:, 1]); o = np.argsort(-C[:, 2], kind='stable'); C, W = C[o], W[o]; stay = np.ones(len(C), bool); far = {}
        for a, b in cKDTree(C[:, :2]).query_pairs(5.6): far.setdefault(min(a, b), []).append(max(a, b))
        for a in sorted(far):
            if stay[a] and W[a]:
                for b in far[a]: stay[b] &= not W[b]
        C = C[stay]
    P = C[:, :2].copy(); todo = blocked(P) if len(P) else np.zeros(0, bool); moved = int(todo.sum())      # crowns hang over streets and roofs, trunks do not stand there
    for r in (.8, 1.6, 2.4, 3.2, 4., 4.8):
        for a in np.arange(12)*math.pi/6+r:
            i = np.flatnonzero(todo & (C[:, 3]+.8 > r))
            if not len(i): break
            q = C[i, :2]+r*np.array([math.cos(a), math.sin(a)]); ok = ~blocked(q); P[i[ok]] = q[ok]; todo[i[ok]] = False
    C = np.column_stack([P, C[:, 2:]])[~todo]
    if len(C):      # moved trunks may meet
        pair = cKDTree(C[:, :2]).query_pairs(1.8, output_type='ndarray'); drop = np.zeros(len(C), bool); drop[pair.max(1)] = True; C = C[~drop]
    print('measured trees', len(C), 'mapped trees with a measured height', known, 'of', len(out), 'trunks moved aside', moved-int(todo.sum()), 'left out', int(todo.sum())); return out+[(x, z, 1., h, r) for x, z, h, r in C]


if __name__ == '__main__':
    import blocks, time; from concurrent.futures import ProcessPoolExecutor
    t = time.time(); B = np.array([b[:4] for b in blocks.plan().values()]+[[-9777, -4174, 2498, 2863]], float); lo, hi = np.floor(B[:, :2].min(0)/KM)*KM, B[:, 2:].max(0); print('from', lo, 'to', hi)
    J = [(sys.argv[1], x, z) for x in np.arange(lo[0], hi[0], KM) for z in np.arange(lo[1], hi[1], KM) if ((B[:, 0] < x+KM) & (B[:, 2] > x) & (B[:, 1] < z+KM) & (B[:, 3] > z)).any()]
    if len(sys.argv) > 2: J = [j for j in J if [str(int(j[1]/KM)), str(int(j[2]/KM))] == sys.argv[2].split(',')]
    with ProcessPoolExecutor(5) as ex: T = np.concatenate(list(ex.map(square_km, J, chunksize=4)))
    print(len(J), 'square kilometres,', len(T), 'trees, heights', np.percentile(T[:, 2], [5, 25, 50, 75, 95]), 'radii', np.percentile(T[:, 3], [5, 25, 50, 75, 95]).round(1), round(time.time()-t), 's')
    if len(sys.argv) < 3: np.save(FILE, T); print(FILE.stat().st_size//1024, 'KB')
