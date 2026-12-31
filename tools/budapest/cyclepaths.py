"""Cycle paths of their own, away from the lanes of the streets, for the cyclists of traffic.gd: long lines with heights. Called by citytraffic.py.
Mapped: where they run, which of them are shared with people on foot, their surface. A line goes straight on where paths meet, crosses small streets and
ends at main streets, bridges and tunnels, where the riders turn round (a simplification)."""
import json, math
from collections import defaultdict
import numpy as np, shapely
from shapely.strtree import STRtree
from smallways import PAVED, SOFT
from streets import ROAD, WALK
SHORT, STEP = 100, 2.      # metres: what is shorter gets no riders; distance of the points


class Ground:
    """heights of the ground of the core and all blocks, between the points of their grids"""
    def __init__(s, dirs):
        s.H = []
        for d in dirs: m = json.loads((d/'meta.json').read_text()); s.H.append((m.get('world') or [m['x0'], m['z0'], m['x0']+m['cell']*(m['nx']-1), m['z0']+m['cell']*(m['nz']-1)], m, d/'height.bin'))
    def at(s, P):
        P = np.asarray(P, float).reshape(-1, 2); y = np.full(len(P), np.nan)
        for w, m, f in s.H:
            k = np.where(np.isnan(y) & (P[:, 0] >= w[0]) & (P[:, 0] <= w[2]) & (P[:, 1] >= w[1]) & (P[:, 1] <= w[3]))[0]
            if not len(k): continue
            h = np.fromfile(f, np.float32).reshape(m['nz'], m['nx']); u = np.clip((P[k, 0]-m['x0'])/m['cell'], 0, m['nx']-1.001); v = np.clip((P[k, 1]-m['z0'])/m['cell'], 0, m['nz']-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
            a, b, c, d = h[j, i], h[j, i+1], h[j+1, i], h[j+1, i+1]; y[k] = np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, d+(c-d)*(1-u)+(b-d)*(1-v))
        return y


def thin(q, tol=.05):
    """points of a line in space that can go without moving it by more than tol"""
    keep = np.zeros(len(q), bool); keep[[0, -1]] = True; todo = [(0, len(q)-1)]
    while todo:
        a, b = todo.pop()
        if b-a < 2: continue
        d = q[b]-q[a]; v = q[a+1:b]-q[a]; t = np.clip(v @ d/max(d @ d, 1e-9), 0, 1); e = np.linalg.norm(v-t[:, None]*d, axis=1); k = int(e.argmax())
        if e[k] > tol: k += a+1; keep[k] = True; todo += [(a, k), (k, b)]
    return q[keep]


def chains(L):
    """lines joined end to end, at forks with the one that goes on most nearly straight"""
    key = lambda p: (round(p[0], 1), round(p[1], 1)); at = defaultdict(list)
    for i, l in enumerate(L):
        for e in (0, 1): c = l if e == 0 else l[::-1]; k = min(3, len(c)-1); d = c[0]-c[k]; at[key(c[0])].append((i, e, d/max(np.hypot(*d), 1e-6)))      # d: the way one leaves the line at this end
    mate = {}
    for ends in at.values():
        pairs = sorted((float(a[2] @ b[2]), a[:2], b[:2]) for n, a in enumerate(ends) for b in ends[n+1:] if a[0] != b[0])
        for c, a, b in pairs:
            if c < -.35 and a not in mate and b not in mate: mate[a] = b; mate[b] = a
    seen, out = set(), []
    for start in [(i, e) for i in range(len(L)) for e in (0, 1) if (i, e) not in mate]+[(i, 0) for i in range(len(L))]:
        if start[0] in seen: continue
        i, e = start; parts = []
        while i not in seen:
            seen.add(i); parts.append(L[i] if e == 0 else L[i][::-1]); go = mate.get((i, 1-e))
            if go is None: break
            i, e = go
        out.append(np.concatenate([parts[0]]+[p[1:] for p in parts[1:]]))
    return out


def paths(ground, roads, source, proj):
    """[[x, y, z, ...], ...]"""
    L, soft = [], []
    for e in json.loads((source/'w.json').read_text())['elements']:
        t = e.get('tags', {}); k = t.get('highway')
        if e['type'] != 'way' or len(e.get('geometry') or ()) < 2 or not (k == 'cycleway' or k in ('footway', 'path', 'pedestrian') and t.get('bicycle') == 'designated'): continue
        if t.get('tunnel', 'no') != 'no' or t.get('bridge', 'no') != 'no' or t.get('area') == 'yes' or '-' in t.get('layer', ''): continue
        sf = t.get('surface', '').split(':')[0]; q = np.array([proj(p['lat'], p['lon']) for p in e['geometry']]); L.append(q); soft.append((shapely.LineString(q), .03 if sf in SOFT else .22 if PAVED.get(sf) == 2. else .24))
    wide = [(shapely.LineString(np.reshape(r['p'], (-1, 2))), r) for r in roads if len(r['p']) >= 4]; stop = [l.buffer(max(r['w']/2-.3, .5), cap_style='flat') for l, r in wide if r['k'] in ('main', 'tram')]; stop_t = STRtree(stop)
    road_t = STRtree([l for l, r in wide]); own = STRtree([l for l, _ in soft])
    out = []
    for c in chains(L):
        l = shapely.LineString(c); near = stop_t.query(l, predicate='intersects')
        if len(near): l = l.difference(shapely.union_all([stop[i] for i in near]))
        out += [p for p in shapely.get_parts(l) if p.geom_type == 'LineString' and p.length >= SHORT]
    pts, of = [], []
    for n, l in enumerate(out): q = shapely.get_coordinates(shapely.segmentize(l.simplify(.3), STEP)); pts.append(q); of += [n]*len(q)
    P = np.concatenate(pts); of = np.array(of); y = ground.at(P)
    g = shapely.points(P); lift = np.array([soft[i][1] for i in own.nearest(g)])
    a, b = road_t.query(g, predicate='dwithin', distance=9)
    for i, j in zip(a, b):      # on the pavement or across the carriageway of a street
        r = wide[j][1]; d = g[i].distance(wide[j][0]); s = max(r.get('sw') or [0])
        if r['k'] in ('main', 'minor') and d < r['w']/2: lift[i] = ROAD+.02
        elif r['k'] in ('main', 'minor') and d < r['w']/2+s and lift[i] != ROAD+.02: lift[i] = WALK
    y += lift; res = []
    for n in range(len(out)):
        k = of == n
        if not np.isnan(y[k]).any(): res.append([round(float(v), 2) for p in thin(np.column_stack((P[k, 0], y[k], P[k, 1]))) for v in p])
    km = sum(out[n].length for n in range(len(out)))/1000; print('cycle paths', len(res), 'km', round(km), 'mapped', round(sum(l.length for l, _ in soft)/1000), 'outside the city', len(out)-len(res)); return res
