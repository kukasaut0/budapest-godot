"""Small things that the map has as points: gates in fences and barriers across drives, speed humps, picnic tables, traffic mirrors, wayside crosses, boundary
stones, air shafts, hides, shelters, solar panels on roofs. Called by streets.py (solar: by build_data.py). Mapped (g.json, mapdata.py): every place, the kind of
gate, who may pass, the kind of hump, the outlines of panels and shelters. Guessed: widths of gates (1.2 m on a footpath, 3.8 m on a drive), that gates on ways open
to everybody stand open, that a mapped fence has an opening wherever a mapped way crosses it, all forms and sizes. Panels mapped as a point measure 4 x 2 m."""
import json, math, collections, numpy as np, shapely, meshio
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
import memorials, rarities
KINDS = ['gate1', 'gate1c', 'gate2', 'gate2c', 'boom', 'boomup', 'picnic', 'mirror', 'waycross', 'bstone', 'ventshaft', 'hide', 'pavilion', 'catmast', 'totem', 'speedcam', 'speeddisp', 'gritbin', 'trolleys', 'repairst', 'cyclegate', 'firepit', 'fuelpump', 'taxi', 'stall1', 'stall2', *memorials.KINDS, *rarities.KINDS]
MORE = dict(advertising={'totem': 'totem'}, highway={'speed_camera': 'speedcam', 'speed_display': 'speeddisp'}, amenity={'grit_bin': 'gritbin', 'trolley_bay': 'trolleys', 'bicycle_repair_station': 'repairst'}, barrier={'cycle_barrier': 'cyclegate'}, leisure={'firepit': 'firepit'})
RUBBER, HUMP = 1+112+128*5., 1+112+128*6.      # road.gdshader: black and yellow rubber, a hump of asphalt
WIDE = {'gate1': .62, 'gate1c': .62, 'gate2': 1.95, 'gate2c': 1.95}


def elements(source, g):
    f = source/'g.json'; W = g['WORLD']; shapely.prepare(W); out = []
    for e in json.load(open(f))['elements'] if f.exists() else ():
        if 'playground' in e['tags'] or e['tags'].get('barrier') in ('guard_rail', 'jersey_barrier'): continue      # grounds.py, streets.py
        if e['type'] == 'node': p = Point(g['proj'](e['lat'], e['lon'])); s = None
        else:
            c = g['ln'](e['geometry'])
            if len(c) < 2: continue
            s = Polygon(c).buffer(0) if len(c) > 3 else LineString(c); p = s.centroid
        if not p.is_empty and W.contains(p): out.append((p, s, dict(e['tags'], _id=e['id']) if memorials.mine(e['tags']) else e['tags']))
    return out


