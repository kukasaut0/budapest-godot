"""Bridges, flyovers and footbridges away from the Danube, with their ramps, worked out once for the whole city:
  python flyovers.py      -> ../budapest_source/city/osm/fly.json   (after mapdata.py, cityground.py and bridges.py; about a minute)
Roads, tracks and paths form one net. Where a bridge crosses something it gets the height it needs; from there the height runs out along the net
as steeply as each kind of way allows, so level crossings stay level. Heights are metres above the ground, so core and blocks can use their own.
Mapped: which ways are bridges and what they cross. Guessed: every height, slope, pier and the shape of ramps. Some real underpasses, where the
lower road dips, become bridges over a level road."""
import heapq, json, math, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
FILE = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'fly.json'
SLOPE = dict(motorway=.045, trunk=.045, primary=.055, secondary=.06, tertiary=.065, tram=.05, rail=.03, light_rail=.035, narrow_gauge=.04, disused=.03, steps=.55, footway=.11, cycleway=.07, path=.12, service=.08, pedestrian=.1, track=.1)
SKIP = {'proposed', 'construction', 'abandoned', 'razed', 'platform', 'platform_edge', 'subway', 'corridor', 'elevator', 'funicular', 'miniature', 'preserved', 'raceway', 'bus_stop', 'rest_area', 'services', 'depot', 'signal_box', 'ventilation_shaft', 'turntable', 'traverser', 'station', 'monorail'}
LOW = .15      # below this a ramp counts as ground
STEEP = dict(rail=1.5, light_rail=1.6, tram=1.7, narrow_gauge=1.6)      # how much steeper a ramp may be (others: twice) where it leaves a road that must first pass under the bridge


def ways():
    import cityground as c
    W, seen = [], set()
    for f in 'rlw':
        for e in c.elements(f):
            t = e['tags']; k = (t.get('highway') or t.get('railway') or '').replace('_link', '')
            if e['type'] != 'way' or not k or k in SKIP or e['id'] in seen or len(e.get('geometry') or []) < 2 or t.get('area') == 'yes' or t.get('indoor') == 'yes' or t.get('aeroway') == 'jet_bridge': continue
            if f == 'r' and 'aerialway' in t: continue
            seen.add(e['id']); under = t.get('tunnel', 'no') != 'no' or '-' in t.get('layer', ''); m = str(t.get('layer', '')).split(';')[0]
            p = [c.proj(q['lat'], q['lon']) for q in e['geometry']]; p = [p[0]]+[b for a, b in zip(p, p[1:]) if a != b]
            if len(p) > 1: W.append(dict(f=f, id=e['id'], t=t, k=k, p=p, under=under, br=t.get('bridge', 'no') != 'no' and not under, layer=int(m) if m.lstrip('-').isdigit() else 1 if t.get('bridge', 'no') != 'no' else 0))
    return W


def sunken(W, L):
    """asks whether way j already lies low at p, because it runs into an underpass there (dips.py)"""
    low = [i for i, w in enumerate(W) if w['t'].get('tunnel') == 'yes' and w['f'] in 'rl' and w['k'] in SLOPE and w['k'] not in ('footway', 'path', 'steps', 'cycleway', 'service', 'rail')]; T = STRtree([L[i] for i in low]); ends = {(round(e[0], 1), round(e[1], 1)) for i in low for e in (W[i]['p'][0], W[i]['p'][-1])}
    return lambda j, p: W[j]['f'] in 'rl' and any((round(e[0], 1), round(e[1], 1)) in ends for e in (W[j]['p'][0], W[j]['p'][-1])) and len(T.query(p, predicate='dwithin', distance=35)) > 0


