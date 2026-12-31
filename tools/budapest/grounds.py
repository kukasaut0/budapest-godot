"""What stands and is painted on sports grounds, playgrounds and cemeteries, from the outlines in u.json. Called by build_data.py before streets.py.
Mapped: outline, sport, surface. Known: official sizes of courts, lines, goals, nets and hoops; a small pitch gets the lines scaled down.
Handrails of steps are mapped, but seldom on which side: then both sides from 1.8 m on, else the right one. Playgrounds and gyms mapped as a point get a place of 8 and 5 m.
Guessed: how many courts share one outline, colours without a mapped surface, equipment of playgrounds, every single grave."""
import json, math, clearway, kobanya, outerpest, ruins
from collections import Counter
import numpy as np, shapely
import landuse
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
from region import seed
WHITE, POST, NET, WIRE = (.86, .86, .83), (.80, .80, .78), (.27, .30, .28), (.42, .44, .45)
TOP = {k: tuple(v/255*.86 for v in c) for k, c in dict(landuse.TOP, acrylic=(70, 122, 150), hard=(72, 128, 138)).items()}      # as in the picture of the ground
BRIGHT = [(.62, .10, .08), (.10, .27, .52), (.76, .55, .06), (.12, .38, .16), (.72, .30, .05)]


class Frame:
    """the rectangle of a pitch: u along the long side, v across, both from the middle"""
    def __init__(s, p, L=0, W=0, at=(0, 0), of=None):
        if of: s.c = np.array(of.at(*at)); s.d, s.n, s.L, s.W = of.d, of.n, L, W; return
        c = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = c[1]-c[0], c[2]-c[1]
        if np.hypot(*a) < np.hypot(*b): a, b = b, a
        s.c = c.mean(0); s.L, s.W = float(np.hypot(*a)), float(np.hypot(*b)); s.d = a/max(s.L, .01); s.n = np.array([-s.d[1], s.d[0]])
    def at(s, u, v): q = s.c+s.d*u+s.n*v; return float(q[0]), float(q[1])
    def turned(s): f = Frame(None, s.W, s.L, of=s); f.d, f.n = s.n, -s.d; return f


PLAY = dict(swing=0, basketswing=0, slide=1, structure=1, playhouse=1, sandpit=2, seesaw=3, climbingframe=4, climbing=4, springy=5, roundabout=6)      # mapped pieces (g.json) and how they are built


