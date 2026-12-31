"""People waiting at bus and tram stops, for traffic.gd. Called by citytraffic.py. Real: the places of the stops and how many trips call there on a weekday.
Guessed: how many people wait and where exactly they stand: along the kerb, clear of carriageways, tracks and walls."""
import json, math, flatroofs
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree


def places(dirs, roads, walls, rails, bus, edges):
    """[[trips a day, x, y, z, yaw, x, y, z, yaw ...]]"""
    P = []
    for d in dirs:
        q = np.fromfile(d/'detail.bin', np.float32).reshape(-1, 8); K = json.loads((d/'detail_kinds.json').read_text()); P.append(q[np.isin(q[:, 0], [K.index(k) for k in ('busstop', 'busstopb', 'tramstop') if k in K])][:, 1:4].astype(float))
    P = np.concatenate(P); C, N = [], []; Q = []; roof = flatroofs.ON_ROOF      # Q: what stands on the pavement; of a shelter also the room inside and behind it
    for d in dirs:
        K = json.loads((d/'inst_kinds.json').read_text()); q = np.fromfile(d/'inst.bin', np.float32).reshape(-1, 8).astype(float); sh = q[q[:, 0] == K.index('shelter')]; Q.append(shapely.points(q[~np.isin(q[:, 0], [K.index(k) for k in (*roof, 'shelter') if k in K])][:, [1, 3]]))
        if len(sh): c, s = np.cos(sh[:, 4])[:, None], np.sin(sh[:, 4])[:, None]; u, v = np.array([-2.2, 2.25, 2.25, -2.2]), np.array([-2.3, -2.3, .3, .3]); Q.append(shapely.polygons(np.stack([sh[:, 1:2]+u*c+v*s, sh[:, 3:4]-u*s+v*c], 2)))
    Q = STRtree(np.concatenate(Q))
    for v in rails: l = LineString(np.reshape(v['p'], (-1, 3))[:, [0, 2]]); r = np.reshape(v['r'], (-1, 4)); C.append(shapely.line_interpolate_point(l, r[r[:, 3] > .5, 0])); N.append(np.full(len(C[-1]), len(v['t'])))
    for v in bus: l = LineString(np.concatenate([np.reshape(edges[n]['p'], (-1, 3))[:, [0, 2]] for n in v['e']])); r = np.reshape(v['r'], (-1, 4)); C.append(shapely.line_interpolate_point(l, r[r[:, 3] > .5, 0])); N.append(np.full(len(C[-1]), len(v['t'])))
    C, N = np.concatenate(C), np.concatenate(N); a, b = STRtree(C).query(shapely.points(P[:, [0, 2]]), predicate='dwithin', distance=22.); trips = np.bincount(a, N[b], len(P))
    use = [(LineString(np.reshape(r['p'], (-1, 2))), r['w']/2 if r['k'] != 'tram' else 1.6, r) for r in roads if r['k'] != 'ped']; rt, wt = STRtree([u[0] for u in use]), STRtree(walls); rng = np.random.default_rng(80); out = []; none = 0
    for (x, y, z), n in zip(P, trips):
        p = Point(x, z); near = rt.query(p, predicate='dwithin', distance=22.)
        if n < 4 or not len(near): none += 1; continue
        l, hw, r = use[min(near, key=lambda k: use[k][0].distance(p)-use[k][1])]; s = l.project(p); a, b = (np.array(l.interpolate(min(max(s+o, 0), l.length)).coords[0]) for o in (-1, 1)); d = (b-a)/max(math.dist(a, b), 1e-6); m = np.array(l.interpolate(s).coords[0]); f = m-(x, z); f = f/max(np.hypot(*f), 1e-6)
        S = np.r_[0, np.cumsum(np.hypot(*np.diff(np.reshape(r['p'], (-1, 2)), axis=0).T))]; h = lambda v: float(np.interp(v, S, r['y'])) if r.get('y') and len(r['y']) == len(S) else 0.; W = [use[k] for k in near]; mine = []
        for _ in range(60):
            if len(mine) >= min(max(round(1.2*math.sqrt(n/60)), 1), 14): break
            u = rng.normal(0, 1.2+.25*len(mine)); q = np.array((x, z))+d*u-f*rng.uniform(-.7, .4); t = Point(q)
            if math.dist(q, (x, z)) < .45 or any(math.dist(q, k[:2]) < .62 for k in mine) or any(w[0].distance(t) < w[1]+.45 for w in W) or len(wt.query(t, predicate='dwithin', distance=.45)) or len(Q.query(t, predicate='dwithin', distance=.4)): continue
            look = d*rng.choice((-1, 1)) if rng.random() < .55 else f; mine.append((*q, y+h(s+u)-h(s), math.atan2(*(look+rng.normal(0, .3, 2)))))
        if mine: out.append([int(n)]+[round(float(v), 2) for q in mine for v in (q[0], q[2], q[1], q[3])])
    print('stops with people', len(out), 'places', sum(len(o)//4 for o in out), 'without trips or street', none); return out
