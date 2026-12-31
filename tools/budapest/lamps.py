"""Street lamps. Mapped: 25,300 single lamps, for some the kind of light, the height or that they hang on a wire; which streets and paths are lit
(lit=yes/no). Guessed: where the others stand along the street, their type and the colour of their light. Types: 'lamp' cast-iron post in historic places, 'mast' steel mast with an arm on main roads, 'armlamp' plain
post with a short arm elsewhere, 'polelamp' the same arm on a power pole where the street has poles, 'wirelamp' hung on a wire between the houses of a narrow street, 'parklamp' low post on paths.
Of about 180,000 lamps in Budapest most were still orange sodium lamps in 2023 and some tens of thousands LED (telex.hu 2023-07-04, economx.hu
2018-06-19); which street has which is not published, so a whole street gets one colour by lot. The colour is kept in the record's last number:
its quarter is 0 sodium, 1 warm white LED, 2 white, 3 candle-like.
Guessed too: power poles in streets of low houses where none is mapped (17,400 are), on one side of the street, with their wires and the wires to the houses. On wide main roads they stand apart from the lamps, elsewhere
they carry them, also the mapped ones. In the parts of the city where poles are mapped completely three streets in four have them; concrete, steel and wood in the shares of the mapped ones."""
import json, math, zlib, clearway
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
KINDS = ('lamp', 'mast', 'armlamp', 'wirelamp', 'parklamp', 'polelamp', 'spanpole')
POLES = ('lvpole', 'lvwood', 'lvsteel', 'trpole', 'polelat', 'pole')
HIST = {'Andrássy út', 'Váci utca', 'Vörösmarty tér', 'Szabadság tér', 'Kossuth Lajos tér', 'Hősök tere', 'Belgrád rakpart', 'Bem rakpart', 'Apáczai Csere János utca', 'Dunakorzó', 'Széchenyi István tér', 'Széchenyi lánchíd', 'Szabadság híd', 'Margit híd',
        'Szent István tér', 'Zrínyi utca', 'Fő tér', 'Szentlélek tér', 'Ráday utca', 'Mikszáth Kálmán tér', 'Kodály körönd', 'Március 15. tér', 'Ferenciek tere', 'Egyetem tér', 'Kecskeméti utca', 'Szent Gellért rakpart', 'Clark Ádám tér', 'Hunyadi János út', 'Sikló utca', 'Fő utca'}
SHARE = dict(main=.42, minor=.24, path=.55)      # how many are LED: a guess


