"""What stands beside railway tracks: level crossings with their barriers, lights and crosses, signals, buffer stops and kilometre stones. Called by
railways.py. Mapped (x.json, mapdata.py): every place, the kind of barrier, whether there are lights, side, direction and kind of a signal. Guessed: which
lamp of a signal burns, crosses where the map says nothing (public streets have one), the distance of the posts from the track. Barriers stand open."""
import json, math, collections, numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.ops import linemerge, unary_union
from shapely.strtree import STRtree
PUBLIC = {'main', 'minor'}
ORDER = ('full', 'double_half', 'half', 'yes', 'no', '')


def build(rails, source, roads, lines, build_t, put, lights):
    g = rails.g; f = source/'x.json'; n = collections.Counter()
    if not f.exists() or not rails.T: return
    E = [(np.array(g['proj'](e['lat'], e['lon']), float), e['tags'], e['id']) for e in json.load(open(f))['elements']]; W = rails.area; E = [e for e in E if W.contains(Point(e[0]))]
    ground = g['ground']; tree = rails.tree; height = lambda k, p: g['FLY'].height(rails.T[k]['fly'], *p)+.1 if 'fly' in rails.T[k] else None
    def track(p, far=1.2): k = tree.query_nearest(Point(p), max_distance=far); return int(k[0]) if len(k) else None
    def along(k, p): l = rails.lines[k]; v = l.project(Point(p)); a, b = (np.array(l.interpolate(min(max(v+o, 0), l.length)).coords[0]) for o in (-.6, .6)); return (b-a)/max(math.dist(a, b), 1e-6)
    right = lambda d: np.array([-d[1], d[0]]); yaw = lambda d: math.atan2(d[0], d[1]); road = STRtree([l.buffer(r['w']/2+.2) for l, r in zip(lines, roads) if r['k'] in ('main', 'minor') and not r['br']]); clear = lambda p, r=1.75: not len(tree.query(Point(p), predicate='dwithin', distance=r)) and not len(road.query(Point(p), predicate='within')) and not len(build_t.query(Point(p), predicate='dwithin', distance=.25))
    # ---- level crossings: points of neighbouring tracks on one street belong together
    X = [e for e in E if e[1].get('railway') == 'level_crossing']
    if X:
        ways = [(l, r['w'], r['k'] in PUBLIC, r['one']) for l, r in zip(lines, roads) if r['k'] in ('main', 'minor') and not r['br']]+[(q['l'], q['w'], False, False) for q in (g['WAYS'].W if g.get('WAYS') else ()) if q['k'] in ('service', 'track')]; wt = STRtree([w[0] for w in ways])
        blob = list(g['polys'](unary_union([Point(e[0]).buffer(9) for e in X])))
        for b in blob:
            mine = [e for e in X if b.contains(Point(e[0]))]; pts = [Point(e[0]) for e in mine]; c = np.mean([e[0] for e in mine], 0); bar = min((e[1].get('crossing:barrier', '') for e in mine), key=lambda v: ORDER.index(v) if v in ORDER else 3)
            lamp = any(e[1].get('crossing:light') == 'yes' for e in mine) or bar in ORDER[:4]; cross = any(e[1].get('crossing:saltire') == 'yes' for e in mine); no = all(e[1].get('crossing:saltire') == 'no' for e in mine); ring = Point(c).buffer(55); hit = [ways[k] for k in wt.query(unary_union(pts), predicate='dwithin', distance=1.5)]
            if not hit: n['crossing without a street'] += 1; continue
            w = max(h[1] for h in hit); public = any(h[2] for h in hit)
            if not (lamp or cross or public and not no): n['crossings without signs'] += 1; continue
            near = [ways[k] for k in wt.query(ring, predicate='intersects')]; one = {}
            m = unary_union([h[0].intersection(ring) for h in near if h[2] == public]); m = linemerge(m) if m.geom_type == 'MultiLineString' else m; n['level crossings'] += 1; n['with barriers'] += bar in ORDER[:4]
            for l in getattr(m, 'geoms', [m]):
                if l.geom_type != 'LineString' or all(l.distance(p) > 1.5 for p in pts): continue
                at = [l.project(p) for p in pts if l.distance(p) < 1.5]; single = all(h[3] for h in hit if h[0].distance(l) < .5) and len(hit) > 0
                for sg, s0 in ((1, max(at)), (-1, min(at))):
                    for t in np.arange(2.5, 26, .5):
                        v = s0+sg*t
                        if not 0 <= v <= l.length: break
                        p = np.array(l.interpolate(v).coords[0])
                        if len(tree.query(Point(p), predicate='dwithin', distance=4.2)): continue
                        q = np.array(l.interpolate(min(max(v-sg*.8, 0), l.length)).coords[0]); d = (q-p)/max(math.dist(p, q), 1e-6)      # towards the track
                        if not clear(p+right(d)*(w/2+1.0)): continue      # a side street or a house: a little further back
                        for side in (1, -1) if bar in ('full', 'double_half') else (1,):
                            o = p+right(d)*side*(w/2+1.0)
                            if not clear(o): continue
                            if side == 1: put('xcross' if lamp else 'xsaltire', *o, yaw(-d)); n['crosses'] += 1; o2 = o+d*.9
                            else: o2 = o+d*.9
                            if bar in ORDER[:4] and clear(o2): put('xarm', *o2, yaw(-d)); n['barriers'] += 1
                        break
    # ---- signals
    for p, t, i in E:
        if t.get('railway') != 'signal': continue
        G = lambda k: any(q == f'railway:signal:{k}' or q.startswith(f'railway:signal:{k}:') for q in t); form = lambda k: t.get(f'railway:signal:{k}:form', 'light') == 'light'
        main = G('main') and form('main') or G('distant') and form('distant') or G('main_repeated') and form('main_repeated'); low = G('shunting') and form('shunting') and not main
        k = track(p)
        if not (main or low) or k is None: n['signs and others, left out'] += 1; continue
        way = t.get('railway:signal:direction', 'forward'); d = along(k, p)*(-1 if way == 'backward' else 1); side = -1 if t.get('railway:signal:position') == 'left' else 1; dwarf = low and t.get('railway:signal:shunting:height', 'dwarf') == 'dwarf' or t.get('railway:signal:main:height') == 'dwarf'
        for off in (side*2.35, -side*2.35, side*2.0):
            o = p+right(d)*off
            if clear(o, 1.7 if dwarf else 1.85): break
        else: n['signals without room'] += 1; continue
        y = height(k, o); put('raildwarf' if dwarf else 'railsig', *o, yaw(-d), y); n['dwarf signals' if dwarf else 'signals'] += 1; y = ground(*o) if y is None else y
        go = i % 5 == 0 or t.get('railway:signal:main:function') == 'block' and i % 3 > 0; f_ = -d*.16; lights.append((o[0]+f_[0], y+((.42 if dwarf else 4.42) if go else (.28 if dwarf else 3.72)), o[1]+f_[1], .5, 3 if go else 2, .07))
    # ---- buffer stops at the end of a track, kilometre stones beside it
    stones = []
    for p, t, i in E:
        if t.get('railway') not in ('buffer_stop', 'milestone') or '-' in t.get('layer', ''): continue
        k = track(p, 1.2 if t['railway'] == 'buffer_stop' else 4.)
        if k is None: continue
        d = along(k, p); l = rails.lines[k]
        if t['railway'] == 'buffer_stop': d = -d if l.project(Point(p)) > l.length/2 else d; put('buffer', *p, yaw(d), height(k, p)); n['buffer stops'] += 1      # its face looks along the track
        else:
            q = np.array(l.interpolate(l.project(Point(p))).coords[0])
            for off in (2.6, -2.6):
                o = q+right(d)*off
                if any(math.dist(o, s) < 12 for s in stones): break      # one stone for parallel tracks
                if clear(o, 2.0): stones.append(o); put('kmstone', *o, yaw(right(d)*np.sign(-off)), height(k, o)); n['kilometre stones'] += 1; break
    print('beside the tracks:', dict(n))
