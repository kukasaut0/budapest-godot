"""Underpasses: where a road or track runs below others, how deep it lies and how its ramps come up again; once for the whole city:
  python dips.py      -> ../budapest_source/city/osm/dip.json   (after flyovers.py; under a minute)
The pieces have the form of flyovers.py with heights below 0 and go through the same class Fly. trench() cuts the ground open over the ramps and
builds floor, walls, cover and portals. Mapped: which ways are tunnels or lie on a lower level, and what crosses them. Guessed: every depth,
slope and wall. Left out: footways and service roads below ground. The tunnel under Castle Hill runs straight from mouth to mouth and has
no room of its own yet; castle.py builds its portals, which are closed."""
import heapq, json, math, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
FILE = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'dip.json'
ROADS = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street'}
TRACKS = {'tram', 'light_rail'}
SLOPE = dict(tram=.065, light_rail=.045, motorway=.06, trunk=.06, primary=.07, secondary=.075)      # others .085
OLD = (197110386, 197315957, 197376889, 138015171, 20407774)      # decks of the inner city; their ends stay at the height of the squares, so what passes below goes down
ROOM, RISE = dict(tram=6.7, light_rail=6.7), 4.5      # metres from a track up to the road on such a deck (others 6.0: headroom 4.2, after the 4.06 m measured under Liberty and 4.04 under Margaret Bridge, and 1.8 of girder); RISE as `camber` in build_data.py
LINE = {156974362}      # tunnels through a hill
OPEN, COVER = .2, .6      # deeper than OPEN the ground is cut; COVER is the thickness of the roof
WIDTH = dict(motorway=14, trunk=13, primary=13, secondary=10.5, tertiary=8.5, unclassified=7, residential=6.5, living_street=6)