def build(g):
    from smallways import ours, source
    rng = np.random.default_rng(seed(61)); sink = g['Sink'](); ground = g['ground']; beam = g['beam']; W = ours(g); shapely.prepare(W); inside = g['WORLD']; n = Counter(); graves = []; V = lambda q, y: (q[0], y, q[1])
    if g.get('TRENCH_OPEN') is not None and not g['TRENCH_OPEN'].is_empty: W = W.difference(g['TRENCH_OPEN']); shapely.prepare(W)
    bt = STRtree(g['G']); hold = g['props']; keep = hold.v, hold.c; hold.v, hold.c = sink.v, sink.c      # beam() writes to props
    def flat(p, col, lift):
        a, b, c, d = p.bounds
        for x in np.arange(math.floor(a/6.25)*6.25, c, 6.25):
            for z in np.arange(math.floor(b/6.25)*6.25, d, 6.25):
                q = box(x, z, x+6.25, z+6.25)
                if p.intersects(q):
                    for t in g['cdt'](p.intersection(q)):
                        t = [(e[0], ground(e[0], e[1])+lift, e[1]) for e in t]; k = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); sink.tri(*(t if k[1] < 0 else (t[0], t[2], t[1])), col)
    level = [.05]      # outlines on top of others lie a little higher
    def line(pts, w=.12, col=WHITE, up=0.):
        lift = level[0]+.035+up
        c = shapely.segmentize(LineString(pts), 5).coords
        for a, b in zip(c, c[1:]):
            L = math.dist(a, b)
            if L < .02: continue
            o = np.array([-(b[1]-a[1]), b[0]-a[0]])/L*w/2; a, b = np.array(a), np.array(b); sink.quad(*[V(q, ground(*q)+lift) for q in (a+o, b+o, b-o, a-o)], col)
    def rect(f, u0, u1, v0, v1, w=.12, col=WHITE): line([f.at(u0, v0), f.at(u1, v0), f.at(u1, v1), f.at(u0, v1), f.at(u0, v0)], w, col)
    def arc(f, u, v, r, a0, a1, w=.12, m=20): line([f.at(u+r*math.cos(t), v+r*math.sin(t)) for t in np.linspace(a0, a1, m)], w)
    def goal(f, sg, w, h, back):
        P = lambda u, v, y: V(q := f.at(u, v), ground(*q)+y); u = sg*f.L/2
        for v in (-w/2, w/2): beam(P(u, v, 0), P(u, v, h), .11, .11, POST); beam(P(u, v, h), P(u+sg*back, v, .05), .05, .05, WIRE); beam(P(u, v, .05), P(u+sg*back, v, .05), .05, .05, WIRE)
        beam(P(u, -w/2, h), P(u, w/2, h), .11, .11, POST); beam(P(u+sg*back, -w/2, .05), P(u+sg*back, w/2, .05), .05, .05, WIRE); n['goals'] += 1
    def soccer(f, hand=False):
        k = 1. if hand else min(f.L/105, f.W/68, 1.); L, B = f.L/2-.4, f.W/2-.4; f.L -= .8; rect(f, -L, L, -B, B); line([f.at(0, -B), f.at(0, B)])
        if hand or f.L < 48:      # small pitch: the goal area of handball
            r = min(6., B*.55); gw = 3.
            for sg in (-1, 1): line([f.at(sg*L-sg*r*math.cos(t), (1 if t > 0 else -1)*gw/2+r*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, 22)])
            arc(f, 0, 0, min(3., B*.35), 0, 2*math.pi, m=26)
            if f.W > 9: [goal(f, sg, 3., 2., 1.) for sg in (-1, 1)]
            return
        arc(f, 0, 0, 9.15*k, 0, 2*math.pi, m=36)
        for sg in (-1, 1):
            for u, v in ((16.5, 20.15), (5.5, 9.15)): rect(f, sg*(L-u*k), sg*L, -v*k, v*k)
            goal(f, sg, *((7.32, 2.44, 1.8) if f.L > 85 else (5., 2., 1.4)))
    def tennis(f):
        m = max(round(f.W/18), 1) if f.L > 26 else 0
        if m > 1 and f.W/m < 13: m = max(int(f.W/14), 1)
        if not m or f.W/m < 11.5: return
        for i in range(m):
            q = Frame(None, f.L, f.W/m, (0, -f.W/2+(i+.5)*f.W/m), f); rect(q, -11.89, 11.89, -5.49, 5.49, .09); [line([q.at(-11.89, v), q.at(11.89, v)], .07) for v in (-4.115, 4.115)]; [line([q.at(u, -4.115), q.at(u, 4.115)], .07) for u in (-6.4, 6.4)]; line([q.at(-6.4, 0), q.at(6.4, 0)], .07)
            net(q, 6.4, .07, .95); n['tennis courts'] += 1
    def net(q, h, y0, y1):
        a, b = q.at(0, -h), q.at(0, h); ga, gb = ground(*a), ground(*b); sink.quad(V(a, ga+y0), V(b, gb+y0), V(b, gb+y1), V(a, ga+y1), NET); beam(V(a, ga+y1), V(b, gb+y1), .05, .06, WHITE); [beam(V(c, y), V(c, y+y1+.08), .08, .08, WIRE) for c, y in ((a, ga), (b, gb))]
    def basket(f):
        L, B = f.L/2-.3, f.W/2-.3; rect(f, -L, L, -B, B, .08)
        if f.L > 20: line([f.at(0, -B), f.at(0, B)], .08); arc(f, 0, 0, 1.8, 0, 2*math.pi, .08)
        for sg in (-1, 1) if f.L > 17 else (1,):
            r = min(6.75, B-.3); rect(f, sg*(L-5.8), sg*L, -2.45, 2.45, .08); a = math.pi/2; c = sg*(L-1.575); line([f.at(c-sg*r*math.cos(t), r*math.sin(t)) for t in np.linspace(-a, a, 22)], .08)
            q = f.at(sg*(L+.4), 0); y = ground(*q); p = f.at(sg*(L-1.2), 0); beam(V(q, y), V(q, y+3.2), .14, .14, WIRE); beam(V(q, y+3.2), V(p, y+3.3), .09, .09, WIRE); a_, b_ = f.at(sg*(L-1.2), -.9), f.at(sg*(L-1.2), .9)
            for e in (0, .04*sg): i, j = np.array(a_)+f.d*e, np.array(b_)+f.d*e; sink.quad(V(i, y+2.9), V(j, y+2.9), V(j, y+3.95), V(i, y+3.95), WHITE)
            h = f.at(sg*(L-1.575), 0); t = [np.array(h)+.23*np.array([math.cos(k*math.pi/4), math.sin(k*math.pi/4)]) for k in range(9)]; [beam(V(i, y+3.05), V(j, y+3.05), .03, .03, (.70, .22, .05)) for i, j in zip(t, t[1:])]; n['hoops'] += 1
    def volley(f): rect(f, -min(f.L/2-.5, 9), min(f.L/2-.5, 9), -min(f.W/2-.5, 4.5), min(f.W/2-.5, 4.5), .07, (.10, .22, .50)); net(f, min(f.W/2, 5.), 1.45, 2.43)
    PIECES = [(*g['proj'](e['lat'], e['lon']), PLAY[e['tags']['playground']]) for e in json.load(open(source(g)/'g.json'))['elements'] if e['type'] == 'node' and e['tags'].get('playground') in PLAY] if (source(g)/'g.json').exists() else []
    def playground(p):
        spots = []; a, b, c, d = p.bounds; q = p.buffer(-2.2)
        if q.is_empty: return
        real = [r for r in PIECES if a < r[0] < c and b < r[1] < d and p.contains(Point(r[:2]))]; n['play mapped'] += len(real)
        for r in real:
            if all(math.dist(r[:2], k) > 2. for k in spots): spots.append(r[:2])
        kinds = {r[:2]: r[2] for r in real}
        for _ in range(0 if len(real) > 2 else 60):      # guessed where the map shows hardly any
            v = (rng.uniform(a, c), rng.uniform(b, d))
            if len(spots) < min(3+p.area/90, 9) and q.contains(Point(v)) and all(math.dist(v, k) > 5.4 for k in spots): spots.append(v)
        for i, (x, z) in enumerate(spots):
            t = rng.uniform(0, math.pi); d_ = np.array([math.cos(t), math.sin(t)]); m = np.array([-d_[1], d_[0]]); y = ground(x, z); P = lambda u, h, w: (x+d_[0]*u+m[0]*w, y+h, z+d_[1]*u+m[1]*w); col, c2 = BRIGHT[rng.integers(5)], BRIGHT[rng.integers(5)]; k = kinds.get((x, z), i % 5); n['play'] += 1
            if k == 0:      # swing
                for u in (-1.7, 1.7): [beam(P(u, 0, w), P(u, 2.3, 0), .09, .09, col) for w in (-.9, .9)]
                beam(P(-1.7, 2.3, 0), P(1.7, 2.3, 0), .09, .09, col); [[beam(P(u+e, 2.3, 0), P(u+e, .5, 0), .025, .025, WIRE) for e in (-.22, .22)]+[beam(P(u-.24, .48, 0), P(u+.24, .48, 0), .2, .05, NET)] for u in (-.8, .8)]
            elif k == 1:      # tower with slide
                for u in (-.6, .6): [beam(P(u, 0, w), P(u, 2.6, w), .1, .1, (.36, .23, .11)) for w in (-.6, .6)]
                beam(P(-.65, 1.4, 0), P(.65, 1.4, 0), 1.3, .08, (.40, .27, .14)); beam(P(-.85, 2.65, -.36), P(.85, 2.65, -.36), .95, .07, c2); beam(P(-.85, 2.65, .36), P(.85, 2.65, .36), .95, .07, c2); beam(P(.65, 1.42, 0), P(3., .3, 0), .5, .06, col); [beam(P(.65, 1.55, w), P(3., .43, w), .05, .24, col) for w in (-.26, .26)]
                for h in np.arange(.25, 1.4, .28): beam(P(-.75, h, -.35), P(-.75, h, .35), .06, .06, (.36, .23, .11))
            elif k == 5:      # animal on a spring
                beam(P(0, 0, 0), P(0, .42, 0), .14, .14, NET); beam(P(-.38, .52, 0), P(.34, .56, 0), .22, .22, col); beam(P(.30, .55, 0), P(.46, .92, 0), .16, .20, col); beam(P(.36, .78, -.2), P(.36, .78, .2), .04, .04, WIRE)
            elif k == 6:      # roundabout
                [beam(P(math.cos(q_)*.55, .22, math.sin(q_)*.55), P(math.cos(q_+1.05)*.55, .22, math.sin(q_+1.05)*.55), 1.1, .06, col) for q_ in np.arange(0, 6.2, 1.05)]; beam(P(0, 0, 0), P(0, .9, 0), .12, .12, c2); [beam(P(0, .85, 0), P(math.cos(q_)*1., .85, math.sin(q_)*1.), .05, .05, WIRE) for q_ in np.arange(0, 6.2, 1.57)]
            elif k == 2:      # sandpit
                e = [(-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6)]; [beam(P(a_[0], .16, a_[1]), P(b_[0], .16, b_[1]), .2, .3, (.38, .25, .13)) for a_, b_ in zip(e, e[1:]+e[:1])]; sink.quad(*[P(u, .2, w) for u, w in e], (.66, .56, .38))
            elif k == 3: beam(P(-1.6, .75, 0), P(1.6, .5, 0), .2, .08, col); beam(P(0, 0, 0), P(0, .62, 0), .2, .2, NET); [beam(P(u, h, 0), P(u, h+.3, 0), .05, .05, WIRE) for u, h in ((-1.25, .72), (1.25, .55))]      # seesaw
            else:      # climbing frame
                for u in (-1., 0, 1.): [beam(P(u, 0, w), P(u, 2., w), .06, .06, col) for w in (-.7, .7)]
                for h in (.7, 1.35, 2.): [beam(P(-1., h, w), P(1., h, w), .05, .05, c2) for w in (-.7, .7)]; [beam(P(u, h, -.7), P(u, h, .7), .05, .05, c2) for u in (-1., 0, 1.)]
    own = np.random.default_rng(seed(62))      # its own dice: the older pieces stay where they are
    def gym(p):      # bars and benches to exercise on
        a, b, c, d = p.bounds; q = p.buffer(-1.3); spots = []
        if q.is_empty: return
        for _ in range(80):
            v = (own.uniform(a, c), own.uniform(b, d))
            if len(spots) < min(2+p.area/22, 9) and q.contains(Point(v)) and all(math.dist(v, k) > 3.6 for k in spots): spots.append(v)
        t = Frame(p).d; t = math.atan2(t[1], t[0]); col = (BRIGHT[1], BRIGHT[3], WIRE, (.70, .22, .05), (.10, .11, .12))[own.integers(5)]
        for i, (x, z) in enumerate(spots):
            r = t+(i % 2)*math.pi/2; d_ = np.array([math.cos(r), math.sin(r)]); m = np.array([-d_[1], d_[0]]); y = ground(x, z); P = lambda u, h, w: (x+d_[0]*u+m[0]*w, y+h, z+d_[1]*u+m[1]*w); k = i % 5; n['gym'] += 1
            if k == 0:      # bars to pull up on, two heights
                for u, h in ((-1.3, 2.45), (0, 2.45), (1.3, 2.1)): beam(P(u, 0, 0), P(u, h, 0), .1, .1, col)
                beam(P(-1.3, 2.4, 0), P(0, 2.4, 0), .04, .04, WIRE); beam(P(0, 2.05, 0), P(1.3, 2.05, 0), .04, .04, WIRE)
            elif k == 1:      # parallel bars
                for w in (-.28, .28): beam(P(-1., 1.3, w), P(1., 1.3, w), .045, .045, WIRE); [beam(P(u, 0, w), P(u, 1.3, w), .08, .08, col) for u in (-.8, .8)]
            elif k == 2:      # sloping bench
                beam(P(-.75, .32, 0), P(.75, .62, 0), .34, .05, (.36, .23, .11)); beam(P(-.65, 0, 0), P(-.65, .33, 0), .08, .08, col); beam(P(.65, 0, 0), P(.65, .59, 0), .08, .08, col); beam(P(.8, .82, -.25), P(.8, .82, .25), .05, .05, WIRE); beam(P(.72, .6, 0), P(.8, .82, 0), .05, .05, col)
            elif k == 3:      # ladder overhead
                for w in (-.55, .55): [beam(P(u, 0, w), P(u, 2.3, w), .09, .09, col) for u in (-1.4, 1.4)]; beam(P(-1.4, 2.3, w), P(1.4, 2.3, w), .07, .07, col)
                for u in np.arange(-1.05, 1.2, .35): beam(P(u, 2.3, -.55), P(u, 2.3, .55), .035, .035, WIRE)
            else:      # wall bars
                for w in (-.5, .5): beam(P(0, 0, w), P(0, 2.4, w), .09, .09, col)
                for h in np.arange(.3, 2.35, .29): beam(P(0, h, -.5), P(0, h, .5), .035, .035, WIRE)
    CLEAR, PAVED = clearway.streets(g['roads']), clearway.pavements(g['roads'])      # the line of the steps goes on to the middle of the street; their handrails end where the steps do
    def handrails(q):
        c = np.array(q['l'].segmentize(1.6).coords)[:, :2]; o = q['w']/2-.09; h = q['hand']; sides = [v for bit, v in ((1, -1), (2, 1), (4, 0)) if h & bit] or ((-1, 1) if q['w'] >= 1.8 else (-1,)); d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        for v in sides:
            e = LineString(c+np.column_stack([-d[:, 1], d[:, 0]])*o*v)
            if not W.contains(e): continue
            for e in clearway.steps(e, CLEAR, PAVED, ground):
                top = [V(p, ground(*p)+.98) for p in shapely.get_coordinates(e)]; n['handrail m'] += int(e.length)
                for a, b in zip(top, top[1:]): beam(a, b, .05, .05, WIRE)
                for a in top: beam((a[0], a[1]-1.1, a[2]), a, .045, .045, WIRE)
    def cemetery(p):
        f = Frame(p); q = p.buffer(-2.5).difference(outerpest.clear(g)).difference(kobanya.forecourt()); ways = g['WAYS'].tree if g.get('WAYS') else None
        if q.is_empty: return
        us, vs = np.arange(-f.L/2, f.L/2, 1.55), np.arange(-f.W/2, f.W/2, 3.1); U, X = np.meshgrid(us, vs); U = U.ravel()+rng.uniform(-.12, .12, U.size); X = X.ravel()+rng.uniform(-.1, .1, X.size)
        P = f.c+U[:, None]*f.d+X[:, None]*f.n; pt = shapely.points(P); ok = shapely.contains(q, pt) & shapely.contains(W, pt)
        plot = np.sin(U/23.+f.c[0])+np.sin(X/17.+f.c[1])*.8; ok &= (rng.random(len(P)) < np.where(plot > -.9, .86, .12)) & (np.abs(U % 31.-15.5) > 1.6)      # quarters, some empty, with paths between
        ok[bt.query(pt, predicate='dwithin', distance=1.6)[0]] = False
        if ways is not None: ok[ways.query(pt, predicate='dwithin', distance=.6)[0]] = False
        yaw = math.atan2(f.n[0], f.n[1]); graves.extend((*P[i], int(rng.integers(4)), yaw, float(rng.uniform(.85, 1.15))) for i in np.flatnonzero(ok)); n['graves'] += int(ok.sum())
    E = [e for e in json.load(open(source(g)/'u.json'))['elements'] if e['type'] != 'node']
    road = [LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+1.5) for r in g['roads'] if len(r['p']) > 3 and r['k'] != 'tram']; road_t = STRtree(road)
    def spot(e):      # a place for what is mapped only as a point, between houses, streets and paths
        p = Point(g['proj'](e['lat'], e['lon'])); r = 8. if e['tags']['leisure'] == 'playground' else 5.
        if not W.contains(p) or len(plots.query(p, predicate='dwithin', distance=12.)): return None
        c = p.buffer(r, quad_segs=3); o = [g['G'][i].buffer(1.) for i in bt.query(c, predicate='intersects')]+[road[i] for i in road_t.query(c, predicate='intersects')]+([g['WAYS'].tree.geometries[i] for i in g['WAYS'].tree.query(c, predicate='intersects')] if g.get('WAYS') else [])
        c = max(g['polys'](c.difference(shapely.union_all(o))), key=lambda q: q.area, default=None); return c if c is not None and c.area > 40 else None
    shape = lambda e: spot(e) if e['type'] == 'node' else g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e)
    points = [e for e in json.load(open(source(g)/'g.json'))['elements'] if e['type'] == 'node' and e['tags'].get('leisure') in ('playground', 'fitness_station')] if (source(g)/'g.json').exists() else []; E = E+points
    plots = STRtree([p for e in E if e['type'] != 'node' and e['tags'].get('leisure') in ('playground', 'fitness_station') and (p := shape(e)) is not None and not p.is_empty])
    A = [(e, p) for e in E if (e['tags'].get('leisure') in ('pitch', 'track', 'playground', 'fitness_station') or 'cemetery' in (e['tags'].get('landuse'), ) or e['tags'].get('amenity') == 'grave_yard') and (p := shape(e)) is not None and not p.is_empty]; A.sort(key=lambda q: -q[1].area); T = STRtree([p for _, p in A])
    for i, (e, whole) in enumerate(A):
        t = e['tags']; l = t.get('leisure'); sp = t.get('sport', ''); cem = t.get('landuse') == 'cemetery' or t.get('amenity') == 'grave_yard'
        if l not in ('pitch', 'track', 'playground', 'fitness_station') and not cem or t.get('indoor') == 'yes' or t.get('covered') == 'yes' or t.get('location') in ('indoor', 'roof', 'rooftop'): continue
        level[0] = .05+.014*min(sum(k < i for k in T.query(whole, predicate='intersects')), 5)
        for p in g['polys'](whole):
            if p.area < 20 or not inside.intersects(p) or not W.contains(p.centroid): continue
            if cem: cemetery(p); continue
            if len(bt.query(p.buffer(-1), predicate='intersects')) and sum(g['G'][k].intersection(p).area for k in bt.query(p, predicate='intersects')) > .3*p.area: continue      # a hall
            if l == 'playground':
                if inside.contains(p.centroid): playground(p)
                continue
            if l == 'fitness_station':
                if inside.contains(p.centroid): gym(p)
                continue
            sf = t.get('surface', '').split(';')[0]; col = TOP.get(sf)
            if l == 'pitch' and 'athletics' in sp and p.area > 4000 and p.area < .97*p.minimum_rotated_rectangle.area: l = 'track'; full = p.buffer(-7.6); flat(full, TOP['grass'], level[0])      # mapped as one piece with its infield
            if l == 'track':
                if e['type'] == 'way' and p.area > 900 and ('athletics' in sp or 'running' in sp) and not p.interiors: p = p.difference(p.buffer(-7.6))
                if 'athletics' in sp or 'running' in sp:
                    col = col or TOP['tartan']; o = max(g['polys'](p), key=lambda q: q.area, default=None)
                    if o is None: continue
                    flat(o, col, level[0]); full = Polygon(o.exterior)
                    if o.interiors and full.area > 3000: edge = o.buffer(.05); [line(q.coords, .07) for k in range(9) if (r := full.buffer(-.15-k*1.22)).geom_type == 'Polygon' and not r.is_empty for q in shapely.get_parts(shapely.line_merge(LineString(r.exterior.coords).intersection(edge))) if q.geom_type == 'LineString' and q.length > .5]; n['tracks'] += 1
                continue
            f = Frame(p); true = p.area > .9*f.L*f.W
            if 'tennis' in sp and 'table' not in sp: col = col or TOP['clay']
            elif 'equestrian' in sp or 'volleyball' in sp: col = col or TOP['sand']
            elif 'basketball' in sp or 'handball' in sp or 'multi' in sp or 'skateboard' in sp: col = col or TOP['asphalt']
            else: col = col or (TOP['grass'] if p.area > 1500 or not sp else TOP['asphalt'])
            flat(p, col, level[0]); n['pitches'] += 1
            if not true or f.W < 8: continue
            if 'handball' in sp and f.L > 24: soccer(f, True)
            elif 'soccer' in sp or 'multi' in sp: soccer(f)
            elif 'tennis' in sp and 'table' not in sp: tennis(f if f.L <= 44 else f.turned())      # courts side by side
            elif 'basketball' in sp: basket(f)
            elif 'volleyball' in sp: volley(f)
    g['NOTREES'] = shapely.union_all([p for e, p in A if e['tags'].get('leisure') in ('pitch', 'track') and (p.area < 4000 or e['tags'].get('leisure') == 'pitch' or p.interiors if p.geom_type == 'Polygon' else True)]+[p.exterior.buffer(8) for e, p in A if e['tags'].get('leisure') == 'track' and p.geom_type == 'Polygon']) if A else Polygon()
    for q in g['WAYS'].W if g.get('WAYS') else ():
        if q.get('hand') and q['l'].length > 1. and inside.contains(q['l']): handrails(q)
    dry = [g['NOTREES']]
    for e in E:      # boat ramps: a slab from the crest of the bank into the water
        t = e['tags']; q = [g['proj'](a['lat'], a['lon']) for a in e.get('geometry') or [] if a]; river = g['river']
        if t.get('leisure') != 'slipway' or len(q) < 2 or q[0] == q[-1] or river.is_empty: continue
        a, b = (np.array(p) for p in ((q[0], q[-1]) if river.distance(Point(q[-1])) <= river.distance(Point(q[0])) and not river.contains(Point(q[0])) else (q[-1], q[0]))); d = (b-a)/max(np.hypot(*(b-a)), .1); cross = river.boundary.intersection(LineString([a, b+d*30]))
        if cross.is_empty or river.contains(Point(a)): continue
        s = min((np.array(p.coords[0])-a) @ d for p in getattr(cross, 'geoms', [cross])); c = a+d*s; o = np.array((-d[1], d[0]))*(2.3 if 'railway' in t else 3.); y0 = ground(*c)+.08; f = lambda u, w, y: (*(c+d*u+o*w), y)
        if y0 > 9.5 or not inside.contains(Point(c)): continue
        n['boat ramps'] += 1; P = [(-1.5, y0), (.5, y0), (21.5, -.7)]; C = (.60, .58, .53); dry.append(LineString([c-d*3, c+d*22]).buffer(4)); V3 = lambda u, w, y: (f(u, w, y)[0], y, f(u, w, y)[1])
        for (u, y), (v, z) in zip(P, P[1:]):
            sink.quad(V3(u, -1, y), V3(v, -1, z), V3(v, 1, z), V3(u, 1, y), C); sink.quad(V3(u, 1, y), V3(v, 1, z), V3(v, -1, z), V3(u, -1, y), C)
            for w in (-1, 1): sink.quad(V3(u, w, y), V3(v, w, z), V3(v, w, z-4), V3(u, w, y-4), C); sink.quad(V3(u, w, y-4), V3(v, w, z-4), V3(v, w, z), V3(u, w, y), C)
            if 'railway' in t: [beam(V3(u, w, y+.06), V3(v, w, z+.06), .08, .1, (.33, .27, .23)) for w in (-.35, .35)]
    for e in E:      # open-air pools: water with a pale rim, level
        t = e['tags']
        if t.get('leisure') != 'swimming_pool' or t.get('location') in ('indoor', 'roof', 'rooftop') or 'yes' in (t.get('indoor'), t.get('covered')) or t.get('swimming_pool') in ('indoor', 'covered') or (whole := shape(e)) is None or whole.is_empty: continue
        for p in g['polys'](whole):
            p = max(g['polys'](p.simplify(.12)), key=lambda q: q.area, default=p)
            if p.area < 5 or not inside.contains(p.centroid) or not W.contains(p.centroid) or sum(g['G'][k].intersection(p).area for k in bt.query(p, predicate='intersects')) > .3*p.area: continue
            rim = p.buffer(.4, join_style='mitre', mitre_limit=2.); y = max(ground(*c[:2]) for c in rim.exterior.coords)+.14; n['pools'] += 1; dry.append(rim.buffer(2.5 if p.area > 200 else .8));
            if p.area > 200: g['im'].paste((164, 152, 138, 255), mask=g['fill'](rim.buffer(4.5, join_style='mitre', mitre_limit=2.), 0))      # paved round baths, not round garden pools
            face = lambda c: [(float(a), y+h, float(b)) for a, b in c]
            for q, h, to, col in ((rim.difference(p), 0, sink, (.74, .72, .66)), (p, -.05, g['wat'], (0, 0, 1.))):
                for c in g['cdt'](q): a, b, c = face([k[:2] for k in c]); to.tri(*((a, b, c) if (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]) < 0 else (a, c, b)), col)
            for a, b in zip(rim.exterior.coords, rim.exterior.coords[1:]): sink.quad((a[0], y, a[1]), (b[0], y, b[1]), (b[0], ground(*b[:2])-.1, b[1]), (a[0], ground(*a[:2])-.1, a[1]), (.70, .68, .62))
    level[0] = .225; n['lines of bays'] = g['WAYS'].bays.paint(line)
    ruins.build(g); dry.append(ruins.clear(g)); g['NOTREES'] = shapely.union_all(dry); hold.v, hold.c = keep; sink.save('grounds'); g['GRAVES'] = graves; print('sports grounds', dict(n), 'corners', len(sink.v))
