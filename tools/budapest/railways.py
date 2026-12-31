"""Railway tracks, platforms and masts of the blocks outside the core -> rails.json (drawn by bake_city.gd), platforms into the street mesh.
Used by build_data.py: paint() colours the ground, build() is called by streets.py, on() keeps trees and shrubs off the line.
Mapped: tracks, which of them have overhead wires, platforms. Guessed: height of platforms (0.55 m, trams 0.25), places of masts, lamps,
benches and shelters. Tracks in tunnels are left out; on bridges other than those over the Danube they lie on the ground."""
import re
import json, math, railside
import numpy as np, shapely
from PIL import Image, ImageDraw
from shapely.geometry import LineString
from shapely.ops import substring, unary_union
from shapely.strtree import STRtree
from smallways import source, ours


def high(t):
    m = re.match(r'(\d+(?:[.,]\d+)?)\s*(cm)?', t.get('height', '')); return float(m[1].replace(',', '.'))/(100 if m[2] or float(m[1].replace(',', '.')) > 9 else 1) if m else 0.


class Rails:
    def __init__(s, g):
        s.g = g; s.T = []; s.P = []; W = ours(g, 20); shapely.prepare(W); s.area = ours(g); under = lambda t: t.get('tunnel', 'no') not in ('no', 'building_passage') or t.get('location') == 'underground' or '-' in t.get('layer', '')+t.get('level', '')
        for f in 'lr' if g['BLOCK'] else 'l':      # in the core HÉV and trams are drawn with the streets
            for e in json.load(open(source(g)/f'{f}.json'))['elements']:
                t = e['tags']; k = t.get('railway')
                if e['type'] == 'node' or under(t): continue
                if e['type'] == 'relation' and t.get('public_transport') == 'platform': k = 'platform'
                if k == 'platform' and f == 'l' and (t.get('subway') != 'yes' or not ('level' in t or 'layer' in t)):
                    p = g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e) if len(e['geometry']) > 3 and e['geometry'][0] == e['geometry'][-1] else LineString(g['ln'](e['geometry'])).buffer(1.6, cap_style='flat') if len(e['geometry']) > 1 else None
                    if p is not None and not p.is_empty and p.intersects(W): s.P.append((shapely.make_valid(p), min(max(high(t), .15), 1.1) if high(t) else .25 if t.get('tram') == 'yes' else .16 if t.get('bus') == 'yes' and t.get('train') != 'yes' and t.get('railway') != 'platform' else .55))
                elif e['type'] == 'way' and k in ('rail', 'light_rail', 'disused', 'subway') and (k != 'subway' or t.get('tunnel', 'no') == 'no') and len(e['geometry']) > 1 and (f == 'l') == (k != 'light_rail'):
                    l = LineString(g['ln'](e['geometry']))
                    if l.intersects(W): s.T += [dict(l=p, wire=t.get('electrified') == 'contact_line', yard=t.get('service') in ('yard', 'spur', 'crossover'), old=t.get('service') in ('yard', 'spur', 'siding'), light=k == 'light_rail') for p in g['FLY'].rest(l, f)]
        for q in g['FLY'].of('l')+([q for q in g['FLY'].of('r') if q['k'] == 'light_rail'] if g['BLOCK'] else []):
            if q['k'] in ('rail', 'light_rail', 'disused'): t = q['t']; s.T.append(dict(l=q['l'], wire=t.get('electrified') == 'contact_line', yard=t.get('service') in ('yard', 'spur', 'crossover'), old=t.get('service') in ('yard', 'spur', 'siding'), light=q['k'] == 'light_rail', fly=q))
        s.lines = [q['l'] for q in s.T]; s.tree = STRtree(s.lines); s.bed = STRtree([p.buffer(.8) for p, _ in s.P])
    def on(s, p):
        """which of the points stand on or right beside a track or on a platform"""
        out = np.zeros(len(p), bool)
        if len(p): q = shapely.points(np.asarray(p, float)[:, :2]); out[s.tree.query(q, predicate='dwithin', distance=3.2)[0]] = True; out[s.bed.query(q, predicate='within')[0]] = True
        return out
    def paint(s, im):
        g = s.g; Z = 3; lay = Image.new('L', (im.size[0]*Z, im.size[1]*Z), 0); d = ImageDraw.Draw(lay); M = g['MPP']/Z
        for l in s.lines: d.line([((x-g['x0'])/M, (z-g['z0'])/M) for x, z in l.coords], fill=255, width=round(5/M), joint='curve')
        im.paste((122, 111, 94, 255), mask=lay.resize(im.size, Image.BOX))
        # yards: gravel, soot and rust from track to track. Colours measured by satellite (20 June 2025, 29 July 2026: 10, 8 and 6 % of red, green and blue light come back; before, it was 27, 22 and 15 %)
        near = [LineString(l.coords) for l in s.lines if l.length > 1]; u = shapely.union_all(near).buffer(4.5, quad_segs=2).buffer(-6.5, quad_segs=2).buffer(4., quad_segs=2) if near else None
        if u is not None and not u.is_empty:
            lay = Image.new('L', im.size, 0); d = ImageDraw.Draw(lay); M = g['MPP']; q = lambda r: [((x-g['x0'])/M, (z-g['z0'])/M) for x, z in r.coords]
            for p in shapely.get_parts(u):
                d.polygon(q(p.exterior), fill=255)
                for h in p.interiors: d.polygon(q(h), fill=0)
            im.paste((114, 103, 88, 255), mask=lay)
        return im
    def build(s, surface, tri, drive, build_t, ground, put, rng, roads, lines):
        g = s.g; W = s.area; out = []; road = drive.buffer(.5); shapely.prepare(road); km = 0; drive_t = STRtree(g['polys'](drive))
        for q in s.T:
            c = (q['l'] if 'fly' in q else shapely.segmentize(q['l'].simplify(.1), 7)).intersection(W)
            for l in getattr(c, 'geoms', [c]):
                if l.geom_type != 'LineString' or l.length < 1: continue
                fly = q.get('fly'); d = next((d for d in g['decks'] if not fly and d['poly'].buffer(2).intersection(l).length > .5*l.length), None); km += l.length/1000
                for part, panel in ((l, 0),) if d or fly or not l.intersects(road) else ((l.difference(road), 0), (l.intersection(road), 1)):
                    for m in getattr(part, 'geoms', [part]):
                        if m.geom_type != 'LineString' or m.length < .3: continue
                        y = [g['FLY'].height(fly, *p) if fly else g['deck_y'](d, *p)+.05 if d else ground(*p) for p in m.coords]; out.append(dict(k='rail', w=3.6 if not panel else 2.7, one=False, br=bool(d or fly), p=[round(v, 2) for p in m.coords for v in p], y=[round(float(v), 2) for v in y], rl=0 if panel else .75 if q.get('old') else 1, wire=q['wire'] and not q['light']))
        json.dump(out, open(g['OUT']/'rails.json', 'w'), separators=(',', ':'))
        # masts at the outer side of the tracks
        n = real = 0; trams = STRtree([l for l, r in zip(lines, roads) if r['k'] == 'tram']); own = [q for q in s.T if not q['light']]; ot = STRtree([q['l'] for q in own]); M = []
        E = json.load(open(source(g)/'x.json'))['elements'] if (source(g)/'x.json').exists() else []; E = np.array([g['proj'](e['lat'], e['lon']) for e in E if e['type'] == 'node' and e['tags'].get('power') == 'catenary_mast']).reshape(-1, 2)
        for p in E:      # mapped masts stand where they are and hold the wire of the nearest track with a contact line
            pt = shapely.Point(p); k = [i for i in ot.query(pt, predicate='dwithin', distance=9.) if not (own[i].get('fly') or {}).get('dip')]
            if not k: continue
            q = own[min(k, key=lambda i: own[i]['l'].distance(pt)+(0 if own[i]['wire'] else 4))]; c = np.array(q['l'].interpolate(q['l'].project(pt)).coords[0]); d = c-p; L = float(np.hypot(*d)); M.append(p)
            if L < 1.2 or not W.contains(pt) or len(build_t.query(pt, predicate='dwithin', distance=.2)): continue
            if 'fly' in q and L > 3.9 and g['FLY'].height(q['fly'], *c)-ground(*p) > 1:      # the bank slopes away there: the mast stands on its top, 3 m from the track
                p = c-d/L*3.; pt = shapely.Point(p)
                if len(s.tree.query(pt, predicate='dwithin', distance=2.3)): continue
            put('catmast', *p, math.atan2(*d), g['FLY'].height(q['fly'], *c)+.1 if 'fly' in q else None); real += 1
        # portals: a lattice beam between two mapped masts that stand opposite each other with three or more tracks in between (guessed: the map has no beams); a hanger over each track with a wire
        beams = []; at = np.array(M).reshape(-1, 2); mt = STRtree(shapely.points(at)) if len(at) else None
        for i, p in enumerate(at):
            q = own[int(ot.query_nearest(shapely.Point(p), all_matches=False)[0])]
            if 'fly' in q: continue
            v = q['l'].project(shapely.Point(p)); a, b = (np.array(q['l'].interpolate(min(max(v+u, 0), q['l'].length)).coords[0]) for u in (-1, 1)); d = (b-a)/max(np.hypot(*(b-a)), 1e-6)
            for j in mt.query(shapely.Point(p), predicate='dwithin', distance=45.):
                o = at[j]-p; L = float(np.hypot(*o))
                if j <= i or L < 12 or abs(o@d) > .12*L+.6: continue
                l = LineString([p+o*(2.6/L), at[j]-o*(2.6/L)]); over = [own[k] for k in ot.query(l, predicate='intersects')]
                if len(over) < 3 or any('fly' in k for k in over) or len(mt.query(l, predicate='dwithin', distance=2.4)): continue
                beams.append((L, i, int(j), over))
        used = set(); portals = 0
        for L, i, j, over in sorted(beams, key=lambda u: u[0]):
            o = at[j]-at[i]; e = o/L; ends = {(i, bool(e@(0, 1) > 0)), (j, bool(e@(0, 1) < 0))}
            if ends & used: continue
            used |= ends; n_ = max(round(L/4), 1); y = max(ground(*at[i]), ground(*at[j]))+7.55; yaw = math.atan2(*o); portals += 1
            for k in range(n_):
                c = at[i]+o*(k+.5)/n_
                if W.contains(shapely.Point(c)): put('gantry', *c, yaw, y, 0., L/n_/4)
            for q in over:
                c = q['l'].intersection(LineString(at[[i, j]]))
                for c in (np.array(u.coords[0]) for u in getattr(c, 'geoms', [c]) if u.geom_type == 'Point'):
                    if q['wire'] and min(np.hypot(*(c-at[i])), np.hypot(*(c-at[j]))) > 4.4 and W.contains(shapely.Point(c)): put('ganthang', *c, yaw, y-7.55)
        if portals: print('portals over the tracks', portals)
        M = STRtree(shapely.points(M)) if M else None
        for q in s.T:
            if not q['wire'] or q['yard'] or q['light']: continue
            for v in np.arange(20, q['l'].length, 55):
                if M is not None and len(M.query(q['l'].interpolate(v), predicate='dwithin', distance=75.)): continue      # masts are mapped here
                a, b = np.array(q['l'].interpolate(v-.5).coords[0]), np.array(q['l'].interpolate(v+.5).coords[0]); d = (b-a)/max(np.hypot(*(b-a)), 1e-6); m = np.array([-d[1], d[0]])
                for sd in (1, -1):
                    p = (a+b)/2+m*sd*2.9; pt = shapely.Point(p)
                    if not W.contains(pt) or len(s.tree.query(pt, predicate='dwithin', distance=2.3)) or len(trams.query(pt, predicate='dwithin', distance=2.)) or len(build_t.query(pt, predicate='dwithin', distance=.3)) or len(drive_t.query(pt, predicate='dwithin', distance=.6)) or g['river'].contains(pt): continue
                    if 'fly' in q and q['fly'].get('dip'): break
                    put('catmast', *p, math.atan2(-m[0]*sd, -m[1]*sd), g['FLY'].height(q['fly'], *p)+.1 if 'fly' in q else None); n += 1; break
        # platforms
        free = shapely.union_all([l.buffer(1.6, quad_segs=2) for l in s.lines]).union(drive); m = 0
        lifted = [q for q in s.T if 'fly' in q]; lt = STRtree([q['l'] for q in lifted]); flat = [q['l'] for q in s.T if 'fly' not in q]; ft = STRtree(flat); level_len = lambda p: sum(flat[k].intersection(p.buffer(4)).length for k in ft.query(p, predicate='dwithin', distance=4)); groups = {}      # a platform beside a raised track stands as high as the track
        for p, h in s.P:
            c = p.centroid; near = [lifted[k]['fly'] for k in lt.query(p, predicate='dwithin', distance=4)]; near = [] if near and level_len(p) > 15 else near; up = max([float(np.interp(q['l'].project(c), q['s'], q['o'])) for q in near if q['l'].distance(c) < 40], default=0.); groups.setdefault(round(h+(round(up*2)/2 if up > .4 else 0), 2), []).append(p)
        for h, group in groups.items():
            u = shapely.union_all(group).difference(g['SUNK_PLATFORMS']).intersection(W).difference(free if g['BLOCK'] else free.union(shapely.union_all([LineString(np.reshape(r['p'], (-1, 2))).buffer(1.6) for r in g['roads'] if r['k'] == 'tram']))).buffer(-.2).buffer(.2, quad_segs=2).simplify(.05)
            if u.is_empty: continue
            surface(u, 3., h)
            for p in g['polys'](u):
                m += 1
                for r in [p.exterior, *p.interiors]:
                    c = list(shapely.segmentize(r, 6).coords); at = 0
                    for a, b in zip(c, c[1:]):
                        ya, yb = ground(*a), ground(*b); L = math.dist(a, b); A, B, C, D = (a[0], ya+h, a[1]), (b[0], yb+h, b[1]), (b[0], yb-.3, b[1]), (a[0], ya-.3, a[1]); tri([A, B, C], 7., 0., ((0, at), (0, at+L), (0, at+L))); tri([A, C, D], 7., 0., ((0, at), (0, at+L), (0, at))); at += L
                if h < .5 or p.area < 120: continue
                c = np.array(p.minimum_rotated_rectangle.exterior.coords); a, b, d = (c[0], c[1], c[2]) if np.hypot(*(c[1]-c[0])) > np.hypot(*(c[2]-c[1])) else (c[1], c[2], c[3]); mid = LineString([(a+(d-b+a))/2, (b+d)/2]); e = b-a; yaw = math.atan2(e[0], e[1])+math.pi/2; inner = p.buffer(-.6)
                for k, v in enumerate(np.arange(8, mid.length-4, 13)):
                    w = mid.interpolate(v)
                    if inner.contains(w): put('armlamp' if k % 2 == 0 else 'shelter' if k % 6 == 3 and shapely.contains(p, w.buffer(1.4)) else 'bench', w.x, w.y, yaw, ground(w.x, w.y)+h, phase=.6 if k % 2 == 0 else None)
        print(f'railway track {km:.1f} km, masts {real} mapped {n} guessed, platforms {m}'); railside.build(s, source(g), roads, lines, build_t, put, g['LIGHTS'])