class Extras:
    def __init__(s, g, source, roads, lines, fences, build_t, clear, river=None, hand=lambda e: False):
        """fences: the mapped ones; clear: ground that stays free (rails, water, hand-made places)"""
        s.g = g; s.E = elements(source, g); s.rails = [e for e in json.load(open(source/'g.json'))['elements'] if e['tags'].get('barrier') in ('guard_rail', 'jersey_barrier') and e.get('geometry')] if (source/'g.json').exists() else []; s.n = collections.Counter(); s.put = []; open_ = []; s.source = source; s.lift_near = None
        ways = [(l, r['w'], 2 if r['k'] in ('main', 'minor') else 1) for l, r in zip(lines, roads) if r['k'] != 'tram' and not r['br']]+[(q['l'], q['w'], 1 if q['k'] in ('service', 'track') else 0) for q in (g['WAYS'].W if g.get('WAYS') else ())]
        moved = [k for k, r in enumerate(r for r in roads if r['k'] != 'tram' and not r['br']) if 'h' in r]; moved_t = STRtree([ways[k][0] for k in moved])      # streets set aside from their mapped line (roadplan.py): their gates go with them
        wt, ft = STRtree([w[0] for w in ways]), STRtree(fences); s.ways, s.wt = ways, wt
        def at(l, p): v = l.project(p); a, b = (np.array(l.interpolate(min(max(v+o, 0), l.length)).coords[0]) for o in (-.4, .4)); d = b-a; return d/max(math.hypot(*d), 1e-6)
        streets_ = [w[0] for w in ways if w[2] == 2]; near = STRtree(streets_)
        done = []; tracks = [q['l'] for q in (g['RAILS'].T if g.get('RAILS') else ())]+[l for l, r in zip(lines, roads) if r['k'] == 'tram' and not r['br']]; tt = STRtree(tracks); s.tt = tt
        for p, shape, t in s.E:
            b = t.get('barrier')
            if not b or b == 'cycle_barrier' or len(build_t.query(p, predicate='dwithin', distance=.15)): continue
            i = ft.query_nearest(p, max_distance=.6, all_matches=False); j = wt.query(p, predicate='dwithin', distance=.8)
            if not any(ways[k][2] == 2 for k in j):
                far = [k for k in (moved[n] for n in moved_t.query(p, predicate='dwithin', distance=4.)) if ways[k][0].distance(p) < ways[k][1]/2-.3]
                if far: k = min(far, key=lambda k: ways[k][0].distance(p)); j = [k]; p = ways[k][0].interpolate(ways[k][0].project(p))
            w = max((ways[k] for k in j), key=lambda q: q[2], default=None)
            m = tt.query(p, predicate='dwithin', distance=.9) if b == 'gate' or b == 'sliding_gate' else ()
            if len(m):      # across a siding: wide and open for the trains
                d = at(tracks[m[0]], p); s.put.append(('gate2', *p.coords[0], math.atan2(d[0], d[1]), None, 1.18)); open_.append(p.buffer(2.35)); done.append(p); s.n['gate over a track'] += 1; continue
            if not len(i) and w is None: s.n['gate beside every way and fence'] += 1; continue
            f = at(fences[i[0]], p) if len(i) else None; d = at(w[0], p) if w else None
            if f is not None and (d is None or abs(d @ f) < .75): d = np.array([-f[1], f[0]])*(1 if d is None or d @ np.array([-f[1], f[0]]) >= 0 else -1)      # through the fence at a right angle
            v = near.query_nearest(p, max_distance=25., all_matches=False) if w is None or w[2] < 2 else ()      # open leaves swing away from the street, not onto its pavement
            if len(v): l = streets_[v[0]]; o = np.array(l.interpolate(l.project(p)).coords[0][:2])-np.array(p.coords[0][:2]); d = -d if d @ o < 0 else d
            shut = t.get('access') in ('private', 'no') or w is None; big = w[2] > 0 if w else (g['num'](t.get('width')) or 0) > 2; q = np.array(p.coords[0])
            if b in ('lift_gate', 'swing_gate', 'sliding_beam'):
                if w is None: continue
                hw = min(w[1]/2, 3.4); r = np.array([-d[1], d[0]]); k = 'boomup' if w[2] == 2 else 'boom'; s.put.append((k, *(q+r*(hw+.35)), math.atan2(d[0], d[1]), None)); open_.append(p.buffer(hw+.5))
            else: street = w is not None and w[2] == 2; k = ('gate2' if big else 'gate1')+('c' if shut and not street else ''); z = min(max((w[1]+.5)/3.84, 1.), 1.7) if street else 1.; s.put.append((k, *q, math.atan2(d[0], d[1]), None, z)); open_.append(p.buffer(WIDE[k]*z))      # across a street: as wide as the street, and open, because cars drive there
            s.n[k] += 1; done.append(p)
        # openings where a way crosses a fence and the map has no gate
        dt = STRtree(done); a, b = wt.query(np.array(fences, object), predicate='intersects') if fences else ((), ())
        for i, k in zip(a, b):
            l, w, _ = ways[k]; x = fences[i].intersection(l)
            for p in getattr(x, 'geoms', [x]):
                if p.geom_type == 'Point' and not len(dt.query(p, predicate='dwithin', distance=2.)): open_.append(p.buffer(min(w/2+.25, 6))); s.n['openings without a gate'] += 1
        s.open = unary_union(open_) if open_ else Polygon()
        # single things
        s.homes = [p for p, _, t in s.E if t.get('amenity') == 'shelter' and t.get('shelter_type') == 'public_transport']; s.shelters = STRtree(s.homes); shapely.prepare(clear)
        for p, shape, t in s.E:
            if rarities.mine(t): rarities.place(s, p, shape, t, build_t); continue
            if memorials.mine(t): s.memorial(p, t, build_t, clear, river, hand); continue
            k = 'picnic' if t.get('leisure') == 'picnic_table' else 'mirror' if t.get('highway') == 'traffic_mirror' else {'wayside_cross': 'waycross', 'wayside_shrine': 'waycross', 'boundary_stone': 'bstone'}.get(t.get('historic')) or ('ventshaft' if t.get('man_made') == 'ventilation_shaft' else 'hide' if t.get('amenity') == 'hunting_stand' else None)
            k = k or next((v[t[q]] for q, v in MORE.items() if t.get(q) in v), None)
            if t.get('amenity') == 'fuel': s.pumps(g, p, shape); continue
            if t.get('amenity') == 'marketplace': s.market(p, shape, build_t, clear); continue
            if t.get('amenity') == 'taxi': s.stand(g, p, shape, t); continue
            if t.get('amenity') == 'shelter': k = 'shelter' if t.get('shelter_type') == 'public_transport' else 'pavilion'
            if not k or clear.contains(p) and k not in ('speedcam', 'speeddisp', 'totem', 'gritbin') or len(build_t.query(p, predicate='dwithin', distance=.3 if k not in ('pavilion', 'ventshaft') else 1.5)): continue
            j = wt.query_nearest(p, max_distance=25, all_matches=False); yaw = (int(abs(p.x)*7+abs(p.y)*13) % 628)/100
            if len(j): c = ways[j[0]][0]; c = c.interpolate(c.project(p)); yaw = math.atan2(c.x-p.x, c.y-p.y)
            if k in ('speedcam', 'speeddisp', 'totem', 'gritbin') and len(j):      # often mapped on the street itself: they stand beside it, the cameras look along it
                l, w, _ = ways[j[0]]; c = np.array(l.interpolate(l.project(p)).coords[0]); d = at(l, p); o = np.array(p.coords[0])-c; L = np.hypot(*o)
                if L < w/2+.6: p = Point(c+(o/L if L > .3 else np.array([-d[1], d[0]]))*(w/2+.75))
                if k in ('speedcam', 'speeddisp'): yaw = math.atan2(d[0], d[1])
                if clear.contains(p) or len(build_t.query(p, predicate='dwithin', distance=.3)) or any(ways[i][0].distance(p) < ways[i][1]/2+.3 for i in wt.query(p, predicate='dwithin', distance=9.) if ways[i][2] > 0): s.n[k+' without room'] += 1; continue
            elif k == 'cyclegate':
                if not len(j) or ways[j[0]][0].distance(p) > 1.5 or ways[j[0]][2] == 2: continue
                d = at(ways[j[0]][0], p); yaw = math.atan2(d[0], d[1])
            elif len(wt.query(p, predicate='dwithin', distance=.6)) and k not in ('shelter',): s.n[k+' on a way'] += 1; continue
            if k == 'trolleys' and (shape is None or shape.geom_type != 'Polygon'): shape = None
            if shape is not None and shape.geom_type == 'Polygon' and shape.area > 1 and k in ('shelter', 'pavilion', 'trolleys'):      # along the outline's longer side, open towards the street
                c = np.array(shape.minimum_rotated_rectangle.exterior.coords); u, v = c[1]-c[0], c[2]-c[1]; u = u if np.hypot(*u) >= np.hypot(*v) else v; a = math.atan2(-u[1], u[0]); yaw = a if math.cos(a-yaw) >= 0 else a+math.pi
            s.put.append((k, p.x, p.y, yaw, None)); s.n[k] += 1
    def memorial(s, p, t, build_t, clear, river, hand):
        """what stands alone; plaques on walls are drawn by plates.py"""
        k = memorials.kind(t, len(build_t.query(p, predicate='dwithin', distance=1.6)) > 0); h = int(abs(p.x)*131+abs(p.y)*37)
        if not k or k in memorials.FLAT: return
        if k == 'shoes':
            if river is not None and river.distance(p) < 12:
                edge = max((l for r in s.g['polys'](river) for l in [r.exterior, *r.interiors]), key=lambda l: -l.distance(p))
                for q in memorials.shoes(p, LineString(edge.coords), None): s.put.append((*q, float(s.g['ground'](*q[1:3]))+.45)); s.n['shoes'] += 1
            return
        if hand(t['_id']) or clear.contains(p) or len(build_t.query(p, predicate='dwithin', distance=.1 if k == 'stolper' else .6)): s.n['memorials without room'] += 1; return
        j = s.wt.query_nearest(p, max_distance=40, all_matches=False); yaw = h % 628/100
        if len(j):
            c = s.ways[j[0]][0]; c = c.interpolate(c.project(p)); yaw = math.atan2(c.x-p.x, c.y-p.y)
            if k != 'stolper' and s.ways[j[0]][0].distance(p) < s.ways[j[0]][1]/2+.3 and s.ways[j[0]][2] > 0: s.n['memorials on a street'] += 1; return
        z = min(max((s.g['num'](t.get('height')) or 0)/{'obelisk': 4.6, 'warmem': 3.2, 'stele': 2.2, 'memstone': 1.2, 'memcross': 3.4, 'flagmem': 9.}.get(k, 2.), 0), 3) or (1. if k in ('stolper', 'szekely') else .6+h % 90/100 if k == 'boulder' else .88+h % 25/100)
        s.put.append((k, p.x, p.y, yaw+(h % 5 if k == 'boulder' else 0), None, z)); s.n[k] += 1
    def market(s, p, shape, build_t, clear):
        """rows of stalls on the open part of a market, two rows back to back, then 3.4 m for people; where they stand is a guess"""
        if shape is None or shape.geom_type != 'Polygon' or shape.area < 60: return
        inner = shape.buffer(-1.2); c = np.array(shape.minimum_rotated_rectangle.exterior.coords)[:4]; u, v = c[1]-c[0], c[2]-c[1]; o = c[0]
        if np.hypot(*u) < np.hypot(*v): o, u, v = c[1], c[2]-c[1], c[3]-c[2]
        L, W = np.hypot(*u), np.hypot(*v); u, v = u/L, v/W; n = 0; shapely.prepare(inner)
        for j, w in enumerate(x for k in range(int(W/7.6)+1) for x in (k*7.6+2.6, k*7.6+4.9)):
            for a in np.arange(2.2, L-1.5, 3.05):
                q = o+u*a+v*w; e = Point(q); f = v*(-1 if j % 2 == 0 else 1)
                if n >= 150 or int(abs(q[0])*31+abs(q[1])*17) % 9 == 0 or not inner.contains(e) or clear.contains(e) or len(build_t.query(e, predicate='dwithin', distance=2.2)) or any(s.ways[i][0].distance(e) < s.ways[i][1]/2+1.4 for i in s.wt.query(e, predicate='dwithin', distance=9) if s.ways[i][2] > 0): continue
                s.put.append(('stall1' if int(abs(q[0])*7+abs(q[1])*3) % 3 else 'stall2', *q, math.atan2(f[0], f[1]), None)); n += 1
        s.n['market stalls'] += n
    def stand(s, g, p, shape, t):
        """waiting taxis at the kerb by a mapped stand: three in four of its places (four if the map gives no number)"""
        j = [i for i in s.wt.query(p, predicate='dwithin', distance=22) if s.ways[i][2] == 2 or s.ways[i][1] > 4.5]
        if not j or t.get('level', '0') not in ('0', ''): s.n['taxi stands without a street'] += 1; return
        l, w, _ = s.ways[min(j, key=lambda i: s.ways[i][0].distance(p)-s.ways[i][1]/2)]; v = l.project(p); n = max(round(min(int(g['num'](t.get('capacity')) or 4), 10)*.75), 2); c = np.array(l.interpolate(v).coords[0])
        a, b = (np.array(l.interpolate(min(max(v+o, 0), l.length)).coords[0]) for o in (-1, 1)); d = (b-a)/max(math.dist(a, b), 1e-6); r = np.array([-d[1], d[0]]); sd = 1 if (np.array(p.coords[0])-c) @ r >= 0 else -1      # n points right of the line
        for k in range(n):
            u = v+(k-(n-1)/2)*5.4
            if not 6 < u < l.length-6: continue
            a, b = (np.array(l.interpolate(u+o).coords[0]) for o in (-1, 1)); d = (b-a)/max(math.dist(a, b), 1e-6); q = (a+b)/2+np.array([-d[1], d[0]])*sd*(w/2-1.02 if w > 6.5 else w/2+.15)
            if len(s.tt.query(Point(q), predicate='dwithin', distance=2.2)): s.n['taxis on a track left out'] += 1; continue
            s.put.append(('taxi', *q, math.atan2(d[0]*sd, d[1]*sd), None)); s.n['taxis at stands'] += 1
    def pumps(s, g, p, shape):
        """petrol pumps on their islands under the mapped canopy; how many is guessed from its size"""
        t = s.__dict__.setdefault('roofs', STRtree([q['g'] for q in g['kept']])); area = shape.buffer(2) if shape is not None and shape.geom_type == 'Polygon' else p.buffer(30)
        for i in t.query(area, predicate='intersects'):
            b, r = g['rec'][i], g['kept'][i]['g']
            if b['t'] != 'roof' or not 60 < r.area < 1200 or i in s.__dict__.setdefault('fuelled', set()): continue
            s.fuelled.add(i); c = np.array(r.minimum_rotated_rectangle.exterior.coords)[:4]; u, v = c[1]-c[0], c[2]-c[1]; m = c.mean(0)
            if np.hypot(*u) < np.hypot(*v): u, v = v, u
            L, W = np.hypot(*u), np.hypot(*v); u, v = u/L, v/W; n = max(int((L-1)//7), 1); rows = [0] if W < 11 else [-W/4, W/4]
            for a in range(n):
                for w in rows:
                    q = m+u*((a+.5)/n-.5)*L+v*w
                    if r.contains(Point(q)): s.put.append(('fuelpump', *q, math.atan2(v[0], v[1]), None)); s.n['petrol pumps'] += 1
    def sheltered(s, x, z): return len(s.shelters.query(Point(x, z), predicate='dwithin', distance=14)) > 0
    def humps(s, tri, ground, crossings, base):
        """raised strips across the carriageway"""
        KIND = dict(bump='bump', cushion='bump', mini_bumps='bump', hump='hump', table='table', yes='bump')
        for p, _, t in s.E:
            k = KIND.get(t.get('traffic_calming')); j = s.wt.query_nearest(p, max_distance=1., all_matches=False) if k else ()
            if not k or not len(j): continue
            l, w, big = s.ways[j[0]]
            if w < 2.4: continue
            if k == 'table' and len(crossings.query(p, predicate='dwithin', distance=5)): s.n['tables with a crossing left flat'] += 1; continue
            v = l.project(p); a, b = (np.array(l.interpolate(min(max(v+o, 0), l.length)).coords[0]) for o in (-.4, .4)); d = (b-a)/max(math.dist(a, b), 1e-6); n = np.array([-d[1], d[0]]); q = np.array(p.coords[0]); hw = w/2-.12; y0 = base if big == 2 else base+.03
            P = {'bump': ((-.25, -.01), (-.12, .05), (.12, .05), (.25, -.01)), 'hump': ((-1.7, -.01), (-1.1, .055), (-.4, .085), (.4, .085), (1.1, .055), (1.7, -.01)), 'table': ((-3.6, -.01), (-2.5, .09), (2.5, .09), (3.6, -.01))}[k]; kd = RUBBER if k == 'bump' else HUMP; X = np.linspace(-hw, hw, 5)
            y = lambda u, c: ground(*(q+d*u+n*c))+y0+float(np.interp(u, *zip(*P))); at = lambda u, c, e=0.: (*(r := q+d*u+n*c)[:1], y(u, c)+e, r[1])
            for (u0, _), (u1, _) in zip(P, P[1:]):
                for c0, c1 in zip(X, X[1:]):
                    A, B, C, D = at(u0, c0), at(u0, c1), at(u1, c1), at(u1, c0); tri([A, B, C], kd, 0., ((c0+hw, u0), (c1+hw, u0), (c1+hw, u1))); tri([A, C, D], kd, 0., ((c0+hw, u0), (c1+hw, u1), (c0+hw, u1)))
            if k != 'bump':      # white teeth on both ramps
                e = -P[0][0]
                for c in np.arange(-hw+.55, hw-.3, 1.):
                    for sg in (1, -1): tri([at(-sg*(e-.05), c-.25, .012), at(-sg*(e-.05), c+.25, .012), at(-sg*(e-.85), c, .02)], kd, 1.)
            s.n[k] += 1
    def report(s): print('extras', dict(s.n))


def solar(g, source, roof_v, rec, sink):
    """panels on the roofs: every roof triangle is cut with the outline and lifted a little"""
    V = np.asarray(roof_v, float).reshape(-1, 3); boxes = [Polygon(np.reshape(b['r'][0], (-1, 2))) for b in rec]; T = STRtree(boxes); n = m2 = 0
    for p, shape, t in elements(source, g):
        if t.get('power') != 'generator': continue
        hit = T.query(p, predicate='within')
        if not len(hit): continue
        b = max((rec[k] for k in hit), key=lambda r: r['y']+r['h']); Q = V[b['r0']:b['r0']+b['rn']].reshape(-1, 3, 3)
        if not len(Q): continue
        if shape is None or shape.geom_type != 'Polygon' or shape.area < 1.5:      # a point: 4 x 2 m on the slope that looks most to the south near it
            c = Q.mean(1); N = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); N *= np.sign(N[:, 1])[:, None]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; k = int(np.argmax(N[:, 2]*3-np.hypot(c[:, 0]-p.x, c[:, 2]-p.y)*.12)); f = N[k][[0, 2]]; f = f/np.hypot(*f) if np.hypot(*f) > .05 else np.array([0., 1.]); e = np.array([-f[1], f[0]]); o = Q[k].mean(0)[[0, 2]] if np.hypot(*N[k][[0, 2]]) > .05 else np.array(p.coords[0]); shape = Polygon([o+e*x+f*z for x, z in ((-2, -1), (2, -1), (2, 1), (-2, 1))])
        for q in Q:
            tri = Polygon(q[:, [0, 2]])
            if tri.area < .02: continue
            cut = tri.intersection(shape)
            if cut.is_empty: continue
            nn = np.cross(q[1]-q[0], q[2]-q[0]); y = lambda x, z: float(q[0, 1]-(nn[0]*(x-q[0, 0])+nn[2]*(z-q[0, 2]))/nn[1])+b['y']+b['h']+.10
            m2 += cut.area; h = np.hypot(nn[0], nn[2])/max(abs(nn[1]), 1e-9)      # single panels of 1.05 x 1.75 m with a gap, in rows along the eaves; on a flat roof along the outline
            e = np.array([-nn[2], nn[0]])/np.hypot(nn[0], nn[2]) if h > .04 else (lambda c: (c[1]-c[0])/max(np.hypot(*(c[1]-c[0])), 1e-6))(np.array(shape.minimum_rotated_rectangle.exterior.coords)); f = np.array([-e[1], e[0]]); dv = 1.75/math.hypot(1, h); q2 = shapely.get_coordinates(cut); u, v = q2 @ e, q2 @ f
            for a in range(int(u.min()//1.05), int(u.max()//1.05)+1):
                for b_ in range(int(v.min()//dv), int(v.max()//dv)+1):
                    cell = cut.intersection(Polygon([e*(a*1.05+x)+f*(b_*dv+z) for x, z in ((.02, .02), (1.03, .02), (1.03, dv-.02), (.02, dv-.02))]))
                    for part in getattr(cell, 'geoms', [cell]):
                        if part.geom_type != 'Polygon' or part.area < .25: continue
                        for t_ in meshio.triangles(part): c = [(x, y(x, z), z) for x, z in t_]; A, B, C = c; up = (B[2]-A[2])*(C[0]-A[0])-(B[0]-A[0])*(C[2]-A[2]) < 0; sink.tri(*(c if up else (A, C, B)), (.012, .017, .034))
        n += 1
    print('solar panels on', n, 'roofs, %.0f m2' % m2)
