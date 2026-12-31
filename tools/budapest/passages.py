"""Passages through buildings: gateways, arcades and the ways into courtyards that the map gives as tunnel=building_passage. The walls they
cross are opened (`cuts`, used by build_data.py and city_host.gd) and a floor, sides, a ceiling and lamps are drawn between them.
Mapped: the line, sometimes surface, clear height and width. Guessed: other widths and heights, plaster and lamps; a passage along
a street front becomes an arcade with pillars."""
import json, math, re, collections, numpy as np, shapely, drape, smallways
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon
from shapely import STRtree
WIDTH = dict(service=3.4, residential=6., living_street=5., primary=9., unclassified=6., pedestrian=4., footway=2.6, path=2.2, cycleway=3., corridor=2.6)
HIGH = dict(service=3.9, residential=4.4, living_street=4.4, primary=4.8, unclassified=4.4, pedestrian=4.2)
FLOOR = dict(asphalt=(.27, .27, .27), sett=(.30, .29, .28), cobblestone=(.30, .29, .28), paving_stones=(.42, .40, .38), concrete=(.45, .44, .42))
PIER, BAY = .7, 4.2      # pillars of an arcade and the distance between them
SIDE, TOP = (.62, .58, .50), (.70, .68, .63)


def byhand():
    """houses that have fronts of their own: Opera (landmarks.py), three houses on Andrássy út (andrassy.py), Gellért Baths, rock monastery and Citadella bastion (gellert.py), and all houses named in the listed files"""
    return {24000390, 18974, 2203495, 20573252, 46769968, 463920374, 20421437, *(int(i) for m in ('innercity', 'budavar', 'boulevard', 'jewish', 'island', 'pest', 'outerpest', 'northpest', 'ujbuda', 'newfronts', 'hegyvidek', 'rozsadomb', 'obuda', 'kobanya', 'wekerle', 'southpest', 'ujpest', 'airport', 'eastpest', 'memento', 'southbuda') for i in re.findall(r'\b\d{5,}\b', Path(__file__).with_name(m+'.py').read_text()))}