class Lamps:
    def __init__(s, g, inst, kinds, inside, frame, lines, drive_t, build_t, walk_t, WALK):
        s.g, s.inst, s.kinds, s.inside, s.frame, s.lines, s.drive_t, s.build_t, s.walk_t, s.WALK = g, inst, kinds, inside, frame, lines, drive_t, build_t, walk_t, WALK
        s.track = STRtree([l for l, r in zip(lines, g['roads']) if r['k'] == 'tram']+(list(g['RAILS'].lines) if g.get('RAILS') else [])); s.rng = np.random.default_rng(zlib.crc32(repr([round(v) for v in g['WORLD'].bounds]).encode())); s.near = {}; s.wires = []; s.n = {}; s.KN = {k: i for i, k in enumerate(kinds)}; s.hole = g['TRENCH_OPEN'].buffer(.5); shapely.prepare(s.hole); shapely.prepare(g['river'])
        s.clear = clearway.Clear(drive_t.geometries)
        import castle; s.old = castle.plateau(g['SRC'], g['proj']) if not g['BLOCK'] else shapely.Polygon(); shapely.prepare(s.old)
        import skyline; P = [(float(x), float(z), float(y)) for k, x, z, _, y, _ in skyline.lines.get('masts', []) if k in POLES]; s.poles = P; s.pole_t = STRtree([Point(p[:2]) for p in P]); s.feed = [(float(x), float(z), float(y)) for k, x, z, _, y, _ in skyline.lines.get('masts', []) if k in ('lvpole', 'lvwood', 'lvsteel')]; s.chains = []
        s.own = [i for i, b in enumerate(g['rec']) if b.get('hs') and b['a'] > 40]; s.own_t = STRtree([g['G'][i] for i in s.own]); s.low_t = STRtree([p for p, b in zip(g['G'], g['rec']) if not b['part'] and (b.get('hs') or (b['f'] or 1) < 3 and 45 < b['a'] < 420)]); s.seen = []
    def pole(s, p, d, w):
        """the power pole beside a street of width w that can carry the lamp due at p: it stands within 17 m along the street (direction d)"""
        best = None
        for k in s.pole_t.query(Point(p), predicate='dwithin', distance=17+w):
            v = np.array(s.poles[k][:2])-p; a, b = abs(float(v@d)), float(v@np.array([d[1], -d[0]]))
            if a < 17 and w/2-.3 < abs(b) < w/2+3.2 and s.free(*s.poles[k][:2], 19) and (best is None or a < best[0]): best = (a, k, math.atan2(-d[1]*b, d[0]*b))
        return best
    def aerial(s, l, r, name):
        """does this street get guessed poles? Low houses along most of it, no pole mapped; three streets in four"""
        wide = r['k'] == 'main'
        if r['w'] > (17 if wide else 11) or l.length < 40 or r['br'] or zlib.crc32((name or f"{r['p'][0]:.0f}").encode()) % 100 >= 78 or len(s.poles) and len(s.pole_t.query(l, predicate='dwithin', distance=r['w']/2+5)) > l.length/150: return False
        P = [l.interpolate(v) for v in np.arange(8, l.length, 17)]; return sum(len(s.low_t.query(p, predicate='dwithin', distance=r['w']/2+(16 if wide else 20))) > 0 for p in P) >= .7*len(P)
    def lvkind(s, name): k = zlib.crc32((name or 'x').encode()) // 512 % 100; return 'lvpole' if k < 78 else 'lvsteel' if k < 91 else 'lvwood'
    def carried(s, l, r, name, fix):
        """mapped lamps along a street with guessed poles: they hang on the poles. The side with more of them; between two far apart one more pole"""
        A = [(float(l.project(Point(x, z))), i, x, z) for i, x, z in s.seen if s.inst[i][0] >= 0 and l.distance(Point(x, z)) < r['w']/2+4.5]
        if len(A) < max(2, l.length/70): return []
        d = [float((np.array([x, z])-s.frame(l, v)[0]) @ s.frame(l, v)[2]) for v, _, x, z in A]; sd = 1 if sum(q > 0 for q in d)*2 >= len(d) else -1; A = sorted(a for a, q in zip(A, d) if q*sd > 0); row = []; last = None; k = s.KN[s.lvkind(name)]
        for v, i, x, z in A:
            if last is not None and v-last > 46:
                for u in np.linspace(last, v, int((v-last)/34)+2)[1:-1]:
                    q, _, n = s.frame(l, u); q = q+n*sd*(r['w']/2+.7)
                    if s.inside(s.drive_t, *q) or s.rail(q) or len(s.build_t.query(Point(q), predicate='dwithin', distance=.4)) or not s.free(*q, 6): continue
                    y = float(s.g['ground'](*q)); s.put(s.lvkind(name), *q, math.atan2(-n[0]*sd, -n[1]*sd), 0, y); row.append((float(q[0]), y+8.05, float(q[1])))
            o = s.inst[i]; y = float(s.g['ground'](x, z)); s.inst[i] = (s.KN['polelamp'], x, y, z, *o[4:]); s.inst.append((k, x, y, z, *o[4:])); s.seen = [q for q in s.seen if q[0] != i]; row.append((float(x), y+8.05, float(z))); last = v
        return row
    def cable(s, a, b, r, sag):
        f = np.linspace(0, 1, 4 if sag > .3 else 3); q = np.array(a)[None]*(1-f[:, None])+np.array(b)[None]*f[:, None]; q[:, 1] -= 4*sag*f*(1-f); s.wires += [(*u, *v, r, 0.) for u, v in zip(q, q[1:])]
    def feeds(s):
        """wires between the guessed poles, over the crossing to the next piece of the same street, and from each pole to the houses near it"""
        for name, c in s.chains:
            k = zlib.crc32((name or 'x').encode()) // 1024 % 100; bare = k < 48; phone = k % 10 < 6      # four bare wires one above the other, or one thick insulated bundle; telephone and television below
            for a, b in zip(c, c[1:]):
                w = math.dist(a[::2], b[::2])
                if w > 75 or w < 1: continue
                if bare:
                    o = np.array([-(b[2]-a[2]), b[0]-a[0]])/w*.13
                    for q in range(4): e = o*(1 if q % 2 else -1); s.cable((a[0]+e[0], a[1]+.12-.24*q, a[2]+e[1]), (b[0]+e[0], b[1]+.12-.24*q, b[2]+e[1]), .007, min(w*.014, 1.))
                else: s.cable(a, b, .018, min(w*.018, 1.2))
                if phone: s.cable((a[0], a[1]-1.5, a[2]), (b[0], b[1]-1.5, b[2]), .012, min(w*.022, 1.4))
        E = [(n, c[j], k) for k, (n, c) in enumerate(s.chains) if n for j in {0, len(c)-1}]; T = STRtree([Point(e[1][::2]) for e in E]); used = set()
        for i, (n, a, k) in enumerate(E):
            best = min(((math.dist(a[::2], E[j][1][::2]), j) for j in T.query(Point(a[::2]), predicate='dwithin', distance=48) if E[j][0] == n and E[j][2] != k and j not in used and i not in used), default=None)
            if best and best[0] > 6: used |= {i, best[1]}; s.cable(a, E[best[1]][1], .018, best[0]*.018)
        P = [(x, y+8.05, z) for x, z, y in s.feed]+[p for _, c in s.chains for p in c]; n = 0
        if P and s.own:
            T = STRtree([Point(p[::2]) for p in P])
            for i in s.own:
                h, b = s.g['G'][i], s.g['rec'][i]; k = T.query_nearest(h, max_distance=25, all_matches=False)
                if not len(k): continue
                p = P[int(k[0])]; q = shapely.shortest_line(Point(p[::2]), h).coords[1]; w = math.dist(p[::2], q)
                if w < 2 or len(s.build_t.query(LineString([p[::2], q]).buffer(-0.) if w < 3 else LineString([p[::2], np.array(q)+(np.array(p[::2])-q)*.12]), predicate='intersects')): continue
                s.cable(p, (q[0], min(b['y']+b['h']-.15, p[1]-.3), q[1]), .008, w*.02); n += 1
        print('guessed poles', sum(len(c) for _, c in s.chains), 'wires to houses', n)
    def colour(s, name, kind):
        r = zlib.crc32((name or 'x').encode()) % 1000/1000; return (1 if r < SHARE[kind]*.8 else 2) if r < SHARE[kind] else 0
    def rail(s, p, d=1.7): return len(s.track.query(Point(p), predicate='dwithin', distance=d)) > 0
    def beside(s, p):
        """a mapped lamp that would stand on a track, moved to its side"""
        k = s.track.query_nearest(Point(p), max_distance=1.5, all_matches=False)
        if not len(k): return p
        l = s.track.geometries[int(k[0])]; c = np.array(l.interpolate(l.project(Point(p))).coords[0]); d = p-c; L = np.hypot(*d)
        if L < .05: return None
        q = c+d/L*2.; return None if s.rail(q, 1.6) else q
    def free(s, x, z, d):
        c = int(x//20), int(z//20); return all((x-a)**2+(z-b)**2 >= d*d for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in s.near.get((c[0]+i, c[1]+j), ()))
    def put(s, kind, x, z, yaw, colour, y=None):
        if y is None: y = s.g['ground'](x, z)+(s.WALK if s.inside(s.walk_t, x, z) else .1)
        s.inst.append((s.KN[kind], x, y, z, yaw, 0., 1., colour*.25+.02+.2*s.rng.random())); s.near.setdefault((int(x//20), int(z//20)), []).append((x, z)); s.n[kind] = s.n.get(kind, 0)+1
    def wall(s, p, n, reach):
        """distance to the first house in a direction, and its height"""
        ray = LineString([p, p+n*reach]); best = None
        for k in s.build_t.query(ray, predicate='intersects'):
            d = s.g['G'][k].distance(Point(p)); hit = ray.intersection(s.g['G'][k]); d = hit.distance(Point(p)) if not hit.is_empty else d
            if best is None or d < best[0]: best = (d, k)
        if not best: return None
        it = s.g['final'][best[1]]; return best[0], float(it.get('H') or 3.4*(s.g['num'](it['t'].get('building:levels')) or 3))      # hand-made houses have no height here
    def mapped(s):
        from smallways import source; g = s.g; T = STRtree(s.lines)
        for e in json.loads((source(g)/'f.json').read_text())['elements']:
            t = e.get('tags') or {}
            if t.get('highway') != 'street_lamp' or e['type'] != 'node': continue
            p = np.array(g['proj'](e['lat'], e['lon'])); P = Point(p)
            if not shapely.contains_xy(g['WORLD'], *p) or not s.free(*p, 3) or shapely.contains_xy(s.hole, *p): continue
            k = T.query_nearest(P, max_distance=40, all_matches=False); r = g['roads'][int(k[0])] if len(k) else None; l = s.lines[int(k[0])] if len(k) else None; main = bool(r) and r['k'] == 'main'; far = l.distance(P)-r['w']/2 if r else 99
            kind = t.get('lamp_type', ''); light = t.get('light:colour', t.get('light_colour', '')); c = (1 if zlib.crc32(str(e['id']).encode()) % 4 else 2) if 'led' in kind else 0 if 'sodium' in kind or light in ('orange', 'yellow') else 2 if light == 'white' or 'fluor' in kind else s.colour((r['n'] if r else '') or str(round(p[0]//150))+str(round(p[1]//150)), 'main' if main else 'minor' if far < 6 else 'path')
            h = g['num'](t.get('height')); wire = t.get('support') == 'wire' or t.get('lamp_mount') == 'suspended'; q = l.interpolate(l.project(P)) if l is not None else None; yaw = math.atan2(q.x-p[0], q.y-p[1]) if q is not None and q.distance(P) > .3 else 0.
            hist = r is not None and far < 6 and r['n'] in HIST or s.old.intersects(P)
            if wire: s.hang(p, l, h or 8., c); continue
            k = s.pole_t.query_nearest(Point(p), max_distance=1.5, all_matches=False) if len(s.poles) else ()
            if len(k): x, z, y = s.poles[int(k[0])]; s.put('polelamp', x, z, yaw, c, y); continue
            p = s.beside(p) if r is None or not r['br'] else p
            if p is not None and not (r and r['br']): p = s.clear.post(*p)
            if p is None or len(s.build_t.query(Point(p), predicate='dwithin', distance=.15)): continue
            if not hist and far < 6 and t.get('support', 'pole') in ('pole', 'power_pole') and t.get('lamp_mount') not in ('straight_mast', 'high_mast') and not (h and h < 5.5): s.seen.append((len(s.inst), float(p[0]), float(p[1])))
            s.put('lamp' if hist else 'mast' if (h or 0) >= 8 or main and far < 6 and not h else 'parklamp' if h and h <= 5 or far > 6 and not h else 'armlamp', *p, yaw, 3 if s.old.intersects(P) and not kind else c)
    def hang(s, p, l, h, c):
        if l is None: return
        v = l.project(Point(p)); _, d, n = s.frame(l, v); w = [s.wall(np.array(p), sd*n, 26) for sd in (1, -1)]; y = float(s.g['ground'](*p)); h = min([h, *(max(a[1]-.8, 5.) for a in w if a)]); s.put('wirelamp', *p, math.atan2(d[0], d[1]), c, y+h-.35)
        for a, sd in zip(w, (1, -1)):
            if a: q = p+n*sd*a[0]; s.wires.append((q[0], y+h+.55, q[1], p[0], y+h, p[1], .009, 0.))
    def streets(s):
        g = s.g; roads = g['roads']
        for i, r in enumerate(roads):
            if r['k'] == 'tram' or r.get('mk') == 2 or r.get('dip') or r.get('dark'): continue
            l = s.lines[i]; name = r['n']; main = r['k'] == 'main'; c = s.colour(name or f"{r['p'][0]:.0f}", 'main' if main else 'minor'); ped = r['k'] == 'ped'; hist = name in HIST or ped and r['w'] > 8 or s.old.intersects(l)
            gap = 27 if hist else 31 if main else 34; side = 1; air = not (hist or ped) and s.aerial(l, r, name); fix = 1 if zlib.crc32((name or 'x').encode()) // 128 % 2 else -1; row = []; both = main and r['w'] >= (11 if hist else 13); Y = np.linspace(0, l.length, len(r['y'])); beside = air and both; air = air and not both
            if air:
                row = s.carried(l, r, name, fix)
                if row: s.chains.append((name, row)); row = []; air = False
            for v in np.arange(gap*.5, max(l.length, gap*.5+.1), gap):
                if v > l.length: break
                p, d, n = s.frame(l, v); side = fix if air else -side
                if not main and not hist and not r['br'] and r['w'] < 11:      # between two houses?
                    a, b = s.wall(p, n, r['w']/2+8), s.wall(p, -n, r['w']/2+8)
                    if a and b and min(a[1], b[1]) > 8.5 and a[0]+b[0] < 24:
                        if not s.free(*p, 20) or shapely.contains_xy(s.hole, *p): continue
                        y = float(g['ground'](*p)); h = min(8.2, min(a[1], b[1])-.8); s.put('wirelamp', *p, math.atan2(d[0], d[1]), c, y+h-.35)
                        for e, q in ((a, n), (b, -n)): w = p+q*e[0]; s.wires.append((w[0], y+h+.55, w[1], p[0], y+h, p[1], .009, 0.))
                        continue
                k = s.pole(p, d, r['w']) if len(s.poles) and not (hist or ped or both or r['br']) else None
                if k: x, z, y = s.poles[k[1]]; s.put('polelamp', x, z, k[2], c, y); continue
                for sd in ((1, -1) if both else (side,)):
                    kind = 'lamp' if hist or ped else 'mast' if main else 'armlamp'
                    for sd, off in ((sd, .7), (-sd, .7), *(((sd, -.5), (-sd, -.5), (sd, -1.2), (-sd, -1.2)) if ped else ((sd, 1.6), (-sd, 1.6)))):
                        q = p+n*sd*(r['w']/2+(off if not r['br'] else -.8))
                        if not r['br'] and (not ped and s.inside(s.drive_t, *q) or s.rail(q) or len(s.build_t.query(Point(q), predicate='dwithin', distance=.4)) or shapely.contains_xy(s.hole, *q) or shapely.contains_xy(g['river'], *q)): continue
                        if not s.free(*q, 11 if both else 19): break
                        if air and sd == fix:
                            yaw = math.atan2(-n[0]*sd, -n[1]*sd); y = float(g['ground'](*q)); s.put(s.lvkind(name), *q, yaw, c, y); s.put('polelamp', *q, yaw, c, y); row.append((float(q[0]), y+8.05, float(q[1]))); break
                        s.put(kind, *q, math.atan2(-n[0]*sd, -n[1]*sd), 3 if kind == 'lamp' and s.old.intersects(Point(q)) else c, float(np.interp(v, Y, r['y'])) if r['br'] else None); break
            if beside:      # a wide main road: the lamps have masts of their own, the poles stand between them on one side
                for v in np.arange(gap, l.length, gap):
                    q, d, n = s.frame(l, v); q = q+n*fix*(r['w']/2+.9)
                    if s.inside(s.drive_t, *q) or s.rail(q) or len(s.build_t.query(Point(q), predicate='dwithin', distance=.4)) or shapely.contains_xy(s.hole, *q) or not s.free(*q, 5): continue
                    y = float(g['ground'](*q)); s.put(s.lvkind(name), *q, math.atan2(-n[0]*fix, -n[1]*fix), 0, y); row.append((float(q[0]), y+8.05, float(q[1])))
            if row: s.chains.append((name, row))
        s.feeds()
    def paths(s):
        W = s.g.get('WAYS')
        for w in (W.W if W else ()):
            if not w.get('lit') or w['k'] == 'service' and w['sub'] in ('driveway',): continue
            l = w['l']; c = s.colour(str(w['id']), 'path')
            if l.length < 14: continue
            for v in np.arange(min(15, l.length/2), l.length, 31):
                p, d, n = s.frame(l, v)
                for sd in (1, -1):
                    q = p+n*sd*(w['w']/2+.5)
                    if not shapely.contains_xy(s.g['WORLD'], *q) or not s.free(*q, 17) or s.inside(s.drive_t, *q) or s.rail(q) or len(s.build_t.query(Point(q), predicate='dwithin', distance=.6)) or shapely.contains_xy(s.hole, *q) or shapely.contains_xy(s.g['river'], *q): continue
                    s.put('armlamp' if w['k'] == 'service' else 'parklamp', *q, math.atan2(-n[0]*sd, -n[1]*sd), c); break
    def lots(s):
        """car parks over 900 m2: masts at the heads of the rows of cars, on large ones with two arms, else posts round the edge. All guessed; mapped lamps come first"""
        g = s.g; W = g.get('WAYS')
        if not W: return
        P = [(p, t) for p, t, *_ in (g['LAND'].E if g.get('LAND') else W.lots()) if t.get('amenity') == 'parking' and t.get('lit') != 'no' and t.get('parking', 'surface') not in ('underground', 'multi-storey', 'rooftop', 'street_side', 'lane') and p.area > 900]; ways = [q['l'] for q in W.W]; T = STRtree(ways); aisle = [q['sub'] == 'parking_aisle' for q in W.W]; n = 0
        for p, t in P:
            big = p.area > 4000; two = p.area > 8000; c = 2 if zlib.crc32(f'{p.centroid.x:.0f}'.encode()) % 10 < 6 else 0; C = []; reach = p.buffer(.8); shapely.prepare(reach)
            for j in T.query(p, predicate='intersects'):
                if not aisle[j]: continue
                l = ways[j]
                for v in np.arange(9, l.length, 15): q, d, m = s.frame(l, v); C += [(q+m*sd*8.25, m*-sd, two) for sd in (1, -1)]
            for q in shapely.get_parts(p):
                if q.geom_type != 'Polygon': continue
                e = shapely.geometry.polygon.orient(q, 1).exterior
                for v in np.arange(8, e.length, 15): a, b = (np.array(e.interpolate(x).coords[0]) for x in (v-.5, v+.5)); d = (b-a)/max(np.hypot(*(b-a)), 1e-6); C.append(((a+b)/2+np.array([d[1], -d[0]])*.35, np.array([-d[1], d[0]]), False))
            for q, look, pair in C:
                P_ = Point(q)
                if not reach.intersects(P_) or not shapely.contains_xy(g['WORLD'], *q) or not s.free(*q, 29 if big else 23) or s.inside(s.drive_t, *q) or s.rail(q) or len(T.query(P_, predicate='dwithin', distance=2.6)) or len(s.build_t.query(P_, predicate='dwithin', distance=.8)) or shapely.contains_xy(s.hole, *q): continue
                y = s.g['ground'](*q)+.05; s.put('mast' if big else 'armlamp', *q, math.atan2(*look), c, y); n += 1
                if pair: s.put('mast', *q, math.atan2(*-look), c, y)
        print('lamps on car parks', n)
    def save(s):
        with open(s.g['OUT']/'wires.bin', 'ab') as f: np.asarray(s.wires, np.float32).reshape(-1, 8).tofile(f)      # skyline.py wrote the power lines
        print('street lamps', s.n)
