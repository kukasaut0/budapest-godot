"""Where aircraft stand at Liszt Ferenc Airport, and the lines painted on its concrete; read from the map by airport.py.
Mapped: runways, taxiways, stands (lead-in lines and outlines), jet bridges. Guessed: which stands are taken, by what size of aircraft; the nose looks away from the taxiway, or to the terminal."""
import json, math
from functools import lru_cache
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point, Polygon, box
FIELD = box(11600, 4600, 18800, 9300)      # Liszt Ferenc Airport; the grass airfields keep only what landuse.py paints
# kind: length, span, radius of the body, place of the front door behind the nose
SIZE = dict(narrow=(39.5, 35.8, 1.98, 5.2), long=(44.5, 35.8, 1.98, 5.2), small=(31., 27.4, 1.5, 4.4), jet=(19.5, 18.8, 1.05, 4.6), prop=(27., 27., 1.4, 3.8), wide=(63.7, 60.3, 2.95, 7.))


@lru_cache(1)
def read():
    import blocks, memo; return memo.shared('airplan', [blocks.MAP/'u.json', blocks.MAP/'b.json'], memo.source(__file__), _read)
def _read():
    import blocks
    P = lambda e: [tuple(map(float, blocks.proj(p['lat'], p['lon']))) for p in e['geometry'] if p]; R = dict(lane=[], stand=[], area=[], bridge=[], apron=[], gone=set())
    for e in json.loads((blocks.MAP/'u.json').read_text())['elements']:
        t = e.get('tags') or {}; a = t.get('aeroway')
        if a == 'aerodrome' and e['id'] == 2798244: R['field'] = shapely.union_all(list(shapely.ops.polygonize(shapely.union_all([LineString(P(m)) for m in e['members'] if m.get('geometry')]))))
        if not a or e['type'] != 'way' or len(e.get('geometry') or []) < 2: continue
        p = P(e); ring = p[0] == p[-1]
        if not FIELD.intersects(LineString(p)): continue
        if a in ('runway', 'taxiway', 'stopway') and not ring: R['lane'].append((a, t, LineString(p), e['id']))
        elif a == 'parking_position': R['area' if ring else 'stand'].append((t.get('ref', ''), Polygon(p) if ring else LineString(p), e['id']))
        elif a == 'jet_bridge': R['bridge'].append((LineString(p), e['id']))
        elif a == 'apron' and ring: R['apron'].append(Polygon(p).buffer(0))
    R['house'] = [Polygon(P(e)).buffer(0) for e in json.loads((blocks.MAP/'b.json').read_text())['elements'] if e['type'] == 'way' and len(e.get('geometry') or []) > 3 and FIELD.contains(Point(P(e)[0])) and (e.get('tags') or {}).get('building') != 'roof']
    return R


def concrete(W): return shapely.union_all(read()['apron']).buffer(1) if FIELD.intersects(W) else Polygon()
def shape(kind, nose, d, grow=0.):
    L, w, r, _ = SIZE[kind]; n, d = np.array(nose), np.array(d); s = np.array([-d[1], d[0]]); at = lambda a, b: tuple(n-d*a+s*b)
    q = [at(0, r), at(L*.36, r), at(L*.56, w/2), at(L*.62, w/2), at(L*.58, r), at(L*.9, r), at(L, w*.18), at(L, -w*.18), at(L*.9, -r), at(L*.58, -r), at(L*.62, -w/2), at(L*.56, -w/2), at(L*.36, -r), at(0, -r)]
    return Polygon(q).buffer(grow)


