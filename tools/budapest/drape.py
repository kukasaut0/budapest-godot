"""Surfaces laid on the ground follow its grid of 12.5 m where it bends, so that it does not show through them. Used by streets.py and smallways.py;
_drape() in bake_city.gd does the same for carriageways. Each square of the grid is two triangles, cut from the corner (1, 0) to (0, 1)."""
from concurrent.futures import ThreadPoolExecutor
import numpy as np, shapely
INNER = np.array([(.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])


def _cross(a, b, jobs=4):
    """shapely.intersection of two long rows on several processor cores: the library works without holding Python's lock"""
    if len(a) < 40000: return shapely.intersection(a, b)
    q = np.linspace(0, len(a), jobs*4+1).astype(int)
    with ThreadPoolExecutor(jobs) as ex: return np.concatenate(list(ex.map(lambda r: shapely.intersection(a[r[0]:r[1]], b[r[0]:r[1]]), zip(q, q[1:]))))
class Ground:
    def __init__(s, hgt, x0, z0, cell): s.h, s.x0, s.z0, s.c = np.asarray(hgt, float), float(x0), float(z0), float(cell)
    def at(s, p):
        nz, nx = s.h.shape; u, v = np.clip((p[..., 0]-s.x0)/s.c, 0, nx-1.001), np.clip((p[..., 1]-s.z0)/s.c, 0, nz-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j; a, b, c, d = s.h[j, i], s.h[j, i+1], s.h[j+1, i], s.h[j+1, i+1]
        return np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, d+(c-d)*(1-u)+(b-d)*(1-v))
    def cut(s, T, off=.08, edge=.03):
        """triangles (n, 3, 2) seen from above; those that leave the ground by more than `off` metres are cut along its grid, and those with an edge
        that does so by `edge`, together with the neighbour that shares it, or a gap would open between them"""
        T = np.asarray(T, float).reshape(-1, 3, 2)
        if not len(T): return T
        d = np.abs(s.at(np.einsum('kc,ncd->nkd', INNER, T))-s.at(T)@INNER.T); bent = (d.max(1) > off) | (d[:, :3].max(1) > edge)      # INNER starts with the middles of the edges
        if not bent.any(): return T
        B = T[bent]; lo = np.floor((B.min(1)-(s.x0, s.z0))/s.c).astype(int); hi = np.floor((B.max(1)-(s.x0, s.z0))/s.c).astype(int); w = hi-lo+1; n = w[:, 0]*w[:, 1]; k = np.repeat(np.arange(len(B)), n); m = np.arange(n.sum())-np.repeat(np.cumsum(n)-n, n)
        o = np.stack([lo[k, 0]+m % w[k, 0], lo[k, 1]+m//w[k, 0]], 1)*s.c+(s.x0, s.z0); half = np.concatenate([o[:, None]+np.array([(0, 0), (1, 0), (0, 1)])*s.c, o[:, None]+np.array([(1, 1), (0, 1), (1, 0)])*s.c])
        P = _cross(shapely.polygons(B)[np.r_[k, k]], shapely.polygons(half)); P = P[(shapely.get_type_id(P) == 3) & (shapely.area(P) > 1e-4)]; c, i = shapely.get_coordinates(P, return_index=True); out = [T[~bent]]
        first = np.r_[0, np.flatnonzero(np.diff(i))+1]; size = np.diff(np.r_[first, len(i)])-1      # corners without the repeated last one; the pieces are convex
        for q in range(1, size.max()-1 if len(size) else 0): f = first[size > q+1]; out.append(np.stack([c[f], c[f+q], c[f+q+1]], 1))
        return np.concatenate(out)
    def along(s, cc, off=.05):
        """a line with more points where the ground bends under it"""
        c = np.asarray(cc, float)[:, :2]
        if len(c) < 2: return [tuple(p) for p in c]
        out = [tuple(c[0])]; mid = np.abs(s.at((c[1:]+c[:-1])/2)-(s.at(c[1:])+s.at(c[:-1]))/2) > off/2
        for a, b, m in zip(c, c[1:], mid):
            if m:
                t = []
                for f in (lambda p: (p[0]-s.x0)/s.c, lambda p: (p[1]-s.z0)/s.c, lambda p: (p[0]-s.x0+p[1]-s.z0)/s.c):
                    u, v = f(a), f(b)
                    if abs(v-u) > 1e-9: t += [(q-u)/(v-u) for q in range(int(np.ceil(min(u, v))), int(np.floor(max(u, v)))+1)]
                out += [tuple(a+(b-a)*q) for q in sorted(t) if .02 < q < .98]
            out.append(tuple(b))
        return out