def make():
    import blocks, bridges, castle, flyovers as f, cityground as c
    from smallways import HAND
    t0 = time.time(); W = f.ways(); L = [LineString(w['p']) for w in W]; tree = STRtree(L); high = {(q['f'], q['id']) for q in json.loads(f.FILE.read_text())}; up = defaultdict(list); sunk = f.sunken(W, L)
    for q in json.loads(f.FILE.read_text()): up[q['f'], q['id']].append(q)
    hand = shapely.union_all([box(*b) for b in HAND]+[castle.plateau(blocks.HOME, c.proj).buffer(45)]); shapely.prepare(hand)
    H = np.load(blocks.DATA/'city_height.npz'); land = lambda x, z: bridges.cg_height(H, blocks.CELL, x, z); quay = []
    for e in c.elements('a'):
        if e['type'] == 'node' or e['id'] not in OLD: continue
        g = c.area(e); q = max(shapely.get_parts(g), key=lambda q: q.area); a, b = bridges.axis(q); k = dict(a=a, b=b, L=float(np.hypot(*(b-a))), rise=RISE); on = {(round(x, 1), round(z, 1)) for j in tree.query(g, predicate='intersects') if W[j]['br'] for x, z in W[j]['p']}; quay.append((g, bridges.top(k, land), on))
    def below(i):
        """where a way passes under one of the old decks: the height it may have there at most, if it lacks room somewhere"""
        w, out = W[i], []
        for g, y, on in quay:
            if not L[i].intersects(g) or any((round(x, 1), round(z, 1)) in on for x, z in w['p']): continue
            for l in shapely.get_parts(L[i].intersection(g)):
                if l.geom_type == 'LineString' and l.length > 3: out += [(L[i].project(p), y(p.x, p.y)-ROOM.get(w['k'], 6.0), land(p.x, p.y)) for p in (l.interpolate(v) for v in np.arange(0, l.length+3.9, 4))]
        return [q[:2] for q in out] if any(l_-t > .4 for _, t, l_ in out) else []
    ours = lambda w: w['f'] in 'rl' and w['k'] in ROADS | TRACKS; key = lambda p: (round(p[0], 1), round(p[1], 1)); G = defaultdict(list); pts = {}; Q = []; n = Counter(); most = []; spot = {}
    def above(w, p):      # how far the lowest way over p has been lifted already
        o = 0.
        for q in up.get((w['f'], w['id']), []):
            l = LineString(q['p']); o = max(o, float(np.interp(l.project(p), l.project([Point(a) for a in q['p']]), q['o']))) if l.distance(p) < .5 else o
        return o
    for i, w in enumerate(W):
        if not ours(w) or hand.intersects(L[i]) or w['br'] or (w['f'], w['id']) in high: continue
        w['tun'] = w['t'].get('tunnel') == 'yes'; low = []
        if w['under'] and w['t'].get('tunnel', 'no') in ('no', 'yes'):
            for j in tree.query(L[i], predicate='crosses'):
                v = W[j]
                if v['under'] or v['k'] == 'steps': continue
                for p in shapely.get_parts(L[i].intersection(L[j])):
                    if p.geom_type == 'Point' and not any(p.distance(Point(a)) < .3 for a in v['p'] if a in w['p']): low.append((L[i].project(p), above(v, p), j))
        elif not w['under']:
            for j in tree.query(L[i], predicate='crosses'):
                for p in shapely.get_parts(L[i].intersection(L[j])) if W[j]['br'] else ():
                    if p.geom_type == 'Point' and sunk(i, p): low.append((L[i].project(p), above(W[j], p), j))
        need = 6. if w['k'] in TRACKS else 5.4; under = below(i) if not w['under'] else []; w['low'] = low; w['need'] = max(need-min((a for _, a, _ in low), default=0), 0) if w['tun'] else need
        s = sorted({0., L[i].length, *(L[i].project(Point(p)) for p in w['p']), *(q[0] for q in low), *(q[0] for q in under)}); fine = []
        for a, b in zip(s, s[1:]): m = max(math.ceil((b-a)/6), 1); fine += [a+(b-a)*k/m for k in range(m)]
        fine.append(s[-1]); fine = [v for k, v in enumerate(fine) if k == 0 or v-fine[k-1] > 1e-6]; P = [L[i].interpolate(v).coords[0] for v in fine]; own = {key(p) for p in w['p']}; K = [key(p) if key(p) in own else (i, k) for k, p in enumerate(P)]; pts[i] = (fine, P, K); spot.update(zip(K, P)); g = SLOPE.get(w['k'], .085)
        for a, b, d in zip(K, K[1:], np.diff(fine)): G[a].append((b, d*g)); G[b].append((a, d*g))
        if w['tun']: Q += [(-w['need'], k) for k in K]; n['tunnels'] += 1
        else:
            for a, o in under: most.append((o, K[int(np.argmin(np.abs(np.array(fine)-a)))])); n['quays under old bridges'] += 1
            for a, o, _ in low: Q.append((-max(need-o, 0), K[int(np.argmin(np.abs(np.array(fine)-a)))])); n['crossings of lower roads'] += 1
    heapq.heapify(Q); off = {}
    while Q:
        v, p = heapq.heappop(Q)
        if -v <= off.get(p, .01): continue
        off[p] = -v
        for q, d in G[p]:
            if -v-d > off.get(q, .01): heapq.heappush(Q, (v+d, q))
    # quays: an even slope from the highest level possible under the deck up to the ground, whatever bumps the ground has on the way
    heapq.heapify(most); top = {}
    while most:
        v, p = heapq.heappop(most)
        if v >= top.get(p, 1e9) or v > land(*spot[p])+2.5: continue
        top[p] = v
        for q, d in G[p]: heapq.heappush(most, (v+d, q))
    for p, v in top.items():
        if land(*spot[p])-v > .02: off[p] = max(off.get(p, 0.), land(*spot[p])-v)
    near = shapely.union_all([g for g, _, _ in quay]).buffer(150); cap = {}      # a ramp of the bridge that joins a sunken quay: there the quay must be up again, if steeply
    Q = [(0., key(e)) for i, w in enumerate(W) if i not in pts and ours(w) for e in (w['p'][0], w['p'][-1]) if off.get(key(e), 0) > .15 and near.contains(Point(e))]
    while Q:
        v, p = heapq.heappop(Q)
        if v >= cap.get(p, 6.): continue
        cap[p] = v
        for q, d in G[p]: heapq.heappush(Q, (v+d*1.9, q))
    for p, v in cap.items():
        if p in off: off[p] = min(off[p], v)
    out = []; km = Counter()
    for i, (s, P, K) in pts.items():
        w = W[i]; o = np.array([off.get(k, 0.) for k in K]); dn = np.ones(len(o), bool) if w['tun'] else o >= .15; k = 0
        while k < len(o):
            if not dn[k]: k += 1; continue
            m = k
            while m+1 < len(o) and dn[m+1]: m += 1
            a, b = max(k-1, 0), min(m+1, len(o)-1)
            if b > a:
                over = [[round(q, 1), max(WIDTH.get(W[j]['k'], 4), 4)] for q, _, j in w['low'] if s[a] <= q <= s[b]] if not w['tun'] else []
                out.append(dict(f=w['f'], id=w['id'], k=w['k'], span=False, dip=1, tun=int(w['tun']), **({'quay': 1} if not w['tun'] and near.intersects(L[i]) else {}), over=[[round(q-s[a], 1), h] for q, h in over], t={q: v for q, v in w['t'].items() if q not in ('tunnel', 'layer') and not q.startswith(('name:', 'source', 'note'))}, p=[[round(x, 2), round(z, 2)] for x, z in P[a:b+1]], o=[round(-float(v), 2) for v in o[a:b+1]])); km[w['k'], 'tunnel' if w['tun'] else 'ramp'] += (s[b]-s[a])/1000
            k = m+1
    for i, w in enumerate(W):
        if w['id'] in LINE: l = shapely.segmentize(L[i], 7); out.append(dict(f=w['f'], id=w['id'], k=w['k'], span=False, dip=1, line=1, tun=1, over=[], t={q: v for q, v in w['t'].items() if q not in ('tunnel', 'layer') and not q.startswith('name:')}, p=[[round(x, 2), round(z, 2)] for x, z in l.coords], o=[-9.]*len(l.coords)))
    FILE.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); print(dict(n), 'pieces', len(out), {' '.join(k): round(v, 2) for k, v in km.most_common()}, f'{time.time()-t0:.0f} s')
    stuck = [(round(off[key(e)], 1), W[i]['t'].get('name', W[i]['k']), W[i]['id']) for i in range(len(W)) if i not in pts and ours(W[i]) for e in (W[i]['p'][0], W[i]['p'][-1]) if off.get(key(e), 0) > .5]; print('ramps that end at a step:', len(stuck), sorted(stuck, reverse=True)[:8])