def make():
    import blocks, castle, bridges, cityground as c
    from smallways import HAND
    t0 = time.time(); W = ways(); rail = lambda w: w['k'] in ('rail', 'light_rail', 'tram', 'narrow_gauge', 'disused'); wire = lambda w: w['k'] == 'tram' or w['t'].get('electrified') == 'contact_line'
    H = np.load(blocks.DATA/'city_height.npz'); h, X0, Z0 = H['h'], float(H['x0']), float(H['z0']); C = blocks.CELL
    def ground(x, z): u, v = min(max((x-X0)/C, 0), h.shape[1]-1.01), min(max((z-Z0)/C, 0), h.shape[0]-1.01); i, j = int(u), int(v); u -= i; v -= j; return float((h[j, i]*(1-u)+h[j, i+1]*u)*(1-v)+(h[j+1, i]*(1-u)+h[j+1, i+1]*u)*v)
    new = json.loads(Path(bridges.__file__).with_name('bridges.json').read_text()); danube = {197110386, 197315957, 197376889, 138015171, 20407774}      # these have decks of their own
    deck = shapely.union_all([c.area(e) for e in c.elements('a') if e['type'] != 'node' and e['id'] in danube]).buffer(3); hand = shapely.union_all([shapely.box(*b) for b in HAND]+[castle.plateau(blocks.HOME, c.proj).buffer(45)]); shapely.prepare(deck); shapely.prepare(hand)
    wide = [(bridges.trim(e['id'], c.area(e)), new[str(e['id'])]) for e in c.elements('a') if e['type'] != 'node' and str(e['id']) in new]
    L = [LineString(w['p']) for w in W]; tree = STRtree(L); held = {int(i): q for a, q in wide for i in tree.query(a, predicate='intersects') if bridges.on(a, L[i], W[i])}; B = [i for i, w in enumerate(W) if w['br'] and i not in held and not (deck.intersects(L[i]) and L[i].intersection(deck).length > .5*L[i].length) and not hand.intersects(L[i])]; isb = set(B); sunk = sunken(W, L); over = defaultdict(list); n = 0
    for i in B:
        for j in tree.query(L[i], predicate='crosses'):
            w, v = W[i], W[j]
            if v['under'] or v['layer'] >= w['layer'] and v['br'] or v['id'] == w['id']: continue
            q = L[i].intersection(L[j])
            for p in shapely.get_parts(q):
                if p.geom_type != 'Point': continue
                s = L[i].project(p)
                if sunk(j, p): continue
                if any(p.distance(Point(e)) < .5 for e in (v['p'][0], v['p'][-1])) and any(p.distance(Point(e)) < .5 for e in w['p']): continue
                need = (6.95 if wire(v) else 5.7) if rail(v) else 3.3 if v['k'] in ('footway', 'path', 'cycleway', 'steps', 'track', 'pedestrian') else 4.9; need -= .4 if w['f'] == 'w' else 0; over[i].append((s, need, j)); n += 1
    # the net: points every 12 m at most, joined where the map shares a point
    key = lambda p: (round(p[0], 1), round(p[1], 1)); G = defaultdict(list); pts = {}
    for i, w in enumerate(W):
        if w['under'] or i in held or deck.intersects(L[i]) or hand.intersects(L[i]): pts[i] = None; continue
        s = {0., L[i].length, *(L[i].project(Point(p)) for p in w['p']), *(q[0] for q in over.get(i, []))}; s = sorted(s); fine = []
        for a, b in zip(s, s[1:]):
            m = max(math.ceil((b-a)/12), 1); fine += [a+(b-a)*k/m for k in range(m)]
        fine.append(s[-1]); fine = [v for k, v in enumerate(fine) if k == 0 or v-fine[k-1] > 1e-6]; P = [L[i].interpolate(v).coords[0] for v in fine]; g = SLOPE.get(w['k'], .07); g2 = g*STEEP.get(w['k'], 2.) if w['k'] != 'steps' else g; own = {key(p) for p in w['p']}; K = [key(p) if key(p) in own else (i, k) for k, p in enumerate(P)]; pts[i] = (fine, P, K)      # points between those of the map belong to this way alone, or a road below would hang on the bridge
        for a, b, d in zip(K, K[1:], np.diff(fine)): G[a].append((b, d*g, d*g2)); G[b].append((a, d*g, d*g2))
    base = {}      # where a way leaves the deck of a Danube bridge it starts at the height of the deck
    for i, q in held.items():
        y = bridges.top(q, ground)
        for p in W[i]['p']:
            if key(p) in G and y(*p)-ground(*p) > LOW: base[key(p)] = y(*p)-ground(*p)
    print('ways leave Danube bridges at', len(base), 'points, highest', sorted((round(v, 1) for v in base.values()), reverse=True)[:12])
    def spread(Q, k):
        """heights run out along the net from the points in Q; k = 1 at the usual slopes, 2 at the steepest"""
        new = {}; Q = list(Q); heapq.heapify(Q)
        while Q:
            v, p = heapq.heappop(Q)
            if -v <= new.get(p, .01): continue
            new[p] = -v
            for e in G[p]:
                if -v-e[k] > new.get(e[0], .01): heapq.heappush(Q, (v+e[k], e[0]))
        return new
    near = lambda j, p: [pts[j][2][q] for q in {max(int(np.searchsorted(pts[j][0], x))-1, 0) for x in (L[j].project(p),)} | {min(int(np.searchsorted(pts[j][0], L[j].project(p))), len(pts[j][2])-1)}]      # the points of the net on both sides
    stay = {}      # what passes below should stay on the ground there, even if a ramp joins it to the bridge
    for i, o in over.items():
        for s, _, j in o:
            if pts[j] is not None and not W[j]['br']:
                for k in near(j, L[i].interpolate(s)): stay[k] = min(stay.get(k, 9), .5)
    for a, q in wide:
        y = bridges.top(q, ground)
        for j in tree.query(a, predicate='intersects'):
            if pts[j] is None or W[j]['br']: continue
            for l in shapely.get_parts(L[j].intersection(a)):
                if l.geom_type != 'LineString' or l.length < 3: continue
                for v in np.arange(0, l.length+3.9, 4):
                    e = l.interpolate(v); lift = max(y(e.x, e.y)-ground(e.x, e.y)-bridges.NEED.get(W[j]['k'], 4.7), .5)
                    for k in near(j, e): stay[k] = min(stay.get(k, 9), lift) if k not in base else 99.
    room = {}; Q = [(v, k) for k, v in stay.items() if v < 99]; heapq.heapify(Q)
    while Q:
        v, p = heapq.heappop(Q)
        if v >= room.get(p, 12.): continue
        room[p] = v
        for e in G[p]: heapq.heappush(Q, (v+e[2], e[0]))
    off = {}
    for turn in range(3):      # a bridge over a bridge stands on what the lower one came out at
        Q = [(-v, k) for k, v in base.items()]
        for i, o in over.items():
            if pts[i] is None: continue
            for s, need, j in o:
                below = 0.
                if pts[j] is not None: x = L[j].project(L[i].interpolate(s)); below = float(np.interp(x, pts[j][0], [off.get(p, 0) for p in pts[j][2]]))
                Q.append((-(need+(below if W[j]['br'] else min(below, 1.))), pts[i][2][int(np.argmin(np.abs(np.array(pts[i][0])-s)))]))
        easy, least = spread(Q, 1), spread(Q, 2); off = {p: max(least.get(p, 0.), min(v, room.get(p, 99.))) for p, v in easy.items()}
    out = []
    for i, w in enumerate(W):
        if pts[i] is None: continue
        s, P, K = pts[i]; o = np.array([off.get(p, 0.) for p in K])
        if i in isb:      # a deck runs straight from end to end, whatever the ground does below
            g = np.array([ground(*p) for p in P]); y = g+o; hull = []
            for a in zip(s, y):      # one arch from end to end over the highest points
                while len(hull) > 1 and (hull[-1][1]-hull[-2][1])*(a[0]-hull[-2][0]) <= (a[1]-hull[-2][1])*(hull[-1][0]-hull[-2][0]): hull.pop()
                hull.append(a)
            o = np.maximum(np.interp(s, *zip(*hull))-g, 0)
        elif o.max() < LOW: continue
        # cut where the ramp reaches the ground
        up = o >= LOW if i not in isb else np.ones(len(o), bool); k = 0
        while k < len(o):
            if not up[k]: k += 1; continue
            m = k
            while m+1 < len(o) and up[m+1]: m += 1
            a, b = max(k-1, 0), min(m+1, len(o)-1)
            if b > a:
                l = shapely.segmentize(LineString([P[q] for q in range(a, b+1)]), 7); ss = np.array([s[a]+l.project(Point(p)) for p in l.coords]); ss = np.maximum.accumulate(ss); out.append(dict(f=w['f'], id=w['id'], k=w['k'], span=i in isb, t={q: v for q, v in w['t'].items() if not q.startswith(('name:', 'source', 'note'))}, p=[[round(x, 2), round(z, 2)] for x, z in l.coords], o=[round(float(v), 2) for v in np.interp(ss, s, o)]))
            k = m+1
    FILE.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); km = defaultdict(float); top = defaultdict(list)
    for q in out: km[q['f'], q['k'], q['span']] += LineString(q['p']).length/1000; top[q['f'], q['span']].append((max(q['o']), q['id'], q['t'].get('name')))
    print('bridges', len(B), 'crossings', n, 'pieces', len(out), f'{FILE.stat().st_size/1e6:.1f} MB, {time.time()-t0:.0f} s'); print({f'{k[1]}{" bridge" if k[2] else " ramp"}': round(v, 1) for k, v in sorted(km.items(), key=lambda q: -q[1])[:22]})
    for k, v in top.items(): print(k, 'highest', sorted(v, key=lambda q: -q[0])[:4])