STONES = ('sett', 'cobblestone', 'unhewn_cobblestone')
def lawns(g, roads, lines):
    """green tracks: grass that the map draws closely round a tram line (at most 14 m2 per metre of track); wider grass is a meadow with a gravelled track"""
    from cityground import area; tram = [l for l, r in zip(lines, roads) if r['k'] == 'tram' and not r['br']]; f = source(g)/'u.json'
    if not tram or not f.exists(): return shapely.Polygon()
    t = STRtree(tram); out = []; W = shapely.box(*g['WORLD'].bounds)
    for e in json.loads(f.read_text())['elements']:
        if e['tags'].get('landuse') != 'grass': continue
        p = area(e).intersection(W)
        if p.is_empty: continue
        k = t.query(p, predicate='intersects')
        if len(k) and p.area < 14*(n := sum(tram[j].intersection(p).length for j in k)) and n > 20: out.append(p.buffer(1.2))
    return unary_union(out)
def trambeds(OUT, roads, lines, drive, under, cross_t, ground, surface, green=shapely.Polygon()):
    """what tram tracks lie in -> trambed.json, drawn by bake_city.gd. The map does not say it, so this is a rule: concrete panels in carriageways, at
    crossings, in depots and on their own strips in the inner city; setts where the street is mapped as cobbled; gravel and sleepers on open ground and on
    about 60 % of the strips further out (the same all along a street); grass where the map draws it closely round the track (lawns). The children's railway has its narrow gauge. Bridges and underpasses stay concrete."""
    out = []; km = {0: 0., 1: 0., 2: 0., 3: 0.}; shapely.prepare(green); road = drive.buffer(.3, quad_segs=2); shapely.prepare(road); idx = [i for i, r in enumerate(roads) if r['k'] in ('main', 'minor', 'ped') and not r['br']]; rt = STRtree([lines[i] for i in idx]); stones = []
    dice = lambda k: (sum((j+7)*ord(c) for j, c in enumerate(k))*2654435761 % 2**32)/2**32
    for r, l in zip(roads, lines):
        if r['k'] != 'tram' or r['br'] or 'dip' in r or 'rl' in r or l.length < .5: continue
        r['bed'] = 1; ng = 'ng' in r; solid = [road]+[cross_t.geometries[j].buffer(3.4) for j in cross_t.query(l, predicate='dwithin', distance=3)]; L = l.length; marks = []
        if not l.is_ring:
            for part in (l.intersection(q) for q in solid):
                marks += [sorted((l.project(shapely.Point(m.coords[0])), l.project(shapely.Point(m.coords[-1])))) for m in getattr(part, 'geoms', [part]) if m.geom_type == 'LineString' and m.length > .2]
        spans = []      # panels, joined where less than 14 m lies between two of them
        for a, b in sorted(marks):
            if spans and a-spans[-1][1] < 14: spans[-1][1] = max(b, spans[-1][1])
            else: spans.append([a, b])
        if spans and spans[0][0] < 3: spans[0][0] = 0
        if spans and spans[-1][1] > L-3: spans[-1][1] = L
        cuts = [0]+[v for q in spans for v in q]+[L]; pieces = []
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            edge = []
            if not i % 2 and b-a > 6 and not l.is_ring and green.intersects(l):      # where the lawn begins and ends
                m = substring(l, a, b).intersection(green); edge = sorted(v for q in getattr(m, 'geoms', [m]) if q.geom_type == 'LineString' and q.length > 6 for v in (l.project(shapely.Point(q.coords[0])), l.project(shapely.Point(q.coords[-1]))))
            e = [a]+[v for v in edge if a+2 < v < b-2]+[b]; pieces += [(i, p, q) for p, q in zip(e, e[1:])]
        for i, a, b in pieces:
            if b-a < .05: continue
            m = substring(l, a, b); mid = m.interpolate(.5, normalized=True); near = rt.query_nearest(mid, max_distance=14); near = [roads[idx[j]] for j in near]; kind = 0
            if i % 2:
                if any(q['sf'] in STONES for q in near): kind = 2
            elif ng: kind = 1
            elif green.contains(mid): kind = 3
            elif not r.get('yd'):
                strip = len(near) > 0 or m.intersection(under).length > .5*m.length; name = next((q['n'] for q in near if q['n']), '') or '%d %d' % (mid.x//1500, mid.y//1500)
                kind = int(math.hypot(mid.x, mid.y) > 3200 and dice(name) < .6) if strip else 1
            km[kind] += m.length/1000; cc = list(m.coords)
            out.append(dict(k='tram', w=(1.9 if ng else 3.2) if kind == 1 else 2.7, one=kind == 2, br=False, p=[round(v, 2) for q in cc for v in q], y=[round(float(ground(*q)), 2) for q in cc], rl=.3 if kind == 3 else int(kind == 1), wire=False, **({'gap': 1} if 'gap' in r else {})))      # gap: bake_city.gd leaves out what lies over an opening in the ground
            if kind == 1 and not ng: stones.append(m.buffer(1.9, cap_style='flat'))
    json.dump(out, open(OUT/'trambed.json', 'w'), separators=(',', ':')); stones = unary_union(stones); green = green.difference(road)
    surface(under.difference(stones).difference(green), 4., .265); surface(under.intersection(stones).difference(green), 20., .265); surface(under.intersection(green), 36., .265)      # between and beside the rails
    print('tram tracks: concrete %.1f km, gravel %.1f km, setts %.1f km, grass %.1f km; bed cut out of pavements %.0f m2' % (km[0], km[1], km[2], km[3], under.area))
