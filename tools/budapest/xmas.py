"""Christmas in the city, shown from the middle of November to 6 January (xmas.gdshader). Mapped (tags xmas:feature, winter of 2025/26): the streets with lights, nine markets, the rink in Városháza park, and the outlines of the other open rinks of the winter (seasonal=*); they have ice until 10 March.
Known, but not mapped: the markets on Vörösmarty tér, in front of the Basilica and on the main square of Óbuda. Guessed: the shapes of the lights, where a rope hangs, the rows of the huts, the boards round the rinks.
  python xmas.py      once for a new map: writes ../budapest_source/city/osm/xmas.json"""
import json, math
from pathlib import Path
import numpy as np, shapely
import clip
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
FILE = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'xmas.json'
KINDS = ['xm_star', 'xm_rope10', 'xm_rope14', 'xm_rope19', 'xm_hut', 'xm_tree', 'xm_ice1', 'xm_ice3', 'xm_board', 'xm_crown']; ROPES = ((10., 'xm_rope10'), (14., 'xm_rope14'), (19., 'xm_rope19'))
POSTS = ('lamp', 'armlamp', 'polelamp', 'parklamp', 'tpole', 'spanpole')
# name: corners of the open ground in metres, how far the huts stay from its middle (a monument, a rink), the tree: where from the middle, height
SQUARES = {'Vörösmarty tér': ([(-365, 70), (-335, 45), (-300, 45), (-290, 130), (-315, 160), (-345, 135)], 9., (0, -11, 13.)), 'Szent István tér': ([(-214, -370), (-150, -379), (-143, -334), (-207, -325)], 5.5, (0, 0, 14.)),
           'Fő tér, Óbuda': ([(-782, -4926), (-716, -4926), (-716, -4872), (-782, -4872)], 13., (0, 15, 9.))}


def lights(g, KIND, inst, build_t, drive_t, foot, names):
    """a star on every lamp post of the wide streets, ropes of lights from house to house over the narrow ones"""
    W = g['WORLD']; E = [e for e in json.load(open(FILE)) if e['tags'].get('xmas:feature') == 'lighting' and e['tags'].get('highway') and e.get('geometry')]; out = []; stars = ropes = 0
    L = [l for l in (LineString(g['ln'](e['geometry'])) for e in E) if l.intersects(W)]
    if not L: return out
    post = np.array([(q[1], q[2], q[3]) for q in inst if names[int(q[0])] in POSTS]).reshape(-1, 3); pt = STRtree(shapely.points(post[:, [0, 2]])) if len(post) else None; done = set(); G = build_t.geometries
    for l in L:
        for s in np.arange(6, l.length, 13.):
            a, b = l.interpolate(max(s-1, 0)), l.interpolate(min(s+1, l.length)); d = np.array([b.x-a.x, b.y-a.y]); d /= max(np.hypot(*d), 1e-6); n = np.array([-d[1], d[0]]); p = np.array(l.interpolate(s).coords[0])
            if not shapely.intersects_xy(W, *p): continue
            ends = []
            for sd in (1, -1):      # the walls on both sides
                ray = LineString([p, p+n*sd*13]); k = build_t.query(ray, predicate='intersects'); D = [(ray.intersection(G[i]).distance(Point(p)), int(i)) for i in k if i < len(g['rec'])]; ends.append(min(D) if D else None)
            if all(ends) and 7.5 < ends[0][0]+ends[1][0] < 22:
                if int(s/13.) % 2: continue
                w = ends[0][0]+ends[1][0]; low = min(g['rec'][e[1]]['h'] for e in ends)
                if low < 5: continue
                size, kind = min((abs(w/q-1), (w/q, k)) for q, k in ROPES)[1]; c = p+n*(ends[0][0]-ends[1][0])/2; out.append((KIND(kind), c[0], g['ground'](*c)+min(low*.62, 7.6), c[1], math.atan2(-n[1], n[0]), 0., size, (s*.37) % 1)); ropes += 1
            elif pt is not None:
                for i in pt.query(Point(p), predicate='dwithin', distance=15.):
                    if i in done: continue
                    done.add(i); q = post[i]; m = p-q[[0, 2]]; m = m/max(np.hypot(*m), 1e-6); out.append((KIND('xm_star'), q[0]+m[0]*.55, q[1]+4.6, q[2]+m[1]*.55, math.atan2(d[0], d[1]), 0., 1., (i*.37) % 1)); stars += 1
    print('Christmas lights: stars', stars, 'ropes', ropes); return out