class Passages:
    def __init__(s, g, below):
        source = smallways.source(g) if g['WAYS'] else g['HOME'].parent/'city'/'osm'; ours = g['WAYS'].area if g['WAYS'] else smallways.ours(dict(g, BLOCK=None, SRC=g['HOME'])); shapely.prepare(ours)      # pieces of the core (test_blocks.py) have no small ways
        s.g = g; s.cuts = []; s.lamps = []; s.P = []; s.n = collections.Counter(); area = shapely.box(*g['WORLD'].bounds).buffer(60)
        rec = g['rec']; hand = byhand(); use = [k for k, b in enumerate(rec) if not b.get('pe') and b['id'] not in hand]; poly = shapely.make_valid(np.array([Polygon(np.reshape(rec[k]['r'][0], (-1, 2)), [np.reshape(r, (-1, 2)) for r in rec[k]['r'][1:] if len(r) > 5]) for k in use], object)); T = STRtree(poly)
        seen = set(); W = []
        for f in 'wr':
            for e in json.load(open(source/f'{f}.json'))['elements']:
                t = e.get('tags') or {}; k = t.get('highway')
                if e['type'] != 'way' or t.get('tunnel') != 'building_passage' or k not in WIDTH or e['id'] in seen or e['id'] in below or len(e.get('geometry') or []) < 2: continue
                if '-' in t.get('layer', '')+t.get('level', '') or t.get('level', '0') not in ('0', '0;1', '') or t.get('area') == 'yes': s.n['another floor'] += 1; continue
                l = LineString(g['ln'](e['geometry']))
                if l.length > 1.2 and l.intersects(area) and ours.contains(l.interpolate(.5, True)): seen.add(e['id']); W.append((l, k, t, e['id']))
        for l, k, t, i_ in W:      # each with the houses it goes through
            y = lambda q: g['ground'](*q.coords[0]); near = [i for i in T.query(l, predicate='intersects') if rec[use[i]]['y']-y(l.interpolate(.5, True)) < 2.]
            if not near: s.n['no building there'] += 1; continue
            w = min(max(g['num'](t.get('width')) or WIDTH[k], 1.4), 10.); h = min(max(g['num'](t.get('maxheight')) or HIGH.get(k, 3.), 2.4), 5.5)
            a, b = np.array(l.coords[0]), np.array(l.coords[-1]); a2, b2 = np.array(l.interpolate(.1).coords[0]), np.array(l.interpolate(l.length-.1).coords[0]); long = LineString([a+(a-a2)*6, *l.coords, b+(b-b2)*6])      # ends in the map lie on the wall, give or take
            house = shapely.union_all(poly[near]); body = long.buffer(w/2, cap_style='flat', join_style='mitre', mitre_limit=2.).intersection(house)
            front = s.front(l, house, T, poly)
            if front is not None: body = body.union(front).buffer(.02, join_style='mitre').buffer(-.02, join_style='mitre'); s.n['arcades'] += 1
            on = [i for i in near if poly[i].intersection(l).length > .5*min(l.length, 3)] or near; low = min(rec[use[i]]['y']+rec[use[i]]['h'] for i in on); storey = min(rec[use[i]]['h']/max(rec[use[i]]['f'], 1) for i in on)
            if not g['num'](t.get('maxheight')): h = min(h, max(storey-.4, 2.6))      # it ends under the floor above
            h = min(h, low-.45-max(y(Point(a)), y(Point(b))))
            if h < 2.2: s.n['too low'] += 1; continue
            s.P += [dict(p=p, h=h, k=k, sf=t.get('surface', '').split(':')[0], l=l, id=i_, arc=front is not None) for p in g['polys'](body) if p.area > 1.5]
        # passages that touch are one room, as high as the lowest of them where they meet
        if not s.P: return
        geo = np.array([q['p'] for q in s.P], object); A, B = STRtree(geo).query(geo, predicate='intersects'); from_ = list(range(len(geo)))
        def root(i):
            while from_[i] != i: i = from_[i]
            return i
        for a, b in zip(A, B): from_[root(a)] = root(b)
        by = collections.defaultdict(list)
        for i in range(len(geo)): by[root(i)].append(s.P[i])
        s.rooms = [dict(p=shapely.union_all([q['p'] for q in Q]).simplify(.02), h=min(q['h'] for q in Q), Q=Q, arc=any(q['arc'] for q in Q)) for Q in by.values()]
        for r in s.rooms:      # openings: where a wall crosses the room
            r['open'] = []; fat = r['p'].buffer(.03, join_style='mitre')
            for i in T.query(r['p'], predicate='intersects'):
                b = rec[use[i]]; top = b['y']+b['h']
                if b['y']-g['ground'](*r['p'].representative_point().coords[0]) > 2.: continue
                for ring in b['r']:
                    c = np.reshape(ring, (-1, 2)); hit = np.flatnonzero(shapely.intersects(shapely.linestrings(np.stack([c, np.roll(c, -1, 0)], 1)), fat))
                    for j in hit:
                        a, d = c[j], c[(j+1) % len(c)]; L = math.dist(a, d); e = LineString([a, d])
                        for q in shapely.get_parts(e.intersection(fat)):
                            if q.length < .35: continue
                            u0, u1 = sorted((e.project(Point(q.coords[0])), e.project(Point(q.coords[-1])))); t = lambda v: v/max(math.hypot(*v), 1e-6); m0, m1 = (0. if t(d-a)@t(k) > .9 else .15 for k in (a-c[j-1], c[(j+2) % len(c)]-d)); u0 = max(u0, m0); u1 = min(u1, L-m1); m = q.interpolate(.5, True)      # a wall that goes nearly straight on needs no corner
                            if u1-u0 < .35 or m0+m1 > 0 and u1-u0 < .9 and u0 > .01 and u1 < L-.01: continue
                            outside = not shapely.contains(shapely.union_all(poly[T.query(m.buffer(.4), predicate='intersects')]), m.buffer(.35)); d_ = (d-a)/L
                            n = max(round((u1-u0+PIER)/BAY), 1) if u1-u0 > 7. and outside else 1; step = (u1-u0+PIER)/n; floor = [g['ground'](*(a+d_*u)) for u in (u0, (u0+u1)/2, u1)]; y = min(min(floor)+r['h'], top-.4)
                            if y-max(floor) < 2.: s.n['wall too low'] += 1; continue
                            for z in range(n): v0 = u0+z*step; v1 = v0+step-PIER; s.cuts.append((*(a+d_*v0), *(a+d_*v1), y)); r['open'].append((LineString([a+d_*v0, a+d_*v1]), y, outside, b['s'] == 1, (v0 > .02 or m0 > 0, v1 < L-.02 or m1 > 0)))
                            s.n['openings in outer walls' if outside else 'openings between houses'] += 1
        s.n['rooms'] = len(s.rooms); s.all = shapely.union_all([r['p'] for r in s.rooms]); shapely.prepare(s.all)
    def front(s, l, house, T, poly):
        """the strip between an arcade's line and the street front it runs along, None for a passage across the building"""
        if l.length < 9: return None
        out = []
        for r in (r for p in s.g['polys'](house) for r in (p.exterior, *p.interiors)):
            c = np.array(r.coords)
            for a, b in zip(c, c[1:]):
                L = math.dist(a, b)
                if L < 6: continue
                d = (b-a)/L; n = np.array([-d[1], d[0]]); q = np.array(l.coords); u, v = (q-a)@d, (q-a)@n
                if abs(v).max() > 5. or abs(v).max()-abs(v).min() > 1.2 or (v > 0).any() and (v < -.3).any(): continue
                u0, u1 = max(u.min(), 0), min(u.max(), L)
                if u1-u0 > max(7., .6*l.length): side = np.sign(v[np.argmax(abs(v))]) or 1.; w = abs(v).max()+1.2; out.append(Polygon([a+d*u0, a+d*u1, a+d*u1+n*side*w, a+d*u0+n*side*w]).intersection(house))
        return shapely.union_all(out) if out else None
    def save(s, out):
        """the openings, and for walk_test.gd the lines of those that lead from one side of a house to the other"""
        np.asarray(s.cuts, np.float32).reshape(-1, 5).tofile(out/'passages.bin'); L = {}
        for r in getattr(s, 'rooms', []):
            gate = shapely.union_all([o[0] for o in r['open'] if o[2]]) if r['open'] else Polygon()
            for q in r['Q']:
                c = np.array(q['l'].coords); a, b = c[0]+(c[0]-c[1])/math.dist(c[0], c[1])*1.5, c[-1]+(c[-1]-c[-2])/math.dist(c[-1], c[-2])*1.5
                if all(gate.distance(Point(p)) < .4 for p in (c[0], c[-1])) and s.g['WORLD'].contains(Point(c[0])): L[q['id']] = dict(id=q['id'], p=[round(float(v), 2) for p in (a, *c, b) for v in p])
        json.dump(list(L.values()), open(out/'passages.json', 'w'), separators=(',', ':'))
    def draw(s, sink, paved):
        """paved: streets and pavements; a floor begins as high as they lie and ends as high as the small ways of the yard"""
        g = s.g; W = g['WORLD']; gr = drape.Ground(np.asarray(g['hgt']).reshape(g['NZ'], g['NX']), g['x0'], g['z0'], g['CELL']); ground = lambda x, z: float(gr.at(np.array([x, z], float)))
        V = lambda x, y, z: (float(x), float(y), float(z))
        for r in getattr(s, 'rooms', []):
            if not W.contains(r['p'].representative_point()): continue
            H = r['h']; c0 = r['p'].representative_point().coords[0]; v = .92+.16*((abs(c0[0])*3.7+abs(c0[1])*1.3) % 1); wall = tuple(k*v for k in SIDE); top = TOP; ends = [(np.array(o.interpolate(.5, True).coords[0]), .345 if paved.dwithin(o, .8) else .245) for o, _, out, _, _ in r['open'] if out]
            def lift(x, z):
                if not ends: return .245
                k = np.array([1/max((x-p[0])**2+(z-p[1])**2, .01) for p, _ in ends]); return float(k@[q for _, q in ends]/k.sum())
            floor = lambda x, z: ground(x, z)+lift(x, z)
            def face(k, n, col): f = np.cross(np.subtract(k[1], k[0]), np.subtract(k[2], k[0])); sink.quad(*(k if np.dot(f, n) < 0 else k[::-1]), col)
            for t in gr.cut([t for p in g['polys'](r['p']) for t in g['cdt'](p)]):
                m = t.mean(0); q = min(r['Q'], key=lambda q: q['p'].distance(Point(m))); col = FLOOR.get(q['sf'], FLOOR['asphalt'] if q['k'] == 'service' else FLOOR['paving_stones'])
                a, b, c = [V(x, floor(x, z), z) for x, z in t]; up = np.cross(np.subtract(b, a), np.subtract(c, a))[1] < 0
                sink.tri(*((a, b, c) if up else (a, c, b)), col); a, b, c = [V(x, ground(x, z)+H, z) for x, z in t]; sink.tri(*((a, c, b) if up else (a, b, c)), top)
            gap = shapely.union_all([o[0] for o in r['open']]).buffer(.06, cap_style='flat') if r['open'] else Polygon()
            for p in g['polys'](r['p']):
                for ring in (p.exterior, *p.interiors):
                    for l in shapely.get_parts(ring.difference(gap)):
                        if l.geom_type != 'LineString' or l.length < .05: continue
                        cc = gr.along(l.coords)
                        for a, b in zip(cc, cc[1:]):
                            L = math.dist(a, b)
                            if L < .02: continue
                            n = np.array([b[1]-a[1], a[0]-b[0]])/L; m = (np.array(a)+b)/2
                            if not p.contains(Point(m+n*.03)): n = -n
                            for lo, hi, col, o in ((-.3, H, wall, 0.), (0., .45, tuple(k*.62 for k in wall), .015)):      # a darker foot, as painted against splashes
                                A, B = np.array(a)+n*o, np.array(b)+n*o; ga, gb = (ground(*a), ground(*b)) if hi == H else (floor(*a), floor(*b))
                                face([V(A[0], ga+lo, A[1]), V(B[0], gb+lo, B[1]), V(B[0], gb+hi, B[1]), V(A[0], ga+hi, A[1])], (n[0], 0, n[1]), col)
            for o, y, out, old, side in r['open']:
                a, b = np.array(o.coords[0]), np.array(o.coords[-1]); L = math.dist(a, b); d = (b-a)/L; n = np.array([d[1], -d[0]]); m = (a+b)/2
                if not r['p'].contains(Point(m+n*.1)): n = -n      # into the house
                for k in (.01,): ga, gb = ground(*a)+H, ground(*b)+H; face([V(a[0]+n[0]*k, y, a[1]+n[1]*k), V(b[0]+n[0]*k, y, b[1]+n[1]*k), V(b[0]+n[0]*k, gb, b[1]+n[1]*k), V(a[0]+n[0]*k, ga, a[1]+n[1]*k)], (n[0], 0, n[1]), wall)      # above the opening, seen from inside
                if not out: continue
                def box(u0, u1, y0, y1, t0, t1, col):      # along the wall, up, into the house
                    P = lambda u, y_, t: V(*(a+d*u+n*t)[:1], y_, (a+d*u+n*t)[1])
                    for t, f in ((t0, -1), (t1, 1)): face([P(u0, y0, t), P(u1, y0, t), P(u1, y1, t), P(u0, y1, t)], (n[0]*f, 0, n[1]*f), col)
                    for u, f in ((u0, -1), (u1, 1)): face([P(u, y0, t0), P(u, y0, t1), P(u, y1, t1), P(u, y1, t0)], (d[0]*f, 0, d[1]*f), col)
                    for h, f in ((y0, -1), (y1, 1)): face([P(u0, h, t0), P(u1, h, t0), P(u1, h, t1), P(u0, h, t1)], (0, f, 0), col)
                low = min(ground(*a), ground(*b))-.2; stone = tuple(k*1.06 for k in wall)
                if r['arc']: box(-PIER, 0, low, y+.02, .01, .45, stone); box(L, L+PIER, low, y+.02, .01, .45, stone)
                w, t, col = (.24, -.08, stone) if old else (.09, -.03, (.44, .44, .43))      # frame: stone on old houses, narrow and grey on others
                side[0] and box(-w, 0, low, y+w, t, .30, col); side[1] and box(L, L+w, low, y+w, t, .30, col); box(0, L, y, y+w, t, .30, col)
            for q in r['Q']:      # lamps under the ceiling
                for v in np.arange(3., q['l'].length-1., 7.):
                    a, b = np.array(q['l'].interpolate(v-.2).coords[0]), np.array(q['l'].interpolate(v+.2).coords[0]); t = (b-a)/max(math.dist(a, b), 1e-6); i = np.array([-t[1], t[0]])*.2; y = min(ground(*a), ground(*b))+H-.06
                    if r['p'].contains(LineString([a, b]).buffer(.3)): face([V(*(a-i)[:1], y, (a-i)[1]), V(*(b-i)[:1], y, (b-i)[1]), V(*(b+i)[:1], y, (b+i)[1]), V(*(a+i)[:1], y, (a+i)[1])], (0, -1, 0), (1., 1., .97)); s.lamps.append((*(a+b)/2, y))
        print('passages through buildings:', dict(s.n), 'cuts', len(s.cuts))