def width(q):
    from flyovers import WIDTH as _      # the same rule as in build_data.py
    t = q['t']; num = lambda v: float(m[0]) if (m := __import__('re').findall(r'[\d.]+', str(v or ''))) else None
    if q['k'] in TRACKS: return 3.6
    cls = t.get('highway', ''); base = cls.replace('_link', ''); n = num(t.get('lanes')); return min(max(num(t.get('width')) or (n*3.1+.6 if n else WIDTH.get(base, 6.5)*(.62 if t.get('oneway') == 'yes' else 1)*(.8 if 'link' in cls else 1)), 3.5), 24)


class Trench:
    """open: where the ground is cut away; roof: where it stays, with a room below"""
    def __init__(s, fly, G, plats=()):
        s.fly = fly; g = fly.g; wide = []; s.P = [q for q in fly.P if q.get('dip') and not q.get('line') and q['l'].intersects(g['WORLD'].buffer(40))]; op, ro = [], []
        for q in s.P:
            h = width(q)/2+(.45 if q['k'] not in TRACKS else .3); q['h'] = h; l, S, o = q['l'], q['s'], np.array(q['o']); k = 0; buf = lambda c: LineString(c).buffer(h, cap_style='flat', join_style='mitre', mitre_limit=2)
            deep = np.minimum(o[:-1], o[1:]) < -.06 if q.get('quay') else (o[:-1]+o[1:])/2 < -OPEN
            while k < len(deep):
                if not deep[k]: k += 1; continue
                m = k
                while m+1 < len(deep) and deep[m+1]: m += 1
                (ro if q['tun'] else op).append(buf(q['p'][k:m+2])); wide += [op[-1]] if q.get('quay') else []; k = m+1
            for a, w in q['over']:
                if -np.interp(a, S, o) > 3: ro.append(buf(shapely.ops.substring(l, max(a-w/2-1, 0), min(a+w/2+1, l.length)).coords))
        s.plat = []      # platforms go down with their track
        for p, h in plats:
            near = [q for q in s.P if q['k'] in TRACKS and q['l'].distance(p) < 3 and np.interp(q['l'].project(p.centroid), q['s'], q['o']) < -.4]
            if near: q = min(near, key=lambda q: q['l'].distance(p.centroid)); s.plat.append((p, h, q)); (ro if q['tun'] else op).append(p)
        U = shapely.union_all
        if wide: op.append(U(wide).buffer(5, join_style='mitre').buffer(-5, join_style='mitre'))      # quays under old bridges: no islands of high ground between the lanes
        hs = [b.buffer(.25) for b in G if any(b.intersects(p) for p in op)] if op else []
        s.roof = U(ro).buffer(.02) if ro else Polygon(); s.open = U(op).buffer(1.1, join_style='mitre').buffer(-1.1, join_style='mitre').difference(s.roof) if op else Polygon(); s.house = s.open.intersection(U(hs)).area if hs else 0
        s.open = s.open.difference(U(hs)) if hs else s.open; s.tree = STRtree([q['l'] for q in s.P]); shapely.prepare(s.open)
    def y(s, x, z):
        """height of the floor, from the nearest road or track"""
        p = Point(x, z); best = (9e9, 0)
        for k in s.tree.query(p, predicate='dwithin', distance=16):
            q = s.P[k]; best = min(best, (max(q['l'].distance(p)-q['h'], 0)+.01*q['l'].distance(p), k))
        gr = s.fly.g['ground'](x, z)
        if best[0] > 1e9: return gr
        q = s.P[best[1]]; c = q['l'].interpolate(q['l'].project(p)); return min(s.fly.height(q, c.x, c.y), gr+.02)
    def draw(s, sink, concrete, dark):
        g = s.fly.g; W = g['WORLD']; ground = g['ground']; V = lambda x, y, z: (float(x), float(y), float(z)); polys = g['polys']; F = shapely.union_all([s.open, s.roof]); n = 0
        if F.is_empty: return
        def face(a, b, c, d, out, col):
            k = np.cross(np.subtract(b, a), np.subtract(c, a)); sink.quad(*((a, b, c, d) if np.dot(k, out) < 0 else (a, d, c, b)), col)
        def flat(P, y, up, col):
            x0, z0, x1, z1 = P.bounds
            for x in np.arange(math.floor(x0/8)*8, x1, 8):
                for z in np.arange(math.floor(z0/8)*8, z1, 8):
                    b = box(x, z, x+8, z+8)
                    if not W.intersects(b) or not P.intersects(b): continue
                    for t in g['cdt'](P.intersection(b)):
                        a, b_, c = [V(p[0], y(p[0], p[1]), p[1]) for p in t]; k = np.cross(np.subtract(b_, a), np.subtract(c, a)); sink.tri(*((a, b_, c) if (k[1] < 0) == up else (a, c, b_)), col)
        left = F
        for q in sorted(s.P, key=lambda q: min(q['o'])):      # each road and track has its own floor; what is between them takes the nearest height
            mine = q['l'].buffer(q['h'], cap_style='flat').intersection(left); left = left.difference(mine.buffer(.001))
            on = lambda x, z: min(s.fly.height(q, *q['l'].interpolate(q['l'].project(Point(x, z))).coords[0]), ground(x, z)+.02)-.04
            for p in polys(mine):
                flat(p, on, True, dark)
                if not q.get('quay'): continue
                r = list(shapely.segmentize(p.exterior, 5).coords); sg = 1 if p.exterior.is_ccw else -1      # the next lane may lie lower: close the step
                for a, b in zip(r, r[1:]):
                    if math.dist(a, b) > .05 and W.contains(Point(a)): ya, yb = on(*a), on(*b); face(V(a[0], ya-1.4, a[1]), V(b[0], yb-1.4, b[1]), V(b[0], yb, b[1]), V(a[0], ya, a[1]), ((b[1]-a[1])*sg, 0, -(b[0]-a[0])*sg), dark)
        for p in polys(left): flat(p, lambda x, z: s.y(x, z)-.04, True, dark) if p.area > .05 else None
        busy = shapely.union_all([q['l'].buffer(width(q)/2 if q['k'] not in TRACKS else 1.5, cap_style='flat') for q in s.P])
        for p0, h, q in s.plat:
            tr = [k for k in s.P if k['k'] in TRACKS and k['l'].distance(p0) < 6]
            def top(x, z): k = min(tr, key=lambda k: k['l'].distance(Point(x, z))); c = k['l'].interpolate(k['l'].project(Point(x, z))); return s.fly.height(k, c.x, c.y)+.2+h
            for p in polys(p0.difference(busy).buffer(-.2).buffer(.2, quad_segs=2)):
                flat(p, top, True, concrete); r = list(shapely.segmentize(p.exterior, 5).coords); n_ = 1 if p.exterior.is_ccw else -1
                for a, b in zip(r, r[1:]): ya, yb = top(*a), top(*b); face(V(a[0], ya-1, a[1]), V(b[0], yb-1, b[1]), V(b[0], yb, b[1]), V(a[0], ya, a[1]), ((b[1]-a[1])*n_, 0, -(b[0]-a[0])*n_), concrete) if W.contains(Point(a)) else None
        for p in polys(s.roof): flat(p, lambda x, z: ground(x, z)-COVER, False, concrete)
        for p in polys(F):
            for ring in (p.exterior, *p.interiors):
                cc = list(shapely.segmentize(ring, 5).coords)
                for a, b in zip(cc, cc[1:]):
                    L = math.dist(a, b); m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                    if L < .05 or not W.contains(Point(m)): continue
                    nx, nz = (b[1]-a[1])/L, -(b[0]-a[0])/L
                    if F.contains(Point(m[0]+nx*.1, m[1]+nz*.1)): nx, nz = -nx, -nz      # now away from the road
                    ya, yb, ga, gb = s.y(*a)-.05, s.y(*b)-.05, ground(*a), ground(*b); d = (ga+gb-ya-yb)/2
                    near_ = [s.P[k] for k in s.tree.query(Point(m), predicate='dwithin', distance=14)]; quay = any(q.get('quay') for q in near_)
                    if d < (.07 if quay else .25) or quay and d < 1. and any(q['l'].distance(Point(m)) < q['h']-.35 for q in near_): continue      # no wall across the lanes
                    if s.roof.dwithin(Point(m), .06): face(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], gb-COVER, b[1]), V(a[0], ga-COVER, a[1]), (-nx, 0, -nz), concrete); continue
                    e = .95 if d > 1. else .12; n += L; A, B = (a[0]+nx*.28, a[1]+nz*.28), (b[0]+nx*.28, b[1]+nz*.28)
                    face(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], gb+e, b[1]), V(a[0], ga+e, a[1]), (-nx, 0, -nz), concrete); face(V(A[0], ga-.4, A[1]), V(B[0], gb-.4, B[1]), V(B[0], gb+e, B[1]), V(A[0], ga+e, A[1]), (nx, 0, nz), concrete); face(V(a[0], ga+e, a[1]), V(b[0], gb+e, b[1]), V(B[0], gb+e, B[1]), V(A[0], ga+e, A[1]), (0, 1, 0), concrete)
        edge = s.roof.boundary.intersection(s.open.buffer(.06)); m = 0
        for l in [q for q in getattr(edge, 'geoms', [edge]) if q.geom_type == 'LineString']:      # portals
            cc = list(shapely.segmentize(l, 5).coords)
            for a, b in zip(cc, cc[1:]):
                L = math.dist(a, b); c = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
                if L < .3 or not W.contains(c): continue
                nx, nz = (b[1]-a[1])/L, -(b[0]-a[0])/L; ga, gb = ground(*a), ground(*b); m += 1
                if s.roof.contains(Point(c.x+nx*.1, c.y+nz*.1)): nx, nz = -nx, -nz      # towards the ramp
                A, B = (a[0]-nx*.3, a[1]-nz*.3), (b[0]-nx*.3, b[1]-nz*.3); face(V(a[0], ga-COVER, a[1]), V(b[0], gb-COVER, b[1]), V(b[0], gb+.95, b[1]), V(a[0], ga+.95, a[1]), (nx, 0, nz), concrete); face(V(A[0], ga-.1, A[1]), V(B[0], gb-.1, B[1]), V(B[0], gb+.95, B[1]), V(A[0], ga+.95, A[1]), (-nx, 0, -nz), concrete); face(V(a[0], ga+.95, a[1]), V(b[0], gb+.95, b[1]), V(B[0], gb+.95, B[1]), V(A[0], ga+.95, A[1]), (0, 1, 0), concrete)
        print('underpasses: open m2 %.0f, covered m2 %.0f, walls m %.0f, portal parts %d, inside houses m2 %.0f' % (s.open.area, s.roof.area, n, m, s.house))
    def cut(s, whole):
        """what bake_city.gd needs: ground cells to leave out, triangles in their place, and the outlines"""
        g = s.fly.g; C, x0, z0 = g['CELL'], g['x0'], g['z0']; ground = g['ground']; cells, tri = [], []
        seen = set(); shapely.prepare(whole)
        for p in g['polys'](whole):
            a, b, c, d = p.bounds
            for i in range(int((a-x0)//C), int((c-x0)//C)+1):
                for j in range(int((b-z0)//C), int((d-z0)//C)+1):
                    if (i, j) in seen or not whole.intersects(q := box(x0+i*C, z0+j*C, x0+(i+1)*C, z0+(j+1)*C)): continue
                    seen.add((i, j)); cells.append([i, j]); mine = whole.intersection(q.buffer(.5)); X, Z = x0+i*C, z0+j*C
                    for h in (Polygon([(X, Z), (X+C, Z), (X, Z+C)]), Polygon([(X+C, Z), (X+C, Z+C), (X, Z+C)])):
                        for t in g['cdt'](h.difference(mine)):
                            v = [(x, ground(min(max(x, X+1e-6), X+C-1e-6), min(max(z, Z+1e-6), Z+C-1e-6)), z) for x, z in t]; k = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])); tri += v if k[1] < 0 else [v[0], v[2], v[1]]
        return dict(cells=cells, tri=[round(float(v), 3) for p in tri for v in p], open=[[round(v, 2) for q in p.exterior.coords[:-1] for v in q] for p in g['polys'](whole)])


if __name__ == '__main__': make()