def rows(area, free, line=None):
    """huts of 3 by 2.2 m: (x, z, way they open); two rows back to back with 5 m to walk between, or along both sides of a street"""
    H = []; fits = lambda c, u, v: shapely.contains(free, Polygon([c+u*1.6+v*1.2, c-u*1.6+v*1.2, c-u*1.6-v*1.2, c+u*1.6-v*1.2]))
    if line is not None:
        for s in np.arange(4, line.length-3, 3.7):
            a, b = line.interpolate(s-1), line.interpolate(s+1); d = np.array([b.x-a.x, b.y-a.y])/max(math.dist((a.x, a.y), (b.x, b.y)), 1e-6); n = np.array([-d[1], d[0]]); p = np.array(line.interpolate(s).coords[0])
            for sd in (1, -1):
                for off in (4.6, 4., 3.4):
                    if fits(p+n*sd*off, d, n): H.append((*(p+n*sd*off), -n*sd)); break
        return H
    r = np.array(area.minimum_rotated_rectangle.exterior.coords)[:4]; e = r[1]-r[0], r[2]-r[1]; u = max(e, key=lambda q: np.hypot(*q)); u = u/np.hypot(*u); v = np.array([-u[1], u[0]]); c = np.array(area.centroid.coords[0]); q = (r-c)@np.stack([u, v], 1); (u0, v0), (u1, v1) = q.min(0), q.max(0)
    n = max(int((v1-v0+5)//9.6), 1)
    for i in range(n):
        mid = v0+(v1-v0)*(i+.5)/n
        for sd in (1, -1):
            for s in np.arange(u0+2, u1-1.5, 3.5):
                if (s-u0) % 24.5 < 3.4: continue      # a way through every six huts
                p = c+u*s+v*(mid+sd*1.25)
                if fits(p, u, v): H.append((*p, v*sd))
    return H
def markets(g, KIND, inst, build_t, drive_t, foot, names):
    W = g['WORLD']; J = json.load(open(FILE)); ln = lambda e: g['ln'](e['geometry']); out = []; places = []; rink = [Polygon(ln(m)) for e in J if e['tags'].get('xmas:feature') == 'ice' for m in e.get('members', []) if m.get('role') == 'outer' and len(m.get('geometry') or []) > 3]
    for e in J:
        if e['tags'].get('xmas:feature') != 'market' or not e.get('geometry'): continue
        q = ln(e); ring = len(q) > 3 and math.dist(q[0], q[-1]) < .1; places.append((Polygon(q).buffer(0) if ring else LineString(q).buffer(6.5), None if ring else LineString(q), e['tags'].get('name', ''), 0., None))
    for name, (c, gap, tree) in SQUARES.items(): places.append((Polygon(c), None, name, gap, tree))
    for area, line, name, gap, tree in places:
        if not area.intersects(W): continue
        a = area.bounds; near = [q.buffer(1.6) for q in build_t.geometries[build_t.query(area)]]+[shapely.make_valid(clip.rect(q, a[0]-2, a[1]-2, a[2]+2, a[3]+2)).buffer(.4) for q in drive_t.geometries[drive_t.query(area)]]+[q.buffer(3) for q in rink]
        near += [Point(q[1], q[3]).buffer(.9) for q in inst if a[0] < q[1] < a[2] and a[1] < q[3] < a[3] and names[int(q[0])] not in ('bench', 'bin', 'planter', 'blooms', 'grate', 'lid')]+[Point(p).buffer(1.) for p in g.get('tree_nodes', []) if a[0] < p[0] < a[2] and a[1] < p[1] < a[3]]
        m = area.centroid; near += ([m.buffer(gap)] if gap else [])+([Point(m.x+tree[0], m.y+tree[1]).buffer(4.5)] if tree else []); free = area.difference(shapely.union_all(near)); shapely.prepare(free); H = rows(area, free, line)[:110]
        for i, (x, z, o) in enumerate(H):
            if shapely.intersects_xy(W, x, z): out.append((KIND('xm_hut'), x, foot(x, z), z, math.atan2(o[0], o[1]), 0., 1., (i*.618+.03) % 1))
        if tree:
            x, z = m.x+tree[0], m.y+tree[1]; out.append((KIND('xm_tree'), x, foot(x, z), z, 0., 0., tree[2]/10., .5)) if shapely.intersects_xy(W, x, z) else None
        print('Christmas market', name, len(H), 'huts')
    return out
def ice(g, KIND, inst, build_t, drive_t, foot, names):
    """tiles of ice; on a lake (the rink of the City Park, a boating lake in summer) at the height of its water, elsewhere on the ground with boards round it"""
    W = g['WORLD']; out = []; lakes = list(zip(g.get('lakes') or [], g.get('lake_y') or []))
    for e in json.load(open(FILE)):
        if not (e['tags'].get('xmas:feature') in ('ice', 'ice_rink') or e['tags'].get('leisure') == 'ice_rink'): continue
        rings = [(m.get('role'), g['ln'](m['geometry'])) for m in e['members'] if m.get('geometry')] if e['type'] == 'relation' else [('outer', g['ln'](e['geometry']))]; rings = [(r, q) for r, q in rings if len(q) > 3]
        p = shapely.union_all([Polygon(q).buffer(0) for r, q in rings if r != 'inner']).difference(shapely.union_all([Polygon(q).buffer(0) for r, q in rings if r == 'inner']))
        if p.is_empty or not p.intersects(W): continue
        wet = [y for q, y in lakes if q.intersection(p).area > .3*p.area]; T = 3. if wet else 1.; area = p.buffer(.8) if wet else p.buffer(-.42); b = area.bounds; x, z = (q.ravel()*T for q in np.meshgrid(np.arange(b[0]//T, b[2]//T+2), np.arange(b[1]//T, b[3]//T+2)))
        m = shapely.intersects(area, shapely.box(x-T/2, z-T/2, x+T/2, z+T/2)) if wet else shapely.contains_xy(area, x, z); m &= shapely.contains_xy(W, x, z); flat = None if wet else max(foot(*q) for q in [p.representative_point().coords[0], *p.exterior.coords[::3], *zip(x[m][::9], z[m][::9])]) if p.geom_type == 'Polygon' else foot(*p.representative_point().coords[0])
        out += [(KIND('xm_ice3' if wet else 'xm_ice1'), a, wet[0]+.05 if wet else flat+.05, c, 0., 0., 1., .5) for a, c in zip(x[m], z[m])]
        for ring in [] if wet else [r for q in getattr(p, 'geoms', [p]) for r in (q.exterior, *q.interiors)]:
            n = max(round(ring.length/2.4), 3)
            for i in range(n):
                a, c = ring.interpolate(i/n, True), ring.interpolate((i+1)/n, True); w = math.dist((a.x, a.y), (c.x, c.y))
                if w > .3 and shapely.intersects_xy(W, (a.x+c.x)/2, (a.y+c.y)/2): out.append((KIND('xm_board'), (a.x+c.x)/2, flat, (a.y+c.y)/2, math.atan2(-(c.y-a.y), c.x-a.x), 0., w/2.4, (i*.618) % 1))
        print('ice', e['id'], e['tags'].get('name', ''), 'on the lake' if wet else '', int(m.sum()), 'tiles')
    return out
def crowns(g, T, kind):
    """strings of lights in the avenue trees of Andrássy út as far as Oktogon (reported every winter; which trees and how many strings is a guess); called when the trees are planted (build_data.py)"""
    import streets, treekinds
    L = [LineString(np.reshape(r['p'], (-1, 2))) for r in g['roads'] if r.get('n') == 'Andrássy út' and r['k'] in ('main', 'minor')]
    if not L or not T: return
    P = np.array([t[:2] for t in T], float); k = np.asarray(kind, float); code = (k//8).astype(int); tall = np.array(treekinds.HEIGHT)[code]*(k % 8); leafy = ~np.isin(code, [treekinds.K[n] for n in ('spruce', 'pine', 'cypress', 'shrub', 'globe')])
    i = np.flatnonzero(leafy & (tall > 4.5) & (P[:, 0] < 640) & (shapely.distance(shapely.union_all(L), shapely.points(P)) < 17)); rows = [(streets.KINDS.index('xm_crown'), P[a, 0], g['ground'](*P[a])+streets.WALK, P[a, 1], a*2.4 % 6.28, 0., min(tall[a]/10, 1.5), (a*.618) % 1) for a in i]
    if rows: f = g['OUT']/'inst.bin'; np.concatenate([np.fromfile(f, np.float32).reshape(-1, 8), np.asarray(rows, np.float32)]).tofile(f); print('trees with lights', len(rows))
def plant(g, kinds, inst, build_t, drive_t, foot):
    if not FILE.exists(): return []
    a = (g, kinds.index, inst, build_t, drive_t, foot, kinds); return lights(*a)+markets(*a)+ice(*a)
if __name__ == '__main__':
    import blocks
    E = {}
    for f in sorted(blocks.MAP.glob('*.json')):
        J = json.load(open(f)) if f.name != 'xmas.json' else []
        for e in J.get('elements', []) if isinstance(J, dict) else []:
            t = e.get('tags') or {}
            if any(k.startswith('xmas') for k in t) or t.get('leisure') == 'ice_rink' and not t.get('building') and t.get('seasonal') in ('yes', 'winter', 'christmas'): E[e['type'], e['id']] = e
    json.dump(list(E.values()), open(FILE, 'w')); print(len(E))