@lru_cache(1)
def parked():
    """[(kind, nose, way it looks, id, jet bridge or None)]"""
    R = read(); H = shapely.union_all(R['house']); lanes = shapely.union_all([l for a, t, l, _ in R['lane']]); out = []; taken = []
    heads = []
    for l, i in R['bridge']:      # the head is the end away from the terminal
        p = list(l.coords); p = p if H.distance(Point(p[0])) <= H.distance(Point(p[-1])) else p[::-1]; heads.append([p, i, False])
    def put(kind, nose, d, i, b=None, free=1.2, lane=False):
        g = shape(kind, nose, d, free)
        if any(g.intersects(q) for q in taken) or H.intersects(g) or lane and lanes.distance(g) < 4: return False
        taken.append(g); out.append((kind, tuple(nose), tuple(d), i, b)); return True
    todo = []; used = set()
    for ref, l, i in R['stand']:
        p = np.array(l.coords); mid = l.interpolate(.5, normalized=True)
        if p[:, 1].max() < 6300 and p[:, 0].min() > 14000: continue      # turning loops at the head of the runway
        ends = [(p[0], p[0]-p[1]), (p[-1], p[-1]-p[-2])]; hit = lambda e: min([a.centroid.distance(Point(e[0])) for _, a, _ in R['area']]+[1e9]); near = [H.distance(Point(e[0])) for e in ends]
        inn = [any(a.contains(Point(e[0]-e[1]/np.hypot(*e[1])*3)) for _, a, _ in R['area']) for e in ends]; e = ends[inn.index(True)] if sum(inn) == 1 else ends[int(np.argmin(near))] if min(near) < 45 else ends[int(np.argmin([hit(e) for e in ends]))]
        v = np.array(e[1]); v = v/np.hypot(*v); A = next((k for k, (_, a, _) in enumerate(R['area']) if a.contains(Point(e[0]-v*12))), None)
        if A is not None: used.add(A)
        todo.append((ref, np.array(e[0], float), v, i))
    for ref, n, v, i in sorted(todo, key=lambda q: q[3]):
        s = np.array([-v[1], v[0]]); best = None      # s: to the right of the nose (x east, z south)
        for h in heads:
            q = np.array(h[0][-1])-n; a, c = q @ v, q @ -s
            if not h[2] and -32 < a < 12 and -2 < c < 26 and (best is None or c+abs(a)*.3 < best[0]): best = (c+abs(a)*.3, h, a)
        pick = (i*2654435761 >> 7) % 100
        if best:
            if pick < 78:
                k = 'long' if pick < 30 else 'narrow'; nose = n+v*(best[2]+SIZE[k][3])
                for back in (0, 3, 6, 9, 13):
                    if put(k, nose-v*back, v, i, best[1][1]): best[1][2] = True; break
        elif pick < 66: put('long' if pick < 20 else 'narrow' if pick < 54 else 'small', n+v*1.5, v, i, lane=True)
    for k, (ref, a, i) in enumerate(R['area']):
        pick = (i*2654435761 >> 7) % 100
        if k in used or pick >= 62: continue
        c = a.centroid; near = shapely.ops.nearest_points(lanes, c)[0]; w = np.array([c.x-near.x, c.y-near.y]); q = np.array(a.minimum_rotated_rectangle.exterior.coords); D = [(q[j+1]-q[j])/np.hypot(*(q[j+1]-q[j])) for j in range(4)]; d = max(D, key=lambda u: u @ w)
        for _, _, l, _ in R['lane']:      # a taxi line that ends on the stand leads the aircraft in
            for e, b in ((l.coords[-1], l.interpolate(max(l.length-15, 0))), (l.coords[0], l.interpolate(min(15, l.length)))):
                if a.contains(Point(e)): u = np.array([e[0]-b.x, e[1]-b.y]); d = u/np.hypot(*u)
        m = [abs((q-np.array([c.x, c.y])) @ d).max()*2, abs((q-np.array([c.x, c.y])) @ np.array([-d[1], d[0]])).max()*2]
        kind = 'wide' if ref[:1] == 'C' and min(m) > 62 else 'jet' if ref[:1] == 'G' or min(m) < 28 else 'small' if min(m) < 36 else 'long' if pick < 18 and m[0] > 47 else 'narrow' if pick < 52 else 'prop'
        n = np.array([c.x, c.y])+d*min(m[0]/2-1.5, SIZE[kind][0]/2+3); put(kind, n, d, i)
    return out, heads


# ---------------------------------------------------------------- the aircraft museum beside the road to Terminal 2
MUSEUM = Polygon([(15543, 8265), (15526, 8246), (15538, 8210), (15559, 8112), (15570, 8085), (15592, 8049), (15600, 8040), (15707, 8116), (15608, 8303), (15592, 8287)])
YARD = Polygon([(15549, 8250), (15556, 8205), (15575, 8130), (15596, 8085), (15634, 8080), (15664, 8112), (15640, 8170), (15606, 8232), (15588, 8262)])      # its concrete, drawn from an aerial photograph
EXTRA = [(YARD, {'aeroway': 'apron', 'surface': 'concrete'}, -51)]
