"""Garden fences along the pavement in front of low houses, for the blocks (OSM maps few of them). Called by streets.py.
Real: the pavement edge, the houses, mapped fences, which are kept. Invented: that a plot has a front fence, its kind and height, where the gate is, and that every third plot has a hedge behind the fence (privet, thuja or cherry laurel)."""
import numpy as np, shapely
import fencing
from shapely.strtree import STRtree


def runs(g, street, mapped):
    """[(points, kind, height)]"""
    LAND, rec, G = g['LAND'], g['rec'], g['G']; own = [i for i, b in enumerate(rec) if b.get('hs')]
    if not own: return []
    T = STRtree([G[i] for i in own]); all_t = STRtree(G); M = STRtree(mapped) if mapped else None; W = g['WORLD'].buffer(-.5); shapely.prepare(W); out = []; n = hedges = 0; shapely.prepare(street)
    for ring in shapely.get_parts(shapely.boundary(street.buffer(.18, quad_segs=2).simplify(.12))):
        if ring.length < 12: continue
        s = np.arange(0, ring.length, 1.); P = shapely.line_interpolate_point(ring, s); xy = shapely.get_coordinates(P); near = np.full(len(P), -1); a, j = T.query_nearest(P, max_distance=17, all_matches=False); near[a] = j
        bad = (near < 0) | ~shapely.contains(W, P) | ~LAND.is_low(xy); bad[all_t.query(P, predicate='dwithin', distance=1.1)[0]] = True
        if M: bad[M.query(P, predicate='dwithin', distance=3.)[0]] = True
        if g['WAYS']: bad |= g['WAYS'].on(xy)
        near[bad] = -1; cut = np.flatnonzero(np.diff(near))+1
        for k in np.split(np.arange(len(P)), cut):
            if near[k[0]] < 0 or len(k) < 5: continue
            i = rec[own[near[k[0]]]]['id']; h = i*2654435761 % 2**32 >> 8
            if h % 100 < 12: continue      # no fence at all
            kind, high, low, stuff, pil = fencing.front(h//100); p = xy[k]; L = len(k); at = 1 if h//1000 % 2 else L-5; n += 1
            v = .05+.1*(h//7 % 9) if kind != 1 else stuff
            if low: out += [(q, 1+stuff, low) for q in ((p,) if L < 9 else (p[:at+1], p[at+3:])) if len(q) > 1]
            if pil: out += [(q, 12+stuff, high+.12) for q in ((p,) if L < 9 else (p[:at+1], p[at+3:])) if len(q) > 1]
            if L < 9: out.append((p, kind+v, high)); continue
            if kind not in (1, 2, 3, 9) and h//70001 % 100 < 38:      # the hedge
                d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; m = np.column_stack([d[:, 1], -d[:, 0]]); m *= 1 if not shapely.contains_xy(street, *(p[L//2]+m[L//2]*.6)) else -1; b = p+m*.68; ok = np.ones(L, bool); ok[at-1:at+5] = False; ok &= np.hypot(*(b-p).T) > .5
                ok[all_t.query(shapely.points(b), predicate='dwithin', distance=1.5)[0]] = False; tall = 1.35+.1*(h//900001 % 8); vh = .05+.1*(h//13 % 9)
                for c in np.split(np.arange(L), np.flatnonzero(np.diff(ok.astype(int)))+1):
                    if ok[c[0]] and len(c) > 2: out.append((b[c], 2+vh, tall)); hedges += len(c)-1
            for q, kk in ((p[:at+1], kind), (p[at:at+4], kind if kind in (3, 9, 10) else 0), (p[at+3:], kind)):      # the gate for the car, 3 m
                if len(q) > 1: out.append((q, kk+v, high))
    print('hedges behind fences km %.1f' % (hedges/1000)); print('front fences', n, 'km %.1f' % (sum(len(q[0])-1 for q in out)/1000)); return out
