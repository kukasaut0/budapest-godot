"""Flood banks and raised roads, tracks and paths that the elevation model is too coarse to show. Called by cityground.py for the ground outside the core.
Mapped: which ways run on an embankment (embankment=yes, man_made=dyke). Guessed: the height, 2 to 2.6 m, and the slopes, which the 12.5 m grid
makes gentler than in reality. Left out: single slope lines (man_made=embankment) and cuttings. Near houses, bridges and the inner city they fade out."""
import json
from collections import Counter
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
HIGH = dict(rail=2.2, light_rail=2.2, tram=1.6)      # others 2.; a dyke 2.6


def rise(gx, gz, C, houses, river):
    import blocks, cityground as c, flyovers
    L, seen, ends = [], set(), Counter(); key = lambda p: (round(p[0], 1), round(p[1], 1))
    for f in 'rlwu':
        for e in c.elements(f):
            t = e['tags']; dyke = t.get('man_made') == 'dyke' or t.get('embankment') == 'dyke'
            if e['type'] != 'way' or e['id'] in seen or not (dyke or t.get('embankment') in ('yes', 'both')) or t.get('bridge', 'no') != 'no' or t.get('tunnel', 'no') != 'no' or len(e.get('geometry') or []) < 2: continue
            seen.add(e['id']); l = LineString([c.proj(p['lat'], p['lon']) for p in e['geometry']]); L.append((l, 2.6 if dyke else HIGH.get(t.get('railway'), 2.))); ends[key(l.coords[0])] += 1; ends[key(l.coords[-1])] += 1
    free = shapely.points([k for k, n in ends.items() if n == 1]); fly = STRtree([LineString(q['p']) for q in json.loads(flyovers.FILE.read_text()) if q['span'] and max(q['o']) > 1]); ft, ht = STRtree(free), STRtree(houses); d = np.zeros(gx.shape); x0, z0 = gx[0, 0], gz[0, 0]
    dist = lambda T, p, far: (lambda i, v: (lambda o: (o.__setitem__(i[0], v), o)[1])(np.full(len(p), far)))(*T.query_nearest(p, max_distance=far, all_matches=False, return_distance=True))
    for l, h in L:
        a, b, e, g = l.buffer(22).bounds; j0, j1, i0, i1 = max(int((b-z0)/C), 0), int((g-z0)/C)+2, max(int((a-x0)/C), 0), int((e-x0)/C)+2; sx, sz = gx[j0:j1, i0:i1], gz[j0:j1, i0:i1]
        if not sx.size: continue
        p = shapely.points(sx.ravel(), sz.ravel()); v = np.clip(1-(shapely.distance(l, p)-7)/14, 0, 1); near = v > 0
        if not near.any(): continue
        q = p[near]; k = np.clip(dist(ft, q, 60.)/60, 0, 1)*np.clip((dist(ht, q, 24.)-6)/18, 0, 1)*np.clip((dist(fly, q, 160.)-60)/100, 0, 1)*np.clip(shapely.distance(river, q)/12, 0, 1); v[near] *= k; d[j0:j1, i0:i1] = np.maximum(d[j0:j1, i0:i1], (h*v).reshape(sx.shape))
    print(f'banks: {len(L)} ways, {sum(l.length for l, _ in L)/1000:.0f} km, ground raised over {np.count_nonzero(d > .3)*C*C/1e4:.0f} ha, up to {d.max():.1f} m'); return d
