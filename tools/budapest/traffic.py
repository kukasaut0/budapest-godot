"""usage (alone): traffic.py <osm_dir> <out_dir>   reuses streets_cache.pkl from the last full build.
Paths for everything that moves -> traffic.json: a directed lane graph for cars, tram lines with stops, checked walking
stretches, and two boat lanes on the Danube that stay clear of the bridge piers."""
import json, math, pickle, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np, shapely
import lanes as road
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import kerbs, lanes, meshio
from region import CORE, seed


def points(f, proj):
    """signals and tram stops of a map file"""
    f = [(proj(e['lat'], e['lon']), e.get('tags', {})) for e in f if e['type'] == 'node']; return [p for p, t in f if t.get('crossing') == 'traffic_signals' or t.get('crossing:signals') == 'yes'], [Point(p) for p, t in f if t.get('railway') == 'tram_stop']


def network(roads, bt, sig, stops, bus=None):
    """directed lane graph for cars, and tram lines with stops. bt: tree of the house outlines; sig, stops: points of signals and tram stops
    bus: pieces (street, first point, last point, back) that buses use; streets without cars among them get lanes of their own (m 2). find: where each piece lies"""
    key = lambda p: (round(p[0], 1), round(p[1], 1))
    # ---- cars: main roads and one-way side streets, split where they meet
    cars = lambda r: r['k'] == 'main' or (r['k'] == 'minor' and r['one'] and r['w'] >= 3.5); num = [i for i, r in enumerate(roads) if cars(r)]; use = [roads[i] for i in num]; cnt = defaultdict(int); find = {}
    P = [road.ends(r) for r in use]; Q = [np.reshape(r['p'], (-1, 2)) for r in use]; joint = lambda r: road.ends(r)      # P: ends at their junctions, Q: as drawn
    for p in P:
        for q in p: cnt[key(q)] += 1
        for q in (p[0], p[-1]): cnt[key(q)] += 1
    own = [(w, i, j, b) for w, i, j, b in sorted(bus or ()) if not cars(roads[w]) or (b and roads[w]['one'])]      # lanes for buses only
    for w, i, j, b in own:
        for q in (i, j): cnt[key(joint(roads[w])[q])] += 2
    node, edges = {}, []; nid = lambda q: node.setdefault(key(q), len(node))
    for w0, r, p, drawn in zip(num, use, P, Q):
        d_ = np.gradient(drawn, axis=0); lie = drawn+np.stack([-d_[:, 1], d_[:, 0]], 1)/np.maximum(np.hypot(*d_.T), 1e-6)[:, None]*road.middle(r)[:, None]      # the lanes run straight where another one opens
        y = np.array(r['y']); cut = [i for i in range(len(p)) if i in (0, len(p)-1) or cnt[key(p[i])] > 1]
        for a, b in zip(cut, cut[1:]):
            q = lie[a:b+1]; L = float(np.hypot(*np.diff(q, axis=0).T).sum())
            if L < 1: continue
            ways = [(q, y[a:b+1])]+([] if r['one'] else [(q[::-1], y[a:b+1][::-1])]); n = max(int(r['w']/(3.1 if r['one'] else 6.2)+.12), 1); n = min(n, 3)
            for back, (w, yy) in enumerate(ways):
                off = road.centres(r, bool(back))[:4] if r.get('mk') or 'cy' in r and r['lf'] and (r['one'] or r['lb']) else [(-r['w']/2+r['w']*(k+.5)/n) if r['one'] else r['w']/2*(k+.5)/n for k in range(n)]      # metres to the right of the centre line
                t = np.gradient(w, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; right = np.column_stack([-t[:, 1], t[:, 0]])
                assert off, f'a street without a lane: {r}'
                for k in range(len(off)):      # keep clear of walls in narrow places
                    while abs(off[k]) > .3 and len(bt.query(LineString(w+right*off[k]), predicate='dwithin', distance=1.05)): off[k] -= math.copysign(.3, off[k])
                edges.append(dict(a=nid(p[b if back else a]), b=nid(p[a if back else b]), p=[round(float(v), 2) for t, e in zip(w, yy) for v in (t[0], e, t[1])], o=[round(v, 2) for v in off], v=13.0 if r['k'] == 'main' else 8.0, m=int(r['k'] == 'main'), l=round(L, 1), w=(w0, a, b, back), **({'bl': 1} if r.get('bus', 0) >> back & 1 and 1 < len(off) == (r['lb'] if back else r['lf']) else {})))      # bl: the last lane is for buses
    # keep the part of the network a car can drive round in
    alive = set(range(len(edges))); 
    while True:
        out, inn = defaultdict(int), defaultdict(int)
        for i in alive: out[edges[i]['a']] += 1; inn[edges[i]['b']] += 1
        dead = {i for i in alive if not out[edges[i]['b']] or not inn[edges[i]['a']]}
        if not dead: break
        alive -= dead
    wanted = defaultdict(list); [wanted[w, b].append((i, j)) for w, i, j, b in bus or ()]; keep = []
    for n, e in enumerate(edges):
        w, a, b, back = e.pop('w'); here = [(i, j) for i, j in wanted.get((w, back), ()) if a <= i < b]
        if n not in alive and here: e['m'] = 2      # a dead end for cars, but a bus goes there
        if n in alive or here:
            q = np.reshape(roads[w]['p'], (-1, 2)); s = np.r_[0., np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; keep.append(e)
            for i, j in here: find[w, i, back] = (len(keep)-1, float(s[b]-s[j] if back else s[i]-s[a]))
    edges = keep
    for w, i, j, b in own:
        r = roads[w]; q, y, jn = np.reshape(r['p'], (-1, 2))[i:j+1], np.array(r['y'])[i:j+1], joint(r)[i:j+1]
        if b: q, y, jn = q[::-1], y[::-1], jn[::-1]
        side = 0. if r['one'] or r['k'] == 'ped' or r['w'] < 5 else r['w']/4; find[w, i, b] = (len(edges), 0.); edges.append(dict(a=nid(jn[0]), b=nid(jn[-1]), p=[round(float(v), 2) for t, e in zip(q, y) for v in (t[0], e, t[1])], o=[round(side, 2)], v=7.0 if r['k'] != 'ped' else 4.0, m=2, l=round(float(np.hypot(*np.diff(q, axis=0).T).sum()), 1)))
    ids = {}; pos = {v: k for k, v in node.items()}
    for e in edges:
        for k in 'ab': e[k] = ids.setdefault(e[k], len(ids))
    npos = [pos[k] for k in ids]
    deg = defaultdict(int)
    for e in edges: deg[e['b']] += e['m'] < 2
    st = STRtree([Point(p) for p in sig]); lit = [int(deg[i] > 1 and len(st.query(Point(p), predicate='dwithin', distance=22)) > 0) for i, p in enumerate(npos)]
    print('car lanes: edges', len(edges), 'only for buses', sum(e['m'] == 2 for e in edges), 'km', round(sum(e['l'] for e in edges)/1000), 'junctions', len(npos), 'with signals', sum(lit))
    # ---- trams: join tracks along the straightest continuation
    T = [np.reshape(r['p'], (-1, 2)) for r in roads if r['k'] == 'tram']; Y = [np.array(r['y']) for r in roads if r['k'] == 'tram']; start = defaultdict(list)
    for i, p in enumerate(T): start[key(p[0])].append(i)
    unit = lambda v: v/max(np.hypot(*v), 1e-6); used, lines = set(), []
    ends = {key(p[-1]) for p in T}
    order = sorted(range(len(T)), key=lambda i: key(T[i][0]) in ends)      # begin where no track arrives
    for i in order:
        if i in used: continue
        ch = [i]; used.add(i)
        while True:
            d = unit(T[ch[-1]][-1]-T[ch[-1]][-2]); nx = [(float(d@unit(T[j][1]-T[j][0])), j not in used, j) for j in start[key(T[ch[-1]][-1])] if j not in ch]; nx = [n for n in nx if n[0] > .75]
            fresh = [n for n in nx if n[1]]
            if not fresh: break
            j = max(fresh)[2]; ch.append(j); used.add(j)
        p = np.concatenate([T[j] if k == 0 else T[j][1:] for k, j in enumerate(ch)]); y = np.concatenate([Y[j] if k == 0 else Y[j][1:] for k, j in enumerate(ch)]); L = np.hypot(*np.diff(p, axis=0).T).sum()
        if L > 700: lines.append((p, y, L))
    stop_t = STRtree(stops); trams = []
    for p, y, L in lines:
        l = LineString(p); s = sorted(round(l.project(q), 1) for q in (stops[j] for j in stop_t.query(l, predicate='dwithin', distance=2.5))); s = [v for k, v in enumerate(s) if k == 0 or v-s[k-1] > 60]
        trams.append(dict(p=[round(float(v), 2) for t, e in zip(p, y) for v in (t[0], e, t[1])], l=round(float(L), 1), s=s))
    print('tram lines', len(trams), 'km', round(sum(t['l'] for t in trams)/1000, 1), 'stops served', sum(len(t['s']) for t in trams))
    return dict(nodes=[[round(p[0], 1), round(p[1], 1), s] for p, s in zip(npos, lit)], edges=edges, trams=trams), T, find


def build(g):
    SRC, OUT, G, river = g['SRC'], g['OUT'], g['G'], g['river']; h = np.asarray(g['hgt'], float).reshape(g['NZ'], g['NX']); x0, z0, C = g['x0'], g['z0'], g['CELL']; proj = g['proj']; rng = np.random.default_rng(seed(31))
    def ground(p):
        p = np.asarray(p, float); u = np.clip((p[:, 0]-x0)/C, 0, g['NX']-1.001); v = np.clip((p[:, 1]-z0)/C, 0, g['NZ']-1.001); i = u.astype(int); j = v.astype(int); u = u-i; v = v-j
        a, b, c, d = h[j, i], h[j, i+1], h[j+1, i], h[j+1, i+1]; return np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, d+(c-d)*(1-u)+(b-d)*(1-v))
    roads = g['roads']; f = json.load(open(SRC/'f.json'))['elements']; bt = STRtree(G)
    net, T, _ = network(roads, bt, *points(f, proj))
    # ---- people: stretches beside the road and along pedestrian streets, clear of walls, carriageways and tracks
    drive = [road.area(r).buffer(.35) if 'h' in r else LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+.35, cap_style='flat') for r in roads if r['k'] in ('main', 'minor')]; dt = STRtree(drive); tt = STRtree([LineString(p) for p in T]); decks = unary_union([d['poly'] for d in g['decks']]).buffer(1); walks = []
    gr = np.asarray(__import__('PIL.Image').Image.open(OUT/'ground.png')); gh, gw = gr.shape[:2]
    apart = [dict(k='apart', br=False, w=q['w'], p=q['p']) for q in kerbs.table()[1] if shapely.box(x0, z0, g['x1'], g['z1']).intersects(LineString(np.reshape(q['p'], (-1, 2))))]
    for r in roads+apart:
        if r['k'] == 'tram' or r['br']: continue
        l = LineString(np.reshape(r['p'], (-1, 2)))
        if l.length < 16: continue
        S = np.arange(5, l.length-5, 2.0); q = shapely.get_coordinates(shapely.line_interpolate_point(l, S)); e = shapely.get_coordinates(shapely.line_interpolate_point(l, np.minimum(S+.5, l.length))); d = e-q; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]])
        for off in ((-r['w']*.27, r['w']*.02, r['w']*.30) if r['k'] == 'ped' else (-.3, .35) if r['k'] == 'apart' else [sg*(r['w']/2+q) for sg, w_ in ((1, r.get('sw', (3, 3))[1]), (-1, r.get('sw', (3, 3))[0])) for q in ((1.3, 2.3) if w_ > 2.6 else (w_*.5+.1,) if w_ else ())]):
            c = q+n*off; pt = shapely.points(c); ok = ~shapely.dwithin(decks, pt, .5)
            ok[bt.query(pt, predicate='dwithin', distance=.55)[0]] = False; ok[dt.query(pt, predicate='within')[0]] = False; ok[tt.query(pt, predicate='dwithin', distance=2.0)[0]] = False
            ij = gr[np.clip(((c[:, 1]-z0)/(g['z1']-z0)*gh).astype(int), 0, gh-1), np.clip(((c[:, 0]-x0)/(g['x1']-x0)*gw).astype(int), 0, gw-1)].astype(int); paved = (np.abs(ij[:, :3]-(126, 121, 112)).sum(1) < 24) & (ij[:, 3] > 250)
            if r['k'] == 'apart': ok &= shapely.intersects_xy(g['WORLD'], c[:, 0], c[:, 1])
            elif r['k'] != 'ped': ok &= paved
            k = 0
            while k < len(ok):
                if not ok[k]: k += 1; continue
                m = k
                while m < len(ok) and ok[m]: m += 1
                if m-k >= 8:
                    w = c[k:m][::2]; y = ground(w); walks.append(dict(p=[round(float(v), 2) for t, a in zip(w, y) for v in (t[0], a, t[1])], k=0 if r['k'] == 'ped' else 1 if r['k'] == 'main' else 2, **({'lo': 1} if r['k'] == 'apart' else {})))
                k = m
    # cut the stretches where something stands in the way
    q = np.fromfile(OUT/'inst.bin', np.float32).reshape(-1, 8); K = json.load(open(OUT/'inst_kinds.json')); size = dict(cafe=2.1, column=1.5, bench=1.3, lamp=.8, bin=.9, statue=1.5, shelter=2.4, fountain=2.8, bike=1.5, bollard=.7, signal=.8, tpole=.8)
    block = np.concatenate([shapely.buffer(shapely.points(q[q[:, 0] == K.index(k)][:, [1, 3]].astype(float)), r) for k, r in size.items()]+[shapely.buffer(shapely.points(np.fromfile(OUT/'trees.bin', np.float32).reshape(-1, 4)[:, [0, 2]].astype(float)), .75)]); bt = STRtree(block); clear = []
    for w in walks:
        l = LineString(np.reshape(w['p'], (-1, 3))[:, [0, 2]]); hit = bt.query(l, predicate='intersects')
        if not len(hit): clear.append(w); continue
        rest = l.difference(unary_union(list(block[hit])))
        for part in getattr(rest, 'geoms', [rest]):
            if part.length < 9: continue
            c = np.array(part.coords); y = ground(c); clear.append(dict(p=[round(float(v), 2) for t, a in zip(c, y) for v in (t[0], a, t[1])], k=w['k'], **({'lo': 1} if 'lo' in w else {})))
    walks = clear
    for w in walks:
        if w.pop('lo', 0): w['p'][1::3] = [round(v-.12, 2) for v in w['p'][1::3]]      # those pavements lie lower than the ones with a kerb
    polys = lambda a: [p for p in getattr(a, 'geoms', [a]) if p.area > 0]
    for k, T in (('xm_ice1', 1.), ('xm_ice3', 3.)):      # rounds on the ice of a rink (kind 3, only while there is ice), 2.6 m apart
        if k not in K: continue
        t = q[q[:, 0] == K.index(k)]
        if not len(t): continue
        for a in polys(unary_union(shapely.box(t[:, 1]-T/2-.02, t[:, 3]-T/2-.02, t[:, 1]+T/2+.02, t[:, 3]+T/2+.02))):
            y = float(np.median(t[shapely.intersects_xy(a, t[:, 1].astype(float), t[:, 3].astype(float)), 2])); d = 2.2
            while d < 18:
                for r in polys(a.buffer(-d-2.).buffer(2.)):
                    if r.exterior.length > 26: c = np.array(shapely.segmentize(r.simplify(.3).exterior, 3.).coords); walks.append(dict(p=[round(float(v), 2) for u in c for v in (u[0], y+.02, u[1])], k=3))
                d += 2.6
    print('walking stretches', len(walks), 'km', round(sum(len(w['p'])/3*4 for w in walks)/1000))
    if not CORE:      # cars, trams and boats need the whole city at once; a block only gives its walking stretches
        json.dump(dict(nodes=[], edges=[], trams=[], walks=walks, boats=[]), open(OUT/'traffic.json', 'w'), separators=(',', ':')); return
    # ---- boats: two lanes down the river; each row picks x so that the whole line stays far from banks, piers and the other lane
    v = meshio.load_tris(OUT, 'props'); q = v[v[:, :, 1].min(1) < 1].reshape(-1, 3)[:, [0, 2]]; q = np.unique(q.round(0), axis=0); q = q[shapely.contains(river.buffer(-12), shapely.points(q))]; piers = shapely.multipoints(q)
    Z = np.arange(g['z0']+4, g['z1']-3, 20.0); X = np.arange(-1500, 1100, 6.0); gx, gz = np.meshgrid(X, Z); pt = shapely.points(gx, gz); shapely.prepare(river); inside = shapely.contains(river, pt); clear = np.where(inside, np.minimum(shapely.distance(pt, river.boundary), shapely.distance(pt, piers)), 0); side_ = shapely.distance(pt, shapely.box(g['x0'], g['z0'], g['x1'], g['z1']).boundary)
    edge = (gz < g['z0']+60) | (gz > g['z1']-60); clear = np.where(edge & inside, np.maximum(clear, 30), clear); lanes, taken = [], None
    for side in (-1, 1):
        cost = np.where(clear < 14, 1e6, np.maximum(0, 48-clear)**2/60.)+0.
        if taken is not None: cost += np.maximum(0, 46-np.abs(X[None, :]-taken[:, None]))**2/18.
        D = cost[0].copy(); back = []
        for r_ in cost[1:]:
            opt = np.stack([np.concatenate([np.full(max(k, 0), 1e9), D[max(-k, 0):len(D)-max(k, 0)], np.full(max(-k, 0), 1e9)])+k*k*1.2 for k in range(-6, 7)]); j = opt.argmin(0); back.append(j); D = opt.min(0)+r_
        k = int(D.argmin()); path = [k]
        for j in back[::-1]: k = k-(int(j[k])-6); path.append(k)
        x = X[path[::-1]]; taken = x.copy(); w = np.ones(5)/5; x = np.convolve(np.pad(x, 2, 'edge'), w, 'valid'); p = np.column_stack([x, Z]); p = p if side < 0 else p[::-1]; d = p[1]-p[0]; e = p[-1]-p[-2]; p = np.concatenate([[p[0]-d*110], p, [p[-1]+e*110]]); l = LineString(p)
        lanes.append(dict(p=[round(float(t), 2) for t2 in p for t in (t2[0], 0, t2[1])], l=round(l.length, 1)))
    print('boat lanes', [round(b_['l']) for b_ in lanes])
    json.dump(dict(net, walks=walks, boats=lanes), open(OUT/'traffic.json', 'w'), separators=(',', ':'))


if __name__ == '__main__':
    t0 = time.time(); g = pickle.load(open(Path(sys.argv[1])/'streets_cache.pkl', 'rb')); g.update(SRC=Path(sys.argv[1]), OUT=Path(sys.argv[2])); LAT0, LON0, R = 47.4975, 19.0550, 6378137.0
    g['proj'] = lambda la, lo: ((lo-LON0)*math.pi/180*R*math.cos(math.radians(LAT0)), -(la-LAT0)*math.pi/180*R); build(g); print(round(time.time()-t0), 's')