CONCRETE, DARK, PAVE, ROAD, RAIL, GRASS = (.60, .59, .56), (.40, .39, .37), (.50, .48, .45), (.36, .36, .36), (.40, .37, .33), (.30, .38, .17)
PAINT = (.27, .37, .48), (.20, .50, .28)      # of steel footbridges
PLATE = (.205, .32, .22), (.23, .36, .25), (.33, .33, .31)      # of railway girders; props.gdshader takes greens with less red than .19 for glass
WIDTH = dict(service=4.4, cycleway=2.8, footway=2.6, path=2., track=3., steps=2.4)
class Fly:
    """what build_data.py, railways.py and smallways.py need: the raised pieces, what is left of each way, and the decks"""
    def __init__(s, g):
        s.g = g; s.P = []; shapely.prepare(g['WORLD'])
        for q in json.load(open(FILE))+json.load(open(FILE.with_name('dip.json'))):      # dips.py: the same downwards
            l = LineString(q['p'])
            if l.length > .3: q['l'] = l; q['s'] = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(q['p']), axis=0).T))]); q['w'] = 0; s.P.append(q)
        s.tree = STRtree([q['l'] for q in s.P])
    def of(s, f): return [q for q in s.P if q['f'] in f and q['l'].intersects(s.g['WORLD'])]
    def rest(s, l, f):
        """the parts of a way that stay on the ground"""
        cut = []
        if l.is_closed and any(s.P[k]['f'] == f and abs(s.P[k]['l'].length-l.length) < .5 and l.hausdorff_distance(s.P[k]['l']) < .3 for k in s.tree.query(l, predicate='dwithin', distance=.25)): return []      # a ring lifted whole: its ends are one point
        for k in s.tree.query(l, predicate='dwithin', distance=.25):
            q = s.P[k]
            if q['f'] != f: continue
            c = q['l'].coords; a, b = l.project(Point(c[0])), l.project(Point(c[-1])); m = q['l'].interpolate(.5, normalized=True)
            if abs(b-a) > .3 and l.distance(m) < .3 and l.distance(Point(c[0])) < .3 and l.distance(Point(c[-1])) < .3: cut.append((min(a, b), max(a, b)))
        if not cut: return [l]
        out, at = [], 0.
        for a, b in sorted(cut)+[(l.length, l.length)]:
            if a-at > .3: out.append(shapely.ops.substring(l, at, a))
            at = max(at, b)
        return [p for p in out if p.geom_type == 'LineString']
    def height(s, q, x, z):
        if q.get('line'): f = s.g.get('far_ground', s.g['ground']); a, b = (f(*q['p'][k]) for k in (0, -1)); return a+(b-a)*q['l'].project(Point(x, z))/q['l'].length
        return s.g['ground'](x, z)+float(np.interp(q['l'].project(Point(x, z)), q['s'], q['o']))
    def steel(s):
        """footbridges over railways that stand alone (no road deck beside them: those are the pavements of road bridges) and are not mapped as concrete: lattice girders, blue or green by lot"""
        road = STRtree([q['l'] for q in s.P if q['f'] in 'rt' and q['span']] or [Point(9e9, 9e9)]); C = [q for q in s.P if q['f'] == 'w' and q['span'] and q['k'] in ('footway', 'path') and q['l'].length > 11 and q['l'].intersects(s.g['WORLD']) and not q.get('dip')]
        C = [q for q in C if not {q['t'].get('surface'), q['t'].get('material')} & {'concrete', 'paving_stones', 'reinforced_concrete', 'concrete:plates'} and sum(len(road.query(q['l'].interpolate(v, normalized=True), predicate='dwithin', distance=11)) > 0 for v in (.2, .4, .6, .8)) < 2]
        if not C: return {}
        import blocks
        T = STRtree([LineString([blocks.proj(a['lat'], a['lon']) for a in e['geometry'] if a]) for e in json.load(open(blocks.MAP/'l.json'))['elements'] if e['type'] == 'way' and e['tags'].get('railway') == 'rail' and len(e.get('geometry') or []) > 1]); D = {id(q): PAINT[q.get('id', 0) % 5 > 2] for q in C if len(T.query(q['l'], predicate='crosses'))}; at = [q for q in C if id(q) in D]
        for _ in range(4):      # the stairs that lead to them, over their landings
            for q in s.P:
                if id(q) in D or q['f'] != 'w' or q['span'] or q.get('dip') or not (q['k'] == 'steps' or q['l'].length < 9): continue
                for w in at:
                    if any(o > 1.5 and w['l'].distance(Point(e)) < 1.6 for e, o in ((q['p'][0], q['o'][0]), (q['p'][-1], q['o'][-1]))): D[id(q)] = D[id(w)]; at.append(q); break
        return D
    def girders(s):
        """railway bridges: two of three have riveted steel girders, the others are concrete (guessed unless mapped); tracks side by side share one kind. After photographs of the Circle Railway"""
        C = [q for q in s.P if q['span'] and not q.get('dip') and (q['f'] == 'l' or q['k'] in ('light_rail', 'narrow_gauge')) and q['k'] != 'tram']
        if not C: return {}
        T = STRtree([q['l'] for q in C]); root = list(range(len(C)))
        def find(i):
            while root[i] != i: root[i] = root[root[i]]; i = root[i]
            return i
        for a, b in T.query([q['l'] for q in C], predicate='dwithin', distance=9).T: a, b = find(a), find(b); root[max(a, b)] = min(a, b)
        low = {}
        for i, q in enumerate(C): r = find(i); low[r] = min(low.get(r, 1 << 60), q.get('id', 0))
        out = {}
        for i, q in enumerate(C):
            k = low[find(i)] % 9; stone = 'concrete' in str(q['t'].get('material'))+str(q['t'].get('bridge:material')); out[id(q)] = None if stone or k > 5 else PLATE[k % 3]
        return out
    def draw(s, lines, build_t):
        """decks, walls, slopes, parapets and piers. lines: [(line, half width)] of what stays on the ground"""
        g = s.g; ground = g['ground']; sink = g['Sink'](); low = STRtree([l for l, _ in lines]); half = np.array([w for _, w in lines]); W = g['WORLD']
        def face(a, b, c, d, out, col):      # seen from the side that out points to
            n = np.cross(np.subtract(b, a), np.subtract(c, a)); sink.quad(*((a, b, c, d) if np.dot(n, out) < 0 else (a, d, c, b)), col)
        def post(x, z, y0, y1, r, col):
            c = [(x-r, z-r), (x+r, z-r), (x+r, z+r), (x-r, z+r)]
            for (a, b), (e, f) in zip(c, c[1:]+c[:1]): face((a, y0, b), (e, y0, f), (e, y1, f), (a, y1, b), ((a+e)/2-x, 0, (b+f)/2-z), col)
        for q in s.P:
            r, t = q['f'], q['k']; small = r == 'w'; rail = r == 'l' or t in ('tram', 'light_rail', 'narrow_gauge'); q['w'] = q['w'] or (3.6 if rail else WIDTH.get(t, 2.4) if small else 6.5); q['hw'] = q['w']/2+(.35 if small else .9 if rail else 1.7 if t in ('primary', 'secondary', 'tertiary', 'trunk') else 1.1)
        import clearway; road = clearway.streets(g['roads'])
        for q in s.P:      # stairs that come down to a street: their line goes on to its middle, the first step lies at the kerb
            if q['f'] != 'w' or q['k'] != 'steps' or q['span'] or q.get('dip') or len(q['p']) < 2: continue
            for e in (0, -1):
                if q['o'][e] > .6 or q['l'].length < 4: continue
                z = road.near(Point(q['p'][e]), .3).buffer(.3); L = q['l'].length
                if z.is_empty or not z.contains(Point(q['p'][e])): continue
                r = [p for p in clearway.parts(q['l'].difference(z)) if p.distance(Point(q['p'][-1-e if e else -1])) < .01]
                if not r or r[0].length < .5*L:      # it runs along the street, inside the kerb: the whole flight moves beside it
                    if not (m_ := road.near(q['l'], q['hw']+.2)).is_empty:
                        b = m_.boundary; c = q['l'].interpolate(.5, True); h = b.interpolate(b.project(c)); v = np.array([h.x-c.x, h.y-c.y])*(1 if m_.contains(c) else -1); w = np.hypot(*v); w_ = w*(1 if m_.contains(c) else -1)+q['hw']+.2
                        if .02 < w and .05 < w_ < 3.5: q['p'] = [tuple(np.array(p[:2])+v/w*w_) for p in q['p']]; q['l'] = LineString(q['p'])
                    break
                c = LineString(q['p']); f = r[0].length/L; at = np.array(q['s'])/q['s'][-1]; v = 1-f+at*f if e == 0 else at*f; P = [c.interpolate(float(u), True).coords[0][:2] for u in v]; q['p'] = [tuple(p) for p in P]; q['l'] = LineString(P); q['s'] = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))]
        near = STRtree([q['l'] for q in s.P]); n = Counter(); steel = s.steel(); train = s.girders()
        def bar(a, b, r, col, out):      # flat iron in the plane of the girder, seen from both sides, and its upper edge
            a, b, o = np.array(a, float), np.array(b, float), np.array(out, float); d_ = b-a; w_ = np.cross(d_/max(np.linalg.norm(d_), 1e-6), o); w_ = w_/max(np.linalg.norm(w_), 1e-6)*r; w_ = w_ if w_[1] >= 0 else -w_
            for sd in (1, -1): h_ = o*sd*r*.7; face(tuple(a+h_-w_), tuple(b+h_-w_), tuple(b+h_+w_), tuple(a+h_+w_), tuple(o*sd), col)
            if abs(d_[1]) < np.linalg.norm(d_)*.5: h_ = o*r*.7; face(tuple(a-h_+w_), tuple(b-h_+w_), tuple(b+h_+w_), tuple(a+h_+w_), (0, 1, 0), col)
        for i, q in enumerate(s.P):
            if q.get('dip') or not q['l'].intersects(W): continue
            P = np.array(q['p']); small = q['f'] == 'w'; rail = q['f'] == 'l' or q['k'] in ('tram', 'light_rail', 'narrow_gauge'); hw = q['hw']; y = np.array([ground(*p) for p in P])+q['o']; d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; m = np.column_stack([-d[:, 1], d[:, 0]]); A, Z = P-m*hw, P+m*hw; top = .23 if small else .14 if not rail else .22; col = PAVE if small or not rail else RAIL; col = ROAD if small and q['k'] == 'service' else col; thick = .45 if small else .95; V = lambda p, h: (float(p[0]), float(h), float(p[1]))
            iron = steel.get(id(q)); thick = .30 if iron else thick; airy = iron and not q['span']; n['steel footbridges'] += bool(iron and q['span']); n['steel stairs'] += bool(airy)
            for k in range(len(P)-1):
                if not W.contains(Point((P[k]+P[k+1])/2)): continue
                ya, yb = y[k]+top, y[k+1]+top; high = (q['o'][k]+q['o'][k+1])/2; N = round(abs(yb-ya)/.165) if q['k'] == 'steps' else 0
                if N:      # treads and fronts between two strings, with a handrail
                    at = lambda E, v, h: V(E[k]+(E[k+1]-E[k])*v, h); sd = np.sign(yb-ya)*d[k]
                    for j in range(N):
                        a, b = j/N, (j+1)/N; h = ya+(yb-ya)*(b if yb > ya else a); lo = a if yb > ya else b; face(at(A, a, h), at(A, b, h), at(Z, b, h), at(Z, a, h), (0, 1, 0), PAVE); face(at(A, lo, h), at(Z, lo, h), at(Z, lo, h-abs(yb-ya)/N), at(A, lo, h-abs(yb-ya)/N), (-sd[0], 0, -sd[1]), DARK)
                    n['treads'] += N; ya += .19; yb += .19
                    for E, sg in ((A, -1), (Z, 1)):
                        o = m[k]*sg; I = [E[i]-m[i]*sg*.12 for i in (k, k+1)]; face(V(I[0], ya), V(I[1], yb), V(E[k+1], yb), V(E[k], ya), (0, 1, 0), CONCRETE); face(V(I[0], ya), V(I[1], yb), V(I[1], yb-.36), V(I[0], ya-.36), (-o[0], 0, -o[1]), CONCRETE)
                        if high > .6: [face(V(E[k], ya+u), V(E[k+1], yb+u), V(E[k+1], yb+u+.05), V(E[k], ya+u+.05), (o[0], 0, o[1]), iron or DARK) for u in (.45, .85)]; post(*E[k], ya-.1, ya+.9, .025, iron or DARK)
                else: face(V(A[k], ya), V(A[k+1], yb), V(Z[k+1], yb), V(Z[k], ya), (0, 1, 0), col)
                if q['span'] or airy and high > .9: face(V(A[k], ya-thick), V(A[k+1], yb-thick), V(Z[k+1], yb-thick), V(Z[k], ya-thick), (0, -1, 0), DARK)
                for E, sg in ((A, -1), (Z, 1)):
                    e = (E[k]+E[k+1])/2; o = (m[k]+m[k+1])/2*sg; pt = Point(e+o*.25); ym = (ya+yb)/2; out = (o[0], 0, o[1])
                    if any(j != i and s.P[j]['l'].distance(pt) < s.P[j]['hw'] and abs(s.height(s.P[j], pt.x, pt.y)-ym) < 1.3 for j in near.query(pt, predicate='dwithin', distance=14)): continue      # the next deck joins here
                    if q['span'] or airy and high > .9: ga, gb = ya-thick, yb-thick
                    else:
                        ga, gb = ground(*E[k])-.3, ground(*E[k+1])-.3; f = e+o*max(high, 0)*1.5
                        if rail and high > .3 and not len(low.query(LineString([e+o*.3, f]).buffer(3), predicate='intersects')) and not len(build_t.query(LineString([e, f]).buffer(1), predicate='intersects')) and not any(j != i and not (s.P[j]['l'].distance(Point(e)) < .1) for j in near.query(LineString([e+o*.5, f]), predicate='dwithin', distance=2.)):      # grass slope
                            fa, fb = E[k]+m[k]*sg*max(q['o'][k], 0)*1.5, E[k+1]+m[k+1]*sg*max(q['o'][k+1], 0)*1.5; face(V(E[k], ya), V(E[k+1], yb), V(fb, ground(*fb)-.1), V(fa, ground(*fa)-.1), (o[0], 1, o[1]), GRASS); sink.mark(len(sink.v)-6, .62); n['slopes'] += 1; continue      # .62: turf of the season, props.gdshader
                    face(V(E[k], ya), V(E[k+1], yb), V(E[k+1], gb), V(E[k], ga), out, iron or CONCRETE); n['walls'] += 1
                    if high > 1. and q['k'] != 'steps' and not (rail and not q['span']):      # parapet
                        h = 1.05 if small else .9; I = [E[j]-m[j]*sg*(.08 if small else .22) for j in (k, k+1)]; gaps = []; L = max(float(np.hypot(*(E[k+1]-E[k]))), .01); u = (E[k+1]-E[k])/L
                        for j in near.query(LineString([P[k], P[k+1]]), predicate='dwithin', distance=hw+.7):      # open where a flight of stairs or another way joins on this side
                            w = s.P[j]
                            if j == i or w.get('dip'): continue
                            for a, b in ((0, 1), (-1, -2)):
                                c, c2 = np.array(w['p'][a]), np.array(w['p'][b])
                                if np.dot(c2-P[k], o) < .3 or np.dot(c-P[k], o) > hw+.7 or abs(np.dot((c2-c)/max(np.hypot(*(c2-c)), .01), u)) > .92 or abs(s.height(w, *c)-ym) > 1.2: continue
                                v = float(np.dot(c-E[k], u)); x = (c2-c)/max(np.hypot(*(c2-c)), .01); side = max(abs(float(np.dot(x, o))), .35); v += float(np.dot(x, u))/side*max(hw-float(np.dot(c-P[k], o)), 0); gaps.append(((v-w['hw']/side)/L, (v+w['hw']/side)/L))
                        at_ = 0.; runs = []
                        for a, b in sorted(gaps)+[(1., 1.)]:
                            if min(a, 1)-at_ > .01: runs.append((at_, min(a, 1)))
                            at_ = max(at_, b)
                        n['parapet gaps'] += len(gaps)
                        if iron:
                            for a, b in runs:
                                F0, F1 = E[k]+(E[k+1]-E[k])*a+o*.03, E[k]+(E[k+1]-E[k])*b+o*.03; y0, y1 = ya+(yb-ya)*a, ya+(yb-ya)*b; J = max(round(L*(b-a)/1.9), 1); at = lambda v, h_: V(F0+(F1-F0)*v, y0+(y1-y0)*v+h_)
                                for h_, r in ((1.32, .075), (-.36, .085), (.12, .03), (.72, .022)): bar(at(0, h_), at(1, h_), r, iron, out)
                                for j in range(J+1): bar(at(j/J, -.36), at(j/J, 1.32), .05, iron, out)
                                for j in range(J): bar(at((j+j % 2)/J, -.36), at((j+1-j % 2)/J, 1.32), .04, iron, out)
                            continue
                        if id(q) in train:      # an open railing, on steel bridges on a narrow walk outside the girder
                            c_ = train[id(q)]; back = (-o[0], 0, -o[1]); up, dn = (0, 1, 0), (0, -1, 0); n['railway girders' if c_ else 'railway railings'] += 1
                            for a, b in runs:
                                F0, F1 = E[k]+(E[k+1]-E[k])*a, E[k]+(E[k+1]-E[k])*b; y0, y1 = ya+(yb-ya)*a, ya+(yb-ya)*b; Lr = L*(b-a); at = lambda v, h_, w_=0.: V(F0+(F1-F0)*v+o*w_, y0+(y1-y0)*v+h_)
                                def strip(h0, w0, h1, w1, to, col_): face(at(0, h0, w0), at(1, h0, w0), at(1, h1, w1), at(0, h1, w1), to, col_)
                                if c_:
                                    lo = -thick; strip(.55, .03, lo, .03, out, c_); strip(.55, -.05, 0, -.05, back, c_)
                                    for h_ in (.55, lo+.06): strip(h_, .20, h_, -.20 if h_ > 0 else .03, up, c_); strip(h_, .20, h_-.06, .20, out, c_); strip(h_-.06, .20, h_-.06, -.20 if h_ > 0 else .03, dn, c_)
                                    J = max(round(Lr/1.5), 1); along = (F1-F0)/max(Lr, .01)
                                    for j in range(J+1):
                                        for sg_ in (1, -1): face(at(j/J, .49, .03), at(j/J, .49, .16), at(j/J, lo+.06, .16), at(j/J, lo+.06, .03), (along[0]*sg_, 0, along[1]*sg_), c_)
                                    strip(-.02, .20, -.02, .80, up, DARK); strip(-.08, .20, -.08, .80, dn, c_); strip(-.02, .80, -.08, .80, out, c_); w_, h0 = .77, -.02
                                else: strip(.22, .02, 0, .02, out, CONCRETE); strip(.22, -.24, 0, -.24, back, CONCRETE); strip(.22, .02, .22, -.24, up, CONCRETE); w_, h0 = -.11, .22
                                J = max(round(Lr/2.), 1); c_ = c_ or (.36, .38, .37)
                                for j in range(J+1): bar(at(j/J, h0, w_), at(j/J, 1.12, w_), .03, c_, out)
                                for h_ in (1.12, .78, .46): bar(at(0, h_, w_), at(1, h_, w_), .028 if h_ > 1 else .018, c_, out)
                            continue
                        for a, b in runs: Ea, Eb, Ia, Ib = (F[0]+(F[1]-F[0])*v for F, v in (((E[k], E[k+1]), a), ((E[k], E[k+1]), b), (I, a), (I, b))); y0, y1 = ya+(yb-ya)*a, ya+(yb-ya)*b; face(V(Ea, y0+h), V(Eb, y1+h), V(Eb, y1), V(Ea, y0), out, CONCRETE); face(V(Ia, y0+h), V(Ib, y1+h), V(Ib, y1), V(Ia, y0), (-o[0], 0, -o[1]), CONCRETE); face(V(Ea, y0+h), V(Eb, y1+h), V(Ib, y1+h), V(Ia, y0+h), (0, 1, 0), CONCRETE)
            if id(q) in train and (q['t'].get('bridge:structure') == 'truss' or q.get('id') == 8049444):      # girders above the track: lattice, or the white arch of the Circle Railway by Hamzsabegi ut
                Ln = q['l'].length; arch = q.get('id') == 8049444; J = max(round(Ln/(6.5 if arch else 4.6)), 4); J += J % 2; c_ = (.80, .82, .82) if arch else train[id(q)] or PLATE[2]; r = .30 if arch else .17
                foot = [np.array(q['l'].interpolate(Ln*j/J).coords[0]) for j in range(J+1)]; e_ = foot[-1]-foot[0]; e_ = e_/max(np.hypot(*e_), .01); side = np.array([-e_[1], e_[0]]); lift = [Ln/6.5*(1-(2*j/J-1)**2) if arch else 0. if j in (0, J) else 5.6 for j in range(J+1)]; yy = [float(np.interp(Ln*j/J, q['s'], y))+top for j in range(J+1)]
                if W.contains(Point(foot[J//2])):
                    for sg in (-1, 1):
                        B = [V(f+side*sg*(hw-.15), h+.25) for f, h in zip(foot, yy)]; U = [(b[0], b[1]+l_, b[2]) for b, l_ in zip(B, lift)]; out = (side[0], 0, side[1]); n['trusses and arches'] += 1
                        for j in range(J):
                            bar(B[j], B[j+1], r, c_, out); bar(U[j], U[j+1], r*1.2, c_, out)
                            if 0 < j: bar(B[j], U[j], r*.6, c_, out)
                            if 0 < j < J-1: bar(*((B[j], U[j+1]) if j < J/2 else (U[j], B[j+1])), r*.6, c_, out)
                    for j in range(1, J):      # ties overhead, where a train passes under them
                        if lift[j] > 5.4: a, b = (V(foot[j]+side*sg*(hw-.15), yy[j]+.25+lift[j]) for sg in (-1, 1)); bar(a, b, .12, c_, (e_[0], 0, e_[1]))
            if q['span'] and q['f'] in 'rl':      # abutments: a wall across each end where a raised way goes on on land, on railways with wings along the foot of the slope
                for e, k in ((0, 1), (-1, -2)):
                    if q['o'][e] < 1.2 or not W.contains(Point(P[e])): continue
                    on = [w for j, w in enumerate(s.P) if j != i and w['f'] == q['f'] and not w.get('dip') and min(math.dist(w['p'][0], q['p'][e]), math.dist(w['p'][-1], q['p'][e])) < .6]
                    if not on or any(w['span'] for w in on): continue
                    u = P[k]-P[e]; u = u/max(np.hypot(*u), .01); yt = y[e]+top-.03; f = P[e]+u*.12; a, b = f-m[e]*hw, f+m[e]*hw; to = (float(u[0]), 0, float(u[1])); n['abutments'] += 1; beside = [any(j != i and s.P[j]['l'].distance(Point(c+m[e]*sg*.6)) < s.P[j]['hw']+.8 for j in near.query(Point(c), predicate='dwithin', distance=9)) for c, sg in ((a, -1), (b, 1))]; a_, b_ = a-m[e]*.7*beside[0], b+m[e]*.7*beside[1]
                    face(V(a_, yt), V(b_, yt), V(b_, ground(*b_)-.4), V(a_, ground(*a_)-.4), to, CONCRETE)
                    if not rail: continue
                    for c, sg, by in ((a, -1, beside[0]), (b, 1, beside[1])):
                        o = m[e]*sg; far = c+o*q['o'][e]*1.5
                        if by: continue
                        lim = 1.
                        for v in (.3, .6, 1.):
                            z = c+(far-c)*v
                            if len(low.query(Point(z), predicate='dwithin', distance=2.5)) or len(build_t.query(Point(z), predicate='dwithin', distance=.6)): lim = v-.3; break
                        if lim < .25: continue
                        z = c+(far-c)*lim; z_y = yt+(ground(*far)-yt)*lim
                        for w_, sd in ((0., 1), (.4, -1)): c1, z1 = c+u*(.0-w_), z+u*(.0-w_); face(V(c1, yt+.12), V(z1, z_y+.12), V(z1, ground(*z)-.4), V(c1, ground(*c)-.4), (to[0]*sd, 0, to[2]*sd), CONCRETE)
                        face(V(c, yt+.12), V(z, z_y+.12), V(z-u*.4, z_y+.12), V(c-u*.4, yt+.12), (0, 1, 0), CONCRETE)
            if airy:      # stairs on slim posts, their foot on a block of concrete
                for v in np.arange(0, q['l'].length+.1, max(q['l'].length/max(round(q['l'].length/5), 1), 1)):
                    p = np.array(q['l'].interpolate(v).coords[0]); k = min(int(np.searchsorted(q['s'], v)), len(P)-1); yt = float(np.interp(v, q['s'], y))+top-thick
                    for u in (-1, 1):
                        c = p+m[k]*u*hw*.8
                        if yt-ground(*c) > 1.6 and W.contains(Point(c)) and not any(lines[j][0].distance(Point(c)) < half[j]+.7 for j in low.query(Point(c), predicate='dwithin', distance=14)): post(*c, ground(*c)-.5, yt, .11, iron); n['stair posts'] += 1
            if q['span'] and q['l'].length > 16:
                N = max(round(q['l'].length/20), 2)
                for v in np.linspace(0, q['l'].length, N+1)[1:-1]:
                    p = np.array(q['l'].interpolate(v).coords[0]); k = min(int(np.searchsorted(q['s'], v)), len(P)-1); yt = float(np.interp(v, q['s'], y))+top-thick
                    for o in ((0,) if hw < 3.2 else (-.55*hw, .55*hw)):
                        c = p+m[k]*o; pt = Point(c); gy = ground(*c)
                        if yt-gy < 2.2 or not W.contains(pt): continue
                        hit = low.query(pt, predicate='dwithin', distance=14)
                        if any(lines[j][0].distance(pt) < half[j]+(.7+hw*.8 if iron else .9) for j in hit) or any(j != i and s.P[j]['l'].distance(pt) < s.P[j]['hw']+.6 and s.height(s.P[j], *c) < yt-1 for j in near.query(pt, predicate='dwithin', distance=14)): continue
                        if iron:      # a frame of two slim posts
                            for u in (-1, 1): post(*(c+m[k]*u*hw*.8), gy-.5, yt, .13, iron)
                            e0, e1 = c-m[k]*hw*.8, c+m[k]*hw*.8; o3 = (float(d[k][0]), 0, float(d[k][1])); bar(V(e0, yt-.25), V(e1, yt-.25), .10, iron, o3); bar(V(e0, gy+.8), V(e1, yt-.5), .04, iron, o3); bar(V(e1, gy+.8), V(e0, yt-.5), .04, iron, o3); n['steel piers'] += 1; continue
                        post(*c, gy-.5, yt, .3 if small else .55, CONCRETE); n['piers'] += 1
        s.trench.draw(sink, CONCRETE, DARK); sink.save('flyover'); print('raised ways', len(s.P), dict(n), 'corners', len(sink.v))


if __name__ == '__main__': sys.path.insert(0, str(Path(__file__).parent)); make()
